/// Схема доказательств без тайлов (тесты, офлайн): та же геометрия, север сверху, масштаб ~1,2 км.
library;

import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:latlong2/latlong.dart' hide Path;
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/features/hotel/evidence_geometry.dart';
import 'package:odin_app/features/hotel/evidence_map_layers.dart';
import 'package:odin_app/features/hotel/evidence_map_proofs.dart';

class EvidenceScheme extends StatelessWidget {
  const EvidenceScheme({required this.geometry, this.hidden = const {}, super.key});

  final EvidenceGeometry geometry;
  final Set<LayerKind> hidden;

  @override
  Widget build(BuildContext context) =>
      CustomPaint(painter: _SchemePainter(geometry, hidden), size: Size.infinite);
}

/// Метры от центра в пиксели: x — на восток, y — на юг (ось экрана вниз).
Offset _offset(LatLng p, LatLng center) => Offset(
  (p.longitude - center.longitude) * 111320 * math.cos(center.latitude * math.pi / 180),
  -(p.latitude - center.latitude) * 111320,
);

class _SchemePainter extends CustomPainter {
  const _SchemePainter(this.geometry, this.hidden);

  final EvidenceGeometry geometry;
  final Set<LayerKind> hidden;

  @override
  void paint(Canvas canvas, Size size) {
    final c = Offset(size.width / 2, size.height / 2);
    final scale = math.min(size.width, size.height) / 1200; // схема покрывает ~1,2 км
    Offset at(LatLng p) => c + _offset(p, geometry.center) * scale;
    _isochrone(canvas, at);
    _sectors(canvas, at, c);
    canvas.drawCircle(c, 5, Paint()..color = Palette.blue); // сам отель
    _rays(canvas, at, c);
    _facades(canvas, at, c);
    _route(canvas, at);
    _blockers(canvas, at, c);
  }

  void _isochrone(Canvas canvas, Offset Function(LatLng p) at) {
    if (hidden.contains(LayerKind.isochrone)) return;
    for (final ring in geometry.isochrone) {
      final path = Path()..addPolygon([for (final p in ring) at(p)], true);
      canvas
        ..drawPath(path, Paint()..color = Palette.green.withValues(alpha: 0.12))
        ..drawPath(
          path,
          Paint()
            ..style = PaintingStyle.stroke
            ..color = Palette.green,
        );
    }
  }

  void _blockers(Canvas canvas, Offset Function(LatLng p) at, Offset c) {
    if (hidden.contains(LayerKind.blockers)) return;
    final paint = Paint()
      ..strokeWidth = 1.5
      ..color = blockerColor;
    for (final b in geometry.blockers) {
      canvas
        ..drawLine(c, at(b.point), paint)
        ..drawCircle(at(b.point), 4, paint);
    }
  }

  void _sectors(Canvas canvas, Offset Function(LatLng p) at, Offset c) {
    if (hidden.contains(LayerKind.sectors)) return;
    for (final (i, s) in geometry.sectors.indexed) {
      final color = sectorColor(i);
      final fill = Paint()..color = color.withValues(alpha: 0.12);
      final border = Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.2
        ..color = color;
      final path = Path()..moveTo(c.dx, c.dy);
      for (final p in s.polygon(geometry.center).skip(1)) {
        path.lineTo(at(p).dx, at(p).dy);
      }
      path.close();
      canvas
        ..drawPath(path, fill)
        ..drawPath(path, border);
    }
  }

  void _rays(Canvas canvas, Offset Function(LatLng p) at, Offset c) {
    if (hidden.contains(LayerKind.rays)) return;
    final paint = Paint()
      ..strokeWidth = 1.5
      ..color = Colors.orange;
    for (final ray in geometry.rays) {
      final end = at(ray.end);
      canvas
        ..drawLine(c, end, paint)
        ..drawCircle(end, 3, paint);
    }
  }

  void _facades(Canvas canvas, Offset Function(LatLng p) at, Offset c) {
    if (hidden.contains(LayerKind.facades)) return;
    for (final f in geometry.facades) {
      final p = at(destination(geometry.center, f.azimuth, 45));
      final line = Paint()
        ..strokeWidth = 2
        ..color = _markColor(f);
      canvas
        ..drawLine(c, p, line)
        ..drawCircle(p, 4, line);
    }
  }

  void _route(Canvas canvas, Offset Function(LatLng p) at) {
    if (hidden.contains(LayerKind.route) || geometry.route.length < 2) return;
    final dots = Paint()
      ..strokeWidth = 2.5
      ..color = Palette.green;
    for (final p in geometry.route) {
      canvas.drawCircle(at(p), 2.5, dots);
    }
  }

  Color _markColor(FacadeMark f) =>
      f.db == null ? Palette.ink3 : (f.quiet ? Palette.green : Colors.orange);

  @override
  bool shouldRepaint(_SchemePainter old) =>
      old.geometry != geometry || old.hidden.length != hidden.length;
}
