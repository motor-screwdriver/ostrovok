import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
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
                          for (final (i, same) in _byFeature(g.value).indexed) ...[
                            if (i > 0) const Divider(),
                            if (same.length == 1)
                              FactRow(
                                key: ValueKey('${same.first.featureCode}/${same.first.unitId}'),
                                hotelId: hotelId,
                                view: same.first,
                              )
                            else
                              _UnitsFact(hotelId: hotelId, views: same),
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

/// Строки одного признака подряд: «вид на море» по четырём фасадам — одна раскрываемая строка.
List<List<FeatureValueView>> _byFeature(List<FeatureValueView> facts) {
  final by = <String, List<FeatureValueView>>{};
  for (final f in facts) {
    by.putIfAbsent(f.featureCode, () => []).add(f);
  }
  return by.values.toList();
}

/// Признак по сторонам здания: в свёрнутом виде — итог («да у 2 из 4 сторон»), раскрытый — каждая сторона
/// со своими «подтвердить / исправить».
class _UnitsFact extends StatelessWidget {
  const _UnitsFact({required this.hotelId, required this.views});

  final String hotelId;
  final List<FeatureValueView> views;

  @override
  Widget build(BuildContext context) {
    final first = views.first;
    final yes = views.where((v) => v.value?.value == true).length;
    final yesNo = views.every((v) => v.value?.value is bool?);
    final conflicts = views.where((v) => v.hasConflict).length;
    return ExpansionTile(
      key: PageStorageKey('units-${first.featureCode}'),
      tilePadding: EdgeInsets.zero,
      shape: const Border(),
      collapsedShape: const Border(),
      leading: Icon(
        featureIcon(first.featureCode, group: first.group),
        size: 22,
        color: Palette.ink2,
      ),
      title: Text(first.title, style: Theme.of(context).textTheme.titleSmall),
      subtitle: Text(
        [
          if (!yesNo)
            '${views.length} сторон'
          else if (yes == 0)
            'нет ни с одной из ${views.length} сторон'
          else
            'да у $yes из ${views.length} сторон',
          if (conflicts > 0) 'расходятся: $conflicts',
        ].join(' · '),
        style: sans(size: 13, color: conflicts > 0 ? Palette.amber : Palette.ink2),
      ),
      childrenPadding: const EdgeInsets.only(left: 34),
      children: [
        for (final v in views)
          FactRow(
            key: ValueKey('${v.featureCode}/${v.unitId}'),
            hotelId: hotelId,
            view: v,
            unitTitle: true,
          ),
      ],
    );
  }
}
