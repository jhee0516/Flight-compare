import os

from dotenv import load_dotenv
from google import genai

load_dotenv()


def ask_gemini(prompt: str, *, schema=None) -> str:
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY 설정을 확인해 주세요.")
    config = {"response_mime_type": "application/json",
              "response_json_schema": schema} if schema else None
    try:
        with genai.Client(api_key=key, http_options={"timeout": 30000}) as client:
            response = client.models.generate_content(
                model=os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite",
                contents=prompt,
                config=config,
            )
            if response.text:
                return response.text
    except Exception:
        raise RuntimeError("Gemini 요청 실패. 키, 모델, 연결 및 사용량을 확인해 주세요.") from None
    raise RuntimeError("Gemini 응답이 비어 있습니다.")
