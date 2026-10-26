// Паспорт в кабинете отельера: готовность данных и упущенные запросы гостей.
// Ловит: проценты не из каталога, потерянный счётчик запросов, порядок не по частоте.
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import '../support/fake_api.dart';
import '../support/pump_app.dart';

const _hotel = 'c6ed7639-1bf1-53e1-b1a2-9be227be2d13';
const _cabinet = '/hotelier?hotel=$_hotel';

Future<void> _openTab(WidgetTester tester, String name) async {
  await tester.tap(find.descendant(of: find.byType(TabBar), matching: find.textContaining(name)));
  await tester.pumpAndSettle();
}

void main() {
  _tab();
  _buttons();
  _empty();
}

void _tab() {
  testWidgets('test_hotelier_passport_tab_shows_readiness_and_missed_queries', (tester) async {
    await pumpApp(tester, location: _cabinet);
    await _openTab(tester, 'Паспорт');

    // Готовность из каталога и упущенные запросы из search_log — с последней фразой гостя.
    expect(find.text('Готовность данных'), findsOneWidget);
    expect(find.text('55 %'), findsOneWidget); // 5 из 9 в фикстуре
    expect(find.text('Упущенные запросы'), findsOneWidget);
    expect(find.text('Детская больница рядом'), findsOneWidget);
    expect(find.text('спрашивали 3 раза'), findsOneWidget);
    expect(find.textContaining('отель рядом с детской больницей'), findsOneWidget);
    // Вопросы чата без фактов — отдельная панель, готовые темы для карточки.
    expect(find.text('Спрашивают в чате'), findsOneWidget);
    expect(find.text('«Где ближайший бар?»'), findsOneWidget);
    expect(find.textContaining('4 раза'), findsOneWidget);
    // Порядок — по частоте: воздух с одним запросом ниже больницы с тремя.
    expect(
      tester.getTopLeft(find.text('Детская больница рядом')).dy,
      lessThan(tester.getTopLeft(find.text('Качество воздуха')).dy),
    );
  });
}

void _buttons() {
  testWidgets('test_hotelier_passport_missed_row_buttons_switch_tabs', (tester) async {
    await pumpApp(tester, location: _cabinet);
    await _openTab(tester, 'Паспорт');

    // «Ответить гостям» ведёт на вкладку вопросов — сразу видно, что отвечать.
    final answer = find.text('Ответить гостям').first;
    await tester.ensureVisible(answer);
    await tester.tap(answer);
    await tester.pumpAndSettle();
    expect(find.textContaining('Можно ли остановиться у вас с животными?'), findsOneWidget);

    await _openTab(tester, 'Паспорт');
    final addFact = find.text('Добавить факт').first;
    await tester.ensureVisible(addFact);
    await tester.tap(addFact);
    await tester.pumpAndSettle();
    expect(find.text('Пешком до пляжа'), findsOneWidget); // вкладка «Данные» открыта
  });
}

void _empty() {
  testWidgets('test_hotelier_passport_without_missed_shows_empty_state', (tester) async {
    await pumpApp(
      tester,
      location: _cabinet,
      routes: {
        'GET /api/v1/hotelier/:id/passport': const Reply({
          'readiness': {'known': 9, 'total': 9},
          'missed_queries': <Object>[],
          'chat_questions': <Object>[],
        }),
      },
    );
    await _openTab(tester, 'Паспорт');

    expect(find.text('100 %'), findsOneWidget);
    expect(find.text('Упущенных запросов нет'), findsOneWidget);
  });
}
