/// Мелкие модели карты доказательств и их разбор: ссылка на наблюдение, заслоны вида, изохрона.
/// Разбор терпимый: чужой формат или мусор в доказательстве даёт пустой слой, а не ошибку.
library;

import 'dart:math' as math;

import 'package:built_value/json_object.dart';
import 'package:latlong2/latlong.dart';

/// Наблюдение, из которого выведен слой карты: «почему мы это показываем».
class EvidenceRef {
  const EvidenceRef({
    required this.tool,
    required this.source,
    required this.confidence,
    required this.observedAt,
    this.params = const {},
  });

  final String? tool;
  final String source;
  final num confidence;
  final DateTime observedAt;
  final Map<String, Object?> params;
}

/// Здание, которое первым закрывает линию взгляда из окна: высота DSM над уровнем моря и расстояние от фасада.
class Blocker {
  const Blocker({
    required this.point,
    required this.azimuth,
    required this.distanceM,
    required this.heightM,
    this.ref,
  });

  final LatLng point;
  final double azimuth;
  final double distanceM;
  final double heightM;
  final EvidenceRef? ref;
}

/// Заслоны из evidence.blockers: [{azimuth_deg, distance_m, height_m, lat, lon}, …]; без координат — пропуск.
List<Blocker> parseBlockers(Map<String, Object?> evidence, EvidenceRef? ref) {
  final raw = evidence['blockers'];
  if (raw is! List) return const [];
  return [
    for (final b in raw.map(asMap))
      if (asNum(b['lat']) case final lat?)
        if (asNum(b['lon']) case final lon?)
          Blocker(
            point: LatLng(lat, lon),
            azimuth: asNum(b['azimuth_deg']) ?? 0,
            distanceM: asNum(b['distance_m']) ?? 0,
            heightM: asNum(b['height_m']) ?? 0,
            ref: ref,
          ),
  ];
}

/// Внешние кольца изохроны из evidence.isochrone_geometry: GeoJSON Polygon / MultiPolygon [lon, lat].
/// # ponytail: дыры игнорируем — для зоны 15 минут пешком они не важны.
List<List<LatLng>> parseIsochrone(Object? geometry) {
  final g = asMap(geometry);
  final coords = g['coordinates'];
  if (coords is! List) return const [];
  final polygons = switch (g['type']) {
    'Polygon' => [coords],
    'MultiPolygon' => coords.whereType<List<dynamic>>().toList(),
    _ => const <List<dynamic>>[],
  };
  final rings = [
    for (final p in polygons)
      if (p.isNotEmpty && p.first is List) _ring(p.first as List<dynamic>),
  ];
  return [
    for (final r in rings)
      if (r.length >= 3) r,
  ];
}

List<LatLng> _ring(List<dynamic> ring) => [
  for (final c in ring)
    if (c is List && c.length >= 2 && c[0] is num && c[1] is num)
      LatLng((c[1] as num).toDouble(), (c[0] as num).toDouble()),
];

Map<String, Object?> asMap(Object? raw) => {
  if (raw is Map)
    for (final e in raw.entries) e.key.toString(): e.value,
};

double? asNum(Object? v) => v is num ? v.toDouble() : (v is JsonObject ? asNum(v.value) : null);

/// Точка на расстоянии метров по азимуту от севера, по часовой стрелке.
LatLng destination(LatLng start, double azimuthDeg, double meters) {
  final rad = azimuthDeg * math.pi / 180;
  final dLat = math.cos(rad) * meters / 111320;
  final dLon = math.sin(rad) * meters / (111320 * math.cos(start.latitude * math.pi / 180));
  return LatLng(start.latitude + dLat, start.longitude + dLon);
}

const _rose = ['С', 'СВ', 'В', 'ЮВ', 'Ю', 'ЮЗ', 'З', 'СЗ'];

/// Короткий румб по азимуту: плашка на карте сама говорит, куда смотрит сектор или фасад.
String rose(double azimuth) => _rose[((azimuth % 360 + 360) % 360 + 22.5) ~/ 45 % 8];
