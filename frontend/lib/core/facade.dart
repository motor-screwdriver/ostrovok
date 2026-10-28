import 'package:odin_api/odin_api.dart';
import 'package:odin_app/core/details.dart';
import 'package:odin_app/core/format.dart';

/// Строка на стороне компаса фасадов; accent — вид/закат (закатный цвет только как маркер).
typedef FacadeLine = ({String text, bool accent});

String _floor(Map<String, Object?> d) {
  final f = d['from_floor'];
  return f is num && f > 0 ? ' с ${f.round()}-го этажа' : '';
}

/// Короткая сводка по признакам фасада: шум, вид, закат, этаж.
List<FacadeLine> facadeLines(Unit unit, Iterable<FeatureValueView> features) {
  final out = <FacadeLine>[];
  for (final f in features.where((f) => f.unitId == unit.id)) {
    final d = plain(f.details);
    final v = f.value?.value;
    final unknown = f.status == FeatureValueStatusEnum.unknown || v == null;
    out.add(switch (f.featureCode) {
      _ when unknown => (text: '${featureTitle(f.title)}: нет данных', accent: false),
      'quiet_side' => (
        text:
            '${v == true ? 'тихо' : 'шумно'}${d['db'] is num ? ', ${formatNumber(d['db']! as num)} дБ' : ''}',
        accent: false,
      ),
      'sea_view' => (text: v == true ? 'море${_floor(d)}' : 'моря не видно', accent: v == true),
      'sunset_view' => (text: v == true ? 'закат${_floor(d)}' : 'заката нет', accent: v == true),
      _ => (
        text:
            '${featureTitle(f.title)}: ${hidesQuantity(d) ? 'заведения досуга не шумят' : formatValue(v, unit: f.valueUnit, code: f.featureCode)}',
        accent: false,
      ),
    });
  }
  return out;
}

/// «этажи 1–8» для стороны.
String? floorRange(Unit u) {
  final a = u.floorFrom;
  final b = u.floorTo;
  if (a == null && b == null) return null;
  return a == b || b == null ? 'этаж $a' : 'этажи $a–$b';
}
