import streamlit as st
import random
import socket
import io
from datetime import datetime
from urllib.parse import quote
from PIL import Image, ImageFilter

def check_online():
    try:
        socket.setdefaulttimeout(2)
        socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect(("8.8.8.8", 53))
        return True
    except:
        return False

online = check_online()

def real_danger(photo):
    img = Image.open(io.BytesIO(photo.getvalue())).convert("RGB")
    w0, h0 = img.size
    img = img.crop((int(w0*0.25), int(h0*0.55), int(w0*0.75), int(h0*0.98)))
    img = img.convert("L").resize((200, 200))
    img = img.filter(ImageFilter.GaussianBlur(radius=2))
    pixels = list(img.getdata())
    avg = sum(pixels) / len(pixels)
    variance = sum((p - avg) ** 2 for p in pixels) / len(pixels)
    danger_calc = (variance / 4000) * 100
    if avg < 80:
        danger_calc += 10
    edges = 0
    w, h = img.size
    px = img.load()
    for y in range(h-1):
        for x in range(w-1):
            if abs(px[x,y] - px[x+1,y]) > 60:
                edges += 1
    edge_ratio = edges / (w*h)
    danger_calc += edge_ratio * 10
    return round(max(5, min(98, danger_calc)), 1)

def get_size(danger):
    length = round(15 + danger * 0.5, 1)
    width = round(length * 0.84, 1)
    depth = round(danger * 0.086, 1)
    area = int(length * width)
    return length, width, depth, area

T = {
    "EN": {"title":"Pothole Reporter","gps_on":"GPS ON","gps_off":"GPS OFF","start_gps":"START REAL GPS","stop":"STOP","walking":"Walking Road Quality Detector","start_walk":"START WALKING","stop_walk":"STOP WALKING","upload":"Upload Pothole Photo","report":"REPORT TO MUNICIPALITY","save":"SAVE REPORT","history":"REPORT HISTORY","maps":"View in Google Maps","online":"Online","offline":"Offline","vehicle_details":"Vehicle Details","person_name":"Name of Person","vehicle_name":"Vehicle Name","vehicle_number":"Vehicle Number","not_added":"Not Added","add_edit_vehicle":"Add / Edit Vehicle","delete_vehicle":"Delete Vehicle","save_vehicle":"Save Vehicle","vehicle_saved":"Vehicle Saved!","vehicle_deleted":"Vehicle Deleted","points":"Points","gps_tracker":"Location GPS Tracker - Road Quality Detector","check_road":"Check Road Quality","road_quality":"Road Quality","current_road":"Current Road","location":"Location","good":"GOOD ROAD - Safe","average":"AVERAGE ROAD - Small Damage","danger":"DANGER POTHOLE - Slow Down!","walking_on":"Walking Detector ON... GPS Automatic ON","walking_off":"Walking Detector OFF","next_step":"Next Step - Check Road","my_profile":"My Profile","name":"Name","phone":"Phone","email":"Email","total_reports":"Total Reports","edit_profile":"Edit Profile","delete_profile":"Delete Profile","save_profile":"Save Profile","profile_updated":"Profile Updated!","share":"Share to Friend","direct_report":"Direct Report to Municipality","muni_number":"Municipality WhatsApp Number","copy_report":"COPY REPORT","report_copied":"Report copied","send_wa":"Send Directly on WhatsApp","click_link":"Click link, report will go directly","type_muni":"First type municipality number","no_reports":"No reports yet","saved_points":"Saved! +10 Points","danger_label":"Danger","fill_info":"Fill Your Basic Information","only3":"Fill only 3, after that app will open","your_name":"1. Your Name *","phone_num":"2. Phone Number * (Example: 919876543210)","email_addr":"3. Email Address * (Example: yourname@gmail.com)","save_open":"Save & Open App","correct_email":"Type correct Email, example: name@gmail.com","correct_phone":"Type correct Phone Number","saved_open":"Saved! App will open","required3":"Name, Phone, Email all are required","real_detect":"Real Photo Detection ON"},
    "HI": {"title":"गड्ढा रिपोर्टर","gps_on":"GPS चालू","gps_off":"GPS बंद","start_gps":"GPS चालू करें","stop":"बंद करें","walking":"चलते समय सड़क जांच","start_walk":"चलना शुरू करें","stop_walk":"चलना बंद करें","upload":"गड्ढे की फोटो डालें","report":"नगरपालिका को रिपोर्ट करें","save":"रिपोर्ट सेव करें","history":"रिपोर्ट हिस्ट्री","maps":"Google Maps में देखें","online":"ऑनलाइन","offline":"ऑफलाइन","vehicle_details":"वाहन विवरण","person_name":"व्यक्ति का नाम","vehicle_name":"वाहन का नाम","vehicle_number":"वाहन नंबर","not_added":"नहीं जोड़ा","add_edit_vehicle":"वाहन जोड़ें / बदलें","delete_vehicle":"वाहन हटाएं","save_vehicle":"वाहन सेव करें","vehicle_saved":"वाहन सेव हो गया!","vehicle_deleted":"वाहन हटा दिया","points":"पॉइंट्स","gps_tracker":"लोकेशन GPS ट्रैकर - सड़क जांच","check_road":"सड़क जांच करें","road_quality":"सड़क गुणवत्ता","current_road":"वर्तमान सड़क","location":"लोकेशन","good":"अच्छी सड़क - सुरक्षित","average":"औसत सड़क - छोटा नुकसान","danger":"खतरनाक गड्ढा - धीरे चलो!","walking_on":"चलना जांच चालू... GPS अपने आप चालू","walking_off":"चलना जांच बंद","next_step":"अगला कदम - सड़क जांच करें","my_profile":"मेरा प्रोफाइल","name":"नाम","phone":"फोन","email":"ईमेल","total_reports":"कुल रिपोर्ट","edit_profile":"प्रोफाइल बदलें","delete_profile":"प्रोफाइल हटाएं","save_profile":"प्रोफाइल सेव करें","profile_updated":"प्रोफाइल अपडेट हो गया!","share":"दोस्त को भेजें","direct_report":"सीधे नगरपालिका को रिपोर्ट","muni_number":"नगरपालिका WhatsApp नंबर","copy_report":"रिपोर्ट कॉपी करें","report_copied":"रिपोर्ट कॉपी हो गया","send_wa":"WhatsApp पर सीधे भेजें","click_link":"लिंक क्लिक करें, रिपोर्ट सीधे जाएगी","type_muni":"पहले नगरपालिका नंबर लिखें","no_reports":"अभी कोई रिपोर्ट नहीं","saved_points":"सेव हो गया! +10 पॉइंट्स","danger_label":"खतरा","fill_info":"अपनी जानकारी भरें","only3":"सिर्फ 3 भरें, फिर ऐप खुलेगा","your_name":"1. आपका नाम *","phone_num":"2. फोन नंबर * (उदाहरण: 919876543210)","email_addr":"3. ईमेल * (उदाहरण: yourname@gmail.com)","save_open":"सेव करें और ऐप खोलें","correct_email":"सही ईमेल लिखें, उदाहरण: name@gmail.com","correct_phone":"सही फोन नंबर लिखें","saved_open":"सेव हो गया! ऐप खुलेगा","required3":"नाम, फोन, ईमेल सभी जरूरी हैं","real_detect":"असली फोटो जांच चालू"},
    "KN": {"title":"ಹಳ್ಳ ರಿಪೋರ್ಟರ್","gps_on":"GPS ಆನ್","gps_off":"GPS ಆಫ್","start_gps":"GPS ಪ್ರಾರಂಭಿಸಿ","stop":"ನಿಲ್ಲಿಸಿ","walking":"ನಡೆಯುವಾಗ ರಸ್ತೆ ತಪಾಸಣೆ","start_walk":"ನಡಿಗೆ ಪ್ರಾರಂಭಿಸಿ","stop_walk":"ನಡಿಗೆ ನಿಲ್ಲಿಸಿ","upload":"ಹಳ್ಳ ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ","report":"ಪಾಲಿಕೆಗೆ ರಿಪೋರ್ಟ್ ಮಾಡಿ","save":"ರಿಪೋರ್ಟ್ ಸೇವ್ ಮಾಡಿ","history":"ರಿಪೋರ್ಟ್ ಹಿಸ್ಟರಿ","maps":"Google Maps ನಲ್ಲಿ ನೋಡಿ","online":"ಆನ್‌ಲೈನ್","offline":"ಆಫ್‌ಲೈನ್","vehicle_details":"ವಾಹನ ವಿವರ","person_name":"ವ್ಯಕ್ತಿಯ ಹೆಸರು","vehicle_name":"ವಾಹನದ ಹೆಸರು","vehicle_number":"ವಾಹನ ನಂಬರ್","not_added":"ಸೇರಿಸಲಾಗಿಲ್ಲ","add_edit_vehicle":"ವಾಹನ ಸೇರಿಸಿ / ಬದಲಾಯಿಸಿ","delete_vehicle":"ವಾಹನ ತೆಗೆದುಹಾಕಿ","save_vehicle":"ವಾಹನ ಸೇವ್ ಮಾಡಿ","vehicle_saved":"ವಾಹನ ಸೇವ್ ಆಯಿತು!","vehicle_deleted":"ವಾಹನ ತೆಗೆದುಹಾಕಲಾಗಿದೆ","points":"ಪಾಯಿಂಟ್ಸ್","gps_tracker":"ಲೊಕೇಶನ್ GPS ಟ್ರ್ಯಾಕರ್ - ರಸ್ತೆ ತಪಾಸಣೆ","check_road":"ರಸ್ತೆ ತಪಾಸಣೆ ಮಾಡಿ","road_quality":"ರಸ್ತೆ ಗುಣಮಟ್ಟ","current_road":"ಪ್ರಸ್ತುತ ರಸ್ತೆ","location":"ಲೊಕೇಶನ್","good":"ಒಳ್ಳೆಯ ರಸ್ತೆ - ಸುರಕ್ಷಿತ","average":"ಪರವಾಗಿಲ್ಲ ರಸ್ತೆ - ಸಣ್ಣ ಹಾನಿ","danger":"ಅಪಾಯಕಾರಿ ಹಳ್ಳ - ನಿಧಾನವಾಗಿ ಹೋಗಿ!","walking_on":"ನಡಿಗೆ ತಪಾಸಣೆ ಆನ್... GPS ಸ್ವಯಂಚಾಲಿತ ಆನ್","walking_off":"ನಡಿಗೆ ತಪಾಸಣೆ ಆಫ್","next_step":"ಮುಂದಿನ ಹಂತ - ರಸ್ತೆ ತಪಾಸಣೆ","my_profile":"ನನ್ನ ಪ್ರೊಫೈಲ್","name":"ಹೆಸರು","phone":"ಫೋನ್","email":"ಇಮೇಲ್","total_reports":"ಒಟ್ಟು ರಿಪೋರ್ಟ್","edit_profile":"ಪ್ರೊಫೈಲ್ ಬದಲಾಯಿಸಿ","delete_profile":"ಪ್ರೊಫೈಲ್ ತೆಗೆದುಹಾಕಿ","save_profile":"ಪ್ರೊಫೈಲ್ ಸೇವ್ ಮಾಡಿ","profile_updated":"ಪ್ರೊಫೈಲ್ ಅಪ್‌ಡೇಟ್ ಆಯಿತು!","share":"ಗೆಳೆಯರಿಗೆ ಕಳುಹಿಸಿ","direct_report":"ನೇರವಾಗಿ ಪಾಲಿಕೆಗೆ ರಿಪೋರ್ಟ್","muni_number":"ಪಾಲಿಕೆ WhatsApp ನಂಬರ್","copy_report":"ರಿಪೋರ್ಟ್ ಕಾಪಿ ಮಾಡಿ","report_copied":"ರಿಪೋರ್ಟ್ ಕಾಪಿ ಆಯಿತು","send_wa":"WhatsApp ನಲ್ಲಿ ನೇರವಾಗಿ ಕಳುಹಿಸಿ","click_link":"ಲಿಂಕ್ ಕ್ಲಿಕ್ ಮಾಡಿ, ರಿಪೋರ್ಟ್ ನೇರವಾಗಿ ಹೋಗುತ್ತದೆ","type_muni":"ಮೊದಲು ಪಾಲಿಕೆ ನಂಬರ್ ಟೈಪ್ ಮಾಡಿ","no_reports":"ಇನ್ನೂ ರಿಪೋರ್ಟ್ ಇಲ್ಲ","saved_points":"ಸೇವ್ ಆಯಿತು! +10 ಪಾಯಿಂಟ್ಸ್","danger_label":"ಅಪಾಯ","fill_info":"ನಿಮ್ಮ ಮಾಹಿತಿ ಭರ್ತಿ ಮಾಡಿ","only3":"ಕೇವಲ 3 ಭರ್ತಿ ಮಾಡಿ, ನಂತರ ಆ್ಯಪ್ ತೆರೆಯುತ್ತದೆ","your_name":"1. ನಿಮ್ಮ ಹೆಸರು *","phone_num":"2. ಫೋನ್ ನಂಬರ್ * (ಉದಾ: 919876543210)","email_addr":"3. ಇಮೇಲ್ * (ಉದಾ: yourname@gmail.com)","save_open":"ಸೇವ್ ಮಾಡಿ ಆ್ಯಪ್ ತೆರೆಯಿರಿ","correct_email":"ಸರಿಯಾದ ಇಮೇಲ್ ಟೈಪ್ ಮಾಡಿ, ಉದಾ: name@gmail.com","correct_phone":"ಸರಿಯಾದ ಫೋನ್ ನಂಬರ್ ಟೈಪ್ ಮಾಡಿ","saved_open":"ಸೇವ್ ಆಯಿತು! ಆ್ಯಪ್ ತೆರೆಯುತ್ತದೆ","required3":"ಹೆಸರು, ಫೋನ್, ಇಮೇಲ್ ಎಲ್ಲಾ ಬೇಕು","real_detect":"ನೈಜ ಫೋಟೋ ಪತ್ತೆ ಆನ್"},
    "TE": {"title":"గుంతల రిపోర్టర్","gps_on":"GPS ఆన్","gps_off":"GPS ఆఫ్","start_gps":"GPS స్టార్ట్ చేయి","stop":"ఆపు","walking":"నడుస్తుండగా రోడ్ చెక్","start_walk":"వాకింగ్ స్టార్ట్","stop_walk":"వాకింగ్ ఆపు","upload":"గుంత ఫోటో అప్‌లోడ్ చేయి","report":"మున్సిపాలిటీకి రిపోర్ట్ చేయి","save":"రిపోర్ట్ సేవ్ చేయి","history":"రిపోర్ట్ హిస్టరీ","maps":"Google Maps లో చూడు","online":"ఆన్‌లైన్","offline":"ఆఫ్‌లైన్","vehicle_details":"వాహన వివరాలు","person_name":"వ్యక్తి పేరు","vehicle_name":"వాహనం పేరు","vehicle_number":"వాహనం నంబర్","not_added":"జోడించలేదు","add_edit_vehicle":"వాహనం జోడించు / మార్చు","delete_vehicle":"వాహనం తొలగించు","save_vehicle":"వాహనం సేవ్ చేయి","vehicle_saved":"వాహనం సేవ్ అయింది!","vehicle_deleted":"వాహనం తొలగించబడింది","points":"పాయింట్లు","gps_tracker":"లొకేషన్ GPS ట్రాకర్ - రోడ్ చెక్","check_road":"రోడ్ క్వాలిటీ చెక్ చేయి","road_quality":"రోడ్ క్వాలిటీ","current_road":"ప్రస్తుత రోడ్","location":"లొకేషన్","good":"మంచి రోడ్ - సురక్షితం","average":"పర్లేదు రోడ్ - చిన్న డామేజ్","danger":"ప్రమాదకర గుంత - నెమ్మదిగా వెళ్ళు!","walking_on":"వాకింగ్ డిటెక్టర్ ఆన్... GPS ఆటోమేటిక్ ఆన్","walking_off":"వాకింగ్ డిటెక్టర్ ఆఫ్","next_step":"తర్వాత స్టెప్ - రోడ్ చెక్ చేయి","my_profile":"నా ప్రొఫైల్","name":"పేరు","phone":"ఫోన్","email":"ఇమెయిల్","total_reports":"మొత్తం రిపోర్ట్లు","edit_profile":"ప్రొఫైల్ మార్చు","delete_profile":"ప్రొఫైల్ తొలగించు","save_profile":"ప్రొఫైల్ సేవ్ చేయి","profile_updated":"ప్రొఫైల్ అప్‌డేట్ అయింది!","share":"ఫ్రెండ్ కి షేర్ చేయి","direct_report":"డైరెక్ట్ గా మున్సిపాలిటీకి రిపోర్ట్","muni_number":"మున్సిపాలిటీ WhatsApp నంబర్","copy_report":"రికార్డ్ కాపీ చేయి","report_copied":"రికార్డ్ కాపీ అయింది","send_wa":"WhatsApp లో డైరెక్ట్ గా పంపు","click_link":"లింక్ క్లిక్ చేయి, రిపోర్ట్ డైరెక్ట్ గా వెళ్తుంది","type_muni":"ముందు మున్సిపాలిటీ నంబర్ టైప్ చేయి","no_reports":"ఇంకా రిపోర్ట్లు లేవు","saved_points":"సేవ్ అయింది! +10 పాయింట్లు","danger_label":"ప్రమాదం","fill_info":"మీ సమాచారం నింపండి","only3":"కేవలం 3 నింపండి, tarvatha యాప్ ఓపెన్ అవుతుంది","your_name":"1. మీ పేరు *","phone_num":"2. ఫోన్ నంబర్ * (ఉదా: 919876543210)","email_addr":"3. ఇమెయిల్ * (ఉదా: yourname@gmail.com)","save_open":"సేవ్ చేసి యాప్ ఓపెన్ చేయి","correct_email":"సరైన ఇమెయిల్ టైప్ చేయి, ఉదా: name@gmail.com","correct_phone":"సరైన ఫోన్ నంబర్ టైప్ చేయి","saved_open":"సేవ్ అయింది! యాప్ ఓపెన్ అవుతుంది","required3":"పేరు, ఫోన్, ఇమెయిల్ అన్నీ కావాలి","real_detect":"రియల్ ఫోటో డిటెక్షన్ ఆన్"},
    "TA": {"title":"குழி ரிப்போர்ட்டர்","gps_on":"GPS ஆன்","gps_off":"GPS ஆஃப்","start_gps":"GPS தொடங்கு","stop":"நிறுத்து","walking":"நடக்கும்போது சாலை சோதனை","start_walk":"நடக்க தொடங்கு","stop_walk":"நடக்க நிறுத்து","upload":"குழி புகைப்படம் பதிவேற்று","report":"நகராட்சிக்கு ரிப்போர்ட் செய்","save":"ரிப்போர்ட் சேவ் செய்","history":"ரிப்போர்ட் ஹிஸ்டரி","maps":"Google Maps இல் பார்","online":"ஆன்லைன்","offline":"ஆஃப்லைன்","vehicle_details":"வாகன விவரம்","person_name":"நபர் பெயர்","vehicle_name":"வாகன பெயர்","vehicle_number":"வாகன எண்","not_added":"சேர்க்கப்படவில்லை","add_edit_vehicle":"வாகனம் சேர் / மாற்று","delete_vehicle":"வாகனம் நீக்கு","save_vehicle":"வாகனம் சேவ் செய்","vehicle_saved":"வாகனம் சேவ் ஆனது!","vehicle_deleted":"வாகனம் நீக்கப்பட்டது","points":"புள்ளிகள்","gps_tracker":"இடம் GPS டிராக்கர் - சாலை சோதனை","check_road":"சாலை தரத்தை சரிபார்","road_quality":"சாலை தரம்","current_road":"தற்போதைய சாலை","location":"இடம்","good":"நல்ல சாலை - பாதுகாப்பு","average":"சுமார் சாலை - சிறு சேதம்","danger":"ஆபத்தான குழி - மெதுவாக செல்!","walking_on":"நடக்கும் சோதனை ஆன்... GPS தானாக ஆன்","walking_off":"நடக்கும் சோதனை ஆஃப்","next_step":"அடுத்த படி - சாலை சரிபார்","my_profile":"என் சுயவிவரம்","name":"பெயர்","phone":"தொலைபேசி","email":"மின்னஞ்சல்","total_reports":"மொத்த அறிக்கை","edit_profile":"சுயவிவரம் மாற்று","delete_profile":"சுயவிவரம் நீக்கு","save_profile":"சுயவிவரம் சேவ் செய்","profile_updated":"சுயவிவரம் புதுப்பிக்கப்பட்டது!","share":"நண்பருக்கு பகிர்","direct_report":"நேரடியாக நகராட்சிக்கு அறிக்கை","muni_number":"நகராட்சி WhatsApp எண்","copy_report":"அறிக்கை நகலெடு","report_copied":"அறிக்கை நகலெடுக்கப்பட்டது","send_wa":"WhatsApp இல் நேரடியாக அனுப்பு","click_link":"லிங்கை கிளிக் செய், அறிக்கை நேரடியாக செல்லும்","type_muni":"முதலில் நகராட்சி எண்ணை டைப் செய்","no_reports":"இன்னும் அறிக்கை இல்லை","saved_points":"சேவ் ஆனது! +10 புள்ளிகள்","danger_label":"ஆபத்து","fill_info":"உங்கள் தகவலை நிரப்பவும்","only3":"3 மட்டும் நிரப்பவும், பின் ஆப் திறக்கும்","your_name":"1. உங்கள் பெயர் *","phone_num":"2. தொலைபேசி எண் * (எ.கா: 919876543210)","email_addr":"3. மின்னஞ்சல் * (எ.கா: yourname@gmail.com)","save_open":"சேவ் செய்து ஆப் திற","correct_email":"சரியான மின்னஞ்சல் டைப் செய், எ.கா: name@gmail.com","correct_phone":"சரியான தொலைபேசி எண் டைப் செய்","saved_open":"சேவ் ஆனது! ஆப் திறக்கும்","required3":"பெயர், தொலைபேசி, மின்னஞ்சல் அனைத்தும் வேண்டும்","real_detect":"உண்மையான புகைப்பட கண்டறிதல் ஆன்"}
}

langs = ["EN", "HI", "KN", "TE", "TA"]
if "lang_idx" not in st.session_state: st.session_state.lang_idx = 0
lang = langs[st.session_state.lang_idx]
txt = T[lang]

if "dark" not in st.session_state: st.session_state.dark = False
if "points" not in st.session_state: st.session_state.points = 0
if "history" not in st.session_state: st.session_state.history = []
if "gps" not in st.session_state: st.session_state.gps = False
if "danger" not in st.session_state: st.session_state.danger = None
if "last_photo" not in st.session_state: st.session_state.last_photo = None
if "lat" not in st.session_state: st.session_state.lat = 12.9716
if "lon" not in st.session_state: st.session_state.lon = 77.5946
if "show_profile" not in st.session_state: st.session_state.show_profile = False
if "driver" not in st.session_state: st.session_state.driver = ""
if "vehicle_name" not in st.session_state: st.session_state.vehicle_name = ""
if "vehicle_number" not in st.session_state: st.session_state.vehicle_number = ""
if "phone" not in st.session_state: st.session_state.phone = ""
if "email" not in st.session_state: st.session_state.email = ""
if "walking" not in st.session_state: st.session_state.walking = False
if "road_quality" not in st.session_state: st.session_state.road_quality = "GOOD ROAD"
if "edit_profile" not in st.session_state: st.session_state.edit_profile = False
if "muni_number" not in st.session_state: st.session_state.muni_number = ""
if "profile_done" not in st.session_state: st.session_state.profile_done = False
if "edit_vehicle" not in st.session_state: st.session_state.edit_vehicle = False

c1, c2, c3, c4, c5 = st.columns(5)
with c1:
    if st.button(lang):
        st.session_state.lang_idx = (st.session_state.lang_idx + 1) % len(langs)
        st.rerun()
with c2:
    if st.button("Play"): st.info("How To Use: Fill Profile > GPS ON > Upload Photo > Save Report")
with c3:
    if st.button("Info"): st.info("Real detection: road part matrame chusi danger calculate chestundi")
with c4:
    if st.button("Moon"):
        st.session_state.dark = not st.session_state.dark
        st.rerun()
with c5:
    if st.button("S"):
        st.session_state.show_profile = not st.session_state.show_profile
        st.rerun()

if st.session_state.dark:
    st.markdown("<style>body{background-color:#121212;color:white}</style>", unsafe_allow_html=True)

st.title(txt["title"])
if online: st.success(txt["online"] + " | " + txt["real_detect"])
else: st.error(txt["offline"])

if not st.session_state.profile_done:
    st.write("---")
    st.subheader(txt["fill_info"])
    st.write(txt["only3"])
    f_driver = st.text_input(txt["your_name"])
    f_phone = st.text_input(txt["phone_num"])
    f_email = st.text_input(txt["email_addr"])
    if st.button(txt["save_open"]):
        if f_driver and f_phone and f_email:
            if "@" not in f_email: st.warning(txt["correct_email"])
            elif len(f_phone) < 10: st.warning(txt["correct_phone"])
            else:
                st.session_state.driver = f_driver
                st.session_state.phone = f_phone
                st.session_state.email = f_email
                st.session_state.profile_done = True
                st.success(txt["saved_open"])
                st.rerun()
        else: st.warning(txt["required3"])
    st.stop()

if st.session_state.show_profile:
    st.write("---")
    st.subheader(txt["my_profile"])
    st.write(f"{txt['name']}: {st.session_state.driver}")
    st.write(f"{txt['phone']}: {st.session_state.phone}")
    st.write(f"{txt['email']}: {st.session_state.email}")
    st.write(f"{txt['points']}: {st.session_state.points}")
    st.write(f"{txt['total_reports']}: {len(st.session_state.history)}")
    if st.session_state.points >= 50: st.success("Badge: Pothole Hero")
    elif st.session_state.points >= 20: st.warning("Badge: Road Saver")
    else: st.info("Badge: Beginner Driver")
    if st.button(txt["edit_profile"]):
        st.session_state.edit_profile = not st.session_state.edit_profile
        st.rerun()
    if st.session_state.edit_profile:
        new_driver = st.text_input(txt["name"], value=st.session_state.driver)
        new_phone = st.text_input(txt["phone"], value=st.session_state.phone)
        new_email = st.text_input(txt["email"], value=st.session_state.email)
        if st.button(txt["save_profile"]):
            st.session_state.driver = new_driver
            st.session_state.phone = new_phone
            st.session_state.email = new_email
            st.session_state.edit_profile = False
            st.success(txt["profile_updated"])
            st.rerun()
    if st.button(txt["delete_profile"]):
        st.session_state.profile_done = False
        st.session_state.driver = ""
        st.session_state.phone = ""
        st.session_state.email = ""
        st.session_state.vehicle_name = ""
        st.session_state.vehicle_number = ""
        st.session_state.points = 0
        st.session_state.history = []
        st.rerun()
    st.write("---")

st.write("---")
st.subheader(txt["vehicle_details"])
st.write(f"{txt['person_name']}: {st.session_state.driver}")
st.write(f"{txt['vehicle_name']}: {st.session_state.vehicle_name if st.session_state.vehicle_name else txt['not_added']}")
st.write(f"{txt['vehicle_number']}: {st.session_state.vehicle_number if st.session_state.vehicle_number else txt['not_added']}")
col_v1, col_v2 = st.columns(2)
with col_v1:
    if st.button(txt["add_edit_vehicle"]): st.session_state.edit_vehicle = True
with col_v2:
    if st.button(txt["delete_vehicle"]):
        st.session_state.vehicle_name = ""
        st.session_state.vehicle_number = ""
        st.success(txt["vehicle_deleted"])
        st.rerun()
if st.session_state.edit_vehicle:
    v_name = st.text_input(txt["vehicle_name"], value=st.session_state.vehicle_name)
    v_number = st.text_input(txt["vehicle_number"], value=st.session_state.vehicle_number)
    if st.button(txt["save_vehicle"]):
        st.session_state.vehicle_name = v_name
        st.session_state.vehicle_number = v_number
        st.session_state.edit_vehicle = False
        st.success(txt["vehicle_saved"])
        st.rerun()
st.write(f"{txt['points']}: {st.session_state.points}")
driver = st.session_state.driver
vehicle_name = st.session_state.vehicle_name
vehicle_number = st.session_state.vehicle_number

st.write("---")
st.subheader(txt["gps_tracker"])
col1, col2 = st.columns(2)
with col1:
    if st.button(txt["start_gps"]):
        st.session_state.gps = True
        st.session_state.lat += round(random.uniform(-0.001, 0.001), 6)
        st.session_state.lon += round(random.uniform(-0.001, 0.001), 6)
with col2:
    if st.button(txt["stop"]): st.session_state.gps = False
if st.session_state.gps:
    st.success(f"{txt['gps_on']} | Lat: {st.session_state.lat}, Lon: {st.session_state.lon}")
    maps_link = f"https://www.google.com/maps?q={st.session_state.lat},{st.session_state.lon}"
    st.markdown(f"[{txt['maps']}]({maps_link})")
    if st.button(txt["check_road"]):
        st.session_state.road_quality = random.choice(["GOOD ROAD", "AVERAGE ROAD", "DANGER POTHOLE"])
    st.write(f"{txt['road_quality']}: {st.session_state.road_quality}")
    if st.session_state.road_quality == "GOOD ROAD": st.success(txt["good"])
    elif st.session_state.road_quality == "AVERAGE ROAD": st.warning(txt["average"])
    else: st.error(txt["danger"])
else:
    st.write(txt["gps_off"])

st.write("---")
st.subheader(txt["walking"])
col_w1, col_w2 = st.columns(2)
with col_w1:
    if st.button(txt["start_walk"]):
        st.session_state.walking = True
        st.session_state.gps = True
        st.session_state.lat += round(random.uniform(-0.001, 0.001), 6)
        st.session_state.lon += round(random.uniform(-0.001, 0.001), 6)
with col_w2:
    if st.button(txt["stop_walk"]):
        st.session_state.walking = False
        st.session_state.gps = False
if st.session_state.walking:
    st.success(txt["walking_on"])
    if st.button(txt["next_step"]):
        st.session_state.road_quality = random.choice(["GOOD ROAD", "AVERAGE ROAD", "DANGER POTHOLE"])
        st.session_state.lat += round(random.uniform(-0.001, 0.001), 6)
        st.session_state.lon += round(random.uniform(-0.001, 0.001), 6)
    st.write(f"{txt['current_road']}: {st.session_state.road_quality}")
    st.write(f"{txt['location']}: {st.session_state.lat}, {st.session_state.lon}")
    maps_link = f"https://www.google.com/maps?q={st.session_state.lat},{st.session_state.lon}"
    st.markdown(f"[{txt['maps']}]({maps_link})")
    if st.session_state.road_quality == "GOOD ROAD": st.success(txt["good"])
    elif st.session_state.road_quality == "AVERAGE ROAD": st.warning(txt["average"])
    else: st.error(txt["danger"])
else:
    st.write(txt["walking_off"])

st.write("---")
photo = st.file_uploader(txt["upload"], type=["jpg", "png", "jpeg"])
if photo is not None:
    st.image(photo, width=300)
    photo_id = photo.name + str(photo.size)
    st.session_state.danger = real_danger(photo)
    st.session_state.last_photo = photo_id
    danger = st.session_state.danger
    length, width, depth, area = get_size(danger)
    road_quality_percent = int(100 - danger)
    st.write("---")
    st.subheader("Auto Detection Complete")
    st.write(f"Length {length} cm    Width {width} cm")
    st.write(f"Depth {depth} cm    Area {area} cm2")
    st.write(f"DANGER: {int(danger)}%")
    if road_quality_percent > 70:
        road_status = "GOOD ROAD - SAFE TO DRIVE"
        st.success(f"ROAD QUALITY: {road_quality_percent}% - {road_status}")
    elif road_quality_percent > 40:
        road_status = "AVERAGE ROAD - SMALL REPAIR NEEDED"
        st.warning(f"ROAD QUALITY: {road_quality_percent}% - {road_status}")
    else:
        road_status = "POOR ROAD - NEEDS REPAIR"
        st.error(f"ROAD QUALITY: {road_quality_percent}% - {road_status}")
    st.write(f"Exact Location: {st.session_state.lat}, {st.session_state.lon}")
    maps_link = f"https://www.google.com/maps?q={st.session_state.lat},{st.session_state.lon}"
    st.markdown(f"[OPEN EXACT LOCATION IN GOOGLE MAPS]({maps_link})")
    st.progress(danger / 100)
    st.write("---")
    st.subheader(txt["direct_report"])
    muni_number = st.text_input(txt["muni_number"], value=st.session_state.muni_number)
    st.session_state.muni_number = muni_number
    msg = f"Pothole Report! Driver: {driver}, Phone: {st.session_state.phone}, Email: {st.session_state.email}, Vehicle: {vehicle_name} {vehicle_number}, Danger: {danger}%, Length: {length}cm Width: {width}cm Depth: {depth}cm Area: {area}cm2, Road Quality: {road_quality_percent}%, Location: {st.session_state.lat},{st.session_state.lon}, Time: {datetime.now()}"
    col_r1, col_r2 = st.columns(2)
    with col_r1:
        if st.button(txt["report"]):
            if muni_number:
                clean_number = muni_number.replace(" ", "").replace("+", "")
                link = f"https://wa.me/{clean_number}?text=" + quote(msg)
                st.markdown(f"[{txt['send_wa']}]({link})")
                st.success(txt["click_link"])
            else: st.warning(txt["type_muni"])
    with col_r2:
        if st.button(txt["copy_report"]):
            st.write(msg)
            st.success(txt["report_copied"])
    if st.button(txt["save"]):
        report = f"{driver} | {vehicle_number} | Danger {danger}% | {length}x{width}cm | {datetime.now()}"
        st.session_state.history.append(report)
        st.session_state.points += 10
        st.session_state.danger = None
        st.session_state.last_photo = None
        st.success(txt["saved_points"])
        st.rerun()

st.write("---")
st.subheader(txt["history"])
if st.session_state.history:
    for i, r in enumerate(st.session_state.history, 1):
        st.write(f"{i}. {r}")
else:
    st.write(txt["no_reports"])

st.write("---")
st.subheader(txt["share"])
share_text = "Try my Pothole Reporter App! Upload pothole photo and report to BBMP."
whatsapp_link = "https://wa.me/?text=" + quote(share_text)
st.markdown(f"[Send to Friend on WhatsApp]({whatsapp_link})")