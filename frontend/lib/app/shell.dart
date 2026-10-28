import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/features/status/status_indicator.dart';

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
    return Scaffold(
      appBar: AppBar(
        toolbarHeight: 56,
        titleSpacing: 16,
        automaticallyImplyLeading: false,
        title: Tooltip(
          message: 'На главную',
          child: InkWell(
            onTap: () => context.go('/'),
            borderRadius: Radii.s,
            child: const SizedBox(height: 44, child: Center(widthFactor: 1, child: _Logo())),
          ),
        ),
        actions: [
          if (wide)
            for (final (i, t) in _tabs.indexed)
              _NavLink(path: t.$1, label: t.$2, icon: t.$3, active: i == _index),
          const StatusIndicator(),
          const SizedBox(width: 8),
        ],
      ),
      body: SafeArea(top: false, bottom: wide, child: child),
      bottomNavigationBar: wide
          ? null
          : NavigationBar(
              selectedIndex: _index,
              onDestinationSelected: (i) => context.go(_tabs[i].$1),
              destinations: [
                for (final t in _tabs) NavigationDestination(icon: Icon(t.$3), label: t.$2),
              ],
            ),
    );
  }
}

class _Logo extends StatelessWidget {
  const _Logo();

  @override
  Widget build(BuildContext context) {
    return Semantics(
      header: true,
      label: 'О!дин шаг',
      excludeSemantics: true,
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
