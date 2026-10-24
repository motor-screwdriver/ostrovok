import 'dart:async';
import 'dart:math';

import 'package:dio/dio.dart';

/// Повторы только для идемпотентных запросов (GET) при сетевых сбоях, 429 и 502/503/504.
/// 4xx (кроме 429) не повторяем: повтор не поможет. Учитываем Retry-After (до [maxDelay]).
class RetryInterceptor extends Interceptor {
  RetryInterceptor(
    this.dio, {
    this.retries = 2,
    this.baseDelay = const Duration(milliseconds: 400),
    this.maxDelay = const Duration(seconds: 5),
  });

  final Dio dio;
  final int retries;
  final Duration baseDelay;
  final Duration maxDelay;

  static const Set<int> _retryStatuses = {429, 502, 503, 504};
  static const Set<DioExceptionType> _networkErrors = {
    DioExceptionType.connectionError,
    DioExceptionType.connectionTimeout,
    DioExceptionType.receiveTimeout,
  };

  bool _retryable(DioException e) {
    if (e.requestOptions.method.toUpperCase() != 'GET') return false;
    final status = e.response?.statusCode;
    return status == null ? _networkErrors.contains(e.type) : _retryStatuses.contains(status);
  }

  Duration _delay(DioException e, int attempt) {
    final header = e.response?.headers.value('retry-after');
    final seconds = header == null ? null : int.tryParse(header);
    final wait = seconds != null
        ? Duration(seconds: seconds)
        : baseDelay * pow(2, attempt) + Duration(milliseconds: _jitter());
    return wait > maxDelay ? maxDelay : wait;
  }

  int _jitter() => Random().nextInt(baseDelay.inMilliseconds ~/ 2 + 1);

  @override
  Future<void> onError(DioException err, ErrorInterceptorHandler handler) async {
    final attempt = (err.requestOptions.extra['retry_attempt'] as int?) ?? 0;
    if (attempt >= retries || !_retryable(err)) return handler.next(err);
    await Future<void>.delayed(_delay(err, attempt));
    final options = err.requestOptions..extra['retry_attempt'] = attempt + 1;
    try {
      handler.resolve(await dio.fetch<dynamic>(options));
    } on DioException catch (e) {
      handler.next(e);
    }
  }
}
