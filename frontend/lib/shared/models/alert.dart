import 'asset.dart';
import 'json_parsing.dart';
import 'wallet.dart';

class NoteModel {
  const NoteModel({
    required this.id,
    required this.investigationId,
    required this.alertId,
    required this.userId,
    required this.body,
    required this.createdAt,
  });

  final int id;
  final int? investigationId;
  final int? alertId;
  final int? userId;
  final String body;
  final DateTime createdAt;

  factory NoteModel.fromJson(Map<String, dynamic> json) {
    return NoteModel(
      id: json['id'] as int,
      investigationId: json['investigation_id'] as int?,
      alertId: json['alert_id'] as int?,
      userId: json['user_id'] as int?,
      body: json['body'] as String,
      createdAt: DateTime.parse(json['created_at'] as String),
    );
  }
}

class InvestigationModel {
  const InvestigationModel({
    required this.id,
    required this.alertId,
    required this.ownerUserId,
    required this.title,
    required this.status,
    required this.priority,
    required this.openedAt,
    required this.closedAt,
    required this.alert,
    required this.notes,
    required this.activity,
    required this.updatedAt,
    required this.summary,
  });

  final int id;
  final int? alertId;
  final int? ownerUserId;
  final String title;
  final String status;
  final String priority;
  final DateTime openedAt;
  final DateTime? closedAt;
  final AlertCaseSummaryModel? alert;
  final List<NoteModel> notes;
  final List<ActivityItemModel> activity;
  final DateTime updatedAt;
  final InvestigationSummaryModel? summary;

  factory InvestigationModel.fromJson(Map<String, dynamic> json) {
    return InvestigationModel(
      id: json['id'] as int,
      alertId: json['alert_id'] as int?,
      ownerUserId: json['owner_user_id'] as int?,
      title: json['title'] as String,
      status: json['status'] as String,
      priority: json['priority'] as String,
      openedAt: DateTime.parse(json['opened_at'] as String),
      closedAt: json['closed_at'] == null
          ? null
          : DateTime.parse(json['closed_at'] as String),
      alert: json['alert'] == null
          ? null
          : AlertCaseSummaryModel.fromJson(json['alert'] as Map<String, dynamic>),
      notes: (json['notes'] as List<dynamic>? ?? const [])
          .map((item) => NoteModel.fromJson(item as Map<String, dynamic>))
          .toList(),
      activity: (json['activity'] as List<dynamic>? ?? const [])
          .map((item) => ActivityItemModel.fromJson(item as Map<String, dynamic>))
          .toList(),
      updatedAt: DateTime.parse(json['updated_at'] as String),
      summary: json['summary'] == null
          ? null
          : InvestigationSummaryModel.fromJson(json['summary'] as Map<String, dynamic>),
    );
  }
}

class InvestigationSummaryModel {
  const InvestigationSummaryModel({
    required this.headline,
    required this.riskLevel,
    required this.statusLabel,
    required this.keyPoints,
    required this.relationshipSummary,
    required this.latestNote,
    required this.nextAction,
  });

  final String headline;
  final String riskLevel;
  final String statusLabel;
  final List<String> keyPoints;
  final String? relationshipSummary;
  final String? latestNote;
  final String? nextAction;

  factory InvestigationSummaryModel.fromJson(Map<String, dynamic> json) {
    return InvestigationSummaryModel(
      headline: json['headline'] as String,
      riskLevel: json['risk_level'] as String,
      statusLabel: json['status_label'] as String,
      keyPoints: (json['key_points'] as List<dynamic>? ?? const []).cast<String>(),
      relationshipSummary: json['relationship_summary'] as String?,
      latestNote: json['latest_note'] as String?,
      nextAction: json['next_action'] as String?,
    );
  }
}

class AlertCaseSummaryModel {
  const AlertCaseSummaryModel({
    required this.id,
    required this.signalId,
    required this.walletId,
    required this.assetId,
    required this.title,
    required this.message,
    required this.severity,
    required this.status,
    required this.triggerScore,
    required this.createdAt,
    required this.updatedAt,
  });

  final int id;
  final int? signalId;
  final int? walletId;
  final int? assetId;
  final String title;
  final String message;
  final String severity;
  final String status;
  final num? triggerScore;
  final DateTime createdAt;
  final DateTime updatedAt;

  factory AlertCaseSummaryModel.fromJson(Map<String, dynamic> json) {
    return AlertCaseSummaryModel(
      id: json['id'] as int,
      signalId: json['signal_id'] as int?,
      walletId: json['wallet_id'] as int?,
      assetId: json['asset_id'] as int?,
      title: json['title'] as String,
      message: json['message'] as String,
      severity: json['severity'] as String,
      status: json['status'] as String,
      triggerScore: readNum(json['trigger_score']),
      createdAt: DateTime.parse(json['created_at'] as String),
      updatedAt: DateTime.parse(json['updated_at'] as String),
    );
  }
}

class ActivityItemModel {
  const ActivityItemModel({
    required this.kind,
    required this.title,
    required this.description,
    required this.occurredAt,
    required this.actorUserId,
    required this.metadata,
  });

  final String kind;
  final String title;
  final String description;
  final DateTime occurredAt;
  final int? actorUserId;
  final Map<String, dynamic>? metadata;

  factory ActivityItemModel.fromJson(Map<String, dynamic> json) {
    return ActivityItemModel(
      kind: json['kind'] as String,
      title: json['title'] as String,
      description: json['description'] as String,
      occurredAt: DateTime.parse(json['occurred_at'] as String),
      actorUserId: json['actor_user_id'] as int?,
      metadata: (json['metadata'] as Map?)?.cast<String, dynamic>(),
    );
  }
}

class AlertModel {
  const AlertModel({
    required this.id,
    required this.signalId,
    required this.walletId,
    required this.assetId,
    required this.title,
    required this.message,
    required this.severity,
    required this.status,
    required this.triggerScore,
    required this.details,
    required this.createdAt,
    required this.updatedAt,
  });

  final int id;
  final int? signalId;
  final int? walletId;
  final int? assetId;
  final String title;
  final String message;
  final String severity;
  final String status;
  final num? triggerScore;
  final Map<String, dynamic>? details;
  final DateTime createdAt;
  final DateTime updatedAt;

  factory AlertModel.fromJson(Map<String, dynamic> json) {
    return AlertModel(
      id: json['id'] as int,
      signalId: json['signal_id'] as int?,
      walletId: json['wallet_id'] as int?,
      assetId: json['asset_id'] as int?,
      title: json['title'] as String,
      message: json['message'] as String,
      severity: json['severity'] as String,
      status: json['status'] as String,
      triggerScore: readNum(json['trigger_score']),
      details: (json['details'] as Map?)?.cast<String, dynamic>(),
      createdAt: DateTime.parse(json['created_at'] as String),
      updatedAt: DateTime.parse(json['updated_at'] as String),
    );
  }
}

class AlertDetailModel extends AlertModel {
  const AlertDetailModel({
    required super.id,
    required super.signalId,
    required super.walletId,
    required super.assetId,
    required super.title,
    required super.message,
    required super.severity,
    required super.status,
    required super.triggerScore,
    required super.details,
    required super.createdAt,
    required super.updatedAt,
    required this.asset,
    required this.wallet,
    required this.signal,
    required this.investigation,
    required this.notes,
    required this.activity,
    required this.investigationSummary,
  });

  final AssetModel? asset;
  final WalletModel? wallet;
  final SignalSummary? signal;
  final InvestigationModel? investigation;
  final List<NoteModel> notes;
  final List<ActivityItemModel> activity;
  final InvestigationSummaryModel? investigationSummary;

  factory AlertDetailModel.fromJson(Map<String, dynamic> json) {
    return AlertDetailModel(
      id: json['id'] as int,
      signalId: json['signal_id'] as int?,
      walletId: json['wallet_id'] as int?,
      assetId: json['asset_id'] as int?,
      title: json['title'] as String,
      message: json['message'] as String,
      severity: json['severity'] as String,
      status: json['status'] as String,
      triggerScore: readNum(json['trigger_score']),
      details: (json['details'] as Map?)?.cast<String, dynamic>(),
      createdAt: DateTime.parse(json['created_at'] as String),
      updatedAt: DateTime.parse(json['updated_at'] as String),
      asset: json['asset'] == null
          ? null
          : AssetModel.fromJson(json['asset'] as Map<String, dynamic>),
      wallet: json['wallet'] == null
          ? null
          : WalletModel.fromJson(json['wallet'] as Map<String, dynamic>),
      signal: json['signal'] == null
          ? null
          : SignalSummary.fromJson(json['signal'] as Map<String, dynamic>),
      investigation: json['investigation'] == null
          ? null
          : InvestigationModel.fromJson(
              json['investigation'] as Map<String, dynamic>,
            ),
      notes: (json['notes'] as List<dynamic>? ?? const [])
          .map((item) => NoteModel.fromJson(item as Map<String, dynamic>))
          .toList(),
      activity: (json['activity'] as List<dynamic>? ?? const [])
          .map((item) => ActivityItemModel.fromJson(item as Map<String, dynamic>))
          .toList(),
      investigationSummary: json['investigation_summary'] == null
          ? null
          : InvestigationSummaryModel.fromJson(
              json['investigation_summary'] as Map<String, dynamic>,
            ),
    );
  }
}
