import 'package:dio/dio.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../../../core/network/api_client.dart';
import '../../../core/storage/shared_preferences_provider.dart';
import '../models/auth_state.dart';
import '../models/auth_user.dart';

final authNotifierProvider = ChangeNotifierProvider<AuthNotifier>((ref) {
  return AuthNotifier(
    prefs: ref.watch(sharedPreferencesProvider),
    dio: ref.watch(publicDioProvider),
  );
});


class AuthNotifier extends ChangeNotifier {
  AuthNotifier({
    required SharedPreferences prefs,
    required Dio dio,
  })  : _prefs = prefs,
        _dio = dio {
    _restoreSession();
  }

  static const _tokenKey = 'auth_token';

  final SharedPreferences _prefs;
  final Dio _dio;

  AuthState _state = AuthState.initial;

  AuthState get state => _state;

  Future<void> login({
    required String email,
    required String password,
  }) async {
    _setState(_state.copyWith(isLoading: true, clearError: true));

    try {
      final response = await _dio.post<Map<String, dynamic>>(
        '/auth/login',
        data: {
          'email': email,
          'password': password,
        },
      );
      final payload = response.data ?? <String, dynamic>{};
      final token = payload['access_token'] as String?;
      final userJson = payload['user'] as Map<String, dynamic>?;

      if (token == null || userJson == null) {
        throw DioException(
          requestOptions: response.requestOptions,
          message: 'Invalid auth response',
        );
      }

      await _prefs.setString(_tokenKey, token);
      _setState(
        _state.copyWith(
          initialized: true,
          isLoading: false,
          token: token,
          user: AuthUser.fromJson(userJson),
          clearError: true,
        ),
      );
    } on DioException catch (error) {
      _setState(
        _state.copyWith(
          initialized: true,
          isLoading: false,
          errorMessage: error.response?.data is Map<String, dynamic>
              ? (error.response?.data as Map<String, dynamic>)['detail'] as String?
              : error.message ?? 'Unable to sign in',
        ),
      );
    }
  }

  Future<void> logout() async {
    final token = _state.token;
    if (token != null) {
      try {
        await _dio.post<void>(
          '/auth/logout',
          options: Options(
            headers: {'Authorization': 'Bearer $token'},
          ),
        );
      } catch (_) {
        // Local logout should still succeed even if the audit call fails.
      }
    }

    await _prefs.remove(_tokenKey);
    _setState(
      _state.copyWith(
        initialized: true,
        isLoading: false,
        clearToken: true,
        clearUser: true,
        clearError: true,
      ),
    );
  }

  Future<void> _restoreSession() async {
    final token = _prefs.getString(_tokenKey);
    if (token == null) {
      _setState(_state.copyWith(initialized: true));
      return;
    }

    _setState(_state.copyWith(isLoading: true, token: token, clearError: true));

    try {
      final response = await _dio.get<Map<String, dynamic>>(
        '/auth/me',
        options: Options(
          headers: {'Authorization': 'Bearer $token'},
        ),
      );
      final user = AuthUser.fromJson(response.data ?? <String, dynamic>{});
      _setState(
        _state.copyWith(
          initialized: true,
          isLoading: false,
          token: token,
          user: user,
          clearError: true,
        ),
      );
    } catch (_) {
      await _prefs.remove(_tokenKey);
      _setState(
        _state.copyWith(
          initialized: true,
          isLoading: false,
          clearToken: true,
          clearUser: true,
          clearError: true,
        ),
      );
    }
  }

  void _setState(AuthState nextState) {
    _state = nextState;
    notifyListeners();
  }
}
