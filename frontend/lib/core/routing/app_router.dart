import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../features/auth/presentation/login_page.dart';
import '../../features/auth/providers/auth_provider.dart';
import '../../features/alerts/presentation/alerts_investigation_page.dart';
import '../../features/markets/presentation/market_surveillance_page.dart';
import '../../features/overview/presentation/overview_dashboard_page.dart';
import '../../features/wallets/presentation/wallet_intelligence_page.dart';
import '../../shared/layout/terminal_shell.dart';

final appRouterProvider = Provider<GoRouter>((ref) {
  final authNotifier = ref.watch(authNotifierProvider);

  return GoRouter(
    initialLocation: '/login',
    refreshListenable: authNotifier,
    redirect: (context, state) {
      final authState = authNotifier.state;
      final isOnLogin = state.uri.path == '/login';

      if (!authState.initialized) {
        return null;
      }

      if (!authState.isAuthenticated && !isOnLogin) {
        return '/login';
      }

      if (authState.isAuthenticated && isOnLogin) {
        return '/overview';
      }

      return null;
    },
    routes: [
      GoRoute(
        path: '/',
        redirect: (context, state) {
          final authState = authNotifier.state;
          return authState.isAuthenticated ? '/overview' : '/login';
        },
      ),
      GoRoute(
        path: '/login',
        pageBuilder: (context, state) => const NoTransitionPage(
          child: LoginPage(),
        ),
      ),
      ShellRoute(
        builder: (context, state, child) => TerminalShell(
          location: state.uri.toString(),
          child: child,
        ),
        routes: [
          GoRoute(
            path: '/overview',
            pageBuilder: (context, state) => const NoTransitionPage(
              child: OverviewDashboardPage(),
            ),
          ),
          GoRoute(
            path: '/markets',
            pageBuilder: (context, state) => const NoTransitionPage(
              child: MarketSurveillancePage(),
            ),
          ),
          GoRoute(
            path: '/wallets',
            pageBuilder: (context, state) => const NoTransitionPage(
              child: WalletIntelligencePage(),
            ),
          ),
          GoRoute(
            path: '/alerts',
            pageBuilder: (context, state) => const NoTransitionPage(
              child: AlertsInvestigationPage(),
            ),
          ),
        ],
      ),
    ],
  );
});
