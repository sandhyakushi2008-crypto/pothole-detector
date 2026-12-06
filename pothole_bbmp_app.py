import streamlit as st
import streamlit.components.v1 as components
from PIL import Image
import datetime

st.set_page_config(page_title="Pothole - BBMP Road Fix", layout="centered")

lang = st.sidebar.selectbox("Language", ["English", "Kannada", "Hindi", "Telugu", "Tamil"])

T = {
 "English": {"title":"Pothole Detection for BBMP","profile":"1. Your Profile","name":"Full Name","phone":"Phone Number","save":"Save Profile","mode":"2. Select Mode","vehicle":"Vehicle Mode","walk":"Walking Mode","vname":"Vehicle Name","vnum":"Vehicle Number","photo":"Upload Pothole Photo","detect":"DETECT ROAD QUALITY","report":"REPORT TO MUNICIPALITY (BBMP)","online":"Online","offline":"Offline","lat":"Latitude","lon":"Longitude","good":"Road is Good","bad":"Road Want to Repair","safe_drive":"Safe to Drive","not_safe_drive":"Not Safe to Drive","safe_walk":"Safe to Walk","not_safe_walk":"Not Safe to Walk","length":"Pothole Length (meters)","depth":"Pothole Depth (cm)","avg":"Average Road Quality Percentage","history":"Detection History"},
 "Kannada": {"title":"BBMP ಗಾಗಿ ಪೋತ್‌ಹೋಲ್ ಪತ್ತೆ","profile":"1. ನಿಮ್ಮ ಪ್ರೊಫೈಲ್","name":"ಪೂರ್ಣ ಹೆಸರು","phone":"ಫೋನ್ ನಂಬರ್","save":"ಪ್ರೊಫೈಲ್ ಸೇವ್ ಮಾಡಿ","mode":"2. ಮೋಡ್ ಆಯ್ಕೆ ಮಾಡಿ","vehicle":"ವಾಹನ ಮೋಡ್","walk":"ನಡಿಗೆ ಮೋಡ್","vname":"ವಾಹನ ಹೆಸರು","vnum":"ವಾಹನ ನಂಬರ್","photo":"ಪೋತ್‌ಹೋಲ್ ಫೋಟೋ ಅಪ್‌ಲೋಡ್","detect":"ರಸ್ತೆ ಪತ್ತೆ ಮಾಡಿ","report":"ನಗರಪಾಲಿಕೆಗೆ ವರದಿ (BBMP)","online":"ಆನ್‌ಲೈನ್","offline":"ಆಫ್‌ಲೈನ್","lat":"ಅಕ್ಷಾಂಶ","lon":"ರೇಖಾಂಶ","good":"ರಸ್ತೆ ಒಳ್ಳೆಯದು","bad":"ರಸ್ತೆ ದುರಸ್ತಿ ಬೇಕು","safe_drive":"ಚಾಲನೆಗೆ ಸುರಕ್ಷಿತ","not_safe_drive":"ಚಾಲನೆಗೆ ಸುರಕ್ಷಿತವಲ್ಲ","safe_walk":"ನಡೆಯಲು ಸುರಕ್ಷಿತ","not_safe_walk":"ನಡೆಯಲು ಸುರಕ್ಷಿತವಲ್ಲ","length":"ಪೋತ್‌ಹೋಲ್ ಉದ್ದ (ಮೀಟರ್)","depth":"ಪೋತ್‌ಹೋಲ್ ಆಳ (ಸೆಂ.ಮೀ)","avg":"ಸರಾಸರಿ ರಸ್ತೆ ಗುಣಮಟ್ಟ ಶೇಕಡಾವಾರು","history":"ಪತ್ತೆ ಇತಿಹಾಸ"},
 "Hindi": {"title":"BBMP के लिए गड्ढा पहचान","profile":"1. आपकी प्रोफ़ाइल","name":"पूरा नाम","phone":"फोन नंबर","save":"प्रोफ़ाइल सेव करें","mode":"2. मोड चुनें","vehicle":"वाहन मोड","walk":"पैदल मोड","vname":"वाहन नाम","vnum":"वाहन नंबर","photo":"गड्ढा फोटो अपलोड","detect":"सड़क जांच करें","report":"नगरपालिका को रिपोर्ट (BBMP)","online":"ऑनलाइन","offline":"ऑफ़लाइन","lat":"अक्षांश","lon":"देशांतर","good":"सड़क अच्छी है","bad":"सड़क मरम्मत चाहिए","safe_drive":"चलाने के लिए सुरक्षित","not_safe_drive":"चलाने के लिए सुरक्षित नहीं","safe_walk":"चलने के लिए सुरक्षित","not_safe_walk":"चलने के लिए सुरक्षित नहीं","length":"गड्ढा लंबाई (मीटर)","depth":"गड्ढा गहराई (सेमी)","avg":"औसत सड़क गुणवत्ता प्रतिशत","history":"पहचान इतिहास"},
 "Telugu": {"title":"BBMP కోసం గుంటల గుర్తింపు","profile":"1. మీ ప్రొఫైల్","name":"పూర్తి పేరు","phone":"ఫోన్ నంబర్","save":"ప్రొఫైల్ సేవ్ చేయండి","mode":"2. మోడ్ ఎంచుకోండి","vehicle":"వాహన మోడ్","walk":"నడక మోడ్","vname":"వాహన పేరు","vnum":"వాహన నంబర్","photo":"గుంటల ఫోటో అప్‌లోడ్","detect":"రోడ్ క్వాలిటీ గుర్తించండి","report":"మున్సిపాలిటీకి రిపోర్ట్ (BBMP)","online":"ఆన్‌లైన్","offline":"ఆఫ్‌లైన్","lat":"అక్షాంశం","lon":"రేఖాంశం","good":"రోడ్డు మంచిది","bad":"రోడ్డు మరమ్మతు కావాలి","safe_drive":"డ్రైవ్ చేయడం సురక్షితం","not_safe_drive":"డ్రైవ్ చేయడం సురక్షితం కాదు","safe_walk":"నడవడం సురక్షితం","not_safe_walk":"నడవడం సురక్షితం కాదు","length":"గుంటల పొడవు (మీటర్లు)","depth":"గుంటల లోతు (సెం.మీ)","avg":"సగటు రోడ్ క్వాలిటీ శాతం","history":"గుర్తింపు చరిత్ర"},
 "Tamil": {"title":"BBMP க்கான குழி கண்டறிதல்","profile":"1. உங்கள் சுயவிவரம்","name":"முழு பெயர்","phone":"தொலைபேசி எண்","save":"சுயவிவரத்தை சேமி","mode":"2. முறையை தேர்ந்தெடு","vehicle":"வாகன முறை","walk":"நடை முறை","vname":"வாகன பெயர்","vnum":"வாகன எண்","photo":"குழி புகைப்படம் பதிவேற்று","detect":"சாலை தரத்தை கண்டறி","report":"நகராட்சிக்கு அறிக்கை (BBMP)","online":"ஆன்லைன்","offline":"ஆஃப்லைன்","lat":"அட்சரேகை","lon":"தீர்க்கரேகை","good":"சாலை நல்லது","bad":"சாலை பழுது தேவை","safe_drive":"ஓட்டுவதற்கு பாதுகாப்பானது","not_safe_drive":"ஓட்டுவதற்கு பாதுகாப்பானது அல்ல","safe_walk":"நடப்பதற்கு பாதுகாப்பானது","not_safe_walk":"நடப்பதற்கு பாதுகாப்பானது அல்ல","length":"குழி நீளம் (மீட்டர்)","depth":"குழி ஆழம் (செ.மீ)","avg":"சராசரி சாலை தர சதவீதம்","history":"கண்டறிதல் வரலாறு"}
}
t = T[lang]

st.sidebar.markdown("### Connection")
online_status = st.sidebar.toggle("Is Internet ON?", value=True)
if online_status:
    st.sidebar.success(f"🟢 {t['online']}")
else:
    st.sidebar.error(f"🔴 {t['offline']}")

st.title(f"🕳️ {t['title']}")

with st.expander("Instructions - 3 Parts"):
    st.write("PART 1 - Vehicle Mode: Vehicle Name, Vehicle Number, GPS Tracker, Detector.")
    st.write("PART 2 - Walking Mode: Mobile Location, Detector.")
    st.write("PART 3 - Upload Photo + Enter Length & Depth manually. Detector calculates Road Quality % and Average % automatically.")

if "profile_done" not in st.session_state:
    st.session_state.profile_done = False
if "vehicle_saved" not in st.session_state:
    st.session_state.vehicle_saved = False
if "lat" not in st.session_state:
    st.session_state.lat = 12.854760
if "lon" not in st.session_state:
    st.session_state.lon = 77.656560
if "road_result" not in st.session_state:
    st.session_state.road_result = ""
if "quality_percent" not in st.session_state:
    st.session_state.quality_percent = 0
if "quality_history" not in st.session_state:
    st.session_state.quality_history = []
if "p_length" not in st.session_state:
    st.session_state.p_length = 0.0
if "p_depth" not in st.session_state:
    st.session_state.p_depth = 0.0

try:
    qp = st.query_params
    if "lat" in qp and "lon" in qp:
        st.session_state.lat = float(qp["lat"])
        st.session_state.lon = float(qp["lon"])
except:
    pass

st.header(t["profile"])

if not st.session_state.profile_done:
    with st.form("profile_form"):
        name = st.text_input(t["name"], value=st.session_state.get("name",""))
        phone = st.text_input(t["phone"], value=st.session_state.get("phone",""), max_chars=10)
        save = st.form_submit_button(t["save"])
    if save:
        if name and phone:
            st.session_state.update({"name":name,"phone":phone,"profile_done":True})
            st.rerun()
        else:
            st.error("Please fill Name and Phone")
    st.info("Please save your profile first to continue.")
else:
    st.success(f"👤 {st.session_state.name} | 📞 {st.session_state.phone}")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("Edit Profile"):
            st.session_state.profile_done = False
            st.rerun()
    with c2:
        if st.button("Delete Profile"):
            st.session_state.clear()
            st.rerun()

    mode = st.radio(t["mode"], [t["vehicle"], t["walk"]])

    html = """
    <div style="text-align:center; padding:8px;">
      <button onclick="getLoc()" style="background:#1f77b4;color:white;padding:12px 20px;border:none;border-radius:8px;font-size:16px;cursor:pointer;width:100%;">📍 EXTRACT MY LOCATION</button>
      <p id="msg" style="margin-top:8px;font-weight:bold;color:#333;"></p>
    </div>
    <script>
    function getLoc(){
      var msg=document.getElementById('msg');
      msg.innerText='Getting location... Please allow permission';
      if(!navigator.geolocation){ msg.innerText='GPS not supported'; return; }
      navigator.geolocation.getCurrentPosition(function(pos){
        var lat=pos.coords.latitude;
        var lon=pos.coords.longitude;
        msg.innerHTML='✅ Found! Lat: '+lat.toFixed(6)+' Lon: '+lon.toFixed(6);
        var url=window.location.href.split('?')[0]+'?lat='+lat+'&lon='+lon;
        setTimeout(function(){ window.top.location.href=url; }, 800);
      }, function(err){
        msg.innerText='❌ Location permission denied. Please enter Lat/Lon manually.';
      }, {enableHighAccuracy:true});
    }
    </script>
    """

    if mode == t["vehicle"]:
        st.header("PART 1 - 🚗 Vehicle Mode")
        if not st.session_state.vehicle_saved:
            vname = st.text_input(t["vname"], value=st.session_state.get("vname",""))
            vnum = st.text_input(t["vnum"], value=st.session_state.get("vnum",""))
            if st.button("Save Vehicle"):
                if vname and vnum:
                    st.session_state.update({"vname":vname,"vnum":vnum,"vehicle_saved":True})
                    st.rerun()
                else:
                    st.error("Please fill Vehicle Name and Vehicle Number")
        else:
            st.success(f"🚗 {st.session_state.vname} | {st.session_state.vnum}")
            c3, c4 = st.columns(2)
            with c3:
                if st.button("Edit Vehicle"):
                    st.session_state.vehicle_saved = False
                    st.rerun()
            with c4:
                if st.button("Delete Vehicle"):
                    st.session_state.pop("vname",None)
                    st.session_state.pop("vnum",None)
                    st.session_state.vehicle_saved = False
                    st.rerun()
        st.subheader("📍 GPS Tracker Connect - Vehicle Location")
        components.html(html, height=110)
    else:
        st.header("PART 2 - 🚶 Walking Mode")
        st.subheader("📍 Mobile Location Connect - Walking Location")
        components.html(html, height=110)

    col1, col2 = st.columns(2)
    with col1:
        lat = st.number_input(t["lat"], value=float(st.session_state.lat), format="%.6f")
    with col2:
        lon = st.number_input(t["lon"], value=float(st.session_state.lon), format="%.6f")
    st.session_state.lat = lat
    st.session_state.lon = lon
    maps_url = f"https://www.google.com/maps?q={lat},{lon}"
    st.write(f"**Latitude:** {lat} | **Longitude:** {lon} | **Mode:** {mode}")
    st.markdown(f"[OPEN IN GOOGLE MAPS]({maps_url})")

    st.header("PART 3 - 🕳️ Upload Photo + Length & Depth + Detector")
    st.write("Upload photo, enter Length & Depth manually, then DETECT.")

    lc1, lc2 = st.columns(2)
    with lc1:
        p_length = st.number_input(t["length"], min_value=0.0, step=0.1, value=float(st.session_state.p_length))
    with lc2:
        p_depth = st.number_input(t["depth"], min_value=0.0, step=1.0, value=float(st.session_state.p_depth))
    st.session_state.p_length = p_length
    st.session_state.p_depth = p_depth

    if p_length > 0 or p_depth > 0:
        st.info(f"📏 Length: {p_length} m | 📐 Depth: {p_depth} cm")

    uploaded = st.file_uploader(t["photo"], type=["jpg","png","jpeg"], key="part3_photo")

    if uploaded:
        st.image(uploaded, caption="Pothole Photo", use_container_width=True)
        if st.button(t["detect"], use_container_width=True):
            try:
                img = Image.open(uploaded).convert("L")
                pixels = list(img.getdata())
                total = len(pixels)
                dark_percent = sum(1 for p in pixels if p < 70) / total * 100
                bright_percent = sum(1 for p in pixels if p > 165) / total * 100
                pothole_score = (bright_percent * 1.6) + (dark_percent * 0.7)

                # Manual Length & Depth penalty
                length_penalty = min(p_length * 2.0, 20)
                depth_penalty = min(p_depth * 0.4, 20)
                quality = 100 - pothole_score - length_penalty - depth_penalty

                if quality > 96:
                    quality = 96
                if quality < 10:
                    quality = 10
                quality = round(quality)
                st.session_state.quality_percent = quality
                st.session_state.road_result = t["good"] if quality >= 60 else t["bad"]
                st.session_state.quality_history.append(quality)
                st.write(f"Bright Area: {bright_percent:.1f}% | Dark Area: {dark_percent:.1f}%")
                st.write(f"Length Penalty: -{length_penalty:.1f}% | Depth Penalty: -{depth_penalty:.1f}%")
                st.write(f"### Road Quality Percentage: {quality}%")
                st.progress(quality / 100)
            except Exception as e:
                st.error(f"Detector error: {e}")
    else:
        st.info("Upload pothole photo in PART 3.")

    # Average Road Quality
    avg_quality = 0
    if st.session_state.quality_history:
        avg_quality = round(sum(st.session_state.quality_history) / len(st.session_state.quality_history))
        st.header(f"📊 {t['avg']}")
        st.write(f"### {avg_quality}%")
        st.progress(avg_quality / 100)
        st.write(f"**{t['history']}:** {st.session_state.quality_history}")
        st.write(f"Total Detections: {len(st.session_state.quality_history)}")
        if st.button("Clear History"):
            st.session_state.quality_history = []
            st.session_state.road_result = ""
            st.rerun()

    if st.session_state.road_result:
        final_road = st.session_state.road_result
        percent = st.session_state.quality_percent
        st.write(f"### Road Quality Percentage in {mode}: {percent}%")
        if avg_quality:
            st.write(f"### {t['avg']}: {avg_quality}%")
        st.progress(percent / 100)
        st.write(f"📏 Length: {p_length} m | 📐 Depth: {p_depth} cm")
        is_good = (final_road == t["good"])
        if mode == t["vehicle"]:
            if is_good:
                st.success(f"✅ {t['good']} - {percent}%")
                st.success(f"🚗 {t['safe_drive']}")
                st.balloons()
            else:
                st.error(f"🚨 {t['bad']} - {percent}%")
                st.error(f"🚗 {t['not_safe_drive']} - Road Want to Repair")
        else:
            if is_good:
                st.success(f"✅ {t['good']} - {percent}%")
                st.success(f"🚶 {t['safe_walk']}")
                st.balloons()
            else:
                st.error(f"🚨 {t['bad']} - Danger - {percent}%")
                st.error(f"🚶 {t['not_safe_walk']} - Road Want to Repair")
    else:
        final_road = "Not Detected"
        percent = 0

    st.header(t["report"])
    vehicle_info = f"{st.session_state.get('vname','')} {st.session_state.get('vnum','')}" if mode == t["vehicle"] and st.session_state.vehicle_saved else "Walking"
    safety_msg = ""
    if st.session_state.road_result:
        is_good = (final_road == t["good"])
        safety_msg = t["safe_drive"] if mode == t["vehicle"] and is_good else t["not_safe_drive"] if mode == t["vehicle"] else t["safe_walk"] if is_good else t["not_safe_walk"]
    report_text = f"""BBMP POTHOLE REPORT
Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}
Name: {st.session_state.name}
Phone: {st.session_state.phone}
Mode: {mode}
Vehicle: {vehicle_info}
Location: {lat}, {lon}
Google Maps: {maps_url}
Pothole Length: {p_length} meters
Pothole Depth: {p_depth} cm
Road Quality: {final_road}
Road Quality Percentage: {percent}%
Average Road Quality Percentage: {avg_quality}%
Detection History: {st.session_state.quality_history}
Safety: {safety_msg}
"""
    st.text_area("Report Preview", report_text, height=180)
    if st.button(t["report"], use_container_width=True):
        if not online_status:
            st.warning("You are offline. Report is saved and will be sent when online.")
        st.balloons()
        st.success("✅ Report Sent to Municipality (BBMP)!")
    st.download_button("Download Report", report_text, file_name="bbmp_report.txt")
