/// Форматирование значений признаков, единиц, расстояний и уверенности (русская локаль).
library;

import 'package:built_value/json_object.dart';

String formatNumber(num n) {
  final fixed = n == n.roundToDouble() ? n.round().toString() : n.toStringAsFixed(1);
  return fixed.replaceAll('.', ',');
}

/// 450 → «450 м», 1240 → «1,2 км».
String formatDistance(num meters) =>
    meters < 1000 ? '${meters.round()} м' : '${formatNumber((meters / 100).round() / 10)} км';

String formatMinutes(num minutes) =>
    minutes < 60 ? '${minutes.round()} мин' : '${minutes ~/ 60} ч ${(minutes % 60).round()} мин';

/// Русское число + слово: plural(5, ('месяц', 'месяца', 'месяцев')) -> «5 месяцев».
String plural(int n, (String, String, String) forms) {
  final tail = n.abs() % 100;
  final word = tail >= 11 && tail <= 14
      ? forms.$3
      : switch (n.abs() % 10) {
          1 => forms.$1,
          2 || 3 || 4 => forms.$2,
          _ => forms.$3,
        };
  return '$n $word';
}

/// Безразмерные числа каталога, у которых в value_schema нет unit: единицу подставляем по коду.
const _counts = <String, (String, String, String)>{
  'bike_share_nearby': ('станция', 'станции', 'станций'),
  'city_wifi_nearby': ('точка', 'точки', 'точек'),
  'construction_nearby': ('стройка', 'стройки', 'строек'),
  'events_on_dates': ('событие', 'события', 'событий'),
  'floors': ('этаж', 'этажа', 'этажей'),
  'pedestrian_streets': ('улица', 'улицы', 'улиц'),
  'warm_sea_months': ('месяц', 'месяца', 'месяцев'),
};

/// Значение признака [code] без единицы в схеме: доли неба, число объектов, звёзды.
String? _byCode(String? code, num value) {
  final forms = _counts[code];
  if (forms != null) return plural(value.round(), forms);
  return switch (code) {
    'daylight' => '${(value * 100).round()} % неба',
    'street_canyon' =>
      value >= 1.5
          ? 'узкая улица'
          : value >= 0.5
          ? 'улица средней ширины'
          : 'широкая улица',
    'stars_official' || 'stars' => '${formatNumber(value)}★',
    _ => null,
  };
}

/// Значение с единицами из value_schema.unit; для безразмерных признаков — по [code].
String formatQuantity(num value, String? unit, {String? code}) => switch (unit) {
  'm' => formatDistance(value),
  'min' => formatMinutes(value),
  'dB' => '${formatNumber(value)} дБ',
  '★' => '${formatNumber(value)}★',
  'floors' => 'с ${value.round()}-го этажа',
  '1/km2' => '${formatNumber(value)} на км²',
  'km2' => '${formatNumber(value)} км²',
  null || '' => _byCode(code, value) ?? formatNumber(value),
  _ => '${formatNumber(value)} $unit',
};

/// Название признака без хвоста-единицы из каталога («Тёплое море: месяцев» -> «Тёплое море»).
String featureTitle(String title) => title.replaceFirst(RegExp(r':\s*месяцев$'), '');

/// Значения enum из каталога (качество воды, туристическая нагрузка) по-русски.
const _enumLabels = {
  'excellent': 'отличное',
  'good': 'хорошее',
  'sufficient': 'удовлетворительное',
  'poor': 'плохое',
  'low': 'низкая',
  'medium': 'средняя',
  'high': 'высокая',
  'very_high': 'очень высокая',
  'unknown': 'нет данных',
};

/// Скаляр признака (bool | number | string | null) → текст.
String formatValue(Object? value, {String? unit, String? code}) {
  final v = value is JsonObject ? value.value : value;
  return switch (v) {
    null => 'нет данных',
    true => 'да',
    false => 'нет',
    final num n => formatQuantity(n, unit, code: code),
    final String t => _enumLabels[t] ?? t,
    _ => v.toString(),
  };
}

/// Уверенность 0..1 → словесная оценка (для подписи рядом с полоской-шкалой).
String confidenceWord(num c) => c >= 0.75
    ? 'высокая'
    : c >= 0.5
    ? 'средняя'
    : c > 0
    ? 'низкая'
    : 'нет данных';

String confidencePercent(num c) => '${(c.clamp(0, 1) * 100).round()} %';

String formatDate(DateTime d) {
  final l = d.toLocal();
  String two(int x) => x.toString().padLeft(2, '0');
  return '${two(l.day)}.${two(l.month)}.${l.year}';
}

/// Мягкая дата для сводок: «20 окт 2026», без переклички с точными датами доказательств.
String formatDateShort(DateTime d) {
  final l = d.toLocal();
  return '${l.day} ${_monthsShort[l.month - 1]} ${l.year}';
}

const _monthsShort = [
  'янв', 'фев', 'мар', 'апр', 'май', 'июн', //
  'июл', 'авг', 'сен', 'окт', 'ноя', 'дек',
];

/// Короткое имя месяца по номеру (лучи солнца на карте: «июн», «дек»).
String monthShort(int m) => _monthsShort[(m - 1) % 12];

/// [4,5,6,7,8] -> «апр — авг»; через новый год [9..12,1..4] -> «сен — апр»; несмежные -> «янв, мар».
String formatMonths(List<int> months) {
  final m = months.map((e) => (e - 1) % 12 + 1).toSet().toList()..sort();
  if (m.isEmpty) return '';
  if (m.length == 12) return 'круглый год';
  String name(int i) => _monthsShort[i - 1];
  // начало серии — месяц, перед которым нет соседа; серия одна, если таких начал не больше одного
  final starts = m.where((x) => !m.contains(x == 1 ? 12 : x - 1)).toList();
  if (m.length > 2 && starts.length == 1) {
    final first = starts.first;
    final last = m.firstWhere((x) => !m.contains(x == 12 ? 1 : x + 1));
    return '${name(first)} — ${name(last)}';
  }
  return m.map(name).join(', ');
}

/// Первое предложение объяснения: в карточке и ленте показываем только его.
String firstSentence(String text) {
  final m = RegExp(r'^.*?[.!?](?=\s|$)', dotAll: true).firstMatch(text.trim());
  return m?.group(0) ?? text.trim();
}
