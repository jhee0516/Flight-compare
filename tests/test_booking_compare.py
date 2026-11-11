
from app.booking_compare_service import (
    normalize_booking_options,
    compare_booking_options,
)


def test_booking_compare():

    # 실제 API 구조를 참고한 가상 가격
    booking_result = {
        "booking_options": [
            {
                "together": {
                    "book_with": "Trip.com",
                    "price": 480000,
                    "baggage_prices": [
                        "1 free carry-on",
                        "1 free checked bag 20kg",
                    ],
                }
            },
            {
                "together": {
                    "book_with": "Kiwi.com",
                    "price": 420000,
                    "baggage_prices": [
                        "1 free carry-on",
                    ],
                }
            },
            {
                "together": {
                    "book_with": "kiss&fly",
                    "price": 450000,
                    "baggage_prices": [
                        "1st checked bag free",
                    ],
                }
            },
        ]
    }

    options = normalize_booking_options(booking_result)
    result = compare_booking_options(options)

    print("\n[예약처별 비교]")

    for option in options:
        print(
            option["provider"],
            option["price"],
            option["baggage_status"],
        )

    print("\n표시 최저가:", result["cheapest_displayed"])
    print("수하물 확인 최저가:", result["cheapest_baggage_verified"])

    assert result["cheapest_displayed"]["provider"] == "Kiwi.com"
    assert result["cheapest_baggage_verified"]["provider"] == "Trip.com"
