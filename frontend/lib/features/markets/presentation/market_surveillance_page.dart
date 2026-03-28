import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../shared/data/terminal_api.dart';
import '../../../shared/models/asset.dart';
import '../../../shared/utils/terminal_formatting.dart';
import '../../../shared/widgets/async_value_panel.dart';
import '../../../shared/widgets/terminal_badge.dart';
import '../../../shared/widgets/terminal_line_chart.dart';
import '../../../shared/widgets/terminal_panel.dart';
import '../../../shared/widgets/terminal_table.dart';
import '../../overview/providers/overview_providers.dart';

class MarketSurveillancePage extends ConsumerWidget {
  const MarketSurveillancePage({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final assetsValue = ref.watch(assetsProvider);

    return SingleChildScrollView(
      child: AsyncValuePanel(
        value: assetsValue,
        loadingMessage: 'Loading tracked assets and signal context...',
        errorMessage: 'Unable to load market surveillance data.',
        data: (assets) {
          final selectedId = ref.watch(selectedMarketAssetIdProvider);
          final focusAsset = _resolveFocusAsset(ref, assets, selectedId);

          return Column(
            children: [
              if (focusAsset != null) ...[
                TerminalPanel(
                  title: 'Selected Asset Briefing',
                  subtitle: 'Focused market context for the current presentation view',
                  child: AsyncValuePanel(
                    value: ref.watch(assetSignalsProvider(focusAsset.id)),
                    data: (signals) {
                      final latest = signals.isNotEmpty ? signals.first : null;
                      return Wrap(
                        spacing: 12,
                        runSpacing: 12,
                        children: [
                          _BriefingStat(label: 'Asset', value: '${focusAsset.symbol} · ${focusAsset.name}'),
                          _BriefingStat(label: 'Network', value: focusAsset.network ?? '-'),
                          _BriefingStat(label: 'Signal Count', value: '${signals.length}'),
                          _BriefingStat(label: 'Lead Signal', value: latest?.signalType ?? 'Awaiting refresh'),
                        ],
                      );
                    },
                  ),
                ),
                const SizedBox(height: 24),
                Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Expanded(
                      child: TerminalPanel(
                        title: 'Market Price Trend',
                        subtitle: '${focusAsset.symbol} stored price series',
                        trailing: _WatchlistButton(
                          label: focusAsset.isActive ? 'Remove From Watchlist' : 'Add To Watchlist',
                          onPressed: () => _toggleAssetWatchlist(context, ref, focusAsset),
                        ),
                        child: AsyncValuePanel(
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
                        title: 'Market Volume Trend',
                        subtitle: '${focusAsset.symbol} 24h volume snapshots',
                        child: AsyncValuePanel(
                          value: ref.watch(marketTicksProvider(focusAsset.id)),
                          data: (ticks) => TerminalLineChart(
                            points: ticks
                                .map((tick) => ChartPoint(
                                      label: formatChartTime(tick.recordedAt),
                                      value: (tick.volume24hUsd ?? 0).toDouble(),
                                    ))
                                .toList(),
                            color: const Color(0xFF57A6FF),
                            valueFormatter: (value) => '\$${formatCompactNumber(value)}',
                          ),
                        ),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 24),
                TerminalPanel(
                  title: 'Asset Signal History',
                  subtitle: '${focusAsset.symbol} latest signal score path',
                  child: AsyncValuePanel(
                    value: ref.watch(assetSignalsProvider(focusAsset.id)),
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
                const SizedBox(height: 24),
              ],
              TerminalPanel(
                title: 'Asset Signal Matrix',
                subtitle: 'Tracked market watchlist with latest observed metrics',
                child: TerminalTable(
                  columns: const ['Asset', 'Watchlist', 'Latest Signal', 'Severity', 'Score', 'Observed'],
                  rows: assets.map((asset) {
                    final signals = ref.watch(assetSignalsProvider(asset.id)).valueOrNull ?? const <SignalSummary>[];
                    final latest = signals.isNotEmpty ? signals.first : null;
                    final isSelected = focusAsset?.id == asset.id;
                    return [
                      InkWell(
                        onTap: () => ref.read(selectedMarketAssetIdProvider.notifier).state = asset.id,
                        child: Text(
                          '${asset.symbol} · ${asset.name}',
                          style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                                fontWeight: FontWeight.w700,
                                color: isSelected ? const Color(0xFF3DD9B4) : null,
                              ),
                        ),
                      ),
                      TerminalBadge(
                        label: asset.isActive ? 'WATCHED' : 'OFF',
                        color: statusColor(asset.isActive ? 'active' : 'inactive'),
                      ),
                      Text(latest?.signalType ?? 'Awaiting refresh'),
                      latest == null
                          ? const Text('--')
                          : TerminalBadge(
                              label: latest.severity.toUpperCase(),
                              color: severityColor(latest.severity),
                            ),
                      Text(latest?.score?.toStringAsFixed(2) ?? '--'),
                      Text(latest == null ? '--' : formatShortDateTime(latest.observedAt)),
                    ];
                  }).toList(),
                  emptyMessage: 'No tracked assets available yet.',
                ),
              ),
            ],
          );
        },
      ),
    );
  }

  AssetModel? _resolveFocusAsset(WidgetRef ref, List<AssetModel> assets, int? selectedId) {
    if (assets.isEmpty) {
      return null;
    }
    AssetModel? resolved;
    if (selectedId != null) {
      for (final asset in assets) {
        if (asset.id == selectedId) {
          resolved = asset;
          break;
        }
      }
    }
    resolved ??= assets.first;
    if (selectedId == null || resolved.id != selectedId) {
      WidgetsBinding.instance.addPostFrameCallback((_) {
        ref.read(selectedMarketAssetIdProvider.notifier).state = resolved!.id;
      });
    }
    return resolved;
  }

  Future<void> _toggleAssetWatchlist(
    BuildContext context,
    WidgetRef ref,
    AssetModel asset,
  ) async {
    try {
      await ref.read(terminalApiProvider).updateAssetWatchlist(
            assetId: asset.id,
            watched: !asset.isActive,
          );
      ref.invalidate(assetsProvider);
    } catch (error) {
      if (!context.mounted) {
        return;
      }
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Unable to update asset watchlist: ${describeApiError(error)}')),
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

class _WatchlistButton extends StatelessWidget {
  const _WatchlistButton({
    required this.label,
    required this.onPressed,
  });

  final String label;
  final VoidCallback onPressed;

  @override
  Widget build(BuildContext context) {
    return OutlinedButton(
      onPressed: onPressed,
      child: Text(label),
    );
  }
}
