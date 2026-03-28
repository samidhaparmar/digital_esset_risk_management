import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../features/auth/providers/auth_provider.dart';

class TerminalShell extends ConsumerWidget {
  const TerminalShell({
    required this.location,
    required this.child,
    super.key,
  });

  final String location;
  final Widget child;

  static const _items = <_NavItem>[
    _NavItem('Overview Dashboard', Icons.grid_view_rounded, '/overview'),
    _NavItem('Market Surveillance', Icons.candlestick_chart_rounded, '/markets'),
    _NavItem('Wallet Intelligence', Icons.account_balance_wallet_rounded, '/wallets'),
    _NavItem('Alerts & Investigation', Icons.notification_important_rounded, '/alerts'),
  ];

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final selectedIndex = _items.indexWhere((item) => location.startsWith(item.route));
    final activeIndex = selectedIndex >= 0 ? selectedIndex : 0;
    final authState = ref.watch(authNotifierProvider).state;

    return Scaffold(
      body: Row(
        children: [
          Container(
            width: 280,
            padding: const EdgeInsets.fromLTRB(20, 28, 20, 20),
            decoration: BoxDecoration(
              color: const Color(0xFF0E1528),
              border: Border(
                right: BorderSide(
                  color: Theme.of(context).dividerColor,
                ),
              ),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'IDASRT',
                  style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                    fontWeight: FontWeight.w700,
                    letterSpacing: 1.2,
                  ),
                ),
                const SizedBox(height: 8),
                Text(
                  'Institutional Digital Asset Surveillance & Risk Terminal',
                  style: Theme.of(context).textTheme.bodySmall?.copyWith(
                    color: const Color(0xFF94A6C8),
                    height: 1.4,
                  ),
                ),
                const SizedBox(height: 24),
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
                  decoration: BoxDecoration(
                    color: const Color(0xFF16213A),
                    borderRadius: BorderRadius.circular(14),
                    border: Border.all(color: const Color(0xFF22304F)),
                  ),
                  child: Row(
                    children: [
                      Container(
                        width: 10,
                        height: 10,
                        decoration: const BoxDecoration(
                          color: Color(0xFF3DD9B4),
                          shape: BoxShape.circle,
                        ),
                      ),
                      const SizedBox(width: 10),
                      Text(
                        'System nominal',
                        style: Theme.of(context).textTheme.bodyMedium,
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 20),
                Expanded(
                  child: ListView.separated(
                    itemCount: _items.length,
                    separatorBuilder: (context, index) => const SizedBox(height: 8),
                    itemBuilder: (context, index) {
                      final item = _items[index];
                      final isSelected = index == activeIndex;
                      return InkWell(
                        borderRadius: BorderRadius.circular(14),
                        onTap: () => context.go(item.route),
                        child: Container(
                          padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 14),
                          decoration: BoxDecoration(
                            color: isSelected ? const Color(0xFF182441) : Colors.transparent,
                            borderRadius: BorderRadius.circular(14),
                            border: Border.all(
                              color: isSelected
                                  ? const Color(0xFF3DD9B4)
                                  : const Color(0xFF22304F),
                            ),
                          ),
                          child: Row(
                            children: [
                              Icon(item.icon, color: isSelected ? const Color(0xFF3DD9B4) : const Color(0xFFE6EDF7)),
                              const SizedBox(width: 12),
                              Expanded(
                                child: Text(
                                  item.label,
                                  style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                                    fontWeight: isSelected ? FontWeight.w600 : FontWeight.w500,
                                  ),
                                ),
                              ),
                            ],
                          ),
                        ),
                      );
                    },
                  ),
                ),
                Text(
                  'Analyst terminal interface',
                  style: Theme.of(context).textTheme.bodySmall?.copyWith(
                    color: const Color(0xFF6D7EA5),
                  ),
                ),
                const SizedBox(height: 12),
                OutlinedButton(
                  onPressed: () async {
                    await ref.read(authNotifierProvider).logout();
                    if (context.mounted) {
                      context.go('/login');
                    }
                  },
                  child: const Text('Logout'),
                ),
              ],
            ),
          ),
          Expanded(
            child: Column(
              children: [
                Container(
                  height: 76,
                  padding: const EdgeInsets.symmetric(horizontal: 28),
                  decoration: BoxDecoration(
                    color: const Color(0xFF0B1020),
                    border: Border(
                      bottom: BorderSide(color: Theme.of(context).dividerColor),
                    ),
                  ),
                  child: Row(
                    children: [
                      Text(
                        _items[activeIndex].label,
                        style: Theme.of(context).textTheme.titleLarge?.copyWith(
                          fontWeight: FontWeight.w700,
                        ),
                      ),
                      const Spacer(),
                      Container(
                        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
                        decoration: BoxDecoration(
                          color: const Color(0xFF11192D),
                          borderRadius: BorderRadius.circular(12),
                          border: Border.all(color: const Color(0xFF22304F)),
                        ),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.end,
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            Text(
                              authState.user?.fullName ?? 'Analyst',
                              style: Theme.of(context).textTheme.bodySmall?.copyWith(
                                color: const Color(0xFFE6EDF7),
                                fontWeight: FontWeight.w600,
                              ),
                            ),
                            Text(
                              authState.user?.role?.name ?? 'authenticated',
                              style: Theme.of(context).textTheme.bodySmall?.copyWith(
                                color: const Color(0xFF94A6C8),
                              ),
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),
                Expanded(
                  child: Padding(
                    padding: const EdgeInsets.all(24),
                    child: child,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _NavItem {
  const _NavItem(this.label, this.icon, this.route);

  final String label;
  final IconData icon;
  final String route;
}
