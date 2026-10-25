// Golden-тесты экрана отеля: широкий и узкий вид на обеих фикстурах, компас отдельно.
// Ловит: поломку вёрстки (переполнение, сбитая сетка), потерянную штриховку и цвета слоёв компаса.
// Обновление: flutter test --update-goldens test/golden/hotel_golden_test.dart
// Снимки зависят от рендера шрифтов машины: вне гейта (make test), отдельно — make test-golden.
@Tags(['golden'])
library;

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_app/features/hotel/compass_model.dart';
import 'package:odin_app/features/hotel/facade_compass.dart';

import '../support/fake_api.dart';
import '../support/pump_app.dart';

const _id = 'c6ed7639-1bf1-53e1-b1a2-9be227be2d13';
const _wide = Size(1440, 1400);
const _narrow = Size(390, 1600);

Future<void> _open(WidgetTester tester, Size size, {String fixture = 'hotel_detail.json'}) =>
    pumpApp(
      tester,
      location: '/hotel/$_id',
      size: size,
      routes: {'GET /api/v1/hotels/:id': Reply.fixture(fixture)},
    );

void main() {
  testWidgets('golden_hotel_wide', (tester) async {
    await _open(tester, _wide);
    await expectLater(find.byType(Scaffold).first, matchesGoldenFile('hotel_wide.png'));
  });

  testWidgets('golden_hotel_narrow', (tester) async {
    await _open(tester, _narrow);
    await expectLater(find.byType(Scaffold).first, matchesGoldenFile('hotel_narrow.png'));
  });

  testWidgets('golden_hotel_conflict_wide', (tester) async {
    await _open(tester, _wide, fixture: 'hotel_detail_conflict.json');
    await expectLater(find.byType(Scaffold).first, matchesGoldenFile('hotel_conflict_wide.png'));
  });

  testWidgets('golden_hotel_conflict_narrow', (tester) async {
    await _open(tester, _narrow, fixture: 'hotel_detail_conflict.json');
    await expectLater(find.byType(Scaffold).first, matchesGoldenFile('hotel_conflict_narrow.png'));
  });

  testWidgets('golden_hotel_compass_quiet_layer', (tester) async {
    await _open(tester, _wide);
    await tester.tap(
      find.descendant(
        of: find.byType(SegmentedButton<CompassLayer>),
        matching: find.text('Тишина'),
      ),
    );
    await tester.pumpAndSettle();
    await expectLater(find.byType(FacadeCompass), matchesGoldenFile('hotel_compass_quiet.png'));
  });
}
