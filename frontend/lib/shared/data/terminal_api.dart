import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/network/api_client.dart';
import '../models/alert.dart';
import '../models/asset.dart';
import '../models/wallet.dart';

final terminalApiProvider = Provider<TerminalApi>((ref) {
  return TerminalApi(ref.watch(dioProvider));
});

class TerminalApi {
  TerminalApi(this._dio);

  final Dio _dio;

  Future<List<AssetModel>> fetchAssets() async {
    final response = await _dio.get<List<dynamic>>('/markets/assets');
    return (response.data ?? const [])
        .map((item) => AssetModel.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  Future<List<WalletModel>> fetchWallets() async {
    final response = await _dio.get<List<dynamic>>('/wallets');
    return (response.data ?? const [])
        .map((item) => WalletModel.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  Future<List<AlertModel>> fetchAlerts() async {
    final response = await _dio.get<List<dynamic>>('/alerts');
    return (response.data ?? const [])
        .map((item) => AlertModel.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  Future<List<SignalSummary>> fetchAssetSignals(int assetId) async {
    final response = await _dio.get<List<dynamic>>('/markets/assets/$assetId/signals');
    return (response.data ?? const [])
        .map((item) => SignalSummary.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  Future<List<MarketTickModel>> fetchMarketTicks(
    int assetId, {
    int limit = 48,
  }) async {
    final response = await _dio.get<List<dynamic>>(
      '/markets/assets/$assetId/ticks',
      queryParameters: {'limit': limit},
    );
    return (response.data ?? const [])
        .map((item) => MarketTickModel.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  Future<List<SignalSummary>> fetchWalletSignals(int walletId) async {
    final response = await _dio.get<List<dynamic>>('/wallets/$walletId/signals');
    return (response.data ?? const [])
        .map((item) => SignalSummary.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  Future<List<WalletFlowModel>> fetchWalletFlows(
    int walletId, {
    int limit = 48,
  }) async {
    final response = await _dio.get<List<dynamic>>(
      '/wallets/$walletId/flows',
      queryParameters: {'limit': limit},
    );
    return (response.data ?? const [])
        .map((item) => WalletFlowModel.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  Future<WalletRelationshipSnapshotModel> fetchWalletRelationships(int walletId) async {
    final response = await _dio.get<Map<String, dynamic>>('/wallets/$walletId/relationships');
    return WalletRelationshipSnapshotModel.fromJson(response.data ?? <String, dynamic>{});
  }

  Future<AssetModel> updateAssetWatchlist({
    required int assetId,
    required bool watched,
  }) async {
    final response = await _dio.patch<Map<String, dynamic>>(
      '/markets/assets/$assetId/watchlist',
      data: {'watched': watched},
    );
    return AssetModel.fromJson(response.data ?? <String, dynamic>{});
  }

  Future<WalletModel> updateWalletWatchlist({
    required int walletId,
    required bool watched,
  }) async {
    final response = await _dio.patch<Map<String, dynamic>>(
      '/wallets/$walletId/watchlist',
      data: {'watched': watched},
    );
    return WalletModel.fromJson(response.data ?? <String, dynamic>{});
  }

  Future<AlertDetailModel> fetchAlertDetail(int alertId) async {
    final response = await _dio.get<Map<String, dynamic>>('/alerts/$alertId');
    return AlertDetailModel.fromJson(response.data ?? <String, dynamic>{});
  }

  Future<AlertDetailModel> updateAlertStatus({
    required int alertId,
    required String status,
  }) async {
    final response = await _dio.patch<Map<String, dynamic>>(
      '/alerts/$alertId/status',
      data: {'status': status},
    );
    return AlertDetailModel.fromJson(response.data ?? <String, dynamic>{});
  }

  Future<NoteModel> createAlertNote({
    required int alertId,
    required String body,
  }) async {
    final response = await _dio.post<Map<String, dynamic>>(
      '/alerts/$alertId/notes',
      data: {'body': body},
    );
    return NoteModel.fromJson(response.data ?? <String, dynamic>{});
  }

  Future<InvestigationModel> fetchInvestigationDetail(int investigationId) async {
    final response = await _dio.get<Map<String, dynamic>>(
      '/investigations/$investigationId',
    );
    return InvestigationModel.fromJson(response.data ?? <String, dynamic>{});
  }
}

String describeApiError(Object error) {
  if (error is DioException) {
    final data = error.response?.data;
    if (data is Map<String, dynamic>) {
      final detail = data['detail'];
      if (detail is String && detail.isNotEmpty) {
        return detail;
      }
      if (detail is List && detail.isNotEmpty) {
        final first = detail.first;
        if (first is Map<String, dynamic> && first['msg'] is String) {
          return first['msg'] as String;
        }
      }
    }
    if (error.message != null && error.message!.isNotEmpty) {
      return error.message!;
    }
  }
  return error.toString();
}
