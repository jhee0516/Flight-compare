
from app.providers.serpapi_provider import search_oneway_flights
from app.flight_filter import filter_flights_by_time
from app.flight_baggage_service import inspect_oneway_baggage


def test_real_baggage():

    result = search_oneway_flights(
        origin="ICN",
        destination="NRT",
        departure_date="2026-12-11",
        adults=3,
    )

    flights = (
        result.get("best_flights", [])
        + result.get("other_flights", [])
    )

    # 출발 시간 조건 적용
    filtered = filter_flights_by_time(
        flights,
        end_time="10:30",
    )

    # 가격과 예약 토큰이 있는 첫 번째 항공편 선택
    selected = next(
        (
            flight for flight in filtered
            if flight.get("booking_token")
            and isinstance(flight.get("price"), (int, float))
            and not isinstance(flight.get("price"), bool)
            and flight["price"] > 0
        ),
        None,
    )

    assert selected is not None, "조회 가능한 항공편 없음"

    baggage = inspect_oneway_baggage(
        flight=selected,
        origin="ICN",
        destination="NRT",
        departure_date="2026-12-11",
        adults=3,
    )

    print("\n[실제 항공권 수하물 확인]")
    print("표시 가격:", selected.get("price"))
    print("수하물 상태:", baggage["baggage_status"])

    for option in baggage["booking_options"]:
        print("--------------------")
        print("예약처:", option["book_with"])
        print("상태:", option["status"])
        print("수하물:", option["details"])

    assert baggage["baggage_status"] in {
        "INCLUDED", "UNKNOWN"
    }
