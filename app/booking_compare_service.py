
def normalize_booking_options(booking_result: dict) -> list:
    """예약처별 가격과 수하물 정보를 정리한다."""

    from app.baggage_service import classify_checked_baggage

    normalized = []

    for option in booking_result.get("booking_options", []):
        together = option.get("together")

        if not isinstance(together, dict):
            continue

        baggage = together.get("baggage_prices") or []

        if isinstance(baggage, str):
            baggage = [baggage]

        baggage = [str(item) for item in baggage]

        price = together.get("price")

        # 가격이 없는 경우 임의로 생성하지 않는다.
        if isinstance(price, bool) or not isinstance(price, (int, float)):
            price = None
        elif price <= 0:
            price = None

        normalized.append({
            "provider": together.get("book_with", "UNKNOWN"),
            "price": price,
            "price_source": (
                "BOOKING_OPTION" if price is not None else "UNAVAILABLE"
            ),
            "baggage_status": classify_checked_baggage(baggage),
            "baggage_details": baggage,
        })

    return normalized


def compare_booking_options(options: list) -> dict:
    """가격과 수하물 조건을 기준으로 예약처를 비교한다."""

    priced = [
        option for option in options
        if option["price"] is not None
    ]

    verified = [
        option for option in priced
        if option["baggage_status"] == "INCLUDED"
    ]

    cheapest_displayed = min(
        priced,
        key=lambda option: option["price"],
        default=None,
    )

    cheapest_verified = min(
        verified,
        key=lambda option: option["price"],
        default=None,
    )

    return {
        "cheapest_displayed": cheapest_displayed,
        "cheapest_baggage_verified": cheapest_verified,
        "options": options,
    }
