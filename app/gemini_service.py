from google import genai
from dotenv import load_dotenv

# .env 파일에 저장된 한경변수 불러오기
load_dotenv()

# Gemini API 클라이언트 생성
client = genai.Client()

def ask_gemini(prompt: str) -> str:
    """Gemini API에 질문하고 응답을 반환"""

    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=prompt
    )

    return response.text or  ""