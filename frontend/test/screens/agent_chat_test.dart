// «Агент по отелю» в рилсах: вопрос уходит на сервер, ответ приходит с фактами карточки,
// история диалога передаётся следующим запросом, fallback подписан честно.
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import '../support/fake_api.dart';
import '../support/pump_app.dart';

const hid = 'b1ae5ef0-cd9b-523c-9777-583d378eed95';

Reply _ask({
  required String question,
  required String answer,
  required String by,
  List<Map<String, Object?>> facts = const [],
}) => Reply({
  'hotel_id': hid,
  'question': question,
  'answer': answer,
  'generated_by': by,
  'facts': facts,
});

Future<void> _send(WidgetTester tester, String question) async {
  await tester.enterText(find.byType(TextField), question);
  await tester.tap(find.byIcon(Icons.send_rounded));
  await tester.pumpAndSettle();
}

void main() {
  testWidgets('test_agent_answers_from_hotel_context_with_facts', _factsFlow);
  testWidgets('test_agent_sends_dialog_history_with_second_question', _historyFlow);
  testWidgets('test_agent_fallback_answer_is_labelled', _fallbackFlow);
}

Future<void> _factsFlow(WidgetTester tester) async {
  final api = await _openChatWithApi(tester, {
    'POST /api/v1/hotels/:id/ask': _ask(
      question: 'тихая сторона есть?',
      answer: 'Да, тихая сторона есть: западный фасад.',
      by: 'llm',
      facts: [
        {
          'feature_code': 'quiet_side',
          'title': 'Тихая сторона',
          'value': true,
          'value_unit': null,
          'unit_label': 'западный фасад',
          'status': 'known',
        },
      ],
    ),
  });

  await _send(tester, 'тихая сторона есть?');

  expect(find.text('тихая сторона есть?'), findsOneWidget); // вопрос гостя
  expect(find.text('Да, тихая сторона есть: западный фасад.'), findsOneWidget);
  expect(find.text('Тихая сторона'), findsWidgets); // факт под ответом
  final body = api.calls.last.data as Map<String, Object?>;
  expect(body['question'], 'тихая сторона есть?');
  await disposeApp(tester);
}

Future<void> _historyFlow(WidgetTester tester) async {
  final api = await _openChatWithApi(tester, {
    'POST /api/v1/hotels/:id/ask': _ask(question: 'а теперь второй', answer: 'Ответ.', by: 'llm'),
  });

  await _send(tester, 'первый вопрос');
  await _send(tester, 'а теперь второй');

  final bodies = [for (final c in api.calls.where((c) => c.path.contains('/ask'))) c.data as Map];
  expect(bodies.last['history'], [
    {'question': 'первый вопрос', 'answer': 'Ответ.'},
  ]);
  await disposeApp(tester);
}

Future<void> _fallbackFlow(WidgetTester tester) async {
  await _openChatWithApi(tester, {
    'POST /api/v1/hotels/:id/ask': _ask(
      question: 'тихо?',
      answer: 'По сохранённым данным — Тихая сторона: да.',
      by: 'fallback',
    ),
  });

  await _send(tester, 'тихо?');

  expect(find.text('По сохранённым данным — Тихая сторона: да.'), findsOneWidget);
  expect(find.text('Ответ по сохранённым данным, без языковой модели'), findsOneWidget);
  await disposeApp(tester);
}

/// Открывает чат и возвращает фейковый API для проверки ушедших запросов.
Future<FakeApi> _openChatWithApi(WidgetTester tester, Map<String, Object> routes) async {
  final api = await pumpApp(tester, location: '/reels?q=тихий номер', size: const Size(1280, 900));
  routes.forEach(api.add);
  await tester.tap(find.byTooltip('Комментарий'));
  await tester.pumpAndSettle();
  expect(find.text('Агент по отелю'), findsOneWidget);
  return api;
}
