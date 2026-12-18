# transcribers.py: «مترجم» صدا به متن؛ یک قرارداد + یک مترجم جعلی برای تست
from typing import BinaryIO, Protocol  # BinaryIO = شیء شبیه فایل | Protocol = ساخت قرارداد

from app.audio import wav_duration
from app.schemas import Segment, TranscribeOptions, TranscriptionResult


class Transcriber(Protocol):
    """قرارداد: هر مترجم باید این‌ها را داشته باشد."""

    model_name: str  # اسم مدل
    device: str      # cpu یا cuda

    # ... یعنی بدنه ندارد؛ فقط می‌گوید تابع چه می‌گیرد و چه برمی‌گرداند
    def transcribe(self, audio: BinaryIO, options: TranscribeOptions) -> TranscriptionResult: ...


class FakeTranscriber:
    """جایگزین تست: بدون مدل، یک متن ثابت برمی‌گرداند."""

    model_name = "fake"  # مشخصات ثابت
    device = "cpu"

    def __init__(self, text: str = "hello world"):
        self.text = text  # متنی که همیشه برمی‌گرداند

    def transcribe(self, audio: BinaryIO, options: TranscribeOptions) -> TranscriptionResult:
        # طول صدا: اگر WAV بود همان، وگرنه ۱ ثانیه
        duration = wav_duration(audio.read()) or 1.0
        # یک نتیجه‌ی معتبر می‌سازیم (اگر غلط باشد Pydantic همین‌جا خطا می‌دهد)
        return TranscriptionResult(
            text=self.text,
            language=options.language or "en",  # زبان داده‌شده، وگرنه en
            language_probability=1.0,
            duration=duration,
            segments=[Segment(start=0.0, end=duration, text=self.text)],  # یک تکه از ابتدا تا انتها
            processing_seconds=0.0,
        )