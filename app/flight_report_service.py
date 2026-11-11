

def format_price(price):
    if isinstance(price, (int, float)) and not isinstance(price, bool):
        return f"{price:,.0f}원"
    return "확인 불가"


def print_flight_report(result: dict, adults: int = 3):
    """왕복·편도 항공권 가격 비교 결과 출력."""

    print("\n" + "=" * 55)
    print("           항공권 가격 비교 결과")
    print("=" * 55)

    print(f"\n검색 인원: 성인 {adults}명")
    print("조건: 직항 / 위탁수하물 1인 1개, 최소 15kg")
    print("출국: 10:30 이전 출발")
    print("귀국: 09:30 ~ 15:00 출발")

    # 1. 왕복 항공권
    print("\n[왕복 항공권]")

    roundtrip = result.get("roundtrip")
    roundtrip_total = result.get("roundtrip_total")

    if roundtrip:
        print("표시 가격:", format_price(roundtrip_total))
        print("1인당:", format_price(result.get("roundtrip_per_person")))
    else:
        print("조회된 항공권 없음")

    # 2. 편도 조합
    print("\n[편도 조합]")

    outbound = result.get("outbound")
    inbound = result.get("inbound")

    if outbound and inbound:
        print("출국:", format_price(outbound.get("price")))
        print("귀국:", format_price(inbound.get("price")))
        print("합산:", format_price(result.get("oneway_total")))
        print("1인당:", format_price(result.get("oneway_per_person")))
    else:
        print("조회된 편도 조합 없음")

    # 3. 가격 비교
    print("\n[가격 비교]")

    cheaper = result.get("cheaper")

    if cheaper == "ROUNDTRIP":
        print("표시 가격 기준: 왕복 항공권이 더 저렴")
    elif cheaper == "ONEWAY":
        print("표시 가격 기준: 편도 조합이 더 저렴")
    elif cheaper == "SAME":
        print("표시 가격 기준: 동일")
    else:
        print("비교할 데이터 부족")

    # 4. 수하물 확인
    print("\n[수하물 확인]")
    print("위탁수하물 15kg 포함 여부: 미검증")
    print("※ 표시 가격은 수하물 포함 최종 결제금액이 아닐 수 있음")

    # 5. 위탁수하물 검증 최저가
    print("\n[위탁수하물 검증 최저가]")

    verified_roundtrip = result.get("verified_roundtrip")
    verified_oneway = result.get("verified_oneway")

    print(
        "왕복:",
        format_price(
            verified_roundtrip["price"] if verified_roundtrip else None
        ),
    )

    print(
        "편도 조합:",
        format_price(
            verified_oneway["price"] if verified_oneway else None
        ),
    )

    print("=" * 55)


def print_flight_candidates(result: dict, limit: int = 3):
    """왕복·편도 후보 항공편을 가격순으로 출력한다."""

    candidates = result.get("candidates", {})

    for category, label in [
        ("roundtrip", "왕복"),
        ("outbound", "편도 출국"),
        ("inbound", "편도 귀국"),
    ]:
        print(f"\n[{label} 후보 TOP {limit}]")

        flights = candidates.get(category, [])

        if not flights:
            print("후보 없음")
            continue

        for index, flight in enumerate(flights[:limit], 1):
            segments = flight.get("flights", [])

            if not segments:
                continue

            segment = segments[0]

            print(
                f"{index}.",
                segment.get("airline"),
                segment.get("departure_airport", {}).get("time"),
                format_price(flight.get("price")),
            )
