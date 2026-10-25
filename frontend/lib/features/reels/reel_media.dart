import 'dart:async';

import 'package:built_collection/built_collection.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/gestures.dart';
import 'package:flutter/material.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/api/config.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/features/reels/reel_actions.dart';
import 'package:odin_app/widgets/hotel_photo.dart';
import 'package:odin_app/widgets/net_image.dart';
import 'package:video_player/video_player.dart';

/// Медиа рилса на весь экран: видео (когда есть) или фото, листаемые свайпом и тапами
/// по половинам; пусто — штриховка «данных нет». Автопрокрутки нет: лента сама двигается вперёд.
/// Двойной тап — лайк с сердцем (локально, без бекенда); одиночный тап ждёт 300 мс,
/// чтобы отличить его от двойного. Звук выключен: внезапный звук в ленте недопустим.

/// Устройства, которыми можно таскать фото: палец, мышь, стилус, тачпад.
const _dragDevices = {PointerDeviceKind.touch, PointerDeviceKind.mouse, PointerDeviceKind.stylus, PointerDeviceKind.trackpad};

/// Сколько ждём второй тап, прежде чем считать тап одиночным (листание слайда).
const _tapDelay = Duration(milliseconds: 300);

/// Кадр рилса: превью Commons 960 px через gateway-кэш вместо оригинала в мегабайты.
const _px = 960;

class ReelMedia extends StatefulWidget {
  const ReelMedia({required this.videoUrl, required this.photos, required this.active, this.onDoubleTapLike, super.key});

  final String? videoUrl;
  final BuiltList<Media> photos;

  /// Рилс на видимой странице: только у него играет видео.
  final bool active;

  /// Двойной тап по медиа: лайк отеля, сердце вспыхивает здесь же.
  final VoidCallback? onDoubleTapLike;

  @override
  State<ReelMedia> createState() => _ReelMediaState();
}

class _ReelMediaState extends State<ReelMedia> {
  VideoPlayerController? _video;
  bool _videoBroken = false;
  var _slide = 0;
  PageController? _photos;
  Offset? _down;
  DateTime? _lastTap; // предыдущий тап: новый быстрее 300 мс — это двойной, лайк
  Timer? _tapTimer;
  var _hearts = 0; // каждый лайк — новое сердце (ключ анимации)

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
  void didChangeDependencies() {
    super.didChangeDependencies();
    _warmNext();
  }

  @override
  void dispose() {
    _tapTimer?.cancel();
    _photos?.dispose();
    unawaited(_video?.dispose());
    super.dispose();
  }

  Future<void> _prepareVideo() async {
    final url = widget.videoUrl;
    if (url == null) return;
    // видео идёт через gateway: кэш nginx и один origin для web и приложения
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

  void _flip(int delta) {
    if (widget.photos.length < 2) return;
    final target = (_slide + delta) % widget.photos.length;
    _photos?.animateToPage(target, duration: const Duration(milliseconds: 300), curve: Curves.easeOut);
    setState(() => _slide = target);
  }

  /// Тап: второй подряд быстрее 300 мс — лайк с сердцем; иначе через паузу — листание.
  void _handleTap(double dx, double width) {
    final now = DateTime.now();
    final isDouble = _lastTap != null && now.difference(_lastTap!) < _tapDelay;
    _lastTap = now;
    _tapTimer?.cancel();
    if (isDouble) {
      _lastTap = null;
      widget.onDoubleTapLike?.call();
      setState(() => _hearts++);
      return;
    }
    if (_hasVideo || widget.photos.length < 2) return;
    _tapTimer = Timer(_tapDelay, () => _flip(dx > width / 2 ? 1 : -1));
  }

  /// Следующий кадр качается, пока смотрят текущий: свайп — и он уже на экране.
  void _warmNext() {
    if (widget.photos.length < 2) return;
    final next = photoUrls(widget.photos[(_slide + 1) % widget.photos.length], px: _px);
    precachePhotos(context, next.take(1), width: MediaQuery.sizeOf(context).width);
  }

  @override
  Widget build(BuildContext context) {
    final video = _video;
    return Semantics(
      label: _hasVideo ? 'Видео отеля, без звука' : 'Фото отеля: ${_slide + 1} из ${widget.photos.length}',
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
            if (widget.photos.length > 1) _progress(),
            _counter(),
          ],
          _tapZones(), // поверх всего: тапы и двойные тапы-лайки работают и на видео
          if (_hasVideo) _silentBadge(),
          if (_hearts > 0) HeartPop(key: ValueKey(_hearts)),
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

  /// Фото — горизонтальный PageView: свайп мышью и пальцем (вертикаль остаётся ленте).
  Widget _photo() {
    _photos ??= PageController();
    return ScrollConfiguration(
      // PageView по умолчанию не листается мышью — на ПК это главный способ
      behavior: ScrollConfiguration.of(context).copyWith(dragDevices: _dragDevices),
      child: PageView.builder(
        controller: _photos,
        itemCount: widget.photos.length,
        onPageChanged: (i) {
          setState(() => _slide = i);
          _warmNext();
        },
        itemBuilder: (context, i) => NetImage(
          photoUrls(widget.photos[i], px: _px),
          fallback: const CustomPaint(painter: HatchPainter()),
        ),
      ),
    );
  }

  /// Тап по половинам листает слайды, двойной — лайк. Listener, а не GestureDetector:
  /// raw-события не входят в жестовую арену и не глотают свайп у PageView под собой.
  Widget _tapZones() => Positioned.fill(
    child: LayoutBuilder(
      builder: (context, box) => Listener(
        behavior: HitTestBehavior.translucent,
        onPointerDown: (e) => _down = e.position,
        onPointerUp: (e) {
          final d = _down;
          if (d == null || (e.position - d).distance > 12) return;
          _handleTap(e.localPosition.dx, box.maxWidth);
        },
      ),
    ),
  );

  // ниже панели «назад / Список·Лента» (она лежит поверх кадра, 8 + 44 px)
  Widget _progress() => Positioned(
    left: 12,
    right: 12,
    top: 60,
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
      top: 70,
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
