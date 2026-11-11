from datetime import datetime

def filter_flights_by_time(
    flights: list,
    start_time: str = None,
    end_time: str = None
) -> list:
    """직항 항공편 중 지정한 출발 시간 조건에 맞는 항공편을 반환한다."""

    filtered = []

    for flight in flights:
        segments = flight.get("flights", [])

        # 직항 여부 확인
        if len(segments) != 1:
            continue

        departure = segments[0].get("departure_airport", {})
        departure_time =  departure.get("time") 

        if not departure_time:
            continue

        # '2026-12-11 08:40' -> '08.40'
        time_str = departure_time.split(" ")[-1]
        time_obj = datetime.strptime(time_str, "%H:%M").time()

        if start_time:
            start = datetime.strptime(start_time, "%H:%M").time()
            if time_obj < start:
                continue

        if end_time:
            end = datetime.strptime(end_time, "%H:%M").time()
            if time_obj > end:
                continue

        filtered.append(flight)

    return filtered       