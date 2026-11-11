from app.providers.serpapi_provider import search_oneway_flights

def test_oneway_flights():

    # 인천 -> 나리타
    outbound = search_oneway_flights(
        origin="ICN",
        destination="NRT",
        departure_date="2026-12-11",
        adults=3
    )

    # 나리타 -> 인천
    inbound = search_oneway_flights(
        origin="NRT",
        destination="ICN",
        departure_date="2026-12-14",
        adults=3
    )

    outbound_flights = (
        outbound.get("best_flights", [])
        + outbound.get("other_flights", [])
    )

    inbound_flights = (
        inbound.get("best_flights", [])
        + inbound.get("other_flights", [])
    )

    print("\n[출국편] ICN -> NRT")

    for flight in outbound_flights[:5]:
        print("-----------------------")
        print("가격:", flight.get("price"))

        for segment in flight.get("flights", []):
            print("항공사:", segment.get("airline"))
            print(
                "출발",
                segment.get("departure_airport", {}).get("time")
            )

    print("\n[귀국편] NRT -> ICN")


    for flight in inbound_flights[:5]:
        print("--------------------")
        print("가격:", flight.get("price"))

        for segment in flight.get("flights", []):
            print("항공사:", segment.get("airline"))
            print(
                "출발:",
                segment.get("departure_airport", {}).get("time")
            )

    assert "search_metadata" in outbound
    assert "search_metadata" in inbound




def test_baggage_fields():
    """항공권 검색 결과의 수하물 관련 필드를 확인한다."""

    result = search_oneway_flights(
        origin="ICN",
        destination="NRT",
        departure_date="2026-12-11",
        adults=3
    )

    flights = (
        result.get("best_flights", [])
        + result.get("other_flights", [])
    )

    for flight in flights[:3]:
        print("\n--------------------")

        segments = flight.get("flights", [])
        airline = (
            segments[0].get("airline")
            if segments else "알 수 없음"
        )

        print("항공사:", airline)
        print("가격:", flight.get("price"))
        print("수하물 정보:", flight.get("baggage_prices"))
        print("예약 토큰 존재:", bool(flight.get("booking_token")))
        print("기타 필드:", list(flight.keys()))




from app.providers.serpapi_provider import search_booking_options


def test_booking_options():
    """편도 항공권의 예약 옵션 구조를 확인한다."""

    result = search_oneway_flights(
        origin="ICN",
        destination="NRT",
        departure_date="2026-12-11",
        adults=3
    )

    flights = (
        result.get("best_flights", [])
        + result.get("other_flights", [])
    )

    selected = next(
        (flight for flight in flights if flight.get("booking_token")),
        None
    )

    assert selected is not None, "예약 토큰이 있는 항공편 없음"

    booking_result = search_booking_options(
        booking_token=selected["booking_token"],
        origin="ICN",
        destination="NRT",
        departure_date="2026-12-11",
        adults=3
    )

    print("\n[예약 옵션 응답 필드]")
    print(list(booking_result.keys()))

    print("\n[예약 옵션 데이터]")
    print(booking_result.get("booking_options"))
