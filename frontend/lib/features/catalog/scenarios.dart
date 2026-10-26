/// Сценарии: составные признаки каталога (`group: composite`) как готовые запросы в одно нажатие.
library;

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/core/icons.dart';
import 'package:odin_app/features/catalog/catalog_providers.dart';

/// Сценарий каталога: заголовок, запрос-синоним и иконка. Всё из данных, ничего не зашито.
typedef Scenario = ({String code, String title, String query, IconData icon});

List<Scenario> scenariosOf(List<FeatureInfo> features) => [
  for (final f in features)
    if (f.spec.group == FeatureSpecGroupEnum.composite && (f.spec.compositeOf?.isNotEmpty ?? false))
      (
        code: f.spec.code,
        title: f.spec.titleRu,
        query: (f.spec.query?.synonymsRu?.isNotEmpty ?? false)
            ? f.spec.query!.synonymsRu!.first
            : f.spec.titleRu,
        icon: featureIcon(f.spec.code, group: 'composite'),
      ),
];

/// Чипы «Романтика», «Тихо с детьми»: нажатие отправляет запрос сценария как есть.
class ScenarioChips extends ConsumerWidget {
  const ScenarioChips({required this.onPick, super.key, this.scroll = false});

  final ValueChanged<String> onPick;

  /// Одна горизонтально прокручиваемая строка (узкий экран).
  final bool scroll;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final features = ref.watch(catalogProvider).asData?.value ?? const <FeatureInfo>[];
    final scenarios = scenariosOf(features);
    if (scenarios.isEmpty) return const SizedBox.shrink();
    final chips = [
      for (final s in scenarios)
        ActionChip(
          avatar: Icon(s.icon),
          label: Text(s.title),
          tooltip: s.query,
          onPressed: () => onPick(s.query),
        ),
    ];
    if (!scroll) return Wrap(spacing: 8, runSpacing: 8, children: chips);
    return SingleChildScrollView(
      scrollDirection: Axis.horizontal,
      child: Row(
        children: [
          for (final c in chips) Padding(padding: const EdgeInsets.only(right: 8), child: c),
        ],
      ),
    );
  }
}
