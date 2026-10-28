// Кабинет отельера: спрос на вопросы и вход по ссылке с токеном.
// Ловит: пропавший бейдж спроса, потерянный серверный порядок, токен в адресе/заголовке, сырой текст при 403.
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_app/api/hotelier_token.dart';
import 'package:odin_app/app/app.dart';

import '../support/fake_api.dart';
import '../support/pump_app.dart';

const _hotel = 'c6ed7639-1bf1-53e1-b1a2-9be227be2d13';
const _questions = 'GET /api/v1/hotelier/:id/questions';

Map<String, Object?> _q(String id, String code, String title, int? demand) => {
  'id': id,
  'hotel_id': _hotel,
  'feature_code': code,
  'feature_title': title,
  'unit_id': null,
  'reason': 'missing',
  'question': 'Вопрос про $title?',
  'context': <String, Object?>{},
  'status': 'open',
  'answer_text': null,
  'parsed': null,
  'answered_by': null,
  'created_at': '2026-10-20T03:12:00Z',
  'answered_at': null,
  'demand': demand,
};

void main() {
  _demand();
  _token();
  _forbidden();
}

void _demand() {
  testWidgets('test_hotelier_question_shows_demand_badge_and_keeps_server_order', (tester) async {
    await pumpApp(
      tester,
      location: '/hotelier?hotel=$_hotel',
      routes: {
        _questions: Reply([
          _q('1', 'sea_view', 'Вид на море', 5),
          _q('2', 'pets_allowed', 'Можно с питомцами', 1),
          _q('3', 'quiet_side', 'Тихая сторона', null),
        ]),
      },
    );

    expect(find.textContaining('Гости искали 5 раз'), findsOneWidget);
    expect(find.textContaining('Гости искали 1 раз'), findsOneWidget);
    expect(find.textContaining(RegExp(r'Гости искали \d')), findsNWidgets(2));
    final top = [
      for (final t in ['Вид на море', 'Можно с питомцами', 'Тихая сторона'])
        tester.getTopLeft(find.text(t).first).dy,
    ];
    expect(top, orderedEquals([...top]..sort()));
  });
}

void _token() {
  testWidgets('test_hotelier_link_token_goes_to_header_and_leaves_url', (tester) async {
    await pumpApp(tester, location: '/hotelier?hotel=$_hotel&token=secret-1');

    final container = ProviderScope.containerOf(tester.element(find.byType(OdinApp)));
    final tokens = container.read(hotelierTokensProvider);
    expect(tokens.forPath('/api/v1/hotelier/$_hotel/questions'), 'secret-1');
    final router = GoRouter.of(tester.element(find.byType(Scaffold).first));
    expect(router.routeInformationProvider.value.uri.toString(), '/hotelier?hotel=$_hotel');
  });
}

void _forbidden() {
  testWidgets('test_hotelier_forbidden_shows_open_by_link_message', (tester) async {
    await pumpApp(
      tester,
      location: '/hotelier?hotel=$_hotel',
      routes: {_questions: Reply.error(403, 'forbidden', 'нет токена')},
    );

    expect(find.textContaining('Откройте кабинет по ссылке отельера'), findsWidgets);
  });
}
