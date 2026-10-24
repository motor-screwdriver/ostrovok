import 'dart:io';

import 'package:flutter/services.dart';

var _loaded = false;

/// Подгружает реальный PT Root UI: иначе тесты меряют текст шрифтом Ahem
/// (каждый символ — квадрат) и показывают переполнения, которых в приложении нет.
Future<void> loadAppFonts() async {
  if (_loaded) return;
  _loaded = true;
  final loader = FontLoader('PTRootUI');
  for (final w in ['Regular', 'Medium', 'Bold']) {
    final bytes = File('assets/fonts/PTRootUI-$w.otf').readAsBytesSync();
    loader.addFont(Future.value(ByteData.sublistView(bytes)));
  }
  await loader.load();
  // Иконки Material в goldens — реальные глифы, а не квадраты.
  final icons = File(
    '${Platform.environment['FLUTTER_ROOT'] ?? ''}/bin/cache/artifacts/material_fonts/MaterialIcons-Regular.otf',
  );
  if (icons.existsSync()) {
    final bytes = icons.readAsBytesSync();
    await (FontLoader('MaterialIcons')..addFont(Future.value(ByteData.sublistView(bytes)))).load();
  }
}
