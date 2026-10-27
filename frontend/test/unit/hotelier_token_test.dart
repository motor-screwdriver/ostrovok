// Токен кабинета отельера: заголовок только на ручках /hotelier, 403 -> понятный текст.
// Ловит: токен в чужих запросах (поиск, отели), потерянный токен для /hotelier/questions/..., сырой текст ошибки.
import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_app/api/errors.dart';
import 'package:odin_app/api/hotelier_token.dart';
import 'package:odin_app/api/providers.dart';

import '../support/fake_api.dart';

HotelierTokens _tokens() {
  final c = ProviderContainer();
  addTearDown(c.dispose);
  return c.read(hotelierTokensProvider);
}

void main() {
  _header();
  _forbidden();
}

void _header() {
  test('test_token_header_only_for_hotelier_paths', () async {
    final tokens = _tokens();
    final api = FakeApi({
      'GET /api/v1/hotelier/:id/questions': const Reply([]),
      'GET /api/v1/hotelier/questions/:id': const Reply({}),
      'GET /api/v1/hotels/:id': const Reply({}),
    });
    final dio = buildDio('http://x', tokenFor: tokens.forPath)..httpClientAdapter = api;

    tokens.remember('h1', 'tok-1');
    await dio.get<Object>('/api/v1/hotelier/h1/questions');
    await dio.get<Object>('/api/v1/hotelier/questions/q1');
    await dio.get<Object>('/api/v1/hotels/h1');
    await dio.get<Object>('/api/v1/hotelier/h2/questions');

    expect(api.calls[0].headers['X-Hotelier-Token'], 'tok-1');
    expect(api.calls[1].headers['X-Hotelier-Token'], 'tok-1');
    expect(api.calls[2].headers.containsKey('X-Hotelier-Token'), isFalse);
    // Токен другого отеля подставляется как текущий: сервер сам решит, годится ли он.
    expect(api.calls[3].headers['X-Hotelier-Token'], 'tok-1');
  });

  test('test_no_token_no_header', () async {
    final api = FakeApi({'GET /api/v1/hotelier/:id/questions': const Reply([])});
    final dio = buildDio('http://x', tokenFor: _tokens().forPath)..httpClientAdapter = api;

    await dio.get<Object>('/api/v1/hotelier/h1/questions');

    expect(api.calls.single.headers.containsKey('X-Hotelier-Token'), isFalse);
  });
}

void _forbidden() {
  test('test_forbidden_message_asks_for_hotelier_link', () {
    final e = DioException(
      requestOptions: RequestOptions(path: '/api/v1/hotelier/h1/questions'),
      response: Response(
        requestOptions: RequestOptions(),
        statusCode: 403,
        data: {
          'error': {'code': 'forbidden', 'message': 'x'},
        },
      ),
    );
    expect(userMessage(e), startsWith('Откройте кабинет по ссылке отельера'));
  });
}
