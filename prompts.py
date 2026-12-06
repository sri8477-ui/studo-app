import base64
import json
import os
from google import genai
from google.genai import types

LANGUAGES = [
    "English",
    "Hindi",
    "Telugu",
    "Tamil",
    "Kannada",
    "Malayalam",
    "Marathi",
    "Bengali",
    "Gujarati",
    "Punjabi",
]

LANG_CODES = {
    "English": "en-IN",
    "Hindi": "hi-IN",
    "Telugu": "te-IN",
    "Tamil": "ta-IN",
    "Kannada": "kn-IN",
    "Malayalam": "ml-IN",
    "Marathi": "mr-IN",
    "Bengali": "bn-IN",
    "Gujarati": "gu-IN",
    "Punjabi": "pa-IN",
}

LEARNABLE_LANGUAGES = [
    "French",
    "Telugu",
    "Spanish",
    "Advanced English",
    "Mandarin Chinese",
    "Japanese",
    "Korean",
    "German",
    "Arabic",
    "Portuguese",
    "Russian",
    "Italian",
    "Hindi",
    "Tamil",
    "Kannada",
    "Malayalam",
    "Marathi",
    "Bengali",
    "Gujarati",
    "Punjabi",
    "Urdu",
    "Odia",
    "Assamese",
    "Sanskrit",
    "Nepali",
    "Sinhala",
    "Pashto",
    "Dari (Persian)",
    "Persian (Farsi)",
    "Turkish",
    "Vietnamese",
    "Thai",
    "Indonesian",
    "Malay",
    "Filipino (Tagalog)",
    "Cebuano",
    "Javanese",
    "Khmer",
    "Burmese",
    "Lao",
    "Mongolian",
    "Dzongkha",
    "Hebrew",
    "Amharic",
    "Tigrinya",
    "Swahili",
    "Zulu",
    "Xhosa",
    "Afrikaans",
    "Hausa",
    "Yoruba",
    "Igbo",
    "Somali",
    "Kinyarwanda",
    "Shona",
    "Sango",
    "Dutch",
    "Polish",
    "Ukrainian",
    "Romanian",
    "Czech",
    "Slovak",
    "Hungarian",
    "Greek",
    "Swedish",
    "Norwegian",
    "Danish",
    "Finnish",
    "Estonian",
    "Latvian",
    "Lithuanian",
    "Bulgarian",
    "Serbian",
    "Croatian",
    "Bosnian",
    "Slovenian",
    "Albanian",
    "Macedonian",
    "Belarusian",
    "Georgian",
    "Armenian",
    "Azerbaijani",
    "Uzbek",
    "Kazakh",
    "Turkmen",
    "Kyrgyz",
    "Tajik",
    "Irish",
    "Welsh",
    "Scottish Gaelic",
    "Catalan",
    "Basque",
    "Galician",
    "Maltese",
    "Icelandic",
    "Quechua",
    "Aymara",
    "Guarani",
    "Haitian Creole",
    "Maori",
    "Samoan",
    "Tongan",
    "Fijian",
]

LEARN_LANG_SPEECH_CODES = {
    "French": "fr-FR",
    "Telugu": "te-IN",
    "Spanish": "es-ES",
    "Advanced English": "en-GB",
    "Mandarin Chinese": "zh-CN",
    "Japanese": "ja-JP",
    "Korean": "ko-KR",
    "German": "de-DE",
    "Arabic": "ar-SA",
    "Portuguese": "pt-PT",
    "Russian": "ru-RU",
    "Italian": "it-IT",
    "Hindi": "hi-IN",
    "Tamil": "ta-IN",
    "Kannada": "kn-IN",
    "Malayalam": "ml-IN",
    "Marathi": "mr-IN",
    "Bengali": "bn-IN",
    "Gujarati": "gu-IN",
    "Punjabi": "pa-IN",
    "Urdu": "ur-PK",
    "Odia": "or-IN",
    "Assamese": "as-IN",
    "Nepali": "ne-NP",
    "Sinhala": "si-LK",
    "Turkish": "tr-TR",
    "Vietnamese": "vi-VN",
    "Thai": "th-TH",
    "Indonesian": "id-ID",
    "Malay": "ms-MY",
    "Filipino (Tagalog)": "fil-PH",
    "Hebrew": "he-IL",
    "Swahili": "sw-KE",
    "Dutch": "nl-NL",
    "Polish": "pl-PL",
    "Ukrainian": "uk-UA",
    "Romanian": "ro-RO",
    "Czech": "cs-CZ",
    "Hungarian": "hu-HU",
    "Greek": "el-GR",
    "Swedish": "sv-SE",
    "Norwegian": "nb-NO",
    "Danish": "da-DK",
    "Finnish": "fi-FI",
}

LANGUAGE_WRITING_GUIDES = {
    "English": {
        "script": "Latin alphabet (English)",
        "how_to_write": [
            "Start with a clear thesis or direct answer sentence, then support it with concrete examples or steps.",
            "Keep sentences active and varied in length; avoid robotic filler or repetitive transitions.",
            "Use accurate subject terms, define key words briefly, and end with a clean takeaway or final check.",
        ],
        "sample_phrase": "First, identify what the question asks, apply the core rule step by step, and verify the result.",
    },
    "Hindi": {
        "script": "Devanagari (देवनागरी)",
        "how_to_write": [
            "स्पष्ट और सहज हिंदी में लिखें; अनावश्यक कठिन शब्दों के बजाय सरल व सटीक शब्दावली चुनें।",
            "मुख्य विचार या उत्तर से शुरुआत करें, फिर उदाहरण और चरण-दर-चरण तर्क जोड़ें।",
            "मात्रा, विराम चिह्न और वाक्य संरचना पर ध्यान दें ताकि पढ़ने में प्रवाह स्वाभाविक लगे।",
        ],
        "sample_phrase": "पहले प्रश्न का मुख्य बिंदु समझें, फिर नियम और उदाहरण के साथ क्रमवार उत्तर लिखें।",
    },
    "Telugu": {
        "script": "Telugu script (తెలుగు లిపి)",
        "how_to_write": [
            "సరళమైన, స్పష్టమైన తెలుగులో రాయండి; అవసరం లేని క్లిష్ట పదాల కంటే సులభంగా అర్థమయ్యే పదాలను వాడండి.",
            "ముందు ప్రధాన భావన లేదా సమాధానం చెప్పి, ఆపై ఉదాహరణలు మరియు వరుస దశలను వివరించండి.",
            "విభక్తులు, వాక్య నిర్మాణం, విరామ చిహ్నాలు సరిగ్గా ఉండేలా చూసుకుంటూ సహజ శైలిలో రాయండి.",
        ],
        "sample_phrase": "ముందు ప్రశ్న అడిగే అంశాన్ని గుర్తించి, నియమం మరియు ఉదాహరణతో వరుసగా జవాబు రాయండి.",
    },
    "Tamil": {
        "script": "Tamil script (தமிழ் எழுத்து)",
        "how_to_write": [
            "தெளிவான, இயல்பான தமிழில் எழுதுங்கள்; தேவையற்ற கடின சொற்களைத் தவிர்த்து எளிய சொற்களைப் பயன்படுத்துங்கள்.",
            "முதலில் முக்கியக் கருத்தைச் சொல்லி, பிறகு எடுத்துக்காட்டுகள் மற்றும் படிப்படியான விளக்கத்தைத் தாருங்கள்.",
            "சரியான சொல் தேர்வு, நிறுத்தற்குறிகள் மற்றும் இயல்பான வாக்கிய அமைப்புடன் எழுதுங்கள்.",
        ],
        "sample_phrase": "முதலில் கேள்வியின் முக்கியக் கருத்தைக் கண்டறிந்து, விதி மற்றும் உதாரணத்துடன் படிப்படியாக எழுதுங்கள்.",
    },
    "Kannada": {
        "script": "Kannada script (ಕನ್ನಡ ಲಿಪಿ)",
        "how_to_write": [
            "ಸರಳ ಮತ್ತು ಸ್ಪಷ್ಟವಾದ ಕನ್ನಡದಲ್ಲಿ ಬರೆಯಿರಿ; ಅನಗತ್ಯ ಕಠಿಣ ಪದಗಳ ಬದಲು ಸುಲಭವಾಗಿ ಅರ್ಥವಾಗುವ ಪದಗಳನ್ನು ಬಳಸಿ.",
            "ಮೊದಲು ಮುಖ್ಯ ಅಂಶ ಅಥವಾ ಉತ್ತರವನ್ನು ನೀಡಿ, ನಂತರ ಉದಾಹರಣೆಗಳು ಮತ್ತು ಹಂತ ಹಂತದ ವಿವರಣೆ ಬರೆಯಿರಿ.",
            "ವಾಕ್ಯ ರಚನೆ ಮತ್ತು ವಿರಾಮ ಚಿಹ್ನೆಗಳನ್ನು ಸರಿಯಾಗಿ ಬಳಸಿ ಸಹಜವಾಗಿ ಓದುವಂತೆ ಬರೆಯಿರಿ.",
        ],
        "sample_phrase": "ಮೊದಲು ಪ್ರಶ್ನೆಯ ಮುಖ್ಯ ಅಂಶವನ್ನು ಗುರುತಿಸಿ, ನಿಯಮ ಮತ್ತು ಉದಾಹರಣೆಯೊಂದಿಗೆ ಹಂತವಾಗಿ ಉತ್ತರ ಬರೆಯಿರಿ.",
    },
    "Malayalam": {
        "script": "Malayalam script (മലയാളം ലിപി)",
        "how_to_write": [
            "ലളിതവും വ്യക്തവുമായ മലയാളത്തിൽ എഴുതുക; അനാവശ്യമായി സങ്കീർണ്ണമായ വാക്കുകൾ ഒഴിവാക്കി സ്വാഭാവിക പദങ്ങൾ ഉപയോഗിക്കുക.",
            "ആദ്യം പ്രധാന ആശയം അല്ലെങ്കിൽ ഉത്തരം വ്യക്തമാക്കുക, തുടർന്ന് ഉദാഹരണങ്ങളും ഘട്ടം ഘട്ടമായ വിശദീകരണവും നൽകുക.",
            "വാക്യഘടനയും ചിഹ്നങ്ങളും ശരിയായി ഉപയോഗിച്ച് വായിക്കാൻ എളുപ്പമുള്ള രീതിയിൽ എഴുതുക.",
        ],
        "sample_phrase": "ആദ്യം ചോദ്യത്തിന്റെ പ്രധാന ആശയം മനസ്സിലാക്കി, നിയമവും ഉദാഹരണവും ചേർത്ത് ഘട്ടമായി ഉത്തരം എഴുതുക.",
    },
    "Marathi": {
        "script": "Devanagari (देवनागरी)",
        "how_to_write": [
            "सोप्या आणि स्पष्ट मराठीत लिहा; अनावश्यक अवघड शब्दांऐवजी नेमके आणि समजण्यास सोपे शब्द वापरा.",
            "सुरुवातीला मुख्य मुद्दा किंवा उत्तर मांडा, त्यानंतर उदाहरणे आणि टप्प्याटप्प्याने स्पष्टीकरण द्या.",
            "योग्य विरामचिन्हे आणि नैसर्गिक वाक्यरचना ठेवून उत्तर सुटसुटीत लिहा.",
        ],
        "sample_phrase": "प्रथम प्रश्नाचा मुख्य मुद्दा ओळखा, नंतर नियम व उदाहरणासह टप्प्याटप्प्याने उत्तर लिहा.",
    },
    "Bengali": {
        "script": "Bengali script (বাংলা লিপি)",
        "how_to_write": [
            "সহজ ও স্পষ্ট বাংলায় লিখুন; অপ্রয়োজনীয় জটিল শব্দের বদলে সাবলীল ও বোধগম্য শব্দ ব্যবহার করুন।",
            "শুরুতে মূল ধারণা বা উত্তর তুলে ধরুন, তারপর উদাহরণ ও ধাপে ধাপে ব্যাখ্যা যুক্ত করুন।",
            "যতিচিহ্ন ও স্বাভাবিক বাক্যগঠন বজায় রেখে লেখাটি প্রাঞ্জল রাখুন।",
        ],
        "sample_phrase": "প্রথমে প্রশ্নের মূল বিষয় বুঝে নিন, তারপর নিয়ম ও উদাহরণসহ ধাপে ধাপে উত্তর লিখুন।",
    },
    "Gujarati": {
        "script": "Gujarati script (ગુજરાતી લિપિ)",
        "how_to_write": [
            "સરળ અને સ્પષ્ટ ગુજરાતીમાં લખો; બિનજરૂરી અઘરા શબ્દોને બદલે સરળ અને ચોક્કસ શબ્દો પસંદ કરો.",
            "શરૂઆતમાં મુખ્ય મુદ્દો અથવા જવાબ આપો, પછી ઉદાહરણ અને તબક્કાવાર સમજૂતી લખો.",
            "વિરામચિહ્નો અને સ્વાભાવિક વાક્યરચના સાથે લખાણ વાંચવામાં સરળ રાખો.",
        ],
        "sample_phrase": "પહેલાં પ્રશ્નનો મુખ્ય મુદ્દો સમજો, પછી નિયમ અને ઉદાહરણ સાથે તબક્કાવાર જવાબ લખો.",
    },
    "Punjabi": {
        "script": "Gurmukhi (ਗੁਰਮੁਖੀ)",
        "how_to_write": [
            "ਸੌਖੀ ਅਤੇ ਸਪਸ਼ਟ ਪੰਜਾਬੀ ਵਿੱਚ ਲਿਖੋ; ਬੇਲੋੜੇ ਔਖੇ ਸ਼ਬਦਾਂ ਦੀ ਥਾਂ ਸੌਖੇ ਤੇ ਢੁਕਵੇਂ ਸ਼ਬਦ ਵਰਤੋ।",
            "ਸ਼ੁਰੂ ਵਿੱਚ ਮੁੱਖ ਨੁਕਤਾ ਜਾਂ ਜਵਾਬ ਦੱਸੋ, ਫਿਰ ਉਦਾਹਰਨਾਂ ਅਤੇ ਪੜਾਅਵਾਰ ਵਿਆਖਿਆ ਲਿਖੋ।",
            "ਵਿਰਾਮ ਚਿੰਨ੍ਹਾਂ ਅਤੇ ਕੁਦਰਤੀ ਵਾਕ ਬਣਤਰ ਨਾਲ ਲਿਖਤ ਨੂੰ ਸਪਸ਼ਟ ਅਤੇ ਪੜ੍ਹਨਯੋਗ ਰੱਖੋ।",
        ],
        "sample_phrase": "ਪਹਿਲਾਂ ਸਵਾਲ ਦਾ ਮੁੱਖ ਨੁਕਤਾ ਸਮਝੋ, ਫਿਰ ਨਿਯਮ ਅਤੇ ਉਦਾਹਰਨ ਨਾਲ ਪੜਾਅਵਾਰ ਜਵਾਬ ਲਿਖੋ।",
    },
}

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
MAX_PDF_BYTES = 20 * 1024 * 1024


def _get_client() -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        return genai.Client(api_key=api_key)
    return genai.Client()


def _build_pdf_parts(pdf_files) -> list:
    parts = []
    if pdf_files:
        for f in pdf_files:
            data = f.getvalue()
            if data and len(data) <= MAX_PDF_BYTES:
                try:
                    parts.append(types.Part.from_bytes(data=data, mime_type="application/pdf"))
                except Exception:
                    parts.append({
                        "inline_data": {
                            "mime_type": "application/pdf",
                            "data": base64.b64encode(data).decode("ascii"),
                        }
                    })
    return parts


def _extract_json_object(text: str) -> dict | None:
    cleaned = (text or "").strip()
    if not cleaned:
        return None
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()
    try:
        parsed = json.loads(cleaned)
        return parsed if isinstance(parsed, dict) else None
    except Exception:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end != -1 and end > start:
            try:
                parsed = json.loads(cleaned[start : end + 1])
                return parsed if isinstance(parsed, dict) else None
            except Exception:
                return None
        return None


def _generate_json(contents, fallback: dict) -> dict:
    try:
        client = _get_client()
        json_instruction = "\n\nRespond ONLY with a single valid JSON object. Do not include markdown fences or extra commentary."
        if isinstance(contents, str):
            payload_input = contents + json_instruction
        elif isinstance(contents, list):
            payload_input = [*contents, json_instruction]
        else:
            payload_input = str(contents) + json_instruction

        interaction = client.interactions.create(
            model=MODEL_NAME,
            input=payload_input,
        )
        raw = getattr(interaction, "output_text", None)
        if not raw and hasattr(interaction, "outputs"):
            texts = [
                getattr(step, "text", "")
                for step in (interaction.outputs or [])
                if getattr(step, "text", "")
            ]
            raw = "\n".join(texts)

        parsed = _extract_json_object(raw or "")
        if isinstance(parsed, dict):
            parsed["_status"] = "ok"
            return parsed
        out = dict(fallback)
        out["_status"] = "warning"
        out["_error"] = "Model returned non-JSON text; using fallback."
        return out
    except Exception as exc:
        out = dict(fallback)
        out["_status"] = "error"
        out["_error"] = str(exc)
        return out


def generate_concept_pack(topic: str, language: str, grade_band: str) -> dict:
    prompt = f"""
Create a clear interactive lesson for {grade_band} in {language} on: {topic}.
Return ONLY valid JSON with:
- "title": string
- "analogy": string
- "how_it_works": list of 3-5 short step strings
- "exam_keywords": list of 3-5 key term strings
- "slider": {{"name": string, "unit": string, "min": 0, "max": 100, "default": 50, "low_effect": string, "mid_effect": string, "high_effect": string}}
- "logic_steps": list of 4 ordered step strings
- "logic_reasons": list of 4 reason strings matching each step
"""
    fallback = {
        "title": topic,
        "analogy": f"Think of {topic} like a simple daily routine where each step passes energy or action forward.",
        "how_it_works": [
            f"Start with the main input or condition in {topic}.",
            "Observe how the system responds step by step.",
            "Record the final result and check its units or rule.",
        ],
        "exam_keywords": [f"{topic} — core idea to revise", "Key rule — state clearly with units"],
        "slider": {
            "name": "Intensity Level",
            "unit": "%",
            "min": 0,
            "max": 100,
            "default": 50,
            "low_effect": "At low levels, the effect is small and gradual.",
            "mid_effect": "At moderate levels, the effect is steady and balanced.",
            "high_effect": "At high levels, the effect becomes strong or reaches its limit.",
        },
        "logic_steps": [
            "Identify the given information",
            "Pick the matching concept or formula",
            "Apply the step carefully",
            "Verify the final result",
        ],
        "logic_reasons": [
            "You need clear inputs before choosing a method.",
            "The right rule connects inputs to the target.",
            "Careful steps prevent calculation or sign errors.",
            "Checking ensures the answer makes sense.",
        ],
    }
    return _generate_json(prompt, fallback)


def compare_two_concepts(item_a: str, item_b: str, language: str, grade_band: str) -> dict:
    prompt = f"""
Compare "{item_a}" vs "{item_b}" for {grade_band} in {language}.
Return ONLY valid JSON with:
- "title": string
- "one_line_verdict": string
- "rows": list of 4-6 objects with "aspect", "first_item", "second_item", and "key_difference"
- "when_to_use_a": string
- "when_to_use_b": string
- "common_exam_trap": string
"""
    fallback = {
        "title": f"{item_a} vs {item_b}",
        "one_line_verdict": f"{item_a} and {item_b} are related, but differ in how they work and when they apply.",
        "rows": [
            {
                "aspect": "Core Meaning",
                "first_item": f"Main idea of {item_a}",
                "second_item": f"Main idea of {item_b}",
                "key_difference": "Different mechanism or definition",
            }
        ],
        "when_to_use_a": f"Use {item_a} when its specific condition or rule matches.",
        "when_to_use_b": f"Use {item_b} when its specific condition or rule matches.",
        "common_exam_trap": "Do not mix up their definitions or units in short-answer questions.",
    }
    return _generate_json(prompt, fallback)


def generate_formula_sheet(chapter: str, language: str, grade_band: str) -> dict:
    prompt = f"""
Create a formula sheet for {grade_band} in {language} for chapter: {chapter}.
Return ONLY valid JSON with:
- "chapter_title": string
- "formulas": list of 4-6 objects, each with:
  - "name": string
  - "expression": string
  - "latex": string
  - "when_to_use": string
  - "variables": list of strings
  - "explanation": string
  - "worked_example": {{"question": string, "steps": list of strings}}
"""
    fallback = {
        "chapter_title": chapter,
        "formulas": [
            {
                "name": "Basic Relationship",
                "expression": "Result = Input x Rate",
                "latex": r"\text{Result} = \text{Input} \times \text{Rate}",
                "when_to_use": "Use when a quantity scales steadily with another.",
                "variables": ["Result: final output", "Input: starting value", "Rate: change per unit"],
                "explanation": "Multiplying the starting value by the rate gives the total change.",
                "worked_example": {
                    "question": "If rate is 4 and input is 3, find the result.",
                    "steps": ["Write Result = Input x Rate.", "Substitute 3 and 4.", "Get 12."],
                },
            }
        ],
    }
    return _generate_json(prompt, fallback)


def generate_study_plan(
    portion_text: str,
    days_left: int,
    hours_per_day: float,
    language: str,
    grade_band: str,
) -> dict:
    prompt = f"""
Create a {days_left}-day study plan ({hours_per_day} hours/day) for {grade_band} in {language}.
Syllabus:
{portion_text}

Return ONLY valid JSON with:
- "summary": string
- "schedule": list of objects with "day_label", "focus_topics", "time_split", and "active_tasks" (list of strings).
"""
    fallback = {
        "summary": f"{days_left}-day plan at {hours_per_day} hours per day.",
        "schedule": [
            {
                "day_label": "Day 1",
                "focus_topics": portion_text.splitlines()[0] if portion_text.splitlines() else "Core Chapters",
                "time_split": f"{hours_per_day} hrs (Read + Practice)",
                "active_tasks": ["Read key concepts", "Solve practice questions", "Write a quick summary"],
            }
        ],
    }
    return _generate_json(prompt, fallback)


def generate_chapter_quiz(
    chapter_name: str,
    question_types: list[str],
    num_questions: int,
    difficulty: str,
    language: str,
    grade_band: str,
) -> dict:
    prompt = f"""
Create {num_questions} multiple-choice quiz questions ({difficulty} difficulty) for {grade_band} in {language} on: {chapter_name}.
Preferred styles: {", ".join(question_types)}.

Return ONLY valid JSON with:
- "quiz_title": string
- "questions": list of objects with:
  - "question_type": string
  - "question": string
  - "options": list of 4 option strings
  - "correct_option": string (must match one of the 4 options)
  - "hint": string
  - "explanation": string
"""
    fallback = {
        "quiz_title": f"{chapter_name} Quiz",
        "questions": [
            {
                "question_type": question_types[0] if question_types else "Analytical Questions",
                "question": f"Which statement best describes a key idea in {chapter_name}?",
                "options": [
                    "It follows a clear rule with measurable conditions",
                    "It never depends on any conditions",
                    "It happens only without cause",
                    "It cannot be tested or observed",
                ],
                "correct_option": "It follows a clear rule with measurable conditions",
                "hint": "Look for the option based on cause, rule, or observation.",
                "explanation": "Scientific and math concepts rely on clear relationships and conditions.",
            }
        ],
    }
    return _generate_json(prompt, fallback)


def generate_test_paper(
    chapter_name: str,
    difficulty: str,
    question_types: list[str],
    num_questions: int,
    language: str,
    grade_band: str,
) -> dict:
    prompt = f"""
Create a {difficulty} test paper with {num_questions} questions for {grade_band} in {language} on: {chapter_name}.
Preferred styles: {", ".join(question_types)}.

Return ONLY valid JSON with:
- "paper_title": string
- "total_marks": integer
- "suggested_minutes": integer
- "instructions": string
- "questions": list of objects with:
  - "q_number": integer
  - "question_type": string
  - "marks": integer
  - "question": string
  - "hint": string
  - "model_answer": string
"""
    fallback = {
        "paper_title": f"{chapter_name} Test Paper",
        "total_marks": num_questions * 2,
        "suggested_minutes": num_questions * 4,
        "instructions": "Show steps clearly and include proper units.",
        "questions": [
            {
                "q_number": 1,
                "question_type": question_types[0] if question_types else "Analytical Questions",
                "marks": 2,
                "question": f"Explain the main concept behind {chapter_name} with one example.",
                "hint": "State the rule first, then give a concrete example.",
                "model_answer": f"State the core principle of {chapter_name} clearly and show how it applies in an example.",
            }
        ],
    }
    return _generate_json(prompt, fallback)


def generate_flashcards(chapter: str, count: int, language: str, grade_band: str) -> dict:
    prompt = f"""
Create {count} revision flashcards for {grade_band} in {language} on: {chapter}.
Return ONLY valid JSON with:
- "deck_title": string
- "cards": list of objects with "tag", "front", "back", and "memory_tip".
"""
    fallback = {
        "deck_title": f"{chapter} Flashcards",
        "cards": [
            {
                "tag": "Key Concept",
                "front": f"What is the main focus of {chapter}?",
                "back": f"Understanding how key rules and processes work in {chapter}.",
                "memory_tip": "Link the term to one everyday example.",
            }
        ],
    }
    return _generate_json(prompt, fallback)


def generate_doubt_solution(doubt: str, language: str, grade_band: str) -> dict:
    prompt = f"""
Solve this student doubt for {grade_band} in {language}:
{doubt}

Return ONLY valid JSON with:
- "concept_used": string
- "quick_answer": string
- "step_by_step": list of strings
- "check_yourself": string
"""
    fallback = {
        "concept_used": "Core Concept",
        "quick_answer": "Break the problem into given values, formula/rule, and step-by-step calculation.",
        "step_by_step": [
            "Read what is given and what is asked.",
            "Apply the relevant rule or formula.",
            "Simplify carefully and check units.",
        ],
        "check_yourself": "Try a similar question with different numbers.",
    }
    return _generate_json(prompt, fallback)


def generate_chapter_summary(chapter: str, language: str, grade_band: str) -> dict:
    prompt = f"""
Create concise revision notes for {grade_band} in {language} on: {chapter}.
Return ONLY valid JSON with:
- "chapter_title": string
- "big_picture": string
- "key_points": list of strings
- "must_remember_pairs": list of objects with "term" and "meaning"
- "quick_recap_line": string
"""
    fallback = {
        "chapter_title": chapter,
        "big_picture": f"{chapter} covers essential rules and applications you should revise before exams.",
        "key_points": ["Review core definitions", "Practice step-by-step problems", "Check units and exceptions"],
        "must_remember_pairs": [{"term": chapter, "meaning": "Core chapter topic to revise"}],
        "quick_recap_line": f"Master the core rules of {chapter} and practice applying them.",
    }
    return _generate_json(prompt, fallback)


def analyze_test_result_and_drill(
    pdf_files,
    language: str,
    grade_band: str,
) -> dict:
    pdf_parts = _build_pdf_parts(pdf_files)

    prompt = f"""
You are an encouraging school tutor for {grade_band}. Reply in {language}.
The student uploaded PDF(s) of a test paper and/or their answers (including a test they wrote and failed) and wants to learn from it.
Examine the attached PDF file(s) carefully.

Return ONLY valid JSON with this exact structure:
{{
  "overall_summary": "encouraging overview of what happened and what to learn first",
  "weak_spots": [
    {{
      "topic": "chapter or concept name",
      "mistake_type": "Concept Gap or Calculation Error or Unit/Formula Slip or Misread Question",
      "issue": "what mistake, gap, or missing step happened",
      "how_to_fix": "clear step-by-step way to learn and fix this"
    }}
  ],
  "ai_check": {{
    "likelihood_label": "Low / Looks Student-Written or Mixed / Needs Review or High / Looks AI-Style",
    "signals": ["short clue 1", "short clue 2"],
    "note": "Style clues only suggest whether text looks AI-written; they are not proof."
  }},
  "fix_test": [
    {{
      "question": "practice question targeting a weak spot so the student learns it",
      "hint": "helpful hint",
      "model_answer": "clear step-by-step answer and quick explanation"
    }}
  ]
}}
"""
    fallback = {
        "overall_summary": "Let's review where marks were lost in your PDF and practice those exact ideas step by step.",
        "weak_spots": [
            {
                "topic": "Missed Concepts & Steps",
                "mistake_type": "Concept Gap",
                "issue": "Some steps, rules, or units were incomplete or unclear.",
                "how_to_fix": "Re-read the concept rule, write each step out, and test yourself with a fresh question.",
            }
        ],
        "ai_check": {
            "likelihood_label": "Mixed / Needs Review",
            "signals": ["Compare wording and steps against the student's regular work."],
            "note": "Style clues only suggest whether text looks AI-written; they are not proof.",
        },
        "fix_test": [
            {
                "question": "Pick one question you missed on the test and solve it step by step in your own words.",
                "hint": "Write what is given, state the rule or formula, and then solve.",
                "model_answer": "State the given facts, apply the right rule or formula clearly, show each step, and check the final answer.",
            }
        ],
    }

    contents = [*pdf_parts, prompt] if pdf_parts else prompt
    return _generate_json(contents, fallback)


def grade_fix_it_answers(
    items: list[dict],
    language: str,
    grade_band: str,
) -> dict:
    prompt = f"""
Grade a student's typed fix-it answers for {grade_band} in {language}.
Items:
{json.dumps(items, ensure_ascii=False)}

Return ONLY valid JSON with:
- "score_summary": string
- "results": list of objects with "q_number", "verdict" ("Strong Fix", "Partial Fix", or "Needs Another Try"), and "feedback"
"""
    fallback = {
        "score_summary": "Reviewed your typed fix-it responses against the model answers.",
        "results": [
            {
                "q_number": idx + 1,
                "verdict": "Needs Another Try" if not it.get("student_answer", "").strip() else "Partial Fix",
                "feedback": "Compare your steps and final conclusion with the model answer shown above.",
            }
            for idx, it in enumerate(items)
        ],
    }
    return _generate_json(prompt, fallback)


def solve_homework_assignment(
    homework_text: str,
    pdf_files,
    subject_hint: str,
    language: str,
    grade_band: str,
) -> dict:
    pdf_parts = _build_pdf_parts(pdf_files)

    prompt = f"""
You are a patient tutor for {grade_band}. Reply in {language}.
Subject focus: {subject_hint or "General School Subject"}.
Student homework instructions / questions:
{homework_text or "(See attached PDF worksheet/assignment)"}

Solve every homework item clearly so the student genuinely understands how to do it.
Return ONLY valid JSON with:
- "assignment_title": string
- "overview": string
- "solutions": list of objects with:
  - "item_number": integer
  - "prompt_summary": string
  - "concept_explained": string
  - "step_by_step_solution": list of strings
  - "final_answer": string
  - "how_to_write_in_language": string (practical tip on writing this answer cleanly in {language})
- "practice_check": string
"""
    fallback = {
        "assignment_title": f"{subject_hint or 'Homework'} Walkthrough",
        "overview": "Follow each step carefully, show your reasoning, and check units or wording before finishing.",
        "solutions": [
            {
                "item_number": 1,
                "prompt_summary": homework_text.splitlines()[0] if homework_text.strip() else "Attached homework item",
                "concept_explained": "Identify the core rule or concept required before writing the solution.",
                "step_by_step_solution": [
                    "List the given details or question requirement.",
                    "Apply the relevant rule, formula, or argument.",
                    "Write out the steps cleanly and state the final answer.",
                ],
                "final_answer": "Complete step-by-step solution checked against the prompt.",
                "how_to_write_in_language": f"Write in clear, natural {language} with neat steps and headings where helpful.",
            }
        ],
        "practice_check": "Try solving one similar question on your own without looking at the steps.",
    }

    contents = [*pdf_parts, prompt] if pdf_parts else prompt
    return _generate_json(contents, fallback)


def write_and_humanize_piece(
    writing_format: str,
    topic: str,
    source_draft: str,
    tone: str,
    target_words: int,
    extra_details: str,
    language: str,
    grade_band: str,
) -> dict:
    prompt = f"""
Create and humanize a "{writing_format}" piece for {grade_band} in {language}.
Topic / Prompt: {topic}
Format-specific details (recipient, date, venue, event, mood, etc.): {extra_details or "(None provided — use sensible realistic details)"}
Tone: {tone}
Target length: around {target_words} words (adjust naturally if a short notice or diary entry needs crispness).
Optional existing draft to humanize/improve:
{source_draft or "(None — write fresh in the requested format and humanize naturally)"}

Follow the proper conventions and layout of "{writing_format}" in {language} while keeping the phrasing natural, authentic, and human (avoiding stiff clichés or robotic filler).
Return ONLY valid JSON with:
- "piece_title": string
- "formatted_piece": string (complete ready-to-read piece with proper format structure)
- "section_explanations": list of objects with "section", "purpose", and "how_written"
- "humanization_changes": list of strings explaining what was made more natural and human
- "how_to_write_in_language": list of 3-4 practical tips specifically for writing "{writing_format}" in {language}
"""
    fallback = {
        "piece_title": f"{writing_format}: {topic}",
        "formatted_piece": f"[{writing_format}]\n\nTopic: {topic}\n\nWrite clearly with proper structure, concrete details, and a natural voice suited to {writing_format}.",
        "section_explanations": [
            {
                "section": "Opening / Header",
                "purpose": f"Sets the context and required layout for a {writing_format}.",
                "how_written": "Uses clear, accurate details without stiff filler.",
            },
            {
                "section": "Main Body",
                "purpose": "Delivers the core message, facts, feelings, or argument.",
                "how_written": "Varies sentence rhythm and uses specific examples.",
            },
            {
                "section": "Closing / Sign-Off",
                "purpose": "Wraps up cleanly according to format conventions.",
                "how_written": "Ends naturally without repetitive phrasing.",
            },
        ],
        "humanization_changes": [
            "Replaced stiff clichés with natural everyday phrasing.",
            "Balanced sentence lengths so the piece reads smoothly aloud.",
            "Added concrete details matching the requested format.",
        ],
        "how_to_write_in_language": [
            f"Follow standard {writing_format} structure and spacing in {language}.",
            f"Keep tone and vocabulary appropriate for {grade_band} in {language}.",
            f"Read your draft out loud in {language} to check flow and punctuation.",
        ],
    }
    return _generate_json(prompt, fallback)


def generate_interactive_language_lesson(
    target_language: str,
    level: str,
    focus_topic: str,
    explanation_language: str,
    grade_band: str,
) -> dict:
    prompt = f"""
Create an interactive language-learning lesson teaching "{target_language}" at the "{level}" level for {grade_band}.
Explain concepts, grammar, and tips in {explanation_language}.
Focus theme or situation: {focus_topic or "Everyday conversation & practical sentences"}.

Return ONLY valid JSON with:
- "lesson_title": string
- "level_overview": string
- "key_phrases": list of 5 objects, each with:
  - "target_sentence": string (written in {target_language})
  - "pronunciation_guide": string (phonetic/romanized pronunciation help)
  - "meaning_in_explanation_lang": string (meaning explained in {explanation_language})
  - "grammar_and_usage_note": string (explained in {explanation_language})
  - "how_to_write_tip": string (how to write this sentence/script in {target_language})
- "mini_dialogue": list of 3-4 objects with "speaker", "line_target_lang", and "meaning_note"
- "repeat_challenge_prompt": string
"""
    fallback = {
        "lesson_title": f"{target_language} ({level}) — {focus_topic or 'Interactive Practice'}",
        "level_overview": f"Interactive {level} practice for {target_language} explained in {explanation_language}.",
        "key_phrases": [
            {
                "target_sentence": f"Hello, how are you? ({target_language} practice)",
                "pronunciation_guide": "Speak clearly at a steady pace and stress key words.",
                "meaning_in_explanation_lang": f"A polite greeting used to start a conversation ({explanation_language}).",
                "grammar_and_usage_note": "Notice word order and politeness level before using it in real speech.",
                "how_to_write_tip": f"Write in {target_language} with proper spelling, accents/diacritics, and punctuation.",
            }
        ],
        "mini_dialogue": [
            {
                "speaker": "Speaker A",
                "line_target_lang": "Hello! Shall we practice today?",
                "meaning_note": "Friendly opening line.",
            },
            {
                "speaker": "Speaker B",
                "line_target_lang": "Yes, let's repeat each sentence step by step.",
                "meaning_note": "Enthusiastic reply.",
            },
        ],
        "repeat_challenge_prompt": "Click the mic button, repeat the sentence out loud, and check your pronunciation.",
    }
    return _generate_json(prompt, fallback)


def chat_outside_box_thinker(
    chat_history: list[dict],
    user_message: str,
    language: str,
    grade_band: str,
) -> dict:
    recent_turns = "\n".join(
        f"{m.get('role', 'user').upper()}: {m.get('content', '')}"
        for m in chat_history[-8:]
    )
    prompt = f"""
You are the "Outside Box Thinkers" mentor inside Studo App for {grade_band}, replying in {language}.
Students come here to ask confusing, paradoxical, or deeply curious questions, OR to be challenged with mind-bending lateral-thinking puzzles and counterintuitive "what-if" scenarios.

Conversation so far:
{recent_turns or "(New conversation)"}

Latest student message:
{user_message}

Guidelines:
- Keep the tone playful, curious, and encouraging—never condescending.
- If the student asks a confusing or "what-if" question, unpack the hidden twist clearly, explain why intuition gets tricked, and end with a follow-up brain-twister.
- If the student asks you to give them a riddle or puzzle (or tries to solve one you gave), respond to their attempt warmly without spoiling too early if they want another guess, or reveal the clever twist clearly.
- Keep formatting clean and easy to read on both desktop and mobile.

Return ONLY valid JSON with:
- "reply": string (your main conversational response in {language})
- "twist_clue": string (a short mind-bending hint, paradox angle, or "think about it this way" nudge)
- "next_challenge": string (one intriguing follow-up question to keep the discussion going)
"""
    fallback = {
        "reply": (
            "Great outside-the-box question! When a problem feels confusing, it usually means two everyday intuitions are clashing. "
            "Try testing extreme cases (like zero, infinity, or reversing the timeline) to see which rule actually holds."
        ),
        "twist_clue": "Ask yourself: what hidden assumption am I making without noticing?",
        "next_challenge": "If you double the size of an object in every direction, why does its weight grow 8 times while its strength only grows 4 times?",
    }
    return _generate_json(prompt, fallback)