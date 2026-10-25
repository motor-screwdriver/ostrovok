import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_app/features/hotel/claim_verification_view.dart';

void main() {
  testWidgets('claim, independent calculation, timestamp and source remain inspectable', (
    tester,
  ) async {
    await tester.pumpWidget(
      const MaterialApp(
        home: Scaffold(
          body: ClaimVerificationView(
            proof: {
              'status': 'conflict',
              'reason': 'Пеший маршрут занимает 17 минут',
              'checked_at': '2026-10-25T12:00:00Z',
              'claim': {'text': 'До метро 5 минут пешком', 'value': 5, 'unit': 'min'},
              'sources': [
                {
                  'tool': 'route.walk_route',
                  'response': {
                    'result': {'minutes': 17},
                    'evidence': {'url': 'https://example.invalid/synthetic'},
                  },
                },
              ],
              'technical_errors': <Object>[],
            },
          ),
        ),
      ),
    );
    expect(find.text('Обнаружено противоречие'), findsOneWidget);
    await tester.tap(find.text('Обнаружено противоречие'));
    await tester.pumpAndSettle();
    expect(find.textContaining('До метро 5 минут'), findsOneWidget);
    expect(find.textContaining('"minutes": 17'), findsOneWidget);
    expect(find.text('2026-10-25T12:00:00Z'), findsOneWidget);
    expect(find.text('Открыть источник'), findsOneWidget);
  });
}
