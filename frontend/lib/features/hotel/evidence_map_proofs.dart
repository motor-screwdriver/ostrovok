/// Слои-доказательства поверх карты: зона «15 минут пешком» и здания, закрывающие вид.
library;

import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:latlong2/latlong.dart' hide Path;
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/features/hotel/evidence_geometry.dart';
import 'package:odin_app/widgets/map_parts.dart';

const blockerColor = Color(0xFFD32F2F);

/// Изохрона — полупрозрачная зелёная область (того же цвета, что маршрут).
List<Polygon<LatLng>> isochronePolygons(EvidenceGeometry g) => [
  for (final ring in g.isochrone)
    Polygon(
      points: ring,
      color: Palette.green.withValues(alpha: 0.12),
      borderColor: Palette.green,
      borderStrokeWidth: 1.5,
    ),
];

/// Пунктир от отеля (фасада) к заслону.
List<Polyline<LatLng>> blockerLines(EvidenceGeometry g) => [
  for (final b in g.blockers)
    Polyline(
      points: [g.center, b.point],
      strokeWidth: 1.5,
      color: blockerColor,
      pattern: StrokePattern.dashed(segments: const [4, 4]),
    ),
];

List<Marker> blockerMarkers(EvidenceGeometry g, void Function(String, EvidenceRef?) onSheet) => [
  for (final b in g.blockers)
    Marker(
      point: b.point,
      width: 30,
      height: 24,
      child: MapChip(
        label: '',
        color: blockerColor,
        icon: Icons.apartment_rounded,
        onTap: () => onSheet('Здание закрывает вид: ${blockerCaption(b)}', b.ref),
      ),
    ),
];

/// «30 м на расстоянии 101 м»: высота здания над уровнем моря и расстояние от фасада.
String blockerCaption(Blocker b) =>
    '${formatDistance(b.heightM)} на расстоянии ${formatDistance(b.distanceM)}';
