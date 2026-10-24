import 'dart:math' as math;

import 'package:flutter/widgets.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:latlong2/latlong.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/widgets/map_parts.dart';

const _pinW = 36.0;
const _pinH = 30.0;

/// Разводит близкие метки: точки, попавшие друг на друга в пикселях, сдвигаются по кольцу вокруг исходной.
/// Возвращает сдвиг в пикселях для каждой точки (в том же порядке); первые в списке остаются на месте.
List<Offset> spreadPoints(List<Offset> pts) {
  const steps = [
    Offset(_pinW, 0), Offset(-_pinW, 0), Offset(0, -_pinH), Offset(0, _pinH), //
    Offset(_pinW, -_pinH), Offset(-_pinW, -_pinH), Offset(_pinW, _pinH), Offset(-_pinW, _pinH),
    Offset(2 * _pinW, 0), Offset(-2 * _pinW, 0),
  ];
  bool clash(Offset a, Offset b) => (a.dx - b.dx).abs() < _pinW && (a.dy - b.dy).abs() < _pinH;
  final placed = <Offset>[];
  final shifts = <Offset>[];
  for (final p in pts) {
    final free = [
      Offset.zero,
      ...steps,
    ].firstWhere((s) => !placed.any((q) => clash(q, p + s)), orElse: () => Offset.zero);
    placed.add(p + free);
    shifts.add(free);
  }
  return shifts;
}

/// Слой меток отелей: на каждом масштабе пересчитывает сдвиги, чтобы метки 10/5/3 не налезали.
class HotelPins extends StatelessWidget {
  const HotelPins({required this.hotels, super.key, this.focusedId, this.onSelect});

  final List<HotelSummary> hotels;
  final String? focusedId;
  final ValueChanged<String>? onSelect;

  @override
  Widget build(BuildContext context) {
    final camera = MapCamera.of(context);
    final all = [
      for (final (i, h) in hotels.indexed)
        (h: h, n: i + 1, ll: LatLng(h.lat.toDouble(), h.lon.toDouble())),
    ];
    final px = [
      for (final e in all)
        () {
          final p = camera.project(e.ll);
          return Offset(p.x, p.y);
        }(),
    ];
    final shift = spreadPoints(px);
    final items = [
      for (final (i, e) in all.indexed) (e: e, ll: _moved(camera, px[i], shift[i], e.ll)),
    ]..sort((a, b) => (a.e.h.id == focusedId ? 1 : 0) - (b.e.h.id == focusedId ? 1 : 0));
    return MarkerLayer(
      markers: [
        for (final it in items)
          Marker(
            point: it.ll,
            width: 48,
            height: 44,
            child: MapPin(
              number: it.e.n,
              name: it.e.h.name,
              focused: it.e.h.id == focusedId,
              onTap: onSelect == null ? null : () => onSelect!(it.e.h.id),
            ),
          ),
      ],
    );
  }

  static LatLng _moved(MapCamera camera, Offset p, Offset s, LatLng orig) =>
      s == Offset.zero ? orig : camera.unproject(math.Point<double>(p.dx + s.dx, p.dy + s.dy));
}
