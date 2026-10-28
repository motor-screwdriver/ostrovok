// Гайд первого запуска: проходит весь путь на настоящей выдаче и закрывается.
// Ловит: падение при смене шагов, застрявший «печатает…», гайд, который не уходит после «Пропустить».
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_app/app/app.dart';
import 'package:odin_app/features/search/search_providers.dart';
import 'package:odin_app/features/tour/tour_controller.dart';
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
  container.read(tourProvider.notifier).start();
  await _wait(tester);
  expect(find.textContaining('Покажу на примере'), findsOneWidget);

  await tester.tap(find.text('Показать пример'));
  await _wait(tester, 3000);
  expect(container.read(queryProvider), tourExample);
  expect(find.textContaining('Агент разобрал запрос'), findsOneWidget);

  for (final s in tourSteps.skip(2)) {
    await tester.tap(find.text(tourSteps[container.read(tourProvider).step!].button).last);
    await _wait(tester);
    expect(find.text(s.text), findsOneWidget, reason: 'шаг «${s.target}»');
    expect(tester.takeException(), isNull);
  }
  await tester.tap(find.text('Искать отель'));
  await _wait(tester, 600);
  expect(container.read(tourProvider).active, isFalse);
}

void main() {
  testWidgets('test_tour_walks_whole_flow_on_real_results_and_closes', (tester) async {
    SharedPreferences.setMockInitialValues({});
    await pumpApp(tester);
    await _walk(tester);
    expect((await SharedPreferences.getInstance()).getBool('tour_seen_v1'), isTrue);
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
    expect((await SharedPreferences.getInstance()).getBool('tour_seen_v1'), isTrue);
    await disposeApp(tester);
  });
}
