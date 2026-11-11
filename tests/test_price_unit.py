
from app.providers.serpapi_provider import search_oneway_flights


def extract_flights(result):
    return (
        result.get("best_flights", [])
        + result.get("other_flights", [])
    )


def flight_key(flight):
    """동일한 항공편을 식별하기 위한 키."""

    segments = flight.get("flights", [])

    return tuple(
        (
            segment.get("flight_number"),
            segment.get("departure_airport", {}).get("time"),
            segment.get("arrival_airport", {}).get("time"),
        )
        for segment in segments
    )


def test_price_unit():

    print("\n[성인 1명 검색]")

    result_1 = search_oneway_flights(
        origin="ICN",
        destination="NRT",
        departure_date="2026-12-11",
        adults=1,
    )

    print("[성인 3명 검색]")

    result_3 = search_oneway_flights(
        origin="ICN",
        destination="NRT",
        departure_date="2026-12-11",
        adults=3,
    )

    flights_1 = {
        flight_key(f): f
        for f in extract_flights(result_1)
    }

    flights_3 = {
        flight_key(f): f
        for f in extract_flights(result_3)
    }

    common = set(flights_1) & set(flights_3)

    print("\n[동일 항공편 가격 비교]")

    for key in list(common)[:5]:
        price_1 = flights_1[key].get("price")
        price_3 = flights_3[key].get("price")

        print("----------------------")
        print("항공편:", key)
        print("1명 가격:", price_1)
        print("3명 가격:", price_3)

        if isinstance(price_1, (int, float)) and price_1 > 0:
            print("가격 비율:", round(price_3 / price_1, 2))
