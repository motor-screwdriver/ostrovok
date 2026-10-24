import 'package:odin_api/odin_api.dart';
import 'package:odin_app/core/labels.dart';

/// Подписи единиц значения по `unit_id`: «юго-восточный фасад» для фасадов, иначе `unit_label` из API.
/// Если подписи двух единиц совпали (два фасада с одной стороны), добавляем этажи или `unit_label`.
Map<String, String> unitNames(List<FeatureValueView> views, Map<String, Unit> units) {
  final base = {for (final v in views) v.unitId: _base(v, units[v.unitId])};
  final count = <String, int>{};
  for (final n in base.values) {
    count[n] = (count[n] ?? 0) + 1;
  }
  return {
    for (final v in views)
      v.unitId: count[base[v.unitId]]! > 1
          ? _distinct(v, units[v.unitId], base[v.unitId]!)
          : base[v.unitId]!,
  };
}

String _base(FeatureValueView v, Unit? u) {
  final side = u?.level == UnitLevelEnum.facade ? u?.facadeSide?.name : null;
  return side == null ? v.unitLabel : facadeLabel(side);
}

String _distinct(FeatureValueView v, Unit? u, String base) {
  final from = u?.floorFrom;
  final to = u?.floorTo;
  final floors = from == null || to == null ? '' : ' · эт. $from–$to';
  final extra = floors.isEmpty && v.unitLabel != base ? ' · ${v.unitLabel}' : floors;
  return '$base$extra';
}
