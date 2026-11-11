
def get_verified_cheapest(candidates: list) -> dict | None:
    """수하물 조건까지 검증된 후보 중 최저가를 반환한다."""

    valid = [
        candidate for candidate in candidates
        if candidate.get("baggage_status") == "INCLUDED"
        and candidate.get("passenger_baggage_verified") is True
        and isinstance(candidate.get("price"), (int, float))
        and not isinstance(candidate.get("price"), bool)
        and candidate["price"] > 0
    ]

    return min(valid, key=lambda item: item["price"], default=None)


def build_verified_comparison(
    comparison: dict,
    roundtrip_candidates: list,
    oneway_candidates: list,
) -> dict:
    """표시 최저가와 수하물 검증 최저가를 구분한다."""

    verified_roundtrip = get_verified_cheapest(roundtrip_candidates)
    verified_oneway = get_verified_cheapest(oneway_candidates)

    return {
        **comparison,
        "verified_roundtrip": verified_roundtrip,
        "verified_oneway": verified_oneway,
    }
