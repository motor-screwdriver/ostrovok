import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/features/reels/agent_sheet.dart';
import 'package:odin_app/features/reels/reel_controls.dart';
import 'package:odin_app/features/reels/reel_details.dart';
import 'package:odin_app/features/reels/reel_page.dart';
import 'package:odin_app/features/reels/reel_share.dart';
import 'package:odin_app/features/reels/reels_providers.dart';
import 'package:odin_app/features/search/compare_tray.dart';
import 'package:odin_app/features/search/example_chips.dart';
import 'package:odin_app/features/search/results_header.dart' show queryUnderstood;
import 'package:odin_app/features/search/search_providers.dart';
import 'package:odin_app/features/search/view_switch.dart';
import 'package:odin_app/widgets/states.dart';

/// Свайп-лента (рилсы) по запросу: медиа на весь экран, справа панель действий,
/// снизу подпись — как у шортсов. `/reels?q=...` — ссылкой можно поделиться, как и `/`.
class ReelsScreen extends ConsumerStatefulWidget {
  const ReelsScreen({super.key, this.initialQuery});

  /// Запрос из адреса; пусто — приглашение задать его в поиске.
  final String? initialQuery;

  @override
  ConsumerState<ReelsScreen> createState() => _ReelsScreenState();
}

class _ReelsScreenState extends ConsumerState<ReelsScreen> {
  PageController? _controller; // создаётся с выдачей: старт из середины «бесконечной» ленты
  var _current = 0;
  var _detailsOpen = false;
  var _swiped = false; // подсказку «листайте вверх» показываем до первого свайпа
  final _liked = <String>{}; // лайки живут в сессии: бекенда пока нет

  /// Лента бесконечная: n*1000 страниц со стартом в середине, отель = индекс по модулю.
  static const _loops = 1000;

  /// Ширина, с которой справа от ленты помещается панель справки (мобилка — шторка).
  static const _wideDetails = 1024.0;

  @override
  void initState() {
    super.initState();
    HardwareKeyboard.instance.addHandler(_onKey); // стрелки/PgUp/PgDn работают без фокуса
    final q = widget.initialQuery;
    if (q != null && q.isNotEmpty) {
      unawaited(Future.microtask(() => ref.read(queryProvider.notifier).submit(q)));
    }
  }

  @override
  void dispose() {
    HardwareKeyboard.instance.removeHandler(_onKey);
    _controller?.dispose();
    super.dispose();
  }

  /// Вниз/PageDown — следующий отель, вверх/PageUp — предыдущий; остальное не трогаем.
  bool _onKey(KeyEvent e) {
    if (e is! KeyDownEvent) return false;
    final delta = switch (e.logicalKey) {
      LogicalKeyboardKey.arrowDown || LogicalKeyboardKey.pageDown => 1,
      LogicalKeyboardKey.arrowUp || LogicalKeyboardKey.pageUp => -1,
      _ => 0,
    };
    if (delta == 0) return false;
    _page(delta);
    return true;
  }

  void _page(int delta) {
    final c = _controller;
    if (c == null || !c.hasClients) return;
    c.animateToPage(
      c.page!.round() + delta,
      duration: const Duration(milliseconds: 350),
      curve: Curves.easeOut,
    );
  }

  @override
  Widget build(BuildContext context) {
    final reels = ref.watch(reelsProvider);
    return reels.when(
      loading: () => const Skeleton(lines: 4, label: 'Собираем ленту'),
      error: (e, _) => ErrorView(error: e, onRetry: () => ref.invalidate(reelsProvider)),
      data: _feed,
    );
  }

  Widget _feed(ReelsResponse? reels) {
    if (reels == null) {
      return const EmptyView(
        icon: Icons.travel_explore_rounded,
        title: 'Что важно в отеле?',
        text: 'Опишите отель в поиске — и листайте ответы лентой',
      );
    }
    if (!queryUnderstood(reels.parsed)) {
      return EmptyView(
        icon: Icons.help_outline_rounded,
        title: 'Не поняли запрос',
        text: 'Назовите вид, тишину, пляж или добавьте своё условие',
        action: ExampleChips(onPick: ref.read(queryProvider.notifier).submit),
      );
    }
    if (reels.results.isEmpty && (reels.needsVerification?.isEmpty ?? true)) {
      return const EmptyView(title: 'Ничего не нашлось', text: 'Уберите одно из условий');
    }
    if (reels.results.isEmpty) {
      // Совпадений нет, но API подобрал кандидатов «требуют проверки» — как в списке,
      // не оставляем ленту мёртвым концом.
      return EmptyView(
        title: 'Требуют проверки: ${reels.needsVerification!.length}',
        text: 'Совпадений пока нет, но эти отели могут подойти',
        action: FilledButton.tonal(
          onPressed: () => context.go('/?q=${Uri.encodeComponent(reels.query)}'),
          child: const Text('Открыть списком'),
        ),
      );
    }
    return _pages(reels);
  }

  /// Тёмный экран, лента на весь экран; сверху хром и подсказка «листайте», справа
  /// панель справки (на широком экране), снизу лоток сравнения.
  Widget _pages(ReelsResponse reels) {
    final n = reels.results.length;
    _controller ??= PageController(initialPage: n * _loops ~/ 2);
    final wide = MediaQuery.sizeOf(context).width >= _wideDetails;
    return ColoredBox(
      color: Palette.ink,
      child: Stack(
        children: [
          PageView.builder(
            controller: _controller,
            scrollDirection: Axis.vertical, // лента листается вверх-вниз, как шортсы
            allowImplicitScrolling:
                true, // соседние страницы живы — переход без провала в штриховку
            itemCount: n * _loops,
            onPageChanged: (i) => _onPage(reels, i),
            itemBuilder: (context, i) => _item(reels, i % n),
          ),
          Positioned(left: 12, right: 12, top: 8, child: _topBar(reels)),
          if (!_swiped && n > 1)
            Positioned(
              top: 70,
              left: 0,
              right: 0,
              child: Center(child: SwipeHint(more: n - 1)),
            ),
          if (wide && _detailsOpen)
            Positioned(top: 0, bottom: 0, right: 0, width: 400, child: _detailsPanel(reels)),
          // панель сравнения в ленте не висит: через 2 с уходит, вернётся при новом выборе
          const Positioned(
            left: 0,
            right: 0,
            bottom: 0,
            child: CompareTray(autoHide: Duration(seconds: 2)),
          ),
        ],
      ),
    );
  }

  void _onPage(ReelsResponse reels, int i) {
    setState(() {
      _current = i % reels.results.length;
      _swiped = true;
    });
  }

  Widget _item(ReelsResponse reels, int hotel) {
    final reel = reels.results[hotel];
    return ReelPage(
      reel: reel,
      index: hotel + 1,
      total: reels.results.length,
      active: hotel == _current,
      showUnit: reels.parsed.unitFilter != null,
      onOpenDetails: () => _openDetails(reel),
      liked: _liked.contains(reel.hotel.id),
      onLike: () => _toggleLike(reel.hotel.id),
      onDoubleLike: () => setState(() => _liked.add(reel.hotel.id)),
      onComment: () => unawaited(showAgentSheet(context, reel)),
      onShare: () => unawaited(shareReel(context, reel)),
    );
  }

  Widget _detailsPanel(ReelsResponse reels) => DecoratedBox(
    decoration: const BoxDecoration(boxShadow: [BoxShadow(color: Colors.black38, blurRadius: 32)]),
    child: ReelDetails(
      key: ValueKey(reels.results[_current].hotel.id), // панель следует за свайпами
      reel: reels.results[_current],
      onClose: () => setState(() => _detailsOpen = false),
    ),
  );

  /// Название отеля нажато: на вебе — панель, на мобилке — шторка снизу.
  void _openDetails(Reel reel) {
    if (MediaQuery.sizeOf(context).width >= _wideDetails) {
      setState(() => _detailsOpen = true);
      return;
    }
    unawaited(
      showModalBottomSheet<void>(
        context: context,
        isScrollControlled: true,
        showDragHandle: true,
        builder: (_) => ConstrainedBox(
          constraints: BoxConstraints(maxHeight: MediaQuery.sizeOf(context).height * 0.85),
          child: SizedBox(height: 620, child: ReelDetails(reel: reel)),
        ),
      ),
    );
  }

  void _toggleLike(String hotelId) => setState(() {
    if (!_liked.add(hotelId)) _liked.remove(hotelId);
  });

  /// Назад к списку и переключатель «Список/Лента».
  Widget _topBar(ReelsResponse reels) => Padding(
    padding: const EdgeInsets.fromLTRB(12, 8, 12, 0),
    child: Row(
      children: [
        CircleButton(
          icon: Icons.arrow_back_rounded,
          tooltip: 'К результатам поиска',
          onTap: () => context.go('/?q=${Uri.encodeComponent(reels.query)}'),
        ),
        const Spacer(),
        ViewSwitch(reels: true, query: reels.query),
      ],
    ),
  );
}
