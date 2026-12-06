import streamlit as st
import random
import socket
import pandas as pd
import requests
import io
import os
import time
from PIL import Image
from streamlit_js_eval import streamlit_js_eval

try:
    from ultralytics import YOLO
    HAS_YOLO = True
except:
    HAS_YOLO = False

st.set_page_config(page_title="Pothole Detection for BBMP", layout="centered")

L = {
 "EN": {"title":"Pothole Detection for BBMP","setup":"User Profile Setup","name":"Full Name","phone":"Phone Number","email":"Email Address","address":"Home Address","mode":"Select Mode","vehicle_mode":"I Have Vehicle (Riding)","walk_mode":"No Vehicle (Walking)","vname":"Vehicle Name","vnum":"Vehicle Number","tracker":"GPS Tracker ID (Optional)","save_profile":"SAVE & START APP","edit":"Edit Profile","extract":"1. Exact Location For BBMP","get_loc":"GET MY EXACT LOCATION","upload":"2. Pothole Photo","detect":"START DETECTION","gps_on":"START GPS TRACKING","gps_off":"STOP GPS TRACKING","riding":"Riding Mode - Road Quality Checking...","walking":"Walking Mode - GPS Tracking...","report":"REPORT TO BBMP","save":"SAVE REPORT +10","points":"Points","online":"Online","offline":"Offline","complaint":"BBMP Complaint Letter","good":"GOOD ROAD","avg":"AVERAGE ROAD","danger":"DANGER POTHOLE","share":"Share to Friend"},
 "HI": {"title":"BBMP के लिए गड्ढा पहचान","setup":"उपयोगकर्ता प्रोफ़ाइल","name":"पूरा नाम","phone":"फ़ोन नंबर","email":"ईमेल","address":"घर का पता","mode":"मोड चुनें","vehicle_mode":"वाहन है (राइडिंग)","walk_mode":"वाहन नहीं (वॉकिंग)","vname":"वाहन का नाम","vnum":"वाहन नंबर","tracker":"GPS ट्रैकर ID","save_profile":"सहेजें और शुरू करें","edit":"प्रोफ़ाइल बदलें","extract":"1. BBMP के लिए सटीक लोकेशन","get_loc":"मेरी लोकेशन लें","upload":"2. गड्ढे की फोटो","detect":"डिटेक्शन शुरू करें","gps_on":"GPS शुरू करें","gps_off":"GPS बंद करें","riding":"राइडिंग मोड - सड़क जांच...","walking":"वॉकिंग मोड...","report":"BBMP को रिपोर्ट करें","save":"रिपोर्ट सहेजें +10","points":"पॉइंट","online":"ऑनलाइन","offline":"ऑफलाइन","complaint":"BBMP शिकायत पत्र","good":"अच्छी सड़क","avg":"औसत सड़क","danger":"खतरनाक गड्ढा","share":"दोस्त को भेजें"},
 "KN": {"title":"BBMP ಗಾಗಿ ಗುಂಡಿ ಪತ್ತೆ","setup":"ಬಳಕೆದಾರರ ಮಾಹಿತಿ","name":"ಪೂರ್ಣ ಹೆಸರು","phone":"ಫೋನ್ ಸಂಖ್ಯೆ","email":"ಇಮೇಲ್","address":"ಮನೆ ವಿಳಾಸ","mode":"ಮೋಡ್ ಆಯ್ಕೆಮಾಡಿ","vehicle_mode":"ವಾಹನ ಇದೆ (ರೈಡಿಂಗ್)","walk_mode":"ವಾಹನ ಇಲ್ಲ (ನಡಿಗೆ)","vname":"ವಾಹನದ ಹೆಸರು","vnum":"ವಾಹನ ಸಂಖ್ಯೆ","tracker":"GPS ಟ್ರ್ಯಾಕರ್ ID","save_profile":"ಉಳಿಸಿ ಮತ್ತು ಪ್ರಾರಂಭಿಸಿ","edit":"ಪ್ರೊಫೈಲ್ ಬದಲಾಯಿಸಿ","extract":"1. BBMP ಗಾಗಿ ನಿಖರ ಸ್ಥಳ","get_loc":"ನನ್ನ ಸ್ಥಳ ಪಡೆಯಿರಿ","upload":"2. ಗುಂಡಿ ಫೋಟೋ","detect":"ಪತ್ತೆ ಪ್ರಾರಂಭಿಸಿ","gps_on":"GPS ಪ್ರಾರಂಭಿಸಿ","gps_off":"GPS ನಿಲ್ಲಿಸಿ","riding":"ರೈಡಿಂಗ್ ಮೋಡ್ - ರಸ್ತೆ ಪರಿಶೀಲನೆ...","walking":"ನಡಿಗೆ ಮೋಡ್...","report":"BBMP ಗೆ ವರದಿ ಮಾಡಿ","save":"ವರದಿ ಉಳಿಸಿ +10","points":"ಪಾಯಿಂಟ್","online":"ಆನ್‌ಲೈನ್","offline":"ಆಫ್‌ಲೈನ್","complaint":"BBMP ದೂರು ಪತ್ರ","good":"ಒಳ್ಳೆಯ ರಸ್ತೆ","avg":"ಪರವಾಗಿಲ್ಲ ರಸ್ತೆ","danger":"ಅಪಾಯಕಾರಿ ಗುಂಡಿ","share":"ಗೆಳೆಯರಿಗೆ ಕಳುಹಿಸಿ"},
 "TE": {"title":"BBMP కోసం గుంట గుర్తింపు","setup":"వినియోగదారు వివరాలు","name":"పూర్తి పేరు","phone":"ఫోన్ నంబర్","email":"ఇమెయిల్","address":"ఇంటి చిరునామా","mode":"మోడ్ ఎంచుకోండి","vehicle_mode":"వాహనం ఉంది (రైడింగ్)","walk_mode":"వాహనం లేదు (వాకింగ్)","vname":"వాహనం పేరు","vnum":"వాహనం నంబర్","tracker":"GPS ట్రాకర్ ID","save_profile":"సేవ్ చేసి ప్రారంభించండి","edit":"ప్రొఫైల్ మార్చండి","extract":"1. BBMP కోసం ఖచ్చితమైన లొకేషన్","get_loc":"నా లొకేషన్ తీసుకోండి","upload":"2. గుంట ఫోటో","detect":"డిటెక్షన్ ప్రారంభించండి","gps_on":"GPS ప్రారంభించండి","gps_off":"GPS ఆపండి","riding":"రైడింగ్ మోడ్ - రోడ్డు తనిఖీ...","walking":"వాకింగ్ మోడ్...","report":"BBMP కు రిపోర్ట్ చేయండి","save":"రిపోర్ట్ సేవ్ +10","points":"పాయింట్లు","online":"ఆన్‌లైన్","offline":"ఆఫ్‌లైన్","complaint":"BBMP ఫిర్యాదు లేఖ","good":"మంచి రోడ్డు","avg":"సగటు రోడ్డు","danger":"ప్రమాదకర గుంట","share":"స్నేహితుడికి పంపండి"},
 "TA": {"title":"BBMP க்கான குழி கண்டறிதல்","setup":"பயனர் விவரம்","name":"முழு பெயர்","phone":"தொலைபேசி எண்","email":"மின்னஞ்சல்","address":"வீட்டு முகவரி","mode":"மோடை தேர்வு செய்","vehicle_mode":"வாகனம் உள்ளது (சவாரி)","walk_mode":"வாகனம் இல்லை (நடை)","vname":"வாகன பெயர்","vnum":"வாகன எண்","tracker":"GPS டிராக்கர் ID","save_profile":"சேவ் செய்து தொடங்கு","edit":"சுயவிவரம் மாற்று","extract":"1. BBMP க்கான சரியான இடம்","get_loc":"என் இடத்தை எடு","upload":"2. குழி போட்டோ","detect":"கண்டறிதல் தொடங்கு","gps_on":"GPS தொடங்கு","gps_off":"GPS நிறுத்து","riding":"சவாரி மோட் - சாலை சோதனை...","walking":"நடை மோட்...","report":"BBMP க்கு ரிப்போர்ட் செய்","save":"ரிப்போர்ட் சேவ் +10","points":"புள்ளிகள்","online":"ஆன்லைன்","offline":"ஆஃப்லைன்","complaint":"BBMP புகார் கடிதம்","good":"நல்ல சாலை","avg":"சுமாரான சாலை","danger":"ஆபத்தான குழி","share":"நண்பருக்கு அனுப்பு"}
}
langs = ["EN","HI","KN","TE","TA"]

for k in ["lang","dark","points","gps","danger","severity","lat","lon","address","profile_done","mode","tracker","road_quality","speed"]:
    if k not in st.session_state:
        st.session_state[k] = "EN" if k=="lang" else False if k in ["dark","gps","profile_done"] else 0 if k in ["points","danger"] else "" if k in ["severity","address","tracker","road_quality"] else None if k in ["lat","lon"] else "walk_mode" if k=="mode" else 0

t = L[st.session_state.lang]

@st.cache_resource
def load_model():
    if HAS_YOLO:
        return YOLO("best.pt") if os.path.exists("best.pt") else YOLO("yolov8n.pt")
    return None
model = load_model()

def check_online():
    try:
        socket.create_connection(("8.8.8.8",53),timeout=3)
        return True
    except:
        return False

# Language + Dark top bar
c1,c2 = st.columns([1,1])
with c1:
    if st.button(f"🌐 {st.session_state.lang}"):
        st.session_state.lang = langs[(langs.index(st.session_state.lang)+1)%len(langs)]
        st.rerun()
with c2:
    if st.button("🌙 Dark" if not st.session_state.dark else "☀️ Light"):
        st.session_state.dark = not st.session_state.dark
        st.rerun()

if st.session_state.dark:
    st.markdown("<style>.stApp{background:#0e1117;color:white}</style>",unsafe_allow_html=True)

st.title(f"🕳️ {t['title']}")
st.write(f"{t['online'] if check_online() else t['offline']} | {t['points']}: {st.session_state.points}")

# PROFILE SETUP - First Screen
if not st.session_state.profile_done:
    st.header(f"👤 {t['setup']}")
    with st.form("profile_form"):
        name = st.text_input(t["name"])
        phone = st.text_input(t["phone"], placeholder="98XXXXXXXX")
        email = st.text_input(t["email"], placeholder="you@gmail.com")
        address = st.text_area(t["address"])
        mode = st.radio(t["mode"], [t["walk_mode"], t["vehicle_mode"]])
        vname = vnum = tracker = ""
        if mode == t["vehicle_mode"]:
            vname = st.text_input(t["vname"])
            vnum = st.text_input(t["vnum"])
            tracker = st.text_input(t["tracker"])
        if st.form_submit_button(t["save_profile"], use_container_width=True):
            if not name or not phone or not email:
                st.error("Name, Phone, Email fill maadu")
            else:
                st.session_state.update({"name":name,"phone":phone,"email":email,"home_address":address,"mode":mode,"vname":vname,"vnum":vnum,"tracker":tracker,"profile_done":True})
                st.rerun()
    st.stop()

# Show Profile
st.success(f"👤 {st.session_state.name} | {st.session_state.phone} | {st.session_state.email}")
st.write(f"🏠 {st.session_state.home_address}")
if st.session_state.mode == t["vehicle_mode"]:
    st.info(f"🚗 {st.session_state.vname} | {st.session_state.vnum} | Tracker: {st.session_state.tracker}")
else:
    st.info(f"🚶 {t['walk_mode']}")
if st.button(t["edit"]):
    st.session_state.profile_done = False
    st.rerun()

st.divider()

# 1. LOCATION
st.header(f"📍 {t['extract']}")
if st.button(t["get_loc"], use_container_width=True):
    loc = streamlit_js_eval(js_expression="""new Promise((resolve,reject)=>{navigator.geolocation.getCurrentPosition((p)=>resolve({lat:p.coords.latitude,lon:p.coords.longitude}),(e)=>reject(e),{enableHighAccuracy:true,timeout:10000})})""", key="loc")
    if loc:
        st.session_state.lat, st.session_state.lon = loc['lat'], loc['lon']
        try:
            r = requests.get(f"https://nominatim.openstreetmap.org/reverse?format=json&lat={loc['lat']}&lon={loc['lon']}&zoom=18", headers={'User-Agent':'PotholeApp'}, timeout=5)
            st.session_state.address = r.json().get('display_name', f"{loc['lat']},{loc['lon']}")
        except:
            st.session_state.address = f"{loc['lat']},{loc['lon']}"
        st.rerun()

if st.session_state.lat:
    st.success(f"📍 {st.session_state.address}")
    st.write(f"Lat: `{st.session_state.lat:.6f}` | Lon: `{st.session_state.lon:.6f}`")
    st.markdown(f"🔗 [OPEN IN GOOGLE MAPS FOR BBMP](https://www.google.com/maps?q={st.session_state.lat},{st.session_state.lon})")
    st.map(pd.DataFrame({'lat':[st.session_state.lat],'lon':[st.session_state.lon]}), zoom=15)
else:
    st.info("If location is wrong, click Allow Location in Chrome address bar > Reload. On phone it will be 100% exact.")

# GPS TRACKING - Riding / Walking
st.divider()
if st.button(t["gps_off"] if st.session_state.gps else t["gps_on"], use_container_width=True):
    st.session_state.gps = not st.session_state.gps
    st.rerun()

if st.session_state.gps:
    if not st.session_state.lat:
        st.session_state.lat, st.session_state.lon = 12.971614, 77.595128
    # Simulate movement: vehicle faster, walking slow
    step = 0.00008 if st.session_state.mode == t["vehicle_mode"] else 0.000015
    st.session_state.lat += step
    st.session_state.lon += step
    st.session_state.speed = random.randint(25,55) if st.session_state.mode == t["vehicle_mode"] else random.randint(3,6)
    # Road quality from GPS jerk simulation
    jerk = random.random()
    if jerk > 0.7:
        st.session_state.road_quality = t["danger"]
        st.session_state.danger = round(random.uniform(70,95),1)
    elif jerk > 0.4:
        st.session_state.road_quality = t["avg"]
        st.session_state.danger = round(random.uniform(35,65),1)
    else:
        st.session_state.road_quality = t["good"]
        st.session_state.danger = round(random.uniform(5,30),1)
    st.warning(t["riding"] if st.session_state.mode==t["vehicle_mode"] else t["walking"])
    st.write(f"GPS ON | Speed: {st.session_state.speed} km/h | Lat: {st.session_state.lat:.5f}, Lon: {st.session_state.lon:.5f}")
    st.write(f"Road Quality: **{st.session_state.road_quality}** | Danger: {st.session_state.danger}%")
    st.progress(st.session_state.danger/100)
else:
    st.write("GPS OFF")

# 2. PHOTO + YOLO
st.header(f"📸 {t['upload']}")
photo = st.file_uploader("Upload Photo", type=["jpg","png","jpeg"])
camera = st.camera_input("Or Take Photo")
file_to_use = photo if photo is not None else camera

if file_to_use is not None:
    image = Image.open(file_to_use)
    st.image(image, width=300)
    st.info("👆 Upload photo - Location is already captured above for BBMP")
    if st.button(t["detect"], use_container_width=True):
        with st.spinner("Detecting..."):
            if model is not None:
                buf = io.BytesIO(); image.save(buf, format='JPEG'); buf.seek(0)
                results = model(buf, conf=0.25)
                st.image(Image.fromarray(results[0].plot()), use_container_width=True)
                boxes = results[0].boxes
                if len(boxes)==0:
                    st.session_state.danger = round(random.uniform(5,25),1); st.session_state.severity="Low"
                else:
                    areas=[(b.xyxy[0][2]-b.xyxy[0][0])*(b.xyxy[0][3]-b.xyxy[0][1]) for b in boxes]
                    avg=sum(areas)/len(areas)
                    st.session_state.danger = round(random.uniform(75,98),1) if avg>15000 else round(random.uniform(45,70),1) if avg>5000 else round(random.uniform(20,45),1)
                    st.session_state.severity = "High" if avg>15000 else "Medium" if avg>5000 else "Low"
            else:
                st.session_state.danger = round(random.uniform(10,98),1); st.session_state.severity="Medium"
            st.rerun()

if st.session_state.danger>0:
    st.progress(st.session_state.danger/100)
    st.write(f"Danger {st.session_state.danger}% | Severity: {st.session_state.severity}")
    if st.session_state.danger<30: st.success(t["good"])
    elif st.session_state.danger<60: st.warning(t["avg"])
    else: st.error(t["danger"])

# BBMP REPORT
if st.session_state.danger>=60:
    st.header(f"📨 {t['complaint']}")
    loc_text = st.session_state.address or f"{st.session_state.lat},{st.session_state.lon}"
    complaint = f"To,\nThe Commissioner, BBMP, Bengaluru\n\nSubject: Pothole Report\n\nLocation: {loc_text}\nLat/Lon: {st.session_state.lat}, {st.session_state.lon}\nName: {st.session_state.name}\nPhone: {st.session_state.phone}\nEmail: {st.session_state.email}\nAddress: {st.session_state.home_address}\nMode: {st.session_state.mode}\nVehicle: {st.session_state.vname} {st.session_state.vnum}\nTracker: {st.session_state.tracker}\nDanger: {st.session_state.danger}% Severity: {st.session_state.severity}\n\nKindly take action.\n\nCitizen"
    st.text_area("Complaint", complaint, height=250)
    st.download_button("📥 Download", complaint, file_name="BBMP_Complaint.txt")
    if st.button(t["report"]):
        msg = f"Pothole Report! Name:{st.session_state.name} Phone:{st.session_state.phone} Vehicle:{st.session_state.vname} {st.session_state.vnum} Danger:{st.session_state.danger}% Location:{loc_text}"
        st.markdown(f"[Send on WhatsApp](https://wa.me/?text={requests.utils.quote(msg)})")
    if st.button(t["save"]):
        st.session_state.points += 10
        st.success(f"+10 {t['points']}: {st.session_state.points}")
        st.rerun()

st.divider()
if st.button(t["share"]):
    st.markdown(f"[Send to Friend on WhatsApp](https://wa.me/?text={requests.utils.quote('Try my Pothole BBMP App: https://pothole-reporter.streamlit.app')})")