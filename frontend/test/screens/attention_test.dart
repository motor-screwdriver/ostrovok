// Предупреждения «Что стоит знать» в карточке выдачи и раскрываемая строка «Почему не №1».
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_app/features/hotel/hotel_screen.dart';
import 'package:odin_app/features/search/card_pills.dart';

import '../support/fake_api.dart';
import '../support/pump_app.dart';

Future<void> _search(WidgetTester tester, Map<String, Object> routes) async {
  await pumpApp(tester, routes: routes);
  await tester.enterText(find.byType(TextField), 'отель у моря');
  await tester.tap(find.text('Найти'));
  await tester.pumpAndSettle();
}

Map<String, Object> _attentionSearch() {
  final body = Map<String, dynamic>.from(Reply.fixture('search_response.json').body! as Map);
  final rows = (body['results'] as List).cast<Map<dynamic, dynamic>>();
  rows[0]['attention'] = [
    {'feature_code': 'construction_nearby', 'title': 'Стройка рядом'},
    {'feature_code': 'tourist_crowd', 'title': 'Туристическая нагрузка квартала'},
  ];
  rows[1]['attention'] = <Object>[]; // спокойный отель — плашек нет
  return {'POST /api/v1/search': Reply(body)};
}

void _status(Map<dynamic, dynamic> row, String code, String status) {
  final m = (row['matches'] as List).cast<Map<dynamic, dynamic>>().firstWhere(
    (m) => m['feature_code'] == code,
  );
  m['status'] = status;
}

void main() {
  testWidgets('test_attention_icon_counts_warnings_and_opens_hotel', (tester) async {
    await _search(tester, _attentionSearch());

    // одна иконка с числом: два предупреждения первого результата — «2», у спокойного отеля нет
    expect(find.byIcon(Icons.warning_amber_rounded), findsOneWidget);
    expect(find.text('2'), findsOneWidget);
    expect(find.text('Стройка рядом'), findsNothing); // названия — в раскрытии, не в карточке
    expect(
      find.bySemanticsLabel(
        RegExp('Что стоит знать: Стройка рядом, Туристическая нагрузка квартала'),
      ),
      findsOneWidget,
    );

    await tester.tap(find.byIcon(Icons.warning_amber_rounded));
    await tester.pumpAndSettle();
    expect(find.byType(HotelScreen), findsOneWidget); // подробности — на экране отеля
  });

  testWidgets('test_contrast_line_tap_expands_all_reasons', _contrastFlow);
}

Future<void> _contrastFlow(WidgetTester tester) async {
  final body = Map<String, dynamic>.from(Reply.fixture('search_response.json').body! as Map);
  final rows = (body['results'] as List).cast<Map<dynamic, dynamic>>();
  rows[0]['attention'] = <Object>[];
  for (final r in rows) {
    r['attention'] = <Object>[];
  }
  _status(rows[0], 'walk_to_beach', 'match'); // лидер совпадает по трём условиям
  _status(rows[2], 'quiet_side', 'mismatch'); // а №3 — нет: три причины различия
  _status(rows[2], 'sunset_view', 'unknown');
  _status(rows[2], 'walk_to_beach', 'mismatch');
  await _search(tester, {'POST /api/v1/search': Reply(body)});

  final line = find.byType(ContrastLine);
  expect(line, findsWidgets); // не №1 против лидера
  expect(find.textContaining('и ещё 1'), findsOneWidget);
  await tester.tap(line.last);
  await tester.pumpAndSettle();
  expect(find.textContaining('и ещё'), findsNothing); // полный список вместо «и ещё N»
  expect(find.textContaining('Почему не №1: Тихая сторона: нет'), findsOneWidget);
}
