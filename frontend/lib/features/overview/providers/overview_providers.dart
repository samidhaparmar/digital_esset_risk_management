import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../shared/data/terminal_api.dart';
import '../../../shared/models/alert.dart';
import '../../../shared/models/asset.dart';
import '../../../shared/models/wallet.dart';

final assetsProvider = FutureProvider<List<AssetModel>>((ref) {
  return ref.watch(terminalApiProvider).fetchAssets();
});

final selectedMarketAssetIdProvider = StateProvider<int?>((ref) => null);
final selectedWalletIdProvider = StateProvider<int?>((ref) => null);

final walletsProvider = FutureProvider<List<WalletModel>>((ref) {
  return ref.watch(terminalApiProvider).fetchWallets();
});

final alertsProvider = FutureProvider<List<AlertModel>>((ref) {
  return ref.watch(terminalApiProvider).fetchAlerts();
});

final assetSignalsProvider = FutureProvider.family<List<SignalSummary>, int>((ref, assetId) {
  return ref.watch(terminalApiProvider).fetchAssetSignals(assetId);
});

final marketTicksProvider = FutureProvider.family<List<MarketTickModel>, int>((ref, assetId) {
  return ref.watch(terminalApiProvider).fetchMarketTicks(assetId);
});

final walletSignalsProvider = FutureProvider.family<List<SignalSummary>, int>((ref, walletId) {
  return ref.watch(terminalApiProvider).fetchWalletSignals(walletId);
});

final walletFlowsProvider = FutureProvider.family<List<WalletFlowModel>, int>((ref, walletId) {
  return ref.watch(terminalApiProvider).fetchWalletFlows(walletId);
});

final walletRelationshipsProvider =
    FutureProvider.family<WalletRelationshipSnapshotModel, int>((ref, walletId) {
  return ref.watch(terminalApiProvider).fetchWalletRelationships(walletId);
});
