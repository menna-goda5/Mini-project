import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:google_sign_in/google_sign_in.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../config/api_config.dart';
import '../models/user_model.dart';

/// Simple result wrapper so the UI can show a clear success/error message.
class AuthResult {
  final bool success;
  final String message;
  final AppUser? user;

  AuthResult({required this.success, required this.message, this.user});
}

class AuthService {
  // Replace with the Web Client ID from Google Cloud Console.
  // This must match GOOGLE_CLIENT_ID in the Django backend's .env file.
  static const String googleWebClientId =
      'YOUR_GOOGLE_WEB_CLIENT_ID.apps.googleusercontent.com';

  final GoogleSignIn _googleSignIn = GoogleSignIn(
    scopes: ['email'],
    serverClientId: googleWebClientId, // needed to get an idToken on Android
  );

  /// Calls POST /api/auth/login/ with username + password.
  Future<AuthResult> loginWithPassword({
    required String username,
    required String password,
  }) async {
    try {
      final response = await http.post(
        Uri.parse(ApiConfig.loginUrl),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({'username': username, 'password': password}),
      );

      final body = jsonDecode(response.body) as Map<String, dynamic>;

      if (response.statusCode == 200 && body['success'] == true) {
        final user = AppUser.fromJson(body['user']);
        await _saveSession(token: body['token'], user: user);
        return AuthResult(success: true, message: body['message'] ?? 'Login successful.', user: user);
      } else {
        return AuthResult(
          success: false,
          message: body['message'] ?? 'Invalid username or password.',
        );
      }
    } catch (e) {
      return AuthResult(
        success: false,
        message: 'Could not reach the server. Please check your connection and try again.',
      );
    }
  }

  /// Triggers the native Google Sign-In flow, then sends the resulting
  /// ID token to Django for verification at POST /api/auth/google-login/.
  Future<AuthResult> loginWithGoogle() async {
    try {
      final GoogleSignInAccount? account = await _googleSignIn.signIn();
      if (account == null) {
        // User cancelled the Google sign-in dialog.
        return AuthResult(success: false, message: 'Google sign-in was cancelled.');
      }

      final GoogleSignInAuthentication auth = await account.authentication;
      final String? idToken = auth.idToken;

      if (idToken == null) {
        return AuthResult(success: false, message: 'Could not get a Google ID token.');
      }

      final response = await http.post(
        Uri.parse(ApiConfig.googleLoginUrl),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({'id_token': idToken}),
      );

      final body = jsonDecode(response.body) as Map<String, dynamic>;

      if (response.statusCode == 200 && body['success'] == true) {
        final user = AppUser.fromJson(body['user']);
        await _saveSession(token: body['token'], user: user);
        return AuthResult(success: true, message: body['message'] ?? 'Google login successful.', user: user);
      } else {
        return AuthResult(success: false, message: body['message'] ?? 'Google login failed.');
      }
    } catch (e) {
      return AuthResult(
        success: false,
        message: 'Google sign-in failed. Please try again.',
      );
    }
  }

  Future<void> _saveSession({required String token, required AppUser user}) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('auth_token', token);
    await prefs.setString('username', user.username);
  }

  Future<void> signOut() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('auth_token');
    await prefs.remove('username');
    await _googleSignIn.signOut();
  }
}
