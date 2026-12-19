import os
from dotenv import load_dotenv

# پوشه اصلی پروژه (تا برنامه از هر جا اجرا شد، مسیرها درست باشن)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(BASE_DIR, ".env"))

# ---------- مسیرها ----------
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

# ---------- فایل صوتی ----------
ALLOWED_FORMATS = ["mp3", "wav", "m4a"]

# ---------- زبان‌ها ----------
# زبان‌هایی که در منوی صفحه نمایش داده می‌شوند (اولی پیش‌فرض است)
# None یعنی Whisper خودش زبان را تشخیص بدهد
LANGUAGES = {
    "تشخیص خودکار": None,
    "فارسی": "fa",
    "English": "en",
    "العربية": "ar",
    "Türkçe": "tr",
    "Deutsch": "de",
    "Français": "fr",
}

# زبان‌های راست‌به‌چپ (برای نمایش درست در صفحه)
RTL_LANGUAGES = {"fa", "ar", "he", "ur"}

# ---------- Whisper (تبدیل صدا به متن) ----------
WHISPER_MODEL = "large-v3-turbo"   # برای دقت بیشتر: "large-v3"
WHISPER_DEVICE = "cpu"             # بعداً با کارت گرافیک: "cuda"
WHISPER_COMPUTE_TYPE = "int8"

# کلمات راهنما، فقط برای جلسات فارسی
HOTWORDS_FA = (
    "جلسه، تصمیم، مسئول، پیگیری، گزارش، بودجه، درصد، "
    "فروردین، اردیبهشت، خرداد، تیر، مرداد، شهریور، مهر، آبان، آذر، دی، بهمن، اسفند، "
    "شنبه، یکشنبه، دوشنبه، سه‌شنبه، چهارشنبه، پنجشنبه، جمعه"
)

# ---------- هوش مصنوعی (ساخت صورت‌جلسه) ----------
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# ترتیب استفاده از مدل‌ها: اولی مدل اصلی است.
# اگر جواب نداد، به ترتیب سراغ بعدی‌ها می‌رود.
# برای عوض کردن اولویت، فقط ترتیب خط‌ها را جابه‌جا کن.
AI_MODELS = [
    ("openai", "gpt-6.2-sol"),        # ChatGPT
    ("gemini", "gemini-3.8-flash"),   # Gemini
    ("gemini", "gemini-3.6-flash"),   # Gemini (جایگزین)
    ("gemini", "gemini-3.5-flash-lite"),  # Gemini سبک (جایگزین آخر)
]