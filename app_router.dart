import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:go_router/go_router.dart';

import '../../presentation/blocs/auth/auth_bloc.dart';
import '../../presentation/pages/auth/login_page.dart';
import '../../presentation/pages/auth/register_page.dart';
import '../../presentation/pages/home/home_page.dart';
import '../../presentation/pages/library/library_page.dart';
import '../../presentation/pages/player/now_playing_page.dart';
import '../../presentation/pages/playlists/playlists_page.dart';
import '../../presentation/pages/recommendations/recommendations_page.dart';
import '../../presentation/pages/settings/settings_page.dart';
import '../../presentation/pages/statistics/statistics_page.dart';
import '../../presentation/pages/shell/app_shell.dart';

class AppRouter {
  AppRouter._();

  static final _rootNavigatorKey = GlobalKey<NavigatorState>();
  static final _shellNavigatorKey = GlobalKey<NavigatorState>();

  static final router = GoRouter(
    navigatorKey: _rootNavigatorKey,
    initialLocation: '/home',
    redirect: (context, state) {
      final authState = context.read<AuthBloc>().state;
      final isAuthenticated = authState is AuthAuthenticatedState;
      final isOnAuth = state.matchedLocation.startsWith('/auth');

      if (!isAuthenticated && !isOnAuth) return '/auth/login';
      if (isAuthenticated && isOnAuth) return '/home';
      return null;
    },
    routes: [
      // ── Auth ──────────────────────────────────────────────────────────────
      GoRoute(path: '/auth/login', builder: (_, __) => const LoginPage()),
      GoRoute(path: '/auth/register', builder: (_, __) => const RegisterPage()),

      // ── Shell (nav bar) ───────────────────────────────────────────────────
      ShellRoute(
        navigatorKey: _shellNavigatorKey,
        builder: (context, state, child) => AppShell(child: child),
        routes: [
          GoRoute(path: '/home', builder: (_, __) => const HomePage()),
          GoRoute(path: '/library', builder: (_, __) => const LibraryPage()),
          GoRoute(path: '/playlists', builder: (_, __) => const PlaylistsPage()),
          GoRoute(path: '/recommendations', builder: (_, __) => const RecommendationsPage()),
          GoRoute(path: '/statistics', builder: (_, __) => const StatisticsPage()),
        ],
      ),

      // ── Full-screen routes ────────────────────────────────────────────────
      GoRoute(
        path: '/now-playing',
        parentNavigatorKey: _rootNavigatorKey,
        pageBuilder: (context, state) => CustomTransitionPage(
          child: const NowPlayingPage(),
          transitionsBuilder: (ctx, animation, _, child) {
            return SlideTransition(
              position: Tween(begin: const Offset(0, 1), end: Offset.zero).animate(
                CurvedAnimation(parent: animation, curve: Curves.easeOutCubic),
              ),
              child: child,
            );
          },
        ),
      ),
      GoRoute(path: '/settings', builder: (_, __) => const SettingsPage()),
    ],
  );
}
