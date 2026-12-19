# transcribers.py: «مترجم» صدا به متن؛ یک قرارداد + یک مترجم جعلی برای تست
import os         # ساختن مسیر فایل موقت
import tempfile   # فایل/پوشه‌ی موقت
import time   # برای اندازه‌گیری زمان پردازش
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

class WhisperTranscriber:
    """مدل واقعی Whisper با کتابخانه‌ی اصلی openai-whisper (باید نصب شود؛ روی Colab)."""
    def __init__(self, model_name: str = "small", device: str | None = None):
        import torch
        import whisper

        self.whisper = whisper
        self.model_name = model_name
        # دستگاه: اگر ندادند، خودکار GPU یا CPU
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        # ساختن مدل؛ بار اول دانلود می‌شود و بعد در حافظه می‌ماند
        self.model = whisper.load_model(model_name, device=self.device)


    def transcribe(self, audio: BinaryIO, options: TranscribeOptions) -> TranscriptionResult:
        started = time.perf_counter()  # ساعت شروع برای اندازه‌گیری زمان پردازش
        
        # whisper.load_audio فقط «مسیر فایل» می‌گیرد (و با ffmpeg می‌خواند)؛ پس بایت‌ها را در فایل موقت می‌گذاریم
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "upload")
            with open(path, "wb") as f:
                f.write(audio.read())
            samples = self.whisper.load_audio(path) # آرایه‌ی نمونه‌های صدا، ۱۶ کیلوهرتز و مونو
            # پوشه‌ی موقت همین‌جا پاک شد

        duration = len(samples) / self.whisper.audio.SAMPLE_RATE  # طول = تعداد نمونه ÷ نرخ نمونه‌برداری

        if options.language is None:
            # زبان را خودمان تشخیص می‌دهیم تا احتمالش را هم داشته باشیم
            mel = self.whisper.log_mel_spectrogram(
            self.whisper.pad_or_trim(samples), n_mels=self.model.dims.n_mels
            ).to(self.model.device)   
            _, probs = self.model.detect_language(mel)  # دیکشنری زبان ⟵ احتمال
            language = max(probs, key=probs.get)        # محتمل‌ترین زبان
            language_probability = probs[language]
        else:
            language = options.language  # کاربر گفته؛ پس مطمئنیم
            language_probability = 1.0
 
        # transcribe یک دیکشنری برمی‌گرداند: text، language و segments؛ fp16 فقط روی GPU
        result = self.model.transcribe(
            samples,
            language=language,
            task=options.task,
            beam_size=options.beam_size,
            fp16=(self.device == "cuda"),
        )
        # هر تکه یک دیکشنری با start، end و text است
        segments = [
            Segment(start=s["start"], end=s["end"], text=s["text"].strip())
            for s in result["segments"]
        ]
        return TranscriptionResult(
            text=result["text"].strip(),  # متن کامل
            language=language,
            language_probability=language_probability,
            duration=duration,
            segments=segments,
            processing_seconds=round(time.perf_counter() - started, 3),  # زمان پردازش (۳ رقم اعشار)
        )