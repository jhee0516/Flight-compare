from app.gemini_service import ask_gemini

def test_gemini_connection():
    prompt = "Hello World"

    result = ask_gemini(prompt)

    print("Gemini 응답", result)

    assert result