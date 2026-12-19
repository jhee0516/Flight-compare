from app.gemini_service import ask_gemini

def test_gemini_connection():
    prompt = "Hello World"

    result = ask_gemini(prompt)

    print("Gemini 응답", result)

    assert result


def test_live_conditions():
    from datetime import date, time
    from app.natural_language_service import extract_conditions

    today = date(2026, 12, 19)
    first = extract_conditions("내년 2월 10일 인천에서 오사카 4박 아침 출발, 오후 귀국, 수하물 확인", today=today)
    assert first.adults is None
    result = extract_conditions("성인 3명이야", first, today)
    assert (result.origin, result.destination, result.adults) == ("ICN", "KIX", 3)
    assert (result.departure_date, result.return_date) == (date(2027, 2, 10), date(2027, 2, 14))
    assert result.outbound_start == time(6)
    assert result.inbound_end == time(18)
    assert result.inspect_baggage
