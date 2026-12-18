# helpers.py: ابزار کمکی تست‌ها (اسمش test_ ندارد، پس خودش اجرا نمی‌شود)
import io
import struct
import wave


def make_wav(seconds: float = 1.0, rate: int = 16000) -> bytes:
    """یک فایل WAV سکوت می‌سازد (۱۶ کیلوهرتز، مونو، ۱۶ بیت)."""
    frames = int(seconds * rate)  # تعداد فریم = ثانیه × نرخ (۲٫۵ × ۱۶۰۰۰ = ۴۰۰۰۰)
    buffer = io.BytesIO()         # «فایل در حافظه»؛ چیزی روی دیسک نمی‌نویسد
    with wave.open(buffer, "wb") as f:
        f.setnchannels(1)         # یک کانال (مونو)
        f.setsampwidth(2)         # هر نمونه ۲ بایت (۱۶ بیت)
        f.setframerate(rate)      # نرخ نمونه‌برداری
        # یک نمونه‌ی صفر (سکوت) را به تعداد فریم‌ها تکرار می‌کنیم
        f.writeframes(struct.pack("<h", 0) * frames)
    return buffer.getvalue()      # بایت‌های کامل فایل WAV