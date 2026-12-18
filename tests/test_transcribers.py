# تست‌های مترجم جعلی
import io

from app.schemas import TranscribeOptions
from app.transcribers import FakeTranscriber
from tests.helpers import make_wav


def test_fake_transcriber_returns_valid_result():
    # WAV دو ثانیه‌ای را مثل یک فایل به Fake می‌دهیم
    result = FakeTranscriber("good morning").transcribe(
        io.BytesIO(make_wav(2.0)), TranscribeOptions(language="en")
    )
    assert result.text == "good morning"   # متن همان است که دادیم
    assert result.duration == 2.0           # طول از WAV خوانده شد
    assert result.segments[0].end == 2.0    # تکه تا آخر صدا
    assert result.language == "en"          # زبان از گزینه‌ها آمد


def test_fake_transcriber_handles_non_wav():
    # فایل WAV نیست ⟵ طول به ۱ ثانیه برمی‌گردد
    result = FakeTranscriber().transcribe(io.BytesIO(b"mp3-bytes"), TranscribeOptions())
    assert result.duration == 1.0