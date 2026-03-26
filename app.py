import streamlit as st
import pandas as pd
import random
from datetime import datetime

st.set_page_config(page_title="Smart Crop Advisory | స్మార్ట్ పంట సలహా", page_icon="🌾", layout="wide")

# ───────────────────────────────────────────────────────────────────
# LANGUAGE TOGGLE
# ───────────────────────────────────────────────────────────────────
if "lang" not in st.session_state:
    st.session_state.lang = "en"

def t(en_text, te_text):
    return te_text if st.session_state.lang == "te" else en_text

# ───────────────────────────────────────────────────────────────────
# CSS
# ───────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700&display=swap');
.stApp { background:#0a0f0d; color:white; font-family:'Poppins',sans-serif; }
.title { text-align:center; font-size:44px; font-weight:700; color:#3ddc6c; margin-bottom:4px; }
.subtitle { text-align:center; color:#9dbea8; font-size:15px; margin-bottom:28px; }
.result-box { background:linear-gradient(135deg,#16a34a,#0d4a20); padding:24px; border-radius:16px;
              font-size:30px; font-weight:bold; text-align:center; color:white; margin-bottom:16px;
              border:1px solid #28a84a; box-shadow:0 4px 24px rgba(61,220,108,0.2); }
.metric-card { background:#1a2b1f; padding:16px; border-radius:12px; text-align:center;
               border:1px solid #2a3d2f; margin-bottom:4px; }
.metric-val { font-size:22px; font-weight:700; color:#3ddc6c; }
.metric-val-blue { font-size:22px; font-weight:700; color:#4ab0f5; }
.metric-val-yellow { font-size:22px; font-weight:700; color:#f5c842; }
.metric-val-red { font-size:22px; font-weight:700; color:#e84444; }
.info-card { background:#1a2b1f; padding:14px 16px; border-radius:12px; border:1px solid #2a3d2f; margin-bottom:10px; }
.info-card-blue { background:#1a2b1f; padding:14px 16px; border-radius:12px; border-left:4px solid #4ab0f5; margin-bottom:10px; }
.info-card-yellow { background:#1a2b1f; padding:14px 16px; border-radius:12px; border-left:4px solid #f5c842; margin-bottom:10px; }
.info-card-teal { background:#1a2b1f; padding:14px 16px; border-radius:12px; border-left:4px solid #2cd9c5; margin-bottom:10px; }
.info-card-green { background:#1a2b1f; padding:14px 16px; border-radius:12px; border-left:4px solid #3ddc6c; margin-bottom:10px; }
.info-card-red { background:#1a2b1f; padding:14px 16px; border-radius:12px; border-left:4px solid #e84444; margin-bottom:10px; }
.scheme-card { background:#1a2b1f; padding:16px; border-radius:12px; border-left:4px solid #4ab0f5; margin-bottom:10px; }
.next-card { background:#1f3326; padding:16px; border-radius:12px; border-top:3px solid #3ddc6c; text-align:center; margin-bottom:8px; }
.compare-head-green { background:#16a34a; padding:10px 14px; border-radius:10px 10px 0 0; font-weight:700; text-align:center; }
.compare-head-blue  { background:#2563eb; padding:10px 14px; border-radius:10px 10px 0 0; font-weight:700; text-align:center; }
.compare-head-orange{ background:#d97706; padding:10px 14px; border-radius:10px 10px 0 0; font-weight:700; text-align:center; }
section[data-testid="stSidebar"] { background:#0a0f0d; border-right:1px solid #1a2b1f; }
div[data-testid="stDataFrame"] table { font-size:13px; }
</style>
""", unsafe_allow_html=True)

# ───────────────────────────────────────────────────────────────────
# DATA
# ───────────────────────────────────────────────────────────────────
STATES = {
    "Andhra Pradesh": ["Anantapur","Chittoor","East Godavari","Guntur","Krishna","Kurnool",
                       "Nellore","Prakasam","Srikakulam","Visakhapatnam","Vizianagaram",
                       "West Godavari","YSR Kadapa"],
    "Telangana": ["Adilabad","Bhadradri Kothagudem","Hyderabad","Jagtial","Karimnagar",
                  "Khammam","Mahabubnagar","Medak","Nalgonda","Nizamabad",
                  "Rangareddy","Sangareddy","Siddipet","Warangal Rural","Warangal Urban"],
    "Karnataka": ["Bangalore Urban","Belgaum","Bidar","Dharwad","Hassan","Kolar",
                  "Mysore","Raichur","Shimoga","Tumkur"],
    "Tamil Nadu": ["Chennai","Coimbatore","Erode","Madurai","Salem","Thanjavur",
                   "Tiruchirappalli","Tirunelveli","Vellore"],
    "Maharashtra": ["Ahmednagar","Akola","Amravati","Aurangabad","Latur","Nagpur",
                    "Nashik","Pune","Solapur","Yavatmal"],
    "Odisha": ["Balasore","Bargarh","Cuttack","Ganjam","Kendrapara","Khordha",
               "Koraput","Puri","Sambalpur","Sundargarh"],
}

CROPS = [
    {"name":"Rice",      "te":"వరి",              "soil":["Clay","Loam"],          "season":["Kharif"],               "rain":[150,280],"temp":[20,35],"water":"High",   "profit":38000,"duration":120,"icon":"🌾"},
    {"name":"Cotton",    "te":"పత్తి",             "soil":["Black","Loam"],         "season":["Kharif"],               "rain":[70,150], "temp":[20,35],"water":"Medium", "profit":45000,"duration":180,"icon":"🌿"},
    {"name":"Maize",     "te":"మొక్కజొన్న",        "soil":["Red","Sandy","Loam"],   "season":["Kharif","Summer"],      "rain":[55,120], "temp":[18,33],"water":"Medium", "profit":28000,"duration":90, "icon":"🌽"},
    {"name":"Groundnut", "te":"వేరుశనగ",           "soil":["Red","Sandy","Loam"],   "season":["Rabi","Summer"],        "rain":[35,95],  "temp":[20,30],"water":"Low",    "profit":38000,"duration":110,"icon":"🥜"},
    {"name":"Chilli",    "te":"మిరప",              "soil":["Red","Black","Loam"],   "season":["Kharif","Rabi"],        "rain":[65,140], "temp":[20,32],"water":"Medium", "profit":55000,"duration":150,"icon":"🌶️"},
    {"name":"Turmeric",  "te":"పసుపు",             "soil":["Red","Loam"],           "season":["Kharif"],               "rain":[120,220],"temp":[20,30],"water":"High",   "profit":60000,"duration":240,"icon":"🌿"},
    {"name":"Sunflower", "te":"పొద్దుతిరుగుడు",    "soil":["Sandy","Red","Loam"],   "season":["Rabi","Kharif"],        "rain":[35,90],  "temp":[18,32],"water":"Low",    "profit":32000,"duration":90, "icon":"🌻"},
    {"name":"Ragi",      "te":"రాగి",              "soil":["Red","Loam"],           "season":["Kharif"],               "rain":[45,110], "temp":[20,32],"water":"Low",    "profit":24000,"duration":100,"icon":"🌾"},
    {"name":"Bajra",     "te":"సజ్జ",              "soil":["Sandy","Red"],          "season":["Kharif"],               "rain":[35,85],  "temp":[25,42],"water":"Low",    "profit":22000,"duration":75, "icon":"🌾"},
    {"name":"Sugarcane", "te":"చెరకు",             "soil":["Clay","Black","Loam"],  "season":["Kharif"],               "rain":[140,250],"temp":[20,36],"water":"High",   "profit":65000,"duration":365,"icon":"🎋"},
    {"name":"Banana",    "te":"అరటి",              "soil":["Clay","Loam"],          "season":["Kharif","Rabi","Summer"],"rain":[110,260],"temp":[22,36],"water":"High",   "profit":75000,"duration":300,"icon":"🍌"},
    {"name":"Tomato",    "te":"టమాటా",             "soil":["Red","Sandy","Loam"],   "season":["Rabi","Summer"],        "rain":[45,110], "temp":[18,32],"water":"Medium", "profit":35000,"duration":75, "icon":"🍅"},
    {"name":"Onion",     "te":"ఉల్లిపాయ",          "soil":["Sandy","Loam"],         "season":["Rabi"],                 "rain":[35,90],  "temp":[16,32],"water":"Medium", "profit":30000,"duration":120,"icon":"🧅"},
    {"name":"Jowar",     "te":"జొన్న",             "soil":["Black","Red","Loam"],   "season":["Kharif","Rabi"],        "rain":[40,100], "temp":[18,35],"water":"Low",    "profit":20000,"duration":110,"icon":"🌾"},
    {"name":"Soybean",   "te":"సోయాబీన్",          "soil":["Black","Loam"],         "season":["Kharif"],               "rain":[80,160], "temp":[20,32],"water":"Medium", "profit":32000,"duration":100,"icon":"🌱"},
    {"name":"Mustard",   "te":"ఆవాలు",             "soil":["Sandy","Loam"],         "season":["Rabi"],                 "rain":[25,75],  "temp":[10,25],"water":"Low",    "profit":25000,"duration":90, "icon":"🌼"},
]

SEEDS = {
    "Rice":      ["MTU-7029 (Samba Mahsuri) – High yield, short bold grain",
                  "Swarna (MTU-7029) – Flood tolerant, high yield",
                  "BPT-5204 – Fine grain, premium market price",
                  "JGL-1798 – Disease resistant, high yield",
                  "IR-64 – Drought tolerant, medium duration"],
    "Cotton":    ["Bunny Bt – High yield, bollworm resistant",
                  "RCH 659 Bt – Drought tolerant",
                  "Ankur-651 Bt – Vigorous germination",
                  "NCS-855 Bt – Good fibre quality"],
    "Maize":     ["DHM-117 – High yield hybrid",
                  "Pioneer 30V92 – Disease resistant",
                  "Dekalb-9144 – Stay-green trait",
                  "NK-6240 – High protein content"],
    "Groundnut": ["Kadiri-6 (K-6) – Bold grain, export quality",
                  "JL-24 – Early maturity, high oil %",
                  "TAG-24 – Aflatoxin resistant",
                  "TCGS-29 – High oil content (50%)"],
    "Chilli":    ["Teja (LCA-334) – High pungency, export quality",
                  "Guntur Sannam (S4) – Bold, export variety",
                  "LCA-960 – Disease resistant",
                  "Bharat (G-4) – High yield"],
    "Turmeric":  ["Prabha – High curcumin (6.5%)",
                  "Suguna – Disease resistant, high yield",
                  "Roma – High dry recovery",
                  "Suroma – Long fingers, premium price"],
    "Sunflower": ["KBSH-44 – High oil content (45%)",
                  "KBSH-41 – Early maturing",
                  "DRSH-1 – Head rot resistant"],
    "Ragi":      ["GPU-28 – High protein, blast resistant",
                  "HR-911 – Drought tolerant",
                  "GPU-66 – High yielding"],
    "Bajra":     ["HHB-67 – Drought tolerant, high yield",
                  "Proagro-9444 – Early maturing",
                  "MPMH-17 – Blast resistant"],
    "Banana":    ["Grand Naine (G-9) – Export quality, uniform bunch",
                  "Robusta – High yield",
                  "Rasthali – Local premium variety"],
    "Tomato":    ["Arka Rakshak – Disease resistant, high yield",
                  "NS-585 – Determinate growth",
                  "CO-3 – Heat tolerant"],
    "Onion":     ["Agrifound Dark Red – Long storage life",
                  "Bhima Raj – Export quality",
                  "Baswant-780 – High yield"],
    "Sugarcane": ["Co-86032 – High sugar recovery (11%)",
                  "CoC-671 – Early maturing",
                  "Co-0238 – High yielding"],
    "Jowar":     ["CSV-15 – High yield, drought tolerant",
                  "M-35-1 (Maldandi) – Roti quality",
                  "Phule Vasudha – Charcoal rot resistant"],
    "Soybean":   ["JS-335 – High yield, stem fly tolerant",
                  "JS-9560 – Yellow mosaic tolerant",
                  "NRC-37 – Wide adaptability"],
    "Mustard":   ["Pusa Bold – Large seeded, high yield",
                  "RH-749 – Early maturing",
                  "Varuna (T-59) – Widely adapted"],
}

FERTILIZERS = {
    "Rice":      {"Basal":"DAP 100 kg/ha + MOP 50 kg/ha + ZnSO4 25 kg/ha",
                  "Top dress 1":"Urea 55 kg/ha at 21 DAT (active tillering)",
                  "Top dress 2":"Urea 55 kg/ha at 42 DAT (panicle initiation)"},
    "Cotton":    {"Basal":"DAP 100 kg/ha + MOP 75 kg/ha + Boron 1 kg/ha",
                  "Top dress 1":"Urea 65 kg/ha at 30 DAT",
                  "Top dress 2":"Urea 65 kg/ha at 60 DAT (boll formation)"},
    "Maize":     {"Basal":"DAP 75 kg/ha + MOP 40 kg/ha",
                  "Top dress 1":"Urea 70 kg/ha at 25 DAT (knee-high stage)",
                  "Top dress 2":"Urea 70 kg/ha at 45 DAT (tasseling)"},
    "Groundnut": {"Basal":"SSP 400 kg/ha + Gypsum 250 kg/ha + ZnSO4 25 kg/ha",
                  "Top dress 1":"Urea 25 kg/ha at 25 DAT (only if pale green)"},
    "Chilli":    {"Basal":"DAP 125 kg/ha + MOP 62 kg/ha + ZnSO4 25 kg/ha",
                  "Top dress 1":"Urea 40 kg/ha at 30 DAT",
                  "Top dress 2":"Urea 40 kg/ha at 60 DAT (fruit set)",
                  "Foliar":"0.5% Boron spray at flowering"},
    "Turmeric":  {"Basal":"FYM 30 t/ha + DAP 150 kg/ha + MOP 100 kg/ha",
                  "Top dress 1":"Urea 80 kg/ha at 60 DAT",
                  "Top dress 2":"Urea 80 kg/ha at 120 DAT",
                  "Mulch":"Paddy straw mulch 10 t/ha"},
    "Sunflower": {"Basal":"DAP 100 kg/ha + MOP 50 kg/ha + Boron 1 kg/ha",
                  "Top dress 1":"Urea 65 kg/ha at 30 DAT",
                  "Foliar":"0.2% Borax spray at bud stage"},
    "Banana":    {"Basal":"FYM 10 kg/plant + Neem cake 1 kg/plant",
                  "Monthly":"Urea 100g + MOP 100g per plant/month",
                  "Micro":"ZnSO4 50g + Borax 50g/plant at 3 & 6 months"},
    "Tomato":    {"Basal":"DAP 100 kg/ha + MOP 50 kg/ha + ZnSO4 25 kg/ha",
                  "Top dress 1":"Urea 50 kg/ha at 25 DAT",
                  "Foliar":"0.5% KNO3 at flowering & fruiting"},
    "Onion":     {"Basal":"DAP 100 kg/ha + MOP 50 kg/ha + Sulphur 25 kg/ha",
                  "Top dress 1":"Urea 50 kg/ha at 30 DAT",
                  "Top dress 2":"Urea 50 kg/ha at 50 DAT"},
    "Sugarcane": {"Basal":"FYM 25 t/ha + DAP 150 kg/ha + MOP 150 kg/ha + ZnSO4 25 kg/ha",
                  "Urea":"250 kg/ha split 3 times at 30, 60, 90 DAT",
                  "Mulch":"Trash mulch 10 t/ha between rows"},
    "Ragi":      {"Basal":"DAP 75 kg/ha + MOP 25 kg/ha",
                  "Top dress 1":"Urea 40 kg/ha at 25 DAT"},
    "Bajra":     {"Basal":"DAP 50 kg/ha + MOP 25 kg/ha",
                  "Top dress 1":"Urea 40 kg/ha at 20 DAT"},
    "Jowar":     {"Basal":"DAP 75 kg/ha + MOP 25 kg/ha",
                  "Top dress 1":"Urea 65 kg/ha at 25 DAT"},
    "Soybean":   {"Basal":"DAP 75 kg/ha + MOP 50 kg/ha + ZnSO4 25 kg/ha + Rhizobium seed treatment",
                  "Foliar":"0.2% MnSO4 at pod filling if deficiency seen"},
    "Mustard":   {"Basal":"DAP 100 kg/ha + MOP 40 kg/ha + Sulphur 40 kg/ha",
                  "Top dress 1":"Urea 65 kg/ha at 20 DAT"},
}

PESTICIDES = {
    "Rice":      [("Stem borer",    "Cartap Hydrochloride 4G – 18 kg/ha in standing water"),
                  ("Blast disease", "Tricyclazole 75WP – 0.6g/L at first symptom"),
                  ("Brown plant hopper","Imidacloprid 17.8SL – 0.3ml/L"),
                  ("Sheath blight", "Hexaconazole 5EC – 2ml/L")],
    "Cotton":    [("Pink bollworm",  "Spinosad 45SC – 0.3ml/L + pheromone traps"),
                  ("American bollworm","Emamectin Benzoate 5SG – 0.4g/L"),
                  ("Aphids/Whitefly","Imidacloprid 17.8SL – 0.3ml/L"),
                  ("Alternaria",    "Mancozeb 75WP – 2.5g/L")],
    "Maize":     [("Fall armyworm", "Emamectin Benzoate 5SG – 0.4g/L in funnel"),
                  ("Stem borer",    "Chlorpyrifos 20EC – 2.5ml/L"),
                  ("Turcicum blight","Mancozeb 75WP – 2g/L"),
                  ("Common rust",   "Propiconazole 25EC – 1ml/L")],
    "Groundnut": [("Leaf miner",    "Quinalphos 25EC – 2ml/L"),
                  ("Tikka disease", "Chlorothalonil 75WP – 2g/L"),
                  ("White grub",    "Chlorpyrifos 20EC – soil drenching"),
                  ("Collar rot",    "Carbendazim 50WP – 2g/L drench")],
    "Chilli":    [("Thrips",        "Spinosad 45SC – 0.5ml/L or Fipronil 5SC – 1ml/L"),
                  ("Mites",         "Dicofol 18.5EC – 2.5ml/L"),
                  ("Anthracnose",   "Copper oxychloride 50WP – 3g/L"),
                  ("Bacterial wilt","Streptomycin 500ppm + Copper 3g/L")],
    "Turmeric":  [("Rhizome rot",   "Metalaxyl + Mancozeb – 2.5g/L drench"),
                  ("Shoot borer",   "Dimethoate 30EC – 1.5ml/L"),
                  ("Leaf spot",     "Mancozeb 75WP – 2.5g/L"),
                  ("Nematodes",     "Carbofuran 3G – 33 kg/ha in soil")],
    "Sunflower": [("Capitulum borer","Indoxacarb 14.5SC – 1ml/L"),
                  ("Alternaria blight","Mancozeb 75WP – 2.5g/L"),
                  ("Downy mildew",  "Metalaxyl 8% + Mancozeb 64% – 2.5g/L"),
                  ("Aphids",        "Thiamethoxam 25WG – 0.2g/L")],
    "Ragi":      [("Blast",         "Tricyclazole 75WP – 0.6g/L"),
                  ("Ear head smut", "Thiram 75WS – 3g/kg seed treatment"),
                  ("Aphids",        "Dimethoate 30EC – 1ml/L")],
    "Bajra":     [("Downy mildew",  "Metalaxyl 35WS – seed treatment 6g/kg"),
                  ("Stem borer",    "Chlorpyrifos 20EC – 2.5ml/L"),
                  ("Ergot",         "Copper fungicide – 3g/L at flowering")],
    "Banana":    [("Panama wilt",   "Trichoderma viride 2% + Carbendazim 2g/L drench"),
                  ("Sigatoka",      "Propiconazole 25EC – 1ml/L"),
                  ("Weevil",        "Chlorpyrifos 20EC – 5ml/L soil drench")],
    "Tomato":    [("Fruit borer",   "Spinosad 45SC – 0.5ml/L"),
                  ("Early blight",  "Mancozeb 75WP – 2.5g/L"),
                  ("Late blight",   "Metalaxyl 8% + Mancozeb 64% – 2.5g/L"),
                  ("Bacterial wilt","Streptomycin 500ppm + Copper 3g/L drench")],
    "Onion":     [("Thrips",        "Spinosad 45SC – 0.5ml/L"),
                  ("Purple blotch", "Mancozeb 75WP – 2.5g/L"),
                  ("Downy mildew",  "Metalaxyl + Mancozeb – 2.5g/L"),
                  ("Basal rot",     "Carbendazim 50WP – 2g/L drench")],
    "Sugarcane": [("Internode borer","Chlorpyrifos 20EC – 2.5ml/L"),
                  ("Red rot",       "Carbendazim 50WP – 1g/L (sett treatment)"),
                  ("Pyrilla",       "Malathion 50EC – 2ml/L")],
    "Jowar":     [("Shoot fly",     "Imidacloprid 70WS – seed treatment"),
                  ("Stem borer",    "Chlorpyrifos 20EC – 2.5ml/L"),
                  ("Anthracnose",   "Mancozeb 75WP – 2.5g/L")],
    "Soybean":   [("Yellow mosaic", "Thiamethoxam seed treatment + control whitefly"),
                  ("Girdle beetle", "Indoxacarb 14.5SC – 1ml/L"),
                  ("Root rot",      "Carbendazim 50WP – 2g/L drench")],
    "Mustard":   [("Aphids",        "Thiamethoxam 25WG – 0.2g/L"),
                  ("Alternaria blight","Mancozeb 75WP – 2.5g/L"),
                  ("White rust",    "Metalaxyl + Mancozeb – 2.5g/L")],
}

IRRIGATION = {
    "Rice":      ["Maintain 5cm flood depth during vegetative & reproductive stages",
                  "Critical: Tillering, panicle initiation, and grain filling stages",
                  "Drain field 10 days before harvest for uniform ripening",
                  "AWD (Alternate Wetting & Drying) saves 30% water"],
    "Cotton":    ["Irrigate every 10–14 days; avoid waterlogging (root rot risk)",
                  "Critical: Square initiation, flowering, boll development",
                  "Avoid irrigation 2 weeks before harvest for fibre quality"],
    "Maize":     ["Irrigate every 7–10 days",
                  "Critical: Knee-high (V6), tasseling, silking, grain filling",
                  "Avoid water stress at tasseling — reduces pollination"],
    "Groundnut": ["Irrigate every 12–15 days; excess water causes aflatoxin",
                  "Critical: Pegging (35–45 DAT) and pod development (60–75 DAT)",
                  "Stop irrigation 15 days before harvest"],
    "Chilli":    ["Drip irrigation preferred: 30–35 min/day",
                  "Critical: Transplanting, flowering, fruit set stages",
                  "Fertigate Urea + MOP through drip for best results"],
    "Turmeric":  ["Irrigate every 7 days in summer, 15 days in monsoon",
                  "Mulch with paddy straw to retain soil moisture",
                  "Avoid waterlogging — causes rhizome rot"],
    "Sunflower": ["Irrigate every 10–12 days",
                  "Critical: Head formation (35–45 DAT) and seed filling (60–75 DAT)",
                  "Total 4–5 irrigations needed"],
    "Ragi":      ["Mostly rainfed; irrigate if rainfall < 50mm/week",
                  "2–3 supplemental irrigations if rain is insufficient",
                  "Critical: Ear head initiation and grain filling"],
    "Bajra":     ["1–2 irrigations only if rainfall is below 40mm",
                  "Critical: Flowering and grain filling stages",
                  "Highly drought tolerant — avoid over-irrigation"],
    "Sugarcane": ["Irrigate every 7 days in summer, 12–14 days in winter",
                  "Critical: Germination, tillering, and grand growth phases",
                  "Drip system saves >25% water vs flood irrigation"],
    "Banana":    ["Drip: 20–25 litres/plant/day in summer, 10–15 in winter",
                  "Never allow water stress — directly reduces bunch weight",
                  "Mulch around plants retains soil moisture"],
    "Tomato":    ["Drip irrigation preferred: 35–45 min/day",
                  "Critical: Transplanting, first flower, and fruit setting",
                  "Maintain uniform moisture to prevent blossom end rot"],
    "Onion":     ["Irrigate every 7–10 days; light but frequent",
                  "Critical: Bulb initiation (45 DAT) and bulb development",
                  "Stop irrigation 15 days before harvest for shelf life"],
    "Jowar":     ["Mostly rainfed; 2–3 irrigations in critical stages",
                  "Critical: Flag leaf and flowering stages",
                  "Excess irrigation increases lodging risk"],
    "Soybean":   ["Irrigate every 10–14 days",
                  "Critical: Flowering (R1) and seed filling (R5–R6)",
                  "Total 3–4 irrigations needed"],
    "Mustard":   ["First irrigation at 25–30 DAT (crown root initiation)",
                  "Second irrigation at 60–65 DAT (flowering)",
                  "Total 2–3 irrigations needed"],
}

SOWING = {
    "Rice":      {"Kharif":"June 15 – July 20 (nursery May–June; transplant after 25 days)", "Rabi":"Nov 15 – Dec 10"},
    "Cotton":    {"Kharif":"May 15 – June 20 (after pre-sowing irrigation)"},
    "Maize":     {"Kharif":"June 10 – July 15", "Summer":"Jan 20 – Feb 20"},
    "Groundnut": {"Kharif":"June 15 – July 10", "Rabi":"Nov 15 – Dec 10", "Summer":"Jan 15 – Feb 15"},
    "Chilli":    {"Kharif":"Nursery in May; Transplant July", "Rabi":"Nursery Sep–Oct; Transplant Oct–Nov"},
    "Turmeric":  {"Kharif":"May 15 – June 20 (seed rhizomes)"},
    "Sunflower": {"Rabi":"Oct 15 – Nov 20", "Kharif":"June 15 – July 15"},
    "Ragi":      {"Kharif":"June 15 – July 20"},
    "Bajra":     {"Kharif":"June 15 – July 20 (after good rain)"},
    "Sugarcane": {"Spring":"Jan 15 – Mar 15", "Autumn":"Sep 15 – Oct 30"},
    "Banana":    {"All":"Year-round; avoid Nov–Jan in North India"},
    "Tomato":    {"Rabi":"Oct 15 – Nov 30", "Summer":"Jan 15 – Feb 28"},
    "Onion":     {"Rabi":"Oct 15 – Nov 30"},
    "Jowar":     {"Kharif":"June 20 – July 20", "Rabi":"Oct 15 – Nov 10"},
    "Soybean":   {"Kharif":"June 20 – July 15 (after good rain)"},
    "Mustard":   {"Rabi":"Sep 25 – Oct 25 (early sowing gives more yield)"},
}

SOIL_INFO = {
    "Red":   {"pH":"5.5–7.0","Texture":"Sandy loam to loam","Drainage":"Good to excessive",
              "Organic Matter":"Low (0.5–1.5%)","Deficiencies":"Nitrogen, Phosphorus, Zinc, Iron",
              "Best Crops":"Groundnut, Maize, Ragi, Chilli, Sunflower, Soybean",
              "Improvement":["Apply FYM/compost 10–15 t/ha every year",
                             "Green manuring with Dhaincha before transplanting",
                             "Apply ZnSO4 25 kg/ha + FeSO4 spray 0.5%",
                             "Lime application (1–2 t/ha) if pH < 5.5",
                             "Vermicompost 2 t/ha improves water retention"]},
    "Black": {"pH":"7.5–8.5","Texture":"Heavy clay (montmorillonite)","Drainage":"Poor (waterlogging prone)",
              "Organic Matter":"Medium (1–2%)","Deficiencies":"Zinc, Manganese, Boron",
              "Best Crops":"Cotton, Sugarcane, Jowar, Soybean",
              "Improvement":["Create raised beds or ridges for drainage",
                             "Apply Gypsum 500–600 kg/ha",
                             "Apply ZnSO4 25 kg/ha + Borax 1 kg/ha",
                             "Deep ploughing once in 3 years",
                             "Avoid over-irrigation; check drainage before sowing"]},
    "Clay":  {"pH":"6.0–7.5","Texture":"Heavy clay, sticky and plastic when wet","Drainage":"Poor to moderate",
              "Organic Matter":"Medium to high (2–3%)","Deficiencies":"Phosphorus, Potassium, Aeration",
              "Best Crops":"Rice, Banana, Sugarcane, Wheat",
              "Improvement":["Mix coarse sand + organic matter to improve aeration",
                             "Apply Gypsum 400–500 kg/ha annually",
                             "Sub-soil ploughing every 3–4 years",
                             "Avoid working wet soil — severe compaction risk"]},
    "Sandy": {"pH":"5.5–7.5","Texture":"Coarse, gritty, single-grain","Drainage":"Excessive (rapid leaching)",
              "Organic Matter":"Very low (<0.5%)","Deficiencies":"All nutrients leach rapidly",
              "Best Crops":"Groundnut, Bajra, Onion, Maize, Watermelon",
              "Improvement":["Apply organic compost 20–25 t/ha every season",
                             "Use slow-release fertilizers (neem-coated urea)",
                             "Heavy mulching to reduce evaporation",
                             "Drip irrigation to reduce leaching",
                             "Grow cover crops (Cowpea) in off-season"]},
    "Loam":  {"pH":"6.0–7.0","Texture":"Balanced sand-silt-clay mixture","Drainage":"Moderate and excellent",
              "Organic Matter":"Medium (1.5–2.5%)","Deficiencies":"Minor Zinc and Boron in some regions",
              "Best Crops":"Almost all crops – Maize, Wheat, Cotton, Vegetables",
              "Improvement":["Maintain organic matter through crop residue incorporation",
                             "Apply FYM 10 t/ha once a year",
                             "Use balanced NPK as per soil test",
                             "Regular soil testing every 2 years"]},
}

ROTATION = {
    "Rice":["Groundnut","Sunflower","Onion","Tomato","Mustard"],
    "Cotton":["Groundnut","Jowar","Sunflower","Ragi","Soybean"],
    "Maize":["Groundnut","Onion","Sunflower","Soybean","Mustard"],
    "Groundnut":["Maize","Cotton","Ragi","Rice","Jowar"],
    "Chilli":["Maize","Groundnut","Onion","Sunflower","Ragi"],
    "Turmeric":["Rice","Maize","Groundnut","Onion","Mustard"],
    "Sunflower":["Groundnut","Maize","Onion","Ragi","Mustard"],
    "Ragi":["Groundnut","Maize","Chilli","Tomato","Soybean"],
    "Bajra":["Groundnut","Maize","Onion","Ragi","Mustard"],
    "Sugarcane":["Groundnut","Onion","Ragi","Maize","Soybean"],
    "Banana":["Maize","Groundnut","Onion","Tomato","Ragi"],
    "Tomato":["Maize","Ragi","Onion","Sunflower","Mustard"],
    "Onion":["Maize","Groundnut","Sunflower","Cotton","Soybean"],
    "Jowar":["Groundnut","Maize","Onion","Mustard","Ragi"],
    "Soybean":["Maize","Cotton","Jowar","Ragi","Onion"],
    "Mustard":["Maize","Groundnut","Onion","Chilli","Ragi"],
}

SCHEMES = [
    {"name":"PM Kisan Samman Nidhi",
     "benefit":"₹6,000/year (3 instalments of ₹2,000) directly to bank. All land-holding farmers eligible.",
     "link":"pmkisan.gov.in"},
    {"name":"PM Fasal Bima Yojana (PMFBY)",
     "benefit":"Crop insurance at 1.5% (Kharif), 2% (Rabi), 5% (commercial crops). Covers drought, flood, pest.",
     "link":"pmfby.gov.in"},
    {"name":"Rythu Bandhu (Telangana)",
     "benefit":"₹10,000/acre/year investment support (₹5,000 per season). No repayment required.",
     "link":"rythubandhu.telangana.gov.in"},
    {"name":"YSR Rythu Bharosa (AP)",
     "benefit":"₹13,500/year total: ₹7,500 state + ₹6,000 PM Kisan per family.",
     "link":"apagrisnet.gov.in"},
    {"name":"Soil Health Card Scheme",
     "benefit":"Free soil testing with nutrient report and crop-specific fertilizer recommendations every 2 years.",
     "link":"soilhealth.dac.gov.in"},
    {"name":"Kisan Credit Card (KCC)",
     "benefit":"Crop loans up to ₹3 lakh at 4% interest (vs 24–36% from moneylenders).",
     "link":"nabard.org/kcc"},
    {"name":"PM Krishi Sinchai Yojana (PMKSY)",
     "benefit":"90% subsidy on drip & sprinkler irrigation. Saves 40–50% water, increases yield 20–30%.",
     "link":"pmksy.gov.in"},
    {"name":"eNAM (National Agri Market)",
     "benefit":"Sell crops online at transparent prices across India. 1,260+ APMCs connected.",
     "link":"enam.gov.in"},
]

BASE_PRICES = {
    "Rice":2300,"Cotton":6800,"Maize":2000,"Groundnut":5700,"Chilli":18000,
    "Turmeric":14000,"Sunflower":6200,"Ragi":4000,"Bajra":2500,"Sugarcane":380,
    "Banana":2800,"Tomato":2200,"Onion":2100,"Jowar":2200,"Soybean":4200,"Mustard":5500,
}

TIPS = [
    "🌱 Rotate crops every season to maintain soil health and break pest cycles.",
    "💧 Drip irrigation saves 40–50% water vs flood irrigation. Subsidy available under PMKSY.",
    "🧪 Test your soil every 2 years at KVK for accurate fertilizer recommendations.",
    "🌿 Use neem-based pesticides to reduce chemical costs and protect beneficial insects.",
    "📱 Register on eNAM to get better crop prices across India.",
    "📋 Register for PMFBY crop insurance before the cutoff date — premium is just 1.5–5%.",
    "🚜 Deep plough once in 3 years to break hard pan and improve root penetration.",
    "🌾 Use certified seeds — they give 15–20% more yield than uncertified seeds.",
]

# ───────────────────────────────────────────────────────────────────
# SIDEBAR
# ───────────────────────────────────────────────────────────────────
with st.sidebar:
    col_en, col_te = st.columns(2)
    with col_en:
        if st.button("🇮🇳 English", use_container_width=True,
                     type="primary" if st.session_state.lang=="en" else "secondary"):
            st.session_state.lang = "en"
            st.rerun()
    with col_te:
        if st.button("🇮🇳 తెలుగు", use_container_width=True,
                     type="primary" if st.session_state.lang=="te" else "secondary"):
            st.session_state.lang = "te"
            st.rerun()

    st.markdown("---")
    st.markdown(f"### {t('🌿 Quick Info','🌿 శీఘ్ర సమాచారం')}")
    month = datetime.now().month
    if month in [6,7,8,9,10]:
        season_now = t("🌧️ Kharif Season","🌧️ ఖరీఫ్ సీజన్")
    elif month in [11,12,1,2,3]:
        season_now = t("☀️ Rabi Season","☀️ రబీ సీజన్")
    else:
        season_now = t("🌞 Summer Season","🌞 వేసవి సీజన్")
    st.success(season_now)
    st.info(f"📅 {datetime.now().strftime('%d %B %Y')}")

    st.markdown("---")
    st.markdown(f"### {t('📞 Helplines','📞 సహాయ కేంద్రాలు')}")
    st.markdown(f"🌾 **{t('Kisan Call Centre','కిసాన్ కాల్ సెంటర్')}:** 1800-180-1551 ({t('Free','ఉచితం')})")
    st.markdown(f"💰 **PM Kisan {t('Helpline','హెల్ప్‌లైన్')}:** 155261")
    st.markdown(f"🧪 **{t('Soil Testing','నేల పరీక్ష')}:** {t('Contact local KVK','స్థానిక KVK సంప్రదించండి')}")
    st.markdown(f"🌾 **{t('Agriculture Dept','వ్యవసాయ శాఖ')}:** 1100")

    st.markdown("---")
    st.markdown(f"### {t('📖 Tip of the Day','📖 నేటి చిట్కా')}")
    st.info(random.choice(TIPS))

# ───────────────────────────────────────────────────────────────────
# HEADER
# ───────────────────────────────────────────────────────────────────
st.markdown(f'<div class="title">🌾 {t("Smart Crop Advisory System","స్మార్ట్ పంట సలహా వ్యవస్థ")}</div>', unsafe_allow_html=True)
st.markdown(f'<div class="subtitle">{t("AI-Powered Farmer Decision Support  |  రైతులకు పంట సలహా","AI ఆధారిత రైతు నిర్ణయ సహాయ వ్యవస్థ")}</div>', unsafe_allow_html=True)

# ───────────────────────────────────────────────────────────────────
# INPUT FORM
# ───────────────────────────────────────────────────────────────────
st.markdown(f"### {t('📍 Farm Location & Conditions','📍 వ్యవసాయ స్థానం & పరిస్థితులు')}")
col1, col2 = st.columns(2)

with col1:
    state = st.selectbox(t("🗺️ State","🗺️ రాష్ట్రం"), list(STATES.keys()))
    district = st.selectbox(t("📍 District","📍 జిల్లా"), STATES[state])
    soil = st.selectbox(t("🪨 Soil Type","🪨 నేల రకం"),
        ["Red","Black","Clay","Sandy","Loam"],
        format_func=lambda x: {
            "Red":   t("Red Soil","ఎర్ర నేల"),
            "Black": t("Black Soil","నల్ల నేల"),
            "Clay":  t("Clay Soil","బంక నేల"),
            "Sandy": t("Sandy Soil","ఇసుక నేల"),
            "Loam":  t("Loam Soil","లోమ్ నేల"),
        }[x])
    season = st.selectbox(t("🌦️ Season","🌦️ సీజన్"),
        ["Kharif","Rabi","Summer"],
        format_func=lambda x: {
            "Kharif": t("Kharif (June–Oct)","ఖరీఫ్ (జూన్–అక్టో)"),
            "Rabi":   t("Rabi (Nov–Mar)","రబీ (నవం–మార్చి)"),
            "Summer": t("Summer (Apr–May)","వేసవి (ఏప్రి–మే)"),
        }[x])
    water = st.selectbox(t("💧 Water Availability","💧 నీటి లభ్యత"),
        ["Low","Medium","High"],
        index=1,
        format_func=lambda x: {
            "Low":    t("Low","తక్కువ"),
            "Medium": t("Medium","మధ్యమ"),
            "High":   t("High","అధికం"),
        }[x])
    prev_crop = st.selectbox(t("🔄 Previous Crop","🔄 గత పంట"),
        ["None","Rice","Cotton","Maize","Groundnut","Chilli","Turmeric","Sunflower","Ragi","Bajra","Sugarcane","Jowar","Soybean"])

with col2:
    temperature = st.slider(t("🌡️ Temperature °C","🌡️ ఉష్ణోగ్రత °C"), 10, 45, 30)
    rainfall    = st.slider(t("🌧️ Rainfall (mm/season)","🌧️ వర్షపాతం mm/సీజన్"), 0, 350, 120)
    land_acres  = st.slider(t("🏡 Land Area (Acres)","🏡 భూమి విస్తీర్ణం (ఎకరాలు)"), 1, 50, 5)
    soil_ph     = st.slider(t("🧪 Soil pH","🧪 నేల pH"), 4.0, 9.0, 6.5, 0.1)

st.markdown("")
run = st.button(t("🌱 Get Crop Recommendation","🌱 పంట సలహా పొందండి"), use_container_width=True)

# ───────────────────────────────────────────────────────────────────
# RECOMMENDATION ENGINE
# ───────────────────────────────────────────────────────────────────
if run:
    scores = {}
    for crop in CROPS:
        s = 0
        if soil in crop["soil"]:
            s += 25
        elif "Loam" in crop["soil"] and soil == "Loam":
            s += 25
        if season in crop["season"] or "All" in crop["season"]:
            s += 20
        if crop["rain"][0] <= rainfall <= crop["rain"][1]:
            s += 15
        else:
            diff = min(abs(rainfall - crop["rain"][0]), abs(rainfall - crop["rain"][1]))
            if diff <= 30:
                s += 8
        if crop["temp"][0] <= temperature <= crop["temp"][1]:
            s += 15
        else:
            diff = min(abs(temperature - crop["temp"][0]), abs(temperature - crop["temp"][1]))
            if diff <= 3:
                s += 8
        if water == crop["water"]:
            s += 10
        elif (crop["water"] == "High" and water == "Medium") or \
             (crop["water"] == "Medium" and water == "Low"):
            s += 4
        if prev_crop == crop["name"]:
            s -= 25
        s += random.randint(0, 3)
        scores[crop["name"]] = max(0, min(100, s))

    sorted_crops = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    best         = sorted_crops[0][0]
    crop_data    = next(c for c in CROPS if c["name"] == best)
    mandi_price  = BASE_PRICES.get(best, 2000) + random.randint(-200, 300)
    total_profit = crop_data["profit"] * land_acres

    # ── RESULT HEADER ──
    te_name = crop_data.get("te","")
    st.markdown(
        f'<div class="result-box">✅ {t("Recommended Crop","సిఫారసు పంట")}: '
        f'{crop_data["icon"]} {best} / {te_name} &nbsp;|&nbsp; '
        f'{t("Match Score","స్కోర్")}: {scores[best]}/100</div>',
        unsafe_allow_html=True
    )
    st.progress(min(scores[best]/100, 1.0))

    # ── KEY METRICS ──
    mc1, mc2, mc3, mc4 = st.columns(4)
    with mc1:
        st.markdown(f'<div class="metric-card">{t("💰 Profit / Acre","💰 ఎకరాకు లాభం")}<br><div class="metric-val">₹{crop_data["profit"]:,}</div></div>', unsafe_allow_html=True)
    with mc2:
        st.markdown(f'<div class="metric-card">{t(f"📊 Total ({land_acres} Acres)",f"📊 మొత్తం ({land_acres} ఎకరాలు)")}<br><div class="metric-val">₹{total_profit:,}</div></div>', unsafe_allow_html=True)
    with mc3:
        st.markdown(f'<div class="metric-card">{t("🏪 Mandi Price","🏪 మండి ధర")}<br><div class="metric-val-blue">₹{mandi_price}/qtl</div></div>', unsafe_allow_html=True)
    with mc4:
        st.markdown(f'<div class="metric-card">{t("⏳ Duration","⏳ వ్యవధి")}<br><div class="metric-val-yellow">{crop_data["duration"]} {t("days","రోజులు")}</div></div>', unsafe_allow_html=True)

    st.markdown("---")

    # ── CHARTS ──
    ch1, ch2 = st.columns(2)
    with ch1:
        st.subheader(t("📊 Crop Score Comparison","📊 పంట స్కోర్ పోలిక"))
        chart_df = pd.DataFrame(sorted_crops[:8], columns=[t("Crop","పంట"), t("Score","స్కోర్")])
        st.bar_chart(chart_df.set_index(t("Crop","పంట")))

    with ch2:
        st.subheader(t("📈 Market Price Trend (8 Weeks)","📈 మార్కెట్ ధర ధోరణి (8 వారాలు)"))
        bp = BASE_PRICES.get(best, 2000)
        price_list = [bp + random.randint(-300, 300) for _ in range(7)] + [mandi_price]
        weeks = [f"W{i+1}" for i in range(8)]
        price_df = pd.DataFrame({"Week": weeks, t("Price (₹/qtl)","ధర (₹/క్వింటాల్)"): price_list})
        st.line_chart(price_df.set_index("Week"))
        avg_p = sum(price_list)/8
        if mandi_price >= avg_p:
            st.success(t(f"📊 Current ₹{mandi_price}/qtl is ABOVE 8-week avg ₹{avg_p:.0f}/qtl — good time to sell!",
                         f"📊 ప్రస్తుత ₹{mandi_price}/క్వింటాల్ 8-వారాల సగటు ₹{avg_p:.0f} కంటే ఎక్కువ — అమ్మడానికి మంచి సమయం!"))
        else:
            st.warning(t(f"📊 Current ₹{mandi_price}/qtl is BELOW 8-week avg ₹{avg_p:.0f}/qtl — consider storing if possible.",
                         f"📊 ప్రస్తుత ₹{mandi_price}/క్వింటాల్ 8-వారాల సగటు ₹{avg_p:.0f} కంటే తక్కువ — నిల్వ చేయడం పరిగణించండి."))

    st.markdown("---")

    # ── TABBED SECTIONS ──
    tab_labels = [
        t("🌱 Seeds","🌱 విత్తనాలు"),
        t("🧪 Fertilizers","🧪 ఎరువులు"),
        t("🐛 Pest Control","🐛 తెగులు నియంత్రణ"),
        t("💧 Irrigation","💧 నీటి పారుదల"),
        t("📅 Sowing","📅 విత్తన సమయం"),
        t("🏛️ Govt Schemes","🏛️ ప్రభుత్వ పథకాలు"),
    ]
    tabs = st.tabs(tab_labels)

    # Seeds
    with tabs[0]:
        st.markdown(f"### {t('Recommended Seed Varieties','సిఫారసు చేయబడిన విత్తన రకాలు')}")
        for s in SEEDS.get(best, [t("Consult local agricultural officer","స్థానిక వ్యవసాయాధికారిని సంప్రదించండి")]):
            st.markdown(f'<div class="info-card-green">✅ {s}</div>', unsafe_allow_html=True)
        st.info(t("💡 Always buy certified seeds from government-authorised dealers (MSC/APSSC/TSSDC). Check purity ≥98% and germination ≥85%.",
                  "💡 ప్రభుత్వ అనుమతి పొందిన డీలర్ల వద్ద మాత్రమే సర్టిఫైడ్ విత్తనాలు కొనండి. శుద్ధత ≥98%, మొలక % ≥85% చూడండి."))

    # Fertilizers
    with tabs[1]:
        st.markdown(f"### {t('Fertilizer Schedule','ఎరువుల షెడ్యూల్')}")
        for stage, dose in FERTILIZERS.get(best, {}).items():
            st.markdown(f'<div class="info-card-yellow">📦 <b>{stage}</b><br>{dose}</div>', unsafe_allow_html=True)
        st.info(t("💡 DAT = Days After Transplanting | FYM = Farmyard Manure | Always apply fertilizers based on soil test.",
                  "💡 DAT = నాటిన తర్వాత రోజులు | FYM = పొలపు ఎరువు | నేల పరీక్ష ఆధారంగా ఎరువులు వేయండి."))

    # Pest Control
    with tabs[2]:
        st.markdown(f"### {t('Common Pests & Treatment','సాధారణ తెగుళ్ళు & చికిత్స')}")
        for pest, remedy in PESTICIDES.get(best, []):
            st.markdown(f'<div class="info-card-red">🐛 <b>{pest}</b><br>🧴 {t("Remedy","నివారణ")}: {remedy}</div>', unsafe_allow_html=True)
        st.warning(t("⚠️ Always wear gloves and mask while applying pesticides. Follow label instructions. Prefer IPM approach.",
                     "⚠️ పురుగుమందులు వేసేటప్పుడు గ్లవ్స్ మరియు మాస్క్ వాడండి. లేబిల్ సూచనలు పాటించండి."))

    # Irrigation
    with tabs[3]:
        st.markdown(f"### {t('Irrigation Schedule','నీటి పారుదల షెడ్యూల్')}")
        for tip in IRRIGATION.get(best, []):
            st.markdown(f'<div class="info-card-teal">💧 {tip}</div>', unsafe_allow_html=True)
        st.info(t("💡 Drip irrigation eligible for 90% subsidy under PMKSY. Saves 40–50% water.",
                  "💡 డ్రిప్ సేద్యం PMKSY పథకం కింద 90% సబ్సిడీకి అర్హమైనది. 40–50% నీరు ఆదా అవుతుంది."))

    # Sowing Calendar
    with tabs[4]:
        st.markdown(f"### {t('Best Sowing Time','అత్యుత్తమ విత్తన సమయం')}")
        for seas, period in SOWING.get(best, {}).items():
            st.markdown(f'<div class="info-card-yellow">📅 <b>{seas} {t("Season","సీజన్")}:</b> {period}</div>', unsafe_allow_html=True)
        st.success(t(f"⏱️ Crop duration: approximately {crop_data['duration']} days to harvest",
                     f"⏱️ పంట వ్యవధి: సుమారు {crop_data['duration']} రోజులు పంటకోత వరకు"))

    # Govt Schemes
    with tabs[5]:
        st.markdown(f"### {t('Government Schemes for Farmers','రైతులకు ప్రభుత్వ పథకాలు')}")
        for scheme in SCHEMES:
            st.markdown(f'<div class="scheme-card">🏛️ <b>{scheme["name"]}</b><br>{scheme["benefit"]}<br><small>🌐 {scheme["link"]}</small></div>', unsafe_allow_html=True)

    st.markdown("---")

    # ── NET PROFIT CALCULATOR ──
    st.subheader(t("💰 Net Profit Calculator","💰 నికర లాభ లెక్కింపు"))
    st.markdown(t("Enter your input costs to see actual net profit after expenses.",
                  "నికర లాభం చూడడానికి మీ ఖర్చులు నమోదు చేయండి."))

    fc1, fc2, fc3, fc4 = st.columns(4)
    with fc1: seed_cost  = st.number_input(t("🌱 Seed Cost (₹/acre)","🌱 విత్తన ఖర్చు (₹/ఎకరా)"),  min_value=0, value=2000, step=500)
    with fc2: fert_cost  = st.number_input(t("🧪 Fertilizer (₹/acre)","🧪 ఎరువు ఖర్చు (₹/ఎకరా)"),   min_value=0, value=4000, step=500)
    with fc3: labor_cost = st.number_input(t("👷 Labour (₹/acre)","👷 కూలీ ఖర్చు (₹/ఎకరా)"),        min_value=0, value=5000, step=500)
    with fc4: other_cost = st.number_input(t("🔧 Other Costs (₹/acre)","🔧 ఇతర ఖర్చులు (₹/ఎకరా)"),  min_value=0, value=1500, step=500)

    total_input     = seed_cost + fert_cost + labor_cost + other_cost
    gross_rev       = crop_data["profit"]
    net_per_acre    = gross_rev - total_input
    net_total       = net_per_acre * land_acres
    roi             = (net_per_acre / total_input * 100) if total_input > 0 else 0

    pc1, pc2, pc3, pc4 = st.columns(4)
    with pc1: st.markdown(f'<div class="metric-card">{t("💸 Total Input/Acre","💸 మొత్తం ఖర్చు/ఎకరా")}<br><div class="metric-val-red">₹{total_input:,}</div></div>', unsafe_allow_html=True)
    with pc2: st.markdown(f'<div class="metric-card">{t("📦 Gross Revenue/Acre","📦 స్థూల ఆదాయం/ఎకరా")}<br><div class="metric-val">₹{gross_rev:,}</div></div>', unsafe_allow_html=True)
    with pc3:
        clr = "metric-val" if net_per_acre >= 0 else "metric-val-red"
        st.markdown(f'<div class="metric-card">{t("✅ Net Profit/Acre","✅ నికర లాభం/ఎకరా")}<br><div class="{clr}">₹{net_per_acre:,}</div></div>', unsafe_allow_html=True)
    with pc4: st.markdown(f'<div class="metric-card">{t("📈 ROI","📈 ROI")}<br><div class="metric-val-yellow">{roi:.1f}%</div></div>', unsafe_allow_html=True)

    if net_per_acre < 0:
        st.error(t("⚠️ Input costs exceed expected revenue. Reduce costs or choose a higher-value crop.",
                   "⚠️ ఖర్చులు ఆదాయాన్ని మించాయి. ఖర్చులు తగ్గించుకోండి లేదా అధిక విలువ పంట ఎంచుకోండి."))
    else:
        st.success(t(f"🎉 Expected net profit for {land_acres} acres: ₹{net_total:,}",
                     f"🎉 {land_acres} ఎకరాలకు నికర లాభం: ₹{net_total:,}"))

    st.markdown("---")

    # ── TOP 3 COMPARISON ──
    st.subheader(t("🔍 Top 3 Crops Comparison","🔍 టాప్ 3 పంటల పోలిక"))
    top3 = [next(c for c in CROPS if c["name"]==n) for n,_ in sorted_crops[:3]]
    badges = [
        (t("🥇 Best Pick","🥇 అత్యుత్తమ"), "compare-head-green"),
        (t("🥈 2nd Option","🥈 2వ ఎంపిక"),  "compare-head-blue"),
        (t("🥉 3rd Option","🥉 3వ ఎంపిక"),  "compare-head-orange"),
    ]
    cc1, cc2, cc3 = st.columns(3)
    for col, cd, (label, cls) in zip([cc1,cc2,cc3], top3, badges):
        with col:
            st.markdown(f"""
            <div class="{cls}">{label}: {cd['icon']} {cd['name']} / {cd.get('te','')}</div>
            <div class="info-card" style="border-radius:0 0 12px 12px;margin-top:0;">
                <b>{t('Score','స్కోర్')}:</b> {scores[cd['name']]}/100<br>
                <b>{t('Profit/Acre','లాభం/ఎకరా')}:</b> ₹{cd['profit']:,}<br>
                <b>{t('Water Need','నీటి అవసరం')}:</b> {cd['water']}<br>
                <b>{t('Season','సీజన్')}:</b> {', '.join(cd['season'])}<br>
                <b>{t('Soil','నేల')}:</b> {', '.join(cd['soil'])}<br>
                <b>{t('Rainfall','వర్షపాతం')}:</b> {cd['rain'][0]}–{cd['rain'][1]}mm<br>
                <b>{t('Temp','ఉష్ణోగ్రత')}:</b> {cd['temp'][0]}–{cd['temp'][1]}°C<br>
                <b>{t('Duration','వ్యవధి')}:</b> {cd['duration']} {t('days','రోజులు')}
            </div>""", unsafe_allow_html=True)

    st.markdown("---")

    # ── WEATHER RISK ──
    st.subheader(t("🌦️ Weather Risk Alert","🌦️ వాతావరణ ప్రమాద హెచ్చరిక"))
    risks = []
    if temperature > 40:
        risks.append(("danger", t(f"🔥 Extreme Heat — {temperature}°C: Use shade nets and increase irrigation frequency.",
                                   f"🔥 అత్యంత వేడి — {temperature}°C: షేడ్ నెట్స్ వాడండి, నీటిపారుదల పెంచండి.")))
    elif temperature > 36:
        risks.append(("warning", t(f"🌡️ High Temperature — {temperature}°C: Irrigate in early morning during flowering.",
                                    f"🌡️ అధిక ఉష్ణోగ్రత — {temperature}°C: పూత దశలో తెల్లవారుజామున నీరు పెట్టండి.")))
    if rainfall > 280:
        risks.append(("danger", t(f"🌊 Flood Risk — {rainfall}mm: Ensure proper field drainage to prevent root rot.",
                                   f"🌊 వరద ప్రమాదం — {rainfall}mm: మంచి నిర్జలీకరణం నిర్ధారించుకోండి.")))
    elif rainfall > 200:
        risks.append(("warning", t(f"🌧️ Heavy Rain — {rainfall}mm: Watch for fungal diseases. Apply fungicide.",
                                    f"🌧️ అధిక వర్షం — {rainfall}mm: శిలీంద్ర వ్యాధులు జాగ్రత్త. శిలీంద్రసంహారి వేయండి.")))
    elif rainfall < 40 and water == "Low":
        risks.append(("danger", t(f"🏜️ Drought Risk — {rainfall}mm + low water: Use drought-tolerant varieties and mulching.",
                                   f"🏜️ కరువు ప్రమాదం — {rainfall}mm + తక్కువ నీరు: కరువు సహన రకాలు ఎంచుకోండి.")))
    elif rainfall < 60:
        risks.append(("warning", t(f"☀️ Low Rainfall — {rainfall}mm: Plan supplemental irrigation.",
                                    f"☀️ తక్కువ వర్షం — {rainfall}mm: అదనపు నీటి పారుదల ప్రణాళిక చేయండి.")))
    if temperature < 15:
        risks.append(("warning", t(f"❄️ Cold Stress — {temperature}°C: Use plastic mulch or covers at night.",
                                    f"❄️ చలి ఒత్తిడి — {temperature}°C: రాత్రి ప్లాస్టిక్ కవర్లు వాడండి.")))
    if best in ["Rice","Sugarcane","Banana"] and water == "Low":
        risks.append(("danger", t(f"💧 Water Mismatch — {best} needs HIGH water but availability is Low.",
                                   f"💧 నీటి అసమతుల్యత — {best}కు అధిక నీరు అవసరం కానీ లభ్యత తక్కువగా ఉంది.")))

    if not risks:
        st.success(t("✅ No major weather risks detected. Conditions look favourable!",
                     "✅ పెద్ద వాతావరణ ప్రమాదాలు లేవు. పరిస్థితులు అనుకూలంగా ఉన్నాయి!"))
    for level, msg in risks:
        if level == "danger": st.error(msg)
        else: st.warning(msg)

    st.markdown("---")

    # ── SOIL HEALTH ──
    st.subheader(t("🧪 Soil Health Dashboard","🧪 నేల ఆరోగ్య డాష్‌బోర్డ్"))
    sinfo = SOIL_INFO.get(soil, SOIL_INFO["Loam"])
    si1, si2 = st.columns(2)
    with si1:
        st.markdown(f"**{t('📋 Soil Properties','📋 నేల లక్షణాలు')}**")
        for label_en, label_te, key in [
            ("pH Range","pH పరిధి","pH"),("Texture","ఆకృతి","Texture"),
            ("Drainage","నికాసీ","Drainage"),("Organic Matter","సేంద్రియ పదార్థం","Organic Matter"),
            ("Deficiencies","లోపాలు","Deficiencies"),("Best Crops","అనుకూల పంటలు","Best Crops")]:
            st.markdown(f'<div class="info-card" style="padding:10px 14px;margin-bottom:8px;"><b>{t(label_en,label_te)}:</b> {sinfo.get(key,"-")}</div>', unsafe_allow_html=True)
    with si2:
        st.markdown(f"**{t('🛠️ Improvement Tips','🛠️ మెరుగుదల చిట్కాలు')}**")
        for tip in sinfo.get("Improvement", []):
            st.markdown(f'<div class="info-card-yellow" style="padding:10px 14px;margin-bottom:8px;">✅ {tip}</div>', unsafe_allow_html=True)

    st.markdown("---")

    # ── NEXT SEASON PLANNER ──
    st.subheader(t("🔄 Next Season Crop Rotation Planner","🔄 వచ్చే సీజన్ పంట మార్పిడి ప్రణాళిక"))
    next_season = "Rabi" if season=="Kharif" else "Kharif" if season=="Rabi" else "Kharif"
    st.info(t(f"💡 You are in {season} season. After {best}, consider these crops for {next_season}:",
              f"💡 మీరు {season} సీజన్‌లో ఉన్నారు. {best} తర్వాత, {next_season} కోసం ఈ పంటలు పరిగణించండి:"))
    next_crops = ROTATION.get(best, ["Groundnut","Maize","Onion"])[:5]
    nc_cols = st.columns(len(next_crops))
    for col, nc in zip(nc_cols, next_crops):
        nc_data = next((c for c in CROPS if c["name"]==nc), None)
        if nc_data:
            with col:
                st.markdown(f"""<div class="next-card">
                    <div style="font-size:24px">{nc_data['icon']}</div>
                    <b>{nc}</b><br><small style="color:#9dbea8">{nc_data.get('te','')}</small><br>
                    <small style="font-family:monospace">💰 ₹{nc_data['profit']:,}/ac<br>⏳ {nc_data['duration']}d<br>💧 {nc_data['water']}</small>
                </div>""", unsafe_allow_html=True)

    st.markdown("---")

    # ── PRE-SEASON CHECKLIST ──
    st.subheader(t("✅ Pre-Season Farming Checklist","✅ సీజన్ ముందు వ్యవసాయ చెక్‌లిస్ట్"))
    st.markdown(t(f"Complete these steps before starting **{best}** cultivation.",
                  f"**{best}** సాగు ప్రారంభించే ముందు ఈ దశలు పూర్తి చేయండి."))

    if st.session_state.lang == "te":
        checklist = [
            ("🧪 నేల పరీక్ష", "సమీప KVK లేదా నేల పరీక్ష కేంద్రంలో నేల పరీక్ష చేయించుకోండి. pH, NPK స్థాయులు తెలుసుకోండి."),
            ("🌱 విత్తన ఎంపిక", "ప్రభుత్వ అనుమతి పొందిన డీలర్ల వద్ద సర్టిఫైడ్ విత్తనాలు కొనండి. శుద్ధత ≥98%, మొలక % ≥85% చూడండి."),
            ("💧 నీటి వనరు తనిఖీ", "బోర్వెల్ లోతు తనిఖీ చేయండి. డ్రిప్/స్ప్రింక్లర్ సిస్టమ్ రిపేర్ చేయండి."),
            ("🚜 భూమి సన్నద్ధం", "2–3 సార్లు లోతుగా దున్నండి. పీఠ ఎరువులు మరియు FYM వేసి దుక్కి తయారు చేయండి."),
            ("📋 పంట బీమా (PMFBY)", "దగ్గరలోని CSC/బ్యాంక్‌లో PMFBY నమోదు చేసుకోండి. ప్రీమియం కేవలం 1.5–5% మాత్రమే."),
            ("💳 కిసాన్ క్రెడిట్ కార్డ్", "బ్యాంక్‌లో KCC దరఖాస్తు చేయండి. 4% వడ్డీకే పంట రుణాలు పొందండి."),
            ("📦 ముందస్తు కొనుగోలు", "సీజన్ ముందే ఎరువులు, క్రిమిసంహారకాలు కొనండి. వీటి ధరలు సీజన్‌లో 20–30% పెరుగుతాయి."),
            ("📱 మార్కెట్ పరిశోధన", "eNAM, AgMarkNet లో మండి ధరలు వారపు చూడండి. పంట వేయడానికి ముందే MSP తెలుసుకోండి."),
            ("🌦️ వాతావరణ పర్యవేక్షణ", "IMD Meghdoot లేదా కిసాన్ సువిధ అప్లికేషన్ డౌన్‌లోడ్ చేయండి."),
            ("📞 KVK నమోదు", "జిల్లా KVK లో నమోదు చేసుకోండి. ఉచిత సాంకేతిక మార్గదర్శకత్వం పొందండి."),
        ]
    else:
        checklist = [
            ("🧪 Soil Testing", "Get soil tested at nearest KVK or Soil Testing Lab (free or ₹10). Know pH, NPK, and micronutrient status."),
            ("🌱 Seed Selection", "Buy certified seeds from govt-approved dealers only. Check purity ≥98% and germination ≥85%."),
            ("💧 Water Source Check", "Test borewell depth. Repair drip/sprinkler systems. Calculate water requirement for the chosen crop."),
            ("🚜 Land Preparation", "Deep plough 2–3 times. Apply basal fertilizers and FYM/compost while preparing beds."),
            ("📋 Crop Insurance (PMFBY)", "Register at nearest CSC/bank before cutoff date. Premium is only 1.5–5% of sum insured."),
            ("💳 Kisan Credit Card", "Apply for KCC at your bank. Get crop loans at just 4% interest vs 24–36% from moneylenders."),
            ("📦 Input Purchase Planning", "Buy fertilizers, pesticides, seeds in advance. Prices spike 20–30% at peak season."),
            ("📱 Market Research", "Check eNAM, AgMarkNet, and local mandi prices weekly. Know the MSP before sowing."),
            ("🌦️ Weather Monitoring", "Download IMD Meghdoot App or Kisan Suvidha App. Check 7-day forecast before field operations."),
            ("📞 KVK Registration", "Register at district KVK for free technical guidance, soil testing, and demo plots."),
        ]

    cl1, cl2 = st.columns(2)
    for i, (item, desc) in enumerate(checklist):
        with (cl1 if i % 2 == 0 else cl2):
            with st.expander(item):
                st.write(desc)