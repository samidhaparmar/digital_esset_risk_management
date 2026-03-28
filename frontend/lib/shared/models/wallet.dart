import 'json_parsing.dart';

class WalletModel {
  const WalletModel({
    required this.id,
    required this.label,
    required this.address,
    required this.walletType,
    required this.riskLevel,
    required this.monitored,
    required this.jurisdiction,
    required this.description,
    required this.primaryAssetId,
  });

  final int id;
  final String label;
  final String address;
  final String walletType;
  final String riskLevel;
  final bool monitored;
  final String? jurisdiction;
  final String? description;
  final int? primaryAssetId;

  factory WalletModel.fromJson(Map<String, dynamic> json) {
    return WalletModel(
      id: json['id'] as int,
      label: json['label'] as String,
      address: json['address'] as String,
      walletType: json['wallet_type'] as String,
      riskLevel: json['risk_level'] as String,
      monitored: json['monitored'] as bool? ?? false,
      jurisdiction: json['jurisdiction'] as String?,
      description: json['description'] as String?,
      primaryAssetId: json['primary_asset_id'] as int?,
    );
  }
}

class WalletFlowModel {
  const WalletFlowModel({
    required this.id,
    required this.walletId,
    required this.assetId,
    required this.direction,
    required this.amount,
    required this.txHash,
    required this.counterpartyAddress,
    required this.occurredAt,
  });

  final int id;
  final int walletId;
  final int assetId;
  final String direction;
  final num amount;
  final String? txHash;
  final String? counterpartyAddress;
  final DateTime occurredAt;

  factory WalletFlowModel.fromJson(Map<String, dynamic> json) {
    return WalletFlowModel(
      id: json['id'] as int,
      walletId: json['wallet_id'] as int,
      assetId: json['asset_id'] as int,
      direction: json['direction'] as String,
      amount: readNum(json['amount']) ?? 0,
      txHash: json['tx_hash'] as String?,
      counterpartyAddress: json['counterparty_address'] as String?,
      occurredAt: DateTime.parse(json['occurred_at'] as String),
    );
  }
}

class WalletRelationshipModel {
  const WalletRelationshipModel({
    required this.walletId,
    required this.counterpartyAddress,
    required this.label,
    required this.monitored,
    required this.relationshipType,
    required this.inboundTransferCount,
    required this.outboundTransferCount,
    required this.inboundVolume,
    required this.outboundVolume,
    required this.totalVolume,
    required this.lastSeenAt,
  });

  final int? walletId;
  final String counterpartyAddress;
  final String? label;
  final bool monitored;
  final String relationshipType;
  final int inboundTransferCount;
  final int outboundTransferCount;
  final num inboundVolume;
  final num outboundVolume;
  final num totalVolume;
  final DateTime lastSeenAt;

  factory WalletRelationshipModel.fromJson(Map<String, dynamic> json) {
    return WalletRelationshipModel(
      walletId: json['wallet_id'] as int?,
      counterpartyAddress: json['counterparty_address'] as String,
      label: json['label'] as String?,
      monitored: json['monitored'] as bool? ?? false,
      relationshipType: json['relationship_type'] as String,
      inboundTransferCount: json['inbound_transfer_count'] as int? ?? 0,
      outboundTransferCount: json['outbound_transfer_count'] as int? ?? 0,
      inboundVolume: readNum(json['inbound_volume']) ?? 0,
      outboundVolume: readNum(json['outbound_volume']) ?? 0,
      totalVolume: readNum(json['total_volume']) ?? 0,
      lastSeenAt: DateTime.parse(json['last_seen_at'] as String),
    );
  }
}

class WalletRelationshipSnapshotModel {
  const WalletRelationshipSnapshotModel({
    required this.topRelated,
    required this.recentInbound,
    required this.recentOutbound,
    required this.clusterLabel,
    required this.summary,
    required this.entityHints,
  });

  final List<WalletRelationshipModel> topRelated;
  final List<WalletRelationshipModel> recentInbound;
  final List<WalletRelationshipModel> recentOutbound;
  final String? clusterLabel;
  final String? summary;
  final List<WalletClusterHintModel> entityHints;

  factory WalletRelationshipSnapshotModel.fromJson(Map<String, dynamic> json) {
    return WalletRelationshipSnapshotModel(
      topRelated: (json['top_related'] as List<dynamic>? ?? const [])
          .map((item) => WalletRelationshipModel.fromJson(item as Map<String, dynamic>))
          .toList(),
      recentInbound: (json['recent_inbound'] as List<dynamic>? ?? const [])
          .map((item) => WalletRelationshipModel.fromJson(item as Map<String, dynamic>))
          .toList(),
      recentOutbound: (json['recent_outbound'] as List<dynamic>? ?? const [])
          .map((item) => WalletRelationshipModel.fromJson(item as Map<String, dynamic>))
          .toList(),
      clusterLabel: json['cluster_label'] as String?,
      summary: json['summary'] as String?,
      entityHints: (json['entity_hints'] as List<dynamic>? ?? const [])
          .map((item) => WalletClusterHintModel.fromJson(item as Map<String, dynamic>))
          .toList(),
    );
  }
}

class WalletClusterHintModel {
  const WalletClusterHintModel({
    required this.title,
    required this.confidence,
    required this.summary,
    required this.dominantDirection,
    required this.walletCount,
    required this.supportingCounterparties,
  });

  final String title;
  final String confidence;
  final String summary;
  final String dominantDirection;
  final int walletCount;
  final List<String> supportingCounterparties;

  factory WalletClusterHintModel.fromJson(Map<String, dynamic> json) {
    return WalletClusterHintModel(
      title: json['title'] as String,
      confidence: json['confidence'] as String,
      summary: json['summary'] as String,
      dominantDirection: json['dominant_direction'] as String,
      walletCount: json['wallet_count'] as int? ?? 0,
      supportingCounterparties:
          (json['supporting_counterparties'] as List<dynamic>? ?? const []).cast<String>(),
    );
  }
}
