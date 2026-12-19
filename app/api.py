# api.py: سرویس وب؛ چک فایل ⟵ گزینه‌ها ⟵ مترجم ⟵ پاسخ را به هم وصل می‌کند
import os
from contextlib import asynccontextmanager
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, HTTPException, Query, Request, UploadFile

from app.audio import AudioRejected, check_upload
from app.schemas import HealthResponse, TranscribeOptions, TranscriptionResult
from app.transcribers import FakeTranscriber, Transcriber, WhisperTranscriber


@asynccontextmanager
async def lifespan(app: FastAPI):
    # کارهای «موقع روشن شدن سرور»؛ مدل سنگین است، پس یک بار ساخته می‌شود نه در هر درخواست
    if os.getenv("USE_FAKE") == "1":
        # مسیر آزمایشی: بدون GPU و بدون مدل واقعی
        app.state.transcriber = FakeTranscriber("hello from the fake model")
    else:
        # مسیر عادی: Whisper؛ اسم مدل و دستگاه از متغیرهای محیطی (پیش‌فرض small)
        app.state.transcriber = WhisperTranscriber(
            os.getenv("WHISPER_MODEL", "small"), os.getenv("WHISPER_DEVICE")
        )
    yield  # از اینجا به بعد سرور آماده‌ی دریافت درخواست است


app = FastAPI(
    title="Speech API",
    description="تبدیل صوت به متن با Whisper",
    version="0.1.0",
    lifespan=lifespan,  # «کارهای شروع» بالا را وصل می‌کند
)


def get_transcriber(request: Request) -> Transcriber:
    # وابستگی: مترجم ساخته‌شده را از جای مشترک برنامه برمی‌دارد (در تست با Fake عوض می‌شود)
    return request.app.state.transcriber


# اسم کوتاه برای «پارامتری که با get_transcriber تحویل داده می‌شود»
TranscriberDep = Annotated[Transcriber, Depends(get_transcriber)]


@app.get("/health", response_model=HealthResponse)  # GET: فقط یک چیز بگیر
def health(transcriber: TranscriberDep):
    # سلامت سرویس: کدام مدل روی کدام دستگاه
    return HealthResponse(model=transcriber.model_name, device=transcriber.device)


@app.post("/transcribe", response_model=TranscriptionResult)  # POST: فایل بفرست و کار انجام بده
def transcribe(  # def معمولی (نه async): کار مدل سنگین است و نباید کل سرور را قفل کند
    file: UploadFile,  # فایل آپلودی
    transcriber: TranscriberDep,
    # پارامترهای آدرس (مثل ?language=en) با همان قیدهای schemas؛ غلط ⟵ خودکار ۴۲۲
    language: Annotated[str | None, Query(pattern=r"^[a-z]{2}$")] = None,
    task: Literal["transcribe", "translate"] = "transcribe",
    beam_size: Annotated[int, Query(ge=1, le=10)] = 5,
):
    data = file.file.read()  # بایت‌های فایل
    try:
        check_upload(file.filename, len(data))  # چک حجم و پسوند (بخش الف)
    except AudioRejected as error:
        # خطای خودمان را به پاسخ HTTP با همان کد (۴۰۰، ۴۱۳، ۴۱۵) تبدیل می‌کنیم
        raise HTTPException(status_code=error.status_code, detail=error.message)

    options = TranscribeOptions(language=language, task=task, beam_size=beam_size)  # گزینه‌ها یک‌جا
    file.file.seek(0)  # نشانگر فایل را به ابتدا برگردان (یک بار تا آخر خواندیم)
    return transcriber.transcribe(file.file, options)  # مترجم کار را انجام می‌دهد