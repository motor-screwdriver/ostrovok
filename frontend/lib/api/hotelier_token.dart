import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

/// Токены отельеров из ссылки кабинета (`#/hotelier?hotel=…&token=…`): по id отеля, только в памяти сессии.
/// Не Notifier: токен кладётся при открытии экрана (initState), а Riverpod запрещает менять состояние в жизненном цикле виджета.
class HotelierTokens {
  final _tokens = <String, String>{};

  /// Запоминает токен; последний запомненный — «текущий» для ручек без id отеля в пути.
  void remember(String hotelId, String token) {
    _tokens
      ..remove(hotelId)
      ..[hotelId] = token;
  }

  /// Токен для пути `/api/v1/hotelier/{hotel_id}/…`; для `/hotelier/questions/…` и прочих — текущий.
  String? forPath(String path) {
    final m = RegExp('/api/v1/hotelier/([^/?]+)').firstMatch(path);
    if (m == null) return null;
    return _tokens[m[1]] ?? (_tokens.isEmpty ? null : _tokens.values.last);
  }
}

final hotelierTokensProvider = Provider<HotelierTokens>((ref) => HotelierTokens());

/// Добавляет `X-Hotelier-Token` к запросам кабинета, если токен известен; без секрета на сервере он игнорируется.
class HotelierTokenInterceptor extends Interceptor {
  HotelierTokenInterceptor(this.tokenFor);

  final String? Function(String path) tokenFor;

  @override
  void onRequest(RequestOptions options, RequestInterceptorHandler handler) {
    final token = tokenFor(options.path);
    if (token != null) options.headers['X-Hotelier-Token'] = token;
    handler.next(options);
  }
}
