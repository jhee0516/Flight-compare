from app.providers.serpapi_provider import (
    search_flights,
    search_return_flights
)

def test_return_flights():

    departure_date = "2026-12-11"
    return_date = "2026-12-14"


    # 1. 왕복 검색
    result = search_flights(
        origin="ICN",
        destination="NRT",
        departure_date=departure_date,
        return_date=return_date,
        adults=3
    )

    flights = (
        result.get("best_flights", [])
        + result.get("other_flights",[])
    )

    # 2. 오전 9:00 이전 출국편 선택
    selected = None

    for flight in flights:
        segments = flight.get("flights", [])

        if len(segments) != 1:
            continue

        departure_time = segments[0].get(
            "departure_airport", {}
        ).get("time","")

        token = flight.get("departure_token")

        if token and departure_time[-5:] <= "09:00":
            selected = flight
            break

    assert selected is not None, "조건에 맞는 출국편 없음"

    segment = selected["flights"][0]

    print(
        "\n선택한 출국편:",
        segment.get("airline"),
        segment["departure_airport"]["time"]
    )

    # 3. 선택한 출국편으로 귀국편 조회
    return_result = search_return_flights(
        departure_token=selected["departure_token"],
        origin="ICN",
        destination="NRT",
        departure_date=departure_date,
        return_date=return_date,
        adults=3
    )

    return_flights = (
        return_result.get("best_flights", [])
        + return_result.get("other_flights", [])
    )

    print("검색된 귀국편:", len(return_flights))

    # 4. 귀국편 결과 출력
    for flight in return_flights[:5]:
        segments = flight.get("flights", [])

        if not segments:
            continue

        print("-------------------")
        print("가격:", flight.get("price"))    
        print("항공사:", segments[0].get("airline"))
        print(
            "출발",
            segments[0].get(
                "departure_airport", {}
            ).get("time")
        )

        assert "search_metadata" in return_result
