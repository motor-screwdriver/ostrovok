// Экран поиска: чипы-примеры, выдача, состояния загрузки/пусто/ошибка, плашка нового признака.
// Ловит: пропавшие статусы совпало/не совпало, «вечный» скелетон, технические тексты в ошибках.
import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_app/widgets/states.dart';
import 'package:odin_app/widgets/status_mark.dart';

import '../support/fake_api.dart';
import '../support/pump_app.dart';

Future<void> _search(WidgetTester tester, [String text = 'тихий номер']) async {
  await tester.enterText(find.byType(TextField), text);
  await tester.tap(find.text('Найти'));
  await tester.pumpAndSettle();
}

void _part1() {
  testWidgets('test_search_initial_state_shows_hint_and_five_examples', (tester) async {
    await pumpApp(tester);

    expect(find.text('Отели Барселоны по тому, что важно вам'), findsOneWidget);
    expect(find.byType(ActionChip), findsNWidgets(5));
    expect(find.text('Зарядка для электромобиля'), findsOneWidget);
  });

  testWidgets('test_search_result_card_shows_match_mismatch_and_explanation', (tester) async {
    await pumpApp(tester);
    await _search(tester);

    expect(find.textContaining('Hotel Miramar Barcelona'), findsWidgets);
    expect(find.text('Нашли 4 отеля'), findsOneWidget);
    expect(find.text('2/3'), findsWidgets); // оценка совпадения первой карточки
    expect(find.byType(FeaturePill), findsWidgets);
    expect(find.text('17 мин'), findsWidgets); // числовое значение без подписи
    expect(find.textContaining('Тихо ночью'), findsWidgets);
    expect(find.textContaining('Понял так'), findsNothing);
  });

  testWidgets('test_search_example_chip_runs_search_with_its_text', (tester) async {
    final api = await pumpApp(tester);

    await tester.tap(find.text('С собакой, рядом парк'));
    await tester.pumpAndSettle();

    final sent = api.calls.singleWhere((c) => c.path == '/api/v1/search');
    expect((sent.data as Map)['query'], 'с собакой до 10 кг, рядом парк');
  });
}

void _part2() {
  testWidgets('test_search_loading_shows_skeleton_not_spinner', (tester) async {
    final gate = Completer<Reply>();
    await pumpApp(tester, routes: {'POST /api/v1/search': (_) => gate.future});

    await tester.enterText(find.byType(TextField), 'тихий номер');
    await tester.tap(find.text('Найти'));
    await tester.pump(const Duration(milliseconds: 50));

    expect(find.byType(Skeleton), findsOneWidget);
    expect(find.byType(CircularProgressIndicator), findsNothing);
    gate.complete(Reply.fixture('search_response.json'));
    await tester.pumpAndSettle();
  });

  testWidgets('test_search_empty_results_show_friendly_text', (tester) async {
    await pumpApp(
      tester,
      routes: {
        'POST /api/v1/search': const Reply({
          'query_id': 'a00c2f7c-e3d3-5ff0-b23e-a84590ee9fe6',
          'query': 'x',
          'parsed': {'must': <Object>[], 'nice': <Object>[], 'unmapped': <Object>[]},
          'results': <Object>[],
          'pending_features': <Object>[],
          'degraded': <Object>[],
        }),
      },
    );
    await _search(tester, 'x');

    expect(find.text('Не поняли запрос'), findsOneWidget);
  });
}

void _part3() {
  testWidgets('test_search_server_error_shows_plain_text_and_retry_works', (tester) async {
    var calls = 0;
    await pumpApp(
      tester,
      routes: {
        'POST /api/v1/search': (_) => ++calls == 1
            ? Reply.error(503, 'unavailable', 'db')
            : Reply.fixture('search_response.json'),
      },
    );
    await _search(tester);

    expect(find.text('Сервис временно недоступен. Попробуйте через минуту.'), findsOneWidget);
    expect(find.textContaining('503'), findsNothing);
    await tester.tap(find.text('Повторить'));
    await tester.pumpAndSettle();
    expect(find.textContaining('Hotel Miramar Barcelona'), findsWidgets);
  });

  testWidgets('test_search_pending_feature_shows_banner_with_progress', (tester) async {
    await pumpApp(tester, routes: {'POST /api/v1/search': Reply.fixture('search_pending.json')});
    await tester.enterText(find.byType(TextField), 'рядом зарядка для электромобиля');
    await tester.tap(find.text('Найти'));
    // Прогресс поллится бесконечно, пока признак не готов, поэтому pump, а не pumpAndSettle.
    await tester.pump(const Duration(milliseconds: 100));
    await tester.pump(const Duration(milliseconds: 100));

    expect(find.text('Считаем новое условие'), findsOneWidget);
    expect(find.text('158 из 412'), findsOneWidget);
    await disposeApp(tester);
  });
}

void _part5() {
  testWidgets('test_search_proposed_feature_offers_add_button_not_progress', (tester) async {
    await pumpApp(
      tester,
      routes: {
        'POST /api/v1/search': const Reply({
          'query_id': 'a00c2f7c-e3d3-5ff0-b23e-a84590ee9fe6',
          'query': 'с джакузи',
          'parsed': {
            'must': <Object>[],
            'nice': <Object>[],
            'unmapped': <Object>['с джакузи'],
          },
          'results': <Object>[],
          'pending_features': [
            {
              'text': 'с джакузи',
              'request_id': null,
              'feature_code': null,
              'status': 'proposed',
              'message': null,
            },
          ],
          'degraded': <Object>[],
        }),
      },
    );
    await _search(tester, 'с джакузи');

    expect(find.text('«с джакузи» пока не умеем искать'), findsOneWidget);
    expect(find.text('Не поняли запрос'), findsNothing);
    expect(find.text('Нужно исследовать новый признак'), findsOneWidget);
    expect(find.byTooltip('Добавить условие'), findsOneWidget);
    expect(find.text('Считаем новое условие'), findsNothing);
  });
}

void _part4() {
  testWidgets('test_search_compare_tray_enables_after_two_hotels', (tester) async {
    await pumpApp(tester);
    await _search(tester);

    await tester.tap(find.text('Сравнить').first);
    await tester.pump();
    expect(find.text('В сравнении'), findsOneWidget);
    expect(find.textContaining('Отметьте ещё один'), findsOneWidget);
    expect(find.widgetWithText(FilledButton, 'Сравнить'), findsNothing);

    await tester.tap(find.text('Сравнить').first); // следующий отель
    await tester.pump();
    expect(find.text('Отмечено 2 из 3'), findsOneWidget);
    expect(find.widgetWithText(FilledButton, 'Сравнить'), findsOneWidget);
  });
}

void main() {
  _part1();
  _part2();
  _part3();
  _part4();
  _part5();
}
