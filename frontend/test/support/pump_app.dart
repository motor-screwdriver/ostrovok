import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_app/api/providers.dart';
import 'package:odin_app/app/app.dart';
import 'package:odin_app/app/router.dart';
import 'package:odin_app/main.dart' show noRetry;
import 'package:odin_app/widgets/hotel_map.dart';

import 'fake_api.dart';
import 'fonts.dart';

/// Поднимает приложение на фикстурах: без сети, без карты, поллинг без пауз.
Future<FakeApi> pumpApp(
  WidgetTester tester, {
  String location = '/',
  Map<String, Object> routes = const {},
  Size size = const Size(1280, 900),
}) async {
  await tester.runAsync(loadAppFonts);
  tester.view
    ..physicalSize = size
    ..devicePixelRatio = 1;
  addTearDown(tester.view.reset);
  final api = FakeApi(defaultRoutes());
  routes.forEach(api.add);
  final dio = Dio()..httpClientAdapter = api;
  await tester.pumpWidget(
    ProviderScope(
      retry: noRetry,
      overrides: [
        dioProvider.overrideWithValue(dio),
        pollIntervalProvider.overrideWithValue(const Duration(milliseconds: 10)),
        mapBackendProvider.overrideWithValue(MapBackend.none),
      ],
      child: OdinApp(router: buildRouter(initialLocation: location)),
    ),
  );
  // Провайдеры, стартующие прямо при первой сборке (каталог для чипов сценариев),
  // завершаются микротасками: pumpAndSettle не делает ни одного кадра, если кадр не запланирован.
  await tester.pump();
  await tester.pumpAndSettle();
  return api;
}

/// Снимает дерево и даёт отработать отложенным таймерам поллинга.
Future<void> disposeApp(WidgetTester tester) async {
  await tester.pumpWidget(const SizedBox());
  await tester.pump(const Duration(milliseconds: 100));
}
