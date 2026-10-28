import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/features/hotel/hotel_providers.dart';
import 'package:odin_app/widgets/net_image.dart';
import 'package:odin_app/widgets/status_mark.dart';

/// Фото отеля; нет фото или не загрузилось — штриховка (как «неизвестно»), без декоративных картинок.
class HotelPhoto extends StatelessWidget {
  const HotelPhoto({
    required this.url,
    required this.width,
    required this.height,
    this.hotelId,
    super.key,
  });

  final String? url;
  final String? hotelId;
  final double width;
  final double height;

  @override
  Widget build(BuildContext context) {
    final placeholder = HatchBox(width: width, height: height);
    final u = url;
    return ClipRRect(
      borderRadius: radius,
      child: u == null || u.isEmpty
          ? Semantics(label: 'Фото нет', child: placeholder)
          : NetImage(
              [u],
              width: width,
              height: height,
              semanticLabel: 'Фото отеля',
              fallback: placeholder,
              errorFallback: hotelId == null
                  ? null
                  : _AlternativePhoto(
                      hotelId: hotelId!,
                      failedUrl: u,
                      width: width,
                      height: height,
                    ),
            ),
    );
  }
}

/// Галерею запрашиваем только после ошибки главного фото, а не для всей выдачи.
class _AlternativePhoto extends ConsumerWidget {
  const _AlternativePhoto({
    required this.hotelId,
    required this.failedUrl,
    required this.width,
    required this.height,
  });

  final String hotelId;
  final String failedUrl;
  final double width;
  final double height;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final media = ref.watch(hotelProvider(hotelId)).asData?.value.media;
    final urls = media == null
        ? <String>[]
        : [for (final m in media) ...photoUrls(m).where((url) => url != failedUrl)];
    return NetImage(
      urls.toSet().toList(),
      width: width,
      height: height,
      semanticLabel: 'Фото отеля',
      fallback: HatchBox(width: width, height: height),
    );
  }
}

/// Штриховка «данных нет» на заданной площади (фото-плейсхолдер, пустой рилс).
class HatchBox extends StatelessWidget {
  const HatchBox({required this.width, required this.height, super.key});

  final double width;
  final double height;

  @override
  Widget build(BuildContext context) => SizedBox(
    width: width,
    height: height,
    child: const CustomPaint(painter: HatchPainter()),
  );
}

/// Тот же узор россыпью: рилс кладёт его на всю доступную площадь.
class HatchPainter extends CustomPainter {
  const HatchPainter();

  @override
  void paint(Canvas canvas, Size size) {
    canvas.drawRect(Offset.zero & size, Paint()..color = Palette.page);
    paintHatch(canvas, Offset.zero & size, Palette.line, step: 6);
  }

  @override
  bool shouldRepaint(HatchPainter old) => false;
}
