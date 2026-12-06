import datetime
import random
import re
import json
import base64
import urllib.parse
import time
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
from prompts import (
    LANGUAGES,
    LANG_CODES,
    LEARNABLE_LANGUAGES,
    LEARN_LANG_SPEECH_CODES,
    LANGUAGE_WRITING_GUIDES,
    generate_concept_pack,
    compare_two_concepts,
    generate_formula_sheet,
    generate_study_plan,
    generate_chapter_quiz,
    generate_test_paper,
    generate_flashcards,
    generate_doubt_solution,
    generate_chapter_summary,
    analyze_test_result_and_drill,
    grade_fix_it_answers,
    solve_homework_assignment,
    write_and_humanize_piece,
    generate_interactive_language_lesson,
    chat_outside_box_thinker,
)

st.set_page_config(page_title="Studo App", layout="wide")

MAX_PDF_MB = 20
MAX_PDF_BYTES = MAX_PDF_MB * 1024 * 1024
HISTORY_FILE = Path(__file__).with_name("studo_app_history.json")

DIFFICULTY_LEVELS = ["Easy", "Medium", "Hard", "Extreme", "Next Level"]
LANGUAGE_LEVELS = ["Beginner", "Intermediate", "Advanced", "Fluent / Mastery"]

WRITING_FORMATS = [
    "Essay (Humanized)",
    "Formal Letter",
    "Informal Letter",
    "Notice Writing",
    "Diary Entry",
    "Speech Writing",
    "Report Writing",
    "Story / Narrative Writing",
    "Article Writing",
    "Email / Application",
]

QUESTION_TYPE_OPTIONS = [
    "Analytical Questions",
    "Real-Life Situations",
    "Conceptual Deep-Dive",
    "Numerical & Calculation",
    "Assertion & Reasoning",
    "Case Study Scenarios",
    "Error & Trap Spotting",
    "Step-by-Step Reasoning",
    "Compare & Contrast",
    "Cause & Effect Prediction",
    "Reverse Engineering (Find Missing Input)",
    "Data & Table Interpretation",
    "Diagram & Visual Description",
    "Everyday Tech & Science Applications",
    "Multi-Concept Integration",
    "HOTS (Higher-Order Thinking)",
    "True / False with Justification",
    "Design & Experiment Setup",
]

OUTSIDE_BOX_STARTERS = [
    "Give me a confusing science or logic paradox to solve!",
    "Why is a mirror flipping left-right instead of up-down?",
    "If you replace every wooden plank of a ship one by one, is it still the same ship?",
    "Challenge me with a weird math brain-teaser that tricks intuition.",
]

BACKGROUNDS = {
    "1. Cosmic Starfield": {
        "base": "#03040c",
        "layers": (
            "radial-gradient(rgba(255, 255, 255, 0.65) 1.5px, transparent 1.5px), "
            "radial-gradient(rgba(56, 189, 248, 0.5) 2.5px, transparent 2.5px), "
            "radial-gradient(rgba(244, 114, 182, 0.45) 1px, transparent 1px)"
        ),
        "size": "110px 110px, 190px 190px, 65px 65px",
        "anim": "bgPanDiag 28s linear infinite",
        "accent": "#38bdf8",
        "card_bg": "rgba(10, 14, 30, 0.88)",
        "text": "#f8fafc",
    },
    "2. Engineer CAD Blueprint": {
        "base": "#061a33",
        "layers": (
            "linear-gradient(to right, rgba(147, 197, 253, 0.24) 1px, transparent 1px), "
            "linear-gradient(to bottom, rgba(147, 197, 253, 0.24) 1px, transparent 1px), "
            "linear-gradient(to right, rgba(147, 197, 253, 0.08) 1px, transparent 1px), "
            "linear-gradient(to bottom, rgba(147, 197, 253, 0.08) 1px, transparent 1px)"
        ),
        "size": "120px 120px, 120px 120px, 24px 24px, 24px 24px",
        "anim": "bgSlideRight 22s linear infinite",
        "accent": "#60a5fa",
        "card_bg": "rgba(7, 27, 54, 0.90)",
        "text": "#eff6ff",
    },
    "3. YouTube Studio Spotlight": {
        "base": "#120609",
        "layers": (
            "conic-gradient(from 210deg at 50% -10%, rgba(255, 0, 51, 0.35), transparent 28deg, transparent 332deg, rgba(255, 120, 0, 0.28) 360deg), "
            "repeating-linear-gradient(0deg, rgba(255, 255, 255, 0.025) 0px, rgba(255, 255, 255, 0.025) 2px, transparent 2px, transparent 6px)"
        ),
        "size": "100% 100%, 100% 12px",
        "anim": "bgPulseZoom 12s ease-in-out infinite",
        "accent": "#ff0033",
        "card_bg": "rgba(26, 9, 14, 0.90)",
        "text": "#fff1f2",
    },
    "4. Matrix Falling Columns": {
        "base": "#010a04",
        "layers": (
            "repeating-linear-gradient(180deg, rgba(0, 255, 102, 0.24) 0px, rgba(0, 255, 102, 0.08) 12px, transparent 24px), "
            "repeating-linear-gradient(90deg, rgba(0, 255, 102, 0.06) 0px, rgba(0, 255, 102, 0.06) 2px, transparent 2px, transparent 22px)"
        ),
        "size": "22px 110px, 22px 22px",
        "anim": "bgScrollDown 9s linear infinite",
        "accent": "#00ff66",
        "card_bg": "rgba(3, 18, 9, 0.90)",
        "text": "#dcfce7",
    },
    "5. Retro Checkerboard Floor": {
        "base": "#150526",
        "layers": (
            "linear-gradient(45deg, rgba(236, 72, 153, 0.22) 25%, transparent 25%), "
            "linear-gradient(-45deg, rgba(236, 72, 153, 0.22) 25%, transparent 25%), "
            "linear-gradient(45deg, transparent 75%, rgba(34, 211, 238, 0.16) 75%), "
            "linear-gradient(-45deg, transparent 75%, rgba(34, 211, 238, 0.16) 75%)"
        ),
        "size": "64px 64px, 64px 64px, 64px 64px, 64px 64px",
        "anim": "bgPanDiag 18s linear infinite",
        "accent": "#f472b6",
        "card_bg": "rgba(26, 9, 44, 0.90)",
        "text": "#fdf4ff",
    },
    "6. Diagonal Hazard Stripes": {
        "base": "#141105",
        "layers": (
            "repeating-linear-gradient(45deg, rgba(250, 204, 21, 0.14) 0px, rgba(250, 204, 21, 0.14) 18px, transparent 18px, transparent 36px)"
        ),
        "size": "51px 51px",
        "anim": "bgSlideRight 14s linear infinite",
        "accent": "#facc15",
        "card_bg": "rgba(28, 23, 8, 0.90)",
        "text": "#fefce8",
    },
    "7. Ocean Concentric Ripples": {
        "base": "#02131c",
        "layers": (
            "repeating-radial-gradient(circle at 50% 50%, rgba(34, 211, 238, 0.22) 0px, rgba(34, 211, 238, 0.22) 2px, transparent 2px, transparent 28px), "
            "repeating-radial-gradient(circle at 25% 75%, rgba(16, 185, 129, 0.14) 0px, rgba(16, 185, 129, 0.14) 2px, transparent 2px, transparent 42px)"
        ),
        "size": "240px 240px, 320px 320px",
        "anim": "bgPulseZoom 14s ease-in-out infinite",
        "accent": "#22d3ee",
        "card_bg": "rgba(5, 25, 38, 0.90)",
        "text": "#ecfeff",
    },
    "8. Magma Cracked Lava": {
        "base": "#180402",
        "layers": (
            "repeating-linear-gradient(60deg, rgba(249, 115, 22, 0.22) 0px, rgba(249, 115, 22, 0.22) 3px, transparent 3px, transparent 38px), "
            "repeating-linear-gradient(-60deg, rgba(239, 68, 68, 0.22) 0px, rgba(239, 68, 68, 0.22) 3px, transparent 3px, transparent 38px)"
        ),
        "size": "76px 76px, 76px 76px",
        "anim": "bgPulseZoom 10s ease-in-out infinite",
        "accent": "#fb923c",
        "card_bg": "rgba(32, 8, 5, 0.90)",
        "text": "#fff1f2",
    },
    "9. Sakura Petal Lattice": {
        "base": "#1a0816",
        "layers": (
            "radial-gradient(circle at 0% 50%, transparent 18px, rgba(244, 114, 182, 0.18) 19px, rgba(244, 114, 182, 0.18) 21px, transparent 22px), "
            "radial-gradient(circle at 100% 50%, transparent 18px, rgba(251, 207, 232, 0.14) 19px, rgba(251, 207, 232, 0.14) 21px, transparent 22px)"
        ),
        "size": "80px 40px, 80px 40px",
        "anim": "bgPanDiag 22s linear infinite",
        "accent": "#f9a8d4",
        "card_bg": "rgba(34, 12, 30, 0.90)",
        "text": "#fdf2f8",
    },
    "10. Comic Polka Halftone": {
        "base": "#090d1c",
        "layers": (
            "radial-gradient(rgba(250, 204, 21, 0.35) 3px, transparent 3px), "
            "radial-gradient(rgba(239, 68, 68, 0.30) 3px, transparent 3px)"
        ),
        "size": "28px 28px, 28px 28px",
        "anim": "bgSlideRight 16s linear infinite",
        "accent": "#facc15",
        "card_bg": "rgba(16, 22, 42, 0.92)",
        "text": "#ffffff",
    },
    "11. Aurora Curtains": {
        "base": "#031312",
        "layers": (
            "repeating-linear-gradient(90deg, rgba(52, 211, 153, 0.04) 0px, rgba(52, 211, 153, 0.22) 28px, rgba(99, 102, 241, 0.18) 56px, transparent 84px)"
        ),
        "size": "168px 100%",
        "anim": "bgSlideRight 19s ease-in-out infinite",
        "accent": "#34d399",
        "card_bg": "rgba(6, 24, 24, 0.90)",
        "text": "#ecfdf5",
    },
    "12. Circuit PCB Traces": {
        "base": "#061710",
        "layers": (
            "linear-gradient(90deg, transparent 22px, rgba(16, 185, 129, 0.22) 22px, rgba(16, 185, 129, 0.22) 24px, transparent 24px), "
            "linear-gradient(transparent 22px, rgba(251, 191, 36, 0.16) 22px, rgba(251, 191, 36, 0.16) 24px, transparent 24px), "
            "radial-gradient(rgba(251, 191, 36, 0.45) 3px, transparent 3px)"
        ),
        "size": "96px 96px, 96px 96px, 96px 96px",
        "anim": "bgPanDiag 24s linear infinite",
        "accent": "#fbbf24",
        "card_bg": "rgba(9, 28, 20, 0.90)",
        "text": "#f0fdf4",
    },
    "13. Desert Wind Ridges": {
        "base": "#1c1005",
        "layers": (
            "repeating-linear-gradient(170deg, rgba(245, 158, 11, 0.18) 0px, rgba(245, 158, 11, 0.18) 4px, transparent 4px, transparent 22px), "
            "repeating-linear-gradient(175deg, rgba(217, 119, 6, 0.12) 0px, rgba(217, 119, 6, 0.12) 2px, transparent 2px, transparent 11px)"
        ),
        "size": "140px 80px, 90px 50px",
        "anim": "bgScrollDown 15s linear infinite",
        "accent": "#f59e0b",
        "card_bg": "rgba(35, 20, 8, 0.90)",
        "text": "#fef3c7",
    },
    "14. Candy Diagonal Stripes": {
        "base": "#170520",
        "layers": (
            "repeating-linear-gradient(-45deg, rgba(232, 121, 249, 0.18) 0px, rgba(232, 121, 249, 0.18) 14px, rgba(34, 211, 238, 0.14) 14px, rgba(34, 211, 238, 0.14) 28px)"
        ),
        "size": "40px 40px",
        "anim": "bgSlideRight 13s linear infinite",
        "accent": "#e879f9",
        "card_bg": "rgba(30, 9, 42, 0.90)",
        "text": "#fae8ff",
    },
    "15. Glacier Cross-Hatch": {
        "base": "#041622",
        "layers": (
            "repeating-linear-gradient(30deg, rgba(125, 211, 252, 0.16) 0px, rgba(125, 211, 252, 0.16) 1px, transparent 1px, transparent 26px), "
            "repeating-linear-gradient(-30deg, rgba(186, 230, 253, 0.16) 0px, rgba(186, 230, 253, 0.16) 1px, transparent 1px, transparent 26px)"
        ),
        "size": "60px 60px, 60px 60px",
        "anim": "bgPanDiag 21s linear infinite",
        "accent": "#7dd3fc",
        "card_bg": "rgba(8, 28, 42, 0.90)",
        "text": "#f0f9ff",
    },
    "16. Forest Canopy Sunbeams": {
        "base": "#041409",
        "layers": (
            "conic-gradient(from 15deg at 15% 15%, rgba(74, 222, 128, 0.24), transparent 35deg, rgba(163, 230, 53, 0.16) 70deg, transparent 110deg), "
            "radial-gradient(rgba(134, 239, 172, 0.22) 2px, transparent 2px)"
        ),
        "size": "100% 100%, 52px 52px",
        "anim": "bgPulseZoom 15s ease-in-out infinite",
        "accent": "#4ade80",
        "card_bg": "rgba(8, 27, 14, 0.90)",
        "text": "#f0fdf4",
    },
    "17. Racing Track Checkers": {
        "base": "#0b0c12",
        "layers": (
            "conic-gradient(rgba(255, 255, 255, 0.11) 90deg, transparent 90deg 180deg, rgba(255, 255, 255, 0.11) 180deg 270deg, transparent 270deg), "
            "repeating-linear-gradient(90deg, rgba(244, 63, 94, 0.14) 0px, rgba(244, 63, 94, 0.14) 3px, transparent 3px, transparent 84px)"
        ),
        "size": "42px 42px, 168px 100%",
        "anim": "bgSlideRight 11s linear infinite",
        "accent": "#fb7185",
        "card_bg": "rgba(18, 20, 30, 0.92)",
        "text": "#fff1f2",
    },
    "18. Warp Speed Streaks": {
        "base": "#02030a",
        "layers": (
            "repeating-linear-gradient(90deg, rgba(129, 140, 248, 0.22) 0px, rgba(129, 140, 248, 0.22) 2px, transparent 2px, transparent 48px), "
            "repeating-linear-gradient(0deg, rgba(56, 189, 248, 0.08) 0px, rgba(56, 189, 248, 0.08) 1px, transparent 1px, transparent 90px)"
        ),
        "size": "192px 100%, 100% 90px",
        "anim": "bgSlideRight 7s linear infinite",
        "accent": "#818cf8",
        "card_bg": "rgba(8, 11, 24, 0.90)",
        "text": "#eef2ff",
    },
    "19. Notebook Ruled Paper": {
        "base": "#17120a",
        "layers": (
            "repeating-linear-gradient(0deg, rgba(253, 230, 138, 0.12) 0px, rgba(253, 230, 138, 0.12) 1px, transparent 1px, transparent 30px), "
            "linear-gradient(90deg, transparent 78px, rgba(248, 113, 113, 0.25) 78px, rgba(248, 113, 113, 0.25) 80px, transparent 80px)"
        ),
        "size": "100% 30px, 100% 100%",
        "anim": "bgScrollDown 24s linear infinite",
        "accent": "#fcd34d",
        "card_bg": "rgba(33, 26, 15, 0.92)",
        "text": "#fef9c3",
    },
    "20. Synthwave Retro Grid": {
        "base": "#0a0317",
        "layers": (
            "linear-gradient(to right, rgba(236, 72, 153, 0.22) 1px, transparent 1px), "
            "linear-gradient(to bottom, rgba(34, 211, 238, 0.22) 1px, transparent 1px)"
        ),
        "size": "46px 46px, 46px 46px",
        "anim": "bgScrollDown 12s linear infinite",
        "accent": "#22d3ee",
        "card_bg": "rgba(20, 8, 38, 0.90)",
        "text": "#fdf4ff",
    },
}


def show_api_banner(payload: dict):
    status = payload.get("_status")
    err = payload.get("_error")
    if status == "error":
        st.error(f"AI call failed: {err}")
    elif status == "warning":
        st.warning(f"AI response note: {err}")


def render_language_writing_guide(language: str, key_suffix: str):
    guide = LANGUAGE_WRITING_GUIDES.get(language, LANGUAGE_WRITING_GUIDES["English"])
    with st.expander(f"How to Write in {language} ({guide['script']})", expanded=False):
        for tip in guide.get("how_to_write", []):
            st.write(f"- {tip}")
        if guide.get("sample_phrase"):
            st.info(f"**Sample line:** {guide['sample_phrase']}")


def load_history() -> list[dict]:
    if not HISTORY_FILE.exists():
        return []
    try:
        data = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def save_history_entry(category: str, title: str, detail: str):
    entries = load_history()
    entries.insert(
        0,
        {
            "time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "category": category,
            "title": title,
            "detail": detail,
        },
    )
    entries = entries[:30]
    try:
        HISTORY_FILE.write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass


def build_theme_css(bg_name: str) -> str:
    cfg = BACKGROUNDS.get(bg_name, BACKGROUNDS["1. Cosmic Starfield"])
    return f"""
<style>
@keyframes cosmicFloatA {{
    0%, 100% {{ transform: translateY(0px) rotate(-0.35deg); }}
    50% {{ transform: translateY(-5px) rotate(0.45deg); }}
}}

@keyframes cosmicFloatB {{
    0%, 100% {{ transform: translateY(0px) rotate(0.35deg); }}
    50% {{ transform: translateY(-6px) rotate(-0.45deg); }}
}}

@keyframes shimmerSlide {{
    0% {{ background-position: 0% 50%; }}
    50% {{ background-position: 100% 50%; }}
    100% {{ background-position: 0% 50%; }}
}}

@keyframes bgPanDiag {{
    0% {{ background-position: 0px 0px, 0px 0px, 0px 0px; }}
    100% {{ background-position: 220px 140px, -190px 160px, 130px -95px; }}
}}

@keyframes bgSlideRight {{
    0% {{ background-position: 0px 0px, 0px 0px, 0px 0px, 0px 0px; }}
    100% {{ background-position: 240px 0px, 240px 0px, 240px 0px, 240px 0px; }}
}}

@keyframes bgScrollDown {{
    0% {{ background-position: 0px 0px, 0px 0px; }}
    100% {{ background-position: 0px 264px, 0px 264px; }}
}}

@keyframes bgPulseZoom {{
    0%, 100% {{ background-position: 50% 0%, 0px 0px; filter: brightness(1); }}
    50% {{ background-position: 50% 8%, 24px 16px; filter: brightness(1.14); }}
}}

.stApp {{
    background-color: {cfg["base"]} !important;
    background-image: {cfg["layers"]} !important;
    background-size: {cfg["size"]} !important;
    animation: {cfg["anim"]} !important;
    color: {cfg["text"]} !important;
}}

div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div,
textarea {{
    border-radius: 18px !important;
    background-color: {cfg["card_bg"]} !important;
    border-color: {cfg["accent"]} !important;
}}

div.stButton > button,
div.stDownloadButton > button {{
    border-radius: 999px !important;
    font-weight: 800 !important;
    letter-spacing: 0.4px;
    padding: 0.55rem 1.3rem !important;
    border: 2px solid rgba(255, 255, 255, 0.45) !important;
    background-size: 240% 240% !important;
    animation: shimmerSlide 4s ease infinite, cosmicFloatA 3.4s ease-in-out infinite !important;
    transition: transform 0.2s ease, filter 0.2s ease !important;
}}

div.stButton > button:hover,
div.stDownloadButton > button:hover {{
    transform: translateY(-3px) scale(1.04) !important;
    filter: brightness(1.2) !important;
}}

.st-key-hub_1 {{
    background: linear-gradient(135deg, rgba(255, 0, 128, 0.22), rgba(131, 56, 236, 0.16)) !important;
    border: 2px solid #ff0080 !important;
    border-radius: 36px 14px 36px 14px !important;
    box-shadow: 0 0 24px rgba(255, 0, 128, 0.36) !important;
    animation: cosmicFloatA 3.5s ease-in-out infinite !important;
}}
.st-key-hub_1 button {{
    background: linear-gradient(120deg, #ff0080, #ff7b00, #ff0080) !important;
    color: #ffffff !important;
}}

.st-key-hub_2 {{
    background: linear-gradient(135deg, rgba(0, 245, 255, 0.22), rgba(0, 119, 255, 0.16)) !important;
    border: 2px solid #00f5ff !important;
    border-radius: 14px 36px 14px 36px !important;
    box-shadow: 0 0 24px rgba(0, 245, 255, 0.36) !important;
    animation: cosmicFloatB 3.8s ease-in-out infinite !important;
}}
.st-key-hub_2 button {{
    background: linear-gradient(120deg, #00f5ff, #00bbf9, #00f5ff) !important;
    color: #041018 !important;
}}

.st-key-hub_3 {{
    background: linear-gradient(135deg, rgba(255, 190, 11, 0.22), rgba(251, 86, 7, 0.16)) !important;
    border: 2px solid #ffbe0b !important;
    border-radius: 32px 32px 10px 32px !important;
    box-shadow: 0 0 22px rgba(255, 190, 11, 0.32) !important;
    animation: cosmicFloatA 3.2s ease-in-out infinite !important;
}}
.st-key-hub_3 button {{
    background: linear-gradient(120deg, #ffbe0b, #fb5607, #ffbe0b) !important;
    color: #140900 !important;
}}

.st-key-hub_4 {{
    background: linear-gradient(135deg, rgba(0, 255, 136, 0.22), rgba(6, 214, 160, 0.16)) !important;
    border: 2px solid #00ff88 !important;
    border-radius: 10px 32px 32px 32px !important;
    box-shadow: 0 0 22px rgba(0, 255, 136, 0.32) !important;
    animation: cosmicFloatB 3.6s ease-in-out infinite !important;
}}
.st-key-hub_4 button {{
    background: linear-gradient(120deg, #00ff88, #00c49a, #00ff88) !important;
    color: #03160c !important;
}}

.st-key-hub_5 {{
    background: linear-gradient(135deg, rgba(168, 85, 247, 0.24), rgba(236, 72, 153, 0.16)) !important;
    border: 2px solid #c084fc !important;
    border-radius: 32px 10px 32px 32px !important;
    box-shadow: 0 0 22px rgba(192, 132, 252, 0.34) !important;
    animation: cosmicFloatA 4.0s ease-in-out infinite !important;
}}
.st-key-hub_5 button {{
    background: linear-gradient(120deg, #c084fc, #f472b6, #c084fc) !important;
    color: #180424 !important;
}}

.st-key-hub_6 {{
    background: linear-gradient(135deg, rgba(255, 94, 98, 0.22), rgba(255, 153, 102, 0.16)) !important;
    border: 2px solid #ff5e62 !important;
    border-radius: 26px 40px 26px 12px !important;
    box-shadow: 0 0 22px rgba(255, 94, 98, 0.32) !important;
    animation: cosmicFloatB 3.3s ease-in-out infinite !important;
}}
.st-key-hub_6 button {{
    background: linear-gradient(120deg, #ff5e62, #ff9966, #ff5e62) !important;
    color: #1c0505 !important;
}}

.st-key-hub_7 {{
    background: linear-gradient(135deg, rgba(56, 189, 248, 0.24), rgba(129, 140, 248, 0.16)) !important;
    border: 2px solid #38bdf8 !important;
    border-radius: 12px 26px 40px 26px !important;
    box-shadow: 0 0 22px rgba(56, 189, 248, 0.34) !important;
    animation: cosmicFloatA 3.7s ease-in-out infinite !important;
}}
.st-key-hub_7 button {{
    background: linear-gradient(120deg, #38bdf8, #818cf8, #38bdf8) !important;
    color: #041024 !important;
}}

.st-key-hub_8 {{
    background: linear-gradient(135deg, rgba(163, 230, 53, 0.22), rgba(45, 212, 191, 0.16)) !important;
    border: 2px solid #a3e635 !important;
    border-radius: 40px 12px 26px 40px !important;
    box-shadow: 0 0 22px rgba(163, 230, 53, 0.32) !important;
    animation: cosmicFloatB 3.5s ease-in-out infinite !important;
}}
.st-key-hub_8 button {{
    background: linear-gradient(120deg, #a3e635, #2dd4bf, #a3e635) !important;
    color: #0b1902 !important;
}}

.st-key-hub_9 {{
    background: linear-gradient(135deg, rgba(251, 146, 60, 0.24), rgba(244, 63, 94, 0.16)) !important;
    border: 2px solid #fb923c !important;
    border-radius: 22px 36px 22px 36px !important;
    box-shadow: 0 0 22px rgba(251, 146, 60, 0.34) !important;
    animation: cosmicFloatA 3.6s ease-in-out infinite !important;
}}
.st-key-hub_9 button {{
    background: linear-gradient(120deg, #fb923c, #f43f5e, #fb923c) !important;
    color: #ffffff !important;
}}

.st-key-hub_10 {{
    background: linear-gradient(135deg, rgba(34, 211, 238, 0.24), rgba(16, 185, 129, 0.16)) !important;
    border: 2px solid #22d3ee !important;
    border-radius: 34px 16px 34px 16px !important;
    box-shadow: 0 0 22px rgba(34, 211, 238, 0.34) !important;
    animation: cosmicFloatB 3.4s ease-in-out infinite !important;
}}
.st-key-hub_10 button {{
    background: linear-gradient(120deg, #22d3ee, #10b981, #22d3ee) !important;
    color: #031518 !important;
}}

.st-key-hub_11 {{
    background: linear-gradient(135deg, rgba(244, 114, 182, 0.24), rgba(168, 85, 247, 0.16)) !important;
    border: 2px solid #f472b6 !important;
    border-radius: 16px 34px 16px 34px !important;
    box-shadow: 0 0 22px rgba(244, 114, 182, 0.34) !important;
    animation: cosmicFloatA 3.8s ease-in-out infinite !important;
}}
.st-key-hub_11 button {{
    background: linear-gradient(120deg, #f472b6, #a855f7, #f472b6) !important;
    color: #ffffff !important;
}}

.st-key-hub_12 {{
    background: linear-gradient(135deg, rgba(250, 204, 21, 0.24), rgba(34, 211, 238, 0.16)) !important;
    border: 2px solid #facc15 !important;
    border-radius: 36px 20px 36px 20px !important;
    box-shadow: 0 0 22px rgba(250, 204, 21, 0.34) !important;
    animation: cosmicFloatB 3.5s ease-in-out infinite !important;
}}
.st-key-hub_12 button {{
    background: linear-gradient(120deg, #facc15, #22d3ee, #facc15) !important;
    color: #07131a !important;
}}

.st-key-hub_13 {{
    background: linear-gradient(135deg, rgba(56, 189, 248, 0.24), rgba(244, 114, 182, 0.18)) !important;
    border: 2px solid #38bdf8 !important;
    border-radius: 28px 14px 28px 14px !important;
    box-shadow: 0 0 24px rgba(56, 189, 248, 0.36) !important;
    animation: cosmicFloatA 3.6s ease-in-out infinite !important;
}}
.st-key-hub_13 button {{
    background: linear-gradient(120deg, #38bdf8, #f472b6, #38bdf8) !important;
    color: #06101d !important;
}}

[data-testid="stVerticalBlockBorderWrapper"] {{
    border-radius: 26px !important;
    background: {cfg["card_bg"]} !important;
    border: 1px solid rgba(255, 255, 255, 0.16) !important;
}}
</style>
"""


def inject_theme(bg_name: str):
    st.markdown(build_theme_css(bg_name), unsafe_allow_html=True)


def to_textbook_math(expr: str) -> str:
    if not expr:
        return ""
    text = expr
    text = re.sub(r"\btheta\b", "θ", text, flags=re.IGNORECASE)
    text = re.sub(r"\bsqrt\(([^()]+)\)", r"√(\1)", text)
    text = text.replace("^2", "²").replace("^3", "³")
    return text


def render_formula_card_math(item: dict):
    latex_expr = item.get("latex", "").strip()
    plain_expr = item.get("expression", "").strip()
    if latex_expr:
        try:
            st.latex(latex_expr)
            return
        except Exception:
            pass
    st.markdown(f"**`{to_textbook_math(plain_expr)}`**")


def speak_button(text_to_read: str, lang_code: str, key_id: str, label: str = "Listen"):
    safe_text = json.dumps(text_to_read)
    safe_label = json.dumps(label)
    html_code = f"""
    <div style="display:flex;gap:8px;align-items:center;">
      <button onclick='
          window.speechSynthesis.cancel();
          const u = new SpeechSynthesisUtterance({safe_text});
          u.lang = "{lang_code}";
          window.speechSynthesis.speak(u);
      ' style="
          padding: 6px 14px;
          border-radius: 999px;
          border: 1px solid #ff0080;
          background: #14081a;
          color: #ff77c8;
          font-weight: 700;
          cursor: pointer;
          font-size: 13px;
      ">{json.loads(safe_label)}</button>
      <button onclick='window.speechSynthesis.cancel();' style="
          padding: 6px 12px;
          border-radius: 999px;
          border: 1px solid #64748b;
          background: #0f172a;
          color: #cbd5e1;
          font-weight: 700;
          cursor: pointer;
          font-size: 13px;
      ">Stop</button>
    </div>
    """
    components.html(html_code, height=40)


def repeat_mic_widget(target_sentence: str, speech_lang: str, widget_id: str):
    safe_target = json.dumps(target_sentence)
    safe_lang = json.dumps(speech_lang)
    html_code = f"""
    <div id="mic_box_{widget_id}" style="
        margin-top: 8px;
        padding: 10px 12px;
        border-radius: 16px;
        background: rgba(15, 23, 42, 0.72);
        border: 1px solid rgba(250, 204, 21, 0.45);
    ">
      <div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;">
        <button id="rec_btn_{widget_id}" type="button" style="
            padding: 7px 15px;
            border-radius: 999px;
            border: 1px solid #facc15;
            background: #221b05;
            color: #fde047;
            font-weight: 800;
            cursor: pointer;
            font-size: 13px;
        ">Mic: Repeat Sentence</button>
        <button id="stop_rec_btn_{widget_id}" type="button" style="
            padding: 7px 13px;
            border-radius: 999px;
            border: 1px solid #94a3b8;
            background: #1e293b;
            color: #e2e8f0;
            font-weight: 700;
            cursor: pointer;
            font-size: 13px;
        ">Stop Mic</button>
        <audio id="playback_{widget_id}" controls style="height:30px;max-width:220px;display:none;"></audio>
      </div>
      <div id="status_{widget_id}" style="margin-top:6px;font-size:12px;color:#cbd5e1;">
        Tap "Mic: Repeat Sentence" and say the target line aloud.
      </div>
      <div id="heard_{widget_id}" style="margin-top:4px;font-size:13px;color:#f8fafc;font-weight:600;"></div>
    </div>

    <script>
    (function() {{
        const target = {safe_target};
        const langTag = {safe_lang};
        const recBtn = document.getElementById("rec_btn_{widget_id}");
        const stopBtn = document.getElementById("stop_rec_btn_{widget_id}");
        const audioEl = document.getElementById("playback_{widget_id}");
        const statusEl = document.getElementById("status_{widget_id}");
        const heardEl = document.getElementById("heard_{widget_id}");

        let mediaRecorder = null;
        let audioChunks = [];
        let streamRef = null;
        let recognition = null;
        let finalTranscript = "";

        function normalizeText(s) {{
            return (s || "").toLowerCase().replace(/[^\\p{{L}}\\p{{N}}\\s]/gu, "").replace(/\\s+/g, " ").trim();
        }}

        function evaluateRepeat(spoken) {{
            const a = normalizeText(spoken);
            const b = normalizeText(target);
            if (!a) {{
                heardEl.innerText = "No speech detected — try speaking closer to your mic.";
                return;
            }}
            const match = a === b || b.includes(a) || a.includes(b);
            heardEl.innerText = "You said: \\"" + spoken + "\\" — " + (match ? "Nice match!" : "Good try! Compare with: \\"" + target + "\\"");
        }}

        function stopAll() {{
            try {{ if (recognition) recognition.stop(); }} catch (e) {{}}
            try {{ if (mediaRecorder && mediaRecorder.state !== "inactive") mediaRecorder.stop(); }} catch (e) {{}}
            try {{ if (streamRef) streamRef.getTracks().forEach(t => t.stop()); }} catch (e) {{}}
            statusEl.innerText = "Mic stopped.";
        }}

        recBtn.addEventListener("click", async function() {{
            finalTranscript = "";
            heardEl.innerText = "";
            statusEl.innerText = "Listening... repeat the sentence now.";

            try {{
                if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {{
                    streamRef = await navigator.mediaDevices.getUserMedia({{ audio: true }});
                    audioChunks = [];
                    mediaRecorder = new MediaRecorder(streamRef);
                    mediaRecorder.ondataavailable = function(ev) {{
                        if (ev.data && ev.data.size > 0) audioChunks.push(ev.data);
                    }};
                    mediaRecorder.onstop = function() {{
                        const blob = new Blob(audioChunks, {{ type: "audio/webm" }});
                        audioEl.src = URL.createObjectURL(blob);
                        audioEl.style.display = "inline-block";
                    }};
                    mediaRecorder.start();
                }}
            }} catch (err) {{}}

            const SR = window.SpeechRecognition || window.webkitSpeechRecognition || window.parent.SpeechRecognition || window.parent.webkitSpeechRecognition;
            if (SR) {{
                try {{
                    recognition = new SR();
                    recognition.lang = langTag;
                    recognition.interimResults = true;
                    recognition.maxAlternatives = 1;
                    recognition.onresult = function(event) {{
                        let txt = "";
                        for (let i = 0; i < event.results.length; i++) {{
                            txt += event.results[i][0].transcript + " ";
                        }}
                        finalTranscript = txt.trim();
                        heardEl.innerText = "Hearing: \\"" + finalTranscript + "\\"";
                    }};
                    recognition.onend = function() {{
                        try {{ if (mediaRecorder && mediaRecorder.state !== "inactive") mediaRecorder.stop(); }} catch (e) {{}}
                        try {{ if (streamRef) streamRef.getTracks().forEach(t => t.stop()); }} catch (e) {{}}
                        statusEl.innerText = "Done listening.";
                        evaluateRepeat(finalTranscript);
                    }};
                    recognition.onerror = function() {{
                        statusEl.innerText = "Speech text unavailable — you can still play back your voice recording above.";
                    }};
                    recognition.start();
                }} catch (err) {{}}
            }} else {{
                statusEl.innerText = "Recording voice (click Stop Mic when finished repeating).";
            }}
        }});

        stopBtn.addEventListener("click", stopAll);
    }})();
    </script>
    """
    components.html(html_code, height=115)


def decode_share_token(token: str) -> dict | None:
    try:
        raw = base64.urlsafe_b64decode(urllib.parse.unquote(token).encode("utf-8"))
        return json.loads(raw.decode("utf-8"))
    except Exception:
        return None


def open_pod(mode_name: str):
    st.session_state["active_mode"] = mode_name


def jump_to_concept_lesson(topic_text: str, lang: str, grade: str):
    clean_topic = topic_text.strip()
    if not clean_topic:
        return
    with st.spinner(f"Building lesson on {clean_topic}..."):
        data = generate_concept_pack(clean_topic, lang, grade)
        show_api_banner(data)
        st.session_state["concept_data"] = data
        st.session_state["prefill_concept_topic"] = clean_topic
        shuffled = list(data.get("logic_steps", []))
        random.shuffle(shuffled)
        st.session_state["shuffled_steps"] = shuffled
        st.session_state["active_mode"] = "Concept Studio"


def send_outside_box_turn(user_text: str, lang: str, grade: str):
    clean_msg = (user_text or "").strip()
    if not clean_msg:
        return
    history = list(st.session_state.get("outside_box_chat", []))
    history.append({"role": "user", "content": clean_msg})
    with st.spinner("Thinking outside the box..."):
        res = chat_outside_box_thinker(
            chat_history=history,
            user_message=clean_msg,
            language=lang,
            grade_band=grade,
        )
    show_api_banner(res)
    history.append(
        {
            "role": "assistant",
            "content": to_textbook_math(res.get("reply", "")),
            "twist_clue": to_textbook_math(res.get("twist_clue", "")),
            "next_challenge": to_textbook_math(res.get("next_challenge", "")),
        }
    )
    st.session_state["outside_box_chat"] = history
    save_history_entry(
        "Outside Box Thinkers",
        clean_msg[:60],
        f"Chat turn in {lang}",
    )


def render_question_customizer(prefix: str, default_diff: str = "Medium"):
    with st.expander("Customize Question Styles, Difficulty & Layout", expanded=True):
        q_col1, q_col2 = st.columns([3, 1])
        with q_col1:
            selected_types = st.multiselect(
                "Pick question styles (18 options available):",
                options=QUESTION_TYPE_OPTIONS,
                default=[
                    "Analytical Questions",
                    "Real-Life Situations",
                    "Conceptual Deep-Dive",
                    "Case Study Scenarios",
                ],
                key=f"{prefix}_qtypes",
            )
        with q_col2:
            preset = st.selectbox(
                "Quick style mix",
                options=[
                    "Custom Selection",
                    "Exam Board Mix",
                    "Real-World & Practical",
                    "Brain-Teaser & HOTS",
                    "All Styles Surprise",
                ],
                index=0,
                key=f"{prefix}_preset",
            )

        if preset == "Exam Board Mix":
            active_types = [
                "Analytical Questions",
                "Assertion & Reasoning",
                "Case Study Scenarios",
                "Numerical & Calculation",
                "Compare & Contrast",
            ]
        elif preset == "Real-World & Practical":
            active_types = [
                "Real-Life Situations",
                "Everyday Tech & Science Applications",
                "Case Study Scenarios",
                "Cause & Effect Prediction",
                "Design & Experiment Setup",
            ]
        elif preset == "Brain-Teaser & HOTS":
            active_types = [
                "HOTS (Higher-Order Thinking)",
                "Error & Trap Spotting",
                "Reverse Engineering (Find Missing Input)",
                "Multi-Concept Integration",
                "Data & Table Interpretation",
            ]
        elif preset == "All Styles Surprise":
            active_types = QUESTION_TYPE_OPTIONS[:]
        else:
            active_types = selected_types if selected_types else ["Analytical Questions", "Real-Life Situations"]

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            num_q = st.slider(
                "Number of questions",
                min_value=3,
                max_value=15,
                value=5,
                step=1,
                key=f"{prefix}_num_q",
            )
        with c2:
            diff_idx = DIFFICULTY_LEVELS.index(default_diff) if default_diff in DIFFICULTY_LEVELS else 1
            difficulty = st.selectbox(
                "Difficulty level",
                options=DIFFICULTY_LEVELS,
                index=diff_idx,
                key=f"{prefix}_diff",
            )
        with c3:
            layout_style = st.selectbox(
                "Card display layout",
                options=["Interactive Cards", "One-by-One Focus", "Compact Sheet", "Two-Column Grid"],
                index=0,
                key=f"{prefix}_layout",
            )
        with c4:
            focus_area = st.selectbox(
                "Question focus",
                options=["Balanced Chapter Coverage", "Weak-Spot & Trap Focus", "Application Heavy", "Concept Clarity"],
                index=0,
                key=f"{prefix}_focus",
            )

        t1, t2, t3, t4 = st.columns(4)
        with t1:
            show_hints = st.toggle("Show hints", value=True, key=f"{prefix}_hints")
        with t2:
            show_type_tags = st.toggle("Show style tags", value=True, key=f"{prefix}_badges")
        with t3:
            show_marks = st.toggle("Show marks / points", value=True, key=f"{prefix}_marks")
        with t4:
            read_aloud = st.toggle("Show Listen buttons", value=True, key=f"{prefix}_audio")

    return {
        "question_types": active_types,
        "num_questions": num_q,
        "difficulty": difficulty,
        "layout_style": layout_style,
        "focus_area": focus_area,
        "show_hints": show_hints,
        "show_type_tags": show_type_tags,
        "show_marks": show_marks,
        "read_aloud": read_aloud,
    }


if "active_mode" not in st.session_state:
    st.session_state["active_mode"] = "Home"

query_params = st.query_params
if "lesson" in query_params and "concept_data" not in st.session_state:
    shared = decode_share_token(query_params["lesson"])
    if shared:
        st.session_state["concept_data"] = shared
        steps = list(shared.get("logic_steps", []))
        random.shuffle(steps)
        st.session_state["shuffled_steps"] = steps
        st.session_state["active_mode"] = "Concept Studio"

st.title("Studo App")
st.caption("Click any glowing mission pod to enter its setup page — 13 study & thinking modes, 100+ learnable world languages, and 20 live themes.")

top_c1, top_c2, top_c3 = st.columns([2, 2, 3])
with top_c1:
    selected_lang = st.selectbox("Language", LANGUAGES, index=0, key="global_lang")
with top_c2:
    grade_band = st.selectbox(
        "Class / Level",
        [
            "Classes 1–5",
            "Classes 6–8",
            "Classes 9–10",
            "Classes 11–12",
        ],
        index=1,
        key="global_grade",
    )
with top_c3:
    selected_bg = st.selectbox(
        "Background Theme (20 Themes)",
        options=list(BACKGROUNDS.keys()),
        index=0,
        key="global_bg",
    )

inject_theme(selected_bg)
render_language_writing_guide(selected_lang, "global")

lang_code = LANG_CODES.get(selected_lang, "en-IN")
mode = st.session_state["active_mode"]

st.divider()

# -------------------------------------------------------------------------
# HOME HUB — 13 DISTINCT COLORFUL & PLAYFUL PODS + RECENT HISTORY
# -------------------------------------------------------------------------
if mode == "Home":
    st.subheader("Pick Your Mission Pod (13 Modes)")

    r1_a, r1_b = st.columns(2)
    with r1_a:
        with st.container(border=True, key="hub_1"):
            st.markdown("### 1. Chapter Quiz")
            st.write(
                "Enter any chapter name, pick from 18 question styles like Analytical Questions and Real-Life Situations, and get instant score feedback."
            )
            st.button(
                "Start Chapter Quiz",
                use_container_width=True,
                key="btn_hub_1",
                on_click=open_pod,
                args=("Chapter Quiz",),
            )

    with r1_b:
        with st.container(border=True, key="hub_2"):
            st.markdown("### 2. Test Paper Builder")
            st.write(
                "Enter a chapter name and choose Easy, Medium, Hard, Extreme, or Next Level—with Exam Mode, timer, answer boxes, and marking keys."
            )
            st.button(
                "Create Test Paper",
                use_container_width=True,
                key="btn_hub_2",
                on_click=open_pod,
                args=("Test Paper Builder",),
            )

    r2_a, r2_b, r2_c = st.columns(3)
    with r2_a:
        with st.container(border=True, key="hub_3"):
            st.markdown("#### 3. Concept Studio")
            st.write("Learn any topic with analogies, sliders, step logic, and side-by-side comparisons.")
            st.button(
                "Open Concept Studio",
                use_container_width=True,
                key="btn_hub_3",
                on_click=open_pod,
                args=("Concept Studio",),
            )

    with r2_b:
        with st.container(border=True, key="hub_4"):
            st.markdown("#### 4. Formula Sheet")
            st.write("Browse chapter formulas, symbol meanings, and step-by-step worked examples.")
            st.button(
                "Open Formula Sheet",
                use_container_width=True,
                key="btn_hub_4",
                on_click=open_pod,
                args=("Formula Sheet",),
            )

    with r2_c:
        with st.container(border=True, key="hub_5"):
            st.markdown("#### 5. Study Planner")
            st.write("Enter your chapters and exam date to build a day-by-day active study schedule.")
            st.button(
                "Open Study Planner",
                use_container_width=True,
                key="btn_hub_5",
                on_click=open_pod,
                args=("Study Planner",),
            )

    r3_a, r3_b, r3_c = st.columns(3)
    with r3_a:
        with st.container(border=True, key="hub_6"):
            st.markdown("#### 6. Flashcard Deck")
            st.write("Flip through interactive memory cards for rapid recall of definitions, rules, and facts.")
            st.button(
                "Open Flashcards",
                use_container_width=True,
                key="btn_hub_6",
                on_click=open_pod,
                args=("Flashcard Deck",),
            )

    with r3_b:
        with st.container(border=True, key="hub_7"):
            st.markdown("#### 7. Doubt Solver")
            st.write("Type or paste any tough question to get a clear, step-by-step tutor explanation.")
            st.button(
                "Ask a Doubt",
                use_container_width=True,
                key="btn_hub_7",
                on_click=open_pod,
                args=("Doubt Solver",),
            )

    with r3_c:
        with st.container(border=True, key="hub_8"):
            st.markdown("#### 8. Chapter Summary")
            st.write("Get crisp revision notes, key takeaways, and must-remember terms in seconds.")
            st.button(
                "Get Summary",
                use_container_width=True,
                key="btn_hub_8",
                on_click=open_pod,
                args=("Chapter Summary",),
            )

    with st.container(border=True, key="hub_9"):
        st.markdown("### 9. Test Result Analyzer & Fix-It Drill")
        st.write(
            "Upload test PDFs (up to 20 MB each) from a failed or past test to spot weak topics, jump straight into learning them, check AI-style phrasing, and practice a fix-it test."
        )
        st.button(
            "Analyze Test Paper",
            use_container_width=True,
            key="btn_hub_9",
            on_click=open_pod,
            args=("Test Analyzer",),
        )

    r4_a, r4_b, r4_c = st.columns(3)
    with r4_a:
        with st.container(border=True, key="hub_10"):
            st.markdown("#### 10. Homework Solver")
            st.write(
                "Paste prompts or upload homework PDFs (up to 20 MB) for step-by-step solutions and writing tips."
            )
            st.button(
                "Solve Homework",
                use_container_width=True,
                key="btn_hub_10",
                on_click=open_pod,
                args=("Homework Solver",),
            )

    with r4_b:
        with st.container(border=True, key="hub_11"):
            st.markdown("#### 11. Writing Studio")
            st.write(
                "Write & humanize essays, formal/informal letters, notices, diary entries, speeches, reports, and stories."
            )
            st.button(
                "Open Writing Studio",
                use_container_width=True,
                key="btn_hub_11",
                on_click=open_pod,
                args=("Writing Studio",),
            )

    with r4_c:
        with st.container(border=True, key="hub_12"):
            st.markdown("#### 12. Language Learner & Mic")
            st.write(
                "Search 100+ world & country languages (French, Telugu, Spanish, Advanced English, Chinese, Japanese) with levels & repeat mic."
            )
            st.button(
                "Open Language Learner",
                use_container_width=True,
                key="btn_hub_12",
                on_click=open_pod,
                args=("Language Learner",),
            )

    with st.container(border=True, key="hub_13"):
        st.markdown("### 13. Outside Box Thinkers")
        st.write(
            "Ask confusing paradoxes, weird 'what-if' questions, or chat back-and-forth with a lateral-thinking mentor who throws mind-bending brain-twisters your way."
        )
        st.button(
            "Enter Outside Box Thinkers",
            use_container_width=True,
            key="btn_hub_13",
            on_click=open_pod,
            args=("Outside Box Thinkers",),
        )

    history_items = load_history()
    if history_items:
        with st.expander("Recent Study Activity & Scores", expanded=False):
            for h in history_items[:10]:
                st.write(f"**[{h.get('time')}] {h.get('category')} — {h.get('title')}:** {h.get('detail')}")

# -------------------------------------------------------------------------
# 1. CHAPTER QUIZ
# -------------------------------------------------------------------------
elif mode == "Chapter Quiz":
    st.button("← Back to Home Hub", key="quiz_back_home", on_click=open_pod, args=("Home",))
    render_language_writing_guide(selected_lang, "quiz")

    with st.container(border=True):
        st.subheader("1. Chapter Quiz — Setup Your Quiz")
        quiz_chapter = st.text_input(
            "Which chapter do you want a quiz on?",
            placeholder="Example: Light Reflection and Refraction, Linear Equations, Fractions...",
            key="quiz_chapter_input",
        )

        opts = render_question_customizer(prefix="quiz", default_diff="Medium")

        if st.button("Create Quiz", type="primary", key="btn_create_quiz"):
            if not quiz_chapter.strip():
                st.warning("Please enter a chapter name first.")
            else:
                with st.spinner("Preparing your interactive quiz..."):
                    q_data = generate_chapter_quiz(
                        chapter_name=f"{quiz_chapter.strip()} ({opts['focus_area']})",
                        question_types=opts["question_types"],
                        num_questions=opts["num_questions"],
                        difficulty=opts["difficulty"],
                        language=selected_lang,
                        grade_band=grade_band,
                    )
                    show_api_banner(q_data)
                    st.session_state["quiz_data"] = q_data
                    st.session_state["quiz_submitted"] = False
                    st.session_state["quiz_focus_idx"] = 0

    if "quiz_data" in st.session_state:
        q_data = st.session_state["quiz_data"]
        questions = q_data.get("questions", [])
        st.divider()
        st.markdown(f"### {to_textbook_math(q_data.get('quiz_title', quiz_chapter))}")

        def render_single_quiz_item(idx: int, q: dict):
            q_text = to_textbook_math(q.get("question", ""))
            q_type = to_textbook_math(q.get("question_type", "Question"))
            q_opts = [to_textbook_math(o) for o in q.get("options", [])]

            header_bits = [f"Q{idx + 1}."]
            if opts["show_type_tags"]:
                header_bits.append(f"[{q_type}]")
            if opts["show_marks"]:
                header_bits.append("(1 pt)")

            with st.container(border=True):
                st.markdown(f"**{' '.join(header_bits)}** {q_text}")
                if opts["read_aloud"]:
                    speak_button(q_text, lang_code, f"q_audio_{idx}")
                if opts["show_hints"] and q.get("hint"):
                    with st.expander("Need a hint?"):
                        st.write(to_textbook_math(q["hint"]))
                st.radio(
                    "Select your answer:",
                    options=q_opts,
                    index=None,
                    key=f"quiz_ans_{idx}",
                )

        if opts["layout_style"] == "One-by-One Focus" and questions:
            f_idx = min(st.session_state.get("quiz_focus_idx", 0), len(questions) - 1)
            st.caption(f"Question {f_idx + 1} of {len(questions)}")
            render_single_quiz_item(f_idx, questions[f_idx])
            nav_prev, nav_next = st.columns(2)
            with nav_prev:
                if st.button("← Previous Question", disabled=(f_idx == 0), key="q_prev_btn"):
                    st.session_state["quiz_focus_idx"] = max(0, f_idx - 1)
                    st.rerun()
            with nav_next:
                if st.button("Next Question →", disabled=(f_idx == len(questions) - 1), key="q_next_btn"):
                    st.session_state["quiz_focus_idx"] = min(len(questions) - 1, f_idx + 1)
                    st.rerun()
        elif opts["layout_style"] == "Two-Column Grid":
            for start in range(0, len(questions), 2):
                cols = st.columns(2)
                for offset in range(2):
                    if start + offset < len(questions):
                        with cols[offset]:
                            render_single_quiz_item(start + offset, questions[start + offset])
        else:
            for idx, q in enumerate(questions):
                render_single_quiz_item(idx, q)

        if st.button("Submit & Check Score", type="primary", key="btn_submit_quiz"):
            st.session_state["quiz_submitted"] = True
            score = 0
            for idx, q in enumerate(questions):
                correct = to_textbook_math(q.get("correct_option", ""))
                if st.session_state.get(f"quiz_ans_{idx}") == correct:
                    score += 1
            save_history_entry(
                "Chapter Quiz",
                to_textbook_math(q_data.get("quiz_title", quiz_chapter)),
                f"Scored {score}/{len(questions)} ({opts['difficulty']})",
            )

        if st.session_state.get("quiz_submitted"):
            score = 0
            for idx, q in enumerate(questions):
                correct = to_textbook_math(q.get("correct_option", ""))
                if st.session_state.get(f"quiz_ans_{idx}") == correct:
                    score += 1

            st.success(f"Your Score: {score} / {len(questions)}")
            for idx, q in enumerate(questions):
                correct = to_textbook_math(q.get("correct_option", ""))
                explanation = to_textbook_math(q.get("explanation", ""))
                chosen = st.session_state.get(f"quiz_ans_{idx}")
                if chosen == correct:
                    st.markdown(f"**Q{idx + 1}:** Correct — *{correct}*")
                else:
                    st.markdown(f"**Q{idx + 1}:** Your pick: *{chosen or 'Not answered'}* | Correct answer: **{correct}**")
                st.caption(explanation)

# -------------------------------------------------------------------------
# 2. TEST PAPER BUILDER (WITH EXAM MODE & TIMER)
# -------------------------------------------------------------------------
elif mode == "Test Paper Builder":
    st.button("← Back to Home Hub", key="test_back_home", on_click=open_pod, args=("Home",))
    render_language_writing_guide(selected_lang, "test")

    with st.container(border=True):
        st.subheader("2. Test Paper Builder — Setup Your Paper")
        test_chapter = st.text_input(
            "Which chapter is this test paper for?",
            placeholder="Example: Chemical Equations, Triangles, Gravitation, Mensuration...",
            key="test_chapter_input",
        )

        opts = render_question_customizer(prefix="test", default_diff="Medium")

        if st.button("Generate Test Paper", type="primary", key="btn_gen_test"):
            if not test_chapter.strip():
                st.warning("Please enter a chapter name first.")
            else:
                with st.spinner(f"Building {opts['difficulty']} test paper..."):
                    t_data = generate_test_paper(
                        chapter_name=f"{test_chapter.strip()} ({opts['focus_area']})",
                        difficulty=opts["difficulty"],
                        question_types=opts["question_types"],
                        num_questions=opts["num_questions"],
                        language=selected_lang,
                        grade_band=grade_band,
                    )
                    show_api_banner(t_data)
                    st.session_state["test_paper_data"] = t_data
                    st.session_state["test_focus_idx"] = 0
                    mins = int(t_data.get("suggested_minutes", len(t_data.get("questions", [])) * 4))
                    st.session_state["test_timer_end"] = time.time() + max(1, mins) * 60
                    save_history_entry(
                        "Test Paper",
                        to_textbook_math(t_data.get("paper_title", test_chapter)),
                        f"{opts['difficulty']} • {t_data.get('total_marks', len(t_data.get('questions', [])) * 2)} Marks",
                    )

    if "test_paper_data" in st.session_state:
        t_data = st.session_state["test_paper_data"]
        questions = t_data.get("questions", [])
        st.divider()

        st.markdown(f"### {to_textbook_math(t_data.get('paper_title', test_chapter))}")
        m1, m2, m3 = st.columns(3)
        m1.metric("Difficulty", opts["difficulty"])
        m2.metric("Total Marks", t_data.get("total_marks", len(questions) * 2))
        m3.metric("Suggested Time", f"{t_data.get('suggested_minutes', len(questions) * 4)} mins")

        timer_end = st.session_state.get("test_timer_end")
        if timer_end:
            rem = max(0, int(timer_end - time.time()))
            mins_left, secs_left = divmod(rem, 60)
            tc1, tc2 = st.columns([2, 1])
            with tc1:
                st.info(f"Exam Countdown Remaining: **{mins_left:02d}:{secs_left:02d}**")
            with tc2:
                if st.button("Refresh Timer", key="btn_refresh_timer"):
                    st.rerun()

        if t_data.get("instructions"):
            st.info(to_textbook_math(t_data["instructions"]))

        ctrl1, ctrl2, ctrl3 = st.columns(3)
        with ctrl1:
            exam_mode = st.toggle("Exam Mode (hide answers & hints)", value=False, key="test_exam_mode")
        with ctrl2:
            reveal_all_answers = st.toggle(
                "Show all model answers",
                value=False,
                disabled=exam_mode,
                key="test_show_all_ans",
            )
        with ctrl3:
            practice_boxes = st.toggle("Show answer boxes to type responses", value=True, key="test_ans_boxes")

        def render_single_test_item(idx: int, q: dict):
            q_num = q.get("q_number", idx + 1)
            q_type = to_textbook_math(q.get("question_type", "Question"))
            q_marks = q.get("marks", 2)
            q_text = to_textbook_math(q.get("question", ""))
            q_hint = to_textbook_math(q.get("hint", ""))
            q_ans = to_textbook_math(q.get("model_answer", ""))

            badge_parts = [f"Q{q_num}."]
            if opts["show_type_tags"]:
                badge_parts.append(f"[{q_type}]")
            if opts["show_marks"]:
                badge_parts.append(f"({q_marks} Marks)")

            with st.container(border=True):
                st.markdown(f"**{' '.join(badge_parts)}** {q_text}")
                if opts["read_aloud"]:
                    speak_button(q_text, lang_code, f"t_audio_{idx}")
                if not exam_mode and opts["show_hints"] and q_hint:
                    with st.expander("Hint"):
                        st.write(q_hint)
                if practice_boxes:
                    st.text_area(
                        "Write your answer here:",
                        height=90,
                        key=f"test_student_resp_{idx}",
                        placeholder="Type your steps and final answer...",
                    )
                if not exam_mode:
                    if reveal_all_answers:
                        st.success(f"**Model Answer:** {q_ans}")
                    else:
                        with st.expander("Check Model Answer"):
                            st.write(q_ans)

        if opts["layout_style"] == "One-by-One Focus" and questions:
            tf_idx = min(st.session_state.get("test_focus_idx", 0), len(questions) - 1)
            st.caption(f"Question {tf_idx + 1} of {len(questions)}")
            render_single_test_item(tf_idx, questions[tf_idx])
            t_prev, t_next = st.columns(2)
            with t_prev:
                if st.button("← Previous", disabled=(tf_idx == 0), key="t_prev_btn"):
                    st.session_state["test_focus_idx"] = max(0, tf_idx - 1)
                    st.rerun()
            with t_next:
                if st.button("Next →", disabled=(tf_idx == len(questions) - 1), key="t_next_btn"):
                    st.session_state["test_focus_idx"] = min(len(questions) - 1, tf_idx + 1)
                    st.rerun()
        elif opts["layout_style"] == "Two-Column Grid":
            for start in range(0, len(questions), 2):
                cols = st.columns(2)
                for offset in range(2):
                    if start + offset < len(questions):
                        with cols[offset]:
                            render_single_test_item(start + offset, questions[start + offset])
        else:
            for idx, q in enumerate(questions):
                render_single_test_item(idx, q)

        paper_lines = [
            f"# {to_textbook_math(t_data.get('paper_title', test_chapter))}",
            f"Difficulty: {opts['difficulty']} | Total Marks: {t_data.get('total_marks', len(questions) * 2)}",
            "",
        ]
        for idx, q in enumerate(questions):
            q_num = q.get("q_number", idx + 1)
            paper_lines.append(f"Q{q_num}. [{q.get('question_type', '')}] ({q.get('marks', 2)} Marks)")
            paper_lines.append(to_textbook_math(q.get("question", "")))
            paper_lines.append(f"Answer: {to_textbook_math(q.get('model_answer', ''))}")
            paper_lines.append("")

        st.download_button(
            label="Download Test Paper & Answer Key",
            data="\n".join(paper_lines),
            file_name="studo_practice_test_paper.txt",
            mime="text/plain",
        )

# -------------------------------------------------------------------------
# 3. CONCEPT STUDIO (LESSON + COMPARE TWO THINGS)
# -------------------------------------------------------------------------
elif mode == "Concept Studio":
    st.button("← Back to Home Hub", key="concept_back_home", on_click=open_pod, args=("Home",))
    render_language_writing_guide(selected_lang, "concept")

    studio_tab1, studio_tab2 = st.tabs(["Interactive Concept Lesson", "Compare Two Things"])

    with studio_tab1:
        with st.container(border=True):
            st.subheader("3. Concept Studio — Setup Your Lesson")
            default_topic = st.session_state.pop("prefill_concept_topic", "")
            topic_input = st.text_area(
                "Which topic or concept do you want to explore?",
                value=default_topic,
                placeholder="Example: Photosynthesis, Ohm's Law, Trigonometry, or paste a paragraph from your book...",
                height=110,
            )

            if st.button("Build Interactive Lesson", type="primary"):
                if not topic_input.strip():
                    st.warning("Enter a topic or paste text first.")
                else:
                    with st.spinner("Creating interactive lesson..."):
                        data = generate_concept_pack(topic_input.strip(), selected_lang, grade_band)
                        show_api_banner(data)
                        st.session_state["concept_data"] = data
                        shuffled = list(data["logic_steps"])
                        random.shuffle(shuffled)
                        st.session_state["shuffled_steps"] = shuffled

        if "concept_data" in st.session_state:
            data = st.session_state["concept_data"]
            st.subheader(to_textbook_math(data["title"]))

            with st.expander("1. Everyday Analogy (Start Here)", expanded=True):
                st.write(to_textbook_math(data["analogy"]))
                speak_button(to_textbook_math(data["analogy"]), lang_code, "l1")

            with st.expander("2. How It Works (Step-by-Step)", expanded=(grade_band != "Classes 1–5")):
                for idx, point in enumerate(data["how_it_works"], start=1):
                    st.write(f"{idx}. {to_textbook_math(point)}")
                speak_button(" ".join(to_textbook_math(p) for p in data["how_it_works"]), lang_code, "l2")

            with st.expander("3. Exam Keywords & Definitions", expanded=False):
                for kw in data["exam_keywords"]:
                    st.write(f"- {to_textbook_math(kw)}")
                speak_button(" ".join(to_textbook_math(k) for k in data["exam_keywords"]), lang_code, "l3")

            st.divider()

            st.markdown("### What-If Interactive Slider")
            s_cfg = data["slider"]
            val = st.slider(
                f"{to_textbook_math(s_cfg['name'])} ({to_textbook_math(s_cfg['unit'])})",
                min_value=int(s_cfg["min"]),
                max_value=int(s_cfg["max"]),
                value=int(s_cfg["default"]),
            )
            span = max(1, int(s_cfg["max"]) - int(s_cfg["min"]))
            ratio = (val - int(s_cfg["min"])) / span

            if ratio < 0.34:
                st.info(f"**Result:** {to_textbook_math(s_cfg['low_effect'])}")
            elif ratio < 0.67:
                st.info(f"**Result:** {to_textbook_math(s_cfg['mid_effect'])}")
            else:
                st.info(f"**Result:** {to_textbook_math(s_cfg['high_effect'])}")

            st.divider()

            st.markdown("### Rebuild the Logic")
            shuffled = st.session_state.get("shuffled_steps", data["logic_steps"])
            user_order = []
            used = set()

            for i in range(len(shuffled)):
                choices = ["Select step..."] + [to_textbook_math(s) for s in shuffled if to_textbook_math(s) not in used]
                picked = st.selectbox(f"Step {i + 1}", choices, key=f"logic_pick_{i}")
                if picked != "Select step...":
                    user_order.append(picked)
                    used.add(picked)

            correct_steps_clean = [to_textbook_math(s) for s in data["logic_steps"]]

            if st.button("Check Logic Order"):
                if len(user_order) < len(shuffled):
                    st.warning("Fill all step slots before checking.")
                elif user_order == correct_steps_clean:
                    st.success("Exact right order!")
                    for idx, reason in enumerate(data["logic_reasons"], start=1):
                        st.write(f"{idx}. {to_textbook_math(reason)}")
                else:
                    st.error("Not quite right—check where the sequence breaks:")
                    for idx, (u_step, c_step, reason) in enumerate(
                        zip(user_order, correct_steps_clean, data["logic_reasons"]), start=1
                    ):
                        if u_step == c_step:
                            st.write(f"Step {idx}: Correct")
                        else:
                            st.write(f"Step {idx}: Needs adjustment — {to_textbook_math(reason)}")

    with studio_tab2:
        with st.container(border=True):
            st.subheader("Compare Two Concepts or Terms")
            c_a, c_b = st.columns(2)
            with c_a:
                comp_a = st.text_input("First item", placeholder="Example: Reflection", key="comp_a_input")
            with c_b:
                comp_b = st.text_input("Second item", placeholder="Example: Refraction", key="comp_b_input")

            if st.button("Compare Now", type="primary", key="btn_compare_two"):
                if not comp_a.strip() or not comp_b.strip():
                    st.warning("Enter both items to compare.")
                else:
                    with st.spinner("Comparing both topics..."):
                        st.session_state["compare_data"] = compare_two_concepts(
                            comp_a.strip(), comp_b.strip(), selected_lang, grade_band
                        )
                        show_api_banner(st.session_state["compare_data"])

        if "compare_data" in st.session_state:
            cdata = st.session_state["compare_data"]
            st.markdown(f"### {to_textbook_math(cdata.get('title', 'Comparison'))}")
            st.info(to_textbook_math(cdata.get("one_line_verdict", "")))
            for r in cdata.get("rows", []):
                with st.container(border=True):
                    st.markdown(f"**{to_textbook_math(r.get('aspect', 'Aspect'))}**")
                    st.write(f"- **A:** {to_textbook_math(r.get('first_item', ''))}")
                    st.write(f"- **B:** {to_textbook_math(r.get('second_item', ''))}")
                    st.caption(f"Key difference: {to_textbook_math(r.get('key_difference', ''))}")
            if cdata.get("common_exam_trap"):
                st.warning(f"**Exam Trap:** {to_textbook_math(cdata['common_exam_trap'])}")

# -------------------------------------------------------------------------
# 4. FORMULA SHEET
# -------------------------------------------------------------------------
elif mode == "Formula Sheet":
    st.button("← Back to Home Hub", key="formula_back_home", on_click=open_pod, args=("Home",))
    render_language_writing_guide(selected_lang, "formula")

    with st.container(border=True):
        st.subheader("4. Formula Sheet — Setup Your Sheet")
        chapter_input = st.text_input(
            "Which chapter's formulas do you need?",
            placeholder="Example: Trigonometry, Electricity, Motion, Quadratic Equations...",
        )

        if st.button("Get Chapter Formulas", type="primary"):
            if not chapter_input.strip():
                st.warning("Enter a chapter name first.")
            else:
                with st.spinner("Building formula sheet..."):
                    f_data = generate_formula_sheet(chapter_input.strip(), selected_lang, grade_band)
                    show_api_banner(f_data)
                    st.session_state["formula_sheet"] = f_data
                    st.session_state["selected_formula_idx"] = None

    if "formula_sheet" in st.session_state:
        f_data = st.session_state["formula_sheet"]
        formulas = f_data.get("formulas", [])
        active_idx = st.session_state.get("selected_formula_idx")

        if active_idx is not None and 0 <= active_idx < len(formulas):
            item = formulas[active_idx]
            if st.button("← Back to Formula Sheet"):
                st.session_state["selected_formula_idx"] = None
                st.rerun()

            st.subheader(to_textbook_math(item["name"]))
            render_formula_card_math(item)

            st.markdown("**What Each Symbol Means**")
            for var in item.get("variables", []):
                st.write(f"- {to_textbook_math(var)}")

            st.markdown("**How & Why It Works**")
            st.write(to_textbook_math(item["explanation"]))
            speak_button(to_textbook_math(item["explanation"]), lang_code, f"f_exp_{active_idx}")

            st.divider()
            example = item.get("worked_example", {})
            st.markdown("**Worked Example**")
            st.info(to_textbook_math(example.get("question", "")))
            for step_i, step_text in enumerate(example.get("steps", []), start=1):
                st.write(f"{step_i}. {to_textbook_math(step_text)}")

            st.divider()
            if st.button("Done — Return to Formula Sheet", type="primary"):
                st.session_state["selected_formula_idx"] = None
                st.rerun()
        else:
            st.subheader(f"{to_textbook_math(f_data['chapter_title'])} — Formula Sheet")
            sheet_lines = [f"{to_textbook_math(f_data['chapter_title'])} — Formula Sheet ({selected_lang})\n"]

            for idx, item in enumerate(formulas):
                with st.container(border=True):
                    f_col1, f_col2 = st.columns([3, 1])
                    with f_col1:
                        st.markdown(f"**{idx + 1}. {to_textbook_math(item['name'])}**")
                        render_formula_card_math(item)
                        st.caption(to_textbook_math(item["when_to_use"]))
                    with f_col2:
                        if st.button("Explain & Example", key=f"open_formula_{idx}"):
                            st.session_state["selected_formula_idx"] = idx
                            st.rerun()

                sheet_lines.append(f"{idx + 1}. {to_textbook_math(item['name'])}")
                sheet_lines.append(f"   {to_textbook_math(item['expression'])} — {to_textbook_math(item['when_to_use'])}\n")

            st.download_button(
                label="Download Formula Sheet",
                data="\n".join(sheet_lines),
                file_name="studo_chapter_formula_sheet.txt",
                mime="text/plain",
            )

# -------------------------------------------------------------------------
# 5. STUDY PLANNER
# -------------------------------------------------------------------------
elif mode == "Study Planner":
    st.button("← Back to Home Hub", key="planner_back_home", on_click=open_pod, args=("Home",))
    render_language_writing_guide(selected_lang, "planner")

    with st.container(border=True):
        st.subheader("5. Study Planner — Setup Your Schedule")
        uploaded_file = st.file_uploader("Upload Syllabus File (Text)", type=["txt"])
        pasted_portion = st.text_area(
            "Which chapters are coming in your exam?",
            placeholder="Chapter 1: Chemical Reactions\nChapter 2: Acids, Bases and Salts\nChapter 3: Metals and Non-metals...",
            height=130,
        )

        p_col1, p_col2 = st.columns(2)
        with p_col1:
            exam_date = st.date_input(
                "Exam Date",
                value=datetime.date.today() + datetime.timedelta(days=7),
                min_value=datetime.date.today(),
            )
        with p_col2:
            hours_per_day = st.slider("Study Hours Per Day", min_value=0.5, max_value=8.0, value=2.0, step=0.5)

        if st.button("Generate Exam Study Plan", type="primary"):
            portion_text = ""
            if uploaded_file is not None:
                portion_text = uploaded_file.read().decode("utf-8", errors="ignore")
            elif pasted_portion.strip():
                portion_text = pasted_portion.strip()

            if not portion_text:
                st.warning("Upload a syllabus file or paste your chapters first.")
            else:
                days_left = max(1, (exam_date - datetime.date.today()).days)
                with st.spinner("Building your day-by-day active study schedule..."):
                    plan = generate_study_plan(
                        portion_text=portion_text,
                        days_left=days_left,
                        hours_per_day=hours_per_day,
                        language=selected_lang,
                        grade_band=grade_band,
                    )
                    show_api_banner(plan)
                    st.session_state["study_plan"] = plan

    if "study_plan" in st.session_state:
        plan = st.session_state["study_plan"]
        st.info(to_textbook_math(plan["summary"]))
        plan_lines = [f"Exam Study Plan ({selected_lang})\n", f"{to_textbook_math(plan['summary'])}\n"]
        for day in plan["schedule"]:
            with st.container(border=True):
                st.markdown(f"#### {to_textbook_math(day['day_label'])} — {to_textbook_math(day['focus_topics'])}")
                st.caption(f"Time Split: {to_textbook_math(day['time_split'])}")
                for task in day["active_tasks"]:
                    st.write(f"- {to_textbook_math(task)}")
            plan_lines.append(f"{to_textbook_math(day['day_label'])} — {to_textbook_math(day['focus_topics'])}")
            plan_lines.append(f"Time Split: {to_textbook_math(day['time_split'])}")
            for task in day["active_tasks"]:
                plan_lines.append(f"  - {to_textbook_math(task)}")
            plan_lines.append("")

        st.download_button(
            label="Download Study Plan",
            data="\n".join(plan_lines),
            file_name="studo_exam_study_plan.txt",
            mime="text/plain",
        )

# -------------------------------------------------------------------------
# 6. FLASHCARD DECK
# -------------------------------------------------------------------------
elif mode == "Flashcard Deck":
    st.button("← Back to Home Hub", key="fc_back_home", on_click=open_pod, args=("Home",))
    render_language_writing_guide(selected_lang, "fc")

    with st.container(border=True):
        st.subheader("6. Flashcard Deck — Setup Your Cards")
        fc_chapter = st.text_input(
            "Which chapter do you want flashcards for?",
            placeholder="Example: Cell Structure, Acids and Bases, French Revolution...",
            key="fc_chapter_input",
        )
        fc_count = st.slider("Number of flashcards", min_value=4, max_value=15, value=6, key="fc_count")

        if st.button("Build Flashcards", type="primary", key="btn_build_fc"):
            if not fc_chapter.strip():
                st.warning("Please enter a chapter name first.")
            else:
                with st.spinner("Creating your flashcard deck..."):
                    fc_res = generate_flashcards(
                        fc_chapter.strip(), fc_count, selected_lang, grade_band
                    )
                    show_api_banner(fc_res)
                    st.session_state["fc_data"] = fc_res
                    st.session_state["fc_idx"] = 0
                    st.session_state["fc_flipped"] = False

    if "fc_data" in st.session_state:
        fc_data = st.session_state["fc_data"]
        cards = fc_data.get("cards", [])
        if cards:
            idx = min(st.session_state.get("fc_idx", 0), len(cards) - 1)
            card = cards[idx]
            st.divider()
            st.markdown(f"### {to_textbook_math(fc_data.get('deck_title', fc_chapter))}")
            st.caption(f"Card {idx + 1} of {len(cards)} • Category: {to_textbook_math(card.get('tag', 'Concept'))}")

            with st.container(border=True):
                if not st.session_state.get("fc_flipped", False):
                    st.markdown("#### Front (Try answering before flipping)")
                    st.markdown(f"### {to_textbook_math(card.get('front', ''))}")
                    speak_button(to_textbook_math(card.get("front", "")), lang_code, f"fc_front_{idx}")
                else:
                    st.markdown("#### Back (Answer)")
                    st.success(to_textbook_math(card.get("back", "")))
                    if card.get("memory_tip"):
                        st.info(f"Memory Tip: {to_textbook_math(card['memory_tip'])}")
                    speak_button(to_textbook_math(card.get("back", "")), lang_code, f"fc_back_{idx}")

            b1, b2, b3 = st.columns(3)
            with b1:
                if st.button("← Previous Card", disabled=(idx == 0), use_container_width=True, key="fc_prev"):
                    st.session_state["fc_idx"] = max(0, idx - 1)
                    st.session_state["fc_flipped"] = False
                    st.rerun()
            with b2:
                if st.button("Flip Card", type="primary", use_container_width=True, key="fc_flip"):
                    st.session_state["fc_flipped"] = not st.session_state.get("fc_flipped", False)
                    st.rerun()
            with b3:
                if st.button("Next Card →", disabled=(idx == len(cards) - 1), use_container_width=True, key="fc_next"):
                    st.session_state["fc_idx"] = min(len(cards) - 1, idx + 1)
                    st.session_state["fc_flipped"] = False
                    st.rerun()

# -------------------------------------------------------------------------
# 7. DOUBT SOLVER
# -------------------------------------------------------------------------
elif mode == "Doubt Solver":
    st.button("← Back to Home Hub", key="doubt_back_home", on_click=open_pod, args=("Home",))
    render_language_writing_guide(selected_lang, "doubt")

    with st.container(border=True):
        st.subheader("7. Doubt Solver — Ask Your Question")
        doubt_input = st.text_area(
            "What is your question or doubt?",
            placeholder="Example: Why does a pencil look bent in water? Or paste any numerical/word problem...",
            height=120,
            key="doubt_input",
        )

        if st.button("Solve My Doubt", type="primary", key="btn_solve_doubt"):
            if not doubt_input.strip():
                st.warning("Type or paste your question first.")
            else:
                with st.spinner("Working out a clear explanation..."):
                    d_res = generate_doubt_solution(
                        doubt_input.strip(), selected_lang, grade_band
                    )
                    show_api_banner(d_res)
                    st.session_state["doubt_data"] = d_res

    if "doubt_data" in st.session_state:
        d_data = st.session_state["doubt_data"]
        st.divider()
        st.caption(f"Core Concept: {to_textbook_math(d_data.get('concept_used', ''))}")
        st.success(f"**Quick Answer:** {to_textbook_math(d_data.get('quick_answer', ''))}")
        speak_button(to_textbook_math(d_data.get("quick_answer", "")), lang_code, "doubt_audio")

        st.markdown("#### Step-by-Step Walkthrough")
        for i, step in enumerate(d_data.get("step_by_step", []), start=1):
            with st.container(border=True):
                st.write(f"**Step {i}:** {to_textbook_math(step)}")

        if d_data.get("check_yourself"):
            st.info(f"**Try This Next:** {to_textbook_math(d_data['check_yourself'])}")

# -------------------------------------------------------------------------
# 8. CHAPTER SUMMARY
# -------------------------------------------------------------------------
elif mode == "Chapter Summary":
    st.button("← Back to Home Hub", key="sum_back_home", on_click=open_pod, args=("Home",))
    render_language_writing_guide(selected_lang, "sum")

    with st.container(border=True):
        st.subheader("8. Chapter Summary — Setup Your Notes")
        sum_chapter = st.text_input(
            "Which chapter do you want a summary for?",
            placeholder="Example: Sound, Resources and Development, Polynomials...",
            key="sum_chapter_input",
        )

        if st.button("Create Summary Notes", type="primary", key="btn_sum"):
            if not sum_chapter.strip():
                st.warning("Please enter a chapter name first.")
            else:
                with st.spinner("Creating crisp revision notes..."):
                    s_res = generate_chapter_summary(
                        sum_chapter.strip(), selected_lang, grade_band
                    )
                    show_api_banner(s_res)
                    st.session_state["sum_data"] = s_res

    if "sum_data" in st.session_state:
        s_data = st.session_state["sum_data"]
        st.divider()
        st.markdown(f"### {to_textbook_math(s_data.get('chapter_title', sum_chapter))}")
        st.info(to_textbook_math(s_data.get("big_picture", "")))
        speak_button(to_textbook_math(s_data.get("big_picture", "")), lang_code, "sum_audio")

        st.markdown("#### Key Takeaways")
        for pt in s_data.get("key_points", []):
            st.write(f"- {to_textbook_math(pt)}")

        st.markdown("#### Must-Remember Terms")
        pairs = s_data.get("must_remember_pairs", [])
        for start in range(0, len(pairs), 2):
            cols = st.columns(2)
            for offset in range(2):
                if start + offset < len(pairs):
                    pair = pairs[start + offset]
                    with cols[offset]:
                        with st.container(border=True):
                            st.markdown(f"**{to_textbook_math(pair.get('term', ''))}**")
                            st.write(to_textbook_math(pair.get("meaning", "")))

        if s_data.get("quick_recap_line"):
            st.success(f"**One-Line Recap:** {to_textbook_math(s_data['quick_recap_line'])}")

# -------------------------------------------------------------------------
# 9. TEST RESULT ANALYZER & FIX-IT DRILL (PDF UPLOAD UP TO 20 MB)
# -------------------------------------------------------------------------
elif mode == "Test Analyzer":
    st.button("← Back to Home Hub", key="analyzer_back_home", on_click=open_pod, args=("Home",))
    render_language_writing_guide(selected_lang, "analyzer")

    with st.container(border=True):
        st.subheader("9. Test Result Analyzer & Fix-It Drill")
        st.caption(
            f"Upload PDFs (up to {MAX_PDF_MB} MB each) of a test paper you wrote and failed—we will spot weak topics, help you learn them, check AI-style phrasing, and build a fix-it test."
        )

        uploaded_pdfs = st.file_uploader(
            f"Upload test PDF files (max {MAX_PDF_MB} MB per PDF)",
            type=["pdf"],
            accept_multiple_files=True,
            key="analyzer_pdf_files",
        )

        valid_pdfs = []
        oversized_pdfs = []
        for f in uploaded_pdfs or []:
            if f.size <= MAX_PDF_BYTES:
                valid_pdfs.append(f)
            else:
                oversized_pdfs.append(f.name)

        if oversized_pdfs:
            st.error(f"Exceeded {MAX_PDF_MB} MB limit: {', '.join(oversized_pdfs)}")

        if valid_pdfs:
            st.caption(
                "Ready PDFs: "
                + ", ".join(f"{f.name} ({f.size / (1024 * 1024):.1f} MB)" for f in valid_pdfs)
            )

        drill_style = st.radio(
            "How do you want to practice the fix-it test?",
            options=["Typed Answers", "Written on Paper"],
            horizontal=True,
            key="analyzer_drill_mode",
        )

        if st.button("Analyze PDF & Build Fix-It Test", type="primary", key="btn_analyze_test"):
            if not valid_pdfs:
                st.warning(f"Please upload at least one PDF file (up to {MAX_PDF_MB} MB).")
            else:
                with st.spinner("Reading PDFs, spotting weak spots, checking AI clues, and building fix-it test..."):
                    res = analyze_test_result_and_drill(
                        pdf_files=valid_pdfs,
                        language=selected_lang,
                        grade_band=grade_band,
                    )
                    show_api_banner(res)
                    st.session_state["analyzer_data"] = res
                    st.session_state.pop("fix_grading_data", None)
                    save_history_entry(
                        "Test Analyzer",
                        ", ".join(f.name for f in valid_pdfs),
                        f"Found {len(res.get('weak_spots', []))} weak spot(s)",
                    )

    if "analyzer_data" in st.session_state:
        a_data = st.session_state["analyzer_data"]
        st.divider()
        st.info(to_textbook_math(a_data.get("overall_summary", "")))

        st.markdown("#### Weak Spots & How to Learn Them")
        weak_spots = a_data.get("weak_spots", [])
        for w_idx, ws in enumerate(weak_spots):
            topic_str = to_textbook_math(ws.get("topic", "Topic"))
            m_type = to_textbook_math(ws.get("mistake_type", "Concept Gap"))
            with st.container(border=True):
                st.markdown(f"**{topic_str}** — `{m_type}`")
                st.write(f"**What went wrong:** {to_textbook_math(ws.get('issue', ''))}")
                st.write(f"**How to fix & learn:** {to_textbook_math(ws.get('how_to_fix', ''))}")
                if st.button(f"Teach Me: {topic_str}", key=f"teach_weak_{w_idx}"):
                    jump_to_concept_lesson(topic_str, selected_lang, grade_band)
                    st.rerun()

        ai_info = a_data.get("ai_check", {})
        if ai_info:
            with st.container(border=True):
                st.markdown("#### AI Answer Check")
                st.warning(f"**Signal:** {to_textbook_math(ai_info.get('likelihood_label', 'Needs Review'))}")
                for sig in ai_info.get("signals", []):
                    st.write(f"- {to_textbook_math(sig)}")
                if ai_info.get("note"):
                    st.caption(to_textbook_math(ai_info["note"]))

        fix_questions = a_data.get("fix_test", [])
        st.markdown(f"#### Fix-It Mini Test ({drill_style})")
        for idx, fq in enumerate(fix_questions):
            with st.container(border=True):
                st.markdown(f"**Q{idx + 1}.** {to_textbook_math(fq.get('question', ''))}")
                if fq.get("hint"):
                    with st.expander("Hint"):
                        st.write(to_textbook_math(fq["hint"]))
                if drill_style == "Typed Answers":
                    st.text_area("Type your fix-it answer:", height=80, key=f"fix_typed_{idx}")
                else:
                    st.caption("Write your answer on paper/notebook, then check the model answer below.")
                with st.expander("Model Answer"):
                    st.write(to_textbook_math(fq.get("model_answer", "")))

        if drill_style == "Typed Answers" and fix_questions:
            if st.button("Check My Fix-It Answers", type="primary", key="btn_grade_fix_it"):
                payload_items = [
                    {
                        "q_number": idx + 1,
                        "question": fq.get("question", ""),
                        "model_answer": fq.get("model_answer", ""),
                        "student_answer": st.session_state.get(f"fix_typed_{idx}", ""),
                    }
                    for idx, fq in enumerate(fix_questions)
                ]
                with st.spinner("Checking your fix-it answers..."):
                    g_res = grade_fix_it_answers(payload_items, selected_lang, grade_band)
                    show_api_banner(g_res)
                    st.session_state["fix_grading_data"] = g_res

        if "fix_grading_data" in st.session_state:
            g_data = st.session_state["fix_grading_data"]
            st.success(to_textbook_math(g_data.get("score_summary", "")))
            for r in g_data.get("results", []):
                st.write(
                    f"**Q{r.get('q_number', '')} — {to_textbook_math(r.get('verdict', ''))}:** {to_textbook_math(r.get('feedback', ''))}"
                )

        report_lines = [
            f"# Studo App Test Analyzer & Fix-It Report ({selected_lang})",
            to_textbook_math(a_data.get("overall_summary", "")),
            "",
            "## Weak Spots",
        ]
        for ws in weak_spots:
            report_lines.append(
                f"- {to_textbook_math(ws.get('topic', ''))} [{to_textbook_math(ws.get('mistake_type', ''))}]: "
                f"{to_textbook_math(ws.get('issue', ''))} -> {to_textbook_math(ws.get('how_to_fix', ''))}"
            )
        report_lines.append("")
        report_lines.append("## Fix-It Test")
        for idx, fq in enumerate(fix_questions):
            report_lines.append(f"Q{idx + 1}. {to_textbook_math(fq.get('question', ''))}")
            report_lines.append(f"Model Answer: {to_textbook_math(fq.get('model_answer', ''))}")
            report_lines.append("")

        st.download_button(
            label="Download Weak Spot & Fix-It Report",
            data="\n".join(report_lines),
            file_name="studo_test_analyzer_fix_it_report.txt",
            mime="text/plain",
        )

# -------------------------------------------------------------------------
# 10. HOMEWORK SOLVER (PDF UP TO 20 MB + PROMPT + EXPLANATIONS)
# -------------------------------------------------------------------------
elif mode == "Homework Solver":
    st.button("← Back to Home Hub", key="hw_back_home", on_click=open_pod, args=("Home",))
    render_language_writing_guide(selected_lang, "hw")

    with st.container(border=True):
        st.subheader("10. Homework Solver — Step-by-Step Walkthroughs")
        hw_subject = st.text_input(
            "Subject (optional)",
            placeholder="Example: Mathematics, Science, English, History...",
            key="hw_subject_input",
        )
        hw_pdfs = st.file_uploader(
            f"Upload homework PDF files (max {MAX_PDF_MB} MB per PDF)",
            type=["pdf"],
            accept_multiple_files=True,
            key="hw_pdf_files",
        )
        valid_hw_pdfs = []
        oversized_hw_pdfs = []
        for f in hw_pdfs or []:
            if f.size <= MAX_PDF_BYTES:
                valid_hw_pdfs.append(f)
            else:
                oversized_hw_pdfs.append(f.name)
        if oversized_hw_pdfs:
            st.error(f"Exceeded {MAX_PDF_MB} MB limit: {', '.join(oversized_hw_pdfs)}")

        hw_prompt = st.text_area(
            "Paste homework questions or notes (optional if you uploaded a PDF)",
            placeholder="Paste your homework questions here...",
            height=110,
            key="hw_text_input",
        )

        if st.button("Solve Homework", type="primary", key="btn_solve_hw"):
            if not hw_prompt.strip() and not valid_hw_pdfs:
                st.warning("Paste homework questions or upload a PDF (up to 20 MB) first.")
            else:
                with st.spinner("Solving homework with clear explanations..."):
                    hw_res = solve_homework_assignment(
                        homework_text=hw_prompt.strip(),
                        pdf_files=valid_hw_pdfs,
                        subject_hint=hw_subject.strip(),
                        language=selected_lang,
                        grade_band=grade_band,
                    )
                    show_api_banner(hw_res)
                    st.session_state["hw_data"] = hw_res
                    save_history_entry(
                        "Homework Solver",
                        to_textbook_math(hw_res.get("assignment_title", hw_subject or "Homework")),
                        f"{len(hw_res.get('solutions', []))} item(s) solved",
                    )

    if "hw_data" in st.session_state:
        hw_data = st.session_state["hw_data"]
        st.divider()
        st.markdown(f"### {to_textbook_math(hw_data.get('assignment_title', 'Homework Solutions'))}")
        st.info(to_textbook_math(hw_data.get("overview", "")))

        for sol in hw_data.get("solutions", []):
            with st.container(border=True):
                st.markdown(
                    f"#### Item {sol.get('item_number', '')}: {to_textbook_math(sol.get('prompt_summary', ''))}"
                )
                st.write(f"**Concept Explained:** {to_textbook_math(sol.get('concept_explained', ''))}")
                for s_i, stp in enumerate(sol.get("step_by_step_solution", []), start=1):
                    st.write(f"{s_i}. {to_textbook_math(stp)}")
                st.success(f"**Final Answer:** {to_textbook_math(sol.get('final_answer', ''))}")
                if sol.get("how_to_write_in_language"):
                    st.caption(f"How to write in {selected_lang}: {to_textbook_math(sol['how_to_write_in_language'])}")

        if hw_data.get("practice_check"):
            st.info(f"**Practice Check:** {to_textbook_math(hw_data['practice_check'])}")

# -------------------------------------------------------------------------
# 11. WRITING STUDIO (ESSAY, LETTERS, NOTICE, DIARY ENTRY, SPEECH & MORE)
# -------------------------------------------------------------------------
elif mode == "Writing Studio":
    st.button("← Back to Home Hub", key="writing_back_home", on_click=open_pod, args=("Home",))
    render_language_writing_guide(selected_lang, "writing")

    with st.container(border=True):
        st.subheader("11. Writing Studio — Essays, Letters, Notices, Diary & More")
        w_col1, w_col2, w_col3 = st.columns([2, 1.5, 1.5])
        with w_col1:
            writing_format = st.selectbox(
                "Choose writing format",
                options=WRITING_FORMATS,
                index=0,
                key="writing_format_select",
            )
        with w_col2:
            writing_tone = st.selectbox(
                "Tone",
                options=["Clear & Thoughtful", "Formal & Polite", "Warm & Personal", "Persuasive", "Reflective"],
                index=0,
                key="writing_tone_select",
            )
        with w_col3:
            target_words = st.slider(
                "Target length (words)",
                min_value=80,
                max_value=800,
                value=250,
                step=30,
                key="writing_words_slider",
            )

        writing_topic = st.text_input(
            "Topic, occasion, or prompt",
            placeholder="Example: Leave application to Principal, Science Club notice, A memorable day diary, Role of clean energy...",
            key="writing_topic_input",
        )
        extra_details = st.text_input(
            "Extra format details (optional: To/From, date, school/club name, venue, mood)",
            placeholder="Example: To The Principal, Green Valley School; Date: 05 Dec 2026; Club: Eco Club...",
            key="writing_extra_input",
        )
        source_draft = st.text_area(
            "Paste an existing draft to humanize (leave blank to write fresh)",
            placeholder="Paste your rough draft here if you want it humanized, formatted, and explained...",
            height=115,
            key="writing_draft_input",
        )

        if st.button("Generate & Humanize Piece", type="primary", key="btn_write_piece"):
            if not writing_topic.strip() and not source_draft.strip():
                st.warning("Enter a topic or paste a draft first.")
            else:
                with st.spinner(f"Crafting {writing_format} with explanations and writing guide..."):
                    w_res = write_and_humanize_piece(
                        writing_format=writing_format,
                        topic=writing_topic.strip() or writing_format,
                        source_draft=source_draft.strip(),
                        tone=writing_tone,
                        target_words=target_words,
                        extra_details=extra_details.strip(),
                        language=selected_lang,
                        grade_band=grade_band,
                    )
                    show_api_banner(w_res)
                    st.session_state["writing_data"] = w_res
                    st.session_state["writing_meta_format"] = writing_format
                    save_history_entry(
                        "Writing Studio",
                        to_textbook_math(w_res.get("piece_title", writing_topic)),
                        f"{writing_format} • {selected_lang}",
                    )

    if "writing_data" in st.session_state:
        wdata = st.session_state["writing_data"]
        wfmt = st.session_state.get("writing_meta_format", WRITING_FORMATS[0])
        st.divider()
        st.markdown(f"### {to_textbook_math(wdata.get('piece_title', wfmt))}")
        piece_body = to_textbook_math(wdata.get("formatted_piece", ""))

        with st.container(border=True):
            st.markdown(f"#### {wfmt} (Humanized)")
            st.markdown(piece_body.replace("\n", "  \n"))
            speak_button(piece_body, lang_code, "writing_audio")

        st.markdown("#### How Each Part Was Written (Explanations)")
        for sec in wdata.get("section_explanations", []):
            with st.container(border=True):
                st.markdown(f"**{to_textbook_math(sec.get('section', 'Section'))}**")
                st.write(f"- **Purpose:** {to_textbook_math(sec.get('purpose', ''))}")
                st.write(f"- **How written:** {to_textbook_math(sec.get('how_written', ''))}")

        st.markdown("#### How It Was Humanized")
        for chg in wdata.get("humanization_changes", []):
            st.write(f"- {to_textbook_math(chg)}")

        st.markdown(f"#### How to Write {wfmt} in {selected_lang}")
        for tip in wdata.get("how_to_write_in_language", []):
            st.write(f"- {to_textbook_math(tip)}")

        st.download_button(
            label="Download Formatted Piece & Notes",
            data=f"# {to_textbook_math(wdata.get('piece_title', wfmt))}\n\n{piece_body}\n",
            file_name="studo_writing_studio_output.txt",
            mime="text/plain",
        )

# -------------------------------------------------------------------------
# 12. INTERACTIVE LANGUAGE LEARNER (SEARCHABLE WORLD LANGUAGES, LEVELS & MIC)
# -------------------------------------------------------------------------
elif mode == "Language Learner":
    st.button("← Back to Home Hub", key="lang_back_home", on_click=open_pod, args=("Home",))
    render_language_writing_guide(selected_lang, "lang_learn")

    with st.container(border=True):
        st.subheader("12. Interactive Language Learner & Repeat Mic")
        st.caption(
            "Search from 100+ world and country languages (including French, Telugu, Spanish, Advanced English, Mandarin Chinese, Japanese, and more), pick your level, listen, and repeat aloud using your mic."
        )

        lang_search = st.text_input(
            "Search language name",
            placeholder="Type e.g. French, Telugu, Spanish, Advanced English, Japanese, Chinese, Arabic, Swahili...",
            key="lang_search_bar",
        )

        q_low = lang_search.strip().lower()
        filtered_langs = [l for l in LEARNABLE_LANGUAGES if q_low in l.lower()] if q_low else LEARNABLE_LANGUAGES
        if not filtered_langs:
            filtered_langs = LEARNABLE_LANGUAGES

        lc1, lc2, lc3 = st.columns([2, 1.5, 2.5])
        with lc1:
            chosen_target_lang = st.selectbox(
                f"Select language to learn ({len(filtered_langs)} matches)",
                options=filtered_langs,
                index=0,
                key="learn_target_lang_select",
            )
        with lc2:
            chosen_level = st.selectbox(
                "Level",
                options=LANGUAGE_LEVELS,
                index=0,
                key="learn_level_select",
            )
        with lc3:
            learn_topic = st.text_input(
                "Topic or situation (optional)",
                placeholder="Example: Greetings, Ordering food, Travel, Job interview, Idioms...",
                key="learn_topic_input",
            )

        if st.button("Start Interactive Language Lesson", type="primary", key="btn_start_lang_lesson"):
            with st.spinner(f"Building {chosen_level} {chosen_target_lang} lesson..."):
                ll_res = generate_interactive_language_lesson(
                    target_language=chosen_target_lang,
                    level=chosen_level,
                    focus_topic=learn_topic.strip(),
                    explanation_language=selected_lang,
                    grade_band=grade_band,
                )
                show_api_banner(ll_res)
                st.session_state["lang_lesson_data"] = ll_res
                st.session_state["lang_lesson_meta"] = {
                    "target_lang": chosen_target_lang,
                    "level": chosen_level,
                }
                save_history_entry(
                    "Language Learner",
                    f"{chosen_target_lang} ({chosen_level})",
                    learn_topic.strip() or "Interactive Practice",
                )

    if "lang_lesson_data" in st.session_state:
        ldata = st.session_state["lang_lesson_data"]
        meta = st.session_state.get("lang_lesson_meta", {})
        t_lang = meta.get("target_lang", "French")
        t_level = meta.get("level", "Beginner")
        speech_tag = LEARN_LANG_SPEECH_CODES.get(t_lang, "en-US")

        st.divider()
        st.markdown(f"### {to_textbook_math(ldata.get('lesson_title', f'{t_lang} ({t_level})'))}")
        st.info(to_textbook_math(ldata.get("level_overview", "")))

        st.markdown("#### Sentences & Phrases — Listen, Write & Repeat with Mic")
        for idx, ph in enumerate(ldata.get("key_phrases", [])):
            sentence = to_textbook_math(ph.get("target_sentence", ""))
            with st.container(border=True):
                st.markdown(f"#### {idx + 1}. {sentence}")
                speak_button(sentence, speech_tag, f"ll_say_{idx}", label=f"Listen ({t_lang})")
                if ph.get("pronunciation_guide"):
                    st.write(f"**Pronunciation:** {to_textbook_math(ph['pronunciation_guide'])}")
                if ph.get("meaning_in_explanation_lang"):
                    st.write(f"**Meaning ({selected_lang}):** {to_textbook_math(ph['meaning_in_explanation_lang'])}")
                if ph.get("grammar_and_usage_note"):
                    st.write(f"**Grammar & Usage:** {to_textbook_math(ph['grammar_and_usage_note'])}")
                if ph.get("how_to_write_tip"):
                    st.caption(f"**How to write in {t_lang}:** {to_textbook_math(ph['how_to_write_tip'])}")
                repeat_mic_widget(sentence, speech_tag, f"repeat_{idx}")

        dialogue = ldata.get("mini_dialogue", [])
        if dialogue:
            st.markdown("#### Mini Conversation Practice")
            for d_i, turn in enumerate(dialogue):
                line = to_textbook_math(turn.get("line_target_lang", ""))
                with st.container(border=True):
                    st.markdown(f"**{to_textbook_math(turn.get('speaker', 'Speaker'))}:** {line}")
                    if turn.get("meaning_note"):
                        st.caption(to_textbook_math(turn["meaning_note"]))
                    speak_button(line, speech_tag, f"dlg_{d_i}", label="Say Line")

        if ldata.get("repeat_challenge_prompt"):
            st.success(f"**Speaking Challenge:** {to_textbook_math(ldata['repeat_challenge_prompt'])}")

# -------------------------------------------------------------------------
# 13. OUTSIDE BOX THINKERS (CONFUSING QUESTIONS, PARADOXES & INTERACTIVE CHAT)
# -------------------------------------------------------------------------
elif mode == "Outside Box Thinkers":
    st.button("← Back to Home Hub", key="obox_back_home", on_click=open_pod, args=("Home",))
    render_language_writing_guide(selected_lang, "obox")

    with st.container(border=True):
        st.subheader("13. Outside Box Thinkers — Weird Questions & Live Chat")
        st.caption(
            "Ask confusing 'what-if' questions, paradoxes, or tricky ideas—and chat back and forth as we untangle them or throw new brain-twisters at each other."
        )

        hdr_col1, hdr_col2 = st.columns([3, 1])
        with hdr_col1:
            st.write("Pick a starter prompt or type your own confusing question in the chat box below:")
        with hdr_col2:
            if st.button("Clear Chat", key="btn_clear_obox", use_container_width=True):
                st.session_state["outside_box_chat"] = []
                st.rerun()

        s_cols = st.columns(2)
        for s_idx, starter in enumerate(OUTSIDE_BOX_STARTERS):
            with s_cols[s_idx % 2]:
                if st.button(starter, key=f"obox_starter_{s_idx}", use_container_width=True):
                    send_outside_box_turn(starter, selected_lang, grade_band)
                    st.rerun()

    if "outside_box_chat" not in st.session_state:
        st.session_state["outside_box_chat"] = [
            {
                "role": "assistant",
                "content": (
                    "Welcome to Outside Box Thinkers! Hit me with a confusing question, a weird 'what-if', "
                    "or ask me to give you a mind-bending riddle—and chat with me as we figure it out."
                ),
                "twist_clue": "The best outside-the-box answers often start by questioning a rule everyone takes for granted.",
                "next_challenge": "If a train is moving at the speed of light and you turn on a flashlight inside it, what happens to the beam?",
            }
        ]

    for turn in st.session_state["outside_box_chat"]:
        role = turn.get("role", "user")
        with st.chat_message(role):
            st.markdown(turn.get("content", ""))
            if role == "assistant":
                if turn.get("twist_clue"):
                    st.caption(f"**Twist Clue:** {turn['twist_clue']}")
                if turn.get("next_challenge"):
                    st.info(f"**Next Brain-Twister:** {turn['next_challenge']}")
                speak_button(turn.get("content", ""), lang_code, f"obox_say_{id(turn)}")

    typed_prompt = st.chat_input("Ask a confusing question, answer a twist, or chat with me...")
    if typed_prompt:
        send_outside_box_turn(typed_prompt, selected_lang, grade_band)
        st.rerun()