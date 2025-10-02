// # frontend/lib/services/api_service.dart
import 'dart:convert';
import 'package:http/http.dart' as http;

class ApiService {
  final String baseUrl;

  ApiService({required this.baseUrl});

  Future<void> registerUser(String uid, Map<String, dynamic> userData) async {
    final response = await http.post(
      Uri.parse('$baseUrl/users/$uid'),
      headers: {'Content-Type': 'application/json'},
      body: json.encode(userData),
    );
    if (response.statusCode != 200) {
      throw Exception('Failed to register user');
    }
  }

  Future<Map<String, dynamic>> getUser(String uid) async {
    final response = await http.get(Uri.parse('$baseUrl/users/$uid'));
    if (response.statusCode == 200) {
      return json.decode(response.body);
    } else if (response.statusCode == 404) {
      return {};
    } else {
      throw Exception('Failed to get user');
    }
  }
  
  Future<void> computeEvents(String uid, int numYears) async {
    final response = await http.post(
      Uri.parse('$baseUrl/users/$uid/compute_events/$numYears'),
    );
    if (response.statusCode != 200) {
      throw Exception('Failed to compute events');
    }
  }

  Future<List<dynamic>> getEvents(String uid) async {
    final response = await http.get(Uri.parse('$baseUrl/users/$uid/events'));
     if (response.statusCode == 200) {
      return json.decode(response.body);
    } else if (response.statusCode == 404) {
      return [];
    } else {
      throw Exception('Failed to get user');
    }
  }
}
