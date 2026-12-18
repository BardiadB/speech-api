# تست‌های schemas.py: هر تست یک چیز را چک می‌کند
import pytest
from pydantic import ValidationError

from app.schemas import Segment, TranscribeOptions, TranscriptionResult


def test_options_defaults():
    # اگر هیچ گزینه‌ای ندهیم، پیش‌فرض‌ها درست باشند
    o = TranscribeOptions()
    assert (o.language, o.task, o.beam_size) == (None, "transcribe", 5)


# parametrize: همین تست را برای هر مقدارِ لیست جدا اجرا می‌کند (اینجا ۴ بار)
@pytest.mark.parametrize("bad", ["english", "E1", "EN", "e"])
def test_language_must_be_two_lowercase_letters(bad):
    # pytest.raises: انتظار داریم اینجا خطا بیاید؛ نیامد = تست قرمز
    with pytest.raises(ValidationError):
        TranscribeOptions(language=bad)


def test_task_must_be_known():
    # "sing" جزو مقدارهای مجاز نیست
    with pytest.raises(ValidationError):
        TranscribeOptions(task="sing")


@pytest.mark.parametrize("beam", [0, 11])  # دو مقدار کنار مرز: کمتر از حداقل و بیشتر از حداکثر
def test_beam_size_range(beam):
    with pytest.raises(ValidationError):
        TranscribeOptions(beam_size=beam)


def test_segment_end_before_start_rejected():
    # شروع ۲ و پایان ۱ باید رد شود (قانون چندفیلدی)
    with pytest.raises(ValidationError):
        Segment(start=2.0, end=1.0, text="x")


def test_segment_numbers_are_coerced_from_strings():
    # متن "0.5" باید به عدد ۰٫۵ تبدیل شود (coercion)؛ اینجا موفقیت انتظار داریم، پس assert
    s = Segment(start="0.5", end="1.5", text="hi")
    assert (s.start, s.end) == (0.5, 1.5)


def test_result_probability_range():
    # احتمال ۱٫۵ غیرممکن است (باید بین ۰ و ۱ باشد)
    with pytest.raises(ValidationError):
        TranscriptionResult(text="a", language="en", language_probability=1.5,
                            duration=1, segments=[], processing_seconds=0)