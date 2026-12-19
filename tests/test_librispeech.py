# تست‌های librispeech.py با یک پوشه‌ی جعلی
from app.librispeech import load_librispeech


def make_fake_librispeech(root):
    # ساختار واقعی: root/گوینده/فصل/ + فایل transcript + فایل‌های flac
    chapter = root / "84" / "121123"
    chapter.mkdir(parents=True)
    (chapter / "84-121123.trans.txt").write_text(
        "84-121123-0000 GO DO YOU HEAR\n84-121123-0001 BUT IN LESS THAN\n84-121123-0002 NO FILE\n",
        encoding="utf-8",
    )
    (chapter / "84-121123-0000.flac").write_bytes(b"x")
    (chapter / "84-121123-0001.flac").write_bytes(b"x")
    # جمله‌ی سوم عمداً فایل صوتی ندارد


def test_load_librispeech(tmp_path):  # tmp_path = پوشه‌ی موقتی که pytest می‌سازد و پاک می‌کند
    make_fake_librispeech(tmp_path)
    items = load_librispeech(tmp_path)
    # فقط دو جمله‌ی دارای فایل برمی‌گردند
    assert [(p.name, t) for p, t in items] == [
        ("84-121123-0000.flac", "GO DO YOU HEAR"),
        ("84-121123-0001.flac", "BUT IN LESS THAN"),
    ]


def test_limit(tmp_path):
    make_fake_librispeech(tmp_path)
    assert len(load_librispeech(tmp_path, limit=1)) == 1  # با limit=1 فقط یکی