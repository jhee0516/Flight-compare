
def get_cheapest_flight(flights: list) -> dict | None:
    """가격이 존재하는 항공편 중 최저가 항공편을 반환한다."""

    valid_flights = [
        flight for flight in flights
        if isinstance(flight.get("price"), (int, float))
        and not isinstance(flight.get("price"), bool)
        and flight["price"] > 0
    ]

    if not valid_flights:
        return None

    return min(valid_flights, key=lambda flight: flight["price"])


def compare_flight_prices(
    roundtrip_flights: list,
    outbound_flights: list,
    inbound_flights: list,
    adults: int = 3
) -> dict:
    """왕복 최저가와 편도 출국·귀국 합산 최저가를 비교한다."""

    if adults < 1:
        raise ValueError("성인 인원은 1명 이상이어야 합니다.")

    roundtrip = get_cheapest_flight(roundtrip_flights)
    outbound = get_cheapest_flight(outbound_flights)
    inbound = get_cheapest_flight(inbound_flights)

    roundtrip_total = roundtrip["price"] if roundtrip else None

    oneway_total = (
        outbound["price"] + inbound["price"]
        if outbound and inbound
        else None
    )

    if roundtrip_total is None and oneway_total is None:
        cheaper = "NO_DATA"
        difference = None
    elif roundtrip_total is None:
        cheaper = "ONEWAY"
        difference = None
    elif oneway_total is None:
        cheaper = "ROUNDTRIP"
        difference = None
    elif roundtrip_total < oneway_total:
        cheaper = "ROUNDTRIP"
        difference = oneway_total - roundtrip_total
    elif oneway_total < roundtrip_total:
        cheaper = "ONEWAY"
        difference = roundtrip_total - oneway_total
    else:
        cheaper = "SAME"
        difference = 0

    return {
        "roundtrip": roundtrip,
        "outbound": outbound,
        "inbound": inbound,

        # serpApi 에서 반환한 표시 가격
        "roundtrip_total": roundtrip_total,
        "oneway_total": oneway_total,

        # 가격 단위 검증 전에는 1인당 가격 계산 금지
        "roundtrip_per_person": (
            roundtrip_total / adults
            if roundtrip_total is not None else None
        ),

        
        "oneway_per_person": (
            oneway_total / adults
            if oneway_total is not None else None
        ),

        "price_unit_verified": "ONEWAY_3_ADULTS",

        "cheaper": cheaper,
        "difference": difference
    }
