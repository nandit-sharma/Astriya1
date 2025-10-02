// # frontend/lib/screens/home_screen.dart
import 'package:flutter/material.dart';
import 'package:firebase_auth/firebase_auth.dart';
import 'package:provider/provider.dart';
import 'package:intl/intl.dart';

import 'package:astriya_frontend/services/api_service.dart';
import 'package:astriya_frontend/screens/registration_screen.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  late Future<Map<String, dynamic>> _userDataFuture;
  late Future<List<dynamic>> _eventsFuture;
  final FirebaseAuth _auth = FirebaseAuth.instance;

  @override
  void initState() {
    super.initState();
    _loadData();
  }

  void _loadData(){
    final apiService = Provider.of<ApiService>(context, listen: false);
    final uid = _auth.currentUser!.uid;
    _userDataFuture = apiService.getUser(uid);
    _eventsFuture = apiService.getEvents(uid);
  }

  void _refreshData() {
    setState(() {
      _loadData();
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Astriya Dashboard'),
        actions: [
          IconButton(
            icon: const Icon(Icons.logout),
            onPressed: () => _auth.signOut(),
          ),
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: _refreshData,
          )
        ],
      ),
      body: FutureBuilder<Map<String, dynamic>>(
        future: _userDataFuture,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const Center(child: CircularProgressIndicator());
          }
          if (snapshot.hasError) {
            return Center(
              child: Text('Error: ${snapshot.error}'),
            );
          }
          if (!snapshot.hasData || snapshot.data == null || snapshot.data!.isEmpty) {
            return Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  const Text('User profile not found.'),
                  const SizedBox(height: 20),
                  ElevatedButton(
                    onPressed: () async {
                      final result = await Navigator.push(
                        context,
                        MaterialPageRoute(builder: (context) => const RegistrationScreen()),
                      );
                      if (result == true) {
                        _refreshData();
                      }
                    },
                    child: const Text('Complete Your Profile'),
                  ),
                ],
              ),
            );
          }

          final userData = snapshot.data!;
          return Padding(
            padding: const EdgeInsets.all(16.0),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('Welcome, ${userData['name']}!', style: Theme.of(context).textTheme.headlineMedium),
                const SizedBox(height: 24),
                const Text('Your Nakshatra Birthdays:', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
                const SizedBox(height: 16),
                Expanded(
                  child: FutureBuilder<List<dynamic>>(
                    future: _eventsFuture,
                    builder: (context, eventSnapshot) {
                      if (eventSnapshot.connectionState == ConnectionState.waiting) {
                        return const Center(child: CircularProgressIndicator());
                      }
                       if (eventSnapshot.hasError) {
                        return Center(
                          child: Text('Error: ${eventSnapshot.error}'),
                        );
                      }
                      if (!eventSnapshot.hasData || eventSnapshot.data == null || eventSnapshot.data!.isEmpty) {
                        return Center(
                          child: Column(
                            children: [
                              const Text('No events found. Let\'s calculate them!'),
                              ElevatedButton(
                                onPressed: () async {
                                  final api = Provider.of<ApiService>(context, listen: false);
                                  await api.computeEvents(_auth.currentUser!.uid, 5);
                                  _refreshData();
                                },
                                child: const Text('Calculate Birthdays'),
                              ),
                            ],
                          ),
                        );
                      }

                      final events = eventSnapshot.data!;
                      return ListView.builder(
                        itemCount: events.length,
                        itemBuilder: (context, index) {
                          final event = events[index];
                          final localTime = DateTime.parse(event['local_time']).toLocal();
                          return Card(
                            margin: const EdgeInsets.symmetric(vertical: 8),
                            child: ListTile(
                              leading: CircleAvatar(
                                child: Text(event['year'].toString()),
                              ),
                              title: Text(event['nakshatra_name']),
                              subtitle: Text(DateFormat.yMMMd().add_jm().format(localTime)),
                            ),
                          );
                        },
                      );
                    },
                  ),
                ),
              ],
            ),
          );
        },
      ),
    );
  }
}
