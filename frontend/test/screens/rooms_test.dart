// Номера в выдаче и сравнении: «Подходят номера 501–510» в карточке, «номера 301–306» в ячейке сравнения.
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import '../support/pump_app.dart';

void main() {
  testWidgets('test_result_card_shows_matching_rooms', (tester) async {
    await pumpApp(tester);

    await tester.enterText(find.byType(TextField), 'вид на море');
    await tester.tap(find.text('Найти'));
    await tester.pumpAndSettle();

    expect(
      find.text('Подходят номера 501–510 (10 из 24)'),
      findsOneWidget,
    ); // только у первого отеля
  });

  testWidgets('test_compare_cell_lists_rooms_with_the_feature', (tester) async {
    await pumpApp(tester, location: '/compare?ids=a,b');

    expect(find.textContaining('номера 301–306'), findsOneWidget);
  });
}
