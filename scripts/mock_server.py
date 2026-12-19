# mock_server.py: سرور ساختگی با همان آدرس /transcribe؛ برای تست ارزیابی بدون GPU
import uvicorn
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route

# جواب‌های از پیش تعیین‌شده برای هر نام فایل
ANSWERS = {
    "84-121123-0000.flac": "Go. Do you hear?",       # با علامت و حروف مختلط
    "84-121123-0001.flac": "But in less than the",   # یک کلمه‌ی اضافه
}


async def transcribe(request):
    form = await request.form()                     # فرم آپلود
    text = ANSWERS.get(form["file"].filename, "")   # جواب آماده برای این فایل
    return JSONResponse({"text": text})


app = Starlette(routes=[Route("/transcribe", transcribe, methods=["POST"])])

if __name__ == "__main__":
    uvicorn.run(app, port=8765, log_level="warning")  # پورت ۸۷۶۵؛ جدا از ۸۰۰۰