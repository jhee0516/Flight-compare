
from dotenv import load_dotenv

from app.flight_search_service import compare_real_flights
from app.flight_report_service import (
    print_flight_report,
    print_flight_candidates,
)
from app.verified_flight_compare import build_verified_comparison
from app.flight_baggage_service import inspect_top_candidates


def print_baggage_inspection(label: str, results: list):
    """예약처별 수하물 조회 결과 출력."""

    print(f"\n[{label} 수하물 상세 조회]")

    if not results:
        print("조회 가능한 예약 옵션 없음")
        return

    for result in results:
        print("항공편 표시 가격:", result.get("flight_price"))

        options = result.get("booking_options", [])

        if not options:
            print("예약처 정보 없음")
            continue

        for option in options:
            print(
                "- 예약처:",
                option.get("provider"),
                "| 가격:",
                option.get("price"),
                "| 수하물:",
                option.get("baggage_status"),
            )


def main():
    load_dotenv()

    adults = 3
    departure_date = "2027-01-15"
    return_date = "2027-01-18"

    # False: 기존 항공권 가격 검색만 실행
    # True: 편도 출국·귀국 상위 1개씩 예약 옵션 추가 조회
    inspect_baggage = True

    result = compare_real_flights(
        departure_date=departure_date,
        return_date=return_date,
        adults=adults,
        max_departures=3,
    )

    result = build_verified_comparison(
        comparison=result,
        roundtrip_candidates=[],
        oneway_candidates=[],
    )

    print_flight_report(result, adults=adults)
    print_flight_candidates(result, limit=3)

    if not inspect_baggage:
        print("\n수하물 상세 조회 생략")
        return

    candidates = result.get("candidates", {})

    outbound_results = inspect_top_candidates(
        candidates=candidates.get("outbound", []),
        origin="ICN",
        destination="NRT",
        departure_date=departure_date,
        adults=adults,
        limit=1,
    )

    inbound_results = inspect_top_candidates(
        candidates=candidates.get("inbound", []),
        origin="NRT",
        destination="ICN",
        departure_date=return_date,
        adults=adults,
        limit=1,
    )

    print_baggage_inspection("출국", outbound_results)
    print_baggage_inspection("귀국", inbound_results)


if __name__ == "__main__":
    main()
