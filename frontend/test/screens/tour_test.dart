// Гайд первого запуска: проходит весь путь на настоящей выдаче и закрывается.
// Ловит: падение при смене шагов, застрявший «печатает…», гайд, который не уходит после «Пропустить».
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_app/app/app.dart';
import 'package:odin_app/features/search/search_providers.dart';
import 'package:odin_app/features/tour/tour_controller.dart';
import 'package:odin_app/features/tour/tour_pages.dart';
import 'package:odin_app/features/tour/tour_steps.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../support/pump_app.dart';

ProviderContainer _container(WidgetTester tester) =>
    ProviderScope.containerOf(tester.element(find.byType(OdinApp)));

/// Кадры без pumpAndSettle: у гида бесконечные анимации (точки, пульс рамки).
Future<void> _wait(WidgetTester tester, [int ms = 1500]) async {
  for (var i = 0; i < ms ~/ 50; i++) {
    await tester.pump(const Duration(milliseconds: 50));
  }
}

Future<void> _walk(WidgetTester tester) async {
  final container = _container(tester);
  container.read(tourProvider.notifier).start('search');
  await _wait(tester);
  expect(find.textContaining('Покажу на примере'), findsOneWidget);

  await tester.tap(find.text('Показать пример'));
  await _wait(tester, 3000);
  expect(container.read(queryProvider), tourExample);
  expect(find.textContaining('Агент разобрал запрос'), findsOneWidget);

  for (final s in searchTour.steps.skip(2)) {
    await tester.tap(find.text(searchTour.steps[container.read(tourProvider).step!].button).last);
    await _wait(tester);
    expect(find.text(s.text), findsOneWidget, reason: 'шаг «${s.target}»');
    expect(tester.takeException(), isNull);
  }
  await tester.tap(find.text('Искать отель'));
  await _wait(tester, 600);
  expect(container.read(tourProvider).active, isFalse);
}

const _hotel = 'c6ed7639-1bf1-53e1-b1a2-9be227be2d13';

/// Гайд страницы от первого шага до конца: каждая реплика показана, пустые элементы пропущены, не падает.
Future<void> _walkPage(WidgetTester tester, String page) async {
  final container = _container(tester);
  container.read(tourProvider.notifier).start(page);
  await _wait(tester);
  final shown = <String>{};
  for (var guard = 0; guard < 12 && container.read(tourProvider).active; guard++) {
    final s = tours[page]!.steps[container.read(tourProvider).step!];
    if (find.text(s.text).evaluate().isNotEmpty) shown.add(s.target);
    await tester.tap(find.text(s.button).last);
    await _wait(tester);
    expect(tester.takeException(), isNull, reason: '$page/${s.target}');
  }
  expect(container.read(tourProvider).active, isFalse);
  expect(shown.length, greaterThanOrEqualTo(2), reason: '$page: показано $shown');
  expect((await SharedPreferences.getInstance()).getBool(tourSeenKey(page)), isTrue);
}

void main() {
  _pageTours();
  _searchTour();
}

void _pageTours() {
  for (final (page, location) in [
    ('hotel', '/hotel/$_hotel'),
    ('compare', '/compare?ids=a,b'),
    ('reels', '/reels?q=тихий номер'),
    ('hotelier', '/hotelier'),
    ('cabinet', '/hotelier?hotel=$_hotel'),
    ('feature', '/features/new'),
  ]) {
    testWidgets('test_tour_of_${page}_page_walks_to_the_end', (tester) async {
      SharedPreferences.setMockInitialValues({});
      await pumpApp(tester, location: location);
      expect(tourFor(location), page);
      await _walkPage(tester, page);
      await disposeApp(tester);
    });
  }
}

void _searchTour() {
  testWidgets('test_tour_walks_whole_flow_on_real_results_and_closes', (tester) async {
    SharedPreferences.setMockInitialValues({});
    await pumpApp(tester);
    await _walk(tester);
    expect((await SharedPreferences.getInstance()).getBool(tourSeenKey('search')), isTrue);
    await disposeApp(tester);
  });

  testWidgets('test_tour_walks_on_phone_too', (tester) async {
    SharedPreferences.setMockInitialValues({});
    await pumpApp(tester, size: const Size(390, 844));
    await _walk(tester);
    await disposeApp(tester);
  });

  testWidgets('test_tour_offer_for_newcomer_and_skip_remembers', (tester) async {
    SharedPreferences.setMockInitialValues({});
    await pumpApp(tester);
    await _wait(tester, 1600);
    expect(find.text('Покажите'), findsOneWidget);

    await tester.tap(find.text('Сам разберусь'));
    await _wait(tester, 300);
    expect(find.text('Покажите'), findsNothing);
    expect((await SharedPreferences.getInstance()).getBool(tourSeenKey('search')), isTrue);
    await disposeApp(tester);
  });
}
