/// Геометрия доказательств для карты: секторы обзора, азимуты солнца, шум фасадов, маршрут.
/// Всё выводится из наблюдений карточки отеля — данных хватает, отдельная ручка бэкенда не нужна.
library;

import 'dart:math' as math;

import 'package:built_value/json_object.dart';
import 'package:latlong2/latlong.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/core/details.dart';
import 'package:odin_app/features/hotel/feature_summary.dart';

/// Длина луча, если доказательство не принесло свою (max_ray_m у инструмента видимости).
const fallbackRayM = 500.0;

/// Сектор у инструмента видимости — 5 км, в карточке рисуем направление: режем до читаемого.
const sectorCapM = 1200.0;

/// Длина луча солнца: направление важнее расстояния, горизонт всё равно за кадром.
const sunRayM = 420.0;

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

class EvidenceGeometry {
  const EvidenceGeometry({
    required this.center,
    this.facades = const [],
    this.sectors = const [],
    this.rays = const [],
    this.route = const [],
    this.routeTitle,
    this.routeRef,
  });

  final LatLng center;
  final List<FacadeMark> facades;
  final List<ViewSector> sectors;
  final List<SunRay> rays;
  final List<LatLng> route;

  /// Заголовок слоя маршрута — название признака («Пешком до пляжа»).
  final String? routeTitle;
  final EvidenceRef? routeRef;

  /// Ни одного слоя: панель карты не показываем.
  bool get isEmpty => sectors.isEmpty && rays.isEmpty && facades.isEmpty && route.isEmpty;
}

/// Фасад: куда смотрит (азимут нормали) и шумно ли на нём ночью.
class FacadeMark {
  const FacadeMark({required this.azimuth, required this.quiet, this.db, this.ref});

  final double azimuth;
  final bool quiet;
  final num? db;
  final EvidenceRef? ref;
}

/// Сектор обзора: клин ±halfDeg от азимута фасада на расстояние rayM.
class ViewSector {
  const ViewSector({
    required this.title,
    required this.azimuth,
    required this.halfDeg,
    required this.rayM,
    this.ref,
  });

  final String title;
  final double azimuth;
  final double halfDeg;
  final double rayM;
  final EvidenceRef? ref;

  List<LatLng> polygon(LatLng center) => [
    center,
    for (var a = azimuth - halfDeg; a <= azimuth + halfDeg + 0.001; a += (halfDeg / 3).clamp(5, 30))
      destination(center, a, rayM),
  ];
}

/// Луч события солнца (закат/рассвет): месяц и азимут, куда оно уходит за горизонт.
class SunRay {
  const SunRay({required this.month, required this.azimuth, required this.end, this.ref});

  final int month;
  final double azimuth;
  final LatLng end;
  final EvidenceRef? ref;
}

/// Собирает слои из доказательств наблюдений: сектор — где есть sector_deg и значение true;
/// лучи — азимуты событий по месяцам (azimuths); маршрут — route_geometry любого признака-расстояния.
EvidenceGeometry evidenceGeometry(HotelDetail detail) {
  final center = LatLng(detail.hotel.lat.toDouble(), detail.hotel.lon.toDouble());
  final units = {for (final u in detail.units) u.id: u};
  final facades = <String, FacadeMark>{};
  final sectors = <ViewSector>[];
  final rays = <SunRay>[];
  var route = const <LatLng>[];
  String? routeTitle;
  EvidenceRef? routeRef;
  for (final v in detail.features) {
    final unit = units[v.unitId];
    final evidence = _evidenceOf(v);
    final azimuth = _num(evidence['facade_azimuth']) ?? unit?.azimuthDeg?.toDouble();
    if (unit?.level == UnitLevelEnum.facade && azimuth != null) {
      facades[v.unitId] = _mergeFacade(facades[v.unitId], v, azimuth);
    }
    if (isUnknown(v) || v.value?.value == null) continue;
    if (v.value!.value == true && azimuth != null && _sectorDeg(evidence) != null) {
      sectors.add(_sector(v, evidence, azimuth));
    }
    rays.addAll(_sunRays(center, evidence, v.value!.value == true, _refOf(v, 'azimuths')));
    final (points, ref) = _routeOf(evidence, _refOf(v, 'route_geometry'));
    if (points.length > route.length) {
      route = points;
      routeTitle = v.title;
      routeRef = ref;
    }
  }
  return EvidenceGeometry(
    center: center,
    facades: facades.values.toList(),
    sectors: sectors,
    rays: rays,
    route: route,
    routeTitle: routeTitle,
    routeRef: routeRef,
  );
}

/// Метка фасада накапливается по строкам: каждая дописывает тишину/дБ, кто раньше — источник.
FacadeMark _mergeFacade(FacadeMark? prev, FeatureValueView v, double azimuth) => FacadeMark(
  azimuth: azimuth,
  quiet: prev?.quiet ?? (!isUnknown(v) && v.value?.value == true),
  db: (plain(v.details)['db'] as num?) ?? prev?.db,
  ref: prev?.ref ?? _refOf(v, 'tool'),
);

ViewSector _sector(FeatureValueView v, Map<String, Object?> evidence, double azimuth) => ViewSector(
  title: v.title,
  azimuth: azimuth,
  // у инструмента видимости sector_deg — полуугол (HALF_VIEW_DEG), клин вдвое шире
  halfDeg: _sectorDeg(evidence)!,
  rayM: math.min(_num(evidence['max_ray_m']) ?? fallbackRayM, sectorCapM),
  ref: _refOf(v, 'sector_deg'),
);

double? _sectorDeg(Map<String, Object?> evidence) => _num(evidence['sector_deg']);

List<SunRay> _sunRays(
  LatLng center,
  Map<String, Object?> evidence,
  bool visible,
  EvidenceRef? ref,
) {
  if (!visible) return const [];
  return [
    for (final e in _map(evidence['azimuths']).entries)
      if (int.tryParse(e.key) case final month?)
        if (_num(e.value) case final azimuth?)
          SunRay(
            month: month,
            azimuth: azimuth,
            end: destination(center, azimuth, sunRayM),
            ref: ref,
          ),
  ];
}

/// Маршрут хранится у признака целиком в доказательстве: GeoJSON LineString [[lon, lat], …].
(List<LatLng>, EvidenceRef?) _routeOf(Map<String, Object?> evidence, EvidenceRef? ref) {
  final coords = _map(evidence['route_geometry'])['coordinates'];
  if (coords is! List || coords.length < 2) return (const [], null);
  return (
    [
      for (final c in coords)
        if (c is List && c.length >= 2) LatLng((c[1] as num).toDouble(), (c[0] as num).toDouble()),
    ],
    ref,
  );
}

/// Наблюдение, чьё доказательство содержит ключ (кто принёс слой).
EvidenceRef? _refOf(FeatureValueView v, String key) {
  for (final o in v.observations) {
    final params = _map(o.evidence.value);
    if (!params.containsKey(key)) continue;
    params.remove('route_geometry'); // координаты не показываем — остальное да
    return EvidenceRef(
      tool: params['tool']?.toString(),
      source: o.source_,
      confidence: o.confidence,
      observedAt: o.observedAt,
      params: params,
    );
  }
  return null;
}

/// Все доказательства наблюдений признака, слитые в один словарь (плоские ключи + вложенный params).
Map<String, Object?> _evidenceOf(FeatureValueView v) => {
  for (final o in v.observations)
    ...(o.method == ObservationMethodEnum.composite ? const {} : _map(o.evidence.value)),
  for (final o in v.observations) ..._map(_map(o.evidence.value)['params']),
};

Map<String, Object?> _map(Object? raw) => {
  if (raw is Map)
    for (final e in raw.entries) e.key.toString(): e.value,
};

double? _num(Object? v) => v is num ? v.toDouble() : (v is JsonObject ? _num(v.value) : null);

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
