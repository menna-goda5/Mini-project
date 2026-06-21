class AppUser {
  final int? id;
  final String username;
  final String? email;

  AppUser({this.id, required this.username, this.email});

  factory AppUser.fromJson(Map<String, dynamic> json) {
    return AppUser(
      id: json['id'],
      username: json['username'] ?? '',
      email: json['email'],
    );
  }
}
