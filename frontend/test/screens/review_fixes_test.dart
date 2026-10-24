// Правки по аудиту: разбор запроса с этажом/стороной, «не поняли», маршрут отельера, сводка «нет данных».
// Ловит: пропавший unit_filter, зелёный счёт 0/0, голую 404, 8 строк «нет данных» подряд.
import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_app/features/hotel/unknown_summary.dart';

import '../support/fake_api.dart';
import '../support/pump_app.dart';

Map<String, Object?> _search(Map<String, Object?> parsed, {bool results = true}) {
  final d = jsonDecode(File('test/fixtures/search_response.json').readAsStringSync()) as Map;
  return {...d.cast<String, Object?>(), 'parsed': parsed, if (!results) 'results': <Object>[]};
}

Future<void> _ask(WidgetTester tester) async {
  await tester.enterText(find.byType(TextField), 'запрос');
  await tester.tap(find.text('Найти'));
  await tester.pumpAndSettle();
}

void main() {
  _unitFilterTest();
  _notUnderstoodTest();
  _routeTests();
  _unknownTest();
}

void _unitFilterTest() {
  testWidgets('test_search_unit_filter_shows_floor_and_side_chips', (tester) async {
    await pumpApp(
      tester,
      routes: {
        'POST /api/v1/search': Reply(
          _search({
            'must': [
              {'feature_code': 'sunset_view', 'op': 'eq', 'value': true, 'source_text': 'закат'},
            ],
            'nice': <Object>[],
            'unmapped': <Object>[],
            'unit_filter': {
              'floor_from': 5,
              'sides': ['W'],
              'source_text': 'с 5 этажа западная сторона',
            },
          }),
        ),
      },
    );
    await _ask(tester);

    expect(find.text('с 5 этажа'), findsOneWidget);
    expect(find.text('запад'), findsOneWidget);
    expect(find.byIcon(Icons.stairs_rounded), findsOneWidget);
    expect(find.textContaining('западный фасад'), findsWidgets); // подпись юнита в плашке
  });
}

void _notUnderstoodTest() {
  testWidgets('test_search_nothing_understood_is_not_shown_as_found', (tester) async {
    await pumpApp(
      tester,
      routes: {
        'POST /api/v1/search': Reply(
          _search({
            'must': <Object>[],
            'nice': <Object>[],
            'unmapped': ['с джакузи'],
          }),
        ),
      },
    );
    await _ask(tester);

    expect(find.text('Не поняли запрос'), findsOneWidget);
    expect(find.textContaining('Нашли'), findsNothing);
    expect(find.text('0/0'), findsNothing);
    expect(find.text('Hotel Miramar Barcelona'), findsNothing);
  });
}

void _routeTests() {
  testWidgets('test_hotelier_id_route_redirects_to_cabinet', (tester) async {
    await pumpApp(tester, location: '/hotelier/c6ed7639-1bf1-53e1-b1a2-9be227be2d13');

    expect(find.text('Страница не найдена'), findsNothing);
    expect(find.text('Вопросы'), findsOneWidget);
  });

  testWidgets('test_unknown_route_keeps_app_shell', (tester) async {
    await pumpApp(tester, location: '/nowhere');

    expect(find.text('Страница не найдена'), findsOneWidget);
    expect(find.text('Отельеру'), findsOneWidget); // навигация на месте
  });
}

void _unknownTest() {
  testWidgets('test_unknown_summary_collapses_features_and_expands_on_tap', (tester) async {
    await pumpApp(
      tester,
      location: '/hotel/c6ed7639-1bf1-53e1-b1a2-9be227be2d13',
      routes: {'GET /api/v1/hotels/:id': Reply(_detailWithUnknown())},
    );

    final summary = find.byType(UnknownSummary);
    expect(summary, findsOneWidget);
    expect(find.text('Признак pool'), findsNothing); // свёрнуто
    await tester.ensureVisible(summary);
    await tester.tap(find.text('Нет данных'));
    await tester.pumpAndSettle();
    expect(find.text('Признак pool'), findsOneWidget);
  });
}

/// Карточка отеля с тремя признаками без данных в группе «Здание».
Map<String, Object?> _detailWithUnknown() {
  final d = jsonDecode(File('test/fixtures/hotel_detail.json').readAsStringSync()) as Map;
  final base = (d['features'] as List).firstWhere((f) => (f as Map)['feature_code'] == 'stars');
  final extra = [
    for (final c in ['pool', 'breakfast', 'rooftop'])
      {
        ...(base as Map).cast<String, Object?>(),
        'feature_code': c,
        'title': 'Признак $c',
        'status': 'unknown',
        'value': null,
        'confidence': 0,
        'has_conflict': false,
        'conflict': null,
        'observation_ids': <Object>[],
        'observations': <Object>[],
      },
  ];
  return {
    ...d.cast<String, Object?>(),
    'features': [...d['features']! as List, ...extra],
  };
}
