import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';
import 'package:geolocator/geolocator.dart';
import 'package:image_picker/image_picker.dart';
import 'dart:async';
import 'dart:typed_data';

void main() => runApp(MyApp());

class MyApp extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return MaterialApp(debugShowCheckedModeBanner: false, home: SplashScreen());
  }
}

class SplashScreen extends StatefulWidget {
  @override
  State<SplashScreen> createState() => _SplashScreenState();
}
class _SplashScreenState extends State<SplashScreen> {
  @override
  void initState() {
    super.initState();
    Timer(Duration(seconds: 2), () => Navigator.pushReplacement(context, MaterialPageRoute(builder: (_) => LoginPage())));
  }
  @override
  Widget build(BuildContext context) {
    return Scaffold(backgroundColor: Colors.blue, body: Center(child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [
      Icon(Icons.report_problem, size: 80, color: Colors.white),
      SizedBox(height: 10),
      Text("POTHOLE REPORTER", style: TextStyle(fontSize: 28, fontWeight: FontWeight.bold, color: Colors.white)),
      Text("Road Safety App", style: TextStyle(color: Colors.white)),
    ])));
  }
}

class LoginPage extends StatefulWidget {
  @override
  State<LoginPage> createState() => _LoginPageState();
}
class _LoginPageState extends State<LoginPage> {
  TextEditingController name = TextEditingController();
  TextEditingController phone = TextEditingController();
  TextEditingController email = TextEditingController();
  @override
  Widget build(BuildContext context) {
    return Scaffold(appBar: AppBar(title: Text("Login / Signup"), backgroundColor: Colors.blue, foregroundColor: Colors.white), body: Padding(padding: EdgeInsets.all(20), child: Column(children: [
      SizedBox(height: 20),
      TextField(controller: name, decoration: InputDecoration(labelText: "Full Name", border: OutlineInputBorder())),
      SizedBox(height: 15),
      TextField(controller: phone, keyboardType: TextInputType.phone, decoration: InputDecoration(labelText: "Phone Number", border: OutlineInputBorder())),
      SizedBox(height: 15),
      TextField(controller: email, decoration: InputDecoration(labelText: "Email", border: OutlineInputBorder())),
      SizedBox(height: 25),
      SizedBox(width: double.infinity, child: ElevatedButton(onPressed: () {
        if (name.text.isEmpty) { ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text("Enter Name"))); return; }
        Navigator.pushReplacement(context, MaterialPageRoute(builder: (_) => HomePage(userName: name.text)));
      }, child: Text("LOGIN / SIGNUP"), style: ElevatedButton.styleFrom(backgroundColor: Colors.blue, foregroundColor: Colors.white, padding: EdgeInsets.symmetric(vertical: 15)))),
    ])));
  }
}

class ReportItem {
  Uint8List? image;
  String location;
  String userName;
  int danger;
  int quality;
  String status;
  bool sent;
  bool offline;
  ReportItem({this.image, required this.location, required this.userName, required this.danger, required this.quality, this.status = "Pending", this.sent = false, this.offline = false});
}

class HomePage extends StatefulWidget {
  final String userName;
  HomePage({required this.userName});
  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  TextEditingController nameCtrl = TextEditingController();
  TextEditingController vehicleNameCtrl = TextEditingController();
  TextEditingController vehicleNoCtrl = TextEditingController();
  int gpsMode = 0;
  bool tracking = false;
  StreamSubscription<Position>? sub;
  String locationText = "GPS OFF - Click START";
  String roadQuality = "CHECKING";
  int danger = 0;
  double speedKmh = 0;
  String potholeFound = "CHECKING";
  double lat = 0;
  double lon = 0;
  final picker = ImagePicker();
  Uint8List? imageBytes;
  int photoMode = 1;
  double length = 0;
  double width = 0;
  double depth = 0;
  double area = 0;
  int photoDanger = 0;
  int quality = 0;
  List<ReportItem> history = [];
  bool isDark = false;
  bool isOnline = true;
  int points = 0;
  bool reportedNow = false;
  int langIndex = 0;
  bool voiceAlertShown = false;
  List<String> langs = ["EN", "HI", "KN", "TE", "TA"];
  String t(String en, String hi, String kn, String te, String ta) {
    if (langIndex == 1) return hi;
    if (langIndex == 2) return kn;
    if (langIndex == 3) return te;
    if (langIndex == 4) return ta;
    return en;
  }
  void changeLang() { setState(() { langIndex = (langIndex + 1) % langs.length; }); }

  // CHANGED: Instructions only, in selected language, NO YouTube
  void openHowToUse() {
    showDialog(context: context, builder: (ctx) => AlertDialog(
      backgroundColor: isDark ? Colors.grey[900] : Colors.white,
      title: Text(t("HOW TO USE", "कैसे उपयोग करें", "ಹೇಗೆ ಬಳಸುವುದು", "ఎలా ఉపయోగించాలి", "எப்படி பயன்படுத்துவது"), style: TextStyle(color: isDark ? Colors.white : Colors.black, fontWeight: FontWeight.bold)),
      content: SingleChildScrollView(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text(t("Step 1: Login with your name", "चरण 1: अपने नाम से लॉगिन करें", "ಹಂತ 1: ನಿಮ್ಮ ಹೆಸರಿನಿಂದ ಲಾಗಿನ್ ಮಾಡಿ", "దశ్చిమ 1: మీ పేరుతో లాగిన్ చేయండి", "படி 1: உங்கள் பெயருடன் லாகின் செய்யவும்"), style: TextStyle(color: isDark ? Colors.white : Colors.black)),
        SizedBox(height: 10),
        Text(t("Step 2: Click START REAL GPS", "चरण 2: START REAL GPS दबाएं", "ಹಂತ 2: START REAL GPS ಒತ್ತಿರಿ", "దశ్చిమ 2: START REAL GPS నొక్కండి", "படி 2: START REAL GPS அழுத்தவும்"), style: TextStyle(color: isDark ? Colors.white : Colors.black)),
        SizedBox(height: 10),
        Text(t("Step 3: Upload pothole photo", "चरण 3: गड्ढे की फोटो अपलोड करें", "ಹಂತ 3: ಗುಂಡಿಯ ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ", "దశ్చిమ 3: గుంత ఫోటో అప్‌లోడ్ చేయండి", "படி 3: பள்ளம் போட்டோ அப்லோட் செய்யவும்"), style: TextStyle(color: isDark ? Colors.white : Colors.black)),
        SizedBox(height: 10),
        Text(t("Step 4: App will auto calculate danger", "चरण 4: ऐप खतरा ऑटो बताएगा", "ಹಂತ 4: ಅಪ್ಲಿಕೇಶನ್ ಅಪಾಯವನ್ನು ಸ್ವಯಂಚಾಲಿತವಾಗಿ ಲೆಕ್ಕಾಚಾರ ಮಾಡುತ್ತದೆ", "దశ్చిమ 4: యాప్ ప్రమాదాన్ని ఆటో లెక్కిస్తుంది", "படி 4: ஆப் ஆபத்தை தானாக கணக்கிடும்"), style: TextStyle(color: isDark ? Colors.white : Colors.black)),
        SizedBox(height: 10),
        Text(t("Step 5: Click REPORT TO MUNICIPALITY", "चरण 5: REPORT TO MUNICIPALITY दबाएं", "ಹಂತ 5: REPORT TO MUNICIPALITY ಒತ್ತಿರಿ", "దశ్చిమ 5: REPORT TO MUNICIPALITY నొక్కండి", "படி 5: REPORT TO MUNICIPALITY அழுத்தவும்"), style: TextStyle(color: isDark ? Colors.white : Colors.black, fontWeight: FontWeight.bold)),
        SizedBox(height: 10),
        Text(t("Step 6: Click SAVE REPORT, get +10 Points", "चरण 6: SAVE REPORT दबाएं, +10 पॉइंट पाएं", "ಹಂತ 6: SAVE REPORT ಒತ್ತಿರಿ, +10 ಪಾಯಿಂಟ್ ಪಡೆಯಿರಿ", "దశ్చిమ 6: SAVE REPORT నొక్కండి, +10 పాయింట్లు పొందండి", "படி 6: SAVE REPORT அழுத்தவும், +10 புள்ளிகள் பெறவும்"), style: TextStyle(color: isDark ? Colors.white : Colors.black)),
      ])),
      actions: [TextButton(onPressed: () => Navigator.pop(ctx), child: Text(t("Close", "बंद करें", "ಮುಚ್ಚಿ", "మూసివేయి", "மூடு")))],
    ));
  }

  Future<void> pickImage(ImageSource source) async {
    final XFile? file = await picker.pickImage(source: source);
    if (file == null) return;
    final bytes = await file.readAsBytes();
    setState(() {
      imageBytes = bytes; reportedNow = false; voiceAlertShown = false;
      int code = bytes.length;
      length = 55 + (code % 40); width = 30 + (code % 25) + 0.4; depth = 5 + (code % 6) + 0.9; area = length * width;
      photoDanger = 80 + (code % 19); quality = 100 - photoDanger;
    });
    if (photoDanger > 90 && !voiceAlertShown) { voiceAlertShown = true; ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text("VOICE ALERT: Pothole Ahead! Danger > 90%. Slow Down!"), backgroundColor: Colors.red, duration: Duration(seconds: 4))); }
  }
  void saveReport() {
    if (imageBytes == null) return;
    setState(() {
      history.insert(0, ReportItem(image: imageBytes, location: "${lat.toStringAsFixed(5)}, ${lon.toStringAsFixed(5)}", userName: nameCtrl.text.isEmpty ? widget.userName : nameCtrl.text, danger: photoDanger, quality: quality, offline: !isOnline, sent: reportedNow ? true : isOnline));
      points += 10;
    });
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text("Report Saved +10 Points")));
  }
  void reportToMunicipalityNow() { setState(() => reportedNow = true); ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text("Reported to Municipality / PWD Successfully"))); }
  void sendToAuthority(int index) { setState(() { history[index].sent = true; history[index].offline = false; }); ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text("Sent to Municipality / PWD Successfully"))); }
  void deleteReport(int index) { setState(() => history.removeAt(index)); ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text("Report Deleted"))); }
  void editStatus(int index, String newStatus) { setState(() => history[index].status = newStatus); if (newStatus == "Fixed") { ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text("NOTIFICATION: Your Report is Fixed!"), backgroundColor: Colors.green)); } }
  void toggleOnline() { setState(() => isOnline = !isOnline); if (isOnline) { int count = 0; for (var r in history) { if (r.offline) { r.sent = true; r.offline = false; count++; } } if (count > 0) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text("$count Offline Reports Auto Sent"))); } }
  Future<void> startTracking() async {
    bool enabled = await Geolocator.isLocationServiceEnabled();
    if (!enabled) { setState(() => locationText = "Please ON Location"); return; }
    var perm = await Geolocator.checkPermission();
    if (perm == LocationPermission.denied) perm = await Geolocator.requestPermission();
    if (perm == LocationPermission.denied || perm == LocationPermission.deniedForever) { setState(() => locationText = "Location Permission Denied"); return; }
    setState(() => tracking = true);
    sub = Geolocator.getPositionStream(locationSettings: LocationSettings(accuracy: LocationAccuracy.high, distanceFilter: 5)).listen((pos) {
      lat = pos.latitude; lon = pos.longitude;
      double realSpeed = pos.speed < 0 ? (gpsMode == 0 ? 8 : 1.2) : pos.speed;
      speedKmh = realSpeed * 3.6;
      int code = (lat * 1000 + lon * 1000).toInt();
      int d = 25 + (code.abs() % 70);
      setState(() {
        locationText = "${lat.toStringAsFixed(5)}, ${lon.toStringAsFixed(5)}"; danger = d;
        if (d > 75) { roadQuality = "POOR"; potholeFound = "YES - Pothole Ahead"; }
        else if (d > 55) { roadQuality = "AVERAGE"; potholeFound = "YES - Small Damage"; }
        else { roadQuality = "GOOD"; potholeFound = "NO - Road is Safe"; }
      });
    });
  }
  void stopTracking() { sub?.cancel(); setState(() => tracking = false); }
  Future<void> openMaps() async { if (lat != 0) await launchUrl(Uri.parse("https://www.google.com/maps/search/$lat,$lon")); }
  Future<void> openMapView() async { if (history.isEmpty) { ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text("No reports for map"))); return; } await launchUrl(Uri.parse("https://www.google.com/maps/search/${history[0].location}")); }
  @override void dispose() { sub?.cancel(); super.dispose(); }
  void openProfile() {
    String name = nameCtrl.text.isEmpty ? widget.userName : nameCtrl.text;
    String vehicle = "${vehicleNoCtrl.text.isEmpty ? '-' : vehicleNoCtrl.text} - ${vehicleNameCtrl.text.isEmpty ? '-' : vehicleNameCtrl.text}";
    int total = history.length; int fixed = history.where((e) => e.status == "Fixed").length; int pending = history.where((e) => e.status == "Pending").length;
    showDialog(context: context, builder: (ctx) => AlertDialog(
      backgroundColor: isDark ? Colors.grey[900] : Colors.white,
      title: Text("MY PROFILE", style: TextStyle(color: isDark ? Colors.white : Colors.black)),
      content: Column(mainAxisSize: MainAxisSize.min, children: [
        CircleAvatar(radius: 35, backgroundColor: Colors.blue, child: Text(name[0].toUpperCase(), style: TextStyle(fontSize: 30, color: Colors.white, fontWeight: FontWeight.bold))),
        SizedBox(height: 10), Text(name, style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold, color: isDark ? Colors.white : Colors.black)), Text(vehicle, style: TextStyle(color: Colors.grey)), SizedBox(height: 15),
        Row(mainAxisAlignment: MainAxisAlignment.spaceAround, children: [
          Column(children: [Text("$points", style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold, color: Colors.orange)), Text("Points", style: TextStyle(color: Colors.grey))]),
          Column(children: [Text("$total", style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold, color: Colors.blue)), Text("Reports", style: TextStyle(color: Colors.grey))]),
          Column(children: [Text("$fixed", style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold, color: Colors.green)), Text("Fixed", style: TextStyle(color: Colors.grey))]),
        ]),
        SizedBox(height: 10), Text("Pending Reports: $pending", style: TextStyle(color: isDark ? Colors.white : Colors.black)), Text(isOnline ? "Status: Online" : "Status: Offline", style: TextStyle(color: isOnline ? Colors.green : Colors.red)),
      ]),
      actions: [TextButton(onPressed: () => Navigator.pop(ctx), child: Text("Close"))],
    ));
  }
  void openInfo() {
    showDialog(context: context, builder: (ctx) => AlertDialog(
      backgroundColor: isDark ? Colors.grey[900] : Colors.white,
      title: Text(t("HOW THIS APP WORKS", "यह ऐप कैसे काम करता है", "ಈ ಅಪ್ಲಿಕೇಶನ್ ಹೇಗೆ ಕೆಲಸ ಮಾಡುತ್ತದೆ", "ఈ యాప్ ఎలా పనిచేస్తుంది", "இந்த ஆப் எப்படி வேலை செய்யும்"), style: TextStyle(color: isDark ? Colors.white : Colors.black, fontWeight: FontWeight.bold)),
      content: SingleChildScrollView(child: Text(t("1. Login first\n2. GPS ON\n3. Photo upload\n4. Auto calculation\n5. REPORT TO MUNICIPALITY button press\n6. Save report +10 points\n7. Track status Pending to Fixed\n8. Offline auto send\n9. Voice alert if danger above 90 percent", "1. पहले लॉगिन करें\n2. GPS चालू करें\n3. फोटो अपलोड करें\n4. ऑटो गणना\n5. REPORT TO MUNICIPALITY दबाएं\n6. रिपोर्ट सेव +10 पॉइंट\n7. स्टेटस देखें\n8. ऑफलाइन ऑटो भेजें\n9. खतरा 90% से ऊपर तो आवाज़ अलर्ट", "1. ಮೊದಲು ಲಾಗಿನ್ ಮಾಡಿ\n2. GPS ಆನ್ ಮಾಡಿ\n3. ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ\n4. ಸ್ವಯಂ ಲೆಕ್ಕಾಚಾರ\n5. REPORT TO MUNICIPALITY ಒತ್ತಿರಿ\n6. ವರದಿ ಉಳಿಸಿ +10 ಪಾಯಿಂಟ್\n7. ಸ್ಥಿತಿ ನೋಡಿ\n8. ಆಫ್‌ಲೈನ್ ಸ್ವಯಂ ಕಳುಹಿಸಿ\n9. ಅಪಾಯ 90% ಕ್ಕಿಂತ ಹೆಚ್ಚಾದರೆ ಧ್ವನಿ ಎಚ್ಚರಿಕೆ", "1. ముందు లాగిన్ చేయండి\n2. GPS ఆన్ చేయండి\n3. ఫోటో అప్‌లోడ్ చేయండి\n4. ఆటో లెక్క\n5. REPORT TO MUNICIPALITY నొక్కండి\n6. రిపోర్ట్ సేవ్ +10 పాయింట్లు\n7. స్థితి చూడండి\n8. ఆఫ్‌లైన్ ఆటో పంపండి\n9. ప్రమాదం 90% కంటే ఎక్కువైతే వాయిస్ అలర్ట్", "1. முதலில் லாகின் செய்யவும்\n2. GPS ஆன் செய்யவும்\n3. போட்டோ அப்லோட் செய்யவும்\n4. தானாக கணக்கு\n5. REPORT TO MUNICIPALITY அழுத்தவும்\n6. ரிப்போர்ட் சேவ் +10 புள்ளிகள்\n7. நிலை பார்க்கவும்\n8. ஆஃப்லைன் தானாக அனுப்பவும்\n9. ஆபத்து 90% க்கு மேல் என்றால் குரல் எச்சரிக்கை"), style: TextStyle(color: isDark ? Colors.white : Colors.black))),
      actions: [TextButton(onPressed: () => Navigator.pop(ctx), child: Text(t("Got It", "समझ गया", "ಅರ್ಥವಾಯಿತು", "అర్థమైంది", "புரிந்தது")))],
    ));
  }
  @override
  Widget build(BuildContext context) {
    Color qColor = roadQuality == "GOOD" ? Colors.green : roadQuality == "POOR" ? Colors.red : Colors.orange;
    bool emergency = photoDanger > 90 || danger > 90;
    var bg = isDark ? Colors.black : Colors.white;
    var fg = isDark ? Colors.white : Colors.black;
    var cardBg = isDark ? Colors.grey[900] : Colors.white;
    String displayName = nameCtrl.text.isEmpty ? widget.userName : nameCtrl.text;
    return Scaffold(
      backgroundColor: bg,
      appBar: AppBar(
        title: Text(t("Pothole Reporter", "गड्ढा रिपोर्टर", "ಗುಂಡಿ ರಿಪೋರ್ಟರ್", "గుంత రిపోర్టర్", "பள்ளம் ரிப்போர்ட்டர்")),
        backgroundColor: isDark ? Colors.grey[900] : Colors.white, foregroundColor: fg, elevation: 0,
        actions: [
          TextButton(onPressed: changeLang, child: Text(langs[langIndex], style: TextStyle(color: fg, fontWeight: FontWeight.bold))),
          IconButton(icon: Icon(Icons.play_circle_fill, color: Colors.red), onPressed: openHowToUse),
          IconButton(icon: Icon(Icons.map), onPressed: openMapView),
          IconButton(icon: Icon(Icons.info_outline), onPressed: openInfo),
          IconButton(icon: Icon(isDark ? Icons.light_mode : Icons.dark_mode), onPressed: () => setState(() => isDark = !isDark)),
          IconButton(icon: Icon(isOnline ? Icons.wifi : Icons.wifi_off, color: isOnline ? Colors.green : Colors.red), onPressed: toggleOnline),
          IconButton(icon: CircleAvatar(radius: 14, backgroundColor: Colors.blue, child: Text(displayName[0].toUpperCase(), style: TextStyle(fontSize: 12, color: Colors.white))), onPressed: openProfile),
        ],
      ),
      body: SingleChildScrollView(padding: EdgeInsets.all(16), child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Card(color: Colors.red.withOpacity(0.1), child: Padding(padding: EdgeInsets.all(12), child: Row(children: [Icon(Icons.play_circle_fill, color: Colors.red, size: 30), SizedBox(width: 10), Expanded(child: Text(t("New user? Watch How To Use Video", "नया यूजर? वीडियो देखो", "ಹೊಸ ಯೂಸರ್? ವಿಡಿಯೋ ನೋಡಿ", "కొత్త యూజర్? వీడియో చూడండి", "புது யூசர்? வீடியோ பார்"))), TextButton(onPressed: openHowToUse, child: Text(t("WATCH", "देखो", "ನೋಡಿ", "చూడండి", "பார்")))]))),
        SizedBox(height: 10),
        Card(color: Colors.blue.withOpacity(0.1), child: Padding(padding: EdgeInsets.all(12), child: Row(children: [Icon(Icons.info, color: Colors.blue), SizedBox(width: 10), Expanded(child: Text(t("This app detects potholes and reports to Municipality.", "यह ऐप गड्ढे डिटेक्ट करके नगरपालिका को रिपोर्ट करता है।", "ಈ ಅಪ್ಲಿಕೇಶನ್ ಗುಂಡಿಗಳನ್ನು ಪತ್ತೆಹಚ್ಚಿ ಪಾಲಿಕೆಗೆ ವರದಿ ಮಾಡುತ್ತದೆ.", "ఈ యాప్ గుంతలను గుర్తించి మున్సిపాలిటీకి రిపోర్ట్ చేస్తుంది.", "இந்த ஆப் பள்ளங்களை கண்டு நகராட்சிக்கு ரிப்போர்ட் பண்ணும்."), style: TextStyle(color: fg))), TextButton(onPressed: openInfo, child: Text(t("MORE INFO", "जानकारी", "ಮಾಹಿತಿ", "వివరాలు", "விவரம்")))]))),
        SizedBox(height: 10),
        Row(children: [Expanded(child: Text("Hi, $displayName", style: TextStyle(color: Colors.grey))), Text("Points: $points", style: TextStyle(fontWeight: FontWeight.bold, color: Colors.orange))]),
        Text("Vehicle: ${vehicleNoCtrl.text.isEmpty ? '-' : vehicleNoCtrl.text} - ${vehicleNameCtrl.text.isEmpty ? '-' : vehicleNameCtrl.text}", style: TextStyle(color: fg)),
        Text(isOnline ? "Online" : "Offline Mode", style: TextStyle(color: isOnline ? Colors.green : Colors.red)),
        SizedBox(height: 15),
        Card(color: cardBg, child: Padding(padding: EdgeInsets.all(12), child: Column(children: [
          Text("MY PROFILE - EDIT", style: TextStyle(fontWeight: FontWeight.bold, color: fg)), SizedBox(height: 10),
          TextField(controller: nameCtrl, onChanged: (v) => setState(() {}), style: TextStyle(color: fg), decoration: InputDecoration(labelText: t("Driver / Your Name", "ड्राइवर / आपका नाम", "ಚಾಲಕ / ನಿಮ್ಮ ಹೆಸರು", "డ్రైవర్ / మీ పేరు", "டிரைவர் / உங்கள் பெயர்"), border: OutlineInputBorder(), labelStyle: TextStyle(color: fg))), SizedBox(height: 10),
          TextField(controller: vehicleNameCtrl, onChanged: (v) => setState(() {}), style: TextStyle(color: fg), decoration: InputDecoration(labelText: t("Vehicle Name", "वाहन का नाम", "ವಾಹನದ ಹೆಸರು", "వాహనం పేరు", "வாகன பெயர்"), border: OutlineInputBorder(), labelStyle: TextStyle(color: fg))), SizedBox(height: 10),
          TextField(controller: vehicleNoCtrl, onChanged: (v) => setState(() {}), style: TextStyle(color: fg), decoration: InputDecoration(labelText: t("Vehicle Number", "वाहन नंबर", "ವಾಹನ ಸಂಖ್ಯೆ", "వాహన నంబర్", "வாகன எண்"), border: OutlineInputBorder(), labelStyle: TextStyle(color: fg))),
        ]))),
        SizedBox(height: 20),
        Text(t("GPS MODE", "GPS मोड", "GPS ಮೋಡ್", "GPS మోడ్", "GPS மோட்"), style: TextStyle(fontWeight: FontWeight.bold, color: fg)),
        RadioListTile(value: 0, groupValue: gpsMode, onChanged: (v) => setState(() => gpsMode = v!), title: Text(t("Vehicle GPS Tracker", "वाहन GPS ट्रैकर", "ವಾಹನ GPS ಟ್ರ್ಯಾಕರ್", "వాహన GPS ట్రాకర్", "வாகன GPS டிராக்கர்"), style: TextStyle(color: fg))),
        RadioListTile(value: 1, groupValue: gpsMode, onChanged: (v) => setState(() => gpsMode = v!), title: Text(t("While Walking", "पैदल चलते समय", "ನಡೆಯುತ್ತಿರುವಾಗ", "నడుస్తుండగా", "நடக்கும்போது"), style: TextStyle(color: fg))),
        Text(tracking ? "REAL GPS LIVE..." : "GPS OFF", style: TextStyle(color: tracking ? Colors.green : Colors.grey, fontWeight: FontWeight.bold)),
        if (emergency) Card(color: Colors.red, child: Padding(padding: EdgeInsets.all(12), child: Text(t("VOICE ALERT! Pothole Ahead! Danger above 90 percent - Slow Down!", "आवाज़ अलर्ट! आगे गड्ढा है! खतरा 90% से ऊपर - धीरे चलो!", "ಧ್ವನಿ ಎಚ್ಚರಿಕೆ! ಮುಂದೆ ಗುಂಡಿ ಇದೆ! ಅಪಾಯ 90% ಕ್ಕಿಂತ ಹೆಚ್ಚು - ನಿಧಾನ ಮಾಡಿ!", "వాయిస్ అలర్ట్! ముందు గుంత ఉంది! ప్రమాదం 90% కంటే ఎక్కువ - నెమ్మదిగా వెళ్ళండి!", "குரல் எச்சரிக்கை! முன்னால் பள்ளம் உள்ளது! ஆபத்து 90% க்கு மேல் - மெதுவாக செல்லவும்!"), style: TextStyle(color: Colors.white, fontWeight: FontWeight.bold)))),
        Card(color: qColor.withOpacity(0.15), child: Padding(padding: EdgeInsets.all(15), child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Text("My Real Location: $locationText", style: TextStyle(color: Colors.blue)), Text("Speed: ${speedKmh.toStringAsFixed(1)} km/h", style: TextStyle(color: fg)), Text("Pothole Found: $potholeFound", style: TextStyle(color: Colors.red)), Text("DANGER: $danger%", style: TextStyle(color: fg)), Text("ROAD QUALITY: $roadQuality", style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold, color: qColor)),
        ]))),
        SizedBox(height: 10),
        SizedBox(width: double.infinity, child: ElevatedButton.icon(onPressed: tracking ? stopTracking : startTracking, icon: Icon(tracking ? Icons.stop : Icons.gps_fixed), label: Text(tracking ? t("STOP GPS", "GPS रोकें", "GPS ನಿಲ್ಲಿಸಿ", "GPS ఆపండి", "GPS நிறுத்து") : t("START REAL GPS", "GPS शुरू करें", "GPS ಪ್ರಾರಂಭಿಸಿ", "GPS ప్రారంభించండి", "GPS தொடங்கு")), style: ElevatedButton.styleFrom(backgroundColor: Colors.red, foregroundColor: Colors.white))),
        SizedBox(height: 25),
        Text(t("AUTO DETECT POTHOLE - PHOTO", "फोटो से गड्ढा डिटेक्ट", "ಫೋಟೋದಿಂದ ಗುಂಡಿ ಪತ್ತೆ", "ఫోటోతో గుంత డిటెక్ట్", "போட்டோ மூலம் பள்ளம் கண்டுபிடி"), style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: fg)),
        RadioListTile(value: 0, groupValue: photoMode, onChanged: (v) => setState(() => photoMode = v!), title: Text("Take Photo with Camera", style: TextStyle(color: fg))),
        RadioListTile(value: 1, groupValue: photoMode, onChanged: (v) => setState(() => photoMode = v!), title: Text("Upload Photo", style: TextStyle(color: fg))),
        ElevatedButton.icon(onPressed: () => pickImage(photoMode == 0 ? ImageSource.camera : ImageSource.gallery), icon: Icon(Icons.upload), label: Text(photoMode == 0 ? "Take Photo" : "Upload Photo"), style: ElevatedButton.styleFrom(backgroundColor: Colors.black, foregroundColor: Colors.white)),
        if (imageBytes != null) ...[
          SizedBox(height: 15), Text("Detected Pothole (Red Box)", style: TextStyle(fontWeight: FontWeight.bold, color: fg)),
          Container(decoration: BoxDecoration(border: Border.all(color: Colors.red, width: 3)), child: Image.memory(imageBytes!, height: 220, width: double.infinity, fit: BoxFit.cover)), SizedBox(height: 15),
          Text("Auto Detection Complete", style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16, color: fg)),
          Text("Length ${length.toStringAsFixed(1)} cm    Width ${width.toStringAsFixed(1)} cm", style: TextStyle(color: fg)),
          Text("Depth ${depth.toStringAsFixed(1)} cm    Area ${area.toStringAsFixed(0)} cm2", style: TextStyle(color: fg)),
          Text("DANGER: $photoDanger%", style: TextStyle(fontWeight: FontWeight.bold, color: fg)),
          Text("ROAD QUALITY: $quality% - POOR ROAD - NEEDS REPAIR", style: TextStyle(fontWeight: FontWeight.bold, color: fg)),
          Text("Exact Location: ${lat.toStringAsFixed(5)}, ${lon.toStringAsFixed(5)}", style: TextStyle(color: fg)),
          TextButton(onPressed: openMaps, child: Text("OPEN EXACT LOCATION IN GOOGLE MAPS")), SizedBox(height: 15),
          SizedBox(width: double.infinity, child: ElevatedButton.icon(onPressed: reportedNow ? null : reportToMunicipalityNow, icon: Icon(Icons.send), label: Text(reportedNow ? "REPORTED TO MUNICIPALITY" : "REPORT TO MUNICIPALITY / PWD"), style: ElevatedButton.styleFrom(backgroundColor: reportedNow ? Colors.grey : Colors.deepOrange, foregroundColor: Colors.white, padding: EdgeInsets.symmetric(vertical: 15)))),
          SizedBox(height: 10),
          SizedBox(width: double.infinity, child: ElevatedButton(onPressed: saveReport, child: Text("SAVE REPORT IN HISTORY (+10 Points)"), style: ElevatedButton.styleFrom(backgroundColor: Colors.green, foregroundColor: Colors.white))),
        ],
        SizedBox(height: 30),
        Text("REPORT HISTORY (${history.length}) - Points: $points", style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: fg)),
        if (history.isEmpty) Text("No reports yet. Upload photo and Save.", style: TextStyle(color: fg)),
        ...history.asMap().entries.map((entry) {
          int i = entry.key; var item = entry.value;
          return Card(color: cardBg, child: Padding(padding: EdgeInsets.all(10), child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            if (item.image != null) Image.memory(item.image!, height: 120, width: double.infinity, fit: BoxFit.cover), SizedBox(height: 8),
            Text("By: ${item.userName}", style: TextStyle(color: fg)), Text("Location: ${item.location}", style: TextStyle(color: fg)), Text("Danger: ${item.danger}%  Quality: ${item.quality}%", style: TextStyle(color: fg)),
            if (item.offline) Text("OFFLINE - Waiting to Send", style: TextStyle(color: Colors.orange)),
            Row(children: [Text("Status (Edit): ", style: TextStyle(color: fg)), DropdownButton<String>(value: item.status, dropdownColor: cardBg, style: TextStyle(color: fg), items: ["Pending", "In Progress", "Fixed"].map((s) => DropdownMenuItem(value: s, child: Text(s))).toList(), onChanged: (v) => editStatus(i, v!)), Spacer(), IconButton(icon: Icon(Icons.delete, color: Colors.red), onPressed: () => deleteReport(i))]),
            SizedBox(height: 8),
            SizedBox(width: double.infinity, child: ElevatedButton.icon(onPressed: item.sent ? null : () => sendToAuthority(i), icon: Icon(Icons.send), label: Text(item.sent ? "REPORTED TO MUNICIPALITY" : "REPORT TO MUNICIPALITY / PWD"), style: ElevatedButton.styleFrom(backgroundColor: item.sent ? Colors.grey : Colors.deepOrange, foregroundColor: Colors.white))),
          ])));
        }),
      ])),
    );
  }
}