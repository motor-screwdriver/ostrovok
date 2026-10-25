// Переход из выдачи к доказательствам, источники отеля, поллинг с потолком.
// Ловит: потерю observation_ids, схлопывание фасадов, бесконечный поллинг.
import 'dart:async';

import 'package:flutter_test/flutter_test.dart';
import 'package:odin_app/api/providers.dart';
import 'package:odin_app/features/hotel/evidence_highlight.dart';

import '../support/pump_app.dart';

const _id = 'c6ed7639-1bf1-53e1-b1a2-9be227be2d13';
const _seaObs = '6cbdf30b-168e-5de9-ade4-d890c066b85c';

void _widgets() {
  testWidgets('test_hotel_screen_obs_param_opens_evidence_of_that_observation', (tester) async {
    await pumpApp(tester, location: '/hotel/$_id?obs=$_seaObs');

    expect(find.textContaining('Модель высот зданий'), findsOneWidget);
  });

  testWidgets('test_hotel_screen_without_obs_keeps_evidence_closed', (tester) async {
    await pumpApp(tester, location: '/hotel/$_id');

    expect(find.textContaining('Модель высот зданий'), findsNothing);
  });

  testWidgets('test_hotel_screen_sources_panel_lists_sources', (tester) async {
    await pumpApp(tester, location: '/hotel/$_id');

    await tester.ensureVisible(find.textContaining('Источники'));
    await tester.tap(find.textContaining('Источники'));
    await tester.pumpAndSettle();
    expect(find.textContaining('OpenStreetMap', findRichText: true), findsOneWidget);
    expect(find.textContaining('Реестр туризма Каталонии', findRichText: true), findsOneWidget);
  });
}

void _units() {
  test('test_parse_obs_splits_ids', () {
    expect(parseObs('a,b,,c'), {'a', 'b', 'c'});
    expect(parseObs(null), isEmpty);
  });

  test('test_poll_stops_with_timeout_after_limit', () {
    final s = poll<int>(() async => 1, (_) => false, Duration.zero, polls: 3);
    expect(s.toList(), throwsA(isA<TimeoutException>()));
  });

  test('test_poll_retries_after_error_then_succeeds', () async {
    var calls = 0;
    final r = await poll<int>(
      () async => ++calls < 2 ? throw StateError('x') : 7,
      (v) => v == 7,
      Duration.zero,
    ).toList();
    expect(r, [7]);
    expect(calls, 2);
  });

  test('test_with_retry_gives_up_after_attempts', () async {
    var calls = 0;
    await expectLater(
      withRetry<int>(() async {
        calls++;
        throw StateError('x');
      }, Duration.zero),
      throwsStateError,
    );
    expect(calls, 3);
  });
}

void main() {
  _widgets();
  _units();
}
