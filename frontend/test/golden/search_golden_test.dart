// Golden-снимки поиска: широкий экран, узкий экран, карточка выдачи.
// Обновление: flutter test --update-goldens test/golden/search_golden_test.dart
// Снимки зависят от рендера шрифтов машины: вне гейта (make test), отдельно — make test-golden.
@Tags(['golden'])
library;

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_app/features/search/result_card.dart';

import '../support/pump_app.dart';

Future<void> _search(WidgetTester tester) async {
  await tester.enterText(find.byType(TextField), 'тихий номер с видом на закат');
  await tester.tap(find.text('Найти'));
  await tester.pumpAndSettle();
}

void main() {
  testWidgets('golden_search_wide', (tester) async {
    await pumpApp(tester, size: const Size(1440, 900));
    await _search(tester);

    await expectLater(find.byType(MaterialApp), matchesGoldenFile('search_wide.png'));
  });

  testWidgets('golden_search_narrow', (tester) async {
    await pumpApp(tester, size: const Size(390, 844));
    await _search(tester);

    await expectLater(find.byType(MaterialApp), matchesGoldenFile('search_narrow.png'));
  });

  testWidgets('golden_search_card_560', (tester) async {
    await pumpApp(tester, size: const Size(1440, 900));
    await _search(tester);
    await tester.tap(find.text('Сравнить').first);
    await tester.pump();

    await expectLater(find.byType(ResultCard).first, matchesGoldenFile('search_card.png'));
  });
}
