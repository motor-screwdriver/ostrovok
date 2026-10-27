// Даты поездки: подпись диапазона и даты в запросе поиска (сезонные признаки считаются на месяцы поездки).
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_app/features/search/query_bar.dart';
import 'package:odin_app/features/search/trip_dates.dart';

import '../support/pump_app.dart';

void main() {
  test('test_trip_label_short_russian_range', () {
    expect(
      tripLabel(DateTimeRange(start: DateTime(2027, 8, 3), end: DateTime(2027, 8, 10))),
      '3–10 авг',
    );
    expect(
      tripLabel(DateTimeRange(start: DateTime(2027, 7, 28), end: DateTime(2027, 8, 4))),
      '28 июл – 4 авг',
    );
    expect(
      tripLabel(DateTimeRange(start: DateTime(2027, 8, 3), end: DateTime(2027, 8, 3))),
      '3 авг',
    );
  });

  testWidgets('test_search_sends_trip_dates_and_button_shows_them', (tester) async {
    final api = await pumpApp(tester);
    ProviderScope.containerOf(tester.element(find.byType(QueryBar)))
        .read(tripDatesProvider.notifier)
        .set(DateTimeRange(start: DateTime(2027, 8, 3), end: DateTime(2027, 8, 10)));
    await tester.pumpAndSettle();

    await tester.enterText(find.byType(TextField), 'у моря без медуз');
    await tester.tap(find.text('Найти'));
    await tester.pumpAndSettle();

    final sent = api.calls.lastWhere((c) => c.path == '/api/v1/search').data as Map;
    expect((sent['date_from'], sent['date_to']), ('2027-08-03', '2027-08-10'));
    expect(find.text('3–10 авг'), findsOneWidget);
  });
}
