import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/features/search/search_providers.dart';
import 'package:odin_app/features/status/status_indicator.dart';
import 'package:odin_app/features/tour/tour_controller.dart';
import 'package:odin_app/features/tour/tour_layer.dart';
import 'package:odin_app/features/tour/tour_pages.dart';
import 'package:odin_app/features/tour/tour_target.dart';

const _tabs = [
  ('/', 'Поиск', Icons.search_rounded),
  ('/hotelier', 'Отельеру', Icons.storefront_rounded),
  ('/features/new', 'Новое условие', Icons.add_chart_rounded),
];

/// Верхняя панель (широкий экран) или нижняя навигация (узкий) + индикатор источников.
class AppShell extends StatelessWidget {
  const AppShell({required this.location, required this.child, super.key});

  final String location;
  final Widget child;

  int get _index {
    final i = _tabs.indexWhere((t) => t.$1 != '/' && location.startsWith(t.$1));
    return i < 0 ? 0 : i;
  }

  @override
  Widget build(BuildContext context) {
    final wide = MediaQuery.sizeOf(context).width >= 720;
    // Лента на телефоне — на весь экран, как Shorts: шапка съедала бы кадр, «назад» есть в самой ленте.
    final immersive = !wide && location.startsWith('/reels');
    final scaffold = Scaffold(
      appBar: immersive ? null : _appBar(wide: wide),
      body: SafeArea(top: false, bottom: wide, child: child),
      bottomNavigationBar: wide
          ? null
          : TourTarget(
              id: 'nav',
              child: _nav(context, dark: immersive),
            ),
    );
    // гайд — поверх всего, включая шапку и нижнюю навигацию: их он тоже показывает
    return Stack(
      children: [
        scaffold,
        Positioned.fill(child: TourLayer(location: location)),
      ],
    );
  }

  AppBar _appBar({required bool wide}) => AppBar(
    toolbarHeight: 56,
    titleSpacing: 16,
    automaticallyImplyLeading: false,
    title: const _Logo(),
    actions: [
      if (wide) ...[
        _NavLink(path: _tabs[0].$1, label: _tabs[0].$2, icon: _tabs[0].$3, active: _index == 0),
        TourTarget(
          id: 'nav',
          child: Row(
            children: [
              for (final (i, t) in _tabs.indexed.skip(1))
                _NavLink(path: t.$1, label: t.$2, icon: t.$3, active: i == _index),
            ],
          ),
        ),
      ],
      TourTarget(id: 'help', child: _HelpButton(location)),
      const StatusIndicator(),
      const SizedBox(width: 8),
    ],
  );

  /// Нижняя навигация; в ленте тёмная, как у Shorts: белая полоса под чёрным кадром режет глаз.
  Widget _nav(BuildContext context, {required bool dark}) {
    final bar = NavigationBar(
      selectedIndex: _index,
      onDestinationSelected: (i) => context.go(_tabs[i].$1),
      destinations: [for (final t in _tabs) NavigationDestination(icon: Icon(t.$3), label: t.$2)],
    );
    if (!dark) return bar;
    final theme = Theme.of(context);
    return Theme(
      data: theme.copyWith(
        navigationBarTheme: theme.navigationBarTheme.copyWith(
          backgroundColor: const Color(0xFF0F0F0F),
          indicatorColor: const Color(0xFF272727),
          iconTheme: const WidgetStatePropertyAll(IconThemeData(color: Colors.white)),
          labelTextStyle: WidgetStatePropertyAll(
            sans(size: 12, weight: FontWeight.w500, color: Colors.white),
          ),
        ),
      ),
      child: bar,
    );
  }
}

/// «Как это работает»: гайд заново, с главной и чистого поиска.
/// Гайд текущей страницы; у страницы без гайда — гайд поиска с главной.
class _HelpButton extends ConsumerWidget {
  const _HelpButton(this.location);

  final String location;

  @override
  Widget build(BuildContext context, WidgetRef ref) => IconButton(
    tooltip: 'Как это работает',
    icon: const Icon(Icons.help_outline_rounded, color: Palette.ink2),
    onPressed: () {
      final page = tourFor(location);
      if (page == null) context.go('/');
      ref.read(tourProvider.notifier).start(page ?? 'search');
    },
  );
}

/// Логотип — кнопка «на главную», как на любом сайте: сбрасывает запрос и возвращает приветствие.
class _Logo extends ConsumerWidget {
  const _Logo();

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return Semantics(
      header: true,
      button: true,
      label: 'О!дин шаг, на главную',
      excludeSemantics: true,
      child: Tooltip(
        message: 'На главную',
        child: InkWell(
          borderRadius: Radii.s,
          onTap: () {
            resetSearch(ref);
            context.go('/');
          },
          child: _mark(),
        ),
      ),
    );
  }

  Widget _mark() => Padding(
    padding: const EdgeInsets.all(4),
    child: Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
          decoration: const BoxDecoration(color: Palette.green, borderRadius: Radii.s),
          child: Text('О!', style: sans(size: 20, weight: FontWeight.w700)),
        ),
        const SizedBox(width: 2),
        Text(
          'дин шаг',
          style: sans(size: 20, weight: FontWeight.w700, color: Palette.blue),
        ),
      ],
    ),
  );
}

class _NavLink extends StatelessWidget {
  const _NavLink({
    required this.path,
    required this.label,
    required this.icon,
    required this.active,
  });

  final String path;
  final String label;
  final IconData icon;
  final bool active;

  @override
  Widget build(BuildContext context) {
    final color = active ? Palette.blue : Palette.ink2;
    return Semantics(
      selected: active,
      button: true,
      excludeSemantics: true,
      label: label,
      child: InkWell(
        onTap: () => context.go(path),
        child: Container(
          height: 56,
          padding: const EdgeInsets.symmetric(horizontal: 12),
          decoration: BoxDecoration(
            border: Border(
              bottom: BorderSide(color: active ? Palette.blue : Colors.transparent, width: 2),
            ),
          ),
          child: Row(
            children: [
              Icon(icon, size: 20, color: color),
              const SizedBox(width: 6),
              Text(
                label,
                style: sans(weight: active ? FontWeight.w700 : FontWeight.w500, color: color),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
