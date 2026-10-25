import 'dart:async';

import 'package:built_collection/built_collection.dart';
import 'package:flutter/gestures.dart';
import 'package:flutter/material.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/widgets/net_image.dart';

/// Устройства, которыми можно таскать карусель: палец, мышь, стилус, тачпад.
const _dragDevices = {PointerDeviceKind.touch, PointerDeviceKind.mouse, PointerDeviceKind.stylus, PointerDeviceKind.trackpad};

/// Карусель фото: крупный кадр на всю ширину панели, свайп по горизонтали.
class PhotoCarousel extends StatefulWidget {
  const PhotoCarousel({required this.photos, super.key});

  final BuiltList<Media> photos;

  @override
  State<PhotoCarousel> createState() => PhotoCarouselState();
}

class PhotoCarouselState extends State<PhotoCarousel> {
  static const _slideDuration = Duration(seconds: 4);

  final _controller = PageController();
  var _index = 0;
  Timer? _timer;

  @override
  void initState() {
    super.initState();
    _arm();
  }

  @override
  void dispose() {
    _timer?.cancel();
    _controller.dispose();
    super.dispose();
  }

  /// Слайд листается сам каждые 4 с; ручной свайп перезапускает отсчёт.
  void _arm() {
    _timer?.cancel();
    _timer = Timer.periodic(_slideDuration, (_) => _next());
  }

  void _next() {
    if (!mounted || widget.photos.length < 2) return;
    _controller.animateToPage(
      (_index + 1) % widget.photos.length,
      duration: const Duration(milliseconds: 350),
      curve: Curves.easeOut,
    );
  }

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      height: 220,
      child: Stack(
        children: [
          ScrollConfiguration(
            // PageView по умолчанию не листается мышью — на ПК это главный способ
            behavior: ScrollConfiguration.of(context).copyWith(dragDevices: _dragDevices),
            child: PageView.builder(
              controller: _controller,
              itemCount: widget.photos.length,
              onPageChanged: (i) {
                setState(() => _index = i);
                _arm();
              },
              itemBuilder: (context, i) => Padding(
                padding: const EdgeInsets.symmetric(horizontal: 2),
                child: ClipRRect(
                  borderRadius: Radii.m,
                  child: NetImage(
                    photoUrls(widget.photos[i], px: 960),
                    fallback: const ColoredBox(color: Palette.page),
                  ),
                ),
              ),
            ),
          ),
          Positioned(
            right: 12,
            bottom: 12,
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
              decoration: const BoxDecoration(color: Colors.white, borderRadius: Radii.s),
              child: Text(
                '${_index + 1}/${widget.photos.length}',
                style: numeric(size: 12, weight: FontWeight.w700),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
