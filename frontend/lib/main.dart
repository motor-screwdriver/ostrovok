import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_app/app/app.dart';

void main() {
  runApp(const ProviderScope(retry: noRetry, child: OdinApp()));
}

/// Riverpod 3 по умолчанию сам повторяет упавшие провайдеры; повторы делает dio, а «Повторить» — человек.
Duration? noRetry(int retryCount, Object error) => null;
