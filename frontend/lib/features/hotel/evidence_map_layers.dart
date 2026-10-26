/// Слои карты доказательств: тайлы города, секторы обзора, лучи солнца, фасады, маршрут.
library;

import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:latlong2/latlong.dart' hide Path;
import 'package:odin_app/api/config.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/features/hotel/evidence_geometry.dart';
import 'package:odin_app/widgets/map_parts.dart';

/// Какой слой карты переключается легендой.
enum LayerKind { sectors, rays, facades, route }

const _sectorColors = [Palette.blue, Colors.deepPurple, Colors.teal, Colors.pink];

Color sectorColor(int i) => _sectorColors[i % _sectorColors.length];

/// Карта с доказательствами; [onSheet] открывает доказательство слоя по тапу.
class EvidenceLayers extends StatelessWidget {
  const EvidenceLayers({
    required this.geometry,
    required this.hidden,
    required this.onSheet,
    super.key,
  });

  final EvidenceGeometry geometry;
  final Set<LayerKind> hidden;
  final void Function(String title, EvidenceRef? ref) onSheet;

  @override
  Widget build(BuildContext context) => FlutterMap(
    options: MapOptions(
      initialCenter: geometry.center,
      initialZoom: 15,
      initialCameraFit: _fit(),
      backgroundColor: Palette.page,
    ),
    children: [
      TileLayer(
        urlTemplate: basemapUrl(pageOrigin: kIsWeb ? Uri.base : null),
        retinaMode: RetinaMode.isHighDensity(context),
        userAgentPackageName: 'ru.odin.odin_app',
        maxNativeZoom: 18,
      ),
      if (!hidden.contains(LayerKind.sectors)) PolygonLayer(polygons: _sectors()),
      PolylineLayer(polylines: _lines()),
      MarkerLayer(
        markers: [
          ..._sectorLabels(),
          ..._rayLabels(),
          ..._facadeMarkers(),
          ..._routeEnd(),
          _hotelMarker(),
        ],
      ),
      const MapAttribution(),
    ],
  );

  CameraFit? _fit() {
    final pts = [
      if (!hidden.contains(LayerKind.route)) ...geometry.route,
      if (!hidden.contains(LayerKind.sectors))
        for (final s in geometry.sectors) destination(geometry.center, s.azimuth, s.rayM),
      if (!hidden.contains(LayerKind.rays))
        for (final r in geometry.rays) r.end,
      geometry.center,
    ];
    if (pts.length < 2) return null;
    return CameraFit.coordinates(coordinates: pts, padding: const EdgeInsets.all(36));
  }

  List<Polygon<LatLng>> _sectors() => [
    for (final (i, s) in geometry.sectors.indexed)
      Polygon(
        points: s.polygon(geometry.center),
        color: sectorColor(i).withValues(alpha: 0.14),
        borderColor: sectorColor(i),
        borderStrokeWidth: 1.5,
      ),
  ];

  List<Polyline<LatLng>> _lines() => [
    if (!hidden.contains(LayerKind.route) && geometry.route.length > 1)
      Polyline(
        points: geometry.route,
        strokeWidth: 3.5,
        color: Palette.green,
        pattern: StrokePattern.dashed(segments: const [7, 5]),
      ),
    if (!hidden.contains(LayerKind.rays))
      for (final ray in geometry.rays)
        Polyline(
          points: [geometry.center, ray.end],
          strokeWidth: 2,
          color: Colors.orange,
          pattern: StrokePattern.dashed(segments: const [5, 4]),
        ),
  ];

  List<Marker> _sectorLabels() => [
    if (!hidden.contains(LayerKind.sectors))
      for (final (i, s) in geometry.sectors.indexed)
        Marker(
          point: destination(geometry.center, s.azimuth, s.rayM * 0.7),
          width: 130,
          height: 28,
          child: _MapChip(
            label: s.title,
            color: sectorColor(i),
            onTap: () => onSheet(s.title, s.ref),
          ),
        ),
  ];

  List<Marker> _rayLabels() => [
    if (!hidden.contains(LayerKind.rays))
      for (final ray in geometry.rays)
        Marker(
          point: ray.end,
          width: 42,
          height: 24,
          child: _MapChip(
            label: monthShort(ray.month),
            color: Colors.orange,
            onTap: () => onSheet(rayTitle(ray), ray.ref),
          ),
        ),
  ];

  List<Marker> _facadeMarkers() => [
    if (!hidden.contains(LayerKind.facades))
      for (final f in geometry.facades)
        Marker(
          point: destination(geometry.center, f.azimuth, 45),
          width: 84,
          height: 30,
          child: _FacadeChip(mark: f, onTap: () => onSheet('Шум фасада ночью', f.ref)),
        ),
  ];

  List<Marker> _routeEnd() {
    if (hidden.contains(LayerKind.route) || geometry.route.length < 2) return const [];
    return [
      Marker(
        point: geometry.route.last,
        width: 40,
        height: 40,
        child: _MapChip(
          label: '',
          color: Palette.green,
          icon: Icons.flag_rounded,
          onTap: () => onSheet(geometry.routeTitle ?? 'Пешеходный маршрут', geometry.routeRef),
        ),
      ),
    ];
  }

  Marker _hotelMarker() => Marker(
    point: geometry.center,
    width: 36,
    height: 36,
    child: const Icon(Icons.location_on_rounded, color: Palette.blue, size: 36),
  );
}

String rayTitle(SunRay ray) => switch (ray.ref?.params['event']) {
  'sunset' => 'Закат из окна',
  'sunrise' => 'Рассвет над морем',
  _ => 'Солнце из окна',
};

/// Подпись на карте: маленькая плашка с цветной рамкой, тап раскрывает доказательство.
class _MapChip extends StatelessWidget {
  const _MapChip({required this.label, required this.color, this.icon, this.onTap});

  final String label;
  final Color color;
  final IconData? icon;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) => Center(
    child: GestureDetector(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
        decoration: BoxDecoration(
          color: Palette.surface,
          borderRadius: Radii.s,
          border: Border.all(color: color),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            if (icon != null)
              Icon(icon, size: 14, color: color)
            else
              Text(label, style: Theme.of(context).textTheme.bodySmall),
          ],
        ),
      ),
    ),
  );
}

class _FacadeChip extends StatelessWidget {
  const _FacadeChip({required this.mark, this.onTap});

  final FacadeMark mark;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    final color = mark.db == null ? Palette.ink2 : (mark.quiet ? Palette.green : Colors.orange);
    return Center(
      child: GestureDetector(
        onTap: onTap,
        child: Container(
          padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
          decoration: BoxDecoration(
            color: Palette.surface,
            borderRadius: Radii.s,
            border: Border.all(color: color),
          ),
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              Transform.rotate(
                angle: mark.azimuth * 3.14159265 / 180,
                child: Icon(Icons.navigation_rounded, size: 14, color: color),
              ),
              if (mark.db != null) ...[
                const SizedBox(width: 3),
                Text(
                  '${formatNumber(mark.db!)} дБ',
                  style: numeric(size: 12, weight: FontWeight.w600),
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }
}
