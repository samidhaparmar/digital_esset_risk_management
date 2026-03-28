class AuthRole {
  const AuthRole({
    required this.id,
    required this.name,
    required this.description,
  });

  final int id;
  final String name;
  final String? description;

  factory AuthRole.fromJson(Map<String, dynamic> json) {
    return AuthRole(
      id: json['id'] as int,
      name: json['name'] as String,
      description: json['description'] as String?,
    );
  }
}

class AuthUser {
  const AuthUser({
    required this.id,
    required this.email,
    required this.fullName,
    required this.status,
    required this.role,
  });

  final int id;
  final String email;
  final String fullName;
  final String status;
  final AuthRole? role;

  factory AuthUser.fromJson(Map<String, dynamic> json) {
    return AuthUser(
      id: json['id'] as int,
      email: json['email'] as String,
      fullName: json['full_name'] as String,
      status: json['status'] as String,
      role: json['role'] == null
          ? null
          : AuthRole.fromJson(json['role'] as Map<String, dynamic>),
    );
  }
}
