import os
import html
import streamlit as st

from config import settings
from modules.audio_processor import save_uploaded_file
from modules.speech_to_text import transcribe
from modules.minutes_generator import generate_minutes, save_txt

# ---------- تنظیمات صفحه ----------
st.set_page_config(page_title="دستیار صورت‌جلسه", page_icon="📝")

# راست‌چین کردن صفحه برای فارسی
st.markdown(
    "<style>.stApp { direction: rtl; text-align: right; }</style>",
    unsafe_allow_html=True,
)


def clear_result():
    """وقتی فایل یا زبان عوض شد، نتیجه قبلی پاک شود."""
    st.session_state.pop("result", None)


def language_name(code: str) -> str:
    """کد زبان (مثلاً fa) را به اسم آن در منو (مثلاً فارسی) تبدیل می‌کند."""
    for name, value in settings.LANGUAGES.items():
        if value == code:
            return name
    return code


def show_text(text: str, language: str):
    """متن را با جهت درست (راست‌به‌چپ یا چپ‌به‌راست) نمایش می‌دهد."""
    is_rtl = language in settings.RTL_LANGUAGES
    direction = "rtl" if is_rtl else "ltr"
    align = "right" if is_rtl else "left"
    safe_text = html.escape(text).replace("\n", "<br>")
    st.markdown(
        f'<div dir="{direction}" style="text-align:{align}; line-height:1.9">{safe_text}</div>',
        unsafe_allow_html=True,
    )


st.title("📝 دستیار هوشمند جلسات")
st.write("فایل صوتی جلسه را بارگذاری کنید تا متن و صورت‌جلسه آن به‌صورت خودکار ساخته شود.")

# ---------- انتخاب زبان ----------
language_label = st.selectbox(
    "زبان جلسه",
    options=list(settings.LANGUAGES.keys()),
    on_change=clear_result,
)
language = settings.LANGUAGES[language_label]

# ---------- بارگذاری فایل ----------
uploaded = st.file_uploader(
    "فایل صوتی جلسه (MP3، WAV یا M4A)",
    type=settings.ALLOWED_FORMATS,
    max_upload_size=1000,  # حداکثر حجم فایل: ۱۰۰۰ مگابایت
    on_change=clear_result,
)

if uploaded is not None:
    st.audio(uploaded)

    if st.button("🚀 ساخت صورت‌جلسه", type="primary", width="stretch"):
        # شناسه این فایل و زبان؛ برای اینکه متن Whisper دوباره ساخته نشود
        cache_key = f"{uploaded.name}|{uploaded.size}|{language}"
        cached = st.session_state.get("transcript_cache")

        progress = st.progress(0.0, text="در حال آماده‌سازی...")
        try:
            if cached and cached["key"] == cache_key:
                # متن این فایل قبلاً ساخته شده؛ مستقیم سراغ صورت‌جلسه می‌رویم
                transcript = cached["transcript"]
                detected_language = cached["language"]
            else:
                # ۱. ذخیره فایل صوتی
                audio_path = save_uploaded_file(uploaded.getvalue(), uploaded.name)

                # ۲. تبدیل صدا به متن
                progress.progress(0.0, text="مرحله ۱ از ۲: تبدیل صدا به متن...")
                transcript, detected_language = transcribe(
                    audio_path,
                    language=language,
                    on_progress=lambda p: progress.progress(
                        p, text=f"مرحله ۱ از ۲: تبدیل صدا به متن... {p:.0%}"
                    ),
                )

                # متن را نگه می‌داریم تا اگر مرحله بعد خطا داد، از دست نرود
                st.session_state["transcript_cache"] = {
                    "key": cache_key,
                    "transcript": transcript,
                    "language": detected_language,
                }

            # ۳. ساخت صورت‌جلسه
            progress.progress(1.0, text="مرحله ۲ از ۲: ساخت صورت‌جلسه با هوش مصنوعی...")
            minutes, model_used = generate_minutes(transcript, detected_language)

            # ۴. ذخیره فایل TXT
            txt_path = save_txt(minutes, transcript, detected_language)

            st.session_state["result"] = {
                "minutes": minutes,
                "transcript": transcript,
                "txt_path": txt_path,
                "language": detected_language,
                "model": model_used,
            }
        except Exception as e:
            st.error(f"خطا: {e}")
            saved = st.session_state.get("transcript_cache")
            if saved and saved["key"] == cache_key:
                st.info(
                    "💡 متن جلسه ذخیره شده است. چند دقیقه بعد دوباره دکمه "
                    "«ساخت صورت‌جلسه» را بزنید؛ این بار فقط مرحله هوش مصنوعی تکرار می‌شود."
                )
        finally:
            progress.empty()

# ---------- نمایش نتیجه ----------
result = st.session_state.get("result")
if result:
    st.success("✅ صورت‌جلسه آماده است.")
    st.caption(
        f"زبان جلسه: {language_name(result['language'])}  |  "
        f"ساخته‌شده با: {result['model']}"
    )

    with open(result["txt_path"], "rb") as f:
        st.download_button(
            "⬇️ دانلود فایل TXT",
            data=f.read(),
            file_name=os.path.basename(result["txt_path"]),
            mime="text/plain",
            width="stretch",
        )

    tab_minutes, tab_transcript = st.tabs(["📋 صورت‌جلسه", "📝 متن کامل جلسه"])
    with tab_minutes:
        show_text(result["minutes"], result["language"])
    with tab_transcript:
        show_text(result["transcript"], result["language"])