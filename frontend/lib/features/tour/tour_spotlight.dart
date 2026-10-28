import 'package:flutter/material.dart';
import 'package:odin_app/app/theme.dart';

/// Затемнение с вырезом вокруг элемента и мягко пульсирующей рамкой. Вырез переезжает между
/// элементами за 450 мс (ease-out): глаз следит за движением и сразу находит, о чём речь.
class TourSpotlight extends StatefulWidget {
  const TourSpotlight({required this.hole, super.key});

  /// Элемент в координатах слоя; null — затемнение без выреза (агент ещё работает).
  final Rect? hole;

  @override
  State<TourSpotlight> createState() => _TourSpotlightState();
}

class _TourSpotlightState extends State<TourSpotlight> with TickerProviderStateMixin {
  late final _pulse = AnimationController(vsync: this, duration: const Duration(milliseconds: 1600))
    ..repeat();
  late final _move = AnimationController(vsync: this, duration: const Duration(milliseconds: 450))
    ..value = 1;
  late var _from = widget.hole;

  /// Где вырез сейчас: между прошлым и новым элементом. null с одной стороны — вырез растёт из точки
  /// (или сжимается в точку) в центре другого, а не из угла экрана, как у `Rect.lerp`.
  Rect? get _current => _lerp(_from, widget.hole);

  Rect? _lerp(Rect? a, Rect? b) =>
      Rect.lerp(a ?? _point(b), b ?? _point(a), Curves.easeOutQuart.transform(_move.value));

  static Rect? _point(Rect? r) =>
      r == null ? null : Rect.fromCenter(center: r.center, width: 0, height: 0);

  @override
  void didUpdateWidget(TourSpotlight old) {
    super.didUpdateWidget(old);
    if (old.hole == widget.hole) return;
    final jump = old.hole != null && widget.hole != null && _move.isCompleted && _near(old.hole!);
    _from = jump ? widget.hole : _currentFrom(old.hole);
    if (!jump) _move.forward(from: 0);
  }

  /// Элемент чуть сдвинулся (список прокрутился) — двигаем вырез вместе с ним, без анимации.
  bool _near(Rect r) =>
      (r.center - widget.hole!.center).distance < 24 && (r.width - widget.hole!.width).abs() < 24;

  Rect? _currentFrom(Rect? oldHole) => _lerp(_from, oldHole);

  @override
  void dispose() {
    _pulse.dispose();
    _move.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => AnimatedBuilder(
    animation: Listenable.merge([_pulse, _move]),
    builder: (_, _) => CustomPaint(
      size: Size.infinite,
      painter: _SpotlightPainter(hole: _current, pulse: _pulse.value),
    ),
  );
}

class _SpotlightPainter extends CustomPainter {
  const _SpotlightPainter({required this.hole, required this.pulse});

  final Rect? hole;
  final double pulse;

  static const _dim = Color(0xB3101418);

  @override
  void paint(Canvas canvas, Size size) {
    final h = hole;
    final screen = Offset.zero & size;
    if (h == null || h.isEmpty) {
      canvas.drawRect(screen, Paint()..color = _dim);
      return;
    }
    final cut = RRect.fromRectAndRadius(h.inflate(6), const Radius.circular(14));
    canvas.drawPath(
      Path()
        ..fillType = PathFillType.evenOdd
        ..addRect(screen)
        ..addRRect(cut),
      Paint()..color = _dim,
    );
    // рамка «дышит»: расходится и тает, раз в 1,6 с
    final t = Curves.easeOutQuart.transform(pulse);
    canvas
      ..drawRRect(
        cut.inflate(2 + 8 * t),
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 2
          ..color = Palette.green.withValues(alpha: 1 - t),
      )
      ..drawRRect(
        cut,
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 2
          ..color = Palette.green,
      );
  }

  @override
  bool shouldRepaint(_SpotlightPainter old) => old.hole != hole || old.pulse != pulse;
}

/// Где встать реплике: под элементом, если влезает; иначе над ним; иначе у нижнего края. Нет элемента — по центру.
class TourBubbleLayout extends SingleChildLayoutDelegate {
  const TourBubbleLayout(this.hole);

  final Rect? hole;

  static const _gap = 16.0;
  static const _edge = 12.0;

  @override
  BoxConstraints getConstraintsForChild(BoxConstraints constraints) => BoxConstraints(
    maxWidth: (constraints.maxWidth - 2 * _edge).clamp(0, 440),
    maxHeight: constraints.maxHeight,
  );

  @override
  Offset getPositionForChild(Size size, Size childSize) {
    final (h, w, ch) = (hole, childSize.width, childSize.height);
    if (h == null) return Offset((size.width - w) / 2, (size.height - ch) / 2);
    final x = h.left.clamp(_edge, size.width - w - _edge);
    final below = h.bottom + _gap;
    if (below + ch <= size.height - _edge) return Offset(x, below);
    final above = h.top - _gap - ch;
    if (above >= _edge) return Offset(x, above);
    return Offset(x, size.height - ch - _edge);
  }

  @override
  bool shouldRelayout(TourBubbleLayout old) => old.hole != hole;
}
