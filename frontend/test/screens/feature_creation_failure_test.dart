import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import '../support/fake_api.dart';
import '../support/pump_app.dart';

Map<String, dynamic> parkingSearch(String status, {String? id}) {
  final body = Map<String, dynamic>.from(Reply.fixture('search_response.json').body! as Map);
  body['query'] = 'Отель с завтраком и парковкой';
  body['parsed'] = {
    'must': [
      {'feature_code': 'breakfast', 'op': 'eq', 'value': true},
    ],
    'nice': <Object>[],
    'unmapped': ['парковкой'],
  };
  body['pending_features'] = [
    {
      'text': 'парковкой',
      'status': status,
      'request_id': id,
      'feature_code': null,
      'message': status == 'failed' ? 'Техническая ошибка генерации' : null,
    },
  ];
  return body;
}

Future<void> submit(WidgetTester tester) async {
  await tester.enterText(find.byType(TextField), 'Отель с завтраком и парковкой');
  await tester.tap(find.text('Найти'));
  await tester.pumpAndSettle();
}

void _failureTests() {
  for (final status in ['failed', 'rejected']) {
    testWidgets('$status feature does not reject a successful search', (tester) async {
      final api = await pumpApp(
        tester,
        routes: {
          'POST /api/v1/search': Reply(parkingSearch(status, id: 'nf-parking')),
          'GET /api/v1/catalog/requests/:id': Reply({
            'request_id': 'nf-parking',
            'status': status,
            'reason': 'Ошибка создания признака',
            'total': 0,
            'done': 0,
            'failed': 0,
          }),
        },
      );
      await submit(tester);
      expect(find.textContaining('Hotel Miramar Barcelona'), findsWidgets);
      expect(find.text('Запрос отклонён'), findsNothing);
      if (status == 'failed') {
        expect(find.text('Не удалось создать признак'), findsOneWidget);
        expect(find.byTooltip('Добавить признак'), findsOneWidget);
      }
      expect(api.calls.where((c) => c.path == '/api/v1/search').length, 1);
      await disposeApp(tester);
    });
  }
}

void _creationTests() {
  testWidgets('plus sends parking as one scoped feature without clearing results', (tester) async {
    var accepted = false;
    final api = await pumpApp(
      tester,
      routes: {
        'POST /api/v1/search': (_) => Reply(
          parkingSearch(accepted ? 'creating' : 'proposed', id: accepted ? 'nf-parking' : null),
        ),
        'POST /api/v1/catalog/features': (_) {
          accepted = true;
          return const Reply({
            'request_id': 'nf-parking',
            'reused': false,
            'feature_code': null,
          }, status: 202);
        },
        'GET /api/v1/catalog/requests/:id': const Reply({
          'request_id': 'nf-parking',
          'status': 'ready',
          'feature_code': 'parking_available',
          'total': 1,
          'done': 1,
          'failed': 0,
        }),
      },
    );
    await submit(tester);
    await tester.tap(find.byTooltip('Добавить признак'));
    await tester.pumpAndSettle();
    final call = api.calls.singleWhere(
      (c) => c.path == '/api/v1/catalog/features' && c.method == 'POST',
    );
    expect((call.data as Map)['text'], 'парковкой');
    expect(((call.data as Map)['hotel_ids'] as List).length, lessThanOrEqualTo(5));
    expect(find.textContaining('Hotel Miramar Barcelona'), findsWidgets);
    expect(find.text('Запрос отклонён'), findsNothing);
    await disposeApp(tester);
  });
}

void _httpTests() {
  testWidgets('catalog HTTP 422 leaves the previous search on screen', (tester) async {
    final api = await pumpApp(
      tester,
      routes: {
        'POST /api/v1/search': Reply(parkingSearch('proposed')),
        'POST /api/v1/catalog/features': Reply.error(422, 'invalid_input', 'Создание отклонено'),
      },
    );
    await submit(tester);
    await tester.tap(find.byTooltip('Добавить признак'));
    await tester.pumpAndSettle();
    expect(find.textContaining('Hotel Miramar Barcelona'), findsWidgets);
    expect(find.text('Запрос отклонён'), findsNothing);
    expect(api.calls.where((c) => c.path == '/api/v1/search').length, 1);
  });
}

void main() {
  _failureTests();
  _creationTests();
  _httpTests();
}
