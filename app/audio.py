# audio.py: نگهبان فایل صوتی؛ قبل از رسیدن به مدل چک می‌کند
import io                       # فایل در حافظه (BytesIO)
import wave                     # خواندن WAV (جزو پایتون است)
from pathlib import PurePath    # کار با اسم فایل (گرفتن پسوند)

ALLOWED_EXTENSIONS = {".wav", ".mp3", ".flac", ".m4a", ".ogg"}  # پسوندهای مجاز
MAX_BYTES = 25 * 1024 * 1024  # حداکثر حجم: ۲۵ مگابایت (۱ مگابایت = ۱۰۲۴ × ۱۰۲۴ بایت)


class AudioRejected(Exception):
    """فایل صوتی پذیرفته نشد. status_code همان کد HTTP مناسب است."""

    def __init__(self, status_code: int, message: str):
        super().__init__(message)       # پیام را به خطای معمولی پایتون بده
        self.status_code = status_code  # کد (۴۰۰، ۴۱۳، ۴۱۵) را نگه دار تا API بتواند بخواند
        self.message = message


def check_upload(filename: str | None, size: int) -> None:
    """قبل از رسیدن به مدل، فایل را بررسی می‌کند. مشکلی بود AudioRejected می‌دهد."""
    # ۱) خالی؟
    if size == 0:
        raise AudioRejected(400, "The uploaded file is empty")
    # ۲) خیلی بزرگ؟ (// = تقسیم صحیح، فقط برای نمایش مگابایت در پیام)
    if size > MAX_BYTES:
        raise AudioRejected(413, f"File is too large (max {MAX_BYTES // (1024 * 1024)} MB)")
    # ۳) پسوند مجاز؟ اگر اسم فایل None بود رشته‌ی خالی؛ .lower() تا .WAV هم قبول شود
    extension = PurePath(filename or "").suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        allowed = ", ".join(sorted(ALLOWED_EXTENSIONS))  # sorted برای پیام مرتب و خوانا
        raise AudioRejected(415, f"Unsupported file type '{extension}'. Allowed: {allowed}")


def wav_duration(data: bytes) -> float | None:
    """طول یک فایل WAV (ثانیه). اگر WAV معتبر نبود None."""
    try:
        with wave.open(io.BytesIO(data)) as f:
            # طول = تعداد فریم‌ها ÷ نرخ نمونه‌برداری (مثال: ۴۰۰۰۰ ÷ ۱۶۰۰۰ = ۲٫۵ ثانیه)
            return f.getnframes() / f.getframerate()
    except (wave.Error, EOFError):
        return None  # WAV معتبر نبود