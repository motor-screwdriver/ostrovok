import 'dart:async';

import 'package:flutter_cache_manager/flutter_cache_manager.dart';
import 'package:odin_app/widgets/net_image.dart';

/// Для всех тестов: кэш фото в памяти — у flutter test нет плагинов path_provider/sqflite.
Future<void> testExecutable(FutureOr<void> Function() testMain) async {
  imageCacheManager = CacheManager(
    Config('test', repo: NonStoringObjectProvider(), fileSystem: MemoryCacheSystem()),
  );
  await testMain();
}
