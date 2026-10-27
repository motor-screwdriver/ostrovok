import 'package:built_collection/built_collection.dart';
import 'package:built_value/json_object.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/core/labels.dart';

/// BuiltMap из клиента → обычная Map.
Map<String, Object?> plain(BuiltMap<String, JsonObject?>? m) => {
  for (final e in (m ?? BuiltMap<String, JsonObject?>()).entries) e.key: e.value?.value,
};

const _species = {'dog': 'собаки', 'cat': 'кошки'};

/// Короткие пояснения из details: «с 5-го этажа», «апр — авг», «47 дБ».
List<String> detailParts(Map<String, Object?> d) {
  final parts = <String>[];
  if (d['knowledge_status'] == 'stale') parts.add('данные устарели');
  if (d['knowledge_status'] == 'test_data') parts.add('тестовый ответ, требуется подтверждение');
  if (d['knowledge_status'] == 'dates_not_collected') parts.add('на эти даты нет данных');
  if (d['map_layer_absent'] == true) parts.add('заведения досуга не шумят');
  void add(String key, String Function(Object v) f) {
    final v = d[key];
    if (v != null && v != '' && !(v is List && v.isEmpty)) parts.add(f(v));
  }

  add('from_floor', (v) => (v as num) <= 0 ? 'с любого этажа' : 'с $v-го этажа');
  add('months', (v) => formatMonths((v as List).cast<num>().map((e) => e.toInt()).toList()));
  add('db', (v) => '${formatNumber(v as num)} дБ');
  add('distance_m', (v) => formatDistance(v as num));
  add('share', (v) => 'видно ${confidencePercent(v as num)}');
  add('species', (v) => (v as List).map((s) => _species[s] ?? '$s').join(', '));
  add('max_weight_kg', (v) => 'до ${formatNumber(v as num)} кг');
  add('fee_eur_per_night', (v) => '${formatNumber(v as num)} € за ночь');
  add('category', (v) => '$v');
  add('crosses_major_road', (v) => v == true ? 'через магистраль' : 'без магистралей');
  return parts;
}

/// «0 дБ» с map_layer_absent — не измерение, а отсутствие источника шума: число прячем.
bool hidesQuantity(Map<String, Object?> d) => d['map_layer_absent'] == true;

/// Конфликт: «OSM: 3★, Реестр туризма Каталонии: 4★».
String conflictLine(Conflict c, {String? unit}) => c.values
    .map((v) => '${sourceLabel(v.source_)}: ${formatValue(v.value, unit: unit)}')
    .join(', ');

/// Что показать рядом с названием признака в выдаче: «44 дБ · с 5-го этажа · апр — авг».
String matchSummary(FeatureMatch m) {
  final d = plain(m.details);
  final parts = detailParts(d);
  final value = m.value?.value;
  if (value is! bool || parts.isEmpty && m.status != FeatureMatchStatusEnum.unknown) {
    if (value != null && !hidesQuantity(d)) {
      parts.insert(0, formatValue(value, unit: m.unit, code: m.featureCode));
    }
  }
  if (m.status == FeatureMatchStatusEnum.unknown && parts.isEmpty) parts.add('нет данных');
  final label = m.unitLabel;
  return [if (label != null && label.isNotEmpty) label, ...parts].join(' · ');
}
