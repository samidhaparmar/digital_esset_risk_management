import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../shared/models/alert.dart';
import '../../../shared/models/asset.dart';
import '../../../shared/models/wallet.dart';
import '../../../shared/utils/terminal_formatting.dart';
import '../../../shared/widgets/async_value_panel.dart';
import '../../../shared/widgets/summary_card.dart';
import '../../../shared/widgets/terminal_badge.dart';
import '../../../shared/widgets/terminal_distribution_chart.dart';
import '../../../shared/widgets/terminal_line_chart.dart';
import '../../../shared/widgets/terminal_panel.dart';
import '../../../shared/widgets/terminal_table.dart';
import '../providers/overview_providers.dart';

class OverviewDashboardPage extends ConsumerWidget {
  const OverviewDashboardPage({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final assetsValue = ref.watch(assetsProvider);
    final walletsValue = ref.watch(walletsProvider);
    final alertsValue = ref.watch(alertsProvider);

    return SingleChildScrollView(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          TerminalPanel(
            title: 'Demo Briefing',
            subtitle: 'Launch-ready orientation for a first-time reviewer',
            child: AsyncValuePanel(
              value: alertsValue,
              data: (alerts) {
                final leadAlert = alerts.isNotEmpty ? alerts.first : null;
                return Wrap(
                  spacing: 16,
                  runSpacing: 12,
                  children: [
                    _BriefingChip(
                      label: 'Start Here',
                      value: 'Overview -> Markets -> Wallets -> Alerts',
                    ),
                    _BriefingChip(
                      label: 'Current Focus',
                      value: leadAlert?.title ?? 'Seeded surveillance queue ready',
                    ),
                    _BriefingChip(
                      label: 'Queue Load',
                      value: '${alerts.where((item) => item.status != 'closed').length} open cases',
                    ),
                  ],
                );
              },
            ),
          ),
          const SizedBox(height: 24),
          AsyncValuePanel(
            value: assetsValue,
            data: (assets) {
              final wallets = walletsValue.valueOrNull ?? const <WalletModel>[];
              final alerts = alertsValue.valueOrNull ?? const <AlertModel>[];
              return Wrap(
                spacing: 16,
                runSpacing: 16,
                children: [
                  SizedBox(
                    width: 240,
                    child: SummaryCard(
                      label: 'Tracked Assets',
                      value: '${assets.length}',
                      caption: '${assets.where((item) => item.isActive).length} active market entities',
                      accentColor: const Color(0xFF3DD9B4),
                    ),
                  ),
                  SizedBox(
                    width: 240,
                    child: SummaryCard(
                      label: 'Monitored Wallets',
                      value: '${wallets.length}',
                      caption: 'Watchlist entities with flow visibility',
                      accentColor: const Color(0xFF57A6FF),
                    ),
                  ),
                  SizedBox(
                    width: 240,
                    child: SummaryCard(
                      label: 'Open Alerts',
                      value: '${alerts.where((item) => item.status != 'closed').length}',
                      caption: 'New and under-review queue load',
                      accentColor: const Color(0xFFFFB454),
                    ),
                  ),
                  SizedBox(
                    width: 240,
                    child: SummaryCard(
                      label: 'Critical Alerts',
                      value: '${alerts.where((item) => item.severity == 'critical').length}',
                      caption: 'Highest severity terminal pressure',
                      accentColor: const Color(0xFFFF6B6B),
                    ),
                  ),
                ],
              );
            },
          ),
          const SizedBox(height: 24),
          _OverviewVisuals(
            assetsValue: assetsValue,
            walletsValue: walletsValue,
            alertsValue: alertsValue,
          ),
          const SizedBox(height: 24),
          TerminalPanel(
            title: 'Asset Coverage',
            subtitle: 'Tracked entities with latest signal posture',
            child: AsyncValuePanel(
              value: assetsValue,
              data: (assets) => TerminalTable(
                columns: const ['Symbol', 'Asset', 'Network', 'Status', 'Latest Severity', 'Signal Count'],
                rows: assets.map((asset) {
                  final signals = ref.watch(assetSignalsProvider(asset.id)).valueOrNull ?? const <SignalSummary>[];
                  final latest = signals.isNotEmpty ? signals.first : null;
                  return [
                    Text(
                      asset.symbol,
                      style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                    Text(asset.name),
                    Text(asset.network ?? '-'),
                    TerminalBadge(
                      label: asset.isActive ? 'ACTIVE' : 'INACTIVE',
                      color: statusColor(asset.isActive ? 'active' : 'inactive'),
                    ),
                    latest == null
                        ? const Text('--')
                        : TerminalBadge(
                            label: latest.severity.toUpperCase(),
                            color: severityColor(latest.severity),
                          ),
                    Text('${signals.length}'),
                  ];
                }).toList(),
              ),
            ),
          ),
          const SizedBox(height: 24),
          TerminalPanel(
            title: 'Recent Alert Queue',
            subtitle: 'Best demo entry points for investigation review',
            child: AsyncValuePanel(
              value: alertsValue,
              data: (alerts) => TerminalTable(
                columns: const ['Case', 'Severity', 'Status', 'Trigger', 'Updated'],
                rows: alerts.take(5).map((alert) {
                  return [
                    Text(alert.title, maxLines: 2, overflow: TextOverflow.ellipsis),
                    TerminalBadge(
                      label: alert.severity.toUpperCase(),
                      color: severityColor(alert.severity),
                    ),
                    TerminalBadge(
                      label: alert.status.toUpperCase(),
                      color: statusColor(alert.status),
                    ),
                    Text(alert.triggerScore?.toStringAsFixed(2) ?? '--'),
                    Text(formatShortDateTime(alert.updatedAt)),
                  ];
                }).toList(),
                emptyMessage: 'No alert queue is available yet.',
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _BriefingChip extends StatelessWidget {
  const _BriefingChip({
    required this.label,
    required this.value,
  });

  final String label;
  final String value;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: 300,
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: const Color(0xFF16213A),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: const Color(0xFF22304F)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            label,
            style: Theme.of(context).textTheme.bodySmall?.copyWith(
                  color: const Color(0xFF94A6C8),
                ),
          ),
          const SizedBox(height: 6),
          Text(
            value,
            style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                  fontWeight: FontWeight.w700,
                ),
          ),
        ],
      ),
    );
  }
}

class _OverviewVisuals extends ConsumerWidget {
  const _OverviewVisuals({
    required this.assetsValue,
    required this.walletsValue,
    required this.alertsValue,
  });

  final AsyncValue<List<AssetModel>> assetsValue;
  final AsyncValue<List<WalletModel>> walletsValue;
  final AsyncValue<List<AlertModel>> alertsValue;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final focusAsset = assetsValue.valueOrNull?.isNotEmpty == true ? assetsValue.valueOrNull!.first : null;
    final focusWallet = walletsValue.valueOrNull?.isNotEmpty == true ? walletsValue.valueOrNull!.first : null;

    return Column(
      children: [
        Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Expanded(
              child: TerminalPanel(
                title: 'Market Price Trend',
                subtitle: focusAsset == null ? 'No tracked asset available' : '${focusAsset.symbol} latest stored price snapshots',
                child: focusAsset == null
                    ? const Text('No tracked assets available.')
                    : AsyncValuePanel(
                        value: ref.watch(marketTicksProvider(focusAsset.id)),
                        data: (ticks) => TerminalLineChart(
                          points: ticks
                              .map((tick) => ChartPoint(
                                    label: formatChartTime(tick.recordedAt),
                                    value: tick.priceUsd.toDouble(),
                                  ))
                              .toList(),
                          color: const Color(0xFF3DD9B4),
                          valueFormatter: (value) => '\$${formatCompactNumber(value, decimals: 2)}',
                        ),
                      ),
              ),
            ),
            const SizedBox(width: 16),
            Expanded(
              child: TerminalPanel(
                title: 'Alert Severity Distribution',
                subtitle: 'Current alert queue mix by severity',
                child: AsyncValuePanel(
                  value: alertsValue,
                  data: (alerts) => TerminalDistributionChart(
                    slices: [
                      DistributionSlice(
                        label: 'Critical',
                        value: alerts.where((item) => item.severity == 'critical').length.toDouble(),
                        color: severityColor('critical'),
                      ),
                      DistributionSlice(
                        label: 'High',
                        value: alerts.where((item) => item.severity == 'high').length.toDouble(),
                        color: severityColor('high'),
                      ),
                      DistributionSlice(
                        label: 'Medium',
                        value: alerts.where((item) => item.severity == 'medium').length.toDouble(),
                        color: severityColor('medium'),
                      ),
                      DistributionSlice(
                        label: 'Low',
                        value: alerts.where((item) => item.severity == 'low').length.toDouble(),
                        color: severityColor('low'),
                      ),
                    ],
                  ),
                ),
              ),
            ),
          ],
        ),
        const SizedBox(height: 16),
        Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Expanded(
              child: TerminalPanel(
                title: 'Wallet Activity Trend',
                subtitle: focusWallet == null ? 'No monitored wallet available' : '${focusWallet.label} recent stored transfer amounts',
                child: focusWallet == null
                    ? const Text('No monitored wallets available.')
                    : AsyncValuePanel(
                        value: ref.watch(walletFlowsProvider(focusWallet.id)),
                        data: (flows) => TerminalLineChart(
                          points: flows
                              .map((flow) => ChartPoint(
                                    label: formatChartTime(flow.occurredAt),
                                    value: flow.amount.toDouble(),
                                  ))
                              .toList(),
                          color: const Color(0xFF57A6FF),
                          valueFormatter: (value) => formatCompactNumber(value, decimals: 2),
                        ),
                      ),
              ),
            ),
            const SizedBox(width: 16),
            Expanded(
              child: TerminalPanel(
                title: 'Signal History',
                subtitle: focusAsset == null ? 'No asset signal stream available' : '${focusAsset.symbol} score history from stored signals',
                child: focusAsset == null
                    ? const Text('No tracked assets available.')
                    : AsyncValuePanel(
                        value: ref.watch(assetSignalsProvider(focusAsset.id)),
                        data: (signals) => TerminalLineChart(
                          points: signals
                              .take(12)
                              .toList()
                              .reversed
                              .map((signal) => ChartPoint(
                                    label: formatChartTime(signal.observedAt),
                                    value: (signal.score ?? 0).toDouble(),
                                  ))
                              .toList(),
                          color: const Color(0xFFFFB454),
                          valueFormatter: (value) => value.toStringAsFixed(1),
                        ),
                      ),
              ),
            ),
          ],
        ),
      ],
    );
  }
}
