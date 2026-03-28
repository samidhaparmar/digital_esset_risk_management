import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../shared/data/terminal_api.dart';
import '../../../shared/models/asset.dart';
import '../../../shared/models/wallet.dart';
import '../../../shared/utils/terminal_formatting.dart';
import '../../../shared/widgets/async_value_panel.dart';
import '../../../shared/widgets/terminal_badge.dart';
import '../../../shared/widgets/terminal_line_chart.dart';
import '../../../shared/widgets/terminal_panel.dart';
import '../../../shared/widgets/terminal_table.dart';
import '../../overview/providers/overview_providers.dart';

class WalletIntelligencePage extends ConsumerWidget {
  const WalletIntelligencePage({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final walletsValue = ref.watch(walletsProvider);

    return SingleChildScrollView(
      child: AsyncValuePanel(
        value: walletsValue,
        loadingMessage: 'Loading wallet exposure and counterparty activity...',
        errorMessage: 'Unable to load wallet intelligence.',
        data: (wallets) {
          final selectedId = ref.watch(selectedWalletIdProvider);
          final focusWallet = _resolveFocusWallet(ref, wallets, selectedId);

          return Column(
            children: [
              if (focusWallet != null) ...[
                TerminalPanel(
                  title: 'Selected Wallet Briefing',
                  subtitle: 'Immediate context for demo walkthroughs and analyst review',
                  child: AsyncValuePanel(
                    value: ref.watch(walletRelationshipsProvider(focusWallet.id)),
                    data: (relationships) => Wrap(
                      spacing: 12,
                      runSpacing: 12,
                      children: [
                        _BriefingStat(label: 'Wallet', value: focusWallet.label),
                        _BriefingStat(label: 'Risk', value: focusWallet.riskLevel.toUpperCase()),
                        _BriefingStat(label: 'Cluster', value: relationships.clusterLabel ?? 'No cluster yet'),
                        _BriefingStat(
                          label: 'Top Counterparties',
                          value: '${relationships.topRelated.length}',
                        ),
                      ],
                    ),
                  ),
                ),
                const SizedBox(height: 24),
                Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Expanded(
                      child: TerminalPanel(
                        title: 'Wallet Activity Trend',
                        subtitle: '${focusWallet.label} recent transfer amounts',
                        trailing: OutlinedButton(
                          onPressed: () => _toggleWalletWatchlist(context, ref, focusWallet),
                          child: Text(
                            focusWallet.monitored ? 'Remove From Watchlist' : 'Add To Watchlist',
                          ),
                        ),
                        child: AsyncValuePanel(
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
                        title: 'Wallet Signal History',
                        subtitle: '${focusWallet.label} score evolution from stored signals',
                        child: AsyncValuePanel(
                          value: ref.watch(walletSignalsProvider(focusWallet.id)),
                          data: (signals) => TerminalLineChart(
                            points: signals
                                .take(16)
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
                const SizedBox(height: 24),
                Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Expanded(
                      child: TerminalPanel(
                        title: 'Top Related Wallets',
                        subtitle: 'Counterparties ranked by recent total transfer volume',
                        child: AsyncValuePanel(
                          value: ref.watch(walletRelationshipsProvider(focusWallet.id)),
                          data: (relationships) => Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              if (relationships.clusterLabel != null) ...[
                                Text(
                                  relationships.clusterLabel!,
                                  style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                                        fontWeight: FontWeight.w700,
                                      ),
                                ),
                                const SizedBox(height: 6),
                              ],
                              if (relationships.summary != null) ...[
                                Text(
                                  relationships.summary!,
                                  style: Theme.of(context).textTheme.bodySmall?.copyWith(
                                        color: const Color(0xFF94A6C8),
                                        height: 1.4,
                                      ),
                                ),
                                const SizedBox(height: 12),
                              ],
                              _RelationshipList(
                                items: relationships.topRelated,
                                emptyMessage: 'No related counterparties observed yet.',
                              ),
                            ],
                          ),
                        ),
                      ),
                    ),
                    const SizedBox(width: 16),
                    Expanded(
                      child: TerminalPanel(
                        title: 'Recent Inbound / Outbound',
                        subtitle: 'Latest connection directions for the selected wallet',
                        child: AsyncValuePanel(
                          value: ref.watch(walletRelationshipsProvider(focusWallet.id)),
                          data: (relationships) => Column(
                            children: [
                              _RelationshipList(
                                title: 'Inbound',
                                items: relationships.recentInbound.take(4).toList(),
                                emptyMessage: 'No inbound counterparties yet.',
                              ),
                              const SizedBox(height: 14),
                              _RelationshipList(
                                title: 'Outbound',
                                items: relationships.recentOutbound.take(4).toList(),
                                emptyMessage: 'No outbound counterparties yet.',
                              ),
                            ],
                          ),
                        ),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 24),
                TerminalPanel(
                  title: 'Entity Hints',
                  subtitle: 'Lightweight clustering and repeated interaction heuristics',
                  child: AsyncValuePanel(
                    value: ref.watch(walletRelationshipsProvider(focusWallet.id)),
                    data: (relationships) => _ClusterHintList(hints: relationships.entityHints),
                  ),
                ),
                const SizedBox(height: 24),
              ],
              TerminalPanel(
                title: 'Wallet Intelligence Grid',
                subtitle: 'Watchlisted wallets, exposure context, and latest backend signals',
                child: TerminalTable(
                  columns: const ['Wallet', 'Watchlist', 'Address', 'Risk', 'Latest Signal', 'Severity'],
                  rows: wallets.map((wallet) {
                    final signals = ref.watch(walletSignalsProvider(wallet.id)).valueOrNull ?? const <SignalSummary>[];
                    final latest = signals.isNotEmpty ? signals.first : null;
                    final isSelected = focusWallet?.id == wallet.id;
                    return [
                      InkWell(
                        onTap: () => ref.read(selectedWalletIdProvider.notifier).state = wallet.id,
                        child: Text(
                          wallet.label,
                          style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                                fontWeight: FontWeight.w700,
                                color: isSelected ? const Color(0xFF3DD9B4) : null,
                              ),
                        ),
                      ),
                      TerminalBadge(
                        label: wallet.monitored ? 'WATCHED' : 'OFF',
                        color: statusColor(wallet.monitored ? 'active' : 'inactive'),
                      ),
                      Text(formatAddress(wallet.address)),
                      TerminalBadge(
                        label: wallet.riskLevel.toUpperCase(),
                        color: riskColor(wallet.riskLevel),
                      ),
                      Text(latest?.signalType ?? 'Awaiting refresh'),
                      latest == null
                          ? const Text('--')
                          : TerminalBadge(
                              label: latest.severity.toUpperCase(),
                              color: severityColor(latest.severity),
                            ),
                    ];
                  }).toList(),
                  emptyMessage: 'No monitored wallets available yet.',
                ),
              ),
              if (focusWallet != null) ...[
                const SizedBox(height: 24),
                TerminalPanel(
                  title: 'Recent Wallet Transfers',
                  subtitle: '${focusWallet.label} latest stored transfer ledger',
                  child: AsyncValuePanel(
                    value: ref.watch(walletFlowsProvider(focusWallet.id)),
                    data: (flows) => TerminalTable(
                      columns: const ['Direction', 'Amount', 'Counterparty', 'Occurred'],
                      rows: flows.reversed.take(12).toList().reversed.map((flow) {
                        return [
                          TerminalBadge(
                            label: flow.direction.toUpperCase(),
                            color: flow.direction == 'in'
                                ? const Color(0xFF3DD9B4)
                                : const Color(0xFFFFB454),
                          ),
                          Text(formatCompactNumber(flow.amount, decimals: 2)),
                          Text(formatAddress(flow.counterpartyAddress ?? '-')),
                          Text(formatShortDateTime(flow.occurredAt)),
                        ];
                      }).toList(),
                      emptyMessage: 'No wallet flow history available yet.',
                    ),
                  ),
                ),
              ],
            ],
          );
        },
      ),
    );
  }

  WalletModel? _resolveFocusWallet(WidgetRef ref, List<WalletModel> wallets, int? selectedId) {
    if (wallets.isEmpty) {
      return null;
    }
    WalletModel? resolved;
    if (selectedId != null) {
      for (final wallet in wallets) {
        if (wallet.id == selectedId) {
          resolved = wallet;
          break;
        }
      }
    }
    resolved ??= wallets.first;
    if (selectedId == null || resolved.id != selectedId) {
      WidgetsBinding.instance.addPostFrameCallback((_) {
        ref.read(selectedWalletIdProvider.notifier).state = resolved!.id;
      });
    }
    return resolved;
  }

  Future<void> _toggleWalletWatchlist(
    BuildContext context,
    WidgetRef ref,
    WalletModel wallet,
  ) async {
    try {
      await ref.read(terminalApiProvider).updateWalletWatchlist(
            walletId: wallet.id,
            watched: !wallet.monitored,
          );
      ref.invalidate(walletsProvider);
      ref.invalidate(walletRelationshipsProvider(wallet.id));
    } catch (error) {
      if (!context.mounted) {
        return;
      }
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Unable to update wallet watchlist: ${describeApiError(error)}')),
      );
    }
  }
}

class _BriefingStat extends StatelessWidget {
  const _BriefingStat({
    required this.label,
    required this.value,
  });

  final String label;
  final String value;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: 220,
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
            style: Theme.of(context).textTheme.bodyMedium?.copyWith(fontWeight: FontWeight.w700),
          ),
        ],
      ),
    );
  }
}

class _RelationshipList extends StatelessWidget {
  const _RelationshipList({
    required this.items,
    required this.emptyMessage,
    this.title,
  });

  final String? title;
  final List<WalletRelationshipModel> items;
  final String emptyMessage;

  @override
  Widget build(BuildContext context) {
    if (items.isEmpty) {
      return Text(
        emptyMessage,
        style: Theme.of(context).textTheme.bodySmall?.copyWith(
              color: const Color(0xFF94A6C8),
            ),
      );
    }

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        if (title != null) ...[
          Text(
            title!,
            style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                  fontWeight: FontWeight.w700,
                ),
          ),
          const SizedBox(height: 10),
        ],
        ...items.map(
          (item) => Container(
            margin: const EdgeInsets.only(bottom: 10),
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: const Color(0xFF16213A),
              borderRadius: BorderRadius.circular(14),
              border: Border.all(color: const Color(0xFF22304F)),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Expanded(
                      child: Text(
                        item.label ?? formatAddress(item.counterpartyAddress),
                        style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                              fontWeight: FontWeight.w700,
                            ),
                      ),
                    ),
                    TerminalBadge(
                      label: item.relationshipType.toUpperCase(),
                      color: item.relationshipType == 'bidirectional'
                          ? const Color(0xFF57A6FF)
                          : const Color(0xFF3DD9B4),
                    ),
                  ],
                ),
                const SizedBox(height: 8),
                Text(
                  formatAddress(item.counterpartyAddress),
                  style: Theme.of(context).textTheme.bodySmall?.copyWith(
                        color: const Color(0xFF94A6C8),
                      ),
                ),
                const SizedBox(height: 8),
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: [
                    TerminalBadge(
                      label: 'IN ${item.inboundTransferCount}',
                      color: const Color(0xFF3DD9B4),
                    ),
                    TerminalBadge(
                      label: 'OUT ${item.outboundTransferCount}',
                      color: const Color(0xFFFFB454),
                    ),
                    if (item.monitored)
                      TerminalBadge(
                        label: 'WATCHLISTED',
                        color: const Color(0xFF57A6FF),
                      ),
                  ],
                ),
                const SizedBox(height: 8),
                Text(
                  'Volume ${formatCompactNumber(item.totalVolume)} · Last seen ${formatShortDateTime(item.lastSeenAt)}',
                  style: Theme.of(context).textTheme.bodySmall?.copyWith(
                        color: const Color(0xFFCBD5E1),
                      ),
                ),
              ],
            ),
          ),
        ),
      ],
    );
  }
}

class _ClusterHintList extends StatelessWidget {
  const _ClusterHintList({required this.hints});

  final List<WalletClusterHintModel> hints;

  @override
  Widget build(BuildContext context) {
    if (hints.isEmpty) {
      return const Text(
        'No clustering hints available yet.',
        style: TextStyle(color: Color(0xFF94A6C8)),
      );
    }

    return Column(
      children: hints
          .map(
            (hint) => Container(
              width: double.infinity,
              margin: const EdgeInsets.only(bottom: 10),
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: const Color(0xFF16213A),
                borderRadius: BorderRadius.circular(12),
                border: Border.all(color: const Color(0xFF22304F)),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Expanded(
                        child: Text(
                          hint.title,
                          style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                                fontWeight: FontWeight.w700,
                              ),
                        ),
                      ),
                      TerminalBadge(
                        label: hint.confidence.toUpperCase(),
                        color: statusColor(hint.confidence == 'high' ? 'active' : 'pending'),
                      ),
                    ],
                  ),
                  const SizedBox(height: 8),
                  Text(
                    hint.summary,
                    style: Theme.of(context).textTheme.bodySmall?.copyWith(
                          color: const Color(0xFFCBD5E1),
                          height: 1.4,
                        ),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    'Direction: ${hint.dominantDirection} · Counterparties: ${hint.walletCount}',
                    style: Theme.of(context).textTheme.bodySmall?.copyWith(
                          color: const Color(0xFF94A6C8),
                        ),
                  ),
                  const SizedBox(height: 8),
                  Wrap(
                    spacing: 6,
                    runSpacing: 6,
                    children: hint.supportingCounterparties
                        .map(
                          (item) => TerminalBadge(
                            label: item.length > 18 ? '${item.substring(0, 18)}...' : item,
                            color: const Color(0xFF57A6FF),
                          ),
                        )
                        .toList(),
                  ),
                ],
              ),
            ),
          )
          .toList(),
    );
  }
}
