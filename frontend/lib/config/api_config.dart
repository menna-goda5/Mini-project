/// Central place to configure the Django backend URL.
///
/// - Android emulator -> use 10.0.2.2 to reach your computer's "localhost"
/// - iOS simulator     -> use 127.0.0.1 / localhost
/// - Real device       -> use your computer's LAN IP, e.g. 192.168.1.10
/// - Production         -> use your deployed domain, e.g. https://api.example.com
class ApiConfig {
  static const String baseUrl = 'http://10.0.2.2:8000/api/auth';

  static const String loginUrl = '$baseUrl/login/';
  static const String registerUrl = '$baseUrl/register/';
  static const String googleLoginUrl = '$baseUrl/google-login/';
  static const String logoutUrl = '$baseUrl/logout/';
  static const String meUrl = '$baseUrl/me/';
}
