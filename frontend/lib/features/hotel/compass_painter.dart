import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:flutter/semantics.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/details.dart';
import 'package:odin_app/core/labels.dart';
import 'package:odin_app/features/hotel/compass_model.dart';
import 'package:odin_app/features/hotel/feature_summary.dart';
import 'package:odin_app/widgets/status_mark.dart';

const _labelBand = 26.0;
const _gapDeg = 1.5;
const _noFacade = Color(0xFFF0F0F0);

/// Заливка сектора по слою: цвет или штриховка (нет данных).
({Color color, bool hatch}) sectorStyle(CompassLayer layer, SideData? side) {
  if (side == null) return (color: _noFacade, hatch: false);
  final v = side.of(layer);
  if (v == null || isUnknown(v)) return (color: Palette.surface, hatch: true);
  if (v.value!.value != true) {
    return (color: layer == CompassLayer.quiet ? Palette.redTint : Palette.line, hatch: false);
  }
  final share = plain(v.details)['share'];
  final alpha = share is num ? (0.4 + share * 0.6).clamp(0.4, 1.0) : 0.9;
  return switch (layer) {
    CompassLayer.sea => (color: Palette.blue.withValues(alpha: alpha), hatch: false),
    CompassLayer.sunset => (color: Palette.sunset, hatch: false),
    CompassLayer.quiet => (color: Palette.greenInk.withValues(alpha: 0.6), hatch: false),
  };
}

/// Круг на 8 секторов, север сверху; в центре — здание.
class CompassPainter extends CustomPainter {
  CompassPainter({required this.layer, required this.sides, required this.selected});

  final CompassLayer layer;
  final Map<String, SideData> sides;
  final String? selected;

  static double _outer(Size s) => s.width / 2 - _labelBand;
  static double _inner(Size s) => _outer(s) * 0.4;

  static Path sector(Size s, int i) {
    final c = s.center(Offset.zero);
    final a0 = (i * 45 - 90 - 22.5 + _gapDeg) * math.pi / 180;
    const sweep = (45 - 2 * _gapDeg) * math.pi / 180;
    return Path()
      ..arcTo(Rect.fromCircle(center: c, radius: _outer(s)), a0, sweep, true)
      ..arcTo(Rect.fromCircle(center: c, radius: _inner(s)), a0 + sweep, -sweep, false)
      ..close();
  }

  /// Сторона света под точкой касания или null.
  static String? sideAt(Size s, Offset p) {
    final d = p - s.center(Offset.zero);
    if (d.distance < _inner(s) * 0.6 || d.distance > s.width / 2) return null;
    final bearing = (math.atan2(d.dx, -d.dy) * 180 / math.pi + 360) % 360;
    return sideOrder[((bearing + 22.5) / 45).floor() % 8];
  }

  @override
  void paint(Canvas canvas, Size size) {
    for (var i = 0; i < 8; i++) {
      _fill(canvas, sector(size, i), sectorStyle(layer, sides[sideOrder[i]]));
    }
    final sel = sideOrder.indexOf(selected ?? '');
    if (sel >= 0) {
      canvas.drawPath(
        sector(size, sel),
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 3
          ..color = Palette.ink,
      );
    }
    _building(canvas, size);
    for (var i = 0; i < 8; i++) {
      _label(canvas, size, i);
    }
  }

  void _fill(Canvas canvas, Path path, ({Color color, bool hatch}) style) {
    canvas.drawPath(path, Paint()..color = style.color);
    if (!style.hatch) return;
    canvas
      ..save()
      ..clipPath(path);
    paintHatch(canvas, path.getBounds(), Palette.ink3, step: 6);
    canvas.restore();
  }

  void _building(Canvas canvas, Size size) {
    final r = RRect.fromRectAndRadius(
      Rect.fromCenter(center: size.center(Offset.zero), width: 34, height: 34),
      const Radius.circular(4),
    );
    canvas
      ..drawRRect(r, Paint()..color = Palette.line)
      ..drawRRect(
        r,
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 2
          ..color = Palette.ink2,
      );
  }

  void _label(Canvas canvas, Size size, int i) {
    final side = sideOrder[i];
    final on = side == selected;
    final tp = TextPainter(
      text: TextSpan(
        text: sideShort(side),
        style: sans(
          size: 13,
          weight: on ? FontWeight.w700 : FontWeight.w500,
          color: on ? Palette.ink : (sides.containsKey(side) ? Palette.ink2 : Palette.ink3),
        ),
      ),
      textDirection: TextDirection.ltr,
    )..layout();
    final a = (i * 45 - 90) * math.pi / 180;
    final p = size.center(Offset.zero) + Offset.fromDirection(a, _outer(size) + 14);
    tp.paint(canvas, p - Offset(tp.width / 2, tp.height / 2));
  }

  @override
  bool shouldRepaint(CompassPainter oldDelegate) =>
      oldDelegate.layer != layer || oldDelegate.selected != selected || oldDelegate.sides != sides;

  @override
  SemanticsBuilderCallback get semanticsBuilder =>
      (size) => [
        for (var i = 0; i < 8; i++)
          if (sides[sideOrder[i]] case final s?)
            CustomPainterSemantics(
              key: ValueKey(s.side),
              rect: sector(size, i).getBounds(),
              properties: SemanticsProperties(
                label: sideSpoken(s),
                selected: s.side == selected,
                textDirection: TextDirection.ltr,
              ),
            ),
      ];

  @override
  bool shouldRebuildSemantics(CompassPainter oldDelegate) => shouldRepaint(oldDelegate);
}
