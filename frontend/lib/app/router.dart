import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_app/app/shell.dart';
import 'package:odin_app/features/catalog/new_feature_screen.dart';
import 'package:odin_app/features/compare/compare_screen.dart';
import 'package:odin_app/features/hotel/hotel_screen.dart';
import 'package:odin_app/features/hotelier/hotelier_screen.dart';
import 'package:odin_app/features/reels/reels_screen.dart';
import 'package:odin_app/features/search/search_screen.dart';
import 'package:odin_app/widgets/states.dart';

Page<void> _page(GoRouterState s, Widget child) =>
    NoTransitionPage<void>(key: s.pageKey, child: child);

GoRouter buildRouter({String initialLocation = '/'}) => GoRouter(
  initialLocation: initialLocation,
  routes: [
    ShellRoute(
      builder: (context, state, child) => AppShell(location: state.uri.toString(), child: child),
      routes: [
        GoRoute(
          path: '/',
          pageBuilder: (c, s) => _page(s, SearchScreen(initialQuery: s.uri.queryParameters['q'])),
        ),
        GoRoute(
          path: '/reels',
          pageBuilder: (c, s) => _page(s, ReelsScreen(initialQuery: s.uri.queryParameters['q'])),
        ),
        GoRoute(
          path: '/hotel/:id',
          pageBuilder: (c, s) => _page(
            s,
            HotelScreen(hotelId: s.pathParameters['id']!, obs: s.uri.queryParameters['obs']),
          ),
        ),
        GoRoute(
          path: '/compare',
          pageBuilder: (c, s) => _page(s, CompareScreen(ids: s.uri.queryParameters['ids'] ?? '')),
        ),
        GoRoute(
          path: '/hotelier',
          pageBuilder: (c, s) => _page(
            s,
            HotelierScreen(
              hotelId: s.uri.queryParameters['hotel'],
              token: s.uri.queryParameters['token'],
            ),
          ),
        ),
        GoRoute(
          path: '/hotelier/:id',
          redirect: (c, s) => '/hotelier?hotel=${s.pathParameters['id']}',
        ),
        GoRoute(
          path: '/features/new',
          pageBuilder: (c, s) => _page(
            s,
            NewFeatureScreen(
              requestId: s.uri.queryParameters['request'],
              initialText: s.uri.queryParameters['text'],
            ),
          ),
        ),
      ],
    ),
  ],
  errorBuilder: (context, state) => AppShell(
    location: state.uri.path,
    child: Center(
      child: EmptyView(
        icon: Icons.explore_off_rounded,
        title: 'Страница не найдена',
        text: 'Проверьте адрес или вернитесь к поиску',
        action: FilledButton.icon(
          onPressed: () => context.go('/'),
          icon: const Icon(Icons.search_rounded),
          label: const Text('К поиску'),
        ),
      ),
    ),
  ),
);
