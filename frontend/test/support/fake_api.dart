import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

import 'package:dio/dio.dart';

/// Ответ фейкового API: тело (JSON-совместимое) и статус.
class Reply {
  const Reply(this.body, {this.status = 200});

  /// Содержимое файла из test/fixtures.
  factory Reply.fixture(String name, {int status = 200}) =>
      Reply(jsonDecode(File('test/fixtures/$name').readAsStringSync()), status: status);

  /// Ошибка в формате контракта Error.
  factory Reply.error(int status, String code, String message) => Reply({
    'error': {'code': code, 'message': message},
  }, status: status);

  final Object? body;
  final int status;
}

typedef Handler = FutureOr<Reply> Function(RequestOptions options);

/// Dio-адаптер без сети: маршруты `METHOD /path/:param` -> ответ или обработчик.
class FakeApi implements HttpClientAdapter {
  FakeApi(Map<String, Object> routes) {
    routes.forEach(add);
  }

  final _routes = <(String, RegExp, Handler)>[];

  /// Все пришедшие запросы, для проверок «что ушло на сервер».
  final calls = <RequestOptions>[];

  /// Значение — [Reply] или [Handler]; если несколько раз, срабатывает последнее добавленное.
  void add(String route, Object reply) {
    final parts = route.split(' ');
    final pattern = RegExp('^${parts[1].replaceAll(RegExp(':[a-z_]+'), '[^/]+')}\$');
    final handler = reply is Reply ? (_) => reply : reply as Handler;
    _routes.insert(0, (parts[0], pattern, handler));
  }

  @override
  Future<ResponseBody> fetch(
    RequestOptions options,
    Stream<Uint8List>? requestStream,
    Future<void>? cancelFuture,
  ) async {
    calls.add(options);
    for (final (method, pattern, handler) in _routes) {
      if (method == options.method && pattern.hasMatch(options.path)) {
        final r = await handler(options);
        return ResponseBody.fromString(
          jsonEncode(r.body),
          r.status,
          headers: {
            Headers.contentTypeHeader: ['application/json'],
          },
        );
      }
    }
    return ResponseBody.fromString(
      jsonEncode({
        'error': {'code': 'not_found', 'message': 'нет маршрута'},
      }),
      404,
      headers: {
        Headers.contentTypeHeader: ['application/json'],
      },
    );
  }

  @override
  void close({bool force = false}) {}
}

/// Нормальные ответы по фикстурам на все ручки, которые нужны экранам.
Map<String, Object> defaultRoutes() => {
  'GET /api/v1/status': Reply.fixture('status_ok.json'),
  'POST /api/v1/search': Reply.fixture('search_response.json'),
  'POST /api/v1/search/reels': Reply.fixture('reels_response.json'),
  'GET /api/v1/hotels/:id': Reply.fixture('hotel_detail.json'),
  'POST /api/v1/hotels/:id/ask': Reply.fixture('ask_response.json'),
  'GET /api/v1/compare': Reply.fixture('compare_response.json'),
  'GET /api/v1/catalog/features': Reply.fixture('features.json'),
  'POST /api/v1/catalog/features': Reply.fixture('new_feature_accepted.json', status: 202),
  'GET /api/v1/catalog/requests/:id': Reply.fixture('feature_progress.json'),
  'GET /api/v1/hotelier/hotels': Reply.fixture('hotelier_hotels.json'),
  'GET /api/v1/hotelier/:id/questions': Reply.fixture('hotelier_questions.json'),
  'GET /api/v1/hotelier/:id/facts': Reply.fixture('hotelier_facts.json'),
  'GET /api/v1/hotelier/:id/passport': Reply.fixture('hotelier_passport.json'),
};
