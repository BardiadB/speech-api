# metrics.py: معیار WER برای سنجش کیفیت تشخیص گفتار
import re


def normalize_en(text: str) -> str:
    """قبل از WER: حروف کوچک، حذف علامت‌ها (به‌جز apostrophe)، یک فاصله."""
    text = text.lower()                          # همه‌چیز حروف کوچک
    text = re.sub(r"[^a-z0-9' ]+", " ", text)    # جز حرف، رقم، آپوستروف و فاصله همه حذف
    return re.sub(r"\s+", " ", text).strip()     # چند فاصله ⟵ یکی؛ دو سر را ببر


def wer(reference: str, hypothesis: str) -> float:
    """Word Error Rate = (S + D + I) / N با فاصله‌ی ویرایش روی کلمه‌ها."""
    ref, hyp = reference.split(), hypothesis.split()  # مرجع (درست) و فرضیه (خروجی مدل) به کلمه
    # d[i][j] = کمترین ویرایش برای تبدیل i کلمه‌ی اول مرجع به j کلمه‌ی اول فرضیه
    d = [[0] * (len(hyp) + 1) for _ in range(len(ref) + 1)]
    for i in range(len(ref) + 1):
        d[i][0] = i  # تبدیل i کلمه به «هیچ»: i حذف
    for j in range(len(hyp) + 1):
        d[0][j] = j  # ساختن j کلمه از «هیچ»: j اضافه
    for i in range(1, len(ref) + 1):
        for j in range(1, len(hyp) + 1):
            cost = 0 if ref[i - 1] == hyp[j - 1] else 1  # کلمه‌ها یکی؟ هزینه ۰، وگرنه جایگزینی ۱
            # کمینه‌ی سه حالت: حذف، اضافه، تطابق/جایگزینی
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + cost)
    return d[len(ref)][len(hyp)] / len(ref)  # کل ویرایش‌ها ÷ تعداد کلمه‌های مرجع


def corpus_wer(pairs: list[tuple[str, str]]) -> float:
    """WER کل مجموعه: مجموع خطاها ÷ مجموع کلمه‌های مرجع (نه میانگین WER هر جمله)."""
    errors = total = 0
    for reference, hypothesis in pairs:
        ref = normalize_en(reference)   # هر دو طرف نرمال شوند
        hyp = normalize_en(hypothesis)
        n = len(ref.split())            # کلمه‌های مرجع این جمله
        errors += wer(ref, hyp) * n     # نرخ × تعداد = تعداد خطا
        total += n
    return errors / total