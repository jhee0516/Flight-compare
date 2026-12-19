
from app.providers.serpapi_provider import (
    search_flights,
    search_return_flights,
    search_oneway_flights,
)
from app.flight_filter import filter_flights_by_time
from app.flight_compare_service import compare_flight_prices


def get_flight_list(result: dict) -> list:
    """SerpApi 응답에서 항공편 목록을 추출한다."""
    if result.get("error"):
        raise RuntimeError("항공편을 조회하지 못했습니다.")

    return (
        result.get("best_flights", [])
        + result.get("other_flights", [])
    )


def get_price(flight: dict) -> float:
    """가격이 없는 항공편은 정렬 시 뒤로 보낸다."""
    price = flight.get("price")

    if (
        isinstance(price, (int, float))
        and not isinstance(price, bool)
        and price > 0
    ):
        return price

    return float("inf")



def compare_real_flights(
    departure_date: str,
    return_date: str,
    adults: int = 3,
    max_departures: int = 3,
    origin: str = "ICN",
    destination: str = "NRT",
    outbound_start: str | None = None,
    outbound_end: str | None = "10:30",
    inbound_start: str | None = "09:30",
    inbound_end: str | None = "15:00",
) -> dict:
    """공항, 날짜, 인원, 시간 조건에 따른 왕복·편도 비교."""

    origin = origin.strip().upper()
    destination = destination.strip().upper()

    if origin == destination:
        raise ValueError("출발 공항과 도착 공항이 같습니다.")

    if adults < 1:
        raise ValueError("성인 인원은 1명 이상이어야 합니다.")

    if max_departures < 1:
        raise ValueError("왕복 출국편 조회 개수는 1개 이상이어야 합니다.")

    print(f"\n[1] 왕복 출국편 검색: {origin} → {destination}")

    roundtrip_result = search_flights(
        origin=origin,
        destination=destination,
        departure_date=departure_date,
        return_date=return_date,
        adults=adults,
    )

    departures = filter_flights_by_time(
        get_flight_list(roundtrip_result),
        start_time=outbound_start,
        end_time=outbound_end,
    )

    departures = sorted(departures, key=get_price)

    print("조건에 맞는 출국편:", len(departures))

    selected_departures = [
        flight for flight in departures
        if flight.get("departure_token")
    ][:max_departures]

    print("귀국편 조회 대상:", len(selected_departures))

    roundtrip_options = []

    for index, departure in enumerate(selected_departures, 1):
        segment = (departure.get("flights") or [{}])[0]

        print(
            f"\n[2-{index}] 귀국편 검색:",
            segment.get("airline", "-"),
            (segment.get("departure_airport") or {}).get("time", "-"),
        )

        return_result = search_return_flights(
            departure_token=departure["departure_token"],
            origin=origin,
            destination=destination,
            departure_date=departure_date,
            return_date=return_date,
            adults=adults,
        )

        returns = filter_flights_by_time(
            get_flight_list(return_result),
            start_time=inbound_start,
            end_time=inbound_end,
        )

        print("시간 조건에 맞는 귀국편:", len(returns))

        for option in returns:
            roundtrip_options.append({
                **option,
                "outbound": departure,
                "inbound": option,
            })

    print(f"\n[3] 편도 출국 검색: {origin} → {destination}")

    outbound_result = search_oneway_flights(
        origin=origin,
        destination=destination,
        departure_date=departure_date,
        adults=adults,
    )

    outbound_options = filter_flights_by_time(
        get_flight_list(outbound_result),
        start_time=outbound_start,
        end_time=outbound_end,
    )

    print(f"\n[4] 편도 귀국 검색: {destination} → {origin}")

    inbound_result = search_oneway_flights(
        origin=destination,
        destination=origin,
        departure_date=return_date,
        adults=adults,
    )

    inbound_options = filter_flights_by_time(
        get_flight_list(inbound_result),
        start_time=inbound_start,
        end_time=inbound_end,
    )

    comparison = compare_flight_prices(
        roundtrip_flights=roundtrip_options,
        outbound_flights=outbound_options,
        inbound_flights=inbound_options,
        adults=adults,
    )

    comparison["search_counts"] = {
        "roundtrip": len(roundtrip_options),
        "outbound": len(outbound_options),
        "inbound": len(inbound_options),
    }

    comparison["candidates"] = {
        "roundtrip": sorted(roundtrip_options, key=get_price),
        "outbound": sorted(outbound_options, key=get_price),
        "inbound": sorted(inbound_options, key=get_price),
    }

    comparison["search_conditions"] = {
        "origin": origin,
        "destination": destination,
        "departure_date": departure_date,
        "return_date": return_date,
        "adults": adults,
        "outbound_start": outbound_start,
        "outbound_end": outbound_end,
        "inbound_start": inbound_start,
        "inbound_end": inbound_end,
    }

    return comparison

