import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter/scheduler.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_app/features/tour/tour_bubble.dart';
import 'package:odin_app/features/tour/tour_controller.dart';
import 'package:odin_app/features/tour/tour_pages.dart';
import 'package:odin_app/features/tour/tour_spotlight.dart';
import 'package:odin_app/features/tour/tour_steps.dart';
import 'package:odin_app/features/tour/tour_target.dart';

/// Слой гайда поверх всего приложения: приглашение в углу или затемнение с «прожектором» на элементе
/// и репликой гида рядом. Прожектор плавно переезжает между элементами, страница под ним живая.
class TourLayer extends ConsumerStatefulWidget {
  const TourLayer({required this.location, super.key});

  /// Адрес страницы: по нему выбирается гайд (`tourFor`).
  final String location;

  @override
  ConsumerState<TourLayer> createState() => _TourLayerState();
}

class _TourLayerState extends ConsumerState<TourLayer> with TickerProviderStateMixin {
  late final Ticker _ticker = createTicker(_track);
  Rect? _hole;
  VoidCallback? _primary; // главная кнопка текущей реплики: её жмут Enter и →
  String? _revealed; // шаг («гайд/шаг»), к элементу которого уже прокрутили
  String? _stepShown; // шаг и с какого момента: элемента нет дольше [_missing] — шаг пропускаем
  var _stepSince = Duration.zero;
  var _loading = false;

  static const _missing = Duration(milliseconds: 1500);

  @override
  void initState() {
    super.initState();
    HardwareKeyboard.instance.addHandler(_onKey);
    WidgetsBinding.instance.addPostFrameCallback((_) => _boot());
  }

  @override
  void didUpdateWidget(TourLayer old) {
    super.didUpdateWidget(old);
    if (old.location == widget.location) return;
    WidgetsBinding.instance.addPostFrameCallback(
      (_) => mounted ? ref.read(tourProvider.notifier).enter(tourFor(widget.location)) : null,
    );
  }

  @override
  void dispose() {
    HardwareKeyboard.instance.removeHandler(_onKey);
    _ticker.dispose();
    super.dispose();
  }

  /// `?tour=1` в адресе — сразу гайд страницы (ссылка для жюри и демо); иначе приглашение при первом заходе.
  void _boot() {
    final page = tourFor(widget.location);
    final tour = ref.read(tourProvider.notifier)..enter(page);
    if (page != null && kIsWeb && Uri.base.queryParameters['tour'] == '1') tour.start(page);
  }

  /// Каждый кадр, пока идёт гайд: где сейчас элемент шага (выдача грузится, список едет).
  void _track(Duration now) {
    final tour = ref.read(tourProvider);
    final step = tour.step;
    if (step == null || !mounted) return;
    final s = tour.steps[step];
    final rect = tourTargetRect(s.target, context.findRenderObject());
    final id = '${tour.tour}/$step';
    final loading = rect == null && !_anyShown(tour.steps);
    if (_stepShown != id || loading) {
      _stepShown = id;
      _stepSince = now;
    }
    if (loading != _loading) setState(() => _loading = loading);
    if (rect == null && s.waiting == null && now - _stepSince > _missing) {
      return ref.read(tourProvider.notifier).next();
    }
    final target = s.target;
    if (rect != null && _revealed != id) {
      _revealed = id;
      revealTourTarget(target);
    }
    if (_moved(rect)) setState(() => _hole = rect);
  }

  /// Страница ещё грузится: ни одного элемента гайда на экране — шаги не пропускаем, гид ждёт.
  bool _anyShown(List<TourStep> steps) =>
      steps.any((t) => tourTargetRect(t.target, context.findRenderObject()) != null);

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
      if (!s.active && _ticker.isActive) {
        _ticker.stop(); // время тикера начнётся с нуля: забываем, когда показан шаг
        _stepShown = _revealed = null;
      }
    });
    final tour = ref.watch(tourProvider);
    if (tour.offer) return _offer(tour.tour!);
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
            delegate: TourBubbleLayout(_hole),
            child: _swap('${tour.tour}/$step', _bubble(tour.steps, step)),
          ),
        ),
      ],
    );
  }

  Widget _bubble(List<TourStep> steps, int step) {
    final s = steps[step];
    final tour = ref.read(tourProvider.notifier);
    final waiting = _hole == null && (s.waiting != null || _loading);
    final last = s.action == TourAction.finish;
    _primary = waiting
        ? null
        : switch (s.action) {
            TourAction.example => () => unawaited(tour.runExample()),
            TourAction.next => tour.next,
            TourAction.finish => tour.finish,
          };
    return TourBubble(
      text: waiting ? s.waiting ?? 'Секунду, страница загружается…' : s.text,
      button: s.button,
      waiting: waiting,
      step: step,
      total: steps.length,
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
  Widget _offer(String id) {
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
            key: ValueKey(id),
            tween: Tween(begin: 0, end: 1),
            duration: const Duration(milliseconds: 500),
            curve: Curves.easeOutQuart,
            builder: (_, t, child) => Opacity(
              opacity: t,
              child: Transform.translate(offset: Offset(0, 24 * (1 - t)), child: child),
            ),
            child: TourBubble(
              text: tours[id]!.offer,
              button: 'Покажите',
              skip: 'Сам разберусь',
              onPrimary: () => tour.start(id),
              onSkip: tour.finish,
            ),
          ),
        ),
      ],
    );
  }
}
