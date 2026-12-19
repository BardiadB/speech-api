# تست‌های metrics.py
import pytest

from app.metrics import corpus_wer, normalize_en, wer


def test_normalize_en():
    # حروف بزرگ، ویرگول و نقطه حذف می‌شوند ولی آپوستروف می‌ماند
    assert normalize_en("Hello,  WORLD! It's fine.") == "hello world it's fine"


def test_wer_hand_examples():
    ref = "the cat sat on the mat"  # ۶ کلمه
    assert wer(ref, ref) == 0.0                                 # بی‌خطا
    assert wer(ref, "the cat sat on mat") == pytest.approx(1 / 6)  # یک حذف
    assert wer(ref, "the cat sit on mat") == pytest.approx(2 / 6)  # یک حذف + یک جایگزینی


def test_wer_can_exceed_one():
    # مرجع ۱ کلمه و ۳ کلمه‌ی اضافه ⟵ ۳ خطا ÷ ۱ = ۳
    assert wer("hi", "hi there my friend") == 3.0


def test_corpus_wer_weights_by_length():
    # جمله‌ی ۲ کلمه‌ای با ۱ خطا + جمله‌ی ۸ کلمه‌ای بی‌خطا ⟵ ۱ ÷ ۱۰ = ۰٫۱ (نه میانگین ۰٫۲۵)
    pairs = [("YES SIR", "yes"), ("ONE TWO THREE FOUR FIVE SIX SEVEN EIGHT",
                                  "one two three four five six seven eight")]
    assert corpus_wer(pairs) == pytest.approx(0.1)