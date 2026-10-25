// Golden-тесты двух ключевых виджетов: компас фасадов и карточка выдачи.
// Ловит: поломку вёрстки/палитры (потерянная штриховка, закатная полоса, статусы).
// Обновление: flutter test --update-goldens test/golden
// Снимки зависят от рендера шрифтов машины: вне гейта (make test), отдельно — make test-golden.
@Tags(['golden'])
library;

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_app/features/hotel/facade_compass.dart';
import 'package:odin_app/features/search/result_card.dart';

import '../support/pump_app.dart';

void main() {
  testWidgets('golden_facade_compass', (tester) async {
    await pumpApp(
      tester,
      location: '/hotel/c6ed7639-1bf1-53e1-b1a2-9be227be2d13',
      size: const Size(1280, 1000),
    );

    await expectLater(find.byType(FacadeCompass), matchesGoldenFile('facade_compass.png'));
  });

  testWidgets('golden_result_card', (tester) async {
    await pumpApp(tester, size: const Size(1280, 1000));
    await tester.enterText(find.byType(TextField), 'тихий номер');
    await tester.tap(find.text('Найти'));
    await tester.pumpAndSettle();

    await expectLater(find.byType(ResultCard).first, matchesGoldenFile('result_card.png'));
  });
}
