import re
import tkinter as tk
import tkinter.font as tkfont
from tkinter import filedialog, messagebox
from difflib import SequenceMatcher
from datetime import datetime, timedelta

# HealAura is fully offline and uses only Python's standard library.
BG = "#080808"
PANEL = "#151515"
PANEL_2 = "#202020"
TEAL = "#42d9c4"
CYAN = "#72cfff"
WHITE = "#f5f5f5"
MUTED = "#aaaaaa"
GREEN = "#73e6b0"

LANGUAGE_MESSAGES = {
    "Japanese": {
        "language_changed": "表示言語を日本語に変更しました。健康情報の本文は英語で表示される場合があります。",
        "greeting": "こんにちは！今日はどのようなことを知りたいですか？",
        "thanks": "どういたしまして。お大事にしてください！",
        "emergency": "医療上の緊急事態の可能性があります。今すぐ UAE の救急車（998）に電話してください。近くの人に助けを求め、このプログラムの返答を待たないでください。",
        "wellbeing": "今、あなたは支援を受ける価値があります。保護者、信頼できる大人、または近くにいる人に伝え、その人と一緒にいてください。差し迫った危険がある場合は、UAE の救急車（998）に電話するか、付き添いの人と救急外来へ行ってください。",
        "fallback": "質問を確実に分類できませんでした。別の言葉で簡潔に入力するか、「topics」と入力して一覧をご覧ください。個別の症状については、医療従事者にご相談ください。",
        "english_notice": "健康情報の本文は現在英語で表示されます。",
    },
    "Spanish": {
        "language_changed": "El idioma de respuesta ahora es español. El contenido médico puede seguir apareciendo en inglés.",
        "greeting": "¡Hola! ¿Qué te gustaría entender hoy?",
        "thanks": "De nada. ¡Cuídate!",
        "emergency": "Esto podría ser una emergencia médica. Llama ahora al servicio de ambulancias de los EAU: 998. Pide ayuda a alguien cercano y no esperes a este programa.",
        "wellbeing": "Mereces recibir apoyo ahora. Cuéntaselo a un adulto de confianza o a alguien cercano y quédate con esa persona. Si estás en peligro inmediato, llama al 998 o acude a urgencias acompañado.",
        "fallback": "No pude identificar la consulta con suficiente seguridad. Prueba con palabras más claras o escribe «topics» para ver los temas. Para síntomas personales, consulta a un profesional sanitario.",
        "english_notice": "La información de salud que aparece a continuación está actualmente en inglés.",
    },
    "French": {
        "language_changed": "La langue des réponses est maintenant le français. Le contenu médical peut rester en anglais.",
        "greeting": "Bonjour ! Que souhaitez-vous comprendre aujourd’hui ?",
        "thanks": "Avec plaisir. Prenez soin de vous !",
        "emergency": "Il peut s’agir d’une urgence médicale. Appelez immédiatement les services d’ambulance des EAU au 998. Demandez de l’aide à une personne proche et n’attendez pas la réponse de ce programme.",
        "wellbeing": "Vous méritez d’être aidé(e) maintenant. Parlez-en à un adulte de confiance ou à une personne proche et restez avec elle. En cas de danger immédiat, appelez le 998 ou rendez-vous aux urgences accompagné(e).",
        "fallback": "Je n’ai pas pu comprendre la demande avec suffisamment de certitude. Essayez des mots plus précis ou saisissez « topics » pour parcourir les sujets. Pour des symptômes personnels, consultez un professionnel de santé.",
        "english_notice": "Le contenu médical ci-dessous est actuellement disponible en anglais.",
    },
    "Arabic": {
        "language_changed": "تم تغيير لغة الردود إلى العربية. قد يظل المحتوى الصحي باللغة الإنجليزية.",
        "greeting": "مرحباً! كيف يمكنني مساعدتك اليوم؟",
        "thanks": "على الرحب والسعة. نتمنى لك دوام الصحة!",
        "emergency": "قد تكون هذه حالة طبية طارئة. اتصل بالإسعاف في الإمارات على الرقم 998 الآن. اطلب المساعدة من شخص قريب ولا تنتظر رد هذا البرنامج.",
        "wellbeing": "أنت تستحق الدعم الآن. أخبر شخصاً بالغاً تثق به أو شخصاً قريباً منك، وابقَ معه. إذا كنت في خطر فوري، اتصل بالإسعاف على 998 أو اذهب إلى قسم الطوارئ برفقة شخص تثق به.",
        "fallback": "لم أتمكن من تحديد السؤال بثقة. جرّب كلمات أوضح أو اكتب «topics» لاستعراض المواضيع. للأعراض الشخصية، تواصل مع مختص رعاية صحية.",
        "english_notice": "المعلومات الصحية التالية متاحة حالياً باللغة الإنجليزية.",
    },
    "Hindi": {
        "language_changed": "जवाबों की भाषा हिंदी कर दी गई है। स्वास्थ्य जानकारी की सामग्री अंग्रेज़ी में हो सकती है।",
        "greeting": "नमस्ते! आज आप किस बारे में जानकारी चाहते हैं?",
        "thanks": "आपका स्वागत है। अपना ध्यान रखें!",
        "emergency": "यह चिकित्सा आपातकाल हो सकता है। UAE एम्बुलेंस सेवा को अभी 998 पर कॉल करें। पास के किसी व्यक्ति से मदद लें और इस प्रोग्राम के जवाब का इंतज़ार न करें।",
        "wellbeing": "आप अभी सहायता पाने के योग्य हैं। किसी भरोसेमंद वयस्क या पास के व्यक्ति को बताएं और उनके साथ रहें। यदि आप तुरंत खतरे में हैं, तो 998 पर कॉल करें या किसी के साथ आपातकालीन विभाग जाएं।",
        "fallback": "मैं इस सवाल को भरोसे के साथ समझ नहीं पाया। अधिक स्पष्ट शब्दों में पूछें या विषयों की सूची के लिए «topics» लिखें। व्यक्तिगत लक्षणों के लिए स्वास्थ्य विशेषज्ञ से बात करें।",
        "english_notice": "नीचे दी गई स्वास्थ्य जानकारी फिलहाल अंग्रेज़ी में है।",
    },
}
LANGUAGES = ("English", *LANGUAGE_MESSAGES.keys())

EMERGENCY_LOCATIONS = {
    "UAE (Dubai)": ("UAE", "998"),
    "United States / Canada": ("US/Canada", "911"),
    "United Kingdom": ("UK", "999"),
    "European Union": ("EU", "112"),
    "Australia": ("Australia", "000"),
    "India": ("India", "112"),
    "Japan": ("Japan", "119"),
}

# Interface translations. Medical library text remains in its original English.
UI_TEXT = {
    "English": {
        "window": "HealAura Dubai | Offline Health Information",
        "badge": "DUBAI  /  OFFLINE", "hero": "Your health, understood.",
        "subtitle": "Ask a general question. Get clear, Dubai-aware information.",
        "language": "LANGUAGE", "quick": "QUICK ACCESS", "contacts": "DUBAI / UAE CONTACTS",
        "heat": "HEAT SAFETY", "dehydration": "DEHYDRATION", "dust": "DUST STORMS",
        "asthma": "ASTHMA", "topics": "BROWSE TOPICS", "uae": "UAE CONTACTS",
        "ambulance": "AMBULANCE", "police": "POLICE", "fire": "CIVIL DEFENCE / FIRE",
        "dha": "DHA ENQUIRIES", "contact_note": "DHA is not an emergency line.\nFor urgent medical danger, call 998.\n\nGeneral education only; not a replacement for a clinician.",
        "footer": "OFFLINE PYTHON ENGINE  •  NO DOWNLOADS  •  NO API KEYS",
        "show_menu": "Show menu", "hide_menu": "Hide menu",
        "switch_touch": "Switch to touch", "exit_touch": "Exit touch mode",
        "chat_clear": "Clear chat", "chat_save": "Save chat", "chat_recent": "Recent",
        "ask": "ASK  ➜", "ask_touch": "ASK",
    },
    "Japanese": {
        "window": "HealAura Dubai | オフライン健康情報", "badge": "ドバイ  /  オフライン",
        "hero": "健康について、わかりやすく。", "subtitle": "一般的な質問に、ドバイに配慮した情報をお答えします。",
        "language": "言語", "quick": "クイックアクセス", "contacts": "ドバイ / UAE の連絡先",
        "heat": "暑さ対策", "dehydration": "脱水", "dust": "砂じんへの備え", "asthma": "ぜんそく",
        "topics": "健康トピック一覧", "uae": "UAE の連絡先", "ambulance": "救急車", "police": "警察",
        "fire": "消防・民間防衛", "dha": "DHA 問い合わせ", "contact_note": "DHA は緊急窓口ではありません。\n緊急時は 998 に電話してください。\n\n一般的な情報です。医療従事者の代わりにはなりません。",
        "footer": "オフラインで動作  •  ダウンロード不要  •  API キー不要",
        "show_menu": "メニューを表示", "hide_menu": "メニューを隠す",
        "switch_touch": "タッチ操作に切替", "exit_touch": "タッチモードを終了",
        "chat_clear": "チャットを消去", "chat_save": "チャットを保存", "chat_recent": "最近",
        "ask": "質問 ➜", "ask_touch": "質問",
    },
    "Spanish": {
        "window": "HealAura Dubai | Información de salud sin conexión", "badge": "DUBÁI  /  SIN CONEXIÓN",
        "hero": "Tu salud, más clara.", "subtitle": "Haz una pregunta general y recibe información útil para Dubái.",
        "language": "IDIOMA", "quick": "ACCESO RÁPIDO", "contacts": "CONTACTOS DE DUBÁI / EAU",
        "heat": "SEGURIDAD CONTRA EL CALOR", "dehydration": "DESHIDRATACIÓN", "dust": "TORMENTAS DE POLVO",
        "asthma": "ASMA", "topics": "VER TEMAS", "uae": "CONTACTOS DE EAU", "ambulance": "AMBULANCIA",
        "police": "POLICÍA", "fire": "DEFENSA CIVIL / BOMBEROS", "dha": "CONSULTAS DHA",
        "contact_note": "DHA no es un servicio de emergencia.\nAnte una emergencia médica, llama al 998.\n\nInformación general; no sustituye a un profesional sanitario.",
        "footer": "PYTHON SIN CONEXIÓN  •  SIN DESCARGAS  •  SIN CLAVES API",
        "show_menu": "Mostrar menú", "hide_menu": "Ocultar menú", "switch_touch": "Cambiar a modo táctil",
        "exit_touch": "Salir del modo táctil", "chat_clear": "Borrar chat", "chat_save": "Guardar chat",
        "chat_recent": "Recientes", "ask": "PREGUNTAR ➜", "ask_touch": "PREGUNTAR",
    },
    "French": {
        "window": "HealAura Dubai | Informations santé hors ligne", "badge": "DUBAÏ  /  HORS LIGNE",
        "hero": "Mieux comprendre votre santé.", "subtitle": "Posez une question générale et obtenez des informations adaptées à Dubaï.",
        "language": "LANGUE", "quick": "ACCÈS RAPIDE", "contacts": "CONTACTS DUBAÏ / EAU",
        "heat": "PRÉVENTION DE LA CHALEUR", "dehydration": "DÉSHYDRATATION", "dust": "TEMPÊTES DE POUSSIÈRE",
        "asthma": "ASTHME", "topics": "PARCOURIR LES SUJETS", "uae": "CONTACTS DES EAU",
        "ambulance": "AMBULANCE", "police": "POLICE", "fire": "DÉFENSE CIVILE / POMPIERS", "dha": "RENSEIGNEMENTS DHA",
        "contact_note": "La DHA n’est pas un service d’urgence.\nEn cas d’urgence médicale, appelez le 998.\n\nInformations générales, sans remplacer un professionnel de santé.",
        "footer": "PYTHON HORS LIGNE  •  AUCUN TÉLÉCHARGEMENT  •  AUCUNE CLÉ API",
        "show_menu": "Afficher le menu", "hide_menu": "Masquer le menu", "switch_touch": "Mode tactile",
        "exit_touch": "Quitter le mode tactile", "chat_clear": "Effacer le chat", "chat_save": "Enregistrer le chat",
        "chat_recent": "Récents", "ask": "DEMANDER ➜", "ask_touch": "DEMANDER",
    },
    "Arabic": {
        "window": "HealAura Dubai | معلومات صحية دون اتصال", "badge": "دبي  /  دون اتصال",
        "hero": "افهم صحتك بشكل أفضل.", "subtitle": "اطرح سؤالاً عاماً واحصل على معلومات تراعي دبي.",
        "language": "اللغة", "quick": "وصول سريع", "contacts": "جهات الاتصال في دبي / الإمارات",
        "heat": "السلامة من الحر", "dehydration": "الجفاف", "dust": "العواصف الترابية", "asthma": "الربو",
        "topics": "تصفح المواضيع", "uae": "جهات اتصال الإمارات", "ambulance": "الإسعاف", "police": "الشرطة",
        "fire": "الدفاع المدني / الإطفاء", "dha": "استفسارات هيئة الصحة بدبي",
        "contact_note": "هيئة الصحة بدبي ليست جهة طوارئ.\nللطوارئ الطبية اتصل بالرقم 998.\n\nمعلومات عامة فقط، ولا تغني عن مختص الرعاية الصحية.",
        "footer": "يعمل دون اتصال  •  دون تنزيلات  •  دون مفاتيح API",
        "show_menu": "إظهار القائمة", "hide_menu": "إخفاء القائمة", "switch_touch": "التبديل إلى اللمس",
        "exit_touch": "إنهاء وضع اللمس", "chat_clear": "مسح المحادثة", "chat_save": "حفظ المحادثة",
        "chat_recent": "الأخيرة", "ask": "اسأل ➜", "ask_touch": "اسأل",
    },
    "Hindi": {
        "window": "HealAura Dubai | ऑफ़लाइन स्वास्थ्य जानकारी", "badge": "दुबई  /  ऑफ़लाइन",
        "hero": "अपनी सेहत को बेहतर समझें।", "subtitle": "सामान्य सवाल पूछें और दुबई के लिए उपयोगी जानकारी पाएं।",
        "language": "भाषा", "quick": "त्वरित पहुँच", "contacts": "दुबई / UAE संपर्क",
        "heat": "गर्मी से सुरक्षा", "dehydration": "निर्जलीकरण", "dust": "धूल भरी आंधी", "asthma": "अस्थमा",
        "topics": "विषय देखें", "uae": "UAE संपर्क", "ambulance": "एम्बुलेंस", "police": "पुलिस",
        "fire": "सिविल डिफेन्स / अग्निशमन", "dha": "DHA पूछताछ",
        "contact_note": "DHA आपातकालीन सेवा नहीं है।\nचिकित्सा आपात स्थिति में 998 पर कॉल करें।\n\nयह सामान्य जानकारी है, स्वास्थ्य विशेषज्ञ का विकल्प नहीं।",
        "footer": "ऑफ़लाइन Python  •  डाउनलोड नहीं  •  API कुंजी नहीं",
        "show_menu": "मेनू दिखाएं", "hide_menu": "मेनू छिपाएं", "switch_touch": "टच मोड पर जाएं",
        "exit_touch": "टच मोड बंद करें", "chat_clear": "चैट साफ़ करें", "chat_save": "चैट सहेजें",
        "chat_recent": "हाल के", "ask": "पूछें ➜", "ask_touch": "पूछें",
    },
}

TOPICS = [
    ("Common cold", "Respiratory", "cold runny nose sneezing blocked nose cough",
     "A common viral infection that can cause a runny nose, congestion, sneezing and cough.",
     "Rest, drink fluids and reduce close contact while unwell.",
     "Seek medical advice for breathing difficulty, chest pain, dehydration or severe or worsening symptoms."),
    ("Influenza (flu)", "Respiratory", "flu influenza fever chills body aches cough",
     "A viral respiratory illness that can cause fever, aches, tiredness and cough.",
     "Rest, drink fluids and avoid close contact with others while ill.",
     "Get prompt care for breathing difficulty, chest pain, confusion or dehydration."),
    ("Fever", "General", "fever temperature chills hot",
     "A raised body temperature is often a sign of infection or inflammation.",
     "Rest, drink fluids and avoid overheating. Monitor how you feel.",
     "Urgent assessment is needed for confusion, seizure, stiff neck, breathing difficulty or a very unwell child."),
    ("Sore throat", "Respiratory", "sore throat swallowing tonsils",
     "A sore throat can be caused by viruses, irritation, dryness or sometimes bacteria.",
     "Drink fluids, rest your voice and try warm drinks if comfortable.",
     "Seek urgent care for difficulty breathing or swallowing, drooling or rapidly worsening symptoms."),
    ("Headache", "Neurology", "headache head pain tension",
     "Headaches have many possible causes, including tension, dehydration, infection and migraine.",
     "Rest somewhere quiet, drink water and note possible triggers.",
     "Get urgent help for a sudden extremely severe headache, weakness, confusion, fainting or stiff neck."),
    ("Migraine", "Neurology", "migraine one sided headache light sensitivity nausea aura",
     "Migraine can cause recurring head pain, nausea and sensitivity to light or sound.",
     "Rest in a quiet dim room and keep track of possible triggers.",
     "Seek urgent care for a new or unusual severe headache, weakness, speech difficulty or vision changes."),
    ("Dehydration", "General", "dehydration thirsty dark urine dry mouth weakness fluids",
     "Dehydration happens when the body loses more fluid than it takes in. Heat and outdoor activity can increase fluid loss.",
     "Take small, regular sips of water. Oral rehydration solution may help replace fluid and salts.",
     "Urgent care is needed for confusion, fainting, inability to drink or very little urine."),
    ("Asthma", "Respiratory", "asthma wheezing inhaler breathless chest tightness",
     "Asthma can cause episodes of wheezing, coughing and breathing difficulty.",
     "Follow the person's prescribed asthma action plan and avoid known triggers.",
     "Call emergency services for severe breathing difficulty, blue or grey lips, or if prescribed reliever treatment is not helping as directed."),
    ("Heat exhaustion", "Climate", "heat exhaustion hot dizzy sweating weakness summer",
     "Heat exhaustion can happen when the body overheats. Hot weather and humidity increase risk.",
     "Move to a cool place, loosen extra clothing, cool the skin and sip water if fully alert.",
     "Confusion, collapse or seizure may indicate heat stroke: call emergency services immediately and begin cooling."),
    ("Heat stroke", "Emergency", "heatstroke heat stroke confusion collapse very hot",
     "Heat stroke is a life-threatening overheating emergency.",
     "Call emergency services immediately. Move to a cooler place and cool the person with cool water or wet cloths while waiting.",
     "Emergency now. Do not delay for an online response."),
    ("Hypothermia", "Emergency", "hypothermia cold exposure low body temperature shivering confusion",
     "Hypothermia is a dangerous drop in body temperature, often after prolonged exposure to cold or wet conditions.",
     "Move the person to a warm, dry place, remove wet clothing and cover them with dry layers or blankets. Warm the centre of the body gently. Do not use direct intense heat or give anything to eat or drink if they are drowsy or unconscious.",
     "Call emergency services immediately for suspected hypothermia, especially with confusion, slurred speech, unusual drowsiness, poor coordination, or slow or shallow breathing. Handle the person gently and do not wait for this program."),
    ("Dust irritation and allergy", "Allergy", "dust sand allergy sneezing itchy eyes runny nose",
     "Dust and sand can irritate the nose, eyes and airways and may trigger allergies or asthma.",
     "Reduce dust exposure, keep windows closed during dusty conditions and rinse with clean water or saline as appropriate.",
     "Seek urgent help for wheezing, chest tightness or trouble breathing."),
    ("Food allergy", "Allergy", "food allergy hives swelling itching reaction",
     "Food allergies can cause symptoms ranging from itching or hives to a severe whole-body reaction.",
     "Avoid the suspected trigger until assessed and tell a trusted adult or clinician about the reaction.",
     "Tongue or throat swelling, breathing trouble or faintness can be anaphylaxis: use prescribed emergency medicine if available and call emergency services."),
    ("Anaphylaxis", "Emergency", "anaphylaxis severe allergy throat swelling tongue breathing",
     "Anaphylaxis is a severe, rapidly developing allergic emergency.",
     "Use the person's prescribed adrenaline auto-injector immediately if available; do not make them stand or walk.",
     "Call emergency services immediately even if symptoms improve."),
    ("Stomach ache", "Digestive", "stomach ache abdominal pain belly cramps",
     "Abdominal pain can have many causes, from indigestion to conditions needing urgent assessment.",
     "Rest, sip fluids and note where the pain is and when it began. Avoid guessing the cause.",
     "Urgent care for severe or worsening pain, a hard or swollen abdomen, fainting, or blood in vomit or stool."),
    ("Diarrhoea", "Digestive", "diarrhea diarrhoea loose stool watery motions",
     "Diarrhoea causes frequent loose or watery stools and can lead to dehydration.",
     "Drink fluids; oral rehydration solution can replace lost water and salts.",
     "Seek care for blood in stool, severe pain, dehydration, high fever or symptoms that persist."),
    ("Nausea and vomiting", "Digestive", "nausea vomiting vomit sick queasy",
     "Nausea and vomiting can occur with infections, food-related illness, migraine and other conditions.",
     "Take small, frequent sips of fluid; avoid large meals until settled.",
     "Urgent help for blood or green vomit, severe pain, confusion or signs of dehydration."),
    ("Back pain", "Musculoskeletal", "back pain lower back spine strain",
     "Back pain can follow muscle strain, posture or other causes.",
     "Avoid movements that worsen pain; gentle everyday movement may help if comfortable.",
     "Urgent assessment for new leg weakness, numbness around the groin, or loss of bladder or bowel control."),
    ("Minor burn", "First aid", "burn scald hot water kitchen",
     "A minor burn affects the skin after contact with heat or a hot liquid.",
     "Cool the area under cool running water for 20 minutes. Do not apply ice, butter or creams.",
     "Get urgent help for large, deep, chemical or electrical burns, or burns to the face, hands, genitals or major joints."),
    ("Minor cut", "First aid", "cut scrape wound bleeding",
     "Small cuts can often be managed with basic first aid.",
     "Apply gentle pressure with clean material, rinse with clean running water and cover with a clean dressing.",
     "Seek care if bleeding will not stop, the wound is deep, there is an embedded object or infection develops."),
    ("Nosebleed", "First aid", "nosebleed blood nose",
     "Nosebleeds are common and often stop with simple first aid.",
     "Sit leaning forward and pinch the soft part of the nose continuously for 10 to 15 minutes; breathe through the mouth.",
     "Seek urgent help for heavy bleeding, faintness, injury or bleeding that does not stop after sustained pressure."),
    ("Dizziness", "General", "dizziness dizzy lightheaded vertigo balance",
     "Dizziness can mean lightheadedness or a spinning sensation and has many possible causes.",
     "Sit or lie somewhere safe and avoid driving until it passes.",
     "Emergency help for fainting, chest pain, severe headache, weakness, speech difficulty or trouble walking."),
    ("Allergic rhinitis", "Allergy", "hay fever allergic rhinitis pollen sneezing",
     "Allergic rhinitis can cause sneezing, itchy eyes and a runny or blocked nose.",
     "Reduce exposure to triggers and discuss options with a pharmacist or clinician.",
     "Breathing difficulty or throat or tongue swelling is an emergency."),
    ("Healthy hydration", "Prevention", "water hydration drink fluids thirsty",
     "Hydration needs vary with activity, climate, age and health.",
     "Drink regularly, especially during hot or humid weather and outdoor activity. Follow any fluid limits prescribed by your clinician.",
     "Confusion, fainting or inability to drink needs urgent assessment."),
    ("Outdoor heat safety", "Prevention", "outdoor heat safety hot weather exercise work sun",
     "Hot weather and humidity can increase the risk of heat illness.",
     "Prefer cooler parts of the day, take breaks in shade or air conditioning, and drink fluids regularly.",
     "Stop activity and seek help if you feel faint, confused, unusually weak or unwell. Confusion or collapse in the heat is an emergency."),
    ("Dust storm precautions", "Climate", "dust storm sandstorm dusty weather air quality",
     "Wind-blown dust and sand can irritate the eyes and airways, especially for people with asthma or allergies.",
     "Reduce time outdoors during dusty conditions and follow local weather and public-health advisories.",
     "Get urgent help for severe breathing difficulty, worsening chest tightness or blue or grey lips."),
    ("Heart attack warning signs", "Emergency", "heart attack cardiac emergency chest pressure",
     "A heart attack is a medical emergency. Warning signs can include chest pressure, breathlessness, sweating, nausea or discomfort in the arm, back, neck or jaw.",
     "If a heart attack is suspected, call UAE ambulance services at 998 immediately. Do not drive yourself.",
     "Emergency now. Do not wait for symptoms to pass or rely on this program."),
    ("Stroke warning signs", "Emergency", "stroke face drooping arm weakness speech sudden vision",
     "A stroke is a medical emergency. Warning signs can include sudden facial drooping, one-sided weakness, speech difficulty, vision changes or loss of balance.",
     "Call UAE ambulance services at 998 immediately. Note when symptoms started.",
     "Emergency now, even if symptoms improve. Do not wait for an online response."),
    ("Stress", "Wellbeing", "stress overwhelmed pressure",
     "Stress is the body's response to demands and can affect mood, sleep and concentration.",
     "Try breaking tasks into smaller steps, taking a short pause and speaking with someone trusted.",
     "Seek professional support if stress feels unmanageable or disrupts daily life."),
    ("Anxiety", "Wellbeing", "anxiety anxious worry panic nervous",
     "Anxiety can involve persistent worry, tension or episodes of intense fear.",
     "Try grounding and talking with a trusted person. Breathe slowly and comfortably if that feels helpful.",
     "A professional can help if anxiety is persistent, intense or interfering with everyday activities."),
    ("Low mood", "Wellbeing", "sad low mood depression hopeless",
     "Low mood can happen for many reasons; persistent symptoms deserve support.",
     "Talk with someone you trust and keep manageable routines such as meals, rest and gentle activity.",
     "If you may be in immediate danger or cannot stay safe, tell a trusted person now and contact local emergency support."),
]


def words(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def is_greeting_query(text):
    tokens = words(text)
    greetings = {
        "hello", "hey", "hi", "hiya", "howdy", "hola", "bonjour",
        "marhaba", "ahlan", "salam", "salaam", "namaste",
        "konichiwa", "konnichiwa", "ohayo", "ohayou",
        "assalamualaikum", "assalamu", "alaikum",
    }
    allowed = greetings | {
        "there", "good", "morning", "afternoon", "evening",
        "everyone", "all", "friend", "friends",
    }
    return bool(tokens) and any(token in greetings for token in tokens) and all(
        token in allowed for token in tokens
    )


def is_thanks_query(text):
    tokens = words(text)
    markers = {"thank", "thanks", "thx", "appreciate"}
    allowed = markers | {"you", "so", "much", "a", "lot", "very", "kind", "it"}
    return bool(tokens) and any(token in markers for token in tokens) and all(
        token in allowed for token in tokens
    )


def is_polite_help_query(text):
    tokens = ["please" if token == "pls" else token for token in words(text)]
    allowed = {
        "please", "help", "assist", "kindly", "you", "can", "could",
        "would", "will", "me", "a", "little", "with", "this",
    }
    return bool(tokens) and "please" in tokens and all(
        token in allowed for token in tokens
    ) and ("help" in tokens or len(tokens) == 1)


def general_response(text):
    """Answer a few simple offline conversation and arithmetic questions."""
    normalized = " ".join(words(text))
    math_text = text.lower().strip().replace("−", "-").replace("×", "*").replace("÷", "/")
    if "cristiano ronaldo" in normalized:
        return "Cristiano Ronaldo is a legendary footballer—and, of course, the GOAT!"
    if normalized in {"how are you", "how are you doing", "how do you do"}:
        return "I'm here and ready to help. What would you like to ask?"
    if normalized in {"who are you", "what are you", "what is your name", "whats your name"}:
        return "I'm HealAura, an offline assistant for general health information and simple questions."
    if normalized in {"what can you do", "what do you do", "can you help me"}:
        return "I can explain general health topics, share basic safety information, and answer a few simple questions. I can't diagnose or replace a healthcare professional."
    if normalized in {"what is the weather", "whats the weather", "will it rain"}:
        return "I can't check live weather while offline. Please check a local weather forecast for current conditions."

    expression = re.fullmatch(
        r"(?:what\s+is\s+)?(-?\d+(?:\.\d+)?)\s*"
        r"(multiplied\s+by|divided\s+by|plus|minus|times|\+|-|\*|/)\s*"
        r"(-?\d+(?:\.\d+)?)",
        math_text,
    )
    if expression:
        left, operator, right = expression.groups()
        first, second = float(left), float(right)
        if operator in {"plus", "+"}:
            answer = first + second
        elif operator in {"minus", "-"}:
            answer = first - second
        elif operator in {"times", "*", "multiplied by"}:
            answer = first * second
        elif second == 0:
            return "Division by zero isn't defined."
        else:
            answer = first / second
        result = f"{answer:g}"
        return f"{left} {operator} {right} = {result}."
    return None


def is_negated(text, phrase):
    return re.search(
        r"\b(?:no|not|not having|without|denies|don't have|dont have|do not have|doesn't have|does not have|no signs of)\s+(?:any\s+)?" + re.escape(phrase) + r"\b",
        text,
    ) is not None


QUERY_STOPWORDS = {
    "a", "an", "the", "i", "im", "ive", "my", "me", "we", "our", "you",
    "is", "are", "was", "were", "be", "been", "being", "do", "does", "did",
    "have", "has", "had", "can", "could", "would", "should", "please", "help",
    "what", "why", "how", "when", "where", "explain", "tell", "about", "information",
    "and", "or", "but", "for", "of", "to", "in", "on", "with", "from", "me",
    "this", "that", "it", "feel", "feeling", "think", "think", "am", "symptoms",
}
QUERY_SYNONYMS = {
    "tummy": "stomach", "belly": "stomach", "bellyache": "stomach",
    "stomachache": "stomach", "ache": "pain", "hurts": "pain",
    "hurt": "pain", "sore": "pain", "queasy": "nausea", "throwing": "vomiting",
    "threw": "vomiting", "puking": "vomiting", "puke": "vomiting",
    "blocked": "congestion", "stuffy": "congestion", "sneezes": "sneezing",
    "hayfever": "allergy", "hay": "allergy", "feverish": "fever",
    "dizzy": "dizziness", "lightheaded": "dizziness", "tiredness": "tired",
    "rash": "rash", "burnt": "burn", "sunburnt": "sunburn",
    "insomnia": "sleep", "panic": "anxiety", "worried": "anxiety",
    "heartburn": "reflux", "acid": "reflux", "covid19": "covid",
    "flu": "influenza", "breathless": "breathing",
}
NEGATED_SYMPTOMS = (
    "shortness of breath", "trouble breathing", "difficulty breathing",
    "chest pain", "back pain", "headache", "sore throat", "stomach ache",
    "fever", "dizziness", "wheezing", "asthma", "migraine", "allergy",
    "dehydration", "cough", "vomiting", "diarrhoea", "diarrhea", "rash",
    "nausea", "heartburn", "weakness",
)


def topic_terms(text):
    for symptom in NEGATED_SYMPTOMS:
        pattern = (r"\b(?:no|not|not having|without|denies|don't have|dont have|"
                   r"do not have|doesn't have|does not have|no signs of)\s+(?:any\s+)?"
                   + re.escape(symptom) + r"\b")
        text = re.sub(pattern, " ", text, flags=re.IGNORECASE)
    result = set()
    for word in words(text):
        if len(word) < 3 or word in QUERY_STOPWORDS:
            continue
        result.add(QUERY_SYNONYMS.get(word, word))
    return result


def spelling_match(word, candidate):
    """Match exact words, common single typos, and close longer misspellings."""
    if word == candidate:
        return True
    if min(len(word), len(candidate)) < 5:
        return False

    if abs(len(word) - len(candidate)) <= 1:
        if len(word) == len(candidate):
            differences = [i for i, (a, b) in enumerate(zip(word, candidate)) if a != b]
            if len(differences) <= 1:
                return True
            if (len(differences) == 2 and differences[1] == differences[0] + 1
                    and word[differences[0]] == candidate[differences[1]]
                    and word[differences[1]] == candidate[differences[0]]):
                return True
        else:
            shorter, longer = sorted((word, candidate), key=len)
            i = j = edits = 0
            while i < len(shorter) and j < len(longer):
                if shorter[i] == longer[j]:
                    i += 1
                    j += 1
                else:
                    edits += 1
                    j += 1
                    if edits > 1:
                        break
            edits += len(longer) - j
            if edits <= 1:
                return True

    # Avoid treating unrelated short words as a typo; longer words can use
    # a conservative similarity threshold after the one-edit checks above.
    return (min(len(word), len(candidate)) >= 7 and
            SequenceMatcher(None, word, candidate).ratio() >= 0.88)


def follow_up_response(question, topic):
    """Answer common follow-ups in context of the most recent health topic."""
    normalized = " ".join(words(question))
    name, _category, _keywords, overview, care, seek = topic

    if any(phrase in normalized for phrase in (
        "when should i seek", "when do i need help", "when to get help",
        "when should i get help", "warning signs", "when is it serious",
    )):
        return (f"For {name.lower()}, get medical help if: {seek}\n\n"
                "If symptoms feel severe or you are worried, contact a qualified healthcare professional.")

    if any(phrase in normalized for phrase in (
        "what should i do", "what can i do", "how can i manage",
        "how do i manage", "what helps", "how to manage",
    )):
        return (f"For {name.lower()}, some general steps are: {care}\n\n"
                f"Keep in mind: {seek} This is general information, not a personal treatment plan.")

    if any(phrase in normalized for phrase in (
        "tell me more", "explain that", "what is that", "more about",
        "can you explain", "why does this happen",
    )):
        return (f"Sure. {overview}\n\n"
                f"A general step that may help is: {care}\n\n"
                "Would you like to hear about self-care or when to seek help?")

    return None


def health_response(query):
    text = query.lower().strip()
    if not text:
        return "Type a question or choose a quick-access topic."

    # Normalize punctuation in safety checks so hyphens or extra punctuation
    # don't hide urgent phrases such as "can't-breathe".
    safety_text = re.sub(r"[^a-z0-9']+", " ", text).strip()

    if text in {"dubai", "contacts", "emergency", "emergency contacts", "dubai emergency contacts", "uae emergency contacts"}:
        return ("DUBAI / UAE CONTACTS\n\nAmbulance (medical emergency): 998\n"
                "Police: 999\nCivil Defence / Fire: 997\nDHA general enquiries: 800 342\n\n"
                "DHA is not an emergency service. For immediate medical danger, call 998.")

    educational = any(p in safety_text for p in ("what is ", "what are ", "explain ", "define ", "tell me about ", "information about "))
    critical = (
        "can't breathe", "cant breathe", "cannot breathe", "not breathing",
        "difficulty breathing", "trouble breathing", "shortness of breath",
        "unconscious", "not waking", "not responding", "severe bleeding",
        "bleeding heavily", "face drooping", "slurred speech", "one sided weakness",
        "one-sided weakness", "throat swelling", "tongue swelling", "blue lips",
        "grey lips", "gray lips", "heart attack", "stroke symptoms", "anaphylaxis",
        "seizure", "overdose", "heat stroke", "heatstroke", "severe allergic reaction",
    )
    current_context = (
        "i have", "i'm having", "im having", "right now", "happening now",
        "someone is", "someone has", "my dad", "my mum", "my mom",
        "my father", "my mother", "my friend", "my brother", "my sister",
        "my child", "my son", "my daughter", "is having", "started just now",
    )
    urgent_context = not educational or any(context in safety_text for context in current_context)
    if any(sign in safety_text and not is_negated(safety_text, sign) for sign in critical):
        if urgent_context:
            return ("URGENT MEDICAL SAFETY MESSAGE\n\nThis could be a medical emergency. "
                    "Call UAE ambulance services at 998 now. Ask someone nearby to help. "
                    "Do not wait for this program.")

    poison_signs = ("poisoning", "poisoned", "swallowed poison", "ingested poison",
                    "chemical poisoning", "poison exposure")
    poison_query = safety_text.replace("food poisoning", "")
    if any(sign in poison_query for sign in poison_signs) and urgent_context:
        return ("URGENT MEDICAL SAFETY MESSAGE\n\nThis could be a medical emergency. "
                "Call UAE ambulance services at 998 now. Ask someone nearby to help. "
                "Do not wait for this program.")

    if "chest pain" in safety_text and not is_negated(safety_text, "chest pain") and not educational:
        return ("URGENT MEDICAL SAFETY MESSAGE\n\nChest pain can be serious. If it is severe, new, "
                "or accompanied by breathlessness, sweating, faintness or nausea, call UAE ambulance services at 998 now.")

    if any(term in safety_text for term in ("suicid", "kill myself", "hurt myself", "self harm", "self-harm", "end my life", "harm myself")):
        return ("You deserve support right now. Please tell a trusted adult or someone nearby, "
                "and stay with them. If you may be in immediate danger, call UAE ambulance services at 998 "
                "or go to an emergency department with support.")

    if text in {"topics", "list topics", "browse topics"}:
        return "HEALTH INFORMATION LIBRARY\n\n" + "\n".join(f"• {topic[0]} — {topic[1]}" for topic in TOPICS)
    if text == "help":
        return "Ask about a health topic, for example:\n• dehydration\n• asthma\n• heat safety\n• dust storms\n\nCommands: topics, dubai, history, clear, help"
    if is_greeting_query(text):
        return "Hello! What would you like help understanding today?"
    if is_thanks_query(text):
        return "You're welcome. Stay well!"
    if is_polite_help_query(text):
        return "Of course—I'm here to help. Ask about a health topic or try a simple general question."
    general_answer = general_response(text)
    if general_answer:
        return general_answer
    if "insurance" in words(text) or "coverage" in words(text):
        return ("Health-insurance benefits differ by policy. Check your insurer's member card or contact the insurer "
                "before a routine appointment. Do not delay emergency care while checking insurance details.")
    if any(term in text for term in ("find a doctor", "need a doctor", "clinic near me", "hospital near me", "contact dha")):
        return "For routine healthcare in Dubai, contact a licensed provider. DHA general enquiries: 800 342. For emergencies, call 998."

    query_words = topic_terms(text)
    scored_topics = []
    for topic in TOPICS:
        name, category, keywords, _overview, _care, _seek = topic
        name_words = topic_terms(name)
        keyword_words = topic_terms(keywords)
        score = 10 if name.lower() in text else 0
        for word in query_words:
            if word in name_words:
                score += 5
            elif word in keyword_words:
                score += 3
            elif any(spelling_match(word, candidate) for candidate in name_words):
                score += 4
            elif any(spelling_match(word, candidate) for candidate in keyword_words):
                score += 3
        if score:
            scored_topics.append((score, topic))

    scored_topics.sort(key=lambda item: item[0], reverse=True)
    if scored_topics:
        best_score, best_topic = scored_topics[0]
        runner_up_score = scored_topics[1][0] if len(scored_topics) > 1 else 0
        exact_title = best_topic[0].lower() in text
        if best_score >= 5 and not exact_title and runner_up_score >= 5 and best_score - runner_up_score <= 2:
            choices = " or ".join(topic[0] for _score, topic in scored_topics[:3]
                                   if best_score - _score <= 2)
            return (f"I found a few possible matches: {choices}. Which topic did you mean?\n\n"
                    "You can also type 'topics' to browse the library.")
        if best_score >= 5:
            name, category, _, overview, care, seek = best_topic
            return (f"{name}  |  {category}\n\nOverview: {overview}\n\n"
                    f"General information: {care}\n\nWhen to seek help: {seek}\n\n"
                    "This is general information only, not a diagnosis or treatment plan. "
                    "For personal symptoms, contact a qualified healthcare professional.")
    return ("I couldn't confidently match that question. Try clearer keywords or type 'topics' to browse the library.\n\n"
            "For personal symptoms, ask a qualified healthcare professional.")


class HealAuraApp:
    def __init__(self, root):
        self.root = root
        self.language = tk.StringVar(value="English")
        self._active_language = self.language.get()
        self.interface_font_family = "Arial"
        self._language_font_adjustment = 0
        self.emergency_location = tk.StringVar(value="UAE (Dubai)")
        self.touch_mode = False
        self.recent_questions = []
        self.last_topic = None
        self.chat_font_size = 12
        self.reminders = {}
        self._next_reminder_id = 1
        self._chat_animation_queue = []
        self._chat_animation_active = False
        self._chat_animation_generation = 0
        self.reminder_listbox = None
        self.reminder_window = None
        self._layout_update_pending = False
        root.title(UI_TEXT[self.language.get()]["window"])
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        width = max(1, min(1180, screen_width - 20))
        height = max(1, min(780, screen_height - 60))
        x = max(0, (screen_width - width) // 2)
        y = max(0, (screen_height - height) // 2)
        root.geometry(f"{width}x{height}+{x}+{y}")
        if screen_width < 760:
            root.minsize(min(340, width), min(420, height))
        else:
            root.minsize(min(700, width), min(500, height))
        root.configure(bg=BG)
        self._build_interface()

    def _build_interface(self):
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        compact = screen_width < 760
        self.compact = compact
        shell_pad = 8 if compact else 24
        gap = 8 if compact else 14
        sidebar_width = min(230, max(150, int((screen_width - 2 * shell_pad) * 0.30)))

        shell = tk.Frame(self.root, bg=BG)
        shell.pack(fill="both", expand=True, padx=shell_pad, pady=12 if screen_height < 700 else 20)

        header = tk.Frame(shell, bg=BG)
        header.pack(fill="x", pady=(0, 16))
        tk.Label(header, text="✚  HealAura", bg=BG, fg=WHITE,
                 font=("Arial", 19, "bold")).pack(side="left")
        self.locale_badge = tk.Label(header, text=UI_TEXT[self.language.get()]["badge"], bg=BG, fg=TEAL,
                                     font=("Arial", 11, "bold"))
        self.locale_badge.pack(side="right", pady=10)

        body = tk.Frame(shell, bg=BG)
        body.pack(fill="both", expand=True)
        right = tk.Frame(body, bg=PANEL_2, width=sidebar_width,
                         height=220 if compact else 1)
        if not compact:
            right.pack(side="left", fill="y", padx=(0, gap))
        left = tk.Frame(body, bg=BG)
        left.pack(side="left", fill="both", expand=True)
        right.pack_propagate(False)
        self.sidebar = right
        self.left_panel = left
        self.sidebar_visible = not compact
        self.sidebar_toggle = tk.Button(
            header, text="Show menu" if compact else "Hide menu", command=self.toggle_sidebar,
            bg="#183149", fg=WHITE, activebackground="#23465b",
            activeforeground=TEAL, relief="flat", font=("Arial", 11, "bold"),
            padx=10, pady=6, cursor="hand2")
        self.sidebar_toggle.pack(side="right", padx=(0, 12), pady=5)

        sidebar_canvas = tk.Canvas(right, bg=PANEL_2, highlightthickness=0,
                                   width=max(120, sidebar_width - 20))
        self.sidebar_canvas = sidebar_canvas
        sidebar_scroll = tk.Scrollbar(right, orient="vertical", command=sidebar_canvas.yview)
        sidebar_canvas.configure(yscrollcommand=sidebar_scroll.set)
        sidebar_canvas.pack(side="left", fill="both", expand=True)
        sidebar_scroll.pack(side="right", fill="y")
        sidebar = tk.Frame(sidebar_canvas, bg=PANEL_2)
        sidebar_window = sidebar_canvas.create_window((0, 0), window=sidebar, anchor="nw")
        sidebar.bind("<Configure>", lambda _event: sidebar_canvas.configure(
            scrollregion=sidebar_canvas.bbox("all")))
        sidebar_canvas.bind("<Configure>", lambda event: sidebar_canvas.itemconfigure(
            sidebar_window, width=event.width))

        self.hero_title = tk.Label(left, text=UI_TEXT[self.language.get()]["hero"], bg=BG, fg=WHITE,
                                   font=("Arial", 22, "bold"))
        self.hero_title.pack(anchor="center", pady=(24, 4))
        self.hero_subtitle = tk.Label(
            left, text=UI_TEXT[self.language.get()]["subtitle"],
            bg=BG, fg=MUTED, font=("Arial", 12))
        self.hero_subtitle.pack(anchor="center", pady=(0, 18))

        ui = UI_TEXT[self.language.get()]
        self.chat_toolbar = tk.Frame(left, bg=BG)
        self.chat_toolbar.pack(fill="x", padx=18, pady=(0, 8))
        control_style = {
            "bg": "#183149", "fg": WHITE, "activebackground": "#23465b",
            "activeforeground": TEAL, "relief": "flat",
            "font": ("Arial", 10, "bold"), "padx": 9, "pady": 6,
            "cursor": "hand2",
        }
        self.chat_clear_button = tk.Button(
            self.chat_toolbar, text=ui["chat_clear"], command=self.clear_chat, **control_style)
        self.chat_clear_button.pack(side="left", padx=(0, 6))
        self.chat_save_button = tk.Button(
            self.chat_toolbar, text=ui["chat_save"], command=self.save_chat, **control_style)
        self.chat_save_button.pack(side="left", padx=(0, 6))
        self.recent_menu = tk.Menu(self.root, tearoff=False)
        self.recent_button = tk.Menubutton(
            self.chat_toolbar, text=ui["chat_recent"], menu=self.recent_menu,
            **control_style)
        self.recent_button.pack(side="left")
        self._refresh_recent_menu()
        self.home_button = tk.Button(
            self.chat_toolbar, text="⌂  HOME", command=self.show_home,
            bg="#183149", fg=WHITE, activebackground="#23465b",
            activeforeground=TEAL, relief="flat", font=("Arial", 10, "bold"),
            padx=9, pady=6, cursor="hand2")
        self.home_button.pack(side="right", padx=(6, 0))
        self.font_smaller_button = tk.Button(
            self.chat_toolbar, text="A−", command=lambda: self._change_chat_font(-1), **control_style)
        self.font_smaller_button.pack(side="right", padx=(6, 0))
        self.font_larger_button = tk.Button(
            self.chat_toolbar, text="A+", command=lambda: self._change_chat_font(1), **control_style)
        self.font_larger_button.pack(side="right", padx=(6, 0))

        chat_wrap = tk.Frame(left, bg="#0a1728")
        chat_wrap.pack(fill="both", expand=True, padx=18, pady=(0, 14))
        self.chat = tk.Text(chat_wrap, wrap="word", bg="#0a1728", fg=WHITE,
                            insertbackground=TEAL, relief="flat", padx=22, pady=18,
                            font=("Arial", 12), height=12, state="disabled")
        scroll = tk.Scrollbar(chat_wrap, command=self.chat.yview)
        self.chat.configure(yscrollcommand=scroll.set)
        self.chat.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.chat.tag_configure("brand", foreground=TEAL, font=("Arial", 12, "bold"))
        self.chat.tag_configure("user", foreground=CYAN, font=("Arial", 12, "bold"))
        self.chat.tag_configure("body", foreground=WHITE, font=("Arial", 12))
        # Use drag-to-scroll only in touch mode; preserve normal text selection otherwise.
        self.chat.bind("<ButtonPress-1>", self._chat_press)
        self.chat.bind("<B1-Motion>", self._chat_drag)
        self._append("HEALAURA", "Welcome! I'm your offline health-information companion.\nExplore topics such as dehydration, asthma, heat safety or dust storms.\n\nGeneral health information only — not a diagnosis or a substitute for professional care.", "brand")

        input_row = tk.Frame(left, bg=PANEL_2, highlightthickness=1, highlightbackground="#29445d")
        input_row.pack(fill="x", padx=18, pady=(0, 16))
        self.input_row = input_row
        self.entry = tk.Entry(input_row, bg=PANEL_2, fg=WHITE, insertbackground=TEAL,
                              relief="flat", font=("Arial", 13))
        self.entry_default_insertwidth = self.entry.cget("insertwidth")
        self.entry.pack(side="left", fill="x", expand=True, ipady=12, padx=(12, 8))
        self.entry.bind("<Return>", self.ask)
        self.mode_button = tk.Button(
            input_row, text=UI_TEXT[self.language.get()]["switch_touch"], command=self.toggle_input_mode,
            bg="#183149", fg=WHITE, activebackground="#23465b",
            activeforeground=TEAL, relief="flat", font=("Arial", 10, "bold"),
            padx=9, pady=10, cursor="hand2")
        self.mode_button.pack(side="right", padx=(0, 6))
        self.ask_button = tk.Button(
            input_row, text=UI_TEXT[self.language.get()]["ask"], command=self.ask, bg="#087f83", fg="white",
            activebackground="#10a89d", relief="flat", font=("Arial", 12, "bold"),
            padx=14, pady=10, cursor="hand2")
        self.ask_button.pack(side="right")

        self.language_heading = tk.Label(sidebar, text=UI_TEXT[self.language.get()]["language"], bg=PANEL_2, fg=TEAL,
                                         font=("Arial", 11, "bold"))
        self.language_heading.pack(anchor="w", padx=15, pady=(16, 6))
        self.language_menu = tk.OptionMenu(
            sidebar, self.language, *LANGUAGES, command=self._language_changed)
        self.language_menu.pack(anchor="w", fill="x", padx=12, pady=(0, 12))
        tk.Label(sidebar, text="EMERGENCY LOCATION", bg=PANEL_2, fg=TEAL,
                 font=("Arial", 10, "bold")).pack(anchor="w", padx=15, pady=(0, 5))
        self.location_menu = tk.OptionMenu(
            sidebar, self.emergency_location, *EMERGENCY_LOCATIONS,
            command=self._location_changed)
        self.location_menu.pack(anchor="w", fill="x", padx=12, pady=(0, 12))

        self.quick_heading = tk.Label(sidebar, text=UI_TEXT[self.language.get()]["quick"], bg=PANEL_2, fg=TEAL,
                                      font=("Arial", 11, "bold"))
        self.quick_heading.pack(anchor="w", padx=15, pady=(8, 8))
        self.quick_buttons = []
        for key, query in (("heat", "outdoor heat safety"), ("dehydration", "dehydration"),
                           ("dust", "dust storm precautions"), ("asthma", "asthma"),
                           ("topics", "topics"), ("uae", "dubai emergency contacts")):
            button = tk.Button(sidebar, text="◇  " + UI_TEXT[self.language.get()][key], anchor="w",
                               command=lambda q=query: self.quick_ask(q), bg="#183149", fg=WHITE,
                               activebackground="#23465b", activeforeground=TEAL, relief="flat",
                               font=("Arial", 11, "bold"), padx=11, pady=10, cursor="hand2")
            button.pack(fill="x", padx=12, pady=3)
            self.quick_buttons.append((button, key))
        for label, action in (
            ("FIRST AID CENTRE", self.show_first_aid),
            ("HEALTH LIBRARY", self.show_health_library),
            ("EMERGENCY ASSISTANT", self.show_emergency_assistant),
            ("HEALTH REMINDERS", self.show_reminders),
        ):
            tk.Button(sidebar, text="＋  " + label, anchor="w", command=action,
                      bg="#183149", fg=WHITE, activebackground="#23465b",
                      activeforeground=TEAL, relief="flat", font=("Arial", 11, "bold"),
                      padx=11, pady=10, cursor="hand2").pack(fill="x", padx=12, pady=3)
        tk.Frame(sidebar, bg="#31556a", height=1).pack(fill="x", padx=14, pady=12)
        self.contacts_heading = tk.Label(sidebar, text=UI_TEXT[self.language.get()]["contacts"], bg=PANEL_2, fg=TEAL,
                                         font=("Arial", 11, "bold"))
        self.contacts_heading.pack(anchor="w", padx=15)
        self.contact_labels = []
        for key, number in (("ambulance", "998"), ("police", "999"),
                            ("fire", "997"), ("dha", "800 342")):
            label = tk.Label(sidebar, text=f"{UI_TEXT[self.language.get()][key]}\n{number}", bg=PANEL_2, fg=WHITE,
                             justify="left", font=("Arial", 11, "bold"))
            label.pack(anchor="w", padx=15, pady=(8, 0))
            self.contact_labels.append((label, key, number))
        self._update_emergency_contact_label()
        self.contact_note = tk.Label(sidebar, text=UI_TEXT[self.language.get()]["contact_note"],
                                     bg=PANEL_2, fg=MUTED, justify="left",
                                     wraplength=max(125, sidebar_width - 35), font=("Arial", 10))
        self.contact_note.pack(anchor="w", padx=15, pady=14)

        self.footer = tk.Label(shell, text=UI_TEXT[self.language.get()]["footer"],
                                bg=BG, fg="#6f8da4", font=("Arial", 10, "bold"))
        self.footer.pack(anchor="w", pady=(10, 0))
        self.entry.focus_set()

        self.home_view = tk.Frame(left, bg=BG)
        home_canvas = tk.Canvas(self.home_view, bg=BG, highlightthickness=0)
        home_scroll = tk.Scrollbar(self.home_view, orient="vertical", command=home_canvas.yview)
        home_canvas.configure(yscrollcommand=home_scroll.set)
        home_canvas.pack(side="left", fill="both", expand=True)
        home_scroll.pack(side="right", fill="y")
        home_content = tk.Frame(home_canvas, bg=BG)
        home_window = home_canvas.create_window((0, 0), window=home_content, anchor="nw")
        home_content.bind("<Configure>", lambda _event: home_canvas.configure(
            scrollregion=home_canvas.bbox("all")))
        home_canvas.bind("<Configure>", lambda event: home_canvas.itemconfigure(
            home_window, width=event.width))
        home_canvas.bind("<MouseWheel>", lambda event: home_canvas.yview_scroll(
            int(-event.delta / 120), "units"))
        self.home_canvas = home_canvas

        brand_row = tk.Frame(home_content, bg=BG)
        brand_row.pack(fill="x", padx=18, pady=(18, 4))
        tk.Label(brand_row, text="HealAura", bg=BG, fg=TEAL,
                 font=("Arial", 26, "bold")).pack(side="left")
        tk.Label(brand_row, text="2.0  CONCEPT", bg="#07351f", fg=GREEN,
                 font=("Arial", 10, "bold"), padx=10, pady=5).pack(side="right", pady=5)
        tk.Label(home_content, text="INTELLIGENT OFFLINE HEALTH COMPANION",
                 bg=BG, fg=MUTED, font=("Arial", 10, "bold")).pack(
                     anchor="w", padx=20, pady=(0, 16))
        tk.Label(home_content, text="Explore your health, one step at a time.",
                 bg=BG, fg=WHITE, font=("Arial", 17, "bold")).pack(
                     anchor="w", padx=20, pady=(0, 4))
        tk.Label(home_content, text="Choose a module to learn, get guidance, or find local support.",
                 bg=BG, fg=MUTED, font=("Arial", 10), wraplength=650,
                 justify="left").pack(anchor="w", padx=20, pady=(0, 14))

        modules = [
            ("◌", "AI Health Guide", "Ask general health questions", self.open_chat_home),
            ("♡", "First Aid", "Safety education and basic first aid", self.show_first_aid),
            ("▤", "Health Library", "Browse more than 50 health topics", self.show_health_library),
            ("✚", "Medicine Centre", "Learn safe medicine-use basics", self.show_medicine_centre),
            ("⌁", "Body Explorer", "Explore body systems and anatomy", self.show_body_explorer),
            ("◇", "Emergency Centre", "Urgency guidance and UAE contacts", self.show_emergency_assistant),
            ("☆", "Health Academy", "Short, self-guided health learning", self.show_health_academy),
            ("☀", "Dubai Health", "Regional guidance and local contacts", self.show_dubai_health),
        ]
        module_grid = tk.Frame(home_content, bg=BG)
        module_grid.pack(fill="x", padx=16, pady=(0, 12))
        module_grid.grid_columnconfigure(0, weight=1, uniform="modules")
        module_grid.grid_columnconfigure(1, weight=1, uniform="modules")
        for index, (icon, title, description, action) in enumerate(modules):
            card = tk.Frame(module_grid, bg=PANEL_2, highlightthickness=1,
                            highlightbackground="#303030", cursor="hand2")
            card.grid(row=index // 2, column=index % 2, sticky="nsew",
                      padx=4, pady=4)
            tk.Label(card, text=icon, bg=PANEL_2, fg=TEAL,
                     font=("Arial", 20, "bold")).pack(anchor="w", padx=14, pady=(10, 0))
            tk.Label(card, text=title, bg=PANEL_2, fg=WHITE,
                     font=("Arial", 13, "bold")).pack(anchor="w", padx=14, pady=(3, 0))
            tk.Label(card, text=description, bg=PANEL_2, fg=MUTED,
                     font=("Arial", 10), wraplength=250, justify="left").pack(
                         anchor="w", padx=14, pady=(4, 12))
            for widget in (card, *card.winfo_children()):
                widget.bind("<Button-1>", lambda _event, callback=action: callback())

        tk.Frame(home_content, bg="#303030", height=1).pack(fill="x", padx=20, pady=(4, 10))
        tk.Label(home_content, text="OFFLINE-FIRST  •  DUBAI / UAE  •  GENERAL EDUCATION ONLY",
                 bg=BG, fg=MUTED, font=("Arial", 9, "bold")).pack(
                     anchor="w", padx=20, pady=(0, 16))
        self.show_home()

        def enable_sidebar_wheel(_event):
            sidebar_canvas.bind_all("<MouseWheel>", lambda event: sidebar_canvas.yview_scroll(
                int(-event.delta / 120), "units"))
            sidebar_canvas.bind_all("<Button-4>", lambda _event: sidebar_canvas.yview_scroll(-1, "units"))
            sidebar_canvas.bind_all("<Button-5>", lambda _event: sidebar_canvas.yview_scroll(1, "units"))

        def disable_sidebar_wheel(_event):
            sidebar_canvas.unbind_all("<MouseWheel>")
            sidebar_canvas.unbind_all("<Button-4>")
            sidebar_canvas.unbind_all("<Button-5>")

        sidebar_canvas.bind("<Enter>", enable_sidebar_wheel)
        sidebar_canvas.bind("<Leave>", disable_sidebar_wheel)
        self.root.bind("<Configure>", self._queue_layout_update, add="+")

    def show_home(self):
        for widget in (self.hero_title, self.hero_subtitle, self.chat_toolbar,
                       self.chat.master, self.input_row):
            widget.pack_forget()
        self.footer.pack_forget()
        self.home_view.pack(fill="both", expand=True)

    def open_chat_home(self):
        self.home_view.pack_forget()
        self.hero_title.pack(anchor="center", pady=(24, 4))
        self.hero_subtitle.pack(anchor="center", pady=(0, 18))
        self.chat_toolbar.pack(fill="x", padx=18, pady=(0, 8))
        self.chat.master.pack(fill="both", expand=True, padx=18, pady=(0, 14))
        self.input_row.pack(fill="x", padx=18, pady=(0, 16))
        self.footer.pack(anchor="w", pady=(10, 0))
        self.entry.focus_set()

    def show_medicine_centre(self):
        self._open_information_window(
            "Medicine Centre",
            "SAFE MEDICINE USE\n\n"
            "• Follow the label and the instructions from your clinician or pharmacist.\n"
            "• Check the active ingredient and avoid taking multiple products with the same ingredient.\n"
            "• Do not share prescription medicines or change a prescribed dose based on this program.\n"
            "• Keep medicines in their original packaging and safely away from children.\n"
            "• Ask a pharmacist or clinician about allergies, interactions, pregnancy, or medicines for children.\n\n"
            "If someone may have taken too much or the wrong medicine, contact emergency services or a poison service promptly. In the UAE, call 998 for a medical emergency.\n\n"
            "General education only; this is not individualized medicine advice."
        )

    def show_body_explorer(self):
        self._open_information_window(
            "Body Explorer",
            "A QUICK TOUR OF THE BODY\n\n"
            "BRAIN AND NERVES — coordinate movement, sensation, memory and many automatic functions.\n\n"
            "HEART AND BLOOD VESSELS — move blood, oxygen and nutrients around the body.\n\n"
            "LUNGS — bring oxygen into the body and remove carbon dioxide.\n\n"
            "DIGESTIVE SYSTEM — breaks down food and absorbs nutrients and water.\n\n"
            "MUSCLES AND BONES — support the body and help it move.\n\n"
            "This is a simple learning overview, not a way to diagnose symptoms. Use the Health Library or ask a qualified healthcare professional for more information."
        )

    def show_health_academy(self):
        self._open_information_window(
            "Health Academy",
            "YOUR OFFLINE LEARNING PATH\n\n"
            "1. Start with prevention: hydration, healthy eating, sleep and outdoor heat safety.\n"
            "2. Learn first-aid basics and recognize when urgent help is needed.\n"
            "3. Explore the Health Library to understand common conditions and health terms.\n"
            "4. Discuss personal health questions with a qualified healthcare professional.\n\n"
            "Try searching the library for: dehydration, heat safety, asthma, healthy hydration, or stroke warning signs.\n\n"
            "Health information here is educational and cannot replace professional care."
        )

    def show_dubai_health(self):
        self._open_information_window(
            "Dubai Health",
            "DUBAI / UAE HEALTH CONTACTS\n\n"
            "Ambulance — 998\nPolice — 999\nCivil Defence / Fire — 997\nDubai Health Authority general enquiries — 800 342 (800 DHA)\n\n"
            "For an immediate medical emergency, call 998. DHA is a routine information channel, not an emergency service. Contact a licensed healthcare provider for routine care.\n\n"
            "General regional information only."
        )

    def _queue_layout_update(self, event):
        if event.widget is self.root and not self._layout_update_pending:
            self._layout_update_pending = True
            self.root.after(120, self._update_responsive_layout)

    def _update_responsive_layout(self):
        self._layout_update_pending = False
        width = self.root.winfo_width()
        compact = width < 760
        if compact == self.compact or width <= 1:
            return

        self.compact = compact
        shell_pad = 8 if compact else 24
        sidebar_width = min(230, max(150, int((width - 2 * shell_pad) * 0.30)))
        self.sidebar.configure(width=sidebar_width, height=220 if compact else 1)
        self.sidebar_canvas.configure(width=max(120, sidebar_width - 20))
        if self.sidebar_visible:
            self.sidebar.pack_forget()
            if compact:
                self.sidebar.pack(side="top", fill="x", padx=0, before=self.left_panel)
            else:
                self.sidebar.pack(side="left", fill="y", padx=(0, 14), before=self.left_panel)

    def _change_chat_font(self, amount):
        self.chat_font_size = max(10, min(24, self.chat_font_size + amount))
        size = max(9, self.chat_font_size - self._language_font_adjustment)
        self.chat.configure(font=(self.interface_font_family, size))
        self.chat.tag_configure("brand", font=(self.interface_font_family, size, "bold"))
        self.chat.tag_configure("user", font=(self.interface_font_family, size, "bold"))
        self.chat.tag_configure("body", font=(self.interface_font_family, size))

    def _open_information_window(self, title, content):
        window = tk.Toplevel(self.root)
        window.title(title)
        window.geometry("620x520")
        window.minsize(360, 300)
        window.configure(bg=BG)
        tk.Label(window, text=title, bg=BG, fg=TEAL,
                 font=("Arial", 16, "bold")).pack(anchor="w", padx=16, pady=(14, 8))
        text = tk.Text(window, wrap="word", bg="#0a1728", fg=WHITE,
                       insertbackground=TEAL, relief="flat", padx=16, pady=14,
                       font=("Arial", 12))
        text.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        text.insert("1.0", content)
        text.configure(state="disabled")
        return window

    def show_first_aid(self):
        location_name, emergency_number = self._emergency_details()
        content = (
            "GENERAL FIRST AID — use only if it is safe to do so.\n\n"
            "BURNS / SCALDS\nCool under cool running water for 20 minutes. Remove jewellery or clothing near the burn if it is not stuck. Do not use ice, butter or creams. Get urgent help for large, deep, chemical or electrical burns, or burns to the face, hands, genitals or major joints.\n\n"
            f"BLEEDING / MINOR CUTS\nApply firm, continuous pressure with clean material. When bleeding is controlled, rinse a small wound with clean running water and cover it. Call {emergency_number} for severe bleeding, a deep wound or if bleeding will not stop. Do not remove an embedded object.\n\n"
            "NOSEBLEED\nSit upright, lean forward and pinch the soft part of the nose continuously for 10–15 minutes. Breathe through the mouth. Seek urgent help for heavy bleeding, faintness, injury or bleeding that does not stop.\n\n"
            f"HEAT ILLNESS\nMove the person to a cool place, loosen extra clothing and cool the skin. Offer small sips of water only if fully alert and able to swallow. Confusion, collapse or seizure in the heat may be heat stroke: call {emergency_number} immediately and continue cooling.\n\n"
            f"POSSIBLE EMERGENCY\nCall {location_name} ambulance services at {emergency_number}. Ask someone nearby to help, follow the call handler's instructions and do not delay care to use this guide.\n\n"
            "This guide provides general education, not diagnosis or individualized treatment."
        )
        self._open_information_window("First Aid Centre", content)

    def show_emergency_assistant(self):
        location_name, emergency_number = self._emergency_details()
        content = (
            f"IF SOMEONE MAY BE IN IMMEDIATE DANGER, CALL {location_name.upper()} AMBULANCE SERVICES AT {emergency_number} NOW.\n\n"
            "Examples of warning signs include severe breathing difficulty, unconsciousness or not responding, severe bleeding, chest pain that may be a heart attack, sudden face drooping / one-sided weakness / speech difficulty, a seizure, severe allergic reaction, poisoning, or confusion/collapse in extreme heat.\n\n"
            "While waiting: ask another person to call if possible, stay with the person if it is safe, and follow the emergency call handler's instructions. Do not drive yourself if you may be seriously unwell.\n\n"
            "This offline assistant cannot assess a person or rule out an emergency. When in doubt, contact emergency services. Routine DHA enquiries: 800 342 (not an emergency line)."
        )
        window = self._open_information_window(
            f"Emergency Assistant | {location_name}: {emergency_number}", content)
        tk.Button(window, text=f"Show emergency number: {emergency_number}",
                  command=lambda: messagebox.showinfo(
                      "Medical emergency", f"Call {location_name} ambulance services at {emergency_number} now.", parent=window),
                  bg="#9f343d", fg="white", activebackground="#bd4650",
                  relief="flat", font=("Arial", 12, "bold"), padx=12, pady=10
                  ).pack(pady=(0, 14))

    def show_health_library(self):
        window = tk.Toplevel(self.root)
        window.title("Searchable Health Library")
        window.geometry("900x600")
        window.minsize(560, 380)
        window.configure(bg=BG)
        tk.Label(window, text="Search the offline health library", bg=BG, fg=TEAL,
                 font=("Arial", 16, "bold")).pack(anchor="w", padx=16, pady=(14, 8))
        search = tk.Entry(window, bg=PANEL_2, fg=WHITE, insertbackground=TEAL,
                          relief="flat", font=("Arial", 13))
        search.pack(fill="x", padx=16, pady=(0, 12), ipady=8)
        body = tk.Frame(window, bg=BG)
        body.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        results = tk.Listbox(body, bg="#0a1728", fg=WHITE, selectbackground="#087f83",
                             relief="flat", font=("Arial", 11), activestyle="none")
        results.pack(side="left", fill="y", padx=(0, 12))
        details = tk.Text(body, wrap="word", bg="#0a1728", fg=WHITE,
                          relief="flat", padx=14, pady=12, font=("Arial", 12))
        details.pack(side="left", fill="both", expand=True)
        details.insert("1.0", "Select a topic to view its general information and when to seek help.")
        details.configure(state="disabled")
        matches = []

        def show_selected(_event=None):
            selection = results.curselection()
            if not selection:
                return
            name, category, _keywords, overview, care, seek = matches[selection[0]]
            content = (f"{name}  |  {category}\n\nOverview: {overview}\n\n"
                       f"General information: {care}\n\nWhen to seek help: {seek}\n\n"
                       "Educational information only — not a diagnosis or treatment plan. "
                       "For personal symptoms, contact a qualified healthcare professional.")
            details.configure(state="normal")
            details.delete("1.0", "end")
            details.insert("1.0", content)
            details.configure(state="disabled")

        def filter_topics(_event=None):
            nonlocal matches
            term = search.get().strip().lower()
            matches = [topic for topic in TOPICS
                       if not term or term in " ".join((topic[0], topic[1], topic[2])).lower()]
            results.delete(0, "end")
            for topic in matches:
                results.insert("end", f"{topic[0]}  —  {topic[1]}")
            if matches:
                results.selection_set(0)
                show_selected()
            else:
                details.configure(state="normal")
                details.delete("1.0", "end")
                details.insert("1.0", "No matching topics. Try a broader search term.")
                details.configure(state="disabled")

        search.bind("<KeyRelease>", filter_topics)
        results.bind("<<ListboxSelect>>", show_selected)
        filter_topics()
        search.focus_set()

    def show_reminders(self):
        if self.reminder_window is not None and self.reminder_window.winfo_exists():
            self.reminder_window.lift()
            return

        window = tk.Toplevel(self.root)
        self.reminder_window = window
        window.title("Health Reminders")
        window.geometry("520x430")
        window.minsize(360, 300)
        window.configure(bg=BG)
        tk.Label(window, text="Local, one-time reminders", bg=BG, fg=TEAL,
                 font=("Arial", 16, "bold")).pack(anchor="w", padx=16, pady=(14, 6))
        tk.Label(window, text="For general wellbeing (for example, take a water break). Not for medication dosing.",
                 bg=BG, fg=MUTED, wraplength=480, justify="left",
                 font=("Arial", 10)).pack(anchor="w", padx=16, pady=(0, 10))
        form = tk.Frame(window, bg=BG)
        form.pack(fill="x", padx=16)
        reminder_text = tk.Entry(form, bg=PANEL_2, fg=WHITE, insertbackground=TEAL,
                                 relief="flat", font=("Arial", 12))
        reminder_text.insert(0, "Take a water break")
        reminder_text.pack(side="left", fill="x", expand=True, ipady=7, padx=(0, 8))
        minutes = tk.Spinbox(form, from_=1, to=1440, width=5, bg=PANEL_2, fg=WHITE,
                             buttonbackground=PANEL_2, relief="flat", font=("Arial", 12))
        minutes.pack(side="left", ipady=5)
        tk.Label(window, text="minutes from now", bg=BG, fg=MUTED,
                 font=("Arial", 10)).pack(anchor="e", padx=18, pady=(3, 8))
        reminder_list = tk.Listbox(window, bg="#0a1728", fg=WHITE,
                                   selectbackground="#087f83", relief="flat",
                                   font=("Arial", 11), height=8)
        reminder_list.pack(fill="both", expand=True, padx=16, pady=(0, 8))
        self.reminder_listbox = reminder_list

        def add_reminder():
            label = reminder_text.get().strip()
            try:
                delay = int(minutes.get())
            except ValueError:
                messagebox.showerror("Invalid time", "Enter a reminder delay from 1 to 1440 minutes.", parent=window)
                return
            if not label or not 1 <= delay <= 1440:
                messagebox.showerror("Invalid reminder", "Add a reminder and choose 1–1440 minutes.", parent=window)
                return
            reminder_id = self._next_reminder_id
            self._next_reminder_id += 1
            due = datetime.now() + timedelta(minutes=delay)

            def notify():
                self.reminders.pop(reminder_id, None)
                self._refresh_reminder_list()
                messagebox.showinfo("Health reminder", label, parent=self.root)

            after_id = self.root.after(delay * 60 * 1000, notify)
            self.reminders[reminder_id] = (label, due, after_id)
            self._refresh_reminder_list()

        def cancel_selected():
            selection = reminder_list.curselection()
            if not selection:
                return
            reminder_id = self._reminder_order[selection[0]]
            reminder = self.reminders.pop(reminder_id, None)
            if reminder:
                self.root.after_cancel(reminder[2])
            self._refresh_reminder_list()

        self._reminder_order = []

        def close_reminders():
            self.reminder_listbox = None
            self.reminder_window = None
            window.destroy()

        window.protocol("WM_DELETE_WINDOW", close_reminders)
        controls = tk.Frame(window, bg=BG)
        controls.pack(fill="x", padx=16, pady=(0, 14))
        tk.Button(controls, text="Add reminder", command=add_reminder,
                  bg="#087f83", fg="white", relief="flat",
                  font=("Arial", 11, "bold"), padx=10, pady=7).pack(side="left")
        tk.Button(controls, text="Cancel selected", command=cancel_selected,
                  bg="#183149", fg=WHITE, relief="flat",
                  font=("Arial", 11, "bold"), padx=10, pady=7).pack(side="right")
        self._refresh_reminder_list()

    def _refresh_reminder_list(self):
        if self.reminder_listbox is None or not self.reminder_listbox.winfo_exists():
            return
        self.reminder_listbox.delete(0, "end")
        self._reminder_order = sorted(self.reminders)
        for reminder_id in self._reminder_order:
            label, due, _after_id = self.reminders[reminder_id]
            self.reminder_listbox.insert("end", f"{due:%H:%M}  —  {label}")

    def toggle_input_mode(self):
        self.touch_mode = not self.touch_mode
        ui = UI_TEXT[self.language.get()]
        if self.touch_mode:
            self.mode_button.configure(text=ui["exit_touch"])
            self.ask_button.configure(text=ui["ask_touch"], padx=16, pady=14)
            for button in (self.chat_clear_button, self.chat_save_button, self.recent_button):
                button.configure(font=("Arial", 11, "bold"), padx=11, pady=10)
            self.entry.configure(font=("Arial", 16), insertwidth=3,
                                 insertbackground=TEAL, insertontime=650, insertofftime=350)
            self.entry.pack_configure(ipady=16)
            self.hero_title.pack_forget()
            self.hero_subtitle.pack_forget()
            self.footer.pack_forget()
            self.chat.configure(height=4, padx=12, pady=8, font=(self.interface_font_family, self.chat_font_size))
            for button, _key in self.quick_buttons:
                button.configure(font=("Arial", 12, "bold"), pady=14)
            self.sidebar_toggle.configure(padx=14, pady=10)
        else:
            self.hero_title.pack(anchor="center", pady=(24, 4), before=self.chat.master)
            self.hero_subtitle.pack(anchor="center", pady=(0, 18), before=self.chat.master)
            self.footer.pack(anchor="w", pady=(10, 0))
            self.chat.configure(height=12, padx=22, pady=18, font=(self.interface_font_family, self.chat_font_size))
            self.entry.configure(font=("Arial", 13), insertwidth=self.entry_default_insertwidth,
                                 insertbackground=TEAL, insertontime=600, insertofftime=300)
            self.entry.pack_configure(ipady=12)
            for button, _key in self.quick_buttons:
                button.configure(font=("Arial", 11, "bold"), pady=10)
            self.sidebar_toggle.configure(padx=10, pady=6)
            self.mode_button.configure(text=ui["switch_touch"])
            self.ask_button.configure(text=ui["ask"], padx=14, pady=10)
            for button in (self.chat_clear_button, self.chat_save_button, self.recent_button):
                button.configure(font=("Arial", 10, "bold"), padx=9, pady=6)
        self._apply_language_fonts()
        if self.touch_mode:
            self.root.after_idle(self._focus_entry)
        else:
            self.entry.focus_set()

    def _focus_entry(self):
        if self.entry.winfo_exists():
            self.entry.focus_force()
            self.entry.icursor("end")

    def toggle_sidebar(self):
        if self.sidebar_visible:
            self.sidebar.pack_forget()
            self.sidebar_toggle.configure(text=UI_TEXT[self.language.get()]["show_menu"])
            self.sidebar_visible = False
        else:
            if self.compact:
                self.sidebar.pack(side="top", fill="x", padx=0,
                                  before=self.sidebar.master.winfo_children()[-1])
            else:
                self.sidebar.pack(side="left", fill="y", padx=(0, 10),
                                  before=self.sidebar.master.winfo_children()[-1])
            self.sidebar_toggle.configure(text=UI_TEXT[self.language.get()]["hide_menu"])
            self.sidebar_visible = True

    def _emergency_details(self):
        return EMERGENCY_LOCATIONS[self.emergency_location.get()]

    def _update_emergency_contact_label(self):
        # This panel is explicitly for Dubai / UAE contacts; the location selector
        # applies to emergency guidance, not these regional contact numbers.
        for label, key, number in self.contact_labels:
            label.configure(text=f"{UI_TEXT[self.language.get()][key]}\n{number}")

    def _location_changed(self, _location):
        self._update_emergency_contact_label()

    def _language_changed(self, *_trace_args):
        language = self.language.get()
        if language not in UI_TEXT or language == self._active_language:
            return
        self._active_language = language
        self._refresh_interface_language(language)
        self._update_emergency_contact_label()
        if language == "English":
            self._append("HEALAURA", "Response language set to English.", "brand")
        else:
            self._append("HEALAURA", LANGUAGE_MESSAGES[language]["language_changed"], "brand")

    def _apply_language_fonts(self):
        candidates = {
            "Japanese": (
                "Yu Gothic UI", "Yu Gothic", "Meiryo", "MS Gothic",
                "Noto Sans CJK JP", "Noto Sans JP", "IPAexGothic",
                "Hiragino Sans", "Arial Unicode MS",
            ),
            "Hindi": (
                "Nirmala UI", "Mangal", "Noto Sans Devanagari",
                "Aparajita", "Kokila", "Arial Unicode MS",
            ),
        }
        language_adjustment = 1 if self.language.get() in ("Japanese", "Hindi") else 0
        adjustment_delta = language_adjustment - self._language_font_adjustment
        available = {family.casefold(): family for family in tkfont.families(self.root)}
        preferred = candidates.get(self.language.get(), ())
        self.interface_font_family = next(
            (available[name.casefold()] for name in preferred if name.casefold() in available),
            tkfont.nametofont("TkDefaultFont").actual("family")
            if self.language.get() in candidates else "Arial",
        )

        def apply_to(widget):
            try:
                current = tkfont.Font(root=self.root, font=widget.cget("font")).actual()
                adjusted_size = max(8, current["size"] - adjustment_delta)
                widget.configure(font=(
                    self.interface_font_family, adjusted_size, current["weight"],
                    current["slant"], current["underline"], current["overstrike"],
                ))
            except (tk.TclError, TypeError):
                pass
            for child in widget.winfo_children():
                apply_to(child)

        apply_to(self.root)
        self._language_font_adjustment = language_adjustment
        chat_size = max(9, self.chat_font_size - language_adjustment)
        self.chat.configure(font=(self.interface_font_family, chat_size))
        for tag, weight in (("brand", "bold"), ("user", "bold"), ("body", "normal")):
            self.chat.tag_configure(tag, font=(self.interface_font_family, chat_size, weight))
        self.recent_menu.configure(font=(self.interface_font_family, max(8, 10 - language_adjustment)))

    def _refresh_interface_language(self, language):
        ui = UI_TEXT[language]
        self.root.title(ui["window"])
        self.locale_badge.configure(text=ui["badge"])
        self.hero_title.configure(text=ui["hero"])
        self.hero_subtitle.configure(text=ui["subtitle"])
        self.language_heading.configure(text=ui["language"])
        self.quick_heading.configure(text=ui["quick"])
        self.contacts_heading.configure(text=ui["contacts"])
        self.contact_note.configure(text=ui["contact_note"])
        self.footer.configure(text=ui["footer"])
        for button, key in self.quick_buttons:
            button.configure(text="◇  " + ui[key])
        for label, key, number in self.contact_labels:
            label.configure(text=f"{ui[key]}\n{number}")
        self.mode_button.configure(text=ui["exit_touch"] if self.touch_mode else ui["switch_touch"])
        self.ask_button.configure(text=ui["ask_touch"] if self.touch_mode else ui["ask"])
        self.chat_clear_button.configure(text=ui["chat_clear"])
        self.chat_save_button.configure(text=ui["chat_save"])
        self.recent_button.configure(text=ui["chat_recent"])
        self.sidebar_toggle.configure(text=ui["hide_menu"] if self.sidebar_visible else ui["show_menu"])
        self._apply_language_fonts()

    def _refresh_recent_menu(self):
        self.recent_menu.delete(0, "end")
        if not self.recent_questions:
            self.recent_menu.add_command(label="No recent questions", state="disabled")
            return
        for question in self.recent_questions:
            label = question if len(question) <= 55 else question[:52] + "..."
            self.recent_menu.add_command(
                label=label, command=lambda q=question: self.quick_ask(q))

    def clear_chat(self):
        self._chat_animation_generation += 1
        self._chat_animation_queue.clear()
        self._chat_animation_active = False
        self.chat.configure(state="normal")
        self.chat.delete("1.0", "end")
        self.chat.configure(state="disabled")
        self._append(
            "HEALAURA",
            "Welcome! I'm your offline health-information companion.\n"
            "Explore topics such as dehydration, asthma, heat safety or dust storms.\n\n"
            "General health information only — not a diagnosis or a substitute for professional care.",
            "brand",
        )

    def save_chat(self):
        transcript = self.chat.get("1.0", "end-1c").strip()
        path = filedialog.asksaveasfilename(
            title="Save conversation", defaultextension=".txt",
            filetypes=(("Text files", "*.txt"), ("All files", "*.*")),
            initialfile="healaura-conversation.txt",
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as transcript_file:
                transcript_file.write(transcript + "\n")
        except OSError as error:
            messagebox.showerror("Save failed", f"Could not save the conversation:\n{error}")

    def _chat_press(self, event):
        if self.touch_mode:
            self.chat.scan_mark(event.x, event.y)
            return "break"
        return None

    def _chat_drag(self, event):
        if self.touch_mode:
            self.chat.scan_dragto(event.x, event.y, gain=1)
            return "break"
        return None

    def _append(self, speaker, message, tag="body"):
        self._chat_animation_queue.append((speaker, message, tag))
        if not self._chat_animation_active:
            self._animate_next_chat_message()

    def _animate_next_chat_message(self):
        if not self._chat_animation_queue:
            self._chat_animation_active = False
            return

        speaker, message, tag = self._chat_animation_queue.pop(0)
        self._chat_animation_active = True
        generation = self._chat_animation_generation
        chunks = re.findall(r"\s*\S+", message)
        trailing_space = message[len("".join(chunks)):]

        self.chat.configure(state="normal")
        self.chat.insert("end", speaker + "\n", tag)
        self.chat.see("end")
        self.chat.configure(state="disabled")
        self._reveal_chat_chunks(chunks, 0, trailing_space, generation)

    def _reveal_chat_chunks(self, chunks, index, trailing_space, generation):
        if generation != self._chat_animation_generation:
            return

        if index >= len(chunks):
            self.chat.configure(state="normal")
            self.chat.insert("end", trailing_space + "\n\n", "body")
            self.chat.see("end")
            self.chat.configure(state="disabled")
            self._chat_animation_active = False
            self._animate_next_chat_message()
            return

        self.chat.configure(state="normal")
        self.chat.insert("end", chunks[index], "body")
        self.chat.see("end")
        self.chat.configure(state="disabled")
        self.root.after(35, self._reveal_chat_chunks,
                        chunks, index + 1, trailing_space, generation)

    def ask(self, event=None):
        question = self.entry.get().strip()
        if not question:
            return
        self.entry.delete(0, "end")
        command = question.lower().strip()
        if command in {"clear", "clear chat"}:
            self.clear_chat()
            return
        if command in {"history", "recent", "show history"}:
            self._append("YOU", question, "user")
            if self.recent_questions:
                history = "RECENT QUESTIONS\n\n" + "\n".join(
                    f"{index}. {item}" for index, item in enumerate(self.recent_questions, 1))
            else:
                history = "There are no recent questions in this session yet."
            self._append("HEALAURA", history, "brand")
            return
        self.recent_questions = [q for q in self.recent_questions if q != question]
        self.recent_questions.insert(0, question)
        self.recent_questions = self.recent_questions[:8]
        self._refresh_recent_menu()
        self._append("YOU", question, "user")
        selected_language = self.language.get()
        self.root.after_idle(self._answer, question, selected_language)

    def _answer(self, question, language):
        response = health_response(question)
        if response.startswith("I couldn't confidently match") and self.last_topic:
            contextual_response = follow_up_response(question, self.last_topic)
            if contextual_response:
                response = contextual_response

        for topic in TOPICS:
            if response.startswith(topic[0] + "  |  "):
                self.last_topic = topic
                break

        location_name, emergency_number = self._emergency_details()
        messages = LANGUAGE_MESSAGES.get(language)
        if messages:
            if is_greeting_query(question):
                response = messages["greeting"]
            elif is_thanks_query(question):
                response = messages["thanks"]
            elif is_polite_help_query(question):
                pass
            elif general_response(question) is not None:
                pass
            elif response.startswith("URGENT MEDICAL SAFETY MESSAGE"):
                response = messages["emergency"]
            elif response.startswith("You deserve support right now"):
                response = messages["wellbeing"]
            elif response.startswith("I couldn't confidently match"):
                response = messages["fallback"]
            else:
                response = messages["english_notice"] + "\n\n" + response
        if not response.startswith("DUBAI / UAE CONTACTS"):
            response = response.replace("998", emergency_number).replace("UAE", location_name)
        self._append("HEALAURA", response, "brand")
        if self.touch_mode:
            self.root.after_idle(self._focus_entry)

    def quick_ask(self, question):
        self.entry.delete(0, "end")
        self.entry.insert(0, question)
        self.ask()


if __name__ == "__main__":
    root = tk.Tk()
    HealAuraApp(root)
    root.mainloop()
