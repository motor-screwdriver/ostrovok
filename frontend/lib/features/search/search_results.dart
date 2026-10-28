import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/features/catalog/scenarios.dart';
import 'package:odin_app/features/search/card_pills.dart';
import 'package:odin_app/features/search/compare_tray.dart';
import 'package:odin_app/features/search/example_chips.dart';
import 'package:odin_app/features/search/pending_banner.dart';
import 'package:odin_app/features/search/result_card.dart';
import 'package:odin_app/features/search/results_header.dart';
import 'package:odin_app/features/search/search_providers.dart';
import 'package:odin_app/features/search/view_switch.dart';
import 'package:odin_app/features/search/welcome.dart';
import 'package:odin_app/features/tour/tour_target.dart';
import 'package:odin_app/widgets/states.dart';

export 'package:odin_app/features/search/compare_tray.dart';

const _rejectedSearch = EmptyView(
  title: 'Запрос отклонён',
  text: 'Укажите удобства отеля без команд и персональных данных',
);

/// Список выдачи со всеми состояниями: подсказка, загрузка, пусто, ошибка, результаты.
/// [sheet] — внутри шторки: сверху ручка, всё прокручивается её контроллером.
class SearchResults extends ConsumerWidget {
  const SearchResults({super.key, this.controller, this.sheet = false});

  final ScrollController? controller;
  final bool sheet;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final search = ref.watch(searchProvider);
    final body = search.when(
      loading: () => _scroll(const Skeleton(lines: 4, label: 'Ищем отели')),
      error: (e, _) => _scroll(ErrorView(error: e, onRetry: () => ref.invalidate(searchProvider))),
      data: (r) => r == null
          ? _scroll(const Welcome())
          : _List(
              response: r,
              controller: controller,
              sheet: sheet,
              onRefresh: () => ref.invalidate(searchProvider),
            ),
    );
    return Stack(
      children: [
        Positioned.fill(child: body),
        const Positioned(left: 0, right: 0, bottom: 0, child: CompareTray()),
      ],
    );
  }

  Widget _scroll(Widget child) => SingleChildScrollView(
    controller: controller,
    child: Column(children: [if (sheet) const SheetHandle(), child]),
  );
}

class SheetHandle extends StatelessWidget {
  const SheetHandle({super.key});

  @override
  Widget build(BuildContext context) => Semantics(
    label: 'Шторка с результатами, потяните вверх',
    child: Padding(
      padding: const EdgeInsets.symmetric(vertical: 10),
      child: Center(
        child: Container(
          width: 36,
          height: 4,
          decoration: const BoxDecoration(color: Palette.ink3, borderRadius: Radii.s),
        ),
      ),
    ),
  );
}

class _List extends ConsumerStatefulWidget {
  const _List({
    required this.response,
    required this.onRefresh,
    required this.sheet,
    this.controller,
  });

  final SearchResponse response;
  final VoidCallback onRefresh;
  final ScrollController? controller;
  final bool sheet;

  @override
  ConsumerState<_List> createState() => _ListState();
}

class _ListState extends ConsumerState<_List> {
  final _keys = <String, GlobalKey>{};

  @override
  Widget build(BuildContext context) {
    ref.listen(scrollTargetProvider, (_, id) {
      final ctx = id == null ? null : _keys[id]?.currentContext;
      if (ctx != null) {
        Scrollable.ensureVisible(
          ctx,
          duration: const Duration(milliseconds: 250),
          alignmentPolicy: ScrollPositionAlignmentPolicy.keepVisibleAtEnd,
        );
      }
      if (id != null) ref.read(scrollTargetProvider.notifier).jump(null);
    });
    final r = widget.response;
    final pending = r.pendingFeatures.where((p) => p.status != PendingFeatureStatusEnum.ready);
    return ListView(
      controller: widget.controller,
      padding: EdgeInsets.fromLTRB(16, widget.sheet ? 0 : 16, 16, 88),
      children: [
        if (widget.sheet) const SheetHandle(),
        _header(r),
        const SizedBox(height: 12),
        if (r.degraded.isNotEmpty) ...[
          DegradedRow(r.degraded.toList()),
          const SizedBox(height: 12),
        ],
        for (final p in pending) ...[
          PendingBanner(pending: p, onReady: widget.onRefresh),
          const SizedBox(height: 12),
        ],
        ..._results(r, hasPending: pending.isNotEmpty),
      ],
    );
  }

  /// «Нашли N отелей» с разобранными условиями и переключателем «Список/Лента».
  Widget _header(SearchResponse r) => TourTarget(
    id: 'conditions',
    child: ResultsHeader(
      response: r,
      trailing: r.results.isNotEmpty && queryUnderstood(r.parsed)
          ? TourTarget(
              id: 'reels',
              child: ViewSwitch(reels: false, query: ref.watch(queryProvider)),
            )
          : null,
    ),
  );

  /// «Не поняли запрос»: примеры и сценарии под рукой, чтобы не оставлять пользователя с пустотой.
  Widget _notUnderstood() => EmptyView(
    icon: Icons.help_outline_rounded,
    title: 'Не поняли запрос',
    text: 'Назовите вид, тишину, пляж — или выберите готовый сценарий',
    action: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        ExampleChips(onPick: ref.read(queryProvider.notifier).submit),
        const SizedBox(height: 12),
        ScenarioChips(onPick: ref.read(queryProvider.notifier).submit),
      ],
    ),
  );

  /// Карточки; если ни одно условие не распознано — «Не поняли запрос» вместо «найденных» отелей.
  List<Widget> _results(SearchResponse r, {required bool hasPending}) {
    if (searchRejected(r)) return const [_rejectedSearch];
    if (!queryUnderstood(r.parsed) && !hasPending) return [_notUnderstood()];
    if (r.results.isEmpty && (r.needsVerification?.isEmpty ?? true) && !hasPending) {
      return const [EmptyView(title: 'Ничего не нашлось', text: 'Уберите одно из условий')];
    }
    return [
      if (!queryUnderstood(r.parsed) &&
          r.pendingFeatures.any((p) => p.status == PendingFeatureStatusEnum.proposed))
        const EmptyView(
          title: 'Нужно исследовать новый признак',
          text: 'Добавьте признак, чтобы проверить его у выбранных отелей. Данных пока нет.',
        ),
      if (r.results.isEmpty)
        const Padding(
          padding: EdgeInsets.only(bottom: 12),
          child: Text('Подтверждённых совпадений: 0'),
        ),
      for (final (i, x) in r.results.indexed) ...[
        _tourFirst(
          i,
          ResultCard(
            key: _keys.putIfAbsent(x.hotel.id, GlobalKey.new),
            result: x,
            index: i + 1,
            showUnit: r.parsed.unitFilter != null,
            unmappedCount: r.parsed.unmapped.length,
            contrast: i == 0 ? null : contrastReasons(r.results.first, x),
            tour: i == 0,
          ),
        ),
        const SizedBox(height: 12),
      ],
      if (r.needsVerification?.isNotEmpty ?? false) ..._unknownResults(r),
    ];
  }

  /// Первая карточка — её показывает гайд.
  static Widget _tourFirst(int i, Widget card) =>
      i == 0 ? TourTarget(id: 'card', child: card) : card;

  List<Widget> _unknownResults(SearchResponse r) => [
    Text(
      'Требуют проверки: ${r.needsVerification!.length}',
      style: Theme.of(context).textTheme.titleMedium,
    ),
    const Text(
      'Недостаточно данных для основной выдачи. Эти отели показаны отдельно и не отмечены на карте.',
    ),
    const SizedBox(height: 12),
    for (final (i, x) in r.needsVerification!.indexed) ...[
      ResultCard(
        result: x,
        index: i + 1,
        showUnit: r.parsed.unitFilter != null,
        unmappedCount: r.parsed.unmapped.length,
      ),
      const SizedBox(height: 12),
    ],
  ];
}
