/// Геометрия доказательств: секторы, лучи солнца, шум фасадов, маршрут, заслоны вида, изохрона. Всё из наблюдений.
library;

import 'dart:math' as math;

import 'package:latlong2/latlong.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/core/details.dart';
import 'package:odin_app/features/hotel/evidence_marks.dart';
import 'package:odin_app/features/hotel/feature_summary.dart';

export 'package:odin_app/features/hotel/evidence_marks.dart';

/// Длина луча, если доказательство не принесло свою (max_ray_m у инструмента видимости).
const fallbackRayM = 500.0;

/// Сектор у инструмента видимости — 5 км, в карточке рисуем направление: режем до читаемого.
const sectorCapM = 1200.0;

/// Длина луча солнца: направление важнее расстояния, горизонт всё равно за кадром.
const sunRayM = 420.0;

class EvidenceGeometry {
  const EvidenceGeometry({
    required this.center,
    this.facades = const [],
    this.sectors = const [],
    this.rays = const [],
    this.route = const [],
    this.routeTitle,
    this.routeRef,
    this.blockers = const [],
    this.isochrone = const [],
    this.isochroneTitle,
    this.isochroneRef,
  });

  final LatLng center;
  final List<FacadeMark> facades;
  final List<ViewSector> sectors;
  final List<SunRay> rays;
  final List<LatLng> route;

  /// Заголовок слоя маршрута — название признака («Пешком до пляжа»).
  final String? routeTitle;
  final EvidenceRef? routeRef;

  /// Здания, закрывающие вид; зона «15 минут пешком» (внешние кольца) и её заголовок.
  final List<Blocker> blockers;
  final List<List<LatLng>> isochrone;
  final String? isochroneTitle;
  final EvidenceRef? isochroneRef;

  /// Ни одного слоя: панель карты не показываем.
  bool get isEmpty =>
      sectors.isEmpty &&
      rays.isEmpty &&
      facades.isEmpty &&
      route.isEmpty &&
      blockers.isEmpty &&
      isochrone.isEmpty;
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
  for (final v in detail.features) {
    final unit = units[v.unitId];
    final evidence = _evidenceOf(v);
    final azimuth = asNum(evidence['facade_azimuth']) ?? unit?.azimuthDeg?.toDouble();
    if (unit?.level == UnitLevelEnum.facade && azimuth != null) {
      facades[v.unitId] = _mergeFacade(facades[v.unitId], v, azimuth);
    }
    if (isUnknown(v) || v.value?.value == null) continue;
    if (v.value!.value == true && azimuth != null && _sectorDeg(evidence) != null) {
      sectors.add(_sector(v, evidence, azimuth));
    }
    rays.addAll(_sunRays(center, evidence, v.value!.value == true, _refOf(v, 'azimuths')));
  }
  final zone = _isochroneOf(detail);
  final (route, routeTitle, routeRef) = _longestRoute(detail);
  return EvidenceGeometry(
    center: center,
    facades: facades.values.toList(),
    sectors: sectors,
    rays: rays,
    route: route,
    routeTitle: routeTitle,
    routeRef: routeRef,
    blockers: _blockersOf(detail),
    isochrone: zone.$1,
    isochroneTitle: zone.$2,
    isochroneRef: zone.$3,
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
  rayM: math.min(asNum(evidence['max_ray_m']) ?? fallbackRayM, sectorCapM),
  ref: _refOf(v, 'sector_deg'),
);

double? _sectorDeg(Map<String, Object?> evidence) => asNum(evidence['sector_deg']);

List<SunRay> _sunRays(
  LatLng center,
  Map<String, Object?> evidence,
  bool visible,
  EvidenceRef? ref,
) {
  if (!visible) return const [];
  return [
    for (final e in asMap(evidence['azimuths']).entries)
      if (int.tryParse(e.key) case final month?)
        if (asNum(e.value) case final azimuth?)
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
  final coords = asMap(evidence['route_geometry'])['coordinates'];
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
    final params = asMap(o.evidence.value);
    if (!params.containsKey(key)) continue;
    // координаты не показываем — остальное да
    const ['route_geometry', 'isochrone_geometry', 'blockers'].forEach(params.remove);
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

/// Самый подробный маршрут среди признаков: точки, заголовок, наблюдение.
(List<LatLng>, String?, EvidenceRef?) _longestRoute(HotelDetail detail) {
  var best = (const <LatLng>[], null as String?, null as EvidenceRef?);
  for (final v in detail.features) {
    if (isUnknown(v) || v.value?.value == null) continue;
    final (points, ref) = _routeOf(_evidenceOf(v), _refOf(v, 'route_geometry'));
    if (points.length > best.$1.length) best = (points, v.title, ref);
  }
  return best;
}

List<Blocker> _blockersOf(HotelDetail detail) => [
  for (final v in detail.features)
    if (!isUnknown(v)) ...parseBlockers(_evidenceOf(v), _refOf(v, 'blockers')),
];

/// Самая подробная зона «пешком» среди признаков: кольца, заголовок, наблюдение.
(List<List<LatLng>>, String?, EvidenceRef?) _isochroneOf(HotelDetail detail) {
  var best = (const <List<LatLng>>[], null as String?, null as EvidenceRef?);
  for (final v in detail.features) {
    final zone = parseIsochrone(_evidenceOf(v)['isochrone_geometry']);
    if (_vertices(zone) > _vertices(best.$1)) {
      best = (zone, v.title, _refOf(v, 'isochrone_geometry'));
    }
  }
  return best;
}

int _vertices(List<List<LatLng>> rings) => rings.fold(0, (n, r) => n + r.length);

/// Все доказательства наблюдений признака, слитые в один словарь (плоские ключи + вложенный params).
Map<String, Object?> _evidenceOf(FeatureValueView v) => {
  for (final o in v.observations)
    ...(o.method == ObservationMethodEnum.composite ? const {} : asMap(o.evidence.value)),
  for (final o in v.observations) ...asMap(asMap(o.evidence.value)['params']),
};
