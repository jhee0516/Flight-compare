
from app.providers.serpapi_provider import search_flights


def test_search_flights():

    result = search_flights(
        origin="ICN",
        destination="NRT",
        departure_date="2026-12-11",
        return_date="2026-12-14",
        adults=3
    )

    if "error" in result:
        raise RuntimeError(result["error"])

    flights = (
        result.get("best_flights", [])
        + result.get("other_flights", [])
    )

    print(f"\n검색된 항공편: {len(flights)}건")

    for flight in flights[:5]:
        print("--------------------")
        print("가격:", flight.get("price"))

        print("귀국편 조회 토큰:", bool(flight.get("departure_token")))
        print("가격 필드 존재:", "price" in flight)

        for segment in flight.get("flights", []):
            print("항공사:", segment.get("airline"))
            print(
                "출발:",
                segment.get("departure_airport", {}).get("time")
            )
            print(
                "도착:",
                segment.get("arrival_airport", {}).get("time")
            )

    assert "search_metadata" in result
