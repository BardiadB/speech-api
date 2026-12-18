# تست‌های audio.py
import pytest

from app.audio import MAX_BYTES, AudioRejected, check_upload, wav_duration
from tests.helpers import make_wav


def test_valid_upload_passes():
    # فایل درست خطا نمی‌دهد؛ اگر بدهد تست خودکار قرمز می‌شود (assert لازم نیست)
    check_upload("speech.WAV", 1000)  # حروف بزرگ هم قبول است


# هر ردیف یک سناریو: (اسم فایل، حجم، کد مورد انتظار)
@pytest.mark.parametrize(
    "filename, size, code",
    [
        ("a.wav", 0, 400),              # خالی
        ("a.wav", MAX_BYTES + 1, 413),  # یک بایت بیشتر از حد (مرز)
        ("a.txt", 10, 415),             # پسوند نامجاز
        (None, 10, 415),                # اصلاً اسم ندارد
        ("noextension", 10, 415),       # بدون پسوند
    ],
)
def test_rejections(filename, size, code):
    with pytest.raises(AudioRejected) as error:  # خطا را نگه می‌داریم تا کدش را ببینیم
        check_upload(filename, size)
    assert error.value.status_code == code       # کد خطا همان است که انتظار داشتیم


def test_wav_duration():
    # WAV ساخته‌شده با طول ۲٫۵ ثانیه باید دقیقاً ۲٫۵ گزارش شود
    assert wav_duration(make_wav(2.5)) == 2.5


def test_wav_duration_of_garbage_is_none():
    # فایلی که WAV نیست ⟵ None
    assert wav_duration(b"not audio at all") is None