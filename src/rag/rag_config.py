"""Configuration for the Qur'an and hadith retrieval system."""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(BASE_DIR))
DATA_DIR = os.path.join(ROOT, "indexes", "rag")
WEB_DIR = os.path.join(ROOT, "web")

QURAN_CSV = os.path.join(ROOT, "data", "Quran_DB.csv")
HADITH_CSV = os.path.join(ROOT, "data", "hadith", "hadith_DB.csv")
TRANSLATIONS_DIR = os.path.join(ROOT, "data", "translations")
AUDIO_AR = os.path.join(ROOT, "assets", "audio", "Al-Husary_Murattal_128kbps")
AUDIO_EN = os.path.join(ROOT, "assets", "audio", "tts_en", "saheeh")

QURAN_VEC = os.path.join(DATA_DIR, "quran.tfidf.joblib")
QURAN_MAT = os.path.join(DATA_DIR, "quran.matrix.joblib")
QURAN_META = os.path.join(DATA_DIR, "quran_meta.jsonl")
HADITH_VEC = os.path.join(DATA_DIR, "hadith.tfidf.joblib")
HADITH_MAT = os.path.join(DATA_DIR, "hadith.matrix.joblib")
HADITH_META = os.path.join(DATA_DIR, "hadith_meta.jsonl")

TOP_K = int(os.getenv("RAG_TOP_K", "8"))

# Lexical retrieval struggles when the only content word is a name, as in
# "who is Allah" or "what is God": every verse mentions Him, so term frequency
# says nothing. These topic hints say which section of the corpus a question of
# that shape belongs to. They only reorder candidates, they never add text.
QUERY_TOPICS = {
    "allah": ["monotheism"],
    "god": ["monotheism"],
    "tawhid": ["monotheism"],
    "shirk": ["monotheism", "paganism"],
    "idols": ["paganism"],
    "angels": ["angels"],
    "jinn": ["jinn", "unseen"],
    "paradise": ["paradise", "hereafter"],
    "hell": ["hell", "hereafter"],
    "judgement": ["hereafter", "resurrection"],
    "prophets": ["prophethood", "prophets"],
    "prayer": ["prayer", "worship"],
    "fasting": ["fasting", "ramadan"],
    "charity": ["charity", "zakat"],
    "marriage": ["marriage", "women"],
    "inheritance": ["inheritance"],
    "patience": ["patience", "trials"],
    "mercy": ["mercy", "forgiveness"],
    "repentance": ["repentance"],
}
MAX_HADITH_ROWS = int(os.getenv("RAG_MAX_HADITH_ROWS", "0"))  # 0 means all

HOST = os.getenv("RAG_HOST", "127.0.0.1")
PORT = int(os.getenv("RAG_PORT", "8000"))

# Hadith collections whose grading is sound enough to quote as authoritative.
TRUSTED_COLLECTIONS = [
    "Sahih al-Bukhari",
    "Sahih Muslim",
    "Sunan Abi Dawud",
    "Jami' al-Tirmidhi",
    "Sunan al-Nasa'i",
    "Sunan Ibn Majah",
    "Muwatta Malik",
    "Musnad Ahmad ibn Hanbal",
]


def ensure_dirs():
    os.makedirs(DATA_DIR, exist_ok=True)
