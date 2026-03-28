import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../shared/data/terminal_api.dart';
import '../../../shared/models/alert.dart';

final selectedAlertIdProvider = StateProvider<int?>((ref) => null);

final alertDetailProvider = FutureProvider.family<AlertDetailModel, int>((ref, alertId) {
  return ref.watch(terminalApiProvider).fetchAlertDetail(alertId);
});

final investigationDetailProvider = FutureProvider.family<InvestigationModel, int>((ref, investigationId) {
  return ref.watch(terminalApiProvider).fetchInvestigationDetail(investigationId);
});
