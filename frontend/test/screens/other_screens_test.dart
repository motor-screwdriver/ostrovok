// Сравнение, кабинет отельера, новый признак: состояния и ключевые сценарии.
// Ловит: потерянную подсветку различий, ответ отельера без показа разбора,
// 409 при исправлении без понятного текста, зависший прогресс признака.
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_app/widgets/states.dart';

import '../support/fake_api.dart';
import '../support/pump_app.dart';

const _hotel = 'c6ed7639-1bf1-53e1-b1a2-9be227be2d13';
const _cabinet = '/hotelier?hotel=$_hotel';
const _accepted = Reply({'status': 'accepted', 'job_id': 1}, status: 202);
const _review = 'POST /api/v1/hotelier/:id/facts/:code';

Future<void> _openTab(WidgetTester tester, String name) async {
  await tester.tap(find.descendant(of: find.byType(TabBar), matching: find.textContaining(name)));
  await tester.pumpAndSettle();
}

void _compare() {
  testWidgets('test_compare_highlights_differing_rows_and_toggle_shows_all', (tester) async {
    await pumpApp(tester, location: '/compare?ids=a,b');

    expect(find.byKey(const ValueKey('diff-quiet_side')), findsOneWidget);
    expect(find.byKey(const ValueKey('same-sea_view')), findsNothing);

    await tester.tap(find.textContaining('Все ·'));
    await tester.pumpAndSettle();

    expect(find.byKey(const ValueKey('same-sea_view')), findsOneWidget);
    expect(find.byKey(const ValueKey('diff-quiet_side')), findsOneWidget);
  });

  testWidgets('test_compare_server_error_shows_retry', (tester) async {
    await pumpApp(
      tester,
      location: '/compare?ids=a,b',
      routes: {'GET /api/v1/compare': Reply.error(500, 'internal', 'x')},
    );

    expect(find.text('Что-то пошло не так. Попробуйте ещё раз.'), findsOneWidget);
    expect(find.text('Повторить'), findsOneWidget);
  });
}

void _picker() {
  testWidgets('test_hotelier_picker_lists_hotels_and_filters_by_name', (tester) async {
    await pumpApp(tester, location: '/hotelier');

    expect(find.text('Кабинет отельера'), findsOneWidget);
    expect(find.text('Hotel 1898'), findsOneWidget);
    expect(find.text('W Barcelona'), findsOneWidget);

    await tester.enterText(find.byType(TextField), 'miramar');
    await tester.pump();

    expect(find.text('Hotel Miramar Barcelona'), findsOneWidget);
    expect(find.text('W Barcelona'), findsNothing);
  });
}

void _questions() {
  testWidgets('test_hotelier_answer_polls_until_answered_and_shows_parsed_chips', (tester) async {
    var polls = 0;
    await pumpApp(
      tester,
      location: _cabinet,
      routes: {
        'POST /api/v1/hotelier/questions/:id/answer': Reply.fixture(
          'hotelier_question_parsing.json',
          status: 202,
        ),
        'GET /api/v1/hotelier/questions/:id': (_) => ++polls < 3
            ? Reply.fixture('hotelier_question_parsing.json')
            : Reply.fixture('hotelier_question_answered.json'),
      },
    );

    await tester.enterText(find.byType(TextField).first, 'Да, собаки до 8 кг, 15 € в сутки');
    await tester.pump();
    await tester.tap(find.byTooltip('Отправить').first);
    await tester.pumpAndSettle();

    expect(polls, greaterThanOrEqualTo(3));
    expect(find.text('до, кг: 8'), findsOneWidget);
    expect(find.text('€ за ночь: 15'), findsOneWidget);
    expect(find.text('животные: собаки'), findsOneWidget);
  });
}

void _questions2() {
  testWidgets('test_hotelier_send_disabled_for_blank_text', (tester) async {
    await pumpApp(tester, location: _cabinet);

    await tester.enterText(find.byType(TextField).first, '   ');
    await tester.pump();

    expect(
      tester
          .widget<IconButton>(find.widgetWithIcon(IconButton, Icons.send_rounded).first)
          .onPressed,
      isNull,
    );
  });

  testWidgets('test_hotelier_no_questions_shows_empty_state', (tester) async {
    await pumpApp(
      tester,
      location: _cabinet,
      routes: {'GET /api/v1/hotelier/:id/questions': const Reply(<Object>[])},
    );

    expect(find.text('Вопросов нет'), findsOneWidget);
  });
}

void _facts() {
  testWidgets('test_hotelier_confirm_sends_expected_version_and_refreshes', (tester) async {
    final api = await pumpApp(tester, location: _cabinet, routes: {_review: _accepted});
    await _openTab(tester, 'Данные');

    await tester.tap(find.byTooltip('Подтвердить').first);
    await tester.pumpAndSettle();

    final sent = api.calls.firstWhere((c) => c.method == 'POST' && c.path.contains('/facts/'));
    expect((sent.data as Map)['action'], 'confirm');
    expect((sent.data as Map)['expected_version'], isA<int>());
    expect(find.text('Спасибо, пересчитываем'), findsOneWidget);
    final loads = api.calls.where((c) => c.method == 'GET' && c.path.endsWith('/facts')).length;
    expect(loads, greaterThan(1));
    await disposeApp(tester);
  });
}

void _facts2() {
  testWidgets('test_hotelier_correct_sends_text', (tester) async {
    final api = await pumpApp(tester, location: _cabinet, routes: {_review: _accepted});
    await _openTab(tester, 'Данные');

    await tester.tap(find.byTooltip('Исправить').first);
    await tester.pumpAndSettle();
    await tester.enterText(find.widgetWithText(TextField, 'Как на самом деле?'), 'тихо');
    await tester.pump();
    await tester.tap(find.text('Отправить'));
    await tester.pumpAndSettle();

    final sent = api.calls.firstWhere((c) => c.method == 'POST' && c.path.contains('/facts/'));
    expect((sent.data as Map)['action'], 'correct');
    expect((sent.data as Map)['text'], 'тихо');
    await disposeApp(tester);
  });

  testWidgets('test_hotelier_confirm_conflict_409_shows_plain_message', (tester) async {
    await pumpApp(
      tester,
      location: _cabinet,
      routes: {'POST /api/v1/hotelier/:id/facts/:code': Reply.error(409, 'version_conflict', 'v')},
    );
    await _openTab(tester, 'Данные');

    await tester.tap(find.byTooltip('Подтвердить').first);
    await tester.pumpAndSettle();

    expect(find.text('Данные уже изменились. Обновите экран и попробуйте снова.'), findsOneWidget);
  });
}

void _facts3() {
  testWidgets('test_hotelier_conflicts_tab_lists_sources', (tester) async {
    await pumpApp(tester, location: _cabinet);
    await _openTab(tester, 'Расхождения');

    expect(find.text('Звёздность'), findsOneWidget);
    expect(find.text('OpenStreetMap'), findsOneWidget);
    expect(find.text('Реестр туризма Каталонии'), findsOneWidget);
  });

  testWidgets('test_hotelier_conflicts_empty_state', (tester) async {
    await pumpApp(
      tester,
      location: _cabinet,
      routes: {'GET /api/v1/hotelier/:id/facts': const Reply(<Object>[])},
    );
    await _openTab(tester, 'Расхождения');

    expect(find.text('Расхождений нет'), findsOneWidget);
  });
}

void _newFeature() {
  testWidgets('test_new_feature_shows_progress_coverage_and_catalog', (tester) async {
    await pumpApp(tester, location: '/features/new?request=req-ev-1');
    await tester.pump(const Duration(milliseconds: 50));

    expect(find.text('считаем'), findsOneWidget);
    expect(find.text('Проверено 158 из 412'), findsOneWidget);
    expect(find.text('Уже есть'), findsOneWidget);
    await disposeApp(tester);
  });

  testWidgets('test_new_feature_short_text_keeps_button_disabled', (tester) async {
    await pumpApp(tester, location: '/features/new');

    await tester.enterText(find.byType(TextField).first, 'ab');
    await tester.pump();

    final button = find.widgetWithText(FilledButton, 'Создать');
    expect(tester.widget<ButtonStyleButton>(button).onPressed, isNull);
  });
}

void _newFeatureErrors() {
  testWidgets('test_new_feature_rejected_shows_reason_without_progress', (tester) async {
    const rejected = {'request_id': 'r', 'status': 'rejected', 'total': 0, 'done': 0, 'failed': 0};
    await pumpApp(
      tester,
      location: '/features/new?request=r',
      routes: {
        'GET /api/v1/catalog/requests/:id': const Reply({...rejected, 'reason': 'Нет данных'}),
      },
    );

    expect(find.text('отклонено'), findsOneWidget);
    expect(find.text('Нет данных'), findsOneWidget);
    expect(find.textContaining('0 отелей'), findsNothing);
  });

  testWidgets('test_new_feature_catalog_error_shows_error_view', (tester) async {
    await pumpApp(
      tester,
      location: '/features/new',
      routes: {'GET /api/v1/catalog/features': Reply.error(503, 'unavailable', 'x')},
    );

    expect(find.byType(ErrorView), findsOneWidget);
  });
}

void main() {
  _compare();
  _picker();
  _questions();
  _questions2();
  _facts();
  _facts2();
  _facts3();
  _newFeature();
  _newFeatureErrors();
}
