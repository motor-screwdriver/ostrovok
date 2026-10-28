import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter/scheduler.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_app/features/tour/tour_bubble.dart';
import 'package:odin_app/features/tour/tour_controller.dart';
import 'package:odin_app/features/tour/tour_spotlight.dart';
import 'package:odin_app/features/tour/tour_steps.dart';
import 'package:odin_app/features/tour/tour_target.dart';

/// Слой гайда поверх всего приложения: приглашение в углу или затемнение с «прожектором» на элементе
/// и репликой гида рядом. Прожектор плавно переезжает между элементами, страница под ним живая.
class TourLayer extends ConsumerStatefulWidget {
  const TourLayer({required this.location, super.key});

  final String location;

  @override
  ConsumerState<TourLayer> createState() => _TourLayerState();
}

class _TourLayerState extends ConsumerState<TourLayer> with TickerProviderStateMixin {
  late final Ticker _ticker = createTicker((_) => _track());
  Rect? _hole;
  VoidCallback? _primary; // главная кнопка текущей реплики: её жмут Enter и →
  int? _revealed; // шаг, к элементу которого уже прокрутили

  @override
  void initState() {
    super.initState();
    HardwareKeyboard.instance.addHandler(_onKey);
    WidgetsBinding.instance.addPostFrameCallback((_) => _boot());
  }

  @override
  void dispose() {
    HardwareKeyboard.instance.removeHandler(_onKey);
    _ticker.dispose();
    super.dispose();
  }

  /// `?tour=1` в адресе — сразу гайд (ссылка для жюри и демо); иначе приглашение новичку на главной.
  void _boot() {
    final forced = kIsWeb && Uri.base.queryParameters['tour'] == '1';
    if (forced) return _start();
    if (widget.location == '/') unawaited(ref.read(tourProvider.notifier).offerIfNew());
  }

  void _start() {
    if (widget.location != '/') context.go('/');
    ref.read(tourProvider.notifier).start();
  }

  /// Каждый кадр, пока идёт гайд: где сейчас элемент шага (выдача грузится, список едет).
  void _track() {
    final step = ref.read(tourProvider).step;
    if (step == null || !mounted) return;
    final target = tourSteps[step].target;
    final rect = tourTargetRect(target, context.findRenderObject());
    if (rect != null && _revealed != step) {
      _revealed = step;
      revealTourTarget(target);
    }
    if (_moved(rect)) setState(() => _hole = rect);
  }

  bool _moved(Rect? r) {
    final h = _hole;
    if (r == null || h == null) return r != h;
    return (r.topLeft - h.topLeft).distance > .5 ||
        (r.width - h.width).abs() + (r.height - h.height).abs() > .5;
  }

  bool _onKey(KeyEvent e) {
    if (e is! KeyDownEvent || !ref.read(tourProvider).active) return false;
    final tour = ref.read(tourProvider.notifier);
    switch (e.logicalKey) {
      case LogicalKeyboardKey.escape:
        tour.finish();
      case LogicalKeyboardKey.arrowLeft:
        tour.back();
      case LogicalKeyboardKey.enter || LogicalKeyboardKey.arrowRight:
        _primary?.call();
      default:
        return false;
    }
    return true;
  }

  @override
  Widget build(BuildContext context) {
    ref.listen(tourProvider, (_, s) {
      if (s.active && !_ticker.isActive) _ticker.start();
      if (!s.active && _ticker.isActive) _ticker.stop();
    });
    final tour = ref.watch(tourProvider);
    if (tour.offer) return _offer();
    final step = tour.step;
    if (step == null) return const SizedBox.shrink();
    return Stack(
      children: [
        Positioned.fill(
          child: GestureDetector(
            behavior:
                HitTestBehavior.opaque, // пока идёт гайд, страница смотрится, но не нажимается
            onTap: () {},
            child: TourSpotlight(hole: _hole),
          ),
        ),
        Positioned.fill(
          child: CustomSingleChildLayout(
            delegate: _BubbleLayout(_hole),
            child: _swap(step, _bubble(step)),
          ),
        ),
      ],
    );
  }

  Widget _bubble(int step) {
    final s = tourSteps[step];
    final tour = ref.read(tourProvider.notifier);
    final waiting = _hole == null && s.waiting != null;
    final last = s.action == TourAction.finish;
    _primary = waiting
        ? null
        : switch (s.action) {
            TourAction.example => () => unawaited(tour.runExample()),
            TourAction.next => tour.next,
            TourAction.finish => tour.finish,
          };
    return TourBubble(
      text: waiting ? s.waiting! : s.text,
      button: s.button,
      waiting: waiting,
      step: last ? null : step,
      total: tourCounted,
      skip: last ? '' : 'Пропустить',
      onSkip: tour.finish,
      onPrimary: _primary ?? () {},
    );
  }

  /// Смена реплики: старая тает, новая всплывает снизу (ease-out, без пружин).
  Widget _swap(Object key, Widget child) => AnimatedSwitcher(
    duration: const Duration(milliseconds: 320),
    switchInCurve: Curves.easeOutQuart,
    transitionBuilder: (child, a) => FadeTransition(
      opacity: a,
      child: SlideTransition(
        position: Tween(begin: const Offset(0, .08), end: Offset.zero).animate(a),
        child: child,
      ),
    ),
    child: KeyedSubtree(key: ValueKey(key), child: child),
  );

  /// Приглашение: облачко в углу, страница доступна — решает человек.
  Widget _offer() {
    final tour = ref.read(tourProvider.notifier);
    final size = MediaQuery.sizeOf(context);
    final wide = size.width >= 720;
    final bottom = MediaQuery.paddingOf(context).bottom + (wide ? 24 : 92);
    return Stack(
      children: [
        Positioned(
          left: wide ? 24 : 12,
          right: wide ? null : 12,
          bottom: bottom,
          width: wide ? 400 : null,
          child: TweenAnimationBuilder<double>(
            tween: Tween(begin: 0, end: 1),
            duration: const Duration(milliseconds: 500),
            curve: Curves.easeOutQuart,
            builder: (_, t, child) => Opacity(
              opacity: t,
              child: Transform.translate(offset: Offset(0, 24 * (1 - t)), child: child),
            ),
            child: TourBubble(
              text:
                  'Привет! Я найду отель в Барселоне по вашим словам и покажу, '
                  'откуда знаю каждое «да». Показать, как это работает? Это минута.',
              button: 'Покажите',
              skip: 'Сам разберусь',
              onPrimary: _start,
              onSkip: tour.finish,
            ),
          ),
        ),
      ],
    );
  }
}

/// Где встать реплике: под элементом, если влезает; иначе над ним; иначе у нижнего края. Нет элемента — по центру.
class _BubbleLayout extends SingleChildLayoutDelegate {
  const _BubbleLayout(this.hole);

  final Rect? hole;

  static const _gap = 16.0;
  static const _edge = 12.0;

  @override
  BoxConstraints getConstraintsForChild(BoxConstraints c) =>
      BoxConstraints(maxWidth: (c.maxWidth - 2 * _edge).clamp(0, 440), maxHeight: c.maxHeight);

  @override
  Offset getPositionForChild(Size size, Size child) {
    final h = hole;
    if (h == null) return Offset((size.width - child.width) / 2, (size.height - child.height) / 2);
    final x = h.left.clamp(_edge, size.width - child.width - _edge);
    final below = h.bottom + _gap;
    if (below + child.height <= size.height - _edge) return Offset(x, below);
    final above = h.top - _gap - child.height;
    if (above >= _edge) return Offset(x, above);
    return Offset(x, size.height - child.height - _edge);
  }

  @override
  bool shouldRelayout(_BubbleLayout old) => old.hole != hole;
}
