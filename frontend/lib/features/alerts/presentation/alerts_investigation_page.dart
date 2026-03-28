import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../shared/data/terminal_api.dart';
import '../../../shared/models/alert.dart';
import '../../../shared/models/wallet.dart';
import '../../../shared/utils/terminal_formatting.dart';
import '../../../shared/widgets/async_value_panel.dart';
import '../../../shared/widgets/terminal_badge.dart';
import '../../../shared/widgets/terminal_distribution_chart.dart';
import '../../../shared/widgets/terminal_panel.dart';
import '../../../shared/widgets/terminal_table.dart';
import '../../overview/providers/overview_providers.dart';
import '../providers/alerts_providers.dart';

class AlertsInvestigationPage extends ConsumerWidget {
  const AlertsInvestigationPage({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final alertsValue = ref.watch(alertsProvider);
    final selectedAlertId = ref.watch(selectedAlertIdProvider);

    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Expanded(
          flex: 3,
          child: Column(
            children: [
              TerminalPanel(
                title: 'Alert Severity Distribution',
                subtitle: 'Current queue mix by severity',
                child: AsyncValuePanel(
                  value: alertsValue,
                  loadingMessage: 'Loading alert queue...',
                  errorMessage: 'Unable to load alerts.',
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
              const SizedBox(height: 16),
              TerminalPanel(
                title: 'Alert Queue',
                subtitle: 'Case queue for analyst review and escalation',
                child: AsyncValuePanel(
                  value: alertsValue,
                  loadingMessage: 'Refreshing alert queue...',
                  errorMessage: 'Unable to load the alert queue.',
                  data: (alerts) {
                    final selectedStillExists = alerts.any((item) => item.id == selectedAlertId);
                    if (alerts.isNotEmpty && (selectedAlertId == null || !selectedStillExists)) {
                      WidgetsBinding.instance.addPostFrameCallback((_) {
                        ref.read(selectedAlertIdProvider.notifier).state = alerts.first.id;
                      });
                    }

                    return Column(
                      children: [
                        Wrap(
                          spacing: 12,
                          runSpacing: 12,
                          children: [
                            _QueueChip(
                              label: 'Open Cases',
                              value: '${alerts.where((item) => item.status != 'closed').length}',
                            ),
                            _QueueChip(
                              label: 'Priority',
                              value: '${alerts.where((item) => item.severity == 'critical' || item.severity == 'high').length}',
                            ),
                            _QueueChip(
                              label: 'Lead Case',
                              value: alerts.isEmpty ? 'None' : '#${alerts.first.id}',
                            ),
                          ],
                        ),
                        const SizedBox(height: 12),
                        TerminalTable(
                          columns: const ['ID', 'Title', 'Severity', 'Status', 'Trigger Score'],
                          rows: alerts.map((alert) {
                            final isSelected = selectedAlertId == alert.id;
                            return [
                              InkWell(
                                onTap: () => ref.read(selectedAlertIdProvider.notifier).state = alert.id,
                                child: Text(
                                  '#${alert.id}',
                                  style: TextStyle(
                                    color: isSelected ? const Color(0xFF3DD9B4) : null,
                                    fontWeight: isSelected ? FontWeight.w700 : FontWeight.w500,
                                  ),
                                ),
                              ),
                              Text(alert.title, maxLines: 2, overflow: TextOverflow.ellipsis),
                              TerminalBadge(
                                label: alert.severity.toUpperCase(),
                                color: severityColor(alert.severity),
                              ),
                              TerminalBadge(
                                label: alert.status.toUpperCase(),
                                color: statusColor(alert.status),
                              ),
                              Text(alert.triggerScore?.toStringAsFixed(2) ?? '-'),
                            ];
                          }).toList(),
                          emptyMessage: 'No alerts are currently available.',
                        ),
                      ],
                    );
                  },
                ),
              ),
            ],
          ),
        ),
        const SizedBox(width: 16),
        Expanded(
          flex: 2,
          child: selectedAlertId == null
              ? const TerminalPanel(
                  title: 'Case File',
                  subtitle: 'Select an alert to inspect evidence and investigation state',
                  child: _EmptyState(message: 'No alert selected.'),
                )
              : _AlertDetailPanel(alertId: selectedAlertId),
        ),
      ],
    );
  }
}

class _QueueChip extends StatelessWidget {
  const _QueueChip({
    required this.label,
    required this.value,
  });

  final String label;
  final String value;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: 180,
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

class _AlertDetailPanel extends ConsumerWidget {
  const _AlertDetailPanel({required this.alertId});

  final int alertId;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final detailValue = ref.watch(alertDetailProvider(alertId));

    return TerminalPanel(
      title: 'Case File',
      subtitle: 'Structured evidence, activity, and analyst notes',
      child: AsyncValuePanel(
        value: detailValue,
        loadingMessage: 'Loading investigation context...',
        errorMessage: 'Unable to load the alert case file.',
        data: (detail) => _AlertWorkspace(alertId: alertId, detail: detail),
      ),
    );
  }
}

class _AlertWorkspace extends ConsumerStatefulWidget {
  const _AlertWorkspace({
    required this.alertId,
    required this.detail,
  });

  final int alertId;
  final AlertDetailModel detail;

  @override
  ConsumerState<_AlertWorkspace> createState() => _AlertWorkspaceState();
}

class _AlertWorkspaceState extends ConsumerState<_AlertWorkspace> {
  late final TextEditingController _noteController;
  bool _submittingNote = false;

  @override
  void initState() {
    super.initState();
    _noteController = TextEditingController();
  }

  @override
  void dispose() {
    _noteController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final detail = widget.detail;
    final investigationId = detail.investigation?.id;
    final investigationValue = investigationId == null
        ? null
        : ref.watch(investigationDetailProvider(investigationId));
    final relationshipValue = detail.wallet == null
        ? null
        : ref.watch(walletRelationshipsProvider(detail.wallet!.id));

    return SingleChildScrollView(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _CaseHeader(detail: detail),
          const SizedBox(height: 18),
          _MetadataGrid(detail: detail),
          const SizedBox(height: 18),
          _SectionTitle(title: 'Why This Alert Triggered'),
          const SizedBox(height: 10),
          _TriggerReasoning(detail: detail),
          const SizedBox(height: 18),
          _SectionTitle(title: 'Triage Intelligence'),
          const SizedBox(height: 10),
          _AlertIntelligenceCard(detail: detail),
          const SizedBox(height: 18),
          if (detail.wallet != null) ...[
            _SectionTitle(title: 'Wallet Relationship Intelligence'),
            const SizedBox(height: 10),
            AsyncValuePanel(
              value: relationshipValue!,
              loadingMessage: 'Loading wallet relationship context...',
              errorMessage: 'Unable to load related wallet activity.',
              data: (relationships) => _RelationshipSnapshot(snapshot: relationships),
            ),
            const SizedBox(height: 18),
          ],
          _SectionTitle(title: 'Investigation Summary'),
          const SizedBox(height: 10),
          investigationValue == null
              ? _SummaryCard(
                  title: 'No investigation record yet',
                  child: const _EmptyState(
                    message: 'The first analyst action will create the linked investigation automatically.',
                  ),
                )
              : AsyncValuePanel(
                  value: investigationValue,
                  loadingMessage: 'Loading linked investigation...',
                  errorMessage: 'Unable to load the linked investigation.',
                  data: (investigation) => _InvestigationSummaryCard(
                    investigation: investigation,
                    linkedAlert: detail,
                  ),
                ),
          if (detail.investigationSummary != null) ...[
            const SizedBox(height: 18),
            _SummaryCard(
              title: detail.investigationSummary!.headline,
              child: _GeneratedSummary(detail.investigationSummary!),
            ),
          ],
          const SizedBox(height: 18),
          _SectionTitle(title: 'Recent Activity'),
          const SizedBox(height: 10),
          _ActivityTimeline(
            items: investigationValue?.valueOrNull?.activity ?? detail.activity,
            emptyMessage: 'No case activity captured yet.',
          ),
          const SizedBox(height: 18),
          _SectionTitle(title: 'Analyst Notes'),
          const SizedBox(height: 10),
          TextField(
            controller: _noteController,
            maxLines: 4,
            decoration: const InputDecoration(
              hintText: 'Add analyst note, evidence interpretation, or disposition summary...',
            ),
          ),
          const SizedBox(height: 12),
          Align(
            alignment: Alignment.centerRight,
            child: FilledButton(
              onPressed: _submittingNote ? null : _submitNote,
              child: Text(_submittingNote ? 'Saving...' : 'Add Note'),
            ),
          ),
          const SizedBox(height: 14),
          if (detail.notes.isEmpty)
            const _EmptyState(message: 'No notes added yet.')
          else
            _NotesTimeline(notes: detail.notes),
        ],
      ),
    );
  }

  Future<void> _submitNote() async {
    final body = _noteController.text.trim();
    if (body.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Note body cannot be empty.')),
      );
      return;
    }

    setState(() {
      _submittingNote = true;
    });

    try {
      await ref.read(terminalApiProvider).createAlertNote(
            alertId: widget.alertId,
            body: body,
          );
      _noteController.clear();
      _refreshDetail();
    } catch (error) {
      if (!mounted) {
        return;
      }
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Unable to save note: ${describeApiError(error)}')),
      );
    } finally {
      if (mounted) {
        setState(() {
          _submittingNote = false;
        });
      }
    }
  }

  void _refreshDetail() {
    ref.invalidate(alertsProvider);
    ref.invalidate(alertDetailProvider(widget.alertId));
    if (widget.detail.wallet != null) {
      ref.invalidate(walletRelationshipsProvider(widget.detail.wallet!.id));
    }
    if (widget.detail.investigation != null) {
      ref.invalidate(investigationDetailProvider(widget.detail.investigation!.id));
    }
  }
}

class _CaseHeader extends StatelessWidget {
  const _CaseHeader({required this.detail});

  final AlertDetailModel detail;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: const Color(0xFF16213A),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: const Color(0xFF22304F)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Expanded(
                child: Text(
                  detail.title,
                  style: Theme.of(context).textTheme.titleLarge?.copyWith(
                        fontWeight: FontWeight.w700,
                      ),
                ),
              ),
              TerminalBadge(
                label: detail.severity.toUpperCase(),
                color: severityColor(detail.severity),
              ),
              const SizedBox(width: 8),
              TerminalBadge(
                label: detail.status.toUpperCase(),
                color: statusColor(detail.status),
              ),
            ],
          ),
          const SizedBox(height: 10),
          Text(
            detail.message,
            style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                  color: const Color(0xFFCBD5E1),
                  height: 1.45,
                ),
          ),
          const SizedBox(height: 12),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              _InlineMeta(label: 'Alert ID', value: '#${detail.id}'),
              _InlineMeta(label: 'Created', value: formatShortDateTime(detail.createdAt)),
              _InlineMeta(label: 'Updated', value: formatShortDateTime(detail.updatedAt)),
              _InlineMeta(label: 'Signal', value: detail.signal?.signalType ?? '-'),
            ],
          ),
        ],
      ),
    );
  }
}

class _MetadataGrid extends StatelessWidget {
  const _MetadataGrid({required this.detail});

  final AlertDetailModel detail;

  @override
  Widget build(BuildContext context) {
    final observedMetric = detail.details?['metric_value'] ?? detail.signal?.metricValue;
    final threshold = detail.details?['threshold'];

    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Expanded(
          child: _SummaryCard(
            title: 'Affected Context',
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                _DetailRow(label: 'Asset', value: detail.asset == null ? '-' : '${detail.asset!.symbol} · ${detail.asset!.name}'),
                _DetailRow(label: 'Wallet', value: detail.wallet?.label ?? '-'),
                _DetailRow(label: 'Wallet Address', value: detail.wallet == null ? '-' : formatAddress(detail.wallet!.address)),
                _DetailRow(
                  label: 'Watchlist',
                  value: detail.wallet != null
                      ? (detail.wallet!.monitored ? 'Monitored' : 'Not monitored')
                      : (detail.asset?.isActive == true ? 'Tracked asset' : 'Not tracked'),
                ),
              ],
            ),
          ),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: _SummaryCard(
            title: 'Alert Metrics',
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                _DetailRow(label: 'Trigger Score', value: detail.triggerScore?.toStringAsFixed(2) ?? '-'),
                _DetailRow(label: 'Observed Metric', value: observedMetric?.toString() ?? '-'),
                _DetailRow(label: 'Threshold', value: threshold?.toString() ?? '-'),
                _DetailRow(label: 'Signal Time', value: detail.signal == null ? '-' : formatShortDateTime(detail.signal!.observedAt)),
              ],
            ),
          ),
        ),
      ],
    );
  }
}

class _TriggerReasoning extends StatelessWidget {
  const _TriggerReasoning({required this.detail});

  final AlertDetailModel detail;

  @override
  Widget build(BuildContext context) {
    final threshold = detail.details?['threshold'];
    final metric = detail.details?['metric_value'];

    return Row(
      children: [
        Expanded(
          child: _ReasonCard(
            title: 'Signal Threshold',
            body: detail.signal == null
                ? 'Alert triggered from stored alert state.'
                : '${detail.signal!.signalType} exceeded its configured surveillance threshold.',
            footer: 'Observed ${metric ?? '-'} vs threshold ${threshold ?? '-'}',
          ),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: _ReasonCard(
            title: 'Risk Weighting',
            body: 'Severity is derived from the stored signal severity and alert trigger score.',
            footer: 'Severity ${detail.severity.toUpperCase()} · Score ${detail.triggerScore?.toStringAsFixed(2) ?? '-'}',
          ),
        ),
      ],
    );
  }
}

class _AlertIntelligenceCard extends StatelessWidget {
  const _AlertIntelligenceCard({required this.detail});

  final AlertDetailModel detail;

  @override
  Widget build(BuildContext context) {
    final repeatedCount = detail.details?['repeated_trigger_count'];
    final mergedCount = detail.details?['merged_signal_count'];
    final triageRank = detail.details?['triage_rank'];
    final reasons = (detail.details?['triage_reasons'] as List<dynamic>? ?? const []).cast<dynamic>();

    return _SummaryCard(
      title: 'Deduplication and ranking',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              _InlineMeta(label: 'Triage', value: triageRank?.toString() ?? 'Standard review'),
              _InlineMeta(label: 'Merged Signals', value: mergedCount?.toString() ?? '1'),
              _InlineMeta(label: 'Repeat Count', value: repeatedCount?.toString() ?? '1'),
            ],
          ),
          const SizedBox(height: 12),
          if (reasons.isEmpty)
            const _EmptyState(message: 'No additional triage signals were recorded.')
          else
            Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: reasons
                  .map(
                    (reason) => Padding(
                      padding: const EdgeInsets.only(bottom: 8),
                      child: Text(
                        '- $reason',
                        style: Theme.of(context).textTheme.bodySmall?.copyWith(
                              color: const Color(0xFFCBD5E1),
                              height: 1.4,
                            ),
                      ),
                    ),
                  )
                  .toList(),
            ),
        ],
      ),
    );
  }
}

class _RelationshipSnapshot extends StatelessWidget {
  const _RelationshipSnapshot({required this.snapshot});

  final WalletRelationshipSnapshotModel snapshot;

  @override
  Widget build(BuildContext context) {
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Expanded(
          child: _SummaryCard(
            title: 'Top Related',
            child: _MiniRelationshipList(
              items: snapshot.topRelated.take(4).toList(),
              emptyMessage: 'No related counterparties yet.',
            ),
          ),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: _SummaryCard(
            title: 'Recent Connections',
            child: _MiniRelationshipList(
              items: [
                ...snapshot.recentInbound.take(2),
                ...snapshot.recentOutbound.take(2),
              ],
              emptyMessage: 'No recent inbound or outbound connections.',
            ),
          ),
        ),
      ],
    );
  }
}

class _InvestigationSummaryCard extends ConsumerStatefulWidget {
  const _InvestigationSummaryCard({
    required this.investigation,
    required this.linkedAlert,
  });

  final InvestigationModel investigation;
  final AlertDetailModel linkedAlert;

  @override
  ConsumerState<_InvestigationSummaryCard> createState() => _InvestigationSummaryCardState();
}

class _GeneratedSummary extends StatelessWidget {
  const _GeneratedSummary(this.summary);

  final InvestigationSummaryModel summary;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: [
            TerminalBadge(
              label: summary.riskLevel.toUpperCase(),
              color: severityColor(summary.riskLevel),
            ),
            TerminalBadge(
              label: summary.statusLabel.toUpperCase(),
              color: statusColor(summary.statusLabel),
            ),
          ],
        ),
        const SizedBox(height: 12),
        ...summary.keyPoints.map(
          (point) => Padding(
            padding: const EdgeInsets.only(bottom: 8),
            child: Text(
              '- $point',
              style: Theme.of(context).textTheme.bodySmall?.copyWith(
                    color: const Color(0xFFCBD5E1),
                    height: 1.4,
                  ),
            ),
          ),
        ),
        if (summary.relationshipSummary != null) ...[
          const SizedBox(height: 6),
          Text(
            summary.relationshipSummary!,
            style: Theme.of(context).textTheme.bodySmall?.copyWith(
                  color: const Color(0xFF94A6C8),
                  height: 1.4,
                ),
          ),
        ],
        if (summary.latestNote != null) ...[
          const SizedBox(height: 10),
          Text(
            'Latest note: ${summary.latestNote!}',
            style: Theme.of(context).textTheme.bodySmall?.copyWith(
                  color: const Color(0xFFE6EDF7),
                ),
          ),
        ],
        if (summary.nextAction != null) ...[
          const SizedBox(height: 10),
          Text(
            'Next action: ${summary.nextAction!}',
            style: Theme.of(context).textTheme.bodySmall?.copyWith(
                  color: const Color(0xFFFFB454),
                  fontWeight: FontWeight.w600,
                ),
          ),
        ],
      ],
    );
  }
}

class _InvestigationSummaryCardState extends ConsumerState<_InvestigationSummaryCard> {
  bool _saving = false;
  late String _selectedStatus;

  @override
  void initState() {
    super.initState();
    _selectedStatus = widget.linkedAlert.status;
  }

  @override
  Widget build(BuildContext context) {
    return _SummaryCard(
      title: widget.investigation.title,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _DetailRow(label: 'Case Status', value: widget.investigation.status),
          _DetailRow(label: 'Priority', value: widget.investigation.priority),
          _DetailRow(label: 'Linked Alert', value: '#${widget.linkedAlert.id}'),
          _DetailRow(label: 'Last Updated', value: formatShortDateTime(widget.investigation.updatedAt)),
          _DetailRow(label: 'Notes', value: '${widget.investigation.notes.length}'),
          const SizedBox(height: 12),
          Row(
            children: [
              Expanded(
                child: DropdownButtonFormField<String>(
                  value: _selectedStatus,
                  dropdownColor: const Color(0xFF16213A),
                  items: const ['new', 'under_review', 'closed']
                      .map((status) => DropdownMenuItem(value: status, child: Text(status)))
                      .toList(),
                  onChanged: (value) {
                    if (value != null) {
                      setState(() {
                        _selectedStatus = value;
                      });
                    }
                  },
                ),
              ),
              const SizedBox(width: 12),
              FilledButton(
                onPressed: _saving ? null : _updateStatus,
                child: Text(_saving ? 'Saving...' : 'Apply'),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Future<void> _updateStatus() async {
    setState(() {
      _saving = true;
    });
    try {
      await ref.read(terminalApiProvider).updateAlertStatus(
            alertId: widget.linkedAlert.id,
            status: _selectedStatus,
          );
      ref.invalidate(alertsProvider);
      ref.invalidate(alertDetailProvider(widget.linkedAlert.id));
      ref.invalidate(investigationDetailProvider(widget.investigation.id));
    } catch (error) {
      if (!mounted) {
        return;
      }
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Unable to update alert status: ${describeApiError(error)}')),
      );
    } finally {
      if (mounted) {
        setState(() {
          _saving = false;
        });
      }
    }
  }
}

class _ActivityTimeline extends StatelessWidget {
  const _ActivityTimeline({
    required this.items,
    required this.emptyMessage,
  });

  final List<ActivityItemModel> items;
  final String emptyMessage;

  @override
  Widget build(BuildContext context) {
    if (items.isEmpty) {
      return _EmptyState(message: emptyMessage);
    }

    return Column(
      children: items
          .map(
            (item) => Container(
              margin: const EdgeInsets.only(bottom: 10),
              padding: const EdgeInsets.all(14),
              decoration: BoxDecoration(
                color: const Color(0xFF16213A),
                borderRadius: BorderRadius.circular(14),
                border: Border.all(color: const Color(0xFF22304F)),
              ),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Container(
                    margin: const EdgeInsets.only(top: 4),
                    width: 10,
                    height: 10,
                    decoration: BoxDecoration(
                      color: _activityColor(item.kind),
                      borderRadius: BorderRadius.circular(999),
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          item.title,
                          style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                                fontWeight: FontWeight.w700,
                              ),
                        ),
                        const SizedBox(height: 4),
                        Text(
                          item.description,
                          style: Theme.of(context).textTheme.bodySmall?.copyWith(
                                color: const Color(0xFFCBD5E1),
                                height: 1.4,
                              ),
                        ),
                        const SizedBox(height: 8),
                        Text(
                          formatShortDateTime(item.occurredAt),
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
          )
          .toList(),
    );
  }

  Color _activityColor(String kind) {
    switch (kind) {
      case 'alert_created':
        return const Color(0xFFFF6B6B);
      case 'investigation_opened':
        return const Color(0xFF57A6FF);
      case 'note':
        return const Color(0xFF3DD9B4);
      default:
        return const Color(0xFFFFB454);
    }
  }
}

class _NotesTimeline extends StatelessWidget {
  const _NotesTimeline({required this.notes});

  final List<NoteModel> notes;

  @override
  Widget build(BuildContext context) {
    final ordered = [...notes]..sort((a, b) => b.createdAt.compareTo(a.createdAt));
    return Column(
      children: ordered
          .map(
            (note) => Container(
              margin: const EdgeInsets.only(bottom: 10),
              padding: const EdgeInsets.all(14),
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
                      const TerminalBadge(
                        label: 'NOTE',
                        color: Color(0xFF57A6FF),
                      ),
                      const Spacer(),
                      Text(
                        formatShortDateTime(note.createdAt),
                        style: Theme.of(context).textTheme.bodySmall?.copyWith(
                              color: const Color(0xFF94A6C8),
                            ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 10),
                  Text(
                    note.body,
                    style: Theme.of(context).textTheme.bodyMedium?.copyWith(height: 1.45),
                  ),
                ],
              ),
            ),
          )
          .toList(),
    );
  }
}

class _MiniRelationshipList extends StatelessWidget {
  const _MiniRelationshipList({
    required this.items,
    required this.emptyMessage,
  });

  final List<WalletRelationshipModel> items;
  final String emptyMessage;

  @override
  Widget build(BuildContext context) {
    if (items.isEmpty) {
      return _EmptyState(message: emptyMessage);
    }

    return Column(
      children: items
          .map(
            (item) => Padding(
              padding: const EdgeInsets.only(bottom: 10),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          item.label ?? formatAddress(item.counterpartyAddress),
                          style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                                fontWeight: FontWeight.w700,
                              ),
                        ),
                        const SizedBox(height: 4),
                        Text(
                          formatAddress(item.counterpartyAddress),
                          style: Theme.of(context).textTheme.bodySmall?.copyWith(
                                color: const Color(0xFF94A6C8),
                              ),
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(width: 10),
                  Column(
                    crossAxisAlignment: CrossAxisAlignment.end,
                    children: [
                      TerminalBadge(
                        label: item.relationshipType.toUpperCase(),
                        color: item.relationshipType == 'bidirectional'
                            ? const Color(0xFF57A6FF)
                            : const Color(0xFF3DD9B4),
                      ),
                      const SizedBox(height: 6),
                      Text(
                        formatCompactNumber(item.totalVolume),
                        style: Theme.of(context).textTheme.bodySmall?.copyWith(
                              color: const Color(0xFFCBD5E1),
                            ),
                      ),
                    ],
                  ),
                ],
              ),
            ),
          )
          .toList(),
    );
  }
}

class _ReasonCard extends StatelessWidget {
  const _ReasonCard({
    required this.title,
    required this.body,
    required this.footer,
  });

  final String title;
  final String body;
  final String footer;

  @override
  Widget build(BuildContext context) {
    return _SummaryCard(
      title: title,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(body, style: Theme.of(context).textTheme.bodyMedium?.copyWith(height: 1.4)),
          const SizedBox(height: 10),
          Text(
            footer,
            style: Theme.of(context).textTheme.bodySmall?.copyWith(
                  color: const Color(0xFF94A6C8),
                ),
          ),
        ],
      ),
    );
  }
}

class _SummaryCard extends StatelessWidget {
  const _SummaryCard({
    required this.title,
    required this.child,
  });

  final String title;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: const Color(0xFF16213A),
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: const Color(0xFF22304F)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            title,
            style: Theme.of(context).textTheme.bodyMedium?.copyWith(fontWeight: FontWeight.w700),
          ),
          const SizedBox(height: 10),
          child,
        ],
      ),
    );
  }
}

class _InlineMeta extends StatelessWidget {
  const _InlineMeta({
    required this.label,
    required this.value,
  });

  final String label;
  final String value;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 8),
      decoration: BoxDecoration(
        color: const Color(0xFF0F172B),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: const Color(0xFF22304F)),
      ),
      child: Text(
        '$label: $value',
        style: Theme.of(context).textTheme.bodySmall?.copyWith(
              color: const Color(0xFFCBD5E1),
            ),
      ),
    );
  }
}

class _SectionTitle extends StatelessWidget {
  const _SectionTitle({required this.title});

  final String title;

  @override
  Widget build(BuildContext context) {
    return Text(
      title,
      style: Theme.of(context).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w700),
    );
  }
}

class _EmptyState extends StatelessWidget {
  const _EmptyState({required this.message});

  final String message;

  @override
  Widget build(BuildContext context) {
    return Text(
      message,
      style: Theme.of(context).textTheme.bodySmall?.copyWith(
            color: const Color(0xFF94A6C8),
          ),
    );
  }
}

class _DetailRow extends StatelessWidget {
  const _DetailRow({
    required this.label,
    required this.value,
  });

  final String label;
  final String value;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          SizedBox(
            width: 110,
            child: Text(
              label,
              style: Theme.of(context).textTheme.bodySmall?.copyWith(
                    color: const Color(0xFF94A6C8),
                  ),
            ),
          ),
          Expanded(child: Text(value)),
        ],
      ),
    );
  }
}
