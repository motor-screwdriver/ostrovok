import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/core/icons.dart';
import 'package:odin_app/core/labels.dart';
import 'package:odin_app/features/hotelier/fact_row.dart';
import 'package:odin_app/features/hotelier/hotelier_providers.dart';
import 'package:odin_app/widgets/panel.dart';
import 'package:odin_app/widgets/states.dart';

/// Вкладка «Данные»: что система знает об отеле, по группам.
class FactsTab extends ConsumerWidget {
  const FactsTab({required this.hotelId, super.key});

  final String hotelId;

  @override
  Widget build(BuildContext context, WidgetRef ref) => ref
      .watch(factsProvider(hotelId))
      .when(
        skipLoadingOnReload: true,
        loading: () => const Skeleton(lines: 4, label: 'Загружаем данные'),
        error: (e, _) => ErrorView(error: e, onRetry: () => ref.invalidate(factsProvider(hotelId))),
        data: (list) => list.isEmpty
            ? const EmptyView(
                icon: Icons.inventory_2_outlined,
                title: 'Данных пока нет',
                text: 'Система ещё ничего не знает об этом отеле',
              )
            : ListView(
                padding: const EdgeInsets.all(16),
                children: [
                  for (final g in _orderedGroups(list)) ...[
                    Panel(
                      title: groupLabel(g.key),
                      icon: groupIcon(g.key),
                      child: Column(
                        children: [
                          for (var i = 0; i < g.value.length; i++) ...[
                            if (i > 0) const Divider(),
                            FactRow(
                              key: ValueKey('${g.value[i].featureCode}/${g.value[i].unitId}'),
                              hotelId: hotelId,
                              view: g.value[i],
                            ),
                          ],
                        ],
                      ),
                    ),
                    const SizedBox(height: 12),
                  ],
                ],
              ),
      );
}

/// Известные группы по порядку экрана отеля, неизвестные — в конец (раньше пропадали).
List<MapEntry<String, List<FeatureValueView>>> _orderedGroups(List<FeatureValueView> facts) {
  final by = <String, List<FeatureValueView>>{};
  for (final f in facts) {
    by.putIfAbsent(f.group, () => []).add(f);
  }
  final known = groupOrder.where(by.containsKey);
  final rest = by.keys.where((k) => !groupOrder.contains(k));
  return [
    for (final k in [...known, ...rest]) MapEntry(k, by[k]!),
  ];
}
