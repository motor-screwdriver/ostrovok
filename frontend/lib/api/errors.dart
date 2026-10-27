import 'package:dio/dio.dart';

/// Текст ошибки для человека: без кодов, стектрейсов и названий библиотек.
String userMessage(Object error) {
  if (error is! DioException) return _generic;
  final status = error.response?.statusCode;
  if (status == null) {
    return error.type == DioExceptionType.unknown && error.error is! Exception
        ? _generic
        : 'Нет связи с сервером. Проверьте подключение и попробуйте ещё раз.';
  }
  return switch (status) {
    403 => _forbidden(error),
    404 => 'Не нашли такую запись. Возможно, её уже удалили.',
    409 => 'Данные уже изменились. Обновите экран и попробуйте снова.',
    422 => _serverText(error) ?? 'Проверьте введённые данные.',
    429 => 'Слишком много запросов. Подождите минуту.',
    503 => _quotaMessage(error) ?? 'Сервис временно недоступен. Попробуйте через минуту.',
    _ => _generic,
  };
}

/// 403 `forbidden` у ручек кабинета: на сервере включён секрет, а ссылки отельера с токеном нет.
String _forbidden(DioException e) {
  final data = e.response?.data;
  final code = data is Map && data['error'] is Map ? (data['error'] as Map)['code'] : null;
  return code == 'forbidden'
      ? 'Откройте кабинет по ссылке отельера. Ссылку с доступом присылает команда сервиса; '
            'без неё вопросы и данные отеля не загрузятся.'
      : _generic;
}

const _generic = 'Что-то пошло не так. Попробуйте ещё раз.';

/// Бэкенд обещает в Error.message понятный текст — показываем его только для 422.
String? _serverText(DioException e) {
  final data = e.response?.data;
  if (data is Map && data['error'] is Map) {
    final message = (data['error'] as Map)['message'];
    if (message is String && message.isNotEmpty) return message;
  }
  return null;
}

String? _quotaMessage(DioException e) {
  final data = e.response?.data;
  if (data is Map && data['error'] is Map) {
    final details = (data['error'] as Map)['details'];
    if (details is Map && details['reason'] == 'llm_daily_limit') {
      return 'Исчерпан дневной лимит бесплатной модели. Попробуйте после обновления квоты.';
    }
  }
  return null;
}
