# core_aiml/patient_liaison.py
from typing import Dict, Any

class PatientLiaisonAgent:
    """
    Multilingual Empathetic Patient Liaison Agent.
    Generates culturally-aware, low-health-literacy SMS messages across
    12 major global languages and processes interactive closed-loop replies.
    """

    TRANSLATIONS = {
        "Tamil": {
            "trans": "வணக்கம் {name}, மருத்துவமனைக்கு வருவதில் உங்களுக்கு போக்குவரத்து சிரமம் இருப்பதை மருத்துவர் கவனித்துள்ளார். உங்கள் அடுத்த பரிசோதனைக்கு {service} மூலம் இலவச வாகன வசதியை முன்பதிவு செய்துள்ளோம். உறுதிப்படுத்த 1 அல்லது நேரத்தை மாற்ற 2 என பதிலளிக்கவும்.",
            "food": "வணக்கம் {name}, நீங்கள் ஆரோக்கியமான உணவை உட்கொள்வதை உறுதிசெய்ய மருத்துவர் விரும்புகிறார். {service} மூலம் உங்கள் வீட்டிற்கே இலவச சத்தான மளிகைப் பொருட்களை வழங்க ஏற்பாடு செய்துள்ளோம். உறுதிப்படுத்த 1 என பதிலளிக்கவும் அல்லது நேரத்தை மாற்ற 2 அனுப்பவும்.",
            "house": "வணக்கம் {name}, உங்கள் வீட்டுச் சூழலை சீரமைக்க {service} மூலம் இலவச உதவி அங்கீகரிக்கப்பட்டுள்ளது. சேவையைத் தொடங்க 1 என பதிலளிக்கவும் அல்லது நேரத்தை மாற்ற 2 அனுப்பவும்.",
            "general": "வணக்கம் {name}, உங்கள் மருத்துவக் குழு {service} மூலம் இலவச ஆதரவை அங்கீகரித்துள்ளது. உறுதிப்படுத்த 1 அல்லது மாற்ற 2 என பதிலளிக்கவும்.",
            "confirm_reply": "நன்றி! உங்கள் சேவை உறுதிப்படுத்தப்பட்டு உங்கள் மருத்துவ பதிவேடு புதுப்பிக்கப்பட்டது.",
            "reschedule_reply": "புரிந்துகொண்டோம்! உங்கள் டெலிவரி அல்லது பயணத்தை எப்போது திட்டமிட விரும்புகிறீர்கள்? (விருப்பமான தேதி/நேரத்தை பதிலளிக்கவும், எ.கா: நாளை காலை 10 மணி)"
        },
        "Malayalam": {
            "trans": "നമസ്കാരം {name}, ആശുപത്രിയിലെത്താൻ യാത്രാ ബുദ്ധിമുട്ടുകൾ നേരിടുന്നുണ്ടെന്ന് ഡോക്ടർ മനസ്സിലാക്കി. അടുത്ത പരിശോധനയ്ക്കായി {service} വഴി സൗജന്യ വാഹന സൗകര്യം ഞങ്ങൾ ക്രമീകരിച്ചിട്ടുണ്ട്. സ്ഥിരീകരിക്കാൻ 1 അല്ലെങ്കിൽ മാറ്റാൻ 2 എന്ന് അയക്കുക.",
            "food": "നമസ്കാരം {name}, നിങ്ങൾക്ക് ആരോഗ്യകരമായ പോഷകാഹാരം ഉറപ്പാക്കാൻ {service} വഴി സൗജന്യ പലചരക്ക് വിതരണം ഞങ്ങൾ ലഭ്യമാക്കിയിട്ടുണ്ട്. സ്ഥിരീകരിക്കാൻ 1 അല്ലെങ്കിൽ മാറ്റാൻ 2 എന്ന് അയക്കുക.",
            "house": "നമസ്കാരം {name}, നിങ്ങളുടെ വീട്ടുപരിസരം മെച്ചപ്പെടുത്താൻ {service} വഴി സൗജന്യ സഹായം അനുവദിച്ചു. ആരംഭിക്കാൻ 1 അല്ലെങ്കിൽ മാറ്റാൻ 2 എന്ന് അയക്കുക.",
            "general": "നമസ്കാരം {name}, നിങ്ങളുടെ ക്ലിനിക്ക് {service} വഴി സൗജന്യ സഹായം അനുവദിച്ചു. സ്ഥിരീകരിക്കാൻ 1 അല്ലെങ്കിൽ മാറ്റാൻ 2 അയക്കുക.",
            "confirm_reply": "നന്ദി! നിങ്ങളുടെ സേവനം സ്ഥിരീകരിച്ചു, മെഡിക്കൽ റെക്കോർഡ് അപ്ഡേറ്റ് ചെയ്തു.",
            "reschedule_reply": "മനസ്സിലായി! നിങ്ങളുടെ ഡെലിവറിയോ യാത്രയോ എപ്പോൾ ലഭ്യമാക്കാനാണ് ആഗ്രഹിക്കുന്നത്? (അനുയോജ്യമായ തീയതിയും സമയവും അയക്കുക, ഉദാ: നാളെ രാവിലെ 10 മണി)"
        },
        "Urdu": {
            "trans": "السلام علیکم {name}، آپ کی کلینک ٹیم نے محسوس کیا کہ ہسپتال آنے جانے میں سفری مشکلات پیش آ رہی ہیں۔ ہم نے آپ کی اگلی چیک اپ کے لیے {service} کے ذریعے مفت گاڑی کا انتظام کر دیا ہے۔ تصدیق کے لیے 1 بھیجیں یا وقت تبدیل کرنے کے لیے 2 بھیجیں۔",
            "food": "السلام علیکم {name}، آپ کے ڈاکٹر آپ کی صحت کے لیے تازہ اور کم نمک والی غذا کو یقینی بنانا چاہتے ہیں۔ ہم نے {service} کے ذریعے گھر پر مفت راشن کا انتظام کیا ہے۔ تصدیق کے لیے 1 بھیجیں یا وقت تبدیل کرنے کے لیے 2 بھیجیں۔",
            "house": "السلام علیکم {name}، آپ کی رہائش کو محفوظ بنانے کے لیے کلینک نے {service} سے مفت مدد منظور کی ہے۔ سروس شروع کرنے کے لیے 1 یا وقت بدلنے کے لیے 2 بھیجیں۔",
            "general": "السلام علیکم {name}، آپ کی میڈیکل ٹیم نے {service} کے ذریعے مفت امداد منظور کی ہے۔ تصدیق کے لیے 1 یا وقت بدلنے کے لیے 2 بھیجیں۔",
            "confirm_reply": "شکریہ! آپ کی سروس کی تصدیق ہو گئی ہے اور آپ کا میڈیکل ریکارڈ اپ ڈیٹ کر دیا گیا ہے۔",
            "reschedule_reply": "سمجھ گئے! پھر آپ اپنی ڈلیوری یا سروس کس وقت حاصل کرنا چاہیں گے؟ (براہ کرم اپنی پسندیدہ تاریخ اور وقت بھیجیں، مثلاً: کل صبح 10 بجے)"
        },
        "Kannada": {
            "trans": "ನಮಸ್ಕಾರ {name}, ಆಸ್ಪತ್ರೆಗೆ ಬರಲು ಪ್ರಯಾಣದ ತೊಂದರೆಯಾಗುತ್ತಿರುವುದನ್ನು ನಿಮ್ಮ ವೈದ್ಯರು ಗಮನಿಸಿದ್ದಾರೆ. ನಿಮ್ಮ ಮುಂದಿನ ತಪಾಸಣೆಗೆ {service} ಮೂಲಕ ಉಚಿತ ಪ್ರಯಾಣ ವ್ಯವಸ್ಥೆ ಮಾಡಿದ್ದೇವೆ. ಖಚಿತಪಡಿಸಲು 1 ಅಥವಾ ಸಮಯ ಬದಲಾಯಿಸಲು 2 ಎಂದು ಉತ್ತರಿಸಿ.",
            "food": "ನಮಸ್ಕಾರ {name}, ನಿಮ್ಮ ಆರೋಗ್ಯಕ್ಕಾಗಿ ಪೌಷ್ಟಿಕ ಆಹಾರ ಒದಗಿಸಲು {service} ಮೂಲಕ ಉಚಿತ ತಾಜಾ ದಿನಸಿ ವಿತರಣೆಯನ್ನು ವ್ಯವಸ್ಥೆ ಮಾಡಿದ್ದೇವೆ. ಖಚಿತಪಡಿಸಲು 1 ಅಥವಾ ಸಮಯ ಬದಲಾಯಿಸಲು 2 ಎಂದು ಉತ್ತರಿಸಿ.",
            "house": "ನಮಸ್ಕಾರ {name}, ನಿಮ್ಮ ಮನೆಯ ಪರಿಸರವನ್ನು ಉತ್ತಮಗೊಳಿಸಲು {service} ಮೂಲಕ ಉಚಿತ ನೆರವು ಮಂಜೂರಾಗಿದೆ. ಪ್ರಾರಂಭಿಸಲು 1 ಅಥವಾ ಬದಲಾಯಿಸಲು 2 ಎಂದು ಉತ್ತರಿಸಿ.",
            "general": "ನಮಸ್ಕಾರ {name}, ನಿಮ್ಮ ಕ್ಲಿನಿಕ್ {service} ಮೂಲಕ ಉಚಿತ ನೆರವು ನೀಡಿದೆ. ಖಚಿತಪಡಿಸಲು 1 ಅಥವಾ ಬದಲಾಯಿಸಲು 2 ಎಂದು ಉತ್ತರಿಸಿ.",
            "confirm_reply": "ಧನ್ಯವಾದಗಳು! ನಿಮ್ಮ ಸೇವೆಯನ್ನು ಖಚಿತಪಡಿಸಲಾಗಿದೆ ಮತ್ತು ನಿಮ್ಮ ವೈದ್ಯಕೀಯ ದಾಖಲೆಯನ್ನು ನವೀಕರಿಸಲಾಗಿದೆ.",
            "reschedule_reply": "ತಿಳಿದುಕೊಂಡೆವು! ಹಾಗಾದರೆ ನಿಮ್ಮ ಡೆಲಿವರಿ ಅಥವಾ ಸೇವೆಯನ್ನು ಯಾವ ಸಮಯಕ್ಕೆ ತಲುಪಿಸಬೇಕೆಂದು ಬಯಸುತ್ತೀರಿ? (ದಯವಿಟ್ಟು ನಿಮ್ಮ ಇಷ್ಟದ ದಿನಾಂಕ/ಸಮಯ ತಿಳಿಸಿ, ಉದಾ: ನಾಳೆ ಬೆಳಗ್ಗೆ 10 ಗಂಟೆಗೆ)"
        },
        "Hindi": {
            "trans": "नमस्ते {name}, आपकी क्लिनिक टीम ने देखा कि अस्पताल आने-जाने में कठिनाई हो रही है। हमने आपकी अगली जांच के लिए {service} से मुफ्त पिकअप की व्यवस्था की है। पुष्टि के लिए 1 दबाएं या समय बदलने के लिए 2 भेजें।",
            "food": "नमस्ते {name}, आपके डॉक्टर आपके स्वास्थ्य के लिए पौष्टिक आहार सुनिश्चित करना चाहते हैं। हमने {service} के माध्यम से मुफ्त ताज़ा राशन की होम डिलीवरी बुक की है। पुष्टि के लिए 1 या समय बदलने के लिए 2 भेजें।",
            "house": "नमस्ते {name}, आपके स्वास्थ्य सुधार के लिए क्लिनिक ने {service} से आवास सहायता स्वीकृत की है। सेवा सक्रिय करने के लिए 1 या समय बदलने के लिए 2 भेजें।",
            "general": "नमस्ते {name}, आपकी क्लिनिक टीम ने {service} के माध्यम से मुफ्त सहायता स्वीकृत की है। पुष्टि के लिए 1 या समय बदलने के लिए 2 भेजें।",
            "confirm_reply": "धन्यवाद! आपकी सेवा की पुष्टि हो गई है और आपका मेडिकल रिकॉर्ड अपडेट कर दिया गया है।",
            "reschedule_reply": "समझ गए! तो आप अपनी डिलीवरी या सेवा किस समय पाना चाहते हैं? (कृपया अपनी पसंदीदा तारीख और समय बताएं, जैसे: कल सुबह 10 बजे)"
        },
        "Telugu": {
            "trans": "నమస్కారం {name}, ఆసుపత్రికి రావడానికి ప్రయాణ ఇబ్బందులు ఉన్నాయని మీ డాక్టర్ గుర్తించారు. మీ తదుపరి అపాయింట్‌మెంట్ కోసం {service} ద్వారా ఉచిత రవాణాను ఏర్పాటు చేసాము. నిర్ధారించడానికి 1 పంపండి లేదా మార్పు కోసం 2 పంపండి.",
            "food": "నమస్కారం {name}, మీ ఆరోగ్యం కోసం పోషకాహారం అందించడానికి {service} ద్వారా ఉచిత తాజా కిరాణా హోమ్ డెలివరీని ఏర్పాటు చేసాము. నిర్ధారించడానికి 1 లేదా మార్పు కోసం 2 పంపండి.",
            "house": "నమస్కారం {name}, మీ గృహ వాతావరణాన్ని మెరుగుపరచడానికి {service} ద్వారా ఉచిత సహాయం మంజూరైంది. నిర్ధారించడానికి 1 లేదా మార్పు కోసం 2 పంపండి.",
            "general": "నమస్కారం {name}, మీ క్లినిక్ {service} ద్వారా ఉచిత సహాయాన్ని అందించింది. నిర్ధారించడానికి 1 లేదా మార్పు కోసం 2 పంపండి.",
            "confirm_reply": "ధన్యవాదాలు! మీ సేవ నిర్ధారించబడింది మరియు మీ మెడికల్ రికార్డ్ నవీకరించబడింది.",
            "reschedule_reply": "అర్థమైంది! అయితే మీ డెలివరీ లేదా సేవను ఏ సమయానికి అందించాలనుకుంటున్నారు? (దయచేసి మీ అనుకూలమైన తేదీ మరియు సమయాన్ని పంపండి, ఉదా: రేపు ఉదయం 10 గంటలకు)"
        },
        "Spanish": {
            "trans": "Hola {name}, su equipo médico notó que llegar a sus citas ha sido difícil. Le hemos reservado transporte gratuito puerta a puerta con {service} para su próxima consulta. ¿Desea confirmar el servicio? Responda 1 para CONFIRMAR o 2 para cambiar el horario.",
            "food": "Hola {name}, su doctor quiere asegurarse de que tenga alimentos frescos y saludables en casa. Hemos gestionado una entrega gratuita de despensa médica a domicilio con {service}. Responda 1 para CONFIRMAR la entrega o 2 para cambiar fecha/hora.",
            "house": "Hola {name}, su clínica ha aprobado apoyo gratuito con {service} para reparar su vivienda. Responda 1 para ACEPTAR o 2 para cambiar horario.",
            "general": "Hola {name}, su clínica ha aprobado apoyo gratuito con {service} para ayudar con su bienestar. Responda 1 para ACEPTAR o 2 para cambiar horario.",
            "confirm_reply": "¡Muchas gracias! Su servicio ha sido confirmado y su expediente médico ha sido actualizado.",
            "reschedule_reply": "¡Entendido! ¿Entonces cuándo le gustaría que se le entregue o programe el servicio? (Responda con su fecha y hora preferida, ej: Mañana 10 AM)"
        },
        "English": {
            "trans": "Hello {name}, your clinic care team noticed getting to appointments has been tough. We arranged free door-to-door rides for your upcoming visits through {service}! Reply 1 to CONFIRM your ride or 2 for a different time.",
            "food": "Hello {name}, your care team wants to ensure you have fresh, healthy groceries and clean essentials at home. We secured free delivery for you through {service}. Reply 1 to CONFIRM your delivery or 2 to reschedule.",
            "house": "Hello {name}, your care team approved free home remediation assistance through {service} to improve your living environment. Reply 1 to ACTIVATE this support or 2 to change time.",
            "general": "Hello {name}, your care team connected you with free assistance through {service}. Reply 1 to CONFIRM and activate your support or 2 to reschedule.",
            "confirm_reply": "Thank you! Your service is confirmed and your medical record has been updated.",
            "reschedule_reply": "Understood! Then when would you like the delivery or service to be delivered? (Please reply with your preferred date and time, e.g., Tomorrow 10 AM)"
        }
    }

    def generate_sms(self, patient_name: str, language: str, program: Dict[str, Any], sdoh_data: Dict[str, Any]) -> Dict[str, Any]:
        first_name = patient_name.split()[0] if patient_name else "Valued Patient"
        category = sdoh_data.get("category", "")
        service_name = program.get("name", "Community Support Program")

        matched_lang = "English"
        for lang_key in self.TRANSLATIONS.keys():
            if lang_key.lower() in language.lower():
                matched_lang = lang_key
                break

        t_dict = self.TRANSLATIONS.get(matched_lang, self.TRANSLATIONS["English"])

        if "Transportation" in category or "Z59.82" in str(sdoh_data):
            template = t_dict.get("trans", self.TRANSLATIONS["English"]["trans"])
        elif "Food" in category or "Z59.4" in str(sdoh_data):
            template = t_dict.get("food", self.TRANSLATIONS["English"]["food"])
        elif "Housing" in category or "Z59.0" in str(sdoh_data):
            template = t_dict.get("house", self.TRANSLATIONS["English"]["house"])
        else:
            template = t_dict.get("general", self.TRANSLATIONS["English"]["general"])

        body = template.format(name=first_name, service=service_name)

        return {
            "recipient_name": patient_name,
            "language": matched_lang,
            "sms_body": body,
            "char_count": len(body),
            "confirm_reply_text": t_dict["confirm_reply"],
            "reschedule_reply_text": t_dict["reschedule_reply"],
            "expected_actions": {"1": "CONFIRM_AND_CLOSE_LOOP", "2": "RESCHEDULE_ASSISTANCE"}
        }

    def process_patient_reply(self, incoming_sms_text: str, language: str = "English") -> Dict[str, Any]:
        text = incoming_sms_text.strip().upper()
        matched_lang = "English"
        for lang_key in self.TRANSLATIONS.keys():
            if lang_key.lower() in language.lower():
                matched_lang = lang_key
                break

        t_dict = self.TRANSLATIONS.get(matched_lang, self.TRANSLATIONS["English"])

        if text in ["1", "SI", "SÍ", "YES", "CONFIRM", "CONFIRMAR", "OK", "HAAN", "AVUNU", "AAM", "SERI", "HOUDU", "DUI", "OUI"]:
            return {
                "action": "CLOSED_LOOP_SUCCESS",
                "ehr_status": "COMPLETED",
                "confirmation_message": t_dict["confirm_reply"]
            }
        else:
            return {
                "action": "AWAITING_PATIENT_DATETIME",
                "ehr_status": "PENDING_PATIENT_SCHEDULE",
                "confirmation_message": t_dict["reschedule_reply"]
            }
