
from app.providers.serpapi_provider import search_booking_options
from app.baggage_service import check_baggage


def inspect_oneway_baggage(
    flight: dict,
    origin: str,
    destination: str,
    departure_date: str,
    adults: int = 3
) -> dict:
    """편도 항공편의 실제 예약 옵션과 수하물 조건을 확인한다."""

    token = flight.get("booking_token")

    if not token:
        return {
            "flight": flight,
            "baggage_status": "UNKNOWN",
            "booking_options": [],
        }

    booking_result = search_booking_options(
        booking_token=token,
        origin=origin,
        destination=destination,
        departure_date=departure_date,
        adults=adults,
    )

    baggage_result = check_baggage(booking_result)

    return {
        "flight": flight,
        "baggage_status": baggage_result["status"],
        "booking_options": baggage_result["options"],
    }



def compare_baggage_prices(
    roundtrip_total: int | None,
    oneway_total: int | None,
    roundtrip_baggage: str,
    outbound_baggage: str,
    inbound_baggage: str,
) -> dict:
    """수하물 포함이 확인된 가격만 비교한다."""

    roundtrip_valid = (
        roundtrip_total is not None
        and roundtrip_baggage == "INCLUDED"
    )

    oneway_valid = (
        oneway_total is not None
        and outbound_baggage == "INCLUDED"
        and inbound_baggage == "INCLUDED"
    )

    if roundtrip_valid and oneway_valid:
        if roundtrip_total < oneway_total:
            cheaper = "ROUNDTRIP"
        elif oneway_total < roundtrip_total:
            cheaper = "ONEWAY"
        else:
            cheaper = "SAME"
    else:
        cheaper = "UNVERIFIED"

    return {
        "roundtrip_verified": roundtrip_valid,
        "oneway_verified": oneway_valid,
        "cheaper": cheaper,
        "roundtrip_display_price": roundtrip_total,
        "oneway_display_price": oneway_total,
    }



def compare_real_booking_options(
    flight: dict,
    origin: str,
    destination: str,
    departure_date: str,
    adults: int = 3,
) -> dict:
    """실제 예약 옵션을 조회해 예약처별 가격·수하물을 비교한다."""

    from app.booking_compare_service import (
        normalize_booking_options,
        compare_booking_options,
    )

    token = flight.get("booking_token")

    if not token:
        return {
            "error": "예약 토큰 없음",
            "trip_com_found": False,
            "options": [],
        }

    booking_result = search_booking_options(
        booking_token=token,
        origin=origin,
        destination=destination,
        departure_date=departure_date,
        adults=adults,
    )

    options = normalize_booking_options(booking_result)
    comparison = compare_booking_options(options)

    trip_options = [
        option for option in options
        if "trip.com" in option["provider"].lower()
    ]

    return {
        **comparison,
        "trip_com_found": bool(trip_options),
        "trip_com_options": trip_options,
    }



def inspect_top_candidates(
    candidates: list,
    origin: str,
    destination: str,
    departure_date: str,
    adults: int = 3,
    limit: int = 1,
) -> list:
    """상위 항공편의 예약 옵션별 수하물 조건을 조회한다."""

    from app.booking_compare_service import normalize_booking_options

    results = []

    for flight in candidates[:limit]:
        token = flight.get("booking_token")

        if not token:
            continue

        booking_result = search_booking_options(
            booking_token=token,
            origin=origin,
            destination=destination,
            departure_date=departure_date,
            adults=adults,
        )

        booking_options = normalize_booking_options(booking_result)

        results.append({
            "flight": flight,
            "flight_price": flight.get("price"),
            "booking_options": booking_options,
        })

    return results
