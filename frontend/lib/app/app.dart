import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_app/app/router.dart';
import 'package:odin_app/app/theme.dart';

class OdinApp extends StatefulWidget {
  const OdinApp({super.key, this.router});

  /// В тестах подставляется роутер со своим initialLocation.
  final GoRouter? router;

  @override
  State<OdinApp> createState() => _OdinAppState();
}

class _OdinAppState extends State<OdinApp> {
  late final GoRouter _router = widget.router ?? buildRouter();

  @override
  Widget build(BuildContext context) {
    return MaterialApp.router(
      title: 'О!дин шаг',
      theme: buildTheme(),
      routerConfig: _router,
      locale: const Locale('ru'),
      supportedLocales: const [Locale('ru')],
      localizationsDelegates: GlobalMaterialLocalizations.delegates,
      debugShowCheckedModeBanner: false,
    );
  }
}
