// «Какой номер просить»: сторона и этаж, пожелания, переключатель языка и копирование.
// Ловит: пропавший этаж/пожелание, текст не того языка, кнопку без записи в буфер, молчание при available=false.
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';

import '../support/fake_api.dart';
import '../support/pump_app.dart';

const _hotel = 'c6ed7639-1bf1-53e1-b1a2-9be227be2d13';
const _route = 'GET /api/v1/hotels/:id/room-request';

Future<void> _open(WidgetTester tester) async {
  final button = find.widgetWithText(OutlinedButton, 'Показать');
  await tester.ensureVisible(button);
  await tester.tap(button);
  await tester.pumpAndSettle();
}

void main() {
  _content();
  _copy();
  _unavailable();
}

void _content() {
  testWidgets('test_room_request_sheet_shows_side_floor_wishes_and_missing', (tester) async {
    final api = await pumpApp(
      tester,
      location: '/hotel/$_hotel',
      routes: {_route: Reply.fixture('room_request.json')},
    );
    await _open(tester);

    expect(find.text('Окна на запад, не ниже 5-го этажа'), findsOneWidget);
    expect(find.text('Вид на закат · с 5-го этажа'), findsOneWidget);
    expect(find.text('Тихая сторона'), findsWidgets);
    expect(find.textContaining('не подтверждено: '), findsOneWidget);
    // Из карточки без поиска кодов нет: параметр codes не уходит.
    expect(api.calls.last.queryParameters['codes'], isNull);
  });
}

void _copy() {
  testWidgets('test_room_request_language_switch_and_copy', (tester) async {
    String? clipboard;
    tester.binding.defaultBinaryMessenger.setMockMethodCallHandler(SystemChannels.platform, (
      c,
    ) async {
      if (c.method == 'Clipboard.setData') clipboard = (c.arguments as Map)['text'] as String?;
      return null;
    });
    addTearDown(
      () => tester.binding.defaultBinaryMessenger.setMockMethodCallHandler(
        SystemChannels.platform,
        null,
      ),
    );
    await pumpApp(
      tester,
      location: '/hotel/$_hotel',
      routes: {_route: Reply.fixture('room_request.json')},
    );
    await _open(tester);

    expect(find.textContaining('facing west'), findsOneWidget);
    await tester.tap(find.text('ES'));
    await tester.pump();
    expect(find.textContaining('orientada al oeste'), findsOneWidget);
    await tester.tap(find.text('RU'));
    await tester.pump();
    expect(find.textContaining('с окнами на запад'), findsOneWidget);

    await tester.tap(find.text('Скопировать'));
    await tester.pump();
    expect(clipboard, 'Пожалуйста, номер с окнами на запад, не ниже 5-го этажа.');
    expect(find.text('Скопировано'), findsOneWidget);
  });
}

void _unavailable() {
  testWidgets('test_room_request_unavailable_is_honest', (tester) async {
    await pumpApp(
      tester,
      location: '/hotel/$_hotel',
      routes: {
        _route: const Reply({
          'available': false,
          'side': null,
          'azimuth_deg': null,
          'min_floor': null,
          'wishes': <Object>[],
          'missing': ['sunset_view'],
          'texts': <String, String>{},
        }),
      },
    );
    await _open(tester);

    expect(find.textContaining('Данные пока не подтверждают ни одну сторону'), findsOneWidget);
    expect(find.text('Скопировать'), findsNothing);
  });
}
