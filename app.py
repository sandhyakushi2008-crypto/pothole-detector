import streamlit as st
import random
import socket

st.set_page_config(page_title="Pothole Reporter", layout="centered")

L = {
 "EN": {"title":"Pothole Reporter","how":"New user? Watch How To Use Video","info":"How App Works","report":"REPORT TO MUNICIPALITY","save":"SAVE REPORT","name":"Driver Name","vehicle":"Vehicle Name","vnum":"Vehicle Number","gps_start":"START REAL GPS","gps_stop":"STOP REAL GPS","upload":"Upload Pothole Photo","online":"Online","offline":"Offline","points":"Points","good":"GOOD ROAD - No Pothole","avg":"AVERAGE ROAD - Small Damage","danger_msg":"Voice Alert: Danger Pothole!"},
 "HI": {"title":"गड्ढा रिपोर्टर","how":"नया उपयोगकर्ता? वीडियो देखें","info":"ऐप कैसे काम करता है","report":"नगरपालिका को रिपोर्ट करें","save":"रिपोर्ट सहेजें","name":"चालक का नाम","vehicle":"वाहन का नाम","vnum":"वाहन नंबर","gps_start":"GPS शुरू करें","gps_stop":"GPS बंद करें","upload":"गड्ढे की फोटो अपलोड करें","online":"ऑनलाइन","offline":"ऑफलाइन","points":"पॉइंट","good":"अच्छी सड़क - कोई गड्ढा नहीं","avg":"औसत सड़क - छोटा नुकसान","danger_msg":"आवाज़ अलर्ट: खतरनाक गड्ढा!"},
 "KN": {"title":"ಗುಂಡಿ ರಿಪೋರ್ಟರ್","how":"ಹೊಸ ಬಳಕೆದಾರ? ವಿಡಿಯೋ ನೋಡಿ","info":"ಆ್ಯಪ್ ಹೇಗೆ ಕೆಲಸ ಮಾಡುತ್ತದೆ","report":"ಪುರಸಭೆಗೆ ವರದಿ ಮಾಡಿ","save":"ವರದಿ ಉಳಿಸಿ","name":"ಚಾಲಕನ ಹೆಸರು","vehicle":"ವಾಹನದ ಹೆಸರು","vnum":"ವಾಹನ ಸಂಖ್ಯೆ","gps_start":"GPS ಪ್ರಾರಂಭಿಸಿ","gps_stop":"GPS ನಿಲ್ಲಿಸಿ","upload":"ಗುಂಡಿ ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ","online":"ಆನ್‌ಲೈನ್","offline":"ಆಫ್‌ಲೈನ್","points":"ಪಾಯಿಂಟ್","good":"ಒಳ್ಳೆಯ ರಸ್ತೆ - ಗುಂಡಿ ಇಲ್ಲ","avg":"ಪರವಾಗಿಲ್ಲ ರಸ್ತೆ - ಸಣ್ಣ ಹಾನಿ","danger_msg":"ಧ್ವನಿ ಎಚ್ಚರಿಕೆ: ಅಪಾಯಕಾರಿ ಗುಂಡಿ!"},
 "TE": {"title":"గుంట రిపోర్టర్","how":"కొత్త వినియోగదారు? వీడియో చూడండి","info":"యాప్ ఎలా పనిచేస్తుంది","report":"మున్సిపాలిటీకి రిపోర్ట్ చేయండి","save":"రిపోర్ట్ సేవ్ చేయండి","name":"డ్రైవర్ పేరు","vehicle":"వాహనం పేరు","vnum":"వాహన నంబర్","gps_start":"GPS ప్రారంభించండి","gps_stop":"GPS ఆపండి","upload":"గుంట ఫోటో అప్‌లోడ్ చేయండి","online":"ఆన్‌లైన్","offline":"ఆఫ్‌లైన్","points":"పాయింట్లు","good":"మంచి రోడ్డు - గుంట లేదు","avg":"సగటు రోడ్డు - చిన్న నష్టం","danger_msg":"వాయిస్ అలర్ట్: ప్రమాదకర గుంట!"},
 "TA": {"title":"குழி ரிப்போர்ட்டர்","how":"புதிய பயனர்? வீடியோ பார்க்கவும்","info":"ஆப் எப்படி வேலை செய்கிறது","report":"நகராட்சிக்கு ரிப்போர்ட் செய்","save":"ரிப்போர்ட் சேவ் செய்","name":"டிரைவர் பெயர்","vehicle":"வாகன பெயர்","vnum":"வாகன எண்","gps_start":"GPS தொடங்கு","gps_stop":"GPS நிறுத்து","upload":"குழி போட்டோ பதிவேற்று","online":"ஆன்லைன்","offline":"ஆஃப்லைன்","points":"புள்ளிகள்","good":"நல்ல சாலை - குழி இல்லை","avg":"சுமாரான சாலை - சிறு சேதம்","danger_msg":"குரல் எச்சரிக்கை: ஆபத்தான குழி!"}
}
langs = ["EN","HI","KN","TE","TA"]

if "lang" not in st.session_state: st.session_state.lang = "EN"
if "dark" not in st.session_state: st.session_state.dark = False
if "points" not in st.session_state: st.session_state.points = 0
if "gps" not in st.session_state: st.session_state.gps = False
if "danger" not in st.session_state: st.session_state.danger = 0
if "lat" not in st.session_state: st.session_state.lat = 9.12345
if "lon" not in st.session_state: st.session_state.lon = 76.54321
if "show_how" not in st.session_state: st.session_state.show_how = False
if "show_info" not in st.session_state: st.session_state.show_info = False
if "show_profile" not in st.session_state: st.session_state.show_profile = False

t = L[st.session_state.lang]

def check_online():
    try:
        socket.create_connection(("8.8.8.8", 53), timeout=3)
        return True
    except:
        return False

st.session_state.online = check_online()

if st.session_state.dark:
    st.markdown("<style>.stApp{background:#111;color:white}</style>", unsafe_allow_html=True)

c1,c2,c3,c4,c5 = st.columns([1,1,1,1,1])
with c1:
    if st.button(st.session_state.lang):
        idx = langs.index(st.session_state.lang)
        st.session_state.lang = langs[(idx+1) % len(langs)]
        st.rerun()
with c2:
    if st.button("▶"): st.session_state.show_how = True
with c3:
    if st.button("i"): st.session_state.show_info = True
with c4:
    if st.button("🌙" if not st.session_state.dark else "☀️"):
        st.session_state.dark = not st.session_state.dark
        st.rerun()
with c5:
    if st.button("S"): st.session_state.show_profile = True

st.title(t["title"])
st.write(f"{t['online'] if st.session_state.online else t['offline']} | {t['points']}: {st.session_state.points}")

if st.button("Check Internet"):
    st.session_state.online = check_online()
    st.rerun()

@st.dialog("How To Use")
def how_popup():
    st.write("1. Enter details 2. START GPS 3. Upload photo 4. Check Road 5. REPORT 6. SAVE +10")
    if st.button("Close"):
        st.session_state.show_how = False
        st.rerun()

@st.dialog("Info")
def info_popup():
    st.write("Good road will show GOOD ROAD. Bad pothole will show DANGER and we can report. If net is there Online, if not Offline will show automatically.")
    if st.button("Close"):
        st.session_state.show_info = False
        st.rerun()

@st.dialog("Profile")
def profile_popup():
    st.write(f"Name: S | {t['points']}: {st.session_state.points}")
    if st.button("Close"):
        st.session_state.show_profile = False
        st.rerun()

if st.session_state.show_how: how_popup()
if st.session_state.show_info: info_popup()
if st.session_state.show_profile: profile_popup()

if st.button(t["how"]): st.session_state.show_how = True
if st.button(t["info"]): st.session_state.show_info = True

name = st.text_input(t["name"])
vehicle = st.text_input(t["vehicle"])
vnum = st.text_input(t["vnum"])

if st.button(t["gps_stop"] if st.session_state.gps else t["gps_start"]):
    st.session_state.gps = not st.session_state.gps
    st.rerun()

if st.session_state.gps:
    st.session_state.lat += 0.00001
    st.session_state.lon += 0.00001
    st.write(f"GPS ON - Walking... Lat: {st.session_state.lat:.5f}, Lon: {st.session_state.lon:.5f}")
else:
    st.write("GPS OFF")

photo = st.file_uploader(t["upload"], type=["jpg","png","jpeg"])
if photo:
    st.image(photo, width=300)
    st.session_state.danger = round(random.uniform(10, 98), 1)
    st.progress(st.session_state.danger / 100)
    st.write(f"Danger {st.session_state.danger}%")
    if st.session_state.danger < 30:
        st.success(t["good"])
    elif st.session_state.danger < 60:
        st.warning(t["avg"])
    else:
        st.error(t["danger_msg"])

if st.session_state.danger >= 60:
    if st.button(t["report"]):
        number = "919448093372"
        message = f"New Pothole Report! Name: {name}, Vehicle: {vehicle} {vnum}, Danger: {st.session_state.danger}%, Location: {st.session_state.lat:.5f}, {st.session_state.lon:.5f}"
        link = f"https://wa.me/{number}?text={message}"
        st.markdown(f"[Send on WhatsApp]({link})")
        st.success("Report Ready! Click link to send")
    if st.button(t["save"]):
        st.session_state.points += 10
        st.success(f"+10 {t['points']}: {st.session_state.points}")
        st.rerun()

st.write("---")
if st.button("Create App - Share to Friend"):
    app_link = "https://pothole-reporter.streamlit.app"
    msg = f"Try my Pothole Reporter App: {app_link}"
    link = f"https://wa.me/?text={msg}"
    st.markdown(f"[Send to Friend on WhatsApp]({link})")
    st.write("Click link, select friend, click Send")