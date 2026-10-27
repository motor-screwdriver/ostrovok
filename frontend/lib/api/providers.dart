import 'dart:async';

import 'package:dio/dio.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/api/config.dart';
import 'package:odin_app/api/hotelier_token.dart';
import 'package:odin_app/api/retry.dart';
import 'package:odin_app/api/serializers.dart';

Dio buildDio(String baseUrl, {String? Function(String path)? tokenFor}) {
  final dio = Dio(
    BaseOptions(
      baseUrl: baseUrl,
      connectTimeout: const Duration(seconds: 5),
      receiveTimeout: const Duration(seconds: 30),
    ),
  );
  dio.interceptors.add(RetryInterceptor(dio));
  if (tokenFor != null) dio.interceptors.add(HotelierTokenInterceptor(tokenFor));
  return dio;
}

final dioProvider = Provider<Dio>(
  (ref) => buildDio(
    apiBaseUrl(pageOrigin: kIsWeb ? Uri.base : null),
    tokenFor: (path) => ref.read(hotelierTokensProvider).forPath(path),
  ),
);

final apiProvider = Provider<OdinApi>(
  (ref) =>
      OdinApi(dio: ref.watch(dioProvider), serializers: odinSerializers, interceptors: const []),
);

/// Интервал поллинга долгих операций (вопрос отельеру, новый признак). В тестах — ноль.
final pollIntervalProvider = Provider<Duration>((ref) => const Duration(seconds: 2));

/// Потолок поллинга: при шаге в 2 с это около пяти минут.
const maxPolls = 150;

/// Вызывает [fn] до [attempts] раз с паузой [pause] после ошибки; последнюю ошибку пробрасывает.
Future<T> withRetry<T>(Future<T> Function() fn, Duration pause, {int attempts = 3}) async {
  for (var i = 1; ; i++) {
    try {
      return await fn();
    } on Object {
      if (i >= attempts) rethrow;
      await Future<void>.delayed(pause * i);
    }
  }
}

/// Периодически запрашивает [fetch], пока [done] не вернёт true.
/// Сбой запроса повторяется с паузой; после [maxPolls] шагов — [TimeoutException].
Stream<T> poll<T>(
  Future<T> Function() fetch,
  bool Function(T) done,
  Duration every, {
  int polls = maxPolls,
}) async* {
  for (var i = 0; i < polls; i++) {
    final value = await withRetry(fetch, every);
    yield value;
    if (done(value)) return;
    await Future<void>.delayed(every);
  }
  throw TimeoutException('Расчёт идёт слишком долго', every * polls);
}
