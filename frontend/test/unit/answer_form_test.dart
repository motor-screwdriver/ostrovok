import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/features/catalog/catalog_providers.dart';
import 'package:odin_app/features/hotelier/answer_form.dart';

import '../support/fixtures.dart';

List<FeatureInfo> _catalog() {
  final features = fixtureList<FeatureInfo>('features.json').toList();
  final i = features.indexWhere((f) => f.spec.code == 'pets_allowed');
  features[i] = features[i].rebuild(
    (b) => b.spec.askHotelier.replace(
      FeatureSpecAskHotelier(
        (a) => a
          ..templateRu = 'Можно с животными?'
          ..valueField = 'allowed'
          ..fields.replace({'allowed': 'boolean', 'max_weight_kg': 'number'}),
      ),
    ),
  );
  return features;
}

Future<void> _checkForm(WidgetTester tester) async {
  final features = _catalog();
  String? sent;
  await tester.pumpWidget(
    ProviderScope(
      overrides: [catalogProvider.overrideWith((ref) async => features)],
      child: MaterialApp(
        home: Scaffold(
          body: SingleChildScrollView(
            child: HotelierAnswerForm(featureCode: 'pets_allowed', onSubmit: (text) => sent = text),
          ),
        ),
      ),
    ),
  );
  await tester.pumpAndSettle();
  final button = find.widgetWithText(OutlinedButton, 'Сохранить ответ из формы');
  expect(tester.widget<OutlinedButton>(button).onPressed, isNull);
  await tester.tap(find.byType(DropdownButtonFormField<String>).first);
  await tester.pumpAndSettle();
  await tester.tap(find.text('Нет').last);
  await tester.pumpAndSettle();
  await _checkNumber(tester, button);
  await tester.ensureVisible(button);
  await tester.tap(button);
  final fields = (jsonDecode(sent!) as Map)['hotelier_fields'] as Map;
  expect(fields, {'allowed': false, 'max_weight_kg': 10});
  expect(answerDisplay(sent!), 'Ответ отправлен из формы');
}

Future<void> _checkNumber(WidgetTester tester, Finder button) async {
  await tester.enterText(find.byType(TextField).first, 'abc');
  await tester.pumpAndSettle();
  expect(tester.widget<OutlinedButton>(button).onPressed, isNull);
  expect(find.text('Введите корректное число'), findsOneWidget);
  await tester.enterText(find.byType(TextField).first, '10');
  await tester.pumpAndSettle();
  expect(tester.widget<OutlinedButton>(button).onPressed, isNotNull);
}

void main() {
  testWidgets('form preserves false, validates numbers and uses catalog fields', _checkForm);
}
