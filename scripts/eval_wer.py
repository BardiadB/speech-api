# eval_wer.py: فایل‌های LibriSpeech را به سرویس می‌فرستد و WER کل را حساب می‌کند
import argparse

import requests

from app.librispeech import load_librispeech
from app.metrics import corpus_wer, normalize_en, wer


def main() -> None:
    # آرگومان‌های خط فرمان: آدرس سرویس، مسیر دیتاست، تعداد فایل
    parser = argparse.ArgumentParser(description="WER of a /transcribe service on LibriSpeech")
    parser.add_argument("--url", required=True)
    parser.add_argument("--root", required=True)
    parser.add_argument("--limit", type=int, default=50)
    args = parser.parse_args()

    items = load_librispeech(args.root, args.limit)  # [(فایل، متن درست), ...]
    pairs = []
    for path, reference in items:
        with open(path, "rb") as audio:  # rb = بایت‌به‌بایت
            response = requests.post(
                f"{args.url}/transcribe",
                files={"file": (path.name, audio, "audio/flac")},  # همان قالب multipart
                params={"language": "en"},
                timeout=300,  # تا ۵ دقیقه صبر کن
            )
        response.raise_for_status()  # پاسخ خطا ⟵ همین‌جا متوقف شو
        pairs.append((reference, response.json()["text"]))  # (متن درست، متن مدل)

    print(f"{len(pairs)} files, WER = {corpus_wer(pairs):.3f}")  # WER کل با ۳ رقم اعشار

    # سه جمله‌ی بدتر برای تحلیل خطا (دیدن اینکه مدل کجا اشتباه کرد)
    worst = sorted(pairs, key=lambda p: wer(normalize_en(p[0]), normalize_en(p[1])), reverse=True)[:3]
    for reference, hypothesis in worst:
        print("REF:", normalize_en(reference))
        print("HYP:", normalize_en(hypothesis))


if __name__ == "__main__":  # اگر مستقیم اجرا شد، main را صدا بزن
    main()