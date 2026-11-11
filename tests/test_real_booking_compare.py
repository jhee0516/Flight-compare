
from app.providers.serpapi_provider import search_oneway_flights
from app.flight_filter import filter_flights_by_time
from app.flight_baggage_service import compare_real_booking_options


def test_real_booking_compare():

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

    filtered = filter_flights_by_time(
        flights,
        end_time="10:30",
    )

    selected = next(
        (flight for flight in filtered if flight.get("booking_token")),
        None,
    )

    assert selected is not None, "예약 토큰이 있는 항공편 없음"

    comparison = compare_real_booking_options(
        flight=selected,
        origin="ICN",
        destination="NRT",
        departure_date="2026-12-11",
        adults=3,
    )

    print("\n[실제 예약처별 비교]")

    for option in comparison["options"]:
        print("------------------------")
        print("예약처:", option["provider"])
        print("가격:", option["price"])
        print("위탁수하물:", option["baggage_status"])

    print("\n트립닷컴 발견:", comparison["trip_com_found"])
    print("표시 최저가:", comparison["cheapest_displayed"])
    print("수하물 확인 최저가:", comparison["cheapest_baggage_verified"])
    print("항공편 검색 표시 가격:", selected.get("price"))