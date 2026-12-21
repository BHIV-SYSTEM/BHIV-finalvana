/**
 * VANA i18n: Comprehensive Cross-Page Phrase & Dynamic Pattern Translator
 * Translates all remaining static & dynamically rendered UI text nodes, options,
 * placeholders, titles, and aria-labels across all views in Hindi (hi) and
 * Marathi (mr), while losslessly restoring exact original English on lang === "en".
 */
(function (root, factory) {
  const api = factory();
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
  if (root) {
    root.VanaPhraseTranslator = api;
  }
})(typeof window !== "undefined" ? window : globalThis, function () {
  "use strict";

  // Maps: exact English string -> [Hindi, Marathi]
  const PHRASES = {
    // ── Header, Profile & Role Badges ────────────────────────────────────────
    "VANA Administrator": ["VANA प्रशासक", "VANA प्रशासक"],
    "Platform Admin": ["प्लेटफ़ॉर्म एडमिन", "प्लॅटफॉर्म अ‍ॅडमिन"],
    "Platform Admin · VANA": ["प्लेटफ़ॉर्म एडमिन · VANA", "प्लॅटफॉर्म अ‍ॅडमिन · VANA"],
    "Field Agent": ["फ़ील्ड एजेंट", "फील्ड एजंट"],
    "Field Agent · VANA": ["फ़ील्ड एजेंट · VANA", "फील्ड एजंट · VANA"],
    "Forest Officer": ["वन अधिकारी", "वन अधिकारी"],
    "Forest Officer · VANA": ["वन अधिकारी · VANA", "वन अधिकारी · VANA"],
    "Forest Dweller": ["वनवासी", "वनवासी"],
    "Forest Dweller · VANA": ["वनवासी · VANA", "वनवासी · VANA"],
    "Authenticated Official": ["प्रमाणित अधिकारी", "प्रमाणित अधिकारी"],
    "Refresh": ["रीफ्रेश करें", "रीफ्रेश करा"],
    "Sign Out": ["साइन आउट", "साइन आउट"],
    "Sign In": ["साइन इन करें", "साइन इन करा"],
    "Cancel": ["रद्द करें", "रद्द करा"],
    "Close": ["बंद करें", "बंद करा"],
    "Apply": ["आवेदन करें", "अर्ज करा"],
    "Register": ["पंजीकरण करें", "नोंदणी करा"],
    "Monitored": ["निगरानी में", "देखरेखीत"],
    "Retrieved": ["प्राप्त", "प्राप्त"],
    "Pending": ["लंबित", "प्रलंबित"],
    "Observation ID": ["अवलोकन ID", "निरीक्षण ID"],
    "No Records": ["कोई अभिलेख नहीं", "नोंदी नाहीत"],
    "No statutory records found in MasterDB": ["MasterDB में कोई वैधानिक अभिलेख नहीं मिला", "MasterDB मध्ये कोणत्याही वैधानिक नोंदी सापडल्या नाहीत"],
    "Dataset identifier:": ["डेटासेट पहचानकर्ता:", "डेटासेट ओळख:"],
    "✓ PRESERVED": ["✓ सुरक्षित", "✓ जतन केलेले"],
    "Yes": ["हाँ", "होय"],
    "No": ["नहीं", "नाही"],
    "false": ["असत्य (false)", "असत्य (false)"],
    "true": ["सत्य (true)", "सत्य (true)"],

    // ── Overview Regions, Chart & Evidence ───────────────────────────────────
    "Thane Creek": ["ठाणे क्रीक", "ठाणे खाडी"],
    "Pune": ["पुणे", "पुणे"],
    "Nagpur": ["नागपुर", "नागपूर"],
    "Nashik": ["नाशिक", "नाशिक"],
    "Western Ghats": ["पश्चिमी घाट", "पश्चिम घाट"],
    "Mumbai": ["मुंबई", "मुंबई"],
    "Navi Mumbai": ["नवी मुंबई", "नवी मुंबई"],
    "Vasai": ["वसई", "वसई"],
    "Thane": ["ठाणे", "ठाणे"],
    "Maval": ["मावल", "मावळ"],
    "Nov": ["नव", "नोव्हें"],
    "Dec": ["दिस", "डिसें"],
    "Jan": ["जन", "जाने"],
    "Feb": ["फर", "फेब्रु"],
    "Mar": ["मार्च", "मार्च"],
    "Apr": ["अप्रैल", "एप्रिल"],
    "May": ["मई", "मे"],
    "Jun": ["जून", "जून"],
    "Jul": ["जुलाई", "जुलै"],
    "Aug": ["अग", "ऑग"],
    "Sep": ["सित", "सप्टें"],
    "Oct": ["अक्टू", "ऑक्टो"],
    "Week 1": ["सप्ताह 1", "आठवडा 1"],
    "Week 2": ["सप्ताह 2", "आठवडा 2"],
    "Week 3": ["सप्ताह 3", "आठवडा 3"],
    "Week 4": ["सप्ताह 4", "आठवडा 4"],
    "FSI ISFR 2023 (50,858 km²)": ["FSI ISFR 2023 (50,858 वर्ग किमी)", "FSI ISFR 2023 (50,858 चौ.किमी)"],
    "Precipitation · Thane Creek": ["वर्षा · ठाणे क्रीक", "पर्जन्यमान · ठाणे खाडी"],
    "Thane Creek: Assessment paused": ["ठाणे क्रीक: मूल्यांकन स्थगित", "ठाणे खाडी: मूल्यांकन स्थगित"],
    "Info": ["सूचना", "माहिती"],
    "Medium": ["मध्यम", "मध्यम"],
    "MasterDB Ledger Connected": ["MasterDB बही जुड़ा हुआ है", "MasterDB नोंदवही जोडलेली आहे"],
    "Schema v2.2 validated with 1 canonical record": ["1 कैनोनिकल अभिलेख के साथ स्कीमा v2.2 सत्यापित", "1 कॅनॉनिकल नोंदीसह स्कीमा v2.2 प्रमाणित"],
    "Statutory FSI ISFR Baseline Active": ["वैधानिक FSI ISFR आधाररेखा सक्रिय", "वैधानिक FSI ISFR आधाररेखा सक्रिय"],
    "16.53% statewide forest cover verified from ledger": ["बही से 16.53% राज्यव्यापी वन आच्छादन सत्यापित", "नोंदवहीतून 16.53% राज्यव्यापी वन आच्छादन प्रमाणित"],
    "Cryptographic State Validated": ["क्रिप्टोग्राफिक स्थिति सत्यापित", "क्रिप्टोग्राफिक स्थिती प्रमाणित"],
    "SHA-256 seal integrity confirmed (9068c282...)": ["SHA-256 सील अखंडता पुष्ट (9068c282...)", "SHA-256 सील अखंडता पुष्ट (9068c282...)"],
    "Fail-Closed Invariant Enforced": ["फेल-क्लोज़्ड नियम लागू", "फेल-क्लोज्ड नियम लागू"],
    "SANSKAR runtime enforcing strict ABSTAIN ruling": ["SANSKAR रनटाइम सख्त ABSTAIN निर्णय लागू कर रहा है", "SANSKAR रनटाइम काटेकोर ABSTAIN निर्णय लागू करत आहे"],
    "5 Regional Stations in Standby": ["5 क्षेत्रीय केंद्र स्टैंडबाय में", "5 प्रादेशिक केंद्रे प्रतीक्षाधिन"],
    "Surveillance zones configured awaiting hardware intake": ["हार्डवेयर इनटेक की प्रतीक्षा में निगरानी क्षेत्र कॉन्फ़िगर किए गए", "हार्डवेअर इनटेकच्या प्रतीक्षेत देखरेख क्षेत्रे सज्ज"],

    // ── View 2: Environmental Monitoring ─────────────────────────────────────
    "Environmental Monitoring": ["पर्यावरण निगरानी", "पर्यावरणीय निरीक्षण"],
    "View and manage environmental observations from monitored locations.": [
      "निगरानी किए गए स्थानों से प्राप्त पर्यावरण अवलोकन देखें और प्रबंधित करें।",
      "निरीक्षण क्षेत्रांमधून प्राप्त पर्यावरणीय नोंदी पहा आणि व्यवस्थापित करा."
    ],
    "Sync Now": ["अभी सिंक करें", "आता सिंक करा"],
    "+ Submit Observation": ["+ अवलोकन दर्ज करें", "+ निरीक्षण नोंदवा"],
    "Group 3 v2.2 Schema Intake Active": ["समूह 3 v2.2 स्कीमा इनटेक सक्रिय", "गट 3 v2.2 स्कीमा इनटेक सक्रिय"],
    "Total Monitored Locations": ["कुल निगरानी स्थान", "एकूण निरीक्षण केंद्रे"],
    "Maharashtra state surveillance zones": ["महाराष्ट्र राज्य निगरानी क्षेत्र", "महाराष्ट्र राज्य देखरेख क्षेत्रे"],
    "Locations With Available Data": ["डेटा उपलब्ध स्थान", "डेटा उपलब्ध असलेली केंद्रे"],
    "Retrieved telemetry records in MasterDB": ["MasterDB में प्राप्त टेलीमेट्री अभिलेख", "MasterDB मधील प्राप्त टेलीमेट्री नोंदी"],
    "Locations Awaiting Data": ["डेटा की प्रतीक्षा वाले स्थान", "डेटाच्या प्रतीक्षेत केंद्रे"],
    "Pending upstream field sensor deployment": ["अपस्ट्रीम फ़ील्ड सेंसर परिनियोजन लंबित", "अपस्ट्रीम फील्ड सेन्सर बसवणे प्रलंबित"],
    "Observation Parameter:": ["अवलोकन पैरामीटर:", "निरीक्षण घटक:"],
    "All Parameters": ["सभी पैरामीटर", "सर्व घटक"],
    "Precipitation": ["वर्षा (Precipitation)", "पर्जन्यमान"],
    "Canopy Height": ["वन आच्छादन ऊँचाई", "वृक्ष आच्छादन उंची"],
    "Reset": ["रीसेट करें", "रीसेट करा"],
    "Search retrieved records by ID, parameter, location, or source...": [
      "ID, पैरामीटर, स्थान या स्रोत द्वारा अभिलेख खोजें...",
      "ID, घटक, ठिकाण किंवा स्रोतानुसार नोंदी शोधा..."
    ],
    "Retrieved Observations Directory": ["प्राप्त अवलोकनों की निर्देशिका", "मिळालेल्या निरीक्षणांची निर्देशिका"],
    "Actual records retrieved from Group 1 MasterDB via canonical lookup. (MasterDB does not expose a historical collection endpoint).": [
      "कैनोनिकल लुकअप द्वारा समूह 1 MasterDB से प्राप्त वास्तविक अभिलेख। (MasterDB ऐतिहासिक संग्रह एंडपॉइंट उजागर नहीं करता)।",
      "कॅनॉनिकल लुकअपद्वारे गट 1 MasterDB मधून मिळालेल्या प्रत्यक्ष नोंदी. (MasterDB ऐतिहासिक संकलन एंडपॉइंट देत नाही)."
    ],
    "Location": ["स्थान", "ठिकाण"],
    "Observation Type": ["अवलोकन प्रकार", "निरीक्षण प्रकार"],
    "Recorded Value": ["दर्ज मान", "नोंदवलेले मूल्य"],
    "Unit": ["इकाई", "एकक"],
    "Observation Date": ["अवलोकन तिथि", "निरीक्षण तारीख"],
    "Record Status": ["अभिलेख स्थिति", "नोंद स्थिती"],
    "Action": ["कार्रवाई", "कार्यवाही"],
    "Monitored regional surveillance zones with pending field edge sensor deployment. Under zero-fabrication doctrine, unpersisted observations are never simulated.": [
      "लंबित फ़ील्ड एज सेंसर वाले क्षेत्रीय निगरानी क्षेत्र। शून्य-निर्माण सिद्धांत के तहत, असंग्रहीत अवलोकन कभी सिमुलेट नहीं किए जाते।",
      "प्रलंबित फील्ड एज सेन्सर असलेली प्रादेशिक देखरेख क्षेत्रे. शून्य-बनावट तत्त्वानुसार, जतन न केलेली निरीक्षणे कधीही बनावट तयार केली जात नाहीत."
    ],
    "Monitored Location": ["निगरानी स्थान", "निरीक्षण ठिकाण"],
    "Reference Coordinates": ["संदर्भ निर्देशांक", "संदर्भ निर्देशांक"],
    "Deployment Status": ["परिनियोजन स्थिति", "तैनाती स्थिती"],
    "Next Operational Step": ["अगला परिचालन चरण", "पुढील कार्यवाही टप्पा"],
    "Retrieved from MasterDB": ["MasterDB से प्राप्त", "MasterDB मधून प्राप्त"],
    "Confirmed Live in MasterDB": ["MasterDB में लाइव पुष्ट", "MasterDB मध्ये थेट प्रमाणित"],
    "Awaiting Field Edge Sensor Deployment": ["फ़ील्ड एज सेंसर परिनियोजन की प्रतीक्षा", "फील्ड एज सेन्सर तैनातीची प्रतीक्षा"],
    "Pending Sensor Hardware": ["सेंसर हार्डवेयर लंबित", "सेन्सर हार्डवेअर प्रलंबित"],
    "Pending edge sensor telemetry feed": ["एज सेंसर टेलीमेट्री फ़ीड लंबित", "एज सेन्सर टेलीमेट्री फीड प्रलंबित"],
    "Retry Query": ["पुनः प्रयास करें", "पुन्हा प्रयत्न करा"],
    "Wait for edge sensor telemetry feed": ["एज सेंसर टेलीमेट्री फ़ीड की प्रतीक्षा करें", "एज सेन्सर टेलीमेट्री फीडची प्रतीक्षा करा"],
    "Location Info": ["स्थान जानकारी", "ठिकाणाची माहिती"],
    "Details": ["विवरण", "तपशील"],
    "Observation TC-Z03 Unresolved": ["अवलोकन TC-Z03 अनसुलझा", "निरीक्षण TC-Z03 प्रलंबित"],
    "MasterDB Service Degraded": ["MasterDB सेवा प्रभावित", "MasterDB सेवा बाधित"],
    "Lookup Failed": ["खोज विफल", "शोध अयशस्वी"],
    "No MasterDB Observation Available": ["कोई MasterDB अवलोकन उपलब्ध नहीं", "MasterDB निरीक्षण उपलब्ध नाही"],
    "No retrieved observation records match criteria": ["मानदंड से मेल खाने वाले कोई प्राप्त अवलोकन नहीं", "निकषांशी जुळणारी कोणतीही नोंद नाही"],
    "Active filters yield no records or awaiting upstream telemetry. Click below to reset filters and refresh data.": [
      "सक्रिय फ़िल्टर से कोई अभिलेख नहीं मिला या टेलीमेट्री की प्रतीक्षा है। डेटा रीफ्रेश करने के लिए नीचे क्लिक करें।",
      "सक्रिय फिल्टरमुळे नोंदी सापडल्या नाहीत किंवा टेलीमेट्रीची प्रतीक्षा आहे. डेटा रीफ्रेश करण्यासाठी खाली क्लिक करा."
    ],
    "Reset Filters & Refresh": ["फ़िल्टर रीसेट कर रीफ्रेश करें", "फिल्टर रीसेट करून रीफ्रेश करा"],
    "Retry MasterDB Lookup": ["MasterDB खोज पुनः प्रयास करें", "MasterDB शोध पुन्हा करा"],
    "Show All Monitored Locations": ["सभी निगरानी स्थान दिखाएँ", "सर्व निरीक्षण ठिकाणे पहा"],
    "Return to Primary Observation (Thane Creek)": ["प्राथमिक अवलोकन (ठाणे क्रीक) पर लौटें", "प्राथमिक निरीक्षणाकडे (ठाणे खाडी) परत जा"],
    "Restore Primary Observation": ["प्राथमिक अवलोकन पुनर्स्थापित करें", "प्राथमिक निरीक्षण पुनर्संचयित करा"],

    // ── View 3: Spatial Intelligence ─────────────────────────────────────────
    "Spatial Intelligence": ["स्थानिक बुद्धिमत्ता", "भौगोलिक बुद्धिमत्ता"],
    "Geographic distribution of VANA surveillance locations and MasterDB record resolution across Maharashtra.": [
      "महाराष्ट्र में VANA निगरानी स्थानों और MasterDB अभिलेखों का भौगोलिक वितरण।",
      "महाराष्ट्रातील VANA निरीक्षण केंद्रे आणि MasterDB नोंदींचे भौगोलिक वितरण."
    ],
    "Reset View": ["दृश्य रीसेट करें", "दृश्य रीसेट करा"],
    "Regional Surveillance Map": ["क्षेत्रीय निगरानी मानचित्र", "प्रादेशिक देखरेख नकाशा"],
    "Focus:": ["फ़ोकस:", "केंद्रित करा:"],
    "Awaiting Sensor Feed": ["सेंसर फ़ीड की प्रतीक्षा", "सेन्सर फीडची प्रतीक्षा"],
    "Zero-fabrication doctrine: unpersisted zones are never simulated.": [
      "शून्य-निर्माण सिद्धांत: असंग्रहीत क्षेत्रों का कभी अनुकरण नहीं किया जाता।",
      "शून्य-बनावट तत्त्व: जतन न केलेली क्षेत्रे कधीही बनावट दाखवली जात नाहीत."
    ],
    "Monitored Locations": ["निगरानी स्थान", "निरीक्षण केंद्रे"],
    "Select any surveillance zone to inspect details & center map view.": [
      "विवरण देखने और मानचित्र केंद्रित करने के लिए कोई निगरानी क्षेत्र चुनें।",
      "तपशील पाहण्यासाठी आणि नकाशा केंद्रित करण्यासाठी कोणतेही देखरेख क्षेत्र निवडा."
    ],
    "Environmental Intelligence": ["पर्यावरण बुद्धिमत्ता", "पर्यावरणीय बुद्धिमत्ता"],
    "Telemetry Active": ["टेलीमेट्री सक्रिय", "टेलीमेट्री सक्रिय"],
    "Pending Hardware": ["हार्डवेयर लंबित", "हार्डवेअर प्रलंबित"],
    "Precipitation Intake Reading": ["वर्षा इनटेक रीडिंग", "पर्जन्यमान नोंद"],
    "Regional Forest Health Baseline": ["क्षेत्रीय वन स्वास्थ्य आधाररेखा", "प्रादेशिक वन आरोग्य आधाररेखा"],
    "Statewide Surveillance Coverage": ["राज्यव्यापी निगरानी कवरेज", "राज्यव्यापी देखरेख व्याप्ती"],
    "Edge Ingestion Policy": ["एज इनजेशन नीति", "एज संकलन धोरण"],
    "Continuous Field Telemetry · Zero Fabrication": ["निरंतर फ़ील्ड टेलीमेट्री · शून्य निर्माण", "निरंतर फील्ड टेलीमेट्री · शून्य बनावट"],
    "Awaiting Hardware Uplink · Fail-Closed": ["हार्डवेयर अपलिंक की प्रतीक्षा · फेल-क्लोज़्ड", "हार्डवेअर अपलिंकची प्रतीक्षा · फेल-क्लोज्ड"],
    "Telemetry Halted (Unresolved)": ["टेलीमेट्री रुकी हुई (अनसुलझा)", "टेलीमेट्री थांबलेली (प्रलंबित)"],
    "Environmental baseline synchronized with Maharashtra GIS & Forest Department models.": [
      "महाराष्ट्र GIS और वन विभाग मॉडल के साथ समन्वित पर्यावरण आधाररेखा।",
      "महाराष्ट्र GIS आणि वन विभाग मॉडेल्सशी समन्वयित पर्यावरणीय आधाररेखा."
    ],
    "Recent Activity": ["हाल की गतिविधि", "अलीकडील घडामोडी"],
    "Live Ledger": ["लाइव बही", "थेट नोंदवही"],
    "MasterDB observation retrieved for TC-Z03": ["TC-Z03 के लिए MasterDB अवलोकन प्राप्त", "TC-Z03 साठी MasterDB निरीक्षण प्राप्त"],
    "Observation lookup failed: TC-Z03 unresolved": ["अवलोकन खोज विफल: TC-Z03 अनसुलझा", "निरीक्षण शोध अयशस्वी: TC-Z03 प्रलंबित"],
    "Group 1 canonical record verified · 0.1 mm reading": ["समूह 1 कैनोनिकल अभिलेख सत्यापित · 0.1 mm रीडिंग", "गट 1 कॅनॉनिकल नोंद प्रमाणित · 0.1 mm नोंद"],
    "5 Regional sensors in intake queue": ["इनटेक कतार में 5 क्षेत्रीय सेंसर", "इनटेक रांगेत 5 प्रादेशिक सेन्सर"],
    "MU-Z01, NM-Z01, VS-Z01, THN-Z01, MV-Z01 awaiting field telemetry": [
      "MU-Z01, NM-Z01, VS-Z01, THN-Z01, MV-Z01 फ़ील्ड टेलीमेट्री की प्रतीक्षा में",
      "MU-Z01, NM-Z01, VS-Z01, THN-Z01, MV-Z01 फील्ड टेलीमेट्रीच्या प्रतीक्षेत"
    ],

    // ── View 6: Field Operations & Drone Surveillance ────────────────────────
    "Field Operations & Drone Surveillance": ["फ़ील्ड संचालन एवं ड्रोन निगरानी", "क्षेत्रीय कार्ये व ड्रोन निरीक्षण"],
    "Ground sensor deployment, drone surveillance missions, field telemetry validation, and offline cache synchronization across Maharashtra forest zones.": [
      "महाराष्ट्र वन क्षेत्रों में ग्राउंड सेंसर परिनियोजन, ड्रोन मिशन, टेलीमेट्री सत्यापन और ऑफ़लाइन कैश सिंक।",
      "महाराष्ट्र वन क्षेत्रांमध्ये जमिनीवरील सेन्सर, ड्रोन मोहिमा, फील्ड टेलीमेट्री पडताळणी आणि ऑफलाइन सिंक."
    ],
    "Sync Offline Queue": ["ऑफ़लाइन कतार सिंक करें", "ऑफलाइन रांग सिंक करा"],
    "+ Submit Field Observation": ["+ फ़ील्ड अवलोकन दर्ज करें", "+ क्षेत्रीय निरीक्षण नोंदवा"],
    "Active Patrol Units": ["सक्रिय गश्ती इकाइयाँ", "सक्रिय गस्त पथके"],
    "3 Aerial Drones · 1 Ground Squad": ["3 हवाई ड्रोन · 1 ग्राउंड स्क्वाड", "3 हवाई ड्रोन · 1 जमिनीवरील पथक"],
    "Active in Field": ["फ़ील्ड में सक्रिय", "क्षेत्रात सक्रिय"],
    "Hardware Sensor Pods": ["हार्डवेयर सेंसर पॉड्स", "हार्डवेअर सेन्सर पॉड्स"],
    "IoT Weather · Soil Hydro · Optical": ["IoT मौसम · मृदा हाइड्रो · ऑप्टिकल", "IoT हवामान · मृदा हायड्रो · ऑप्टिकल"],
    "Calibrated": ["अंशांकित", "प्रमाणित (Calibrated)"],
    "Offline Sync Buffer": ["ऑफ़लाइन सिंक बफ़र", "ऑफलाइन सिंक बफर"],
    "IndexedDB / LocalStorage Safe": ["IndexedDB / लोकलस्टोरेज सुरक्षित", "IndexedDB / लोकलस्टोरेज सुरक्षित"],
    "Fail-Closed Protected": ["फेल-क्लोज़्ड सुरक्षित", "फेल-क्लोज्ड संरक्षित"],
    "GNSS & Sensor Calibration": ["GNSS एवं सेंसर अंशांकन", "GNSS आणि सेन्सर कॅलिब्रेशन"],
    "Dual-band RTK GPS Lock Active": ["डुअल-बैंड RTK GPS लॉक सक्रिय", "ड्युअल-बँड RTK GPS लॉक सक्रिय"],
    "Statutory Compliant": ["वैधानिक अनुरूप", "वैधानिक सुसंगत"],
    "Active Drone & Ground Surveillance Missions": ["सक्रिय ड्रोन एवं ग्राउंड निगरानी मिशन", "सक्रिय ड्रोन व जमिनीवरील निरीक्षण मोहिमा"],
    "Live Grid": ["लाइव ग्रिड", "थेट ग्रिड"],
    "Refresh Missions": ["मिशन रीफ्रेश करें", "मोहिमा रीफ्रेश करा"],
    "Mission Code": ["मिशन कोड", "मोहीम कोड"],
    "Surveillance Zone": ["निगरानी क्षेत्र", "देखरेख क्षेत्र"],
    "Hardware Unit": ["हार्डवेयर इकाई", "हार्डवेअर युनिट"],
    "Telemetry Type": ["टेलीमेट्री प्रकार", "टेलीमेट्री प्रकार"],
    "Status": ["स्थिति", "स्थिती"],
    "Thane Creek Mangroves": ["ठाणे क्रीक मैंग्रोव", "ठाणे खाडी खारफुटी"],
    "Multispectral Canopy NDVI": ["मल्टीस्पेक्ट्रल कैनोपी NDVI", "मल्टीस्पेक्ट्रल कैनोपी NDVI"],
    "Patrol In Flight": ["गश्त उड़ान में", "गस्त उड्डाणात"],
    "Log Intake": ["इनटेक दर्ज करें", "नोंद करा"],
    "Maval Western Ghats Spur": ["मावल पश्चिमी घाट क्षेत्र", "मावळ पश्चिम घाट पर्वतरांग"],
    "Forest Density 3D Mesh": ["वन घनत्व 3D मेश", "वन घनता 3D मेश"],
    "Scanning Grid": ["ग्रिड स्कैन जारी", "ग्रिड स्कॅन सुरू"],
    "Vasai Estuary Wetland": ["वसई मुहाना आर्द्रभूमि", "वसई खाडी पाणथळ"],
    "Salinity & Dissolved O2": ["लवणता एवं घुलित O2", "क्षारता आणि विरघळलेला O2"],
    "Continuous Feed": ["निरंतर फ़ीड", "निरंतर फीड"],
    "View Feed": ["फ़ीड देखें", "फीड पहा"],
    "Sanjay Gandhi National Park": ["संजय गांधी राष्ट्रीय उद्यान", "संजय गांधी राष्ट्रीय उद्यान"],
    "Soil Moisture & Bio-Telemetry": ["मृदा नमी एवं बायो-टेलीमेट्री", "मातीचा ओलावा आणि जैव-टेलीमेट्री"],
    "Standby · Geofenced": ["स्टैंडबाय · जियोफ़ेंस्ड", "प्रतीक्षाधिन · जिओफेन्स्ड"],
    "Field Equipment Calibration": ["फ़ील्ड उपकरण अंशांकन", "क्षेत्रीय उपकरण कॅलिब्रेशन"],
    "RTK Fixed": ["RTK फिक्स्ड", "RTK निश्चित"],
    "Trimble RTK GNSS Receiver": ["Trimble RTK GNSS रिसीवर", "Trimble RTK GNSS रिसीव्हर"],
    "Accuracy: ±0.015m · Satellites: 18": ["सटीकता: ±0.015m · उपग्रह: 18", "अचूकता: ±0.015m · उपग्रह: 18"],
    "LOCKED": ["लॉक्ड", "लॉक"],
    "Micasense Altum Multispectral": ["Micasense Altum मल्टीस्पेक्ट्रल", "Micasense Altum मल्टीस्पेक्ट्रल"],
    "Target Reflectance 99.2%": ["लक्ष्य परावर्तन 99.2%", "लक्ष्य परावर्तन 99.2%"],
    "CALIBRATED": ["अंशांकित", "प्रमाणित"],
    "Soil Moisture Hydro-Probes": ["मृदा नमी हाइड्रो-प्रोब्स", "मातीचा ओलावा हायड्रो-प्रोब्स"],
    "Permittivity Offset Valid": ["पारगम्यता ऑफ़सेट मान्य", "परमिटिव्हिटी ऑफसेट वैध"],
    "VERIFIED": ["सत्यापित", "प्रमाणित"],
    "Field Invariant Protocol": ["फ़ील्ड अपरिवर्तनीय प्रोटोकॉल", "फील्ड अपरिवर्तनीय प्रोटोकॉल"],
    "Zero-Fabrication Doctrine (§49.1):": ["शून्य-निर्माण सिद्धांत (§49.1):", "शून्य-बनावट तत्त्व (§49.1):"],
    "Unpersisted sensor telemetry is an explicit declared gap. Field operators must never simulate sensor payloads.": [
      "असंग्रहीत सेंसर टेलीमेट्री एक घोषित अंतराल है। फ़ील्ड ऑपरेटरों को कभी नकली सेंसर डेटा नहीं बनाना चाहिए।",
      "जतन न केलेली सेन्सर टेलीमेट्री ही घोषित त्रुटी मानली जाते. क्षेत्रीय कर्मचाऱ्यांनी कधीही बनावट डेटा तयार करू नये."
    ],
    "Offline Fallback (§26):": ["ऑफ़लाइन फ़ॉलबैक (§26):", "ऑफलाइन पर्याय (§26):"],
    "When cellular network is unavailable, observations are safely cached locally in device memory and SHA-256 hashed.": [
      "जब नेटवर्क अनुपलब्ध होता है, तो अवलोकन डिवाइस मेमोरी में सुरक्षित रूप से कैश और SHA-256 हैश किए जाते हैं।",
      "जेव्हा नेटवर्क उपलब्ध नसते, तेव्हा नोंदी डिव्हाइस मेमरीमध्ये सुरक्षितपणे साठवल्या जातात आणि SHA-256 हॅश केल्या जातात."
    ],

    // ── View 4: Decisions & Governance ───────────────────────────────────────
    "Decisions & Governance": ["निर्णय एवं शासन", "निर्णय व शासन"],
    "Review governance decisions, understand why actions were allowed or paused, and inspect the evidence behind each outcome.": [
      "शासन निर्णयों की समीक्षा करें, अनुमति या स्थगन के कारण समझें, और प्रत्येक परिणाम के पीछे के साक्ष्य जांचें।",
      "शासन निर्णयांचे पुनरावलोकन करा, कार्यवाही का मंजूर किंवा स्थगित झाली ते समजून घ्या आणि पुरावे तपासा."
    ],
    "Refresh Evaluation": ["मूल्यांकन रीफ्रेश करें", "मूल्यांकन रीफ्रेश करा"],
    "Inspect Evidence": ["साक्ष्य जांचें", "पुरावे तपासा"],
    "Statutory Review Queue": ["वैधानिक समीक्षा कतार", "वैधानिक पडताळणी रांग"],
    "Review incoming observations, evaluate sensor calibration, and audit SANSKAR governance rulings. (Statutory Review Only · Execution Dispatch Restricted to Admin).": [
      "आने वाले अवलोकनों की समीक्षा करें, सेंसर अंशांकन का मूल्यांकन करें, और SANSKAR शासन निर्णयों का ऑडिट करें। (केवल वैधानिक समीक्षा · प्रेषण एडमिन तक सीमित)।",
      "येणाऱ्या निरीक्षणांची तपासणी करा, सेन्सर कॅलिब्रेशन तपासा आणि SANSKAR शासन निर्णयांचे लेखापरीक्षण करा. (केवळ वैधानिक तपासणी · कार्यवाही अ‍ॅडमिनपुरती मर्यादित)."
    ],
    "Refresh Queue": ["कतार रीफ्रेश करें", "रांग रीफ्रेश करा"],
    "Observation ID": ["अवलोकन ID", "निरीक्षण ID"],
    "Zone & Survey": ["क्षेत्र एवं सर्वेक्षण", "क्षेत्र व सर्वेक्षण"],
    "Parameter": ["पैरामीटर", "घटक"],
    "Timestamp": ["समय-चिह्न", "वेळ नोंद"],
    "Calibration": ["अंशांकन", "कॅलिब्रेशन"],
    "Ruling": ["निर्णय", "निर्णय"],
    "Active Observation": ["सक्रिय अवलोकन", "सक्रिय निरीक्षण"],
    "Thane Creek Surveillance Zone": ["ठाणे क्रीक निगरानी क्षेत्र", "ठाणे खाडी देखरेख क्षेत्र"],
    "Retrieved Record": ["प्राप्त अभिलेख", "मिळालेली नोंद"],
    "Governance Ruling": ["शासन निर्णय", "शासन निर्णय"],
    "Statutory evaluation outcome": ["वैधानिक मूल्यांकन परिणाम", "वैधानिक मूल्यमापन निकाल"],
    "Action Paused": ["कार्रवाई स्थगित", "कार्यवाही स्थगित"],
    "Execution State": ["निष्पादन स्थिति", "अंमलबजावणी स्थिती"],
    "Physical operational action": ["भौतिक परिचालन कार्रवाई", "प्रत्यक्ष क्षेत्रीय कार्यवाही"],
    "Zero Side-Effects": ["शून्य दुष्प्रभाव", "शून्य दुष्परिणाम"],
    "Declared Evidence Gaps": ["घोषित साक्ष्य अंतराल", "घोषित पुराव्याची कमतरता"],
    "Raw payload omitted at capture": ["संग्रहण पर कच्चा पेलोड छोड़ा गया", "संकलनावेळी मूळ पेलोड वगळला"],
    "Contract §26 / §49.1": ["अनुबंध §26 / §49.1", "करार §26 / §49.1"],
    "Evaluation Scope:": ["मूल्यांकन दायरा:", "मूल्यमापन व्याप्ती:"],
    "Decision metrics reflect the active observation evaluation. Upstream Group 4 runtime executes evaluations on demand and does not expose historical collection queries.": [
      "निर्णय मीट्रिक सक्रिय अवलोकन मूल्यांकन दर्शाते हैं। समूह 4 रनटाइम मांग पर मूल्यांकन करता है और ऐतिहासिक संग्रह क्वेरी उजागर नहीं करता।",
      "निर्णय मोजमापे सक्रिय निरीक्षणाचे मूल्यमापन दर्शवतात. गट 4 रनटाइम मागणीनुसार मूल्यमापन करतो आणि ऐतिहासिक संकलन क्वेरी देत नाही."
    ],
    "Environmental Assessment for Thane Creek": ["ठाणे क्रीक हेतु पर्यावरण मूल्यांकन", "ठाणे खाडीसाठी पर्यावरणीय मूल्यमापन"],
    "Automated evaluation against statutory environmental rules and fail-closed safety criteria.": [
      "वैधानिक पर्यावरण नियमों और फेल-क्लोज़्ड सुरक्षा मानदंडों के विरुद्ध स्वचालित मूल्यांकन।",
      "वैधानिक पर्यावरण नियम आणि फेल-क्लोज्ड सुरक्षा निकषांनुसार स्वयंचलित मूल्यमापन."
    ],
    "Assessment Paused": ["मूल्यांकन स्थगित", "मूल्यमापन स्थगित"],
    "Action paused": ["कार्रवाई स्थगित", "कार्यवाही स्थगित"],
    "Governance Decision": ["शासन निर्णय", "शासन निर्णय"],
    "System Ruling:": ["प्रणाली निर्णय:", "प्रणाली निर्णय:"],
    "Action Eligibility:": ["कार्रवाई पात्रता:", "कार्यवाही पात्रता:"],
    "False (Ineligible)": ["असत्य (अपात्र)", "असत्य (अपात्र)"],
    "Abstention Required:": ["स्थगन आवश्यक:", "स्थगन आवश्यक:"],
    "True (Mandatory)": ["सत्य (अनिवार्य)", "सत्य (अनिवार्य)"],
    "Operational Execution": ["परिचालन निष्पादन", "कार्यवाही अंमलबजावणी"],
    "Physical Dispatch:": ["भौतिक प्रेषण:", "प्रत्यक्ष प्रेषण:"],
    "NONE (Locked)": ["कोई नहीं (लॉक्ड)", "काहीही नाही (लॉक)"],
    "Dispatched Action:": ["प्रेषित कार्रवाई:", "पाठवलेली कार्यवाही:"],
    "Execution Status:": ["निष्पादन स्थिति:", "अंमलबजावणी स्थिती:"],
    "Strict Fail-Closed Enforcement": ["सख्त फेल-क्लोज़्ड प्रवर्तन", "काटेकोर फेल-क्लोज्ड अंमलबजावणी"],
    "1. Known from evidence": ["1. साक्ष्य से ज्ञात", "1. पुराव्यावरून ज्ञात माहिती"],
    "2. Information missing": ["2. अनुपस्थित जानकारी", "2. अपुरी माहिती"],
    "3. Why it matters": ["3. यह क्यों महत्वपूर्ण है", "3. हे का महत्त्वाचे आहे"],
    "4. Next operational steps": ["4. अगले परिचालन चरण", "4. पुढील कार्यवाहीचे टप्पे"],
    "Current User Role & Permitted Actions": ["वर्तमान उपयोगकर्ता भूमिका और अनुमत कार्रवाइयाँ", "सध्याची वापरकर्ता भूमिका आणि परवानगीकृत कार्यवाही"],
    "Checking role permissions...": ["भूमिका अनुमतियाँ जांची जा रही हैं...", "भूमिका परवानग्या तपासत आहे..."],
    "Policy & Evidence Basis": ["नीति और साक्ष्य आधार", "धोरण आणि पुरावा आधार"],
    "Statutory rule citations & ledger records": ["वैधानिक नियम उद्धरण एवं बही अभिलेख", "वैधानिक नियम संदर्भ आणि नोंदवही नोंदी"],
    "Governed": ["शासित", "नियंत्रित"],
    "Canonical Zone ID": ["कैनोनिकल क्षेत्र ID", "कॅनॉनिकल क्षेत्र ID"],
    "Canonical Record ID": ["कैनोनिकल अभिलेख ID", "कॅनॉनिकल नोंद ID"],
    "Context Reference ID": ["संदर्भ रेफरेंस ID", "संदर्भ संदर्भ ID"],
    "None (Unresolved)": ["कोई नहीं (अनसुलझा)", "काहीही नाही (प्रलंबित)"],
    "Governing Policy Reference": ["शासी नीति संदर्भ", "नियंत्रक धोरण संदर्भ"],
    "Data Provenance": ["डेटा स्रोत प्रमाण", "डेटा उगम प्रमाण"],
    "Controlled Synthetic Data": ["नियंत्रित सिंथेटिक डेटा", "नियंत्रित सिंथेटिक डेटा"],
    "Quality State": ["गुणवत्ता स्थिति", "गुणवत्ता स्थिती"],
    "Calibration Verification": ["अंशांकन सत्यापन", "कॅलिब्रेशन पडताळणी"],
    "Not Verified": ["सत्यापित नहीं", "प्रमाणित नाही"],
    "GNSS Verification": ["GNSS सत्यापन", "GNSS पडताळणी"],
    "View Provenance Trail": ["स्रोत श्रृंखला देखें", "उगम साखळी पहा"],
    "Decision History Availability": ["निर्णय इतिहास उपलब्धता", "निर्णय इतिहास उपलब्धता"],
    "Upstream ledger integration parameters": ["अपस्ट्रीम बही एकीकरण पैरामीटर", "अपस्ट्रीम नोंदवही एकत्रीकरण घटक"],
    "On-Demand": ["मांग पर", "मागणीवर आधारित"],
    "Open Replay Verification": ["रीप्ले सत्यापन खोलें", "रीप्ले पडताळणी उघडा"],
    "Technical details & raw payload": ["तकनीकी विवरण एवं कच्चा पेलोड", "तांत्रिक तपशील व मूळ पेलोड"],
    "(Execution identifiers ▾)": ["(निष्पादन पहचानकर्ता ▾)", "(अंमलबजावणी अभिज्ञापक ▾)"],
    "Canonical Observation ID": ["कैनोनिकल अवलोकन ID", "कॅनॉनिकल निरीक्षण ID"],
    "Context ID": ["संदर्भ ID", "संदर्भ ID"],
    "Assessment Outcome": ["मूल्यांकन परिणाम", "मूल्यमापन निकाल"],
    "Raw System Ruling": ["प्रणाली का मूल निर्णय", "प्रणालीचा मूळ निर्णय"],
    "Decision Action": ["निर्णय कार्रवाई", "निर्णय कार्यवाही"],
    "Abstention Record ID": ["स्थगन अभिलेख ID", "स्थगन नोंद ID"],
    "Event ID": ["घटना ID", "घटना ID"],
    "Execution ID": ["निष्पादन ID", "अंमलबजावणी ID"],
    "Raw Response Payload:": ["कच्चा प्रतिक्रिया पेलोड:", "मूळ प्रतिसाद पेलोड:"],
    "Awaiting backend response...": ["बैकएंड प्रतिक्रिया की प्रतीक्षा...", "बॅकएंड प्रतिसादाची प्रतीक्षा..."],

    // ── View 5: Audit & Evidence ─────────────────────────────────────────────
    "Audit & Evidence": ["ऑडिट और साक्ष्य", "लेखापरीक्षण व पुरावे"],
    "Trace environmental observations through ingestion, canonical storage, context resolution, and governance execution to verify complete evidence integrity.": [
      "पूर्ण साक्ष्य अखंडता सत्यापित करने के लिए संग्रहण, कैनोनिकल भंडारण, संदर्भ और शासन निष्पादन के माध्यम से अवलोकनों को ट्रेस करें।",
      "संपूर्ण पुरावा अखंडता तपासण्यासाठी संकलन, कॅनॉनिकल साठवणूक, संदर्भ आणि शासन अंमलबजावणीतून नोंदींचा मागोवा घ्या."
    ],
    "Refresh Trace": ["ट्रेस रीफ्रेश करें", "मागोवा रीफ्रेश करा"],
    "Run Replay": ["रीप्ले चलाएँ", "रीप्ले चालवा"],
    "Review Decision": ["निर्णय समीक्षा", "निर्णय तपासा"],
    "Pipeline Traceability": ["पाइपलाइन ट्रेसबिलिटी", "पाइपलाइन मागोवा"],
    "Intake · Ledger · Context · Gate": ["इनटेक · बही · संदर्भ · गेट", "इनटेक · नोंदवही · संदर्भ · गेट"],
    "Traceable": ["ट्रेस करने योग्य", "मागोवा घेण्यायोग्य"],
    "Dispatch: NONE (Locked)": ["प्रेषण: कोई नहीं (लॉक्ड)", "प्रेषण: काहीही नाही (लॉक)"],
    "Audit Scope:": ["ऑडिट दायरा:", "लेखापरीक्षण व्याप्ती:"],
    "Evidence metrics reflect active observation evaluation. The upstream ledger evaluates observations on demand and does not expose historical query collections.": [
      "साक्ष्य मीट्रिक सक्रिय अवलोकन मूल्यांकन दर्शाते हैं। अपस्ट्रीम बही मांग पर मूल्यांकन करता है और ऐतिहासिक क्वेरी संग्रह उजागर नहीं करता।",
      "पुराव्याची मोजमापे सक्रिय निरीक्षणाचे मूल्यमापन दर्शवतात. अपस्ट्रीम नोंदवही मागणीनुसार मूल्यमापन करते."
    ],
    "Pipeline Trace & Lineage": ["पाइपलाइन ट्रेस और वंशावली", "पाइपलाइन मागोवा व वंशावळ"],
    "Deterministic Replay & Diff": ["नियतात्मक रीप्ले और अंतर", "नियतात्मक रीप्ले व फरक"],
    "Emitted Evidence Pack (v2.2)": ["उत्सर्जित साक्ष्य पैक (v2.2)", "प्रसारित पुरावा पॅक (v2.2)"],
    "Statutory Benchmarks (FSI ISFR 2023)": ["वैधानिक मानक (FSI ISFR 2023)", "वैधानिक मानके (FSI ISFR 2023)"],
    "Stage 1 · Ingestion": ["चरण 1 · संग्रहण", "टप्पा 1 · संकलन"],
    "Controlled": ["नियंत्रित", "नियंत्रित"],
    "Sensor Ingestion Contract": ["सेंसर संग्रहण अनुबंध", "सेन्सर संकलन करार"],
    "Stage 2 · Master Ledger": ["चरण 2 · मास्टर बही", "टप्पा 2 · मुख्य नोंदवही"],
    "Persisted": ["संग्रहीत", "जतन केलेले"],
    "MasterDB Canonical Record": ["MasterDB कैनोनिकल अभिलेख", "MasterDB कॅनॉनिकल नोंद"],
    "Stage 3 · Context": ["चरण 3 · संदर्भ", "टप्पा 3 · संदर्भ"],
    "Abstained": ["स्थगित", "स्थगित"],
    "Context Resolution": ["संदर्भ समाधान", "संदर्भ निश्चिती"],
    "Stage 4 · Execution": ["चरण 4 · निष्पादन", "टप्पा 4 · अंमलबजावणी"],
    "Execution Gate": ["निष्पादन गेट", "अंमलबजावणी गेट"],
    "noop · Dispatch: NONE (Locked)": ["noop · प्रेषण: कोई नहीं (लॉक्ड)", "noop · प्रेषण: काहीही नाही (लॉक)"],
    "Authoritative Evidence Gap Classification": ["प्रामाणिक साक्ष्य अंतराल वर्गीकरण", "अधिकृत पुरावा कमतरता वर्गीकरण"],
    "Rigorous categorization of evidence states supporting fail-closed governance outcomes": [
      "फेल-क्लोज़्ड शासन परिणामों का समर्थन करने वाली साक्ष्य स्थितियों का वर्गीकरण",
      "फेल-क्लोज्ड शासन निकालांचे समर्थन करणाऱ्या पुराव्यांच्या स्थितीचे वर्गीकरण"
    ],
    "Audited Classification": ["ऑडिट वर्गीकरण", "लेखापरीक्षित वर्गीकरण"],
    "Evidence Item": ["साक्ष्य मद", "पुरावा घटक"],
    "Classification": ["वर्गीकरण", "वर्गीकरण"],
    "Observation & Evaluation State": ["अवलोकन एवं मूल्यांकन स्थिति", "निरीक्षण व मूल्यमापन स्थिती"],
    "Governing Authority": ["शासी प्राधिकरण", "नियंत्रक प्राधिकरण"],
    "Raw Sensor Payload Bytes": ["कच्चे सेंसर पेलोड बाइट्स", "मूळ सेन्सर पेलोड बाइट्स"],
    "Source telemetry payload stream": ["स्रोत टेलीमेट्री पेलोड स्ट्रीम", "स्रोत टेलीमेट्री पेलोड प्रवाह"],
    "Not Persisted": ["संग्रहीत नहीं", "जतन केलेले नाही"],
    "Contract Clauses §26 / §49.1": ["अनुबंध खंड §26 / §49.1", "करार कलम §26 / §49.1"],
    "Observation Timestamp": ["अवलोकन समय-चिह्न", "निरीक्षण वेळ नोंद"],
    "Timestamp of environmental event": ["पर्यावरण घटना का समय-चिह्न", "पर्यावरणीय घटनेची वेळ"],
    "Present but Unverified": ["मौजूद किंतु असत्यापित", "उपस्थित परंतु अप्रमाणित"],
    "Group 3 Ingestion Contract v2.2": ["समूह 3 संग्रहण अनुबंध v2.2", "गट 3 संकलन करार v2.2"],
    "Calibration & GNSS Evidence": ["अंशांकन और GNSS साक्ष्य", "कॅलिब्रेशन आणि GNSS पुरावा"],
    "Hardware sensor telemetry verification": ["हार्डवेयर सेंसर टेलीमेट्री सत्यापन", "हार्डवेअर सेन्सर टेलीमेट्री पडताळणी"],
    "Multi-Event Audit Timeline": ["बहु-घटना ऑडिट समयरेखा", "बहु-घटना लेखापरीक्षण वेळरेषा"],
    "Historical multi-record query directory": ["ऐतिहासिक बहु-अभिलेख क्वेरी निर्देशिका", "ऐतिहासिक बहु-नोंद क्वेरी निर्देशिका"],
    "Unavailable Upstream": ["अपस्ट्रीम अनुपलब्ध", "अपस्ट्रीम अनुपलब्ध"],
    "Upstream Ledger Boundary": ["अपस्ट्रीम बही सीमा", "अपस्ट्रीम नोंदवही सीमा"],
    "Compare Assessment Versions (Replay & Diff)": ["मूल्यांकन संस्करण तुलना (रीप्ले एवं अंतर)", "मूल्यमापन आवृत्ती तुलना (रीप्ले व फरक)"],
    "Executes live queries across operational runtimes and mathematically verifies that immutable identity invariants remain unchanged.": [
      "परिचालन रनटाइम में लाइव क्वेरी चलाता है और सत्यापित करता है कि अपरिवर्तनीय पहचान अपरिवर्तित रहे।",
      "कार्यरत रनटाइमवर थेट क्वेरी चालवते आणि अपरिवर्तनीय ओळख घटक बदलले नसल्याची पडताळणी करते."
    ],
    "Run Replay Verification": ["रीप्ले सत्यापन चलाएँ", "रीप्ले पडताळणी चालवा"],
    "Invariant Identity Field": ["अपरिवर्तनीय पहचान क्षेत्र", "अपरिवर्तनीय ओळख क्षेत्र"],
    "Baseline Value": ["आधार मान", "आधारभूत मूल्य"],
    "Replayed Live Value": ["रीप्ले लाइव मान", "रीप्ले थेट मूल्य"],
    "Integrity Check": ["अखंडता जांच", "अखंडता तपासणी"],
    "Deterministic Audit Proof Log:": ["नियतात्मक ऑडिट प्रमाण लॉग:", "नियतात्मक लेखापरीक्षण पुरावा लॉग:"],
    "Awaiting replay trigger...": ["रीप्ले ट्रिगर की प्रतीक्षा...", "रीप्ले सुरू होण्याची प्रतीक्षा..."],
    "Evidence Sources & Pack v2.2": ["साक्ष्य स्रोत एवं पैक v2.2", "पुरावा स्रोत व पॅक v2.2"],
    "Copy Payload": ["पेलोड कॉपी करें", "पेलोड कॉपी करा"],
    "§26 / §49.1 Compliant": ["§26 / §49.1 अनुरूप", "§26 / §49.1 सुसंगत"],
    "Loading evidence pack JSON...": ["साक्ष्य पैक JSON लोड हो रहा है...", "पुरावा पॅक JSON लोड होत आहे..."],
    "Statutory Forest Cover Benchmarks (FSI ISFR 2023)": ["वैधानिक वन आच्छादन मानक (FSI ISFR 2023)", "वैधानिक वन आच्छादन मानके (FSI ISFR 2023)"],
    "Authoritative state-level forest cover and canopy density baseline reconciled from MasterDB statutory ledger.": [
      "MasterDB वैधानिक बही से समन्वित राज्य-स्तरीय वन आच्छादन आधाररेखा।",
      "MasterDB वैधानिक नोंदवहीतून समन्वयित राज्यस्तरीय वन आच्छादन आणि घनता आधाररेखा."
    ],
    "Query MasterDB": ["MasterDB क्वेरी करें", "MasterDB तपासा"],
    "Querying...": ["क्वेरी जारी...", "तपासत आहे..."],

    // ── View 7: Forest Dweller Items ─────────────────────────────────────────
    "🐆 Adult Leopard (Panthera pardus)": ["🐆 वयस्क तेंदुआ (Panthera pardus)", "🐆 प्रौढ बिबट्या (Panthera pardus)"],
    "Spotted moving towards Eastern Mangrove creek buffer. Verified by Camera Trap CT-04. Forest Guard patrol team alerted.": [
      "पूर्वी मैंग्रोव क्रीक बफ़र की ओर जाते देखा गया। कैमरा ट्रैप CT-04 द्वारा सत्यापित। वन रक्षक गश्ती दल सतर्क।",
      "पूर्व खारफुटी खाडी बफर क्षेत्राकडे जाताना आढळला. कॅमेरा ट्रॅप CT-04 द्वारे पुष्ट. वनरक्षक गस्ती पथक सतर्क."
    ],
    "🐗 Wild Boar Sounder (6 individuals)": ["🐗 जंगली सूअरों का झुंड (6 सदस्य)", "🐗 रानडुकरांचा कळप (6 प्राणी)"],
    "Foraging near southern agricultural perimeter fence plot 14. Caution advised for night farming and crop fields.": [
      "दक्षिणी कृषि बाड़ प्लॉट 14 के पास विचरण। रात्रि खेती और फसल क्षेत्रों में सावधानी की सलाह।",
      "दक्षिण शेती कुंपण प्लॉट 14 जवळ वावर. रात्रीच्या शेती व पिकांच्या परिसरात सावधगिरीचा सल्ला."
    ],
    "🐻 Sloth Bear Trace (Melursus ursinus)": ["🐻 स्लॉथ भालू के निशान (Melursus ursinus)", "🐻 अस्वलाचा मागोवा (Melursus ursinus)"],
    "Pugmarks and claw marks verified on Mahua trees along upper ridge trail. Patrol team actively monitoring corridor.": [
      "ऊपरी कटक मार्ग पर महुआ पेड़ों पर पंजों के निशान मिले। गश्ती दल सक्रिय निगरानी कर रहा है।",
      "वरच्या डोंगरवाटेवरील मोह वृक्षावर पायांचे व नखांचे ठसे आढळले. गस्ती पथक देखरेख ठेवत आहे."
    ],
    "🐘 Elephant Herd Corridor Movement": ["🐘 हाथियों के झुंड का गलियारा संचलन", "🐘 हत्तींच्या कळपाची हालचाल"],
    "Sub-adult herd moving through northern forest boundary corridor. Forest acoustic repellers active along buffer.": [
      "उत्तरी वन सीमा गलियारे से झुंड गुजर रहा है। बफ़र पर ध्वनि निवारक सक्रिय हैं।",
      "उत्तर वनसीमा कॉरिडॉरमधून कळप मार्गक्रमण करत आहे. बफर क्षेत्रात ध्वनी प्रतिबंधक यंत्रणा सक्रिय."
    ],
    "Maharashtra Bamboo Cultivation Mission": ["महाराष्ट्र बांस खेती मिशन", "महाराष्ट्र बांबू लागवड अभियान"],
    "Dept. of Forest & Climate Change · CFR Entitlement": ["वन एवं जलवायु परिवर्तन विभाग · CFR अधिकार", "वन व हवामान बदल विभाग · CFR हक्क"],
    "80% seedling subsidy for tissue-culture bamboo with guaranteed minimum support price buyback.": [
      "न्यूनतम समर्थन मूल्य खरीद गारंटी के साथ टिश्यू-कल्चर बांस पौधों पर 80% सब्सिडी।",
      "हमीभाव खरेदीसह टिश्यू-कल्चर बांबू रोपांवर 80% अनुदान."
    ],
    "NTFP Minor Forest Produce Collection Window": ["लघु वनोपज (NTFP) संग्रहण अवधि", "गौण वनोपज (NTFP) संकलन कालावधी"],
    "Tribal Development & Van Dhan Kendra": ["जनजातीय विकास एवं वन धन केंद्र", "आदिवासी विकास व वन धन केंद्र"],
    "Mahua, Wild Honey & Hirda collection permits active. Direct payment at Forest Depot @ ₹48/kg.": [
      "महुआ, जंगली शहद और हर्रा संग्रहण परमिट सक्रिय। वन डिपो पर ₹48/किलो सीधा भुगतान।",
      "मोह, रानमध व हिरडा संकलन परवाने सक्रिय. वन डेपोवर ₹48/किलो थेट मोबदला."
    ],
    "Medicinal Plants Canopy Co-Farming Grant": ["औषधीय पौधे सह-खेती अनुदान", "औषधी वनस्पती सह-शेती अनुदान"],
    "State Medicinal Plants Board (SMPB)": ["राज्य औषधीय पादप बोर्ड (SMPB)", "राज्य औषधी वनस्पती मंडळ (SMPB)"],
    "₹25,000/hectare direct grant for intercropping Ashwagandha & Shatavari under forest canopy.": [
      "वन छत्र के नीचे अश्वगंधा एवं शतावरी की अंतरफसल हेतु ₹25,000/हेक्टेयर सीधा अनुदान।",
      "वन आच्छादनाखाली अश्वगंधा व शतावरी आंतरपिकासाठी ₹25,000/हेक्टर थेट अनुदान."
    ],
    "Solar Agricultural Fencing Grant (Crop Protection)": ["सौर कृषि बाड़ अनुदान (फसल सुरक्षा)", "सौर कृषी कुंपण अनुदान (पीक संरक्षण)"],
    "Dr. Shyama Prasad Mukherjee Scheme": ["डॉ. श्यामा प्रसाद मुखर्जी योजना", "डॉ. श्यामा प्रसाद मुखर्जी योजना"],
    "90% state grant for community solar power energizers to prevent crop depredation by boars and herbivores.": [
      "जंगली जानवरों से फसल बचाने हेतु सामुदायिक सौर बाड़ ऊर्जा इकाइयों पर 90% राज्य अनुदान।",
      "वन्य प्राण्यांपासून पिकांचे संरक्षण करण्यासाठी सामुदायिक सौर कुंपण संचांवर 90% राज्य अनुदान."
    ],
    "Sightings": ["दृष्टियाँ", "दृष्टीक्षेपात"],
    "QRT Active": ["QRT सक्रिय", "QRT सक्रिय"],
    "Schemes Open": ["योजनाएँ खुली", "योजना सुरू"],
    "Patrol Coverage": ["गश्ती कवरेज", "गस्त व्याप्ती"],

    // ── Modals (Login, Observation Intake, Details, Zone Info, Incident) ─────
    "● Online Mode · Submissions persist directly to MasterDB": [
      "● ऑनलाइन मोड · प्रविष्टियाँ सीधे MasterDB में सहेजी जाती हैं",
      "● ऑनलाइन मोड · नोंदी थेट MasterDB मध्ये जतन होतात"
    ],
    "● Offline Mode · Submissions will be stored in local device queue": [
      "● ऑफ़लाइन मोड · प्रविष्टियाँ स्थानीय डिवाइस कतार में सहेजी जाएँगी",
      "● ऑफलाइन मोड · नोंदी स्थानिक डिव्हाइस रांगेत जतन होतील"
    ],
    "Thane Creek (TC-Z03) - Mangrove Reserve": ["ठाणे क्रीक (TC-Z03) - मैंग्रोव रिजर्व", "ठाणे खाडी (TC-Z03) - खारफुटी राखीव क्षेत्र"],
    "Sanjay Gandhi NP (SGNP-Z01) - High Canopy": ["संजय गांधी राष्ट्रीय उद्यान (SGNP-Z01) - सघन आच्छादन", "संजय गांधी राष्ट्रीय उद्यान (SGNP-Z01) - दाट आच्छादन"],
    "Tadoba-Andhari (TAD-Z04) - Wildlife Buffer": ["ताडोबा-अंधारी (TAD-Z04) - वन्यजीव बफ़र", "ताडोबा-अंधारी (TAD-Z04) - वन्यजीव बफर"],
    "Navegaon-Nagzira (NAV-Z02) - Wildlife Corridor": ["नवेगाँव-नागझिरा (NAV-Z02) - वन्यजीव गलियारा", "नवेगाव-नागझिरा (NAV-Z02) - वन्यजीव कॉरिडॉर"],
    "Chandoli (CHAN-Z05) - Western Ghats": ["चंदोली (CHAN-Z05) - पश्चिमी घाट", "चांदोली (CHAN-Z05) - पश्चिम घाट"],
    "Koyna (KOY-Z06) - Catchment Zone": ["कोयना (KOY-Z06) - जलग्रहण क्षेत्र", "कोयना (KOY-Z06) - पाणलोट क्षेत्र"],
    "Canopy Height (canopy_height)": ["कैनोपी ऊँचाई (canopy_height)", "वृक्ष आच्छादन उंची (canopy_height)"],
    "Precipitation (precipitation)": ["वर्षा (precipitation)", "पर्जन्यमान (precipitation)"],
    "Surface Temperature (surface_temp)": ["सतह तापमान (surface_temp)", "पृष्ठभाग तापमान (surface_temp)"],
    "Vegetation Index (NDVI)": ["वनस्पति सूचकांक (NDVI)", "वनस्पती निर्देशांक (NDVI)"],
    "Observations are ingested into MasterDB with calibration state": [
      "अवलोकन MasterDB में इस अंशांकन स्थिति के साथ संग्रहीत किए जाते हैं:",
      "निरीक्षणे MasterDB मध्ये या कॅलिब्रेशन स्थितीसह जतन केली जातात:"
    ],
    "unless calibrated laboratory certification is attached. The SANSKAR governance gate pauses automated dispatch (": [
      "जब तक प्रयोगशाला अंशांकन प्रमाणपत्र संलग्न न हो। SANSKAR शासन गेट स्वचालित प्रेषण को रोकता है (",
      "जोपर्यंत प्रमाणित प्रयोगशाळा कॅलिब्रेशन प्रमाणपत्र जोडले जात नाही. SANSKAR शासन गेट स्वयंचलित कार्यवाही थांबवते ("
    ],
    ") on unverified calibration.": [
      ") असत्यापित अंशांकन पर।",
      ") अप्रमाणित कॅलिब्रेशनवर."
    ],
    "Sample Payload Notice:": ["नमूना पेलोड सूचना:", "नमुना पेलोड सूचना:"],
    "Preloaded payloads are example test fixtures for contract verification. They are clearly identified as sample fixtures and cannot be confused with live production records.": [
      "पहले से भरे पेलोड अनुबंध सत्यापन के लिए उदाहरण परीक्षण डेटा हैं। इन्हें लाइव उत्पादन अभिलेखों के साथ भ्रमित नहीं किया जा सकता।",
      "आधीपासून भरलेले पेलोड करार पडताळणीसाठी चाचणी नमुने आहेत. ते थेट उत्पादन नोंदींसोबत गोंधळले जाणार नाहीत."
    ],
    "Authoritative MasterDB Ingestion Gateway (POST /observations)": [
      "प्रामाणिक MasterDB संग्रहण गेटवे (POST /observations)",
      "अधिकृत MasterDB संकलन गेटवे (POST /observations)"
    ],
    "Or enter photo / artifact URI (e.g. TC-Z03-F02/sensor/photo_01.jpg)": [
      "या फ़ोटो / साक्ष्य URI दर्ज करें (उदा. TC-Z03-F02/sensor/photo_01.jpg)",
      "किंवा फोटो / पुरावा URI प्रविष्ट करा (उदा. TC-Z03-F02/sensor/photo_01.jpg)"
    ],
    "m, mm, degC": ["m, mm, degC", "मी, मिमी, degC"],
    "e.g. 8.4": ["उदा. 8.4", "उदा. 8.4"],
    "Device Geolocation API not supported by browser.": [
      "ब्राउज़र द्वारा डिवाइस जियोलोकेशन API समर्थित नहीं है।",
      "ब्राउझरद्वारे डिव्हाइस जिओलोकेशन API समर्थित नाही."
    ],
    "Acquiring GNSS coordinates from device...": [
      "डिवाइस से GNSS निर्देशांक प्राप्त किए जा रहे हैं...",
      "डिव्हाइसवरून GNSS निर्देशांक मिळवत आहे..."
    ],
    "Record Availability": ["अभिलेख उपलब्धता", "नोंद उपलब्धता"],
    "Regional Surveillance Zone": ["क्षेत्रीय निगरानी क्षेत्र", "प्रादेशिक देखरेख क्षेत्र"],
    "No telemetry observations are currently recorded for this region. Under VANA strict fail-closed governance, unpersisted observations are never simulated.": [
      "इस क्षेत्र के लिए वर्तमान में कोई टेलीमेट्री अवलोकन दर्ज नहीं है। VANA के सख्त फेल-क्लोज़्ड शासन के तहत, असंग्रहीत अवलोकन कभी अनुकरण नहीं किए जाते।",
      "या विभागासाठी सध्या कोणतीही टेलीमेट्री नोंद उपलब्ध नाही. VANA च्या काटेकोर फेल-क्लोज्ड नियमांनुसार, जतन न केलेली निरीक्षणे कधीही बनावट तयार केली जात नाहीत."
    ],
    "🐾 Dangerous Animal Sighting (Leopard, Bear, Boar)": [
      "🐾 खतरनाक वन्यजीव दर्शन (तेंदुआ, भालू, जंगली सूअर)",
      "🐾 धोकादायक वन्यप्राणी दर्शन (बिबट्या, अस्वल, रानडुक्कर)"
    ],
    "🔥 Forest Fire / Smoke Observation": ["🔥 वनाग्नि / धुआँ अवलोकन", "🔥 वणवा / धूर निरीक्षण"],
    "🪓 Illegal Tree Felling / Encroachment": ["🪓 अवैध वृक्ष कटाई / अतिक्रमण", "🪓 बेकायदेशीर वृक्षतोड / अतिक्रमण"],
    "🩹 Injured or Trapped Wildlife": ["🩹 घायल या फँसा वन्यजीव", "🩹 जखमी किंवा अडकलेला वन्यप्राणी"],
    "🌾 Crop / Livestock Damage Incident": ["🌾 फसल / पशुधन क्षति घटना", "🌾 पीक / पशुधन नुकसान घटना"],
    "Thane Creek Buffer - Zone 1": ["ठाणे क्रीक बफ़र - क्षेत्र 1", "ठाणे खाडी बफर - क्षेत्र 1"],
    "Sanjay Gandhi NP Perimeter": ["संजय गांधी राष्ट्रीय उद्यान परिधि", "संजय गांधी राष्ट्रीय उद्यान परिघ"],
    "Tansa Watershed Sector 4": ["तानसा जलग्रहण सेक्टर 4", "तानसा पाणलोट विभाग 4"],
    "Bhimashankar Wildlife Corridor": ["भीमाशंकर वन्यजीव गलियारा", "भीमाशंकर वन्यजीव कॉरिडॉर"],
    "Bhimashankar Corridor": ["भीमाशंकर गलियारा", "भीमाशंकर कॉरिडॉर"],
    "Karnala Bird Sanctuary East": ["कर्नाला पक्षी अभयारण्य पूर्व", "कर्नाळा पक्षी अभयारण्य पूर्व"],
    "High (Immediate Danger / Live Animal)": ["उच्च (तत्काल खतरा / जीवित वन्यजीव)", "उच्च (तात्काळ धोका / वन्यप्राणी)"],
    "Medium (Fresh Tracks / Sighting)": ["मध्यम (ताज़ा पगमार्क / दर्शन)", "मध्यम (ताज्या पाऊलखुणा / दर्शन)"],
    "Low (Information / Historical)": ["निम्न (सूचना / ऐतिहासिक)", "कमी (माहिती / जुनी नोंद)"],
    "HIGH": ["उच्च", "उच्च"],
    "MEDIUM": ["मध्यम", "मध्यम"],
    "LOW": ["निम्न", "कमी"],
    "DISPATCHED": ["प्रेषित", "पाठवले"],
    "ACKNOWLEDGED": ["स्वीकृत", "स्वीकारले"],
    "PATROL_NOTIFIED": ["गश्ती दल सूचित", "गस्ती पथकास कळवले"],
    "RESOLVED": ["निस्तारित", "निराकरण झाले"],
    "RESCUED": ["बचाया गया", "सुटका केली"],
    "Dangerous Animal (Leopard)": ["खतरनाक वन्यजीव (तेंदुआ)", "धोकादायक प्राणी (बिबट्या)"],
    "Wild Boar Sighting": ["जंगली सूअर दर्शन", "रानडुक्कर दर्शन"],
    "Sloth Bear Activity": ["स्लॉथ भालू गतिविधि", "अस्वल हालचाल"],
    "Smoke Observation": ["धुआँ अवलोकन", "धूर निरीक्षण"],
    "Injured Wildlife (Chital)": ["घायल वन्यजीव (चीतल)", "जखमी वन्यप्राणी (चितळ)"],
    "Culvert #4 near North Buffer:": ["उत्तरी बफ़र के पास पुलिया #4:", "उत्तर बफरजवळील मोरी #4:"],
    "Adult leopard movement detected by CT-04. Visual confirmed at 13:10 IST. Forest Guard alert active.": [
      "CT-04 द्वारा वयस्क तेंदुए की हलचल दर्ज। 13:10 IST पर दृश्य पुष्ट। वन रक्षक अलर्ट सक्रिय।",
      "CT-04 द्वारे प्रौढ बिबट्याचा वावर नोंदवला. 13:10 IST ला दृश्य पुष्ट. वनरक्षक सतर्कता सक्रिय."
    ],
    "Perimeter fence plot 14:": ["परिधि बाड़ प्लॉट 14:", "परिघ कुंपण प्लॉट 14:"],
    "Sounder of 6 boars foraging near crop boundary. Night patrol requested.": [
      "फसल सीमा के पास 6 जंगली सूअरों का झुंड। रात्रि गश्त का अनुरोध किया गया।",
      "पिकांच्या सीमेजवळ 6 रानडुकरांचा कळप. रात्रीच्या गस्तीची विनंती केली आहे."
    ],
    "Upper Ridge trail Mahua groves:": ["ऊपरी कटक मार्ग महुआ कुंज:", "वरच्या डोंगरवाटेवरील मोह वनराई:"],
    "Claw markings on trunk, fresh pugmarks identified by community patrol.": [
      "तने पर पंजों के निशान, सामुदायिक गश्ती दल द्वारा ताज़ा पगमार्क पहचाने गए।",
      "खोडावर नखांचे ओरखडे, सामुदायिक गस्ती पथकाने ताज्या पाऊलखुणा ओळखल्या."
    ],
    "Boundary Pillar BP-18:": ["सीमा स्तंभ BP-18:", "सीमा स्तंभ BP-18:"],
    "Faint smoke plume noticed near dry teak patch. Range QRT dispatched for inspection.": [
      "सूखे सागौन क्षेत्र के पास हल्का धुआँ देखा गया। निरीक्षण के लिए रेंज QRT भेजी गई।",
      "सुकलेल्या सागवान परिसराजवळ धूर दिसला. तपासणीसाठी रेंज QRT पाठवली आहे."
    ],
    "Stream Crossing #3:": ["जलधारा पार #3:", "ओढा क्रॉसिंग #3:"],
    "Young Chital fawn with wire snare abrasion. Wildlife veterinary team attended.": [
      "तार के फंदे से घायल चीतल शावक। वन्यजीव पशु चिकित्सा दल ने उपचार किया।",
      "तारेच्या फासात अडकलेले जखमी चितळाचे पिल्लू. वन्यजीव पशुवैद्यकीय पथकाने उपचार केले."
    ],
    "Sign in to VANA": ["VANA में साइन इन करें", "VANA मध्ये साइन इन करा"],
    "Environmental Governance & Execution Authorization": ["पर्यावरण शासन एवं निष्पादन प्राधिकरण", "पर्यावरण शासन व अंमलबजावणी प्राधिकरण"],
    "Email Address": ["ईमेल पता", "ईमेल पत्ता"],
    "Password": ["पासवर्ड", "पासवर्ड"],
    "Enter authorized email": ["अधिकृत ईमेल दर्ज करें", "अधिकृत ईमेल प्रविष्ट करा"],
    "Enter password": ["पासवर्ड दर्ज करें", "पासवर्ड प्रविष्ट करा"],
    "Environmental Observation Intake": ["पर्यावरण अवलोकन प्रविष्टि", "पर्यावरणीय निरीक्षण नोंदणी"],
    "Group 3 Ingestion Contract v2.2 · MasterDB Canonical Ledger Persistence": [
      "समूह 3 संग्रहण अनुबंध v2.2 · MasterDB कैनोनिकल बही संग्रहण",
      "गट 3 संकलन करार v2.2 · MasterDB कॅनॉनिकल नोंदवही जतन"
    ],
    "Field Capture Form": ["फ़ील्ड कैप्चर फ़ॉर्म", "फील्ड कॅप्चर फॉर्म"],
    "Advanced JSON Payload (v2.2)": ["उन्नत JSON पेलोड (v2.2)", "प्रगत JSON पेलोड (v2.2)"],
    "Observation Parameter": ["अवलोकन पैरामीटर", "निरीक्षण घटक"],
    "Measured Value": ["मापा गया मान", "मोजलेले मूल्य"],
    "Measurement Unit": ["मापन इकाई", "मापन एकक"],
    "Spatial Location & GNSS": ["स्थानिक स्थान एवं GNSS", "भौगोलिक ठिकाण व GNSS"],
    "Use Device GPS": ["डिवाइस GPS उपयोग करें", "डिव्हाइस GPS वापरा"],
    "Latitude (°N)": ["अक्षांश (°N)", "अक्षांश (°N)"],
    "Longitude (°E)": ["देशांतर (°E)", "रेखांश (°E)"],
    "Timestamp (UTC)": ["समय-चिह्न (UTC)", "वेळ नोंद (UTC)"],
    "Set Now": ["अभी सेट करें", "आता सेट करा"],
    "Sensor Device ID": ["सेंसर डिवाइस ID", "सेन्सर डिव्हाइस ID"],
    "Field Observation Evidence / Photo": ["फ़ील्ड अवलोकन साक्ष्य / फ़ोटो", "क्षेत्रीय निरीक्षण पुरावा / फोटो"],
    "Fail-Closed Doctrine:": ["फेल-क्लोज़्ड सिद्धांत:", "फेल-क्लोज्ड तत्त्व:"],
    "Load Sample Payload:": ["नमूना पेलोड लोड करें:", "नमुना पेलोड लोड करा:"],
    "Canopy Survey (Valid v2.2)": ["कैनोपी सर्वेक्षण (मान्य v2.2)", "कैनोपी सर्वेक्षण (वैध v2.2)"],
    "Precipitation (Valid v2.2)": ["वर्षा (मान्य v2.2)", "पर्जन्यमान (वैध v2.2)"],
    "Missing Location (Test Rejection)": ["अनुपस्थित स्थान (अस्वीकृति परीक्षण)", "स्थान गहाळ (नकार चाचणी)"],
    "Observation Payload JSON": ["अवलोकन पेलोड JSON", "निरीक्षण पेलोड JSON"],
    "Idempotency-Key (Header)": ["आइडेम्पोटेंसी-कुंजी (हेडर)", "आयडेम्पोटन्सी-की (हेडर)"],
    "Generate New Key": ["नई कुंजी बनाएँ", "नवीन की तयार करा"],
    "Submit to MasterDB": ["MasterDB में सबमिट करें", "MasterDB मध्ये सबमिट करा"],
    "Observation Details": ["अवलोकन विवरण", "निरीक्षण तपशील"],
    "Authoritative environmental reading retrieved from Group 1 MasterDB": [
      "समूह 1 MasterDB से प्राप्त प्रामाणिक पर्यावरण रीडिंग",
      "गट 1 MasterDB मधून मिळालेली अधिकृत पर्यावरणीय नोंद"
    ],
    "Group 1 MasterDB · Authoritative Telemetry": ["समूह 1 MasterDB · प्रामाणिक टेलीमेट्री", "गट 1 MasterDB · अधिकृत टेलीमेट्री"],
    "Set as Active Observation": ["सक्रिय अवलोकन के रूप में सेट करें", "सक्रिय निरीक्षण म्हणून सेट करा"],
    "Currently Active in Dashboard": ["वर्तमान में डैशबोर्ड में सक्रिय", "सध्या डॅशबोर्डवर सक्रिय"],
    "Location Information": ["स्थान जानकारी", "ठिकाणाची माहिती"],
    "Monitored regional surveillance zone": ["निगरानी किया गया क्षेत्रीय क्षेत्र", "निरीक्षण केलेले प्रादेशिक क्षेत्र"],
    "Focus on Map": ["मानचित्र पर फ़ोकस करें", "नकाशावर केंद्रित करा"],

    // ── Dynamic app.js Details/Audit/Replay strings ──────────────────────────
    "Observation Location": ["अवलोकन स्थान", "निरीक्षण ठिकाण"],
    "Observed Reading": ["दर्ज रीडिंग", "नोंदवलेले मोजमाप"],
    "Coordinates": ["निर्देशांक", "निर्देशांक"],
    "Device ID": ["डिवाइस ID", "डिव्हाइस ID"],
    "Source Identity": ["स्रोत पहचान", "स्रोत ओळख"],
    "Capture Method": ["संग्रहण विधि", "संकलन पद्धत"],
    "Raw Artifact": ["कच्चा साक्ष्य", "मूळ पुरावा"],
    "Expand Technical Details (IDs & Ingestion Metadata)": ["तकनीकी विवरण विस्तारित करें (ID और मेटाडेटा)", "तांत्रिक तपशील पहा (ID व मेटाडेटा)"],
    "Observation note:": ["अवलोकन नोट:", "निरीक्षण नोंद:"],
    "Stage 1 of 4 : Sensor Ingestion": ["चरण 1 / 4 : सेंसर संग्रहण", "टप्पा 1 / 4 : सेन्सर संकलन"],
    "Stage 2 of 4 : Master Ledger": ["चरण 2 / 4 : मास्टर बही", "टप्पा 2 / 4 : मुख्य नोंदवही"],
    "Stage 3 of 4 : Scientific Context": ["चरण 3 / 4 : वैज्ञानिक संदर्भ", "टप्पा 3 / 4 : वैज्ञानिक संदर्भ"],
    "Stage 4 of 4 : Execution Gate": ["चरण 4 / 4 : निष्पादन गेट", "टप्पा 4 / 4 : अंमलबजावणी गेट"],
    "Stage 1 Details": ["चरण 1 विवरण", "टप्पा 1 तपशील"],
    "Stage 2 Details": ["चरण 2 विवरण", "टप्पा 2 तपशील"],
    "Stage 3 Details": ["चरण 3 विवरण", "टप्पा 3 तपशील"],
    "Stage 4 Details": ["चरण 4 विवरण", "टप्पा 4 तपशील"],
    "Emitter Subsystem & Device": ["उत्सर्जक उपप्रणाली एवं डिवाइस", "उत्सर्जक उपप्रणाली व डिव्हाइस"],
    "Raw Artifact Reference & Persistence": ["कच्चा साक्ष्य संदर्भ एवं संग्रहण", "मूळ पुरावा संदर्भ व जतन"],
    "Canonical Storage Reference": ["कैनोनिकल भंडारण संदर्भ", "कॅनॉनिकल साठवणूक संदर्भ"],
    "SHA-256 Checksum": ["SHA-256 चेकसम", "SHA-256 चेकसम"],
    "Ledger Verification Status": ["बही सत्यापन स्थिति", "नोंदवही पडताळणी स्थिती"],
    "Context Verification State": ["संदर्भ सत्यापन स्थिति", "संदर्भ पडताळणी स्थिती"],
    "Context Assessment Ruling": ["संदर्भ मूल्यांकन निर्णय", "संदर्भ मूल्यमापन निर्णय"],
    "Context Assessment Finding": ["संदर्भ मूल्यांकन निष्कर्ष", "संदर्भ मूल्यमापन निष्कर्ष"],
    "Context Assessment Message": ["संदर्भ मूल्यांकन संदेश", "संदर्भ मूल्यमापन संदेश"],
    "Governance Allowed": ["शासन अनुमति", "शासन परवानगी"],
    "Mandatory Abstention": ["अनिवार्य स्थगन", "अनिवार्य स्थगन"],
    "Dispatch State": ["प्रेषण स्थिति", "प्रेषण स्थिती"],
    "Dispatch Event ID": ["प्रेषण घटना ID", "प्रेषण घटना ID"],
    "Data Availability": ["डेटा उपलब्धता", "डेटा उपलब्धता"],
    "Monitored Region": ["निगरानी क्षेत्र", "निरीक्षण क्षेत्र"],
    "Next step:": ["अगला चरण:", "पुढील टप्पा:"],
    "Source & Attribution": ["स्रोत एवं श्रेय", "स्रोत व श्रेय"],
    "Provenance Classification": ["स्रोत वर्गीकरण", "उगम वर्गीकरण"],
    "Provenance Reason": ["स्रोत कारण", "उगम कारण"],
    "Hardware Verification State": ["हार्डवेयर सत्यापन स्थिति", "हार्डवेअर पडताळणी स्थिती"],
    "Resolution Outcome": ["समाधान परिणाम", "निराकरण निकाल"],
    "Review Assessment": ["मूल्यांकन समीक्षा", "मूल्यमापन तपासा"],
    "Review in Decisions": ["निर्णय अनुभाग में देखें", "निर्णय विभागात पहा"],
    "View in Environmental Monitoring": ["पर्यावरण निगरानी में देखें", "पर्यावरणीय निरीक्षणात पहा"],
    "Report Community Incident": ["सामुदायिक घटना दर्ज करें", "सामुदायिक घटना नोंदवा"],
    "No Data": ["कोई डेटा नहीं", "डेटा नाही"],
    "No Telemetry": ["कोई टेलीमेट्री नहीं", "टेलीमेट्री नाही"],
    "COPIED!": ["कॉपी हो गया!", "कॉपी झाले!"],
    "Zero unauthorized operational actions taken.": ["कोई अनधिकृत परिचालन कार्रवाई नहीं की गई।", "कोणतीही अनधिकृत कार्यवाही केलेली नाही."],
    "Zero execution side-effects created.": ["कोई निष्पादन दुष्प्रभाव उत्पन्न नहीं हुआ।", "कोणताही अंमलबजावणी दुष्परिणाम झालेला नाही."],
    "Total Forest Cover (Statewide)": ["कुल वन आच्छादन (राज्यव्यापी)", "एकूण वन आच्छादन (राज्यव्यापी)"],
    "Mangrove Canopy Area": ["मैंग्रोव आच्छादन क्षेत्र", "खारफुटी आच्छादन क्षेत्र"],
    "Moderately Dense (40-70%)": ["मध्यम घना (40-70%)", "मध्यम दाट (40-70%)"],
    "Open Forest (10-40%)": ["खुला वन (10-40%)", "विरल वन (10-40%)"],
    "Outside Recorded Forest Area": ["अभिलिखित वन क्षेत्र के बाहर", "नोंदणीकृत वन क्षेत्राबाहेर"],
    "Inside Recorded Forest Area (RFA)": ["अभिलिखित वन क्षेत्र (RFA) के भीतर", "नोंदणीकृत वन क्षेत्रात (RFA)"],
    "Inside RFA · Closed canopy": ["RFA के भीतर · घना आच्छादन", "RFA मध्ये · दाट आच्छादन"],
    "Inside RFA · Medium canopy": ["RFA के भीतर · मध्यम आच्छादन", "RFA मध्ये · मध्यम आच्छादन"],
    "Inside RFA · Porous / edge canopy": ["RFA के भीतर · विरल आच्छादन", "RFA मध्ये · विरळ आच्छादन"],

    // ── Spatial Panel & Map Details ──────────────────────────────────────────
    "Precipitation Reading": ["वर्षा रीडिंग", "पर्जन्यमान नोंद"],
    "Linked Observation": ["संबद्ध अवलोकन", "संलग्न निरीक्षण"],
    "Open-Meteo Cloud API (CC-BY 4.0)": ["Open-Meteo क्लाउड API (CC-BY 4.0)", "Open-Meteo क्लाउड API (CC-BY 4.0)"],
    "Continuous Edge Telemetry · Zero Fabrication": ["निरंतर एज टेलीमेट्री · शून्य निर्माण", "निरंतर एज टेलीमेट्री · शून्य बनावट"],
    "Authoritative observation retrievable from Group 1 MasterDB via canonical lookup. Provenance declared as Controlled Synthetic benchmark telemetry. Zero field claims are asserted.": [
      "कैनोनिकल लुकअप द्वारा समूह 1 MasterDB से प्रामाणिक अवलोकन प्राप्त। स्रोत नियंत्रित सिंथेटिक मानक टेलीमेट्री के रूप में घोषित।",
      "कॅनॉनिकल लुकअपद्वारे गट 1 MasterDB मधून अधिकृत निरीक्षण उपलब्ध. स्रोत नियंत्रित सिंथेटिक मानक टेलीमेट्री म्हणून घोषित."
    ],
    "Zero-fabrication validation check": ["शून्य-निर्माण सत्यापन जांच", "शून्य-बनावट पडताळणी तपासणी"],
    "Unpersisted surveillance zones strictly blocked from synthetic estimation": [
      "असंग्रहीत निगरानी क्षेत्रों के लिए सिंथेटिक अनुमान सख्ती से प्रतिबंधित",
      "जतन न केलेल्या देखरेख क्षेत्रांसाठी बनावट अंदाजांवर काटेकोर बंदी"
    ],
    "Cryptographic state validated": ["क्रिप्टोग्राफिक स्थिति सत्यापित", "क्रिप्टोग्राफिक स्थिती प्रमाणित"],
    "SHA-256 seal integrity confirmed across active lineage ledger": [
      "सक्रिय वंशावली बही में SHA-256 सील अखंडता पुष्ट",
      "सक्रिय वंशावळ नोंदवहीत SHA-256 सील अखंडता पुष्ट"
    ],

    // ── Decisions & Governance Paragraphs & Role Actions ─────────────────────
    "No observations currently retrieved in MasterDB ledger. Use Sensor Intake to submit an observation.": [
      "MasterDB बही में वर्तमान में कोई अवलोकन प्राप्त नहीं हुआ है। अवलोकन दर्ज करने के लिए सेंसर इनटेक का उपयोग करें।",
      "MasterDB नोंदवहीत सध्या कोणतेही निरीक्षण नाही. निरीक्षण नोंदवण्यासाठी सेन्सर नोंदणी वापरा."
    ],
    "Authoritative evidence threshold not met (Context not verified). Failing closed to ABSTAIN.": [
      "प्रामाणिक साक्ष्य मानदंड पूरा नहीं हुआ (संदर्भ सत्यापित नहीं)। फेल-क्लोज़्ड नियम के तहत ABSTAIN लागू।",
      "अधिकृत पुरावा निकष पूर्ण झालेला नाही (संदर्भ प्रमाणित नाही). फेल-क्लोज्ड नियमानुसार ABSTAIN लागू."
    ],
    "A governance decision never proves or implies physical dispatch. Because context and edge hardware verification criteria were not established, the execution gate held operational dispatch to": [
      "शासन निर्णय कभी भौतिक प्रेषण को सिद्ध नहीं करता। चूंकि संदर्भ और एज हार्डवेयर सत्यापन पूरा नहीं हुआ, इसलिए निष्पादन गेट ने कार्रवाई को इस पर रोका:",
      "शासन निर्णय कधीही प्रत्यक्ष कार्यवाही सिद्ध करत नाही. संदर्भ आणि एज हार्डवेअर पडताळणी पूर्ण नसल्यामुळे अंमलबजावणी गेटने कार्यवाही यावर मर्यादित ठेवली:"
    ],
    ". Zero execution side-effects were created.": [
      "। शून्य निष्पादन दुष्प्रभाव उत्पन्न हुए।",
      ". कोणतेही अंमलबजावणी दुष्परिणाम झालेले नाहीत."
    ],
    "Raw sensor payload bytes were not persisted at capture time (acknowledged contract gap per §26 / §49.1). Additionally, calibration and GNSS evidence are unverified because the observation originates from an external cloud API rather than verified edge hardware.": [
      "संग्रहण के समय कच्चे सेंसर पेलोड बाइट्स सहेजे नहीं गए (§26 / §49.1 के तहत स्वीकृत अंतराल)। इसके अलावा, अंशांकन और GNSS साक्ष्य असत्यापित हैं क्योंकि डेटा सत्यापित एज हार्डवेयर के बजाय बाहरी क्लाउड API से आया है।",
      "संकलनाच्या वेळी मूळ सेन्सर पेलोड बाइट्स जतन केले गेले नाहीत (§26 / §49.1 अंतर्गत घोषित त्रुटी). तसेच, ही नोंद प्रमाणित एज हार्डवेअरऐवजी बाह्य क्लाउड API मधून आल्यामुळे कॅलिब्रेशन व GNSS पुरावा अप्रमाणित आहे."
    ],
    "VANA governance policies mandate verified evidence before automated dispatch. To prevent unverified external or uncalibrated readings from authorizing operational actions, the system fails closed to ABSTAIN (action paused).": [
      "VANA शासन नीतियाँ स्वचालित प्रेषण से पहले सत्यापित साक्ष्य अनिवार्य करती हैं। असत्यापित या बिना अंशांकित रीडिंग से अनचाही कार्रवाई रोकने हेतु प्रणाली ABSTAIN (कार्रवाई स्थगित) लागू करती है।",
      "VANA शासन धोरणांनुसार स्वयंचलित कार्यवाहीपूर्वी प्रमाणित पुरावा आवश्यक आहे. अप्रमाणित नोंदींवरून चुकीची कार्यवाही टाळण्यासाठी प्रणाली ABSTAIN (कार्यवाही स्थगित) लागू करते."
    ],
    "No automated action is permitted without complete physical evidence. Environmental officers should check the observation source or wait for edge sensor verification. Authorized administrators may inspect configuration or execute replay verification.": [
      "पूर्ण भौतिक साक्ष्य के बिना कोई स्वचालित कार्रवाई अनुमत नहीं है। पर्यावरण अधिकारी अवलोकन स्रोत की जांच करें या एज सेंसर सत्यापन की प्रतीक्षा करें। अधिकृत प्रशासक रीप्ले सत्यापन चला सकते हैं।",
      "संपूर्ण प्रत्यक्ष पुराव्याशिवाय कोणतीही स्वयंचलित कार्यवाही परवानगीकृत नाही. पर्यावरण अधिकाऱ्यांनी निरीक्षणाचा स्रोत तपासावा किंवा एज सेन्सर पडताळणीची प्रतीक्षा करावी. अधिकृत प्रशासक रीप्ले पडताळणी करू शकतात."
    ],
    "You have full administrative execution and governance dispatch privileges. You may trigger deterministic lineage replay verification or review system security configuration.": [
      "आपके पास पूर्ण प्रशासनिक निष्पादन और शासन प्रेषण अधिकार हैं। आप नियतात्मक वंशावली रीप्ले सत्यापन चला सकते हैं या सुरक्षा कॉन्फ़िगरेशन की समीक्षा कर सकते हैं।",
      "तुम्हाला संपूर्ण प्रशासकीय अंमलबजावणी व शासन कार्यवाहीचे अधिकार आहेत. तुम्ही नियतात्मक वंशावळ रीप्ले पडताळणी सुरू करू शकता किंवा सुरक्षा सेटिंग्ज तपासू शकता."
    ],
    "Dispatch Replay Verification": ["रीप्ले सत्यापन चलाएँ", "रीप्ले पडताळणी पाठवा"],
    "Group 3 Ingestion Contract v2.2 (§26 / §49.1)": [
      "समूह 3 संग्रहण अनुबंध v2.2 (§26 / §49.1)",
      "गट 3 संकलन करार v2.2 (§26 / §49.1)"
    ],
    "The Group 4 execution service evaluates decisions on demand per observation. A historical multi-record decision directory is not exposed by the current backend contract.": [
      "समूह 4 निष्पादन सेवा प्रत्येक अवलोकन पर मांग के अनुसार निर्णय का मूल्यांकन करती है। वर्तमान बैकएंड अनुबंध में ऐतिहासिक बहु-अभिलेख निर्णय निर्देशिका उपलब्ध नहीं है।",
      "गट 4 अंमलबजावणी सेवा प्रत्येक निरीक्षणावर मागणीनुसार निर्णयाचे मूल्यमापन करते. सध्याच्या बॅकएंड करारात ऐतिहासिक बहु-नोंद निर्णय निर्देशिका उपलब्ध नाही."
    ],
    "Under constitutional zero-fabrication doctrine, past decisions are not simulated or populated with mock timestamps. To inspect complete immutable evaluation lineage, review the deterministic replay in History & Evidence.": [
      "संवैधानिक शून्य-निर्माण सिद्धांत के तहत, पिछले निर्णयों का अनुकरण नहीं किया जाता। पूर्ण अपरिवर्तनीय मूल्यांकन वंशावली देखने के लिए इतिहास एवं साक्ष्य में नियतात्मक रीप्ले जांचें।",
      "घटनात्मक शून्य-बनावट तत्त्वानुसार, मागील निर्णय बनावट पद्धतीने तयार केले जात नाहीत. संपूर्ण अपरिवर्तनीय मूल्यमापन वंशावळ पाहण्यासाठी लेखापरीक्षण व पुराव्यात रीप्ले तपासा."
    ],

    // ── Audit & Evidence Lineage Stages & Gap Table ──────────────────────────
    "Group 3 v2.2 · Open-Meteo API": ["समूह 3 v2.2 · Open-Meteo API", "गट 3 v2.2 · Open-Meteo API"],
    "Group 2 Pravah · CONTEXT_NOT_VERIFIED": ["समूह 2 प्रवाह · संदर्भ असत्यापित", "गट 2 प्रवाह · संदर्भ अप्रमाणित"],
    "Environmental Observation Ingestion Contract": ["पर्यावरण अवलोकन संग्रहण अनुबंध", "पर्यावरणीय निरीक्षण संकलन करार"],
    "CONTROLLED (Ingestion Contract v2.2)": ["नियंत्रित (संग्रहण अनुबंध v2.2)", "नियंत्रित (संकलन करार v2.2)"],
    "Open-Meteo.com Cloud Precipitation Archive": ["Open-Meteo.com क्लाउड वर्षा अभिलेखागार", "Open-Meteo.com क्लाउड पर्जन्य संग्रह"],
    "(Present but Unverified)": ["(मौजूद किंतु असत्यापित)", "(उपस्थित परंतु अप्रमाणित)"],
    "Contract Version": ["अनुबंध संस्करण", "करार आवृत्ती"],
    "Group 3 Contract v2.2": ["समूह 3 अनुबंध v2.2", "गट 3 करार v2.2"],
    "Declared Evidence Gap (§26 / §49.1)": ["घोषित साक्ष्य अंतराल (§26 / §49.1)", "घोषित पुरावा कमतरता (§26 / §49.1)"],
    "Raw sensor payload bytes omitted at capture": ["संग्रहण पर कच्चे सेंसर पेलोड बाइट्स छोड़े गए", "संकलनावेळी मूळ सेन्सर पेलोड बाइट्स वगळले"],
    "Technical Evidence & Ingestion Cryptography": ["तकनीकी साक्ष्य एवं संग्रहण क्रिप्टोग्राफी", "तांत्रिक पुरावा व संकलन क्रिप्टोग्राफी"],
    "Raw payload bytes not persisted at capture time (Group 3 Ingestion Contract v2.2, clauses §26 & §49.1). SHA-256 value recorded in the canonical evidence record; raw bytes are not recoverable from hash.": [
      "संग्रहण के समय कच्चे पेलोड बाइट्स सहेजे नहीं गए (समूह 3 अनुबंध v2.2, खंड §26 एवं §49.1)। कैनोनिकल अभिलेख में SHA-256 मान दर्ज है; हैश से मूल बाइट्स पुनर्प्राप्त नहीं हो सकते।",
      "संकलनावेळी मूळ पेलोड बाइट्स जतन केलेले नाहीत (गट 3 करार v2.2, कलम §26 व §49.1). कॅनॉनिकल नोंदीत SHA-256 मूल्य नोंदवले आहे; हॅशमधून मूळ बाइट्स परत मिळत नाहीत."
    ],
    "Upstream API Query Endpoint": ["अपस्ट्रीम API क्वेरी एंडपॉइंट", "अपस्ट्रीम API क्वेरी एंडपॉइंट"],
    "MasterDB Canonical Record Ledger": ["MasterDB कैनोनिकल अभिलेख बही", "MasterDB कॅनॉनिकल नोंदवही"],
    "Controlled Synthetic Data (is_synthetic: true)": ["नियंत्रित सिंथेटिक डेटा (is_synthetic: true)", "नियंत्रित सिंथेटिक डेटा (is_synthetic: true)"],
    "Calibration: NOT_VERIFIED, GNSS: NOT_VERIFIED": ["अंशांकन: असत्यापित, GNSS: असत्यापित", "कॅलिब्रेशन: अप्रमाणित, GNSS: अप्रमाणित"],
    "Technical Evidence & Ledger References": ["तकनीकी साक्ष्य एवं बही संदर्भ", "तांत्रिक पुरावा व नोंदवही संदर्भ"],
    "Trace ID": ["ट्रेस ID", "मागोवा ID"],
    "Ledger Intake Route": ["बही संग्रहण मार्ग", "नोंदवही संकलन मार्ग"],
    "Authoritative master ledger entry retrieved and cryptographically indexed": [
      "प्रामाणिक मास्टर बही प्रविष्टि प्राप्त और क्रिप्टोग्राफ़िक रूप से अनुक्रमित",
      "अधिकृत मुख्य नोंदवहीतील नोंद प्राप्त आणि क्रिप्टोग्राफिकरीत्या अनुक्रमित"
    ],
    "Context Resolution & Assessment Ruling": ["संदर्भ समाधान एवं मूल्यांकन निर्णय", "संदर्भ निश्चिती व मूल्यमापन निर्णय"],
    "Action Eligibility": ["कार्रवाई पात्रता", "कार्यवाही पात्रता"],
    "Context Record ID": ["संदर्भ अभिलेख ID", "संदर्भ नोंद ID"],
    "null (Context not verified)": ["शून्य (संदर्भ सत्यापित नहीं)", "शून्य (संदर्भ प्रमाणित नाही)"],
    "Technical Evidence & Pravah Resolution Payload": ["तकनीकी साक्ष्य एवं प्रवाह समाधान पेलोड", "तांत्रिक पुरावा व प्रवाह निराकरण पेलोड"],
    "Context Engine Endpoint": ["संदर्भ इंजन एंडपॉइंट", "संदर्भ इंजिन एंडपॉइंट"],
    "Fail-Closed Resolution Doctrine": ["फेल-क्लोज़्ड समाधान सिद्धांत", "फेल-क्लोज्ड निराकरण तत्त्व"],
    "Fail closed to ABSTAIN when context authenticity is unverified": [
      "संदर्भ प्रामाणिकता असत्यापित होने पर फेल-क्लोज़्ड से ABSTAIN लागू",
      "संदर्भ सत्यता अप्रमाणित असल्यास फेल-क्लोज्ड नियमाने ABSTAIN लागू"
    ],
    "Governance Ruling & Execution Gate": ["शासन निर्णय एवं निष्पादन गेट", "शासन निर्णय व अंमलबजावणी गेट"],
    "Execution Status": ["निष्पादन स्थिति", "अंमलबजावणी स्थिती"],
    "Technical Evidence & Execution Gate Controls": ["तकनीकी साक्ष्य एवं निष्पादन गेट नियंत्रण", "तांत्रिक पुरावा व अंमलबजावणी गेट नियंत्रणे"],
    "Execution Gateway Endpoint": ["निष्पादन गेटवे एंडपॉइंट", "अंमलबजावणी गेटवे एंडपॉइंट"],
    "Governing Contract Reference": ["शासी अनुबंध संदर्भ", "नियंत्रक करार संदर्भ"],
    "Group 3 Ingestion Contract v2.2, clauses §26 / §49.1": [
      "समूह 3 संग्रहण अनुबंध v2.2, खंड §26 / §49.1",
      "गट 3 संकलन करार v2.2, कलम §26 / §49.1"
    ],
    "Raw sensor payload bytes not persisted at capture time per Group 3 Ingestion Contract v2.2, clauses §26 / §49.1. SHA-256 value recorded in the canonical evidence record. Raw bytes are not recoverable from hash.": [
      "समूह 3 अनुबंध v2.2 के खंड §26 / §49.1 के अनुसार कच्चे सेंसर पेलोड बाइट्स सहेजे नहीं गए। कैनोनिकल अभिलेख में SHA-256 दर्ज है; हैश से मूल बाइट्स पुनर्प्राप्त नहीं किए जा सकते।",
      "गट 3 संकलन करार v2.2, कलम §26 / §49.1 नुसार मूळ सेन्सर पेलोड बाइट्स जतन केलेले नाहीत. कॅनॉनिकल नोंदीत SHA-256 जतन आहे; हॅशमधून मूळ बाइट्स परत मिळत नाहीत."
    ],
    "Captured as 2026-08-25 11:00:00 UTC via external cloud API. Source timestamp is present in record but unverified by physical hardware clock.": [
      "बाहरी क्लाउड API द्वारा 2026-08-25 11:00:00 UTC पर संगृहीत। स्रोत समय-चिह्न मौजूद है किंतु भौतिक हार्डवेयर घड़ी द्वारा असत्यापित है।",
      "बाह्य क्लाउड API द्वारे 2026-08-25 11:00:00 UTC वाजता संकलित. स्रोताची वेळ नोंदीत आहे परंतु प्रत्यक्ष हार्डवेअर घड्याळाने प्रमाणित नाही."
    ],
    "Calibration status and GNSS status reported as NOT_VERIFIED in canonical ledger. Cloud API ingestion path lacks physical sensor calibration and GNSS receiver attestation.": [
      "कैनोनिकल बही में अंशांकन और GNSS स्थिति NOT_VERIFIED दर्ज है। क्लाउड API पथ में भौतिक सेंसर अंशांकन और GNSS प्रमाणन का अभाव है।",
      "कॅनॉनिकल नोंदवहीत कॅलिब्रेशन व GNSS स्थिती NOT_VERIFIED नोंदवली आहे. क्लाउड API मार्गात प्रत्यक्ष सेन्सर कॅलिब्रेशन आणि GNSS प्रमाणीकरण नाही."
    ],
    "Upstream ledger evaluates governance on demand per observation. Historical timeline collection endpoint is not exposed by backend.": [
      "अपस्ट्रीम बही प्रति अवलोकन मांग पर शासन का मूल्यांकन करता है। बैकएंड द्वारा ऐतिहासिक समयरेखा संग्रह एंडपॉइंट उपलब्ध नहीं है।",
      "अपस्ट्रीम नोंदवही प्रत्येक निरीक्षणावर मागणीनुसार शासनाचे मूल्यमापन करते. बॅकएंडद्वारे ऐतिहासिक वेळरेषा संकलन एंडपॉइंट उपलब्ध नाही."
    ],
    "CONTEXT_NOT_VERIFIED": ["संदर्भ असत्यापित", "संदर्भ अप्रमाणित"],

    // ── Field Ops Hardware Labels ────────────────────────────────────────────
    "DJI Matrice 350 RTK": ["DJI Matrice 350 RTK ड्रोन", "DJI Matrice 350 RTK ड्रोन"],
    "LIDAR UAV-03": ["लिडार ड्रोन UAV-03", "लिडार ड्रोन UAV-03"],
    "Solar IoT Buoy 02": ["सौर IoT बॉय 02", "सौर IoT बॉय 02"],
    "Ranger Squad Unit 01": ["रेंजर गश्ती इकाई 01", "रेंजर गस्त पथक 01"],

    // ── End-User Friendly Simplified Copy ────────────────────────────────────
    "Forest Data Feed Connected": ["वन डेटा फ़ीड जुड़ा हुआ है", "वन माहिती स्रोत जोडलेला आहे"],
    "Verified monitoring reading available for Thane Creek": ["ठाणे क्रीक के लिए सत्यापित निगरानी रीडिंग उपलब्ध", "ठाणे खाडीसाठी प्रमाणित निरीक्षण नोंद उपलब्ध"],
    "Official Forest Cover Baseline Active": ["आधिकारिक वन आच्छादन आधाररेखा सक्रिय", "अधिकृत वन आच्छादन आधाररेषा सक्रिय"],
    "16.53% statewide forest cover reported (FSI ISFR 2023)": ["16.53% राज्यव्यापी वन आच्छादन दर्ज (FSI ISFR 2023)", "16.53% राज्यव्यापी वन आच्छादन नोंद (FSI ISFR 2023)"],
    "Thane Creek: Field Verification Pending": ["ठाणे क्रीक: फ़ील्ड सत्यापन प्रतीक्षित", "ठाणे खाडी: क्षेत्रीय पडताळणी प्रलंबित"],
    "Automated team dispatch paused until field confirmation": ["फ़ील्ड पुष्टि तक स्वचालित दल प्रेषण रुका हुआ है", "क्षेत्रीय खात्री होईपर्यंत स्वयंचलित पथक रवानगी थांबवली आहे"],
    "5 Regional Stations Scheduled": ["5 क्षेत्रीय केंद्र निर्धारित", "5 प्रादेशिक केंद्रे नियोजित"],
    "Additional monitoring stations awaiting field setup": ["अतिरिक्त निगरानी केंद्र फ़ील्ड सेटअप की प्रतीक्षा में", "अतिरिक्त निरीक्षण केंद्रे उभारणीच्या प्रतीक्षेत"],
    "Thane Creek Station": ["ठाणे क्रीक केंद्र", "ठाणे खाडी केंद्र"],
    "Thane Creek Monitoring Station": ["ठाणे क्रीक निगरानी केंद्र", "ठाणे खाडी निरीक्षण केंद्र"],
    "Coordinates: 19.1288° N, 72.9421° E · Elevation: 4.0 m": ["निर्देशांक: 19.1288° N, 72.9421° E · ऊँचाई: 4.0 मी.", "निर्देशांक: 19.1288° N, 72.9421° E · उंची: 4.0 मी."],
    "Source: Regional Weather Monitoring": ["स्रोत: क्षेत्रीय मौसम निगरानी", "स्रोत: प्रादेशिक हवामान निरीक्षण"],
    "View All Readings": ["सभी रीडिंग देखें", "सर्व नोंदी पहा"],
    "Check Status": ["स्थिति जाँचें", "स्थिती तपासा"],
    "Monitoring decision paused": ["निगरानी निर्णय रोका गया", "निरीक्षण निर्णय थांबवला"],
    "The system has paused automated action because required field evidence is not yet available. No action will be taken until the required information is verified.": [
      "आवश्यक फ़ील्ड साक्ष्य अभी उपलब्ध नहीं होने के कारण स्वचालित कार्रवाई रोकी गई है। आवश्यक जानकारी सत्यापित होने तक कोई कार्रवाई नहीं होगी।",
      "आवश्यक क्षेत्रीय पुरावा अद्याप उपलब्ध नसल्यामुळे स्वयंचलित कार्यवाही थांबवली आहे. आवश्यक माहिती प्रमाणित होईपर्यंत कोणतीही कार्यवाही केली जाणार नाही."
    ],
    "Zero unauthorized operational actions taken.": ["कोई अनधिकृत संचालन कार्रवाई नहीं की गई।", "कोणतीही अनधिकृत कार्यवाही केलेली नाही."],
    "Review in Decisions": ["निर्णय में समीक्षा करें", "निर्णयांमध्ये तपासा"],
    "Inspect Evidence": ["साक्ष्य जाँचें", "पुरावे तपासा"],
    "Environmental Observations": ["पर्यावरण अवलोकन", "पर्यावरणीय निरीक्षणे"],
    "Latest verified environmental readings from active monitoring stations.": [
      "सक्रिय निगरानी केंद्रों से प्राप्त नवीनतम सत्यापित पर्यावरण रीडिंग।",
      "सक्रिय निरीक्षण केंद्रांवरून प्राप्त ताज्या प्रमाणित पर्यावरणीय नोंदी."
    ],
    "Regional monitoring zones scheduled for field sensor installation. Readings appear once sensors are active.": [
      "फ़ील्ड सेंसर स्थापना के लिए निर्धारित क्षेत्रीय निगरानी क्षेत्र। सेंसर सक्रिय होते ही रीडिंग दिखाई देंगी।",
      "क्षेत्रीय सेन्सर उभारणीसाठी नियोजित प्रादेशिक निरीक्षण क्षेत्रे. सेन्सर सक्रिय होताच नोंदी दिसतील."
    ],
    "Waiting for station setup": ["केंद्र सेटअप की प्रतीक्षा", "केंद्र उभारणीची प्रतीक्षा"],
    "Scheduled": ["निर्धारित", "नियोजित"],
    "5 Scheduled": ["5 निर्धारित", "5 नियोजित"],
    "Active Station": ["सक्रिय केंद्र", "सक्रिय केंद्र"],
    "Scheduled Zone": ["निर्धारित क्षेत्र", "नियोजित क्षेत्र"],
    "Live readings shown only where active field stations are reporting.": [
      "केवल सक्रिय फ़ील्ड केंद्रों से प्राप्त लाइव रीडिंग दिखाई जाती हैं।",
      "केवळ सक्रिय क्षेत्रीय केंद्रांवरून येणाऱ्या थेट नोंदीच दाखवल्या जातात."
    ],
    "Latest Rainfall": ["नवीनतम वर्षा", "ताजे पर्जन्यमान"],
    "Forest Cover Baseline": ["वन आच्छादन आधाररेखा", "वन आच्छादन आधाररेषा"],
    "Monitoring Coverage": ["निगरानी कवरेज", "निरीक्षण व्याप्ती"],
    "Data Collection": ["डेटा संग्रह", "माहिती संकलन"],
    "Verified Field Monitoring": ["सत्यापित फ़ील्ड निगरानी", "प्रमाणित क्षेत्रीय निरीक्षण"],
    "Environmental data aligned with Maharashtra Forest Department records.": [
      "महाराष्ट्र वन विभाग के अभिलेखों के अनुरूप पर्यावरण डेटा।",
      "महाराष्ट्र वन विभागाच्या नोंदींशी सुसंगत पर्यावरणीय माहिती."
    ],
    "Recent Updates": ["हालिया अपडेट", "ताजी अद्यतने"],
    "16.53% Canopy Index (Western Ghats)": ["16.53% कैनोपी सूचकांक (पश्चिमी घाट)", "16.53% कैनोपी निर्देशांक (पश्चिम घाट)"],
    "Thane Creek station reading updated": ["ठाणे क्रीक केंद्र की रीडिंग अद्यतनित", "ठाणे खाडी केंद्राची नोंद अद्ययावत"],
    "5 Regional stations scheduled": ["5 क्षेत्रीय केंद्र निर्धारित", "5 प्रादेशिक केंद्रे नियोजित"],
    "Mumbai, Navi Mumbai, Vasai, Thane, and Maval awaiting setup": [
      "मुंबई, नवी मुंबई, वसई, ठाणे और मावल सेटअप की प्रतीक्षा में",
      "मुंबई, नवी मुंबई, वसई, ठाणे आणि मावळ उभारणीच्या प्रतीक्षेत"
    ],
    "Verified reporting active": ["सत्यापित रिपोर्टिंग सक्रिय", "प्रमाणित नोंदणी सक्रिय"],
    "Only confirmed sensor readings are displayed on the map": [
      "मानचित्र पर केवल पुष्ट सेंसर रीडिंग दिखाई जाती हैं",
      "नकाशावर केवळ खात्रीशीर सेन्सर नोंदीच दाखवल्या जातात"
    ],
    "Official forest records active": ["आधिकारिक वन अभिलेख सक्रिय", "अधिकृत वन नोंदी सक्रिय"],
    "Maharashtra forest cover baseline data is up to date": [
      "महाराष्ट्र वन आच्छादन आधार डेटा अद्यतन है",
      "महाराष्ट्र वन आच्छादन आधार माहिती अद्ययावत आहे"
    ],
    "Offline Saved Entries": ["ऑफ़लाइन सहेजी गई प्रविष्टियाँ", "ऑफलाइन जतन नोंदी"],
    "Saved safely on device": ["डिवाइस पर सुरक्षित रूप से सहेजा गया", "डिव्हाइसवर सुरक्षितपणे जतन"],
    "Auto-Sync Ready": ["ऑटो-सिंक तैयार", "ऑटो-सिंक सज्ज"],
    "GPS & Sensor Accuracy": ["GPS एवं सेंसर सटीकता", "GPS व सेन्सर अचूकता"],
    "High-Precision GPS Active": ["उच्च-सटीकता GPS सक्रिय", "उच्च-अचूकता GPS सक्रिय"],
    "Field Data Guidelines": ["फ़ील्ड डेटा दिशानिर्देश", "क्षेत्रीय माहिती मार्गदर्शक तत्त्वे"],
    "Verified Readings Only:": ["केवल सत्यापित रीडिंग:", "फक्त प्रमाणित नोंदी:"],
    "Field measurements are recorded directly from active sensors and never estimated. Zones without active sensors are shown as pending.": [
      "फ़ील्ड माप सीधे सक्रिय सेंसर से दर्ज किए जाते हैं और अनुमान नहीं लगाए जाते। बिना सेंसर वाले क्षेत्र लंबित दिखते हैं।",
      "क्षेत्रीय मोजमापे थेट सक्रिय सेन्सरवरून घेतली जातात व अंदाज लावले जात नाहीत. सेन्सर नसलेली क्षेत्रे प्रलंबित दिसतात."
    ],
    "Offline Auto-Save:": ["ऑफ़लाइन ऑटो-सेव:", "ऑफलाइन ऑटो-सेव्ह:"],
    "When mobile network is unavailable, observations stay safely saved on your device and upload automatically when reconnected.": [
      "मोबाइल नेटवर्क न होने पर अवलोकन आपके डिवाइस पर सुरक्षित रहते हैं और नेटवर्क आने पर स्वतः अपलोड होते हैं।",
      "मोबाईल नेटवर्क नसताना निरीक्षणे तुमच्या डिव्हाइसवर सुरक्षित राहतात आणि नेटवर्क येताच आपोआप अपलोड होतात."
    ],
    "Decisions & Action Status": ["निर्णय एवं कार्रवाई स्थिति", "निर्णय व कार्यवाही स्थिती"],
    "See whether field actions are approved or on hold, and check what field verification is still needed.": [
      "देखें कि फ़ील्ड कार्रवाइयाँ स्वीकृत हैं या रुकी हैं, और किस फ़ील्ड सत्यापन की आवश्यकता है।",
      "क्षेत्रीय कार्यवाही मंजूर आहे की थांबवली आहे ते पहा आणि कोणती पडताळणी बाकी आहे ते तपासा."
    ],
    "Observation Review Queue": ["अवलोकन समीक्षा कतार", "निरीक्षण पुनरावलोकन रांग"],
    "Review recent observations, check sensor readiness, and view field decision status.": [
      "हाल के अवलोकन देखें, सेंसर तैयारी जांचें और फ़ील्ड निर्णय स्थिति देखें।",
      "ताजी निरीक्षणे पहा, सेन्सर सज्जता तपासा आणि क्षेत्रीय निर्णय स्थिती पहा."
    ],
    "Selected Zone": ["चयनित क्षेत्र", "निवडलेले क्षेत्र"],
    "Decision Status": ["निर्णय स्थिति", "निर्णय स्थिती"],
    "Automated safety assessment": ["स्वचालित सुरक्षा मूल्यांकन", "स्वयंचलित सुरक्षा मूल्यमापन"],
    "Action Paused": ["कार्रवाई रुकी", "कार्यवाही थांबवली"],
    "Field Action": ["फ़ील्ड कार्रवाई", "क्षेत्रीय कार्यवाही"],
    "On-ground field dispatch": ["जमीनी फ़ील्ड प्रेषण", "प्रत्यक्ष क्षेत्रीय रवानगी"],
    "Monitoring Only": ["केवल निगरानी", "फक्त निरीक्षण"],
    "No Dispatch": ["कोई प्रेषण नहीं", "रवानगी नाही"],
    "2 Checks": ["2 जाँच", "2 तपासण्या"],
    "Pending Checks": ["लंबित जाँच", "प्रलंबित तपासण्या"],
    "Field sensor confirmation needed": ["फ़ील्ड सेंसर पुष्टि आवश्यक", "क्षेत्रीय सेन्सर खात्री आवश्यक"],
    "Awaiting Field Data": ["फ़ील्ड डेटा प्रतीक्षित", "क्षेत्रीय माहिती प्रलंबित"],
    "On Hold": ["रोका गया", "थांबवलेले"],
    "Not Yet": ["अभी नहीं", "अद्याप नाही"],
    "Yes (Safety Check)": ["हाँ (सुरक्षा जाँच)", "होय (सुरक्षा तपासणी)"],
    "None (Paused)": ["कोई नहीं (रुका हुआ)", "काहीही नाही (थांबवलेले)"],
    "Paused for Verification": ["सत्यापन हेतु रुका", "पडताळणीसाठी थांबवलेले"],
    "Safety Safeguard Active": ["सुरक्षा उपाय सक्रिय", "सुरक्षा उपाय सक्रिय"],
    "Field teams are only dispatched once site verification and sensor checks are complete. Until then, automated dispatch remains paused with zero unnecessary field activity.": [
      "फ़ील्ड दल केवल तभी भेजे जाते हैं जब साइट सत्यापन और सेंसर जांच पूरी हो। तब तक अनावश्यक कार्रवाई के बिना स्वचालित प्रेषण रुका रहता है।",
      "क्षेत्रीय पथके केवळ साइट पडताळणी आणि सेन्सर तपासणी पूर्ण झाल्यावरच पाठवली जातात. तोपर्यंत विनाकारण हालचाल न करता स्वयंचलित रवानगी थांबवली जाते."
    ],
    "1. What We Observed": ["1. हमने क्या देखा", "1. आपण काय नोंदवले"],
    "2. What Is Still Needed": ["2. अभी क्या आवश्यक है", "2. अद्याप काय आवश्यक आहे"],
    "3. Why Verification Matters": ["3. सत्यापन क्यों महत्वपूर्ण है", "3. पडताळणी का महत्त्वाची आहे"],
    "4. Recommended Next Steps": ["4. सुझाए गए अगले चरण", "4. सुचवलेल्या पुढील पायऱ्या"],
    "Zone & Verification Summary": ["क्षेत्र एवं सत्यापन सारांश", "क्षेत्र व पडताळणी सारांश"],
    "Current reading details and check status": ["वर्तमान रीडिंग विवरण और जांच स्थिति", "सध्याच्या नोंदीचा तपशील व तपासणी स्थिती"],
    "Zone Code": ["क्षेत्र कोड", "क्षेत्र कोड"],
    "Station Reference": ["केंद्र संदर्भ", "केंद्र संदर्भ"],
    "Data Source": ["डेटा स्रोत", "माहिती स्रोत"],
    "Regional Weather Feed": ["क्षेत्रीय मौसम फ़ीड", "प्रादेशिक हवामान स्रोत"],
    "Regional Weather Monitoring": ["क्षेत्रीय मौसम निगरानी", "प्रादेशिक हवामान निरीक्षण"],
    "Reading Status": ["रीडिंग स्थिति", "नोंद स्थिती"],
    "Sensor Calibration": ["सेंसर जाँच", "सेन्सर तपासणी"],
    "GPS Verification": ["GPS सत्यापन", "GPS पडताळणी"],
    "Pending Check": ["जाँच प्रतीक्षित", "तपासणी प्रलंबित"],
    "View Checklist": ["जाँच सूची देखें", "तपासणी यादी पहा"],
    "View Verification Checklist": ["सत्यापन सूची देखें", "पडताळणी यादी पहा"],
    "View Decisions": ["निर्णय देखें", "निर्णय पहा"],
    "Records & Reports": ["अभिलेख और रिपोर्ट", "नोंदी व अहवाल"],
    "Active Station": ["सक्रिय केंद्र", "सक्रिय केंद्र"],
    "Record Status": ["अभिलेख स्थिति", "नोंद स्थिती"],
    "Up to Date": ["अद्यतन", "अद्ययावत"],
    "Verified monitoring chain": ["सत्यापित निगरानी श्रृंखला", "प्रमाणित निरीक्षण साखळी"],
    "Pending Field Checks": ["लंबित फ़ील्ड जाँच", "प्रलंबित क्षेत्रीय तपासण्या"],
    "On-site verification needed": ["साइट पर सत्यापन आवश्यक", "प्रत्यक्ष पडताळणी आवश्यक"],
    "Field Review": ["फ़ील्ड समीक्षा", "क्षेत्रीय तपासणी"],
    "Safe Mode": ["सुरक्षित मोड", "सुरक्षित स्थिती"],
    "Verification Checklist": ["सत्यापन सूची", "पडताळणी यादी"],
    "Forest Cover Benchmarks (FSI ISFR 2023)": ["वन आच्छादन मानक (FSI ISFR 2023)", "वन आच्छादन मानके (FSI ISFR 2023)"],
    "Field Verification Checklist": ["फ़ील्ड सत्यापन सूची", "क्षेत्रीय पडताळणी यादी"],
    "Summary of verified data items and checks needed before authorizing field dispatch": [
      "फ़ील्ड दल भेजने से पहले सत्यापित डेटा और आवश्यक जाँचों का सारांश",
      "क्षेत्रीय पथक पाठवण्यापूर्वी प्रमाणित माहिती व आवश्यक तपासण्यांचा सारांश"
    ],
    "Readiness Summary": ["तैयारी सारांश", "सज्जता सारांश"],
    "Check Item": ["जाँच मद", "तपासणी घटक"],
    "Details": ["विवरण", "तपशील"],
    "Action Needed": ["आवश्यक कार्रवाई", "आवश्यक कार्यवाही"],
    "Regional Rainfall Reading": ["क्षेत्रीय वर्षा रीडिंग", "प्रादेशिक पर्जन्य नोंद"],
    "Live monitoring measurement": ["लाइव निगरानी माप", "थेट निरीक्षण मोजमाप"],
    "Rainfall reading received for Thane Creek monitoring zone from regional weather monitoring service.": [
      "क्षेत्रीय मौसम निगरानी सेवा से ठाणे क्रीक क्षेत्र की वर्षा रीडिंग प्राप्त हुई।",
      "प्रादेशिक हवामान निरीक्षण सेवेकडून ठाणे खाडी क्षेत्राची पर्जन्य नोंद प्राप्त झाली."
    ],
    "On-Site Sensor Calibration": ["साइट पर सेंसर जाँच", "प्रत्यक्ष सेन्सर तपासणी"],
    "Physical sensor check": ["भौतिक सेंसर जाँच", "प्रत्यक्ष सेन्सर तपासणी"],
    "Pending Verification": ["सत्यापन प्रतीक्षित", "पडताळणी प्रलंबित"],
    "Field GPS & Photo Confirmation": ["फ़ील्ड GPS एवं फ़ोटो पुष्टि", "क्षेत्रीय GPS व छायाचित्र खात्री"],
    "Location verification on ground": ["जमीनी स्थान सत्यापन", "प्रत्यक्ष ठिकाण पडताळणी"],
    "Other Regional Stations": ["अन्य क्षेत्रीय केंद्र", "इतर प्रादेशिक केंद्रे"],
    "Submit Environmental Observation": ["पर्यावरण अवलोकन दर्ज करें", "पर्यावरणीय निरीक्षण नोंदवा"],
    "Record a new measurement or field update from a Maharashtra monitoring zone": [
      "महाराष्ट्र निगरानी क्षेत्र से नया माप या फ़ील्ड अपडेट दर्ज करें",
      "महाराष्ट्रातील निरीक्षण क्षेत्रातून नवीन मोजमाप किंवा क्षेत्रीय अद्यतन नोंदवा"
    ],
    "● Online · Observations save directly to VANA": [
      "● ऑनलाइन · अवलोकन सीधे VANA में सहेजे जाते हैं",
      "● ऑनलाइन · निरीक्षणे थेट VANA मध्ये जतन होतात"
    ],
    "Submit Observation": ["अवलोकन दर्ज करें", "निरीक्षण नोंदवा"],
    "VANA Field Monitoring Submission": ["VANA फ़ील्ड निगरानी प्रविष्टि", "VANA क्षेत्रीय निरीक्षण नोंदणी"],
    "Simple guide to current status and next steps": [
      "वर्तमान स्थिति और अगले चरणों की सरल मार्गदर्शिका",
      "सद्यस्थिती आणि पुढील पायऱ्यांचे सोपे मार्गदर्शन"
    ],
    "Official Forest Cover Benchmarks (FSI ISFR 2023)": ["आधिकारिक वन आच्छादन मानक (FSI ISFR 2023)", "अधिकृत वन आच्छादन मानके (FSI ISFR 2023)"],
    "Official Maharashtra forest cover and canopy density baseline from Forest Survey of India records.": [
      "भारतीय वन सर्वेक्षण अभिलेखों से महाराष्ट्र का आधिकारिक वन आच्छादन एवं कैनोपी आधार डेटा।",
      "भारतीय वन सर्वेक्षण नोंदींनुसार महाराष्ट्राचे अधिकृत वन आच्छादन व घनता आधार प्रमाण."
    ],
    "Refresh Data": ["डेटा रीफ्रेश करें", "माहिती रीफ्रेश करा"],
    "Official Data (Verified)": ["आधिकारिक डेटा (सत्यापित)", "अधिकृत माहिती (प्रमाणित)"],
    "Monitoring": ["निगरानी", "निरीक्षण"],
    "Historical Data": ["ऐतिहासिक डेटा", "ऐतिहासिक माहिती"],
    "Controlled Archive": ["नियंत्रित संग्रह", "नियंत्रित संग्रह"],
    "Stale Data": ["पुराना डेटा", "जुनी माहिती"],
    "Checksum Recorded": ["चेकसम दर्ज", "चेकसम नोंदवले"],
    "Provenance Verified": ["स्रोत सत्यापित", "मूळ प्रमाणित"],
    "Provenance Check Pending": ["स्रोत जाँच लंबित", "मूळ तपासणी प्रलंबित"],
    "Schema Checked · Field Pending": ["स्कीमा जाँच पूर्ण · फ़ील्ड लंबित", "स्कीमा तपासणी पूर्ण · क्षेत्रीय प्रलंबित"],
    "Checksum Recorded · Field Pending": ["चेकसम दर्ज · फ़ील्ड लंबित", "चेकसम नोंदवले · क्षेत्रीय प्रलंबित"],
    "Archive Dataset (Non-Live)": ["संग्रहीत डेटासेट (लाइव नहीं)", "संग्रहित माहिती (थेट नाही)"],
    "Scheduled Grid": ["निर्धारित ग्रिड", "नियोजित ग्रीड"],
    "Scheduled Only": ["केवल निर्धारित", "फक्त नियोजित"],
    "Scheduled Patrol": ["निर्धारित गश्त", "नियोजित गस्त"],
    "Scheduled Scan": ["निर्धारित स्कैन", "नियोजित स्कॅन"],
    "Deployment Pending": ["स्थापना लंबित", "तैनाती प्रलंबित"],
    "Captured": ["दर्ज (Captured)", "नोंदवले (Captured)"],
    "Validated": ["मान्य (Validated)", "वैध (Validated)"],
    "Checksum Only": ["केवल चेकसम", "फक्त चेकसम"],
    "Recorded": ["दर्ज", "नोंदवले"],
    "Connected Live": ["लाइव जुड़ा हुआ", "थेट जोडलेले"],
    "Station With Data": ["डेटा वाला केंद्र", "माहिती असलेले केंद्र"],
    "Historical / Connected": ["ऐतिहासिक / जुड़ा", "ऐतिहासिक / जोडलेले"],
    "Device Calibration & GPS": ["उपकरण अंशांकन और GPS", "उपकरण कॅलिब्रेशन आणि GPS"],
    "No attested device calibration · GPS pending": ["कोई प्रमाणित उपकरण अंशांकन नहीं · GPS लंबित", "प्रमाणित उपकरण कॅलिब्रेशन नाही · GPS प्रलंबित"],
    "No verified field sensors connected": ["कोई सत्यापित फ़ील्ड सेंसर जुड़ा नहीं है", "कोणताही प्रमाणित क्षेत्रीय सेन्सर जोडलेला नाही"]
  };

  // Ordered [RegExp, handler(match, lang)]
  const PATTERNS = [
    [/^Thane Creek Surveillance Zone\s*\(([^)]+)\)$/i, (m, l) => l === "hi" ? `ठाणे क्रीक निगरानी क्षेत्र (${m[1]})` : `ठाणे खाडी देखरेख क्षेत्र (${m[1]})`],
    [/^(Thane Creek|Mumbai|Navi Mumbai|Vasai|Thane|Maval)\s*\(([^)]+)\)$/i, (m, l) => {
      const reg = PHRASES[m[1]] ? (l === "hi" ? PHRASES[m[1]][0] : PHRASES[m[1]][1]) : m[1];
      return `${reg} (${m[2]})`;
    }],
    [/^(\d+)\s+Declared Gaps$/i, (m, l) => l === "hi" ? `${m[1]} घोषित अंतराल` : `${m[1]} घोषित त्रुटी`],
    [/^(\d+)\s+Retrieved from MasterDB\s*·\s*(\d+)\s+Awaiting Upstream Data$/i, (m, l) => l === "hi" ? `MasterDB से ${m[1]} प्राप्त · ${m[2]} अपस्ट्रीम डेटा की प्रतीक्षा` : `MasterDB मधून ${m[1]} प्राप्त · ${m[2]} अपस्ट्रीम डेटाच्या प्रतीक्षेत`],
    [/^Group 1 canonical record verified\s*·\s*([\d.]+)\s*(\S*)\s+reading\s*·?$/i, (m, l) => l === "hi" ? `समूह 1 कैनोनिकल अभिलेख सत्यापित · ${m[1]} ${m[2]} रीडिंग ·` : `गट 1 कॅनॉनिकल नोंद प्रमाणित · ${m[1]} ${m[2]} नोंद ·`],
    [/^Authorized:\s*(.+)$/i, (m, l) => {
      const role = m[1].replace(/Platform Administrator/i, l === "hi" ? "प्लेटफ़ॉर्म प्रशासक" : "प्लॅटफॉर्म प्रशासक").replace(/VANA Administrator/i, l === "hi" ? "VANA प्रशासक" : "VANA प्रशासक");
      return l === "hi" ? `अधिकृत: ${role}` : `अधिकृत: ${role}`;
    }],
    [/^([a-zA-Z_ ]+)\s+measurement of\s+([\d.]+)\s*(\S*)\s+was recorded at\s+(.+?)\.\s+Canonical record reference in master ledger:\s*([A-Za-z0-9-]+)\.?$/i, (m, l) => {
      const param = /precipitation/i.test(m[1]) ? (l === "hi" ? "वर्षा" : "पर्जन्यमान") : m[1];
      return l === "hi"
        ? `${m[4]} पर ${param} का ${m[2]} ${m[3]} माप दर्ज किया गया। मास्टर बही में कैनोनिकल अभिलेख संदर्भ: ${m[5]}।`
        : `${m[4]} येथे ${param} चे ${m[2]} ${m[3]} मोजमाप नोंदवले गेले. मुख्य नोंदवहीत कॅनॉनिकल नोंद संदर्भ: ${m[5]}.`;
    }],
    [/^Raw statutory evidence pack emitted for observation\s+([A-Za-z0-9-]+)\.?$/i, (m, l) => l === "hi" ? `अवलोकन ${m[1]} के लिए उत्सर्जित कच्चा वैधानिक साक्ष्य पैक।` : `निरीक्षण ${m[1]} साठी प्रसारित मूळ वैधानिक पुरावा पॅक.`],
    [/^Defaulted to\s+(.+?)\s+zone centroid\s*\(([^)]+)\)\.?$/i, (m, l) => {
      const reg = PHRASES[m[1]] ? (l === "hi" ? PHRASES[m[1]][0] : PHRASES[m[1]][1]) : m[1];
      return l === "hi" ? `${reg} क्षेत्र केंद्रबिंदु (${m[2]}) पर डिफ़ॉल्ट सेट।` : `${reg} क्षेत्र केंद्रबिंदू (${m[2]}) वर डीफॉल्ट सेट.`;
    }],
    [/^Set to\s+(.+?)\s+reference centroid\s*\(([^)]+)\)\.?$/i, (m, l) => l === "hi" ? `${m[1]} संदर्भ केंद्रबिंदु (${m[2]}) पर सेट।` : `${m[1]} संदर्भ केंद्रबिंदू (${m[2]}) वर सेट.`],
    [/^Acquired live GNSS:\s*([^()]+)\(([^)]+)\)\.?$/i, (m, l) => l === "hi" ? `लाइव GNSS प्राप्त: ${m[1].trim()} (${m[2]})।` : `थेट GNSS प्राप्त: ${m[1].trim()} (${m[2]}).`],
    [/^GNSS acquisition paused\s*\(([^)]+)\)\.\s*Centroid preserved\.?$/i, (m, l) => l === "hi" ? `GNSS प्राप्ति स्थगित (${m[1]})। केंद्रबिंदु सुरक्षित।` : `GNSS प्राप्ती स्थगित (${m[1]}). केंद्रबिंदू कायम.`],
    [/^Observation Details:\s*(.+)$/i, (m, l) => l === "hi" ? `अवलोकन विवरण: ${m[1]}` : `निरीक्षण तपशील: ${m[1]}`],
    [/^(.+?)\s*\(Elevation:\s*([^)]+)\)$/i, (m, l) => l === "hi" ? `${m[1]} (ऊँचाई: ${m[2]})` : `${m[1]} (उंची: ${m[2]})`],
    [/^Measurement:\s*(.+?)\s+recorded for the surveillance window\.\s*Retrieved from Group 1 MasterDB canonical storage\.?$/i, (m, l) => l === "hi" ? `माप: निगरानी अवधि हेतु ${m[1]} दर्ज। समूह 1 MasterDB कैनोनिकल भंडारण से प्राप्त।` : `मोजमाप: निरीक्षण कालावधीसाठी ${m[1]} नोंदवले. गट 1 MasterDB कॅनॉनिकल साठवणुकीतून प्राप्त.`],
    [/^(.+?)\s+Monitored Location$/i, (m, l) => {
      const key = m[1].trim();
      const lowerKey = key.toLowerCase();
      let loc = key;
      Object.keys(PHRASES).forEach(k => { if (k.toLowerCase() === lowerKey) loc = l === "hi" ? PHRASES[k][0] : PHRASES[k][1]; });
      return l === "hi" ? `${loc} निगरानी स्थान` : `${loc} निरीक्षण ठिकाण`;
    }],
    [/^(\d+)\s+mins? ago$/i, (m, l) => l === "hi" ? `${m[1]} मि. पहले` : `${m[1]} मि. पूर्वी`],
    [/^(\d+)\s+hours? ago$/i, (m, l) => l === "hi" ? `${m[1]} घंटे पहले` : `${m[1]} तासांपूर्वी`],
    [/^●\s*(\d+)\s+Offline Observations?\s+Pending Sync$/i, (m, l) => l === "hi" ? `● ${m[1]} ऑफ़लाइन अवलोकन सिंक हेतु लंबित` : `● ${m[1]} ऑफलाइन निरीक्षणे सिंकसाठी प्रलंबित`],
    [/^(\d+)\s+Monitored$/i, (m, l) => l === "hi" ? `${m[1]} निगरानी में` : `${m[1]} देखरेखीत`],
    [/^(\d+)\s+Available$/i, (m, l) => l === "hi" ? `${m[1]} उपलब्ध` : `${m[1]} उपलब्ध`],
    [/^(\d+)\s+Pending$/i, (m, l) => l === "hi" ? `${m[1]} लंबित` : `${m[1]} प्रलंबित`],
    [/^(\d+)\s+Retrieved$/i, (m, l) => l === "hi" ? `${m[1]} प्राप्त` : `${m[1]} प्राप्त`],
    [/^(\d+)\s+Units$/i, (m, l) => l === "hi" ? `${m[1]} इकाइयाँ` : `${m[1]} पथके`],
    [/^(\d+)\s+Nodes$/i, (m, l) => l === "hi" ? `${m[1]} नोड्स` : `${m[1]} नोड्स`],
    [/^(\d+)\s+Active Stations?\s*·\s*(\d+)\s+Scheduled Zones?$/i, (m, l) => l === "hi" ? `${m[1]} सक्रिय केंद्र · ${m[2]} निर्धारित क्षेत्र` : `${m[1]} सक्रिय केंद्र · ${m[2]} नियोजित क्षेत्रे`],
    [/^(\d+)\s+Zones?\s*·\s*(\d+)\s+Active\s*·\s*Click to Focus$/i, (m, l) => l === "hi" ? `${m[1]} क्षेत्र · ${m[2]} सक्रिय · देखने के लिए क्लिक करें` : `${m[1]} क्षेत्रे · ${m[2]} सक्रिय · पाहण्यासाठी क्लिक करा`],
    [/^(\d+)\s+Active Readings?$/i, (m, l) => l === "hi" ? `${m[1]} सक्रिय रीडिंग` : `${m[1]} सक्रिय नोंद`],
    [/^(\d+)\s+Archive Readings?$/i, (m, l) => l === "hi" ? `${m[1]} संग्रहीत रीडिंग` : `${m[1]} संग्रहित नोंद`],
    [/^(\d+)\s+Historical$/i, (m, l) => l === "hi" ? `${m[1]} ऐतिहासिक` : `${m[1]} ऐतिहासिक`],
    [/^(\d+)\s+Connected$/i, (m, l) => l === "hi" ? `${m[1]} जुड़ा` : `${m[1]} जोडलेले`],
    [/^0 Connected · (\d+)\s+Historical$/i, (m, l) => l === "hi" ? `0 जुड़ा · ${m[1]} ऐतिहासिक` : `0 जोडलेले · ${m[1]} ऐतिहासिक`],
    [/^(\d+)\s+Historical · 0 Connected · (\d+)\s+Scheduled$/i, (m, l) => l === "hi" ? `${m[1]} ऐतिहासिक · 0 जुड़ा · ${m[2]} निर्धारित` : `${m[1]} ऐतिहासिक · 0 जोडलेले · ${m[2]} नियोजित`],
    [/^Assessment for\s+(.+)$/i, (m, l) => l === "hi" ? `${m[1]} के लिए मूल्यांकन` : `${m[1]} साठी मूल्यमापन`],
    [/^([\d.]+)\s*(\S*)\s*\(Live\)$/i, (m, l) => l === "hi" ? `${m[1]} ${m[2]} (लाइव)` : `${m[1]} ${m[2]} (थेट)`],
    [/^(\d+)\s+Queued$/i, (m, l) => l === "hi" ? `${m[1]} कतार में` : `${m[1]} रांगेत`],
    [/^(\d+)%\s+Valid$/i, (m, l) => l === "hi" ? `${m[1]}% मान्य` : `${m[1]}% वैध`],
    [/^(\d+)\s+Gaps$/i, (m, l) => l === "hi" ? `${m[1]} अंतराल` : `${m[1]} त्रुटी`],
    [/^(\d+)\s+Stages$/i, (m, l) => l === "hi" ? `${m[1]} चरण` : `${m[1]} टप्पे`],
    [/^(\d+)\s+Record In Ledger$/i, (m, l) => l === "hi" ? `बही में ${m[1]} अभिलेख` : `नोंदवहीत ${m[1]} नोंद`],
    [/^(\d+)\s+Retrieved Record Available$/i, (m, l) => l === "hi" ? `${m[1]} प्राप्त अभिलेख उपलब्ध` : `${m[1]} प्राप्त नोंद उपलब्ध`],
    [/^(\d+)\s+Pending Sensor Deployment$/i, (m, l) => l === "hi" ? `${m[1]} लंबित सेंसर परिनियोजन` : `${m[1]} प्रलंबित सेन्सर तैनाती`],
    [/^●\s*(\d+)\s+Queued Offline$/i, (m, l) => l === "hi" ? `● ${m[1]} ऑफ़लाइन कतार में` : `● ${m[1]} ऑफलाइन रांगेत`],
    [/^(\d+)\s+queued offline$/i, (m, l) => l === "hi" ? `${m[1]} ऑफ़लाइन कतार में` : `${m[1]} ऑफलाइन रांगेत`],
    [/^(\d+)\s+Configured · (\d+)\s+Retrieved · Click to Focus$/i, (m, l) => l === "hi" ? `${m[1]} कॉन्फ़िगर · ${m[2]} प्राप्त · फ़ोकस करें` : `${m[1]} सज्ज · ${m[2]} प्राप्त · केंद्रित करा`],
    [/^(\d+)\s+Configured · Click to Focus$/i, (m, l) => l === "hi" ? `${m[1]} कॉन्फ़िगर · फ़ोकस करें` : `${m[1]} सज्ज · केंद्रित करा`],
    [/^(\d+)\s+Connected Station · (\d+)\s+Pending$/i, (m, l) => l === "hi" ? `${m[1]} जुड़ा स्टेशन · ${m[2]} लंबित` : `${m[1]} जोडलेले केंद्र · ${m[2]} प्रलंबित`],
    [/^\((\d+)\s+Station\)$/i, (m, l) => l === "hi" ? `(${m[1]} स्टेशन)` : `(${m[1]} केंद्र)`],
    [/^\((\d+)\s+Zones\)$/i, (m, l) => l === "hi" ? `(${m[1]} क्षेत्र)` : `(${m[1]} क्षेत्रे)`],
    [/^([\d.]+)\s+mm\s+\(Live Telemetry\)$/i, (m, l) => l === "hi" ? `${m[1]} मिमी (लाइव टेलीमेट्री)` : `${m[1]} मिमी (थेट टेलीमेट्री)`],
    [/^([\d.]+)\s+mm\s+\(Live Intake\)$/i, (m, l) => l === "hi" ? `${m[1]} मिमी (लाइव इनटेक)` : `${m[1]} मिमी (थेट इनटेक)`],
    [/^([\d.]+)%\s+Canopy Index \(Western Ghats Sector 4\)$/i, (m, l) => l === "hi" ? `${m[1]}% कैनोपी सूचकांक (पश्चिमी घाट सेक्टर 4)` : `${m[1]}% वृक्ष आच्छादन निर्देशांक (पश्चिम घाट विभाग 4)`],
    [/^([\d.]+)%\s+Overall \(Konkan:\s*([\d.]+)%\s*·\s*Vidarbha:\s*([\d.]+)%\)$/i, (m, l) => l === "hi" ? `कुल ${m[1]}% (कोंकण: ${m[2]}% · विदर्भ: ${m[3]}%)` : `एकूण ${m[1]}% (कोकण: ${m[2]}% · विदर्भ: ${m[3]}%)`],
    [/^(\d+)\s+min ago$/i, (m, l) => l === "hi" ? `${m[1]} मि. पहले` : `${m[1]} मि. पूर्वी`],
    [/^([\d.]+)\s+km away\s*·\s*(\d+)([mh]) ago$/i, (m, l) => {
      const unit = m[3].toLowerCase() === "h" ? (l === "hi" ? "घं" : "ता") : (l === "hi" ? "मि." : "मि.");
      return l === "hi" ? `${m[1]} किमी दूर · ${m[2]}${unit} पहले` : `${m[1]} किमी अंतरावर · ${m[2]}${unit} पूर्वी`;
    }],
    [/^(Nov|Dec|Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct)\s+(\d{4})(\s*\((W\d+)\)|\s*\(([^)]+)\))?$/i, (m, l) => {
      const key = m[1].charAt(0).toUpperCase() + m[1].slice(1, 3).toLowerCase();
      const mon = (PHRASES[key] && (l === "hi" ? PHRASES[key][0] : PHRASES[key][1])) || m[1];
      const suffix = m[3] ? ` ${m[3]}` : "";
      return `${mon} ${m[2]}${suffix}`;
    }],
    [/^Canonical Zone ([A-Z0-9-]+)\s*·\s*Regional Surveillance Location$/i, (m, l) => l === "hi" ? `कैनोनिकल क्षेत्र ${m[1]} · क्षेत्रीय निगरानी स्थान` : `कॅनॉनिकल क्षेत्र ${m[1]} · प्रादेशिक देखरेख ठिकाण`],
    [/^Observation ([A-Z0-9-]+) unresolved in MasterDB$/i, (m, l) => l === "hi" ? `अवलोकन ${m[1]} MasterDB में अनसुलझा` : `निरीक्षण ${m[1]} MasterDB मध्ये प्रलंबित`]
  ];

  const origTextMap = typeof WeakMap !== "undefined" ? new WeakMap() : null;
  const origAttrMap = typeof WeakMap !== "undefined" ? new WeakMap() : null;

  function translateText(raw, lang) {
    if (!raw || lang === "en") return raw;
    const normalized = raw.replace(/\s+/g, " ").trim();
    if (!normalized) return raw;

    const idx = lang === "hi" ? 0 : (lang === "mr" ? 1 : -1);
    if (idx < 0) return raw;

    let translated = null;
    if (Object.prototype.hasOwnProperty.call(PHRASES, normalized)) {
      translated = PHRASES[normalized][idx];
    } else {
      // Case-insensitive exact fallback (handles CSS uppercase / title differences)
      const lower = normalized.toLowerCase();
      const keys = Object.keys(PHRASES);
      for (let k = 0; k < keys.length; k++) {
        if (keys[k].toLowerCase() === lower) {
          translated = PHRASES[keys[k]][idx];
          break;
        }
      }
      if (!translated) {
        for (let i = 0; i < PATTERNS.length; i++) {
          const m = normalized.match(PATTERNS[i][0]);
          if (m) {
            translated = PATTERNS[i][1](m, lang);
            break;
          }
        }
      }
    }
    if (!translated) return raw;

    const leading = raw.match(/^\s*/)[0];
    const trailing = raw.match(/\s*$/)[0];
    return leading + translated + trailing;
  }

  function shouldSkipElement(el) {
    if (!el || el.nodeType !== 1) return false;
    const tag = el.tagName;
    if (tag === "SCRIPT" || tag === "STYLE" || tag === "NOSCRIPT" || tag === "TEXTAREA" || tag === "CODE" || tag === "PRE" || tag === "SVG") {
      return true;
    }
    if (el.id === "headerLangSwitcher" || el.id === "loginLangSwitcher" ||
        el.id === "rawEvidencePackBox" || el.id === "techRawDecisionJson" ||
        el.id === "replayProofLog" || el.id === "auditHashDisplay" ||
        el.id === "auditLatestRecordCode" || el.id === "pinnedOid" ||
        el.id === "pinnedCanonicalRecordId" || el.id === "decPolicyObsId" ||
        el.id === "decPolicyCrId" || el.id === "headerClockTime" || el.id === "headerClockDate") {
      return true;
    }
    if (el.classList && (el.classList.contains("raw-json-box") || el.classList.contains("leaflet-container"))) {
      return true;
    }
    if (el.hasAttribute && el.hasAttribute("data-i18n")) {
      return true;
    }
    return false;
  }

  function apply(rootNode, lang) {
    if (typeof document === "undefined" || !rootNode || !origTextMap) return;
    const scope = rootNode === document ? document.body : rootNode;
    if (!scope) return;

    // 1. Walk Text nodes
    const walker = document.createTreeWalker(
      scope,
      NodeFilter.SHOW_TEXT,
      {
        acceptNode: function (node) {
          if (!node.nodeValue || !node.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
          let cur = node.parentElement;
          while (cur && cur !== scope.parentElement) {
            if (shouldSkipElement(cur)) return NodeFilter.FILTER_REJECT;
            cur = cur.parentElement;
          }
          return NodeFilter.FILTER_ACCEPT;
        }
      }
    );

    const textNodes = [];
    let current;
    while ((current = walker.nextNode())) {
      textNodes.push(current);
    }

    for (let i = 0; i < textNodes.length; i++) {
      const node = textNodes[i];
      if (!origTextMap.has(node)) {
        origTextMap.set(node, node.nodeValue);
      }
      const orig = origTextMap.get(node);
      if (lang === "en") {
        if (node.nodeValue !== orig) node.nodeValue = orig;
      } else {
        const nextVal = translateText(orig, lang);
        if (nextVal !== node.nodeValue) node.nodeValue = nextVal;
      }
    }

    // 2. Placeholders & Titles & Aria-labels (for elements not managed by data-i18n-*)
    const attrTargets = scope.querySelectorAll("[placeholder], [title]");
    for (let i = 0; i < attrTargets.length; i++) {
      const el = attrTargets[i];
      if (shouldSkipElement(el) || el.closest("#headerLangSwitcher, #loginLangSwitcher, .leaflet-container")) {
        continue;
      }
      let store = origAttrMap.get(el);
      if (!store) {
        store = {};
        if (el.hasAttribute("placeholder") && !el.hasAttribute("data-i18n-placeholder")) {
          store.placeholder = el.getAttribute("placeholder");
        }
        if (el.hasAttribute("title") && !el.hasAttribute("data-i18n-title")) {
          store.title = el.getAttribute("title");
        }
        origAttrMap.set(el, store);
      }
      if (store.placeholder !== undefined) {
        el.setAttribute("placeholder", lang === "en" ? store.placeholder : translateText(store.placeholder, lang));
      }
      if (store.title !== undefined) {
        el.setAttribute("title", lang === "en" ? store.title : translateText(store.title, lang));
      }
    }
  }

  return {
    PHRASES,
    translateText,
    apply
  };
});
