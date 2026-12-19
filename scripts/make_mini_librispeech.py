# make_mini_librispeech.py: یک پوشه‌ی کوچک شبیه LibriSpeech (۲ فایل جعلی) برای امتحان بدون دانلود
from pathlib import Path

chapter = Path("data/LibriSpeech/test-clean/84/121123")
chapter.mkdir(parents=True, exist_ok=True)  # پوشه‌ها را بساز (اگر بود خطا نده)
(chapter / "84-121123.trans.txt").write_text(
    "84-121123-0000 GO DO YOU HEAR\n84-121123-0001 BUT IN LESS THAN\n", encoding="utf-8"
)
for name in ("84-121123-0000.flac", "84-121123-0001.flac"):
    (chapter / name).write_bytes(b"x")  # فایل ساختگی؛ سرور ساختگی فقط اسمش را می‌خواند
print("ساخته شد:", chapter)