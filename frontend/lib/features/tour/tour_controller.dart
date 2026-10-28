import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_app/features/search/search_providers.dart';
import 'package:odin_app/features/tour/tour_steps.dart';
import 'package:shared_preferences/shared_preferences.dart';

const _seenKey = 'tour_seen_v1';

/// Состояние гайда: [offer] — приглашение «показать?», [step] — идёт шаг (индекс в [tourSteps]).
@immutable
class TourState {
  const TourState({this.offer = false, this.step});

  final bool offer;
  final int? step;

  bool get active => step != null;
}

/// Гайд первого запуска. Аккаунтов нет — «уже видел» помнит устройство (localStorage на вебе).
/// Сам не стартует: приглашает, решает человек (туры по своей воле дочитывают втрое чаще).
class TourController extends Notifier<TourState> {
  var _typing = false;

  @override
  TourState build() => const TourState();

  /// Первый заход на главную без запроса — через паузу предлагаем гайд. Нет хранилища (тесты) — молчим.
  Future<void> offerIfNew() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      if (prefs.getBool(_seenKey) ?? false) return;
    } on Object {
      return;
    }
    await Future<void>.delayed(const Duration(milliseconds: 1200));
    if (!state.active && ref.read(queryProvider) == null) state = const TourState(offer: true);
  }

  /// С чистого листа: пустой поиск, первый шаг.
  void start() {
    ref.read(queryDisplayProvider.notifier).text = '';
    ref.read(queryProvider.notifier).submit('');
    state = const TourState(step: 0);
  }

  void next() {
    final step = state.step;
    if (step == null) return;
    if (step + 1 >= tourSteps.length) return finish();
    state = TourState(step: step + 1);
  }

  void back() {
    final step = state.step;
    if (step != null && step > 0) state = TourState(step: step - 1);
  }

  /// «Пропустить», Esc, «Готово» — больше не предлагаем.
  void finish() {
    state = const TourState();
    unawaited(_remember());
  }

  /// Агент печатает пример в поле поиска по буквам и ищет, затем гайд идёт к разбору запроса.
  Future<void> runExample() async {
    if (_typing) return;
    _typing = true;
    final display = ref.read(queryDisplayProvider.notifier);
    for (var i = 1; i <= tourExample.length; i++) {
      if (!state.active) break; // закрыли посреди печати
      display.text = tourExample.substring(0, i);
      await Future<void>.delayed(const Duration(milliseconds: 28));
    }
    _typing = false;
    if (!state.active) return;
    ref.read(queryProvider.notifier).submit(tourExample);
    next();
  }

  Future<void> _remember() async {
    try {
      await (await SharedPreferences.getInstance()).setBool(_seenKey, true);
    } on Object {
      // нет хранилища — покажем приглашение и в следующий раз, это не поломка
    }
  }
}

final NotifierProvider<TourController, TourState> tourProvider =
    NotifierProvider<TourController, TourState>(TourController.new);
