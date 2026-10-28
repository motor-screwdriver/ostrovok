import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_app/features/search/search_providers.dart';
import 'package:odin_app/features/tour/tour_pages.dart';
import 'package:odin_app/features/tour/tour_steps.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// «Уже видел гайд этой страницы» — на устройстве.
String tourSeenKey(String tour) => 'tour_seen_$tour';

/// Состояние гайда: [tour] без [step] — приглашение «показать?», со [step] — идёт шаг.
@immutable
class TourState {
  const TourState({this.tour, this.step});

  final String? tour;
  final int? step;

  bool get offer => tour != null && step == null;
  bool get active => step != null;
  List<TourStep> get steps => tours[tour]?.steps ?? const [];
}

/// Гайды страниц. Аккаунтов нет — «уже видел» помнит устройство (localStorage на вебе).
/// Сам не стартует: приглашает, решает человек (туры по своей воле дочитывают втрое чаще).
class TourController extends Notifier<TourState> {
  var _typing = false;
  String? _page;

  @override
  TourState build() => const TourState();

  /// Человек перешёл на страницу [page]: гайд чужой страницы закрываем (не помечая виденным),
  /// при первом заходе через паузу предлагаем гайд этой.
  void enter(String? page) {
    _page = page;
    if (state.tour != page) state = const TourState();
    if (page != null) unawaited(_offerIfNew(page));
  }

  /// Нет хранилища (тесты) — молчим. Поиск по готовой ссылке (`?q=`) — не мешаем.
  Future<void> _offerIfNew(String page) async {
    try {
      final prefs = await SharedPreferences.getInstance();
      if (prefs.getBool(tourSeenKey(page)) ?? false) return;
    } on Object {
      return;
    }
    await Future<void>.delayed(const Duration(milliseconds: 1200));
    if (_page != page || state.tour != null) return;
    if (page == 'search' && ref.read(queryProvider) != null) return;
    state = TourState(tour: page);
  }

  /// С первого шага. Гайд поиска — с чистого листа: пример агент введёт сам.
  void start(String tour) {
    if (tour == 'search') {
      ref.read(queryDisplayProvider.notifier).text = '';
      ref.read(queryProvider.notifier).submit('');
    }
    state = TourState(tour: tour, step: 0);
  }

  void next() {
    final step = state.step;
    if (step == null) return;
    if (step + 1 >= state.steps.length) return finish();
    state = TourState(tour: state.tour, step: step + 1);
  }

  void back() {
    final step = state.step;
    if (step != null && step > 0) state = TourState(tour: state.tour, step: step - 1);
  }

  /// «Пропустить», Esc, «Готово» — эту страницу больше не предлагаем.
  void finish() {
    final tour = state.tour;
    state = const TourState();
    if (tour != null) unawaited(_remember(tour));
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

  Future<void> _remember(String tour) async {
    try {
      await (await SharedPreferences.getInstance()).setBool(tourSeenKey(tour), true);
    } on Object {
      // нет хранилища — покажем приглашение и в следующий раз, это не поломка
    }
  }
}

final NotifierProvider<TourController, TourState> tourProvider =
    NotifierProvider<TourController, TourState>(TourController.new);
