import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/features/reels/agent_sheet.dart';
import 'package:odin_app/features/reels/reel_actions.dart';
import 'package:odin_app/features/reels/reel_controls.dart';
import 'package:odin_app/features/reels/reel_details.dart';
import 'package:odin_app/features/reels/reel_page.dart';
import 'package:odin_app/features/reels/reel_share.dart';
import 'package:odin_app/features/reels/reel_states.dart';
import 'package:odin_app/features/reels/reels_providers.dart';
import 'package:odin_app/features/search/compare_tray.dart';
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
  var _shownPage = 0; // видимая страница: отель в ленте повторяется, гайд подсвечивает эту
  var _detailsOpen = false;
  var _swiped = false; // подсказку «листайте вверх» показываем до первого свайпа
  final _liked = <String>{}; // лайки живут в сессии: бекенда пока нет

  /// Лента бесконечная: n*1000 страниц со стартом в середине, отель = индекс по модулю.
  static const _loops = 1000;

  /// Ширина, с которой справа от ленты помещается панель справки (мобилка — шторка).
  static const _wideDetails = 1024.0;

  /// Фон ленты как у Shorts: почти чёрный, кадр и тёмные кнопки на нём различимы.
  static const _shortsBlack = Color(0xFF0F0F0F);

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

  Widget _feed(ReelsResponse? reels) =>
      reelsEmptyState(context, reels, ref.read(queryProvider.notifier).submit) ?? _pages(reels!);

  /// Тёмный экран. Широкий: слева лента с плеером по центру, у правого края стрелки «пред./след.»,
  /// справка открывается колонкой справа (лента сдвигается, а не прячется). Узкий: лента на весь экран.
  Widget _pages(ReelsResponse reels) {
    final n = reels.results.length;
    _controller ??= PageController(initialPage: _shownPage = n * _loops ~/ 2);
    final width = MediaQuery.sizeOf(context).width;
    final framed = width >= shortsFramed;
    return ColoredBox(
      color: _shortsBlack,
      child: Row(
        children: [
          Expanded(child: _feedStack(reels, framed: framed)),
          if (width >= _wideDetails && _detailsOpen)
            SizedBox(width: 400, child: _detailsPanel(reels)),
        ],
      ),
    );
  }

  Widget _feedStack(ReelsResponse reels, {required bool framed}) {
    final n = reels.results.length;
    return Stack(
      children: [
        PageView.builder(
          controller: _controller,
          scrollDirection: Axis.vertical, // лента листается вверх-вниз, как шортсы
          allowImplicitScrolling: true, // соседние страницы живы — переход без провала в штриховку
          itemCount: n * _loops,
          onPageChanged: (i) => _onPage(reels, i),
          itemBuilder: (context, i) => _item(reels, i % n, tour: i == _shownPage),
        ),
        Positioned(left: 0, right: 0, top: 0, child: SafeArea(child: _topBar(reels))),
        if (framed && n > 1)
          Positioned(right: 16, top: 0, bottom: 0, child: Center(child: _arrows())),
        if (!framed && !_swiped && n > 1)
          Positioned(
            top: 72,
            left: 0,
            right: 0,
            child: SafeArea(
              child: Center(child: SwipeHint(more: n - 1)),
            ),
          ),
        // панель сравнения в ленте не висит: через 2 с уходит, вернётся при новом выборе
        const Positioned(
          left: 0,
          right: 0,
          bottom: 0,
          child: CompareTray(autoHide: Duration(seconds: 2)),
        ),
      ],
    );
  }

  /// Стрелки у правого края, как в Shorts на компьютере: мышью листать удобнее, чем колесом.
  Widget _arrows() => Column(
    mainAxisSize: MainAxisSize.min,
    children: [
      CircleButton(
        icon: Icons.arrow_upward_rounded,
        tooltip: 'Предыдущий отель',
        onTap: () => _page(-1),
        dark: true,
      ),
      const SizedBox(height: 16),
      CircleButton(
        icon: Icons.arrow_downward_rounded,
        tooltip: 'Следующий отель',
        onTap: () => _page(1),
        dark: true,
      ),
    ],
  );

  void _onPage(ReelsResponse reels, int i) {
    setState(() {
      _current = i % reels.results.length;
      _shownPage = i;
      _swiped = true;
    });
  }

  Widget _item(ReelsResponse reels, int hotel, {required bool tour}) {
    final reel = reels.results[hotel];
    return ReelPage(
      reel: reel,
      index: hotel + 1,
      total: reels.results.length,
      active: hotel == _current,
      tour: tour,
      showUnit: reels.parsed.unitFilter != null,
      onOpenDetails: () => _openDetails(reel),
      liked: _liked.contains(reel.hotel.id),
      onLike: () => _toggleLike(reel.hotel.id),
      onDoubleLike: () => setState(() => _liked.add(reel.hotel.id)),
      onComment: () => unawaited(showAgentSheet(context, reel)),
      onShare: () => unawaited(shareReel(context, reel)),
    );
  }

  Widget _detailsPanel(ReelsResponse reels) => ClipRRect(
    borderRadius: const BorderRadius.horizontal(left: Radius.circular(20)),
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
    padding: const EdgeInsets.fromLTRB(16, 12, 16, 0),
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
