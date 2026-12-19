# librispeech.py: خواندن پوشه‌ی استاندارد دیتاست LibriSpeech
from pathlib import Path


def load_librispeech(root: str | Path, limit: int | None = None) -> list[tuple[Path, str]]:
    """پوشه‌ی استاندارد LibriSpeech را می‌خواند: [(مسیر فایل flac, متن درست), ...]."""
    items: list[tuple[Path, str]] = []
    # همه‌ی فایل‌های transcript را در همه‌ی زیرپوشه‌ها پیدا کن (sorted = ترتیب ثابت)
    for trans_file in sorted(Path(root).rglob("*.trans.txt")):
        for line in trans_file.read_text(encoding="utf-8").splitlines():
            # خط را در «اولین فاصله» می‌شکند: شناسه | فاصله | متن جمله
            utterance_id, _, text = line.partition(" ")
            audio_path = trans_file.parent / f"{utterance_id}.flac"  # فایل صوتی همان شناسه
            if audio_path.exists():  # فقط اگر فایل صوتی واقعاً هست
                items.append((audio_path, text))
            if limit is not None and len(items) >= limit:
                return items  # به حد رسیدیم
    return items