
from app.provider_price_compare import compare_provider_prices


def test_compare_provider_prices():
    outbound_results = [
        {
            "booking_options": [
                {"provider": "Air Seoul", "price": 657000},
                {"provider": "Agoda", "price": 631809},
            ]
        }
    ]

    inbound_results = [
        {
            "booking_options": [
                {"provider": "Air Seoul", "price": 566432},
                {"provider": "Trip.com", "price": 583200},
            ]
        }
    ]

    result = compare_provider_prices(
        outbound_results,
        inbound_results,
        adults=3,
    )

    assert result["total"] == 1198241
    assert result["per_person"] == 1198241 / 3
    assert result["outbound"]["provider"] == "Agoda"
    assert result["inbound"]["provider"] == "Air Seoul"

    print("\n[예약처별 최저가 조합]")
    print("출국:", result["outbound"]["provider"])
    print("귀국:", result["inbound"]["provider"])
    print("3명 합계:", result["total"])
    print("1인당:", result["per_person"])
