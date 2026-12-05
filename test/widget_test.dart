import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';
import 'dart:async';

void main() { runApp(MyApp()); }

class MyApp extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return MaterialApp(debugShowCheckedModeBanner: false, home: HomePage());
  }
}

class HomePage extends StatefulWidget {
  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  String locationText = "Waiting for GPS...";
  String roadQuality = "CHECKING";
  int danger = 0;
  String potholeFound = "CHECKING";
  double speed = 0;
  bool tracking = false;
  Timer? timer;
  int step = 0;

  List<String> demoLocations = [
    "12.97160, 77.59460 - MG Road, Bengaluru",
    "12.92790, 77.62710 - Koramangala 5th Block",
    "12.93520, 77.62450 - HSR Layout 27th Main",
    "12.91410, 77.61010 - Jayanagar 4th Block",
    "12.99020, 77.55380 - Rajajinagar",
  ];

  void startTracking() {
    setState(() => tracking = true);
    timer = Timer.periodic(Duration(seconds: 3), (t) {
      step = (step + 1) % demoLocations.length;
      locationText = demoLocations[step];
      speed = 3.5 + (step * 0.6);

      int code = locationText.hashCode;
      int d = 25 + (code.abs() % 70);
      setState(() {
        danger = d;
        if (d > 75) { roadQuality = "POOR"; potholeFound = "YES - Pothole Ahead"; }
        else if (d > 55) { roadQuality = "AVERAGE"; potholeFound = "YES - Small Damage"; }
        else { roadQuality = "GOOD"; potholeFound = "NO - Road is Safe"; }
      });
    });
  }

  void stopTracking() {
    timer?.cancel();
    setState(() => tracking = false);
  }

  Future<void> openMaps() async {
    await launchUrl(Uri.parse("https://www.google.com/maps/search/${Uri.encodeComponent(locationText)}"));
  }

  @override
  Widget build(BuildContext context) {
    Color qColor = roadQuality == "GOOD" ? Colors.green : roadQuality == "POOR" ? Colors.red : Colors.orange;
    return Scaffold(
      appBar: AppBar(title: Text('GPS Road Quality Detector'), backgroundColor: Colors.red),
      body: Padding(
        padding: EdgeInsets.all(15),
        child: Column(
          children: [
            Icon(Icons.directions_walk, size: 70, color: Colors.red),
            Text('Walk & Get Road Quality', style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold)),
            Text(tracking ? 'GPS TRACKING ON - Walking...' : 'GPS OFF', style: TextStyle(color: tracking ? Colors.green : Colors.grey, fontWeight: FontWeight.bold)),
            SizedBox(height: 20),
            Card(
              color: qColor.withOpacity(0.1),
              child: Padding(
                padding: EdgeInsets.all(15),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('My Location:', style: TextStyle(fontWeight: FontWeight.bold)),
                    Text(locationText, style: TextStyle(fontSize: 16, color: Colors.blue)),
                    SizedBox(height: 10),
                    Text('Walking Speed: ${speed.toStringAsFixed(1)} km/h'),
                    SizedBox(height: 10),
                    Text('Pothole Found: $potholeFound', style: TextStyle(fontSize: 16, color: Colors.red)),
                    Text('Danger Level: $danger%'),
                    Text('Road Quality: $roadQuality', style: TextStyle(fontSize: 22, fontWeight: FontWeight.bold, color: qColor)),
                  ],
                ),
              ),
            ),
            SizedBox(height: 20),
            ElevatedButton.icon(onPressed: tracking ? stopTracking : startTracking, icon: Icon(tracking ? Icons.stop : Icons.gps_fixed), label: Text(tracking ? 'STOP TRACKING' : 'START WALKING - Track GPS'), style: ElevatedButton.styleFrom(backgroundColor: Colors.red, foregroundColor: Colors.white)),
            SizedBox(height: 10),
            ElevatedButton.icon(onPressed: openMaps, icon: Icon(Icons.map), label: Text('Open Location in Maps')),
            SizedBox(height: 15),
            Text('Every 3 seconds location changes like walking. Road quality changes automatically. No photo needed.', textAlign: TextAlign.center, style: TextStyle(color: Colors.grey)),
          ],
        ),
      ),
    );
  }
}

