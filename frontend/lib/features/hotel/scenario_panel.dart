/// Сценарии отеля: насколько отель подходит под составные признаки каталога.
/// «Спокойно с детьми · 2 из 3» — считаем из значений самого отеля, части видны сразу.
library;

import 'package:flutter/material.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/core/icons.dart';
import 'package:odin_app/widgets/panel.dart';
import 'package:odin_app/widgets/status_mark.dart';

/// Часть сценария со статусом для плашки; у части без данных статус unknown.
typedef ScenarioPartView = ({
  String code,
  String title,
  MatchStatus status,
  String unitLabel,
  double confidence,
});

/// Сценарий каталога, посчитанный по значениям отеля.
class HotelScenario {
  const HotelScenario({required this.title, required this.parts});

  final String title;
  final List<ScenarioPartView> parts;

  int get matched => parts.where((p) => p.status == MatchStatus.match).length;
}

List<HotelScenario> hotelScenarios(List<FeatureValueView> features, List<FeatureInfo> catalog) {
  final titles = {for (final f in catalog) f.spec.code: f.spec.titleRu};
  final out = <HotelScenario>[];
  for (final c in catalog) {
    final codes = c.spec.compositeOf;
    if (c.spec.group != FeatureSpecGroupEnum.composite || codes == null || codes.isEmpty) continue;
    final parts = [
      for (final code in codes)
        () {
          final rows = features.where((v) => v.featureCode == code).toList();
          final v = rows.isEmpty ? null : _best(rows);
          return (
            code: code,
            title: v?.title ?? titles[code] ?? code,
            status: v == null ? MatchStatus.unknown : _status(v),
            unitLabel: v?.unitLabel ?? '',
            confidence: (v?.confidence ?? 0).toDouble(),
          );
        }(),
    ];
    // сценарий без единого известного значения — шум: не показываем
    if (parts.any((p) => p.status != MatchStatus.unknown)) {
      out.add(HotelScenario(title: c.spec.titleRu, parts: parts));
    }
  }
  return out;
}

/// Лучшая строка признака: «есть» бьёт «нет», любое значение бьёт «нет данных».
FeatureValueView _best(List<FeatureValueView> rows) =>
    rows.reduce((a, b) => _rank(a) >= _rank(b) ? a : b);

int _rank(FeatureValueView v) => switch (_status(v)) {
  MatchStatus.match => 3,
  MatchStatus.conflict => 2,
  MatchStatus.unknown => 1,
  MatchStatus.mismatch => 0,
};

MatchStatus _status(FeatureValueView v) {
  if (v.status == FeatureValueStatusEnum.conflict) return MatchStatus.conflict;
  final value = v.value?.value;
  if (value == null || v.status == FeatureValueStatusEnum.unknown) return MatchStatus.unknown;
  return value == false ? MatchStatus.mismatch : MatchStatus.match;
}

/// Панель «Сценарии» на экране отеля: строка на сценарий, плашка на часть.
class ScenarioPanel extends StatelessWidget {
  const ScenarioPanel({required this.features, required this.catalog, super.key});

  final List<FeatureValueView> features;
  final List<FeatureInfo> catalog;

  @override
  Widget build(BuildContext context) {
    final scenarios = hotelScenarios(features, catalog);
    if (scenarios.isEmpty) return const SizedBox.shrink();
    return Panel(
      title: 'Сценарии',
      icon: groupIcon('composite'),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          for (final (i, s) in scenarios.indexed) ...[
            if (i > 0) const SizedBox(height: 12),
            _row(context, s),
          ],
        ],
      ),
    );
  }

  Widget _row(BuildContext context, HotelScenario s) => Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      Text(
        '${s.title} · ${s.matched} из ${s.parts.length}',
        style: sans(size: 14, weight: FontWeight.w600),
      ),
      const SizedBox(height: 6),
      Wrap(
        spacing: 6,
        runSpacing: 6,
        children: [
          for (final p in s.parts)
            FeaturePill(
              icon: featureIcon(p.code),
              text: p.title,
              status: p.status,
              tooltip: _tooltip(p),
            ),
        ],
      ),
    ],
  );

  String _tooltip(ScenarioPartView p) {
    final where = p.unitLabel.isEmpty ? '' : ' · ${p.unitLabel}';
    return '${p.title}$where · уверенность ${confidenceWord(p.confidence)} (${confidencePercent(p.confidence)})';
  }
}
