// Форматирование, подписи, ошибки, ретраи, выбор для сравнения.
// Ловит: «1,2 км» вместо «1.2 km», технический текст ошибок, повторы POST, лишние ретраи 4xx.
import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/api/errors.dart';
import 'package:odin_app/api/retry.dart';
import 'package:odin_app/core/details.dart';
import 'package:odin_app/core/facade.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/core/labels.dart';
import 'package:odin_app/features/search/search_providers.dart';

import '../support/fake_api.dart';
import '../support/fixtures.dart';

DioException _err(int? status, {String method = 'GET', DioExceptionType? type}) {
  final o = RequestOptions(path: '/x', method: method);
  return DioException(
    requestOptions: o,
    type: type ?? DioExceptionType.badResponse,
    response: status == null ? null : Response<dynamic>(requestOptions: o, statusCode: status),
  );
}

Future<Dio> dioWith(List<int> statuses, {int retries = 2}) async {
  final dio = Dio();
  var i = 0;
  final api = FakeApi({})
    ..add('GET /x', (_) => Reply(const {}, status: statuses[i++ % statuses.length]))
    ..add('POST /x', (_) => Reply(const {}, status: statuses[i++ % statuses.length]));
  dio
    ..httpClientAdapter = api
    ..interceptors.add(
      RetryInterceptor(dio, retries: retries, baseDelay: Duration.zero, maxDelay: Duration.zero),
    );
  return dio;
}

void _part1() {
  test('test_format_distance_switches_to_km_with_comma', () {
    expect(formatDistance(450), '450 м');
    expect(formatDistance(999), '999 м');
    expect(formatDistance(1240), '1,2 км');
  });

  test('test_format_quantity_known_units_and_unknown', () {
    expect(formatQuantity(47, 'dB'), '47 дБ');
    expect(formatQuantity(4, '★'), '4★');
    expect(formatQuantity(38, 'EAQI'), '38 EAQI');
    expect(formatQuantity(2.5, null), '2,5');
    expect(formatMinutes(75), '1 ч 15 мин');
  });

  test('test_format_value_handles_null_and_bool', () {
    expect(formatValue(null), 'нет данных');
    expect(formatValue(true), 'да');
    expect(formatValue(false), 'нет');
  });

  test('test_confidence_word_boundaries', () {
    expect(confidenceWord(0.75), 'высокая');
    expect(confidenceWord(0.5), 'средняя');
    expect(confidenceWord(0.01), 'низкая');
    expect(confidenceWord(0), 'нет данных');
    expect(confidencePercent(1.7), '100 %');
  });

  test('test_format_months_contiguous_and_scattered', () {
    expect(formatMonths([4, 5, 6, 7, 8]), 'апр — авг');
    expect(formatMonths([1, 3]), 'янв, мар');
    expect(formatMonths([]), '');
  });
}

void _part2() {
  test('test_snake_converts_generated_enum_names', () {
    expect(snake('geoCompute'), 'geo_compute');
    expect(snake('source_'), 'source');
    expect(methodLabel('geoCompute'), 'расчёт по карте');
    expect(sourceLabel('unknown_src'), 'unknown_src');
  });

  test('test_user_message_hides_technical_details', () {
    expect(userMessage(_err(500)), 'Что-то пошло не так. Попробуйте ещё раз.');
    expect(userMessage(_err(404)), contains('Не нашли'));
    expect(userMessage(_err(429)), contains('Подождите'));
    final quota = DioException(
      requestOptions: RequestOptions(path: '/api/v1/search'),
      response: Response(
        requestOptions: RequestOptions(path: '/api/v1/search'),
        statusCode: 503,
        data: {
          'error': {
            'details': {'reason': 'llm_daily_limit'},
          },
        },
      ),
    );
    expect(userMessage(quota), contains('дневной лимит'));

    expect(userMessage(StateError('boom')), isNot(contains('boom')));
    expect(userMessage(_err(null, type: DioExceptionType.connectionError)), contains('Нет связи'));
  });
}

void _partLabels() {
  test('test_data_sources_have_human_labels_and_checks', () {
    // коды из observations.source демо-дампа: сырой код в карточке отеля пользователю ничего не говорит
    for (final code in [
      'dsm_raster',
      'astral+dsm_raster',
      'osm_noise_proxy',
      'rules_composite',
      'otp',
      'ookla',
    ]) {
      expect(sourceLabel(code), isNot(code));
    }
    expect(sourceCheck('bcn_noise_map'), contains('датчиками'));
    expect(sourceCheck('osm'), isNull);
  });
}

void _partRetry() {
  test('test_retry_get_503_then_ok_succeeds_after_retry', () async {
    final dio = await dioWith([503, 200]);
    expect((await dio.get<dynamic>('/x')).statusCode, 200);
  });

  test('test_retry_gives_up_after_limit', () async {
    final dio = await dioWith([503]);
    await expectLater(dio.get<dynamic>('/x'), throwsA(isA<DioException>()));
  });

  test('test_retry_does_not_repeat_404_or_post', () async {
    final api = FakeApi({
      'GET /x': Reply.error(404, 'not_found', 'x'),
      'POST /x': Reply.error(503, 'u', 'x'),
    });
    final dio = Dio();
    dio
      ..httpClientAdapter = api
      ..interceptors.add(RetryInterceptor(dio, baseDelay: Duration.zero));
    await expectLater(dio.get<dynamic>('/x'), throwsA(isA<DioException>()));
    await expectLater(dio.post<dynamic>('/x'), throwsA(isA<DioException>()));
    expect(api.calls, hasLength(2));
  });
}

void _partProviders() {
  test('test_compare_selection_limits_to_three_and_toggles', () {
    final c = ProviderContainer();
    addTearDown(c.dispose);
    final n = c.read(compareSelectionProvider.notifier);

    expect([n.toggle('a'), n.toggle('b'), n.toggle('c'), n.toggle('d')], [true, true, true, false]);
    expect(c.read(compareSelectionProvider), ['a', 'b', 'c']);
    n.toggle('b');
    expect(c.read(compareSelectionProvider), ['a', 'c']);
  });

  test('test_query_notifier_ignores_blank_and_trims', () {
    final c = ProviderContainer();
    addTearDown(c.dispose);
    c.read(queryProvider.notifier).submit('  тихий  ');
    expect(c.read(queryProvider), 'тихий');
    c.read(queryProvider.notifier).submit('   ');
    expect(c.read(queryProvider), isNull);
  });
}

void _part4() {
  test('test_facade_lines_cover_noise_view_sunset_and_unknown', () {
    final d = fixtureOne<HotelDetail>('hotel_detail.json');
    final west = d.units.firstWhere((u) => u.facadeSide == UnitFacadeSideEnum.W);
    final lines = facadeLines(west, d.features).map((l) => l.text).toList();

    expect(lines, containsAll(['моря не видно', 'закат с 5-го этажа', 'шумно, 58 дБ']));
    expect(facadeLines(west, d.features).where((l) => l.accent), hasLength(1));
    expect(floorRange(west), 'этажи 1–8');
  });

  test('test_map_layer_absent_hides_zero_db_and_explains_in_words', () {
    // «0 дБ» с map_layer_absent — не измерение, а отсутствие источника шума в слое карты.
    final d = {'map_layer_absent': true};
    expect(hidesQuantity(d), isTrue);
    expect(hidesQuantity({'db': 45.0}), isFalse);
    expect(detailParts(d), ['заведения досуга не шумят']);
    expect(detailParts({'map_layer_absent': false, 'db': 45.0}), ['45 дБ']);
  });
}

void main() {
  _part1();
  _part2();
  _partLabels();
  _part4();
  _partRetry();
  _partProviders();
}
