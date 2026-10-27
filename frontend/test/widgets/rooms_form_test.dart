// Форма «номера по сторонам»: стороны с сервера, отправляются только заполненные, ошибка сервера — по-человечески.
import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_app/api/providers.dart';
import 'package:odin_app/features/hotelier/rooms_form.dart';

import '../support/fake_api.dart';

const _hotel = '11111111-1111-4111-8111-111111111111';
const _sides = {
  'hotel_id': _hotel,
  'sides': [
    {
      'unit_id': '22222222-2222-4222-8222-222222222222',
      'facade_side': 'E',
      'label': 'восточный фасад',
      'azimuth_deg': 90.0,
      'rooms': null,
      'rooms_count': 0,
    },
    {
      'unit_id': '33333333-3333-4333-8333-333333333333',
      'facade_side': 'W',
      'label': 'западный фасад',
      'azimuth_deg': 270.0,
      'rooms': '501–510',
      'rooms_count': 10,
    },
  ],
};

Future<FakeApi> _pump(WidgetTester tester, Reply post) async {
  final api = FakeApi({
    'GET /api/v1/hotelier/:id/rooms': const Reply(_sides),
    'POST /api/v1/hotelier/:id/rooms': post,
  });
  await tester.pumpWidget(
    ProviderScope(
      overrides: [dioProvider.overrideWithValue(Dio()..httpClientAdapter = api)],
      child: const MaterialApp(
        home: Scaffold(body: RoomsFormSection(hotelId: _hotel)),
      ),
    ),
  );
  await tester.pumpAndSettle();
  return api;
}

void main() {
  testWidgets('test_rooms_form_sends_filled_sides_only', (tester) async {
    final api = await _pump(tester, const Reply({'status': 'accepted', 'job_id': 7}, status: 202));

    expect(find.text('501–510'), findsOneWidget); // прежний ответ отельера в поле западной стороны
    expect(find.text('Уже есть номеров: 10'), findsOneWidget);
    await tester.enterText(find.byType(TextField).first, '101-110');
    await tester.tap(find.text('Сохранить номера'));
    await tester.pumpAndSettle();

    final sent = api.calls.singleWhere((c) => c.method == 'POST').data as Map;
    expect(sent['sides'], [
      {'facade_side': 'E', 'rooms': '101-110'},
      {'facade_side': 'W', 'rooms': '501–510'},
    ]);
    expect(find.textContaining('Принято'), findsOneWidget);
  });

  testWidgets('test_rooms_form_shows_server_rejection', (tester) async {
    await _pump(
      tester,
      Reply.error(
        422,
        'invalid_input',
        'номера: диапазоны вида «501–510, 601» (до 300 на сторону)',
      ),
    );

    await tester.tap(find.text('Сохранить номера'));
    await tester.pumpAndSettle();

    expect(find.textContaining('диапазоны вида'), findsOneWidget);
  });
}
