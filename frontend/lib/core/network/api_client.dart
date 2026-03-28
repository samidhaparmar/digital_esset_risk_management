import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../features/auth/providers/auth_provider.dart';

BaseOptions _baseOptions() {
  return BaseOptions(
    baseUrl: '/api/v1',
    connectTimeout: const Duration(seconds: 10),
    receiveTimeout: const Duration(seconds: 10),
    headers: const {'Accept': 'application/json'},
  );
}


final publicDioProvider = Provider<Dio>((ref) {
  return Dio(_baseOptions());
});


final dioProvider = Provider<Dio>((ref) {
  final authState = ref.watch(authNotifierProvider).state;
  final dio = Dio(_baseOptions());

  if (authState.token != null) {
    dio.options.headers['Authorization'] = 'Bearer ${authState.token}';
  }

  return dio;
});
