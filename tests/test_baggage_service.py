
from app.baggage_service import (
    check_baggage,
    classify_checked_baggage,
)


def test_check_baggage():

    # 실제 ZIPAIR 응답 형태를 참고한 샘플
    booking_result = {
        "booking_options": [
            {
                "together": {
                    "book_with": "ZIPAIR Tokyo",
                    "baggage_prices": ["1 free carry-on"]
                }
            }
        ]
    }

    result = check_baggage(booking_result)

    print("\n[수하물 확인 결과]")
    print("상태:", result["status"])
    print("예약 옵션:", result["options"])

    assert result["status"] == "UNKNOWN"


def test_baggage_classification():

    # 무료 위탁수하물은 있지만 무게를 모르는 경우
    assert classify_checked_baggage(
        ["1 free carry-on", "1st checked bag free"]
    ) == "WEIGHT_UNKNOWN"

     # 기내수하물만 확인되는 경우
    assert classify_checked_baggage(
        ["1 free carry-on"]
    ) == "UNKNOWN"

    # 무료 위탁수하물 20kg이 명시된 경우
    assert classify_checked_baggage(
        ["1 free checked bag 20kg"]
    ) == "INCLUDED"

    print("\n수하물 상태 분류 테스트 성공")

