
from app.flight_baggage_service import inspect_top_candidates


def test_top_candidates_without_token():
    """토큰이 없는 항공편은 API 호출 없이 건너뛴다."""

    candidates = [
        {"price": 500000},
        {"price": 600000},
    ]

    result = inspect_top_candidates(
        candidates=candidates,
        origin="ICN",
        destination="NRT",
        departure_date="2026-12-11",
        adults=3,
        limit=1,
    )

    assert result == []

    print("\n토큰 없는 후보 처리 성공")
