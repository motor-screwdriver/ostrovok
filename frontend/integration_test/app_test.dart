// Сквозной сценарий в браузере: поиск -> карточка отеля -> доказательство -> сравнение.
// Идёт против живого API (API_BASE_URL, по умолчанию http://localhost:8000) или tool/fixture_server.py.
// Запуск: см. frontend/AGENTS.md (chromedriver --port=4444 + flutter drive -d chrome).
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:integration_test/integration_test.dart';
import 'package:odin_app/app/app.dart';
import 'package:odin_app/main.dart' show noRetry;

void main() {
  IntegrationTestWidgetsFlutterBinding.ensureInitialized();
  _scenario();
}

void _scenario() {
  testWidgets('search_to_hotel_evidence_and_compare', (tester) async {
    await tester.pumpWidget(const ProviderScope(retry: noRetry, child: OdinApp()));
    await tester.pumpAndSettle();

    await tester.tap(find.text('тихий номер с видом на закат недалеко от моря'));
    await tester.pumpAndSettle(
      const Duration(seconds: 1),
      EnginePhase.sendSemanticsUpdate,
      const Duration(seconds: 60),
    );
    expect(find.text('совпало'), findsWidgets);

    await tester.tap(find.text('Сравнить').first);
    await tester.tap(find.text('Сравнить').at(1));
    await tester.pump();
    await tester.tap(find.widgetWithText(FilledButton, 'Сравнить'));
    await tester.pumpAndSettle(
      const Duration(seconds: 1),
      EnginePhase.sendSemanticsUpdate,
      const Duration(seconds: 30),
    );
    expect(find.textContaining('Различаются:'), findsOneWidget);

    await tester.tap(find.text('К выдаче'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Доказательства').first);
    await tester.pumpAndSettle(
      const Duration(seconds: 1),
      EnginePhase.sendSemanticsUpdate,
      const Duration(seconds: 30),
    );
    await tester.tap(find.byIcon(Icons.expand_more).first);
    await tester.pumpAndSettle();
    expect(find.byIcon(Icons.expand_less), findsWidgets);
  });
}
