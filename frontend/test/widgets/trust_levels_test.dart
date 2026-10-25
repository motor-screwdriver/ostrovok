import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_app/core/verification.dart';

void main() {
  testWidgets('independent verification, attestation, unknown and conflict have distinct labels', (
    tester,
  ) async {
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: Column(
            children: [
              Text(trustLabel('known', {'verification_status': 'independently_verified'})),
              Text(trustLabel('unknown', {'verification_status': 'hotelier_attested'})),
              Text(trustLabel('unknown', {})),
              Text(trustLabel('conflict', {})),
            ],
          ),
        ),
      ),
    );
    expect(find.text('Проверено'), findsOneWidget);
    expect(find.text('Подтверждено отельером'), findsOneWidget);
    expect(find.text('Нет данных'), findsOneWidget);
    expect(find.text('Есть противоречие'), findsOneWidget);
  });
}
