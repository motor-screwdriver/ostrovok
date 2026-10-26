import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:intl/intl.dart';
import 'package:odin_app/app/app.dart';

void main() {
  // Headless-браузеры (боты, превью-рендеры, CI) отдают пустой navigator.language — intl падает
  // RangeError ещё на загрузке локализаций, и вместо приложения белый экран. Локаль одна — задаём сами.
  Intl.defaultLocale = 'ru_RU';
  runApp(const ProviderScope(retry: noRetry, child: OdinApp()));
}

/// Riverpod 3 по умолчанию сам повторяет упавшие провайдеры; повторы делает dio, а «Повторить» — человек.
Duration? noRetry(int retryCount, Object error) => null;
