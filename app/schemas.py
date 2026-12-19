from typing import Literal
from pydantic import BaseModel, Field, model_validator

class Segment(BaseModel):
    """یک تکه از متن، با زمان شروع و پایان (به ثانیه)."""
    start: float = Field(ge=0)
    end: float = Field(ge=0)
    text: str

    @model_validator(mode="after")
    def end_must_not_be_before_start(self):

        if self.end < self.start:
            raise ValueError("end must be >= start")
        return self

class TranscribeOptions(BaseModel):

    language: str | None = Field(
        default=None,
        pattern=r"^[a-z]{2}$",
        description="کد دو حرفی زبان (en, fa, ...). خالی = تشخیص خودکار",
    )
    # نوع کار: فقط یکی از این دو مقدار؛ پیش‌فرض transcribe (نوشتن به همان زبان)
    task: Literal["transcribe", "translate"] = "transcribe"
    # تعداد حدس‌هایی که مدل هم‌زمان نگه می‌دارد (beam search)؛ بین ۱ تا ۱۰
    beam_size: int = Field(default=5, ge=1, le=10)

class TranscriptionResult(BaseModel):
    text: str
    language: str
    language_probability: float = Field(ge=0, le=1)
    duration: float = Field(ge=0, description="طول صدا به ثانیه")
    segments: list[Segment]
    processing_seconds: float = Field(ge=0, description="زمان پردازش به ثانیه")

class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
    model: str
    device: str
