
def get_cheapest_booking_option(inspection_results: list) -> dict | None:
    """예약처별 표시 가격 중 최저가를 찾는다."""

    options = []

    for inspection in inspection_results:
        for option in inspection.get("booking_options", []):
            price = option.get("price")

            if (
                isinstance(price, (int, float))
                and not isinstance(price, bool)
                and price > 0
            ):
                options.append(option)

    return min(
        options,
        key=lambda item: item["price"],
        default=None,
    )


def compare_provider_prices(
    outbound_results: list,
    inbound_results: list,
    adults: int = 3,
) -> dict:
    """출국·귀국 예약처별 최저가 조합을 비교한다."""

    if adults < 1:
        raise ValueError("성인 인원은 1명 이상이어야 합니다.")

    outbound = get_cheapest_booking_option(outbound_results)
    inbound = get_cheapest_booking_option(inbound_results)

    if outbound is None or inbound is None:
        return {
            "outbound": outbound,
            "inbound": inbound,
            "total": None,
            "per_person": None,
        }

    total = outbound["price"] + inbound["price"]

    return {
        "outbound": outbound,
        "inbound": inbound,
        "total": total,
        "per_person": total / adults,
    }
