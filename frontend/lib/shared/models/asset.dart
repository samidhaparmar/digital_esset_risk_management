import 'json_parsing.dart';

class AssetModel {
  const AssetModel({
    required this.id,
    required this.symbol,
    required this.name,
    required this.assetType,
    required this.network,
    required this.isActive,
  });

  final int id;
  final String symbol;
  final String name;
  final String assetType;
  final String? network;
  final bool isActive;

  factory AssetModel.fromJson(Map<String, dynamic> json) {
    return AssetModel(
      id: json['id'] as int,
      symbol: json['symbol'] as String,
      name: json['name'] as String,
      assetType: json['asset_type'] as String,
      network: json['network'] as String?,
      isActive: json['is_active'] as bool? ?? false,
    );
  }
}

class MarketTickModel {
  const MarketTickModel({
    required this.id,
    required this.assetId,
    required this.priceUsd,
    required this.volume24hUsd,
    required this.marketCapUsd,
    required this.recordedAt,
  });

  final int id;
  final int assetId;
  final num priceUsd;
  final num? volume24hUsd;
  final num? marketCapUsd;
  final DateTime recordedAt;

  factory MarketTickModel.fromJson(Map<String, dynamic> json) {
    return MarketTickModel(
      id: json['id'] as int,
      assetId: json['asset_id'] as int,
      priceUsd: readNum(json['price_usd']) ?? 0,
      volume24hUsd: readNum(json['volume_24h_usd']),
      marketCapUsd: readNum(json['market_cap_usd']),
      recordedAt: DateTime.parse(json['recorded_at'] as String),
    );
  }
}

class SignalSummary {
  const SignalSummary({
    required this.id,
    required this.assetId,
    required this.walletId,
    required this.signalType,
    required this.severity,
    required this.title,
    required this.score,
    required this.metricValue,
    required this.observedAt,
    required this.details,
  });

  final int id;
  final int? assetId;
  final int? walletId;
  final String signalType;
  final String severity;
  final String title;
  final num? score;
  final num? metricValue;
  final DateTime observedAt;
  final Map<String, dynamic>? details;

  factory SignalSummary.fromJson(Map<String, dynamic> json) {
    return SignalSummary(
      id: json['id'] as int,
      assetId: json['asset_id'] as int?,
      walletId: json['wallet_id'] as int?,
      signalType: json['signal_type'] as String,
      severity: json['severity'] as String,
      title: json['title'] as String,
      score: readNum(json['score']),
      metricValue: readNum(json['metric_value']),
      observedAt: DateTime.parse(json['observed_at'] as String),
      details: (json['details'] as Map?)?.cast<String, dynamic>(),
    );
  }
}
