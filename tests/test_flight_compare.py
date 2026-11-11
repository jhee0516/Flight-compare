
from app.flight_compare_service import compare_flight_prices


def test_compare_flight_prices():

    # 왕복 항공권
    roundtrip_flights = [
        {"price": 990000, "airline": "Airline A"},
        {"price": 1050000, "airline": "Airline B"},
        {"price": None, "airline": "Airline C"}
    ]

    # 편도 출국편
    outbound_flights = [
        {"price": 420000, "airline": "Airline D"},
        {"price": 500000, "airline": "Airline E"}
    ]

    # 편도 귀국편
    inbound_flights = [
        {"price": 480000, "airline": "Airline F"},
        {"price": 550000, "airline": "Airline G"}
    ]

    result = compare_flight_prices(
        roundtrip_flights,
        outbound_flights,
        inbound_flights,
        adults=3
    )

    print("\n[항공권 가격 비교]")
    print("왕복 총액:", result["roundtrip_total"])
    print("편도 합계:", result["oneway_total"])
    print("왕복 1인당:", result["roundtrip_per_person"])
    print("편도 1인당:", result["oneway_per_person"])
    print("더 저렴한 방식:", result["cheaper"])
    print("가격 차이:", result["difference"])

    assert result["roundtrip_total"] == 990000
    assert result["oneway_total"] == 900000
    assert result["cheaper"] == "ONEWAY"
    assert result["difference"] == 90000
