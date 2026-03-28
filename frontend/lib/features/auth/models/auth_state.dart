import 'auth_user.dart';

class AuthState {
  const AuthState({
    required this.initialized,
    required this.isLoading,
    required this.token,
    required this.user,
    required this.errorMessage,
  });

  final bool initialized;
  final bool isLoading;
  final String? token;
  final AuthUser? user;
  final String? errorMessage;

  bool get isAuthenticated => token != null && user != null;

  AuthState copyWith({
    bool? initialized,
    bool? isLoading,
    String? token,
    AuthUser? user,
    String? errorMessage,
    bool clearToken = false,
    bool clearUser = false,
    bool clearError = false,
  }) {
    return AuthState(
      initialized: initialized ?? this.initialized,
      isLoading: isLoading ?? this.isLoading,
      token: clearToken ? null : token ?? this.token,
      user: clearUser ? null : user ?? this.user,
      errorMessage: clearError ? null : errorMessage ?? this.errorMessage,
    );
  }

  static const initial = AuthState(
    initialized: false,
    isLoading: false,
    token: null,
    user: null,
    errorMessage: null,
  );
}
