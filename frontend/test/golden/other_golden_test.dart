// Golden-тесты экранов отельера, сравнения и нового признака.
// Ловит: поломку вёрстки и палитры. Обновление: flutter test --update-goldens test/golden/other_golden_test.dart
// Снимки зависят от рендера шрифтов машины: вне гейта (make test), отдельно — make test-golden.
@Tags(['golden'])
library;

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_app/app/app.dart';

import '../support/pump_app.dart';

const _hotel = 'c6ed7639-1bf1-53e1-b1a2-9be227be2d13';
const _wide = Size(1440, 900);
const _narrow = Size(390, 844);

Future<void> _shot(WidgetTester tester, String name) =>
    expectLater(find.byType(OdinApp), matchesGoldenFile(name));

Future<void> _tab(WidgetTester tester, String name) async {
  await tester.tap(find.descendant(of: find.byType(TabBar), matching: find.textContaining(name)));
  await tester.pumpAndSettle();
}

void main() {
  for (final (label, size) in [('wide', _wide), ('narrow', _narrow)]) {
    testWidgets('golden_hotelier_questions_$label', (tester) async {
      await pumpApp(tester, location: '/hotelier?hotel=$_hotel', size: size);
      await _shot(tester, 'hotelier_questions_$label.png');
    });

    testWidgets('golden_hotelier_data_$label', (tester) async {
      await pumpApp(tester, location: '/hotelier?hotel=$_hotel', size: size);
      await _tab(tester, 'Данные');
      await _shot(tester, 'hotelier_data_$label.png');
    });
  }

  testWidgets('golden_compare_wide', (tester) async {
    await pumpApp(tester, location: '/compare?ids=a,b,c', size: _wide);
    await _shot(tester, 'compare_wide.png');
  });

  testWidgets('golden_new_feature_wide', (tester) async {
    await pumpApp(tester, location: '/features/new?request=req-ev-1', size: _wide);
    await tester.pump(const Duration(milliseconds: 50));
    await _shot(tester, 'new_feature_wide.png');
    await disposeApp(tester);
  });

  testWidgets('golden_hotelier_picker_narrow', (tester) async {
    await pumpApp(tester, location: '/hotelier', size: _narrow);
    await _shot(tester, 'hotelier_picker_narrow.png');
  });
}
