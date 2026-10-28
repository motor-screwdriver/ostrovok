import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/core/icons.dart';
import 'package:odin_app/core/labels.dart';
import 'package:odin_app/features/catalog/catalog_providers.dart';
import 'package:odin_app/features/hotel/attention_panel.dart';
import 'package:odin_app/features/hotel/evidence_geometry.dart';
import 'package:odin_app/features/hotel/evidence_highlight.dart';
import 'package:odin_app/features/hotel/evidence_map.dart';
import 'package:odin_app/features/hotel/facade_compass.dart';
import 'package:odin_app/features/hotel/feature_block.dart';
import 'package:odin_app/features/hotel/feature_summary.dart';
import 'package:odin_app/features/hotel/hotel_header.dart';
import 'package:odin_app/features/hotel/hotel_passport.dart';
import 'package:odin_app/features/hotel/hotel_providers.dart';
import 'package:odin_app/features/hotel/room_request_panel.dart';
import 'package:odin_app/features/hotel/scenario_panel.dart';
import 'package:odin_app/features/hotel/sources_panel.dart';
import 'package:odin_app/features/hotel/summary_strip.dart';
import 'package:odin_app/features/hotel/unknown_summary.dart';
import 'package:odin_app/features/tour/tour_target.dart';
import 'package:odin_app/widgets/panel.dart';
import 'package:odin_app/widgets/states.dart';

class HotelScreen extends ConsumerWidget {
  const HotelScreen({required this.hotelId, super.key, this.obs});

  final String hotelId;

  /// Наблюдения через запятую: пришли из объяснения выдачи, их доказательства подсвечиваем.
  final String? obs;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final hotel = ref.watch(hotelProvider(hotelId));
    return hotel.when(
      loading: () =>
          const SingleChildScrollView(child: Skeleton(lines: 5, label: 'Загружаем отель')),
      error: (e, _) => ErrorView(error: e, onRetry: () => ref.invalidate(hotelProvider(hotelId))),
      data: (d) => EvidenceHighlight(
        ids: parseObs(obs),
        child: _Body(
          detail: d,
          catalog: ref.watch(catalogProvider).asData?.value ?? const <FeatureInfo>[],
        ),
      ),
    );
  }
}

class _Body extends StatelessWidget {
  const _Body({required this.detail, required this.catalog});

  final HotelDetail detail;

  /// Каталог нужен, чтобы отличить предупреждения (`attention: true`) от прочих признаков.
  final List<FeatureInfo> catalog;

  @override
  Widget build(BuildContext context) {
    final wide = MediaQuery.sizeOf(context).width >= 900;
    final (attention, features) = splitAttention(detail.features.toList(), catalog);
    final left = _left(features, wide: wide);
    final right = _right(features, attention);
    return Align(
      alignment: Alignment.topCenter,
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 1180),
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              _TopBar(name: detail.hotel.name, showName: !wide),
              const SizedBox(height: 12),
              _columns(wide, left, right),
            ],
          ),
        ),
      ),
    );
  }

  List<Widget> _left(List<FeatureValueView> features, {required bool wide}) {
    final evidence = evidenceGeometry(detail);
    return [
      HotelHeader(detail: detail, wide: wide),
      TourTarget(
        id: 'hotel_main',
        child: SummaryStrip(features: features),
      ),
      ScenarioPanel(features: features, catalog: catalog),
      HotelPassport(features: detail.features.toList(), catalog: catalog),
      TourTarget(
        id: 'hotel_compass',
        child: FacadeCompass(units: detail.units.toList(), features: features),
      ),
      TourTarget(
        id: 'hotel_room',
        child: RoomRequestPanel(hotelId: detail.hotel.id),
      ),
      if (!evidence.isEmpty) EvidenceMap(geometry: evidence),
    ];
  }

  Widget _columns(bool wide, List<Widget> left, Widget right) => wide
      ? Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Expanded(flex: 2, child: _gapped(left)),
            const SizedBox(width: 24),
            Expanded(flex: 3, child: right),
          ],
        )
      : _gapped([...left, right]);

  Widget _right(List<FeatureValueView> features, List<FeatureValueView> attention) => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      TourTarget(
        id: 'hotel_attention',
        child: AttentionPanel(features: attention),
      ),
      _Groups(features: features, units: {for (final u in detail.units) u.id: u}),
      TourTarget(
        id: 'hotel_sources',
        child: SourcesPanel(sources: detail.sources.toList()),
      ),
    ],
  );

  Widget _gapped(List<Widget> items) => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      for (var i = 0; i < items.length; i++) ...[if (i > 0) const SizedBox(height: 16), items[i]],
    ],
  );
}

class _TopBar extends StatelessWidget {
  const _TopBar({required this.name, required this.showName});

  final String name;
  final bool showName;

  @override
  Widget build(BuildContext context) => Row(
    children: [
      IconButton(
        tooltip: 'К выдаче',
        icon: const Icon(Icons.arrow_back_rounded),
        onPressed: () => context.go('/'),
      ),
      if (showName)
        Expanded(
          child: Semantics(
            header: true,
            child: Text(name, style: Theme.of(context).textTheme.headlineSmall),
          ),
        ),
    ],
  );
}

class _Groups extends StatelessWidget {
  const _Groups({required this.features, required this.units});

  final List<FeatureValueView> features;
  final Map<String, Unit> units;

  @override
  Widget build(BuildContext context) {
    if (features.isEmpty) {
      return const EmptyView(
        icon: Icons.info_outline_rounded,
        title: 'Данных пока нет',
        text: 'Данные ещё собираются',
      );
    }
    final byGroup = <String, List<FeatureValueView>>{};
    for (final f in features) {
      byGroup.putIfAbsent(f.group, () => []).add(f);
    }
    final order = [
      ...groupOrder.where(byGroup.containsKey),
      ...byGroup.keys.where((g) => !groupOrder.contains(g)),
    ];
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        for (final (n, g) in order.indexed) ...[
          TourTarget(id: 'hotel_groups', enabled: n == 0, child: _panel(g, byGroup[g]!)),
          const SizedBox(height: 16),
        ],
      ],
    );
  }

  Widget _panel(String group, List<FeatureValueView> views) => Panel(
    title: groupLabel(group),
    icon: groupIcon(group),
    padding: const EdgeInsets.fromLTRB(16, 16, 16, 4),
    child: Column(
      children: [
        for (final (i, b) in groupRows(views, units: units).indexed) ...[
          if (i > 0) const Divider(height: 1),
          b,
        ],
      ],
    ),
  );
}

/// Строки группы: признаки с данными по одной, без данных (от трёх) — одной сводкой.
List<Widget> groupRows(List<FeatureValueView> views, {Map<String, Unit> units = const {}}) {
  final by = <String, List<FeatureValueView>>{};
  for (final v in views) {
    by.putIfAbsent(v.featureCode, () => []).add(v);
  }
  final unknown = by.values.where((g) => g.every(isUnknown)).toList();
  if (unknown.length < 3) return blocks(views, units: units);
  return [
    ...blocks([
      for (final g in by.values)
        if (!unknown.contains(g)) ...g,
    ], units: units),
    UnknownSummary(groups: unknown),
  ];
}

/// Группирует значения по признаку, сохраняя порядок: одна строка на признак.
List<Widget> blocks(
  List<FeatureValueView> views, {
  Widget Function(FeatureValueView)? actions,
  Map<String, Unit> units = const {},
}) {
  final by = <String, List<FeatureValueView>>{};
  for (final v in views) {
    by.putIfAbsent(v.featureCode, () => []).add(v);
  }
  return [
    for (final e in by.values)
      FeatureBlock(title: e.first.title, views: e, actions: actions, units: units),
  ];
}
