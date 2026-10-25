import 'dart:math' as math;

import 'package:odin_api/odin_api.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/core/verification.dart';

enum RowKind { known, unknown, conflict }

/// Сводка по признаку для строки списка: значение, вид, уверенность, «могло устареть».
typedef RowSummary = ({String text, RowKind kind, num confidence, bool stale});

bool isUnknown(FeatureValueView v) =>
    (v.status == FeatureValueStatusEnum.unknown && !isAttested(v)) || v.value?.value == null;

bool isConflict(FeatureValueView v) => v.hasConflict || v.status == FeatureValueStatusEnum.conflict;

/// Короткое значение без подробностей: «да», «4 мин», «38 EAQI».
String shortValue(FeatureValueView v) => isUnknown(v)
    ? 'нет данных'
    : formatValue(v.value!.value, unit: v.valueUnit, code: v.featureCode);

RowSummary summarize(List<FeatureValueView> views) {
  final stale = views.any((v) => v.status == FeatureValueStatusEnum.stale);
  final known = views.where((v) => !isUnknown(v)).toList();
  num best(Iterable<FeatureValueView> l) => l.fold<num>(0, (a, v) => math.max(a, v.confidence));
  if (views.any(isConflict)) {
    return (text: 'расходятся', kind: RowKind.conflict, confidence: best(views), stale: stale);
  }
  if (known.isEmpty) {
    return (text: 'нет данных', kind: RowKind.unknown, confidence: 0, stale: stale);
  }
  return (
    text: _knownText(views, known),
    kind: RowKind.known,
    confidence: best(known),
    stale: stale,
  );
}

String _knownText(List<FeatureValueView> views, List<FeatureValueView> known) {
  if (views.length == 1) return shortValue(known.first);
  final values = known.map((v) => v.value!.value).toList();
  if (values.every((v) => v is bool)) {
    final yes = values.where((v) => v == true).length;
    if (yes == 0) return 'нет';
    if (yes == views.length) return 'да';
    return '$yes из ${views.length} ${views.first.level == 'facade' ? 'сторон' : 'зон'}';
  }
  final nums = values.whereType<num>().toList();
  if (nums.isEmpty) return shortValue(known.first);
  return formatValue(
    nums.reduce(math.min),
    unit: known.first.valueUnit,
    code: known.first.featureCode,
  );
}

/// Раскрытый список по сторонам: сначала значимые, одинаковые «нет» схлопнуты в одну строку.
({List<FeatureValueView> shown, List<FeatureValueView> collapsed}) splitUnits(
  List<FeatureValueView> views,
) {
  final no = views.where((v) => !isUnknown(v) && v.value!.value == false).toList();
  final collapsed = no;
  final rest = views.where((v) => !collapsed.contains(v)).toList();
  return (
    shown: [...rest.where((v) => !isUnknown(v)), ...rest.where(isUnknown)],
    collapsed: collapsed,
  );
}
