import 'dart:async';

import 'package:built_collection/built_collection.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/api/config.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/widgets/hotel_photo.dart';
import 'package:odin_app/widgets/net_image.dart';
import 'package:video_player/video_player.dart';

/// Медиа рилса на весь экран: видео (когда есть) или фото, листаемые тапами по половинам;
/// пусто — штриховка «данных нет». Автопрокрутки нет: лента сама двигается вперёд.
/// Видео с Commons — webm: играет в Chrome/Android; iOS Safari его не играет, остаётся фото.
/// Звук выключен: лентой листают подряд, внезапный звук недопустим.
class ReelMedia extends StatefulWidget {
  const ReelMedia({required this.videoUrl, required this.photos, required this.active, super.key});

  final String? videoUrl;
  final BuiltList<Media> photos;

  /// Рилс на видимой странице: только у него крутится слайдшоу и играет видео.
  final bool active;

  @override
  State<ReelMedia> createState() => _ReelMediaState();
}

/// Полноэкранный кадр: стандартное превью Commons 960 px вместо оригинала в мегабайты.
const _px = 960;

class _ReelMediaState extends State<ReelMedia> {
  VideoPlayerController? _video;
  bool _videoBroken = false;
  var _slide = 0;

  bool get _hasVideo => widget.videoUrl != null && !_videoBroken;

  @override
  void initState() {
    super.initState();
    unawaited(_prepareVideo());
  }

  @override
  void didUpdateWidget(covariant ReelMedia oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.active != widget.active) _playPause();
  }

  @override
  void dispose() {
    unawaited(_video?.dispose());
    super.dispose();
  }

  Future<void> _prepareVideo() async {
    final url = widget.videoUrl;
    if (url == null) return;
    final controller = VideoPlayerController.networkUrl(
      Uri.parse(gatewayUrl(url, pageOrigin: kIsWeb ? Uri.base : null)),
    );
    _video = controller;
    try {
      await controller.initialize();
    } on Object {
      // Битая ссылка или неподдерживаемый кодек: рилс остаётся слайдшоу.
      if (mounted) setState(() => _videoBroken = true);
      return;
    }
    await controller.setLooping(true);
    await controller.setVolume(0);
    if (!mounted) return;
    setState(() {});
    _playPause();
  }

  void _playPause() {
    final video = _video;
    if (video == null || !video.value.isInitialized) return;
    if (widget.active) {
      unawaited(video.play());
    } else {
      unawaited(video.pause());
    }
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _warmNext();
  }

  void _flip(int delta) {
    if (widget.photos.length < 2) return;
    setState(() => _slide = (_slide + delta) % widget.photos.length);
    _warmNext();
  }

  /// Следующий кадр скачивается, пока смотрят текущий: тап — и он уже на экране.
  void _warmNext() {
    if (widget.photos.length < 2) return;
    final next = photoUrls(widget.photos[(_slide + 1) % widget.photos.length], px: _px);
    precachePhotos(context, next.take(1), width: MediaQuery.sizeOf(context).width);
  }

  @override
  Widget build(BuildContext context) {
    final video = _video;
    return Semantics(
      label: _hasVideo
          ? 'Видео отеля, без звука'
          : 'Фото отеля: ${_slide + 1} из ${widget.photos.length}',
      child: Stack(
        fit: StackFit.expand,
        children: [
          const ColoredBox(color: Palette.ink),
          if (_hasVideo && video != null && video.value.isInitialized)
            _videoLayer(video)
          else if (widget.photos.isEmpty)
            const CustomPaint(painter: HatchPainter())
          else ...[
            _photo(),
            _tapZones(),
            if (widget.photos.length > 1) _progress(),
            _counter(),
          ],
          if (_hasVideo) _silentBadge(),
        ],
      ),
    );
  }

  /// Видео кропится до краёв (cover), пропорции сохраняются — как у шортсов.
  Widget _videoLayer(VideoPlayerController video) => FittedBox(
    fit: BoxFit.cover,
    clipBehavior: Clip.hardEdge,
    child: SizedBox(width: video.value.aspectRatio, height: 1, child: VideoPlayer(video)),
  );

  Widget _photo() => AnimatedSwitcher(
    duration: const Duration(milliseconds: 250),
    child: SizedBox.expand(
      key: ValueKey(widget.photos[_slide].url),
      child: NetImage(
        photoUrls(widget.photos[_slide], px: _px),
        fallback: const CustomPaint(painter: HatchPainter()),
      ),
    ),
  );

  Widget _tapZones() => Positioned.fill(
    child: Row(
      children: [
        Expanded(
          child: GestureDetector(onTap: () => _flip(-1), behavior: HitTestBehavior.translucent),
        ),
        Expanded(
          child: GestureDetector(onTap: () => _flip(1), behavior: HitTestBehavior.translucent),
        ),
      ],
    ),
  );

  Widget _progress() => Positioned(
    left: 12,
    right: 12,
    top: 10,
    child: Row(
      children: [
        for (var i = 0; i < widget.photos.length; i++)
          Expanded(
            child: Container(
              height: 3,
              margin: const EdgeInsets.symmetric(horizontal: 2),
              decoration: BoxDecoration(
                color: i == _slide ? Colors.white : Colors.white30,
                borderRadius: Radii.s,
              ),
            ),
          ),
      ],
    ),
  );

  /// Счётчик слайдов, в подсказке — автор и лицензия снимка.
  Widget _counter() {
    final m = widget.photos[_slide];
    final credit = [m.author, m.license].nonNulls.join(' · ');
    return Positioned(
      left: 12,
      top: 22,
      child: Tooltip(
        message: credit.isEmpty ? m.source_ : credit,
        child: Container(
          padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
          decoration: const BoxDecoration(color: Colors.white, borderRadius: Radii.s),
          child: Text(
            '${_slide + 1}/${widget.photos.length}',
            style: numeric(size: 12, weight: FontWeight.w700),
          ),
        ),
      ),
    );
  }

  Widget _silentBadge() => Positioned(
    top: 12,
    right: 12,
    child: Tooltip(
      message: 'Видео без звука',
      child: Container(
        padding: const EdgeInsets.all(8),
        decoration: const BoxDecoration(color: Colors.white, shape: BoxShape.circle),
        child: const Icon(Icons.volume_off_rounded, size: 18, color: Palette.ink2),
      ),
    ),
  );
}
