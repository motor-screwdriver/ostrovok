// Геометрия доказательств: секторы, лучи солнца, шум фасадов, маршрут — из наблюдений фикстуры
// с плоскими доказательствами, как их пишут инструменты (sector_deg, azimuths, route_geometry).
// Ловит: сектор не по тому фасаду, потерянные дБ, перепутанные оси lat/lon в маршруте.
import 'package:flutter_test/flutter_test.dart';
import 'package:latlong2/latlong.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/features/hotel/evidence_geometry.dart';
import 'package:odin_app/features/hotel/evidence_sheet.dart';

import '../support/fixtures.dart';

HotelDetail _detail() => fixtureOne<HotelDetail>('hotel_detail.json');

void _facadesAndSectors() {
  test('test_geometry_builds_facades_with_db_and_quiet_flags', () {
    final g = evidenceGeometry(_detail());

    expect(g.facades, hasLength(2));
    final byAzimuth = {for (final f in g.facades) f.azimuth: f};
    expect((byAzimuth[135]!.db, byAzimuth[135]!.quiet), (47, true));
    expect((byAzimuth[270]!.db, byAzimuth[270]!.quiet), (58, false));
  });

  test('test_geometry_sector_from_flat_evidence_with_capped_ray', () {
    final g = evidenceGeometry(_detail());

    // Вид на море = true на юго-востоке (135°); у инструмента sector_deg — полуугол.
    expect(g.sectors, hasLength(1));
    final s = g.sectors.single;
    expect(s.title, 'Вид на море');
    expect(s.azimuth, 135);
    expect(s.halfDeg, 60);
    expect(s.rayM, 1200); // 5 км из доказательства обрезаны до читаемого масштаба
    expect(s.ref?.tool, 'view.visibility');
    expect(s.ref?.source, 'dsm_view');
    final mid = s.polygon(g.center)[s.polygon(g.center).length ~/ 2];
    expect(mid.latitude, lessThan(g.center.latitude)); // юг
    expect(mid.longitude, greaterThan(g.center.longitude)); // восток
  });

  test('test_geometry_false_view_has_no_sector', () {
    final g = evidenceGeometry(_detail());

    // Вид на море = false на западном фасаде: клина быть не должно.
    expect(g.sectors.where((s) => s.azimuth == 270), isEmpty);
  });
}

void _raysRouteAndDestination() {
  test('test_geometry_sun_rays_from_month_azimuths', () {
    final g = evidenceGeometry(_detail());

    // Закат = true на западном фасаде: лучи на июнь и декабрь из evidence.azimuths.
    expect(g.rays, hasLength(2));
    final byMonth = {for (final r in g.rays) r.month: r};
    expect(byMonth.keys, {6, 12});
    expect(byMonth[6]!.azimuth, closeTo(302.4, 0.1));
    expect(byMonth[12]!.end.latitude, lessThan(g.center.latitude)); // закат — на юго-запад
    expect(byMonth[6]!.ref?.tool, 'view.sun_events');
  });

  test('test_geometry_route_from_number_feature', () {
    final g = evidenceGeometry(_detail());

    // «Пешком до пляжа» — число минут, маршрут всё равно рисуем: геометрия в доказательстве.
    expect(g.route, hasLength(6));
    expect(g.routeTitle, 'Пешком до пляжа');
    expect(g.routeRef?.tool, 'route.walk_route');
    expect(g.route.last.longitude, greaterThan(g.route.first.longitude)); // к морю на восток
    expect(g.isEmpty, isFalse);
  });

  test('test_destination_moves_east_for_azimuth_90', () {
    const start = LatLng(41, 2);

    final p = destination(start, 90, 1000);

    expect(p.latitude, closeTo(start.latitude, 1e-9));
    expect(p.longitude, greaterThan(start.longitude));
  });
}

void main() {
  _facadesAndSectors();
  _rose();
  _raysRouteAndDestination();
  _rayLabels();
}

/// Ярлык лучей — один на событие с диапазоном месяцев: концы соседних месяцев на карте сливаются.
void _rayLabels() {
  test('test_ray_label_month_span', () {
    SunRay m(int month) => SunRay(month: month, azimuth: 300, end: const LatLng(41, 2));

    expect(rayMonthSpan([m(5)]), 'май');
    expect(rayMonthSpan([m(4), m(5), m(6), m(7), m(8)]), 'апр–авг');
    expect(rayMonthSpan([m(7), m(5)]), 'май–июл'); // порядок лучей не важен
    expect(
      rayMonthSpan([for (var i = 1; i <= 12; i++) m(i), m(1)]),
      'круглый год',
    ); // дубликаты не мешают
  });
}

void _rose() {
  test('test_rose_maps_azimuth_to_short_side', () {
    // румб на плашке карты: куда смотрит сектор/фасад
    expect(rose(0), 'С');
    expect(rose(46), 'СВ');
    expect(rose(225), 'ЮЗ');
    expect(rose(350), 'С');
    expect(rose(-10), 'С'); // отрицательные азимуты не ломают подпись
  });
}
