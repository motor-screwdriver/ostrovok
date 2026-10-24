import 'package:flutter/material.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/widgets/status_mark.dart';

/// Фото отеля; нет фото или не загрузилось — штриховка (как «неизвестно»), без декоративных картинок.
class HotelPhoto extends StatelessWidget {
  const HotelPhoto({required this.url, required this.width, required this.height, super.key});

  final String? url;
  final double width;
  final double height;

  @override
  Widget build(BuildContext context) {
    final placeholder = SizedBox(
      width: width,
      height: height,
      child: CustomPaint(painter: _HatchPainter()),
    );
    final u = url;
    return ClipRRect(
      borderRadius: radius,
      child: u == null || u.isEmpty
          ? Semantics(label: 'Фото нет', child: placeholder)
          : Image.network(
              u,
              width: width,
              height: height,
              fit: BoxFit.cover,
              semanticLabel: 'Фото отеля',
              errorBuilder: (_, _, _) => placeholder,
              loadingBuilder: (_, child, p) => p == null ? child : placeholder,
            ),
    );
  }
}

class _HatchPainter extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    canvas.drawRect(Offset.zero & size, Paint()..color = Palette.page);
    paintHatch(canvas, Offset.zero & size, Palette.line, step: 6);
  }

  @override
  bool shouldRepaint(_HatchPainter old) => false;
}
