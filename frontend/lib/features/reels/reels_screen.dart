import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/features/reels/reel_controls.dart';
import 'package:odin_app/features/reels/reel_details.dart';
import 'package:odin_app/features/reels/reel_page.dart';
import 'package:odin_app/features/reels/reels_providers.dart';
import 'package:odin_app/features/search/compare_tray.dart';
import 'package:odin_app/features/search/example_chips.dart';
import 'package:odin_app/features/search/results_header.dart' show queryUnderstood;
import 'package:odin_app/features/search/search_providers.dart';
import 'package:odin_app/features/search/view_switch.dart';
import 'package:odin_app/widgets/states.dart';

/// Рилс не растягивается на весь широкий экран: колонка как у телефонной ленты.
const _reelWidth = 560.0;

/// Свайп-лента (рилсы) по запросу: медиа на весь экран, подпись снизу — как у шортсов.
/// `/reels?q=...` — ссылкой можно поделиться, как и `/`.
class ReelsScreen extends ConsumerStatefulWidget {
  const ReelsScreen({super.key, this.initialQuery});

  /// Запрос из адреса; пусто — приглашение задать его в поиске.
  final String? initialQuery;

  @override
  ConsumerState<ReelsScreen> createState() => _ReelsScreenState();
}

class _ReelsScreenState extends ConsumerState<ReelsScreen> {
  final _controller = PageController();
  var _current = 0;
  var _detailsOpen = false;
  var _swiped = false;

  /// Ширина, с которой справа от ленты помещается панель справки (мобилка — шторка).
  static const _wideDetails = 1024.0;

  @override
  void initState() {
    super.initState();
    final q = widget.initialQuery;
    if (q != null && q.isNotEmpty) {
      unawaited(Future.microtask(() => ref.read(queryProvider.notifier).submit(q)));
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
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
        text: 'Назовите вид, тишину, пляж — или добавьте признак',
        action: ExampleChips(onPick: ref.read(queryProvider.notifier).submit),
      );
    }
    if (reels.results.isEmpty) {
      return const EmptyView(title: 'Ничего не нашлось', text: 'Уберите одно из условий');
    }
    return _pages(reels);
  }

  /// Тёмный экран: лента колонкой со скруглением, сверху назад и переключатель вида.
  /// На широком экране справа от ленты — панель справки по текущему отелю.
  Widget _pages(ReelsResponse reels) {
    final wide = MediaQuery.sizeOf(context).width >= _wideDetails;
    return ColoredBox(
      color: Palette.ink,
      child: Row(
        children: [
          Expanded(
            child: Column(
              children: [
                _topBar(reels),
                Expanded(child: _feedColumn(reels, wide: wide)),
                // под лентой, а не поверх: не закрывает подпись и кнопку «Сравнить»
                const CompareTray(),
              ],
            ),
          ),
          if (wide && _detailsOpen)
            SizedBox(
              width: 400,
              child: ReelDetails(
                key: ValueKey(reels.results[_current].hotel.id), // панель следует за свайпами
                reel: reels.results[_current],
                onClose: () => setState(() => _detailsOpen = false),
              ),
            ),
        ],
      ),
    );
  }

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

  /// Лента колонкой; на первом рилсе подсказка «листайте», на широком экране справа стрелки (мышь не свайпает).
  Widget _feedColumn(ReelsResponse reels, {required bool wide}) {
    final total = reels.results.length;
    return Stack(
      children: [
        Positioned.fill(child: _pageView(reels)),
        if (!_swiped && total > 1)
          Positioned(
            top: 56,
            left: 0,
            right: 0,
            child: Center(child: SwipeHint(more: total - 1)),
          ),
        if (wide && total > 1)
          Positioned(
            right: 24,
            top: 0,
            bottom: 0,
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                CircleButton(
                  icon: Icons.keyboard_arrow_up_rounded,
                  tooltip: 'Предыдущий отель',
                  onTap: () => _go(-1),
                ),
                const SizedBox(height: 12),
                CircleButton(
                  icon: Icons.keyboard_arrow_down_rounded,
                  tooltip: 'Следующий отель',
                  onTap: () => _go(1),
                ),
              ],
            ),
          ),
      ],
    );
  }

  void _go(int delta) => _controller.animateToPage(
    _current + delta,
    duration: const Duration(milliseconds: 250),
    curve: Curves.easeOutCubic,
  );

  Widget _pageView(ReelsResponse reels) => Center(
    child: ConstrainedBox(
      constraints: const BoxConstraints(maxWidth: _reelWidth),
      child: PageView.builder(
        controller: _controller,
        scrollDirection: Axis.vertical, // лента листается вверх-вниз, как шортсы
        // Соседние рилсы строятся заранее: фото и видео следующего грузятся, пока смотрят текущий.
        allowImplicitScrolling: true,
        itemCount: reels.results.length,
        onPageChanged: (i) => setState(() {
          _current = i;
          _swiped = true;
        }),
        itemBuilder: (context, i) => Padding(
          padding: const EdgeInsets.symmetric(vertical: 6, horizontal: 4),
          child: ClipRRect(
            borderRadius: const BorderRadius.all(Radius.circular(20)),
            child: ReelPage(
              reel: reels.results[i],
              index: i + 1,
              total: reels.results.length,
              active: i == _current,
              showUnit: reels.parsed.unitFilter != null,
              onOpenDetails: () => _openDetails(reels.results[i]),
            ),
          ),
        ),
      ),
    ),
  );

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
