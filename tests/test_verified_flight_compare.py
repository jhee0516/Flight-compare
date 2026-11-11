
from app.verified_flight_compare import (
    build_verified_comparison,
)


def test_verified_flight_compare():

    comparison = {
        "roundtrip_total": 990000,
        "oneway_total": 900000,
    }

    # 아래 금액과 수하물 조건은 테스트용 가상 데이터
    roundtrip_candidates = [
        {
            "price": 990000,
            "baggage_status": "UNKNOWN",
            "passenger_baggage_verified": False,
        },
        {
            "price": 1050000,
            "baggage_status": "INCLUDED",
            "passenger_baggage_verified": True,
        },
    ]

    oneway_candidates = [
        {
            "price": 900000,
            "baggage_status": "WEIGHT_UNKNOWN",
            "passenger_baggage_verified": False,
        },
        {
            "price": 1020000,
            "baggage_status": "INCLUDED",
            "passenger_baggage_verified": True,
        },
    ]

    result = build_verified_comparison(
        comparison,
        roundtrip_candidates,
        oneway_candidates,
    )

    print("\n[표시 가격]")
    print("왕복:", result["roundtrip_total"])
    print("편도:", result["oneway_total"])

    print("\n[수하물 검증 가격]")
    print("왕복:", result["verified_roundtrip"]["price"])
    print("편도:", result["verified_oneway"]["price"])

    assert result["verified_roundtrip"]["price"] == 1050000
    assert result["verified_oneway"]["price"] == 1020000
