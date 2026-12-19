
from datetime import date, time

import streamlit as st
from dotenv import load_dotenv

from app.airports import (
    get_airport_options,
    format_airport,
)
from app.flight_search_service import compare_real_flights
from app.verified_flight_compare import build_verified_comparison
from app.flight_baggage_service import inspect_top_candidates
from app.provider_price_compare import compare_provider_prices

load_dotenv()

st.set_page_config(
    page_title="Flight Compare",
    page_icon="✈️",
    layout="centered",
)


def won(value):
    if (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
    ):
        return f"{value:,.0f}원"
    return "확인 불가"


def flight_info(flight):
    if not isinstance(flight, dict):
        return "-", "-"

    segments = flight.get("flights") or []
    if not segments:
        return "-", "-"

    segment = segments[0]
    airline = segment.get("airline") or "-"
    departure_time = (
        (segment.get("departure_airport") or {}).get("time")
        or "-"
    )

    return airline, departure_time


def show_candidates(result):
    st.subheader("항공편 후보 TOP 3")

    candidates = result.get("candidates", {})

    for category, label in [
        ("roundtrip", "왕복"),
        ("outbound", "편도 출국"),
        ("inbound", "편도 귀국"),
    ]:
        with st.expander(label, expanded=(category == ("outbound" if st.session_state.get("trip_preference", "").startswith("→") else "roundtrip"))):
            rows = []

            for flight in candidates.get(category, [])[:3]:
                if category == "roundtrip":
                    out_airline, out_time = flight_info(
                        flight.get("outbound")
                    )
                    in_airline, in_time = flight_info(
                        flight.get("inbound")
                    )

                    rows.append({
                        "출국 항공사": out_airline,
                        "출국 시간": out_time,
                        "귀국 항공사": in_airline,
                        "귀국 시간": in_time,
                        "전체 인원 표시 가격": won(
                            flight.get("price")
                        ),
                    })
                else:
                    airline, departure_time = flight_info(flight)

                    rows.append({
                        "항공사": airline,
                        "출발 시간": departure_time,
                        "전체 인원 표시 가격": won(
                            flight.get("price")
                        ),
                    })

            if rows:
                st.dataframe(
                    rows,
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.info("조건에 맞는 항공편이 없습니다.")


def show_booking_options(label, inspection_results):
    st.subheader(f"{label} 예약처별 가격")

    rows = []

    for inspection in inspection_results:
        for option in inspection.get("booking_options", []):
            rows.append({
                "예약처": option.get("provider") or "-",
                "전체 인원 표시 가격": option.get("price"),
                "수하물 상태": option.get(
                    "baggage_status", "UNKNOWN"
                ),
            })

    rows.sort(
        key=lambda row: (
            row["전체 인원 표시 가격"]
            if isinstance(
                row["전체 인원 표시 가격"], (int, float)
            )
            and not isinstance(
                row["전체 인원 표시 가격"], bool
            )
            else float("inf")
        )
    )

    if rows:
        st.dataframe(
            rows,
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("예약처 정보가 없습니다.")


def show_comparison(result, adults, provider_comparison=None):
    st.subheader("가격 비교")

    roundtrip_total = result.get("roundtrip_total")
    oneway_total = result.get("oneway_total")

    provider_total = (
        provider_comparison.get("total")
        if provider_comparison else None
    )

    columns = st.columns(3)

    for column, label, total in [
        (columns[0], "왕복 항공권", roundtrip_total),
        (columns[1], "편도 조합", oneway_total),
        (columns[2], "예약처별 조합", provider_total),
    ]:
        with column:
            st.metric(label, won(total))
            st.caption(
                f"1인당 {won(total / adults)}"
                if total is not None else "조회되지 않음"
            )

    roundtrip = result.get("roundtrip") or {}
    outbound = result.get("outbound") or {}
    inbound = result.get("inbound") or {}

    rt_out_airline, rt_out_time = flight_info(
        roundtrip.get("outbound")
    )
    rt_in_airline, rt_in_time = flight_info(
        roundtrip.get("inbound")
    )

    out_airline, out_time = flight_info(outbound)
    in_airline, in_time = flight_info(inbound)

    provider_out = (
        provider_comparison.get("outbound") or {}
        if provider_comparison else {}
    )
    provider_in = (
        provider_comparison.get("inbound") or {}
        if provider_comparison else {}
    )

    rows = [
        {
            "구분": "왕복",
            "전체 인원 가격": won(roundtrip_total),
            "출국 항공사": rt_out_airline,
            "출국 시간": rt_out_time,
            "귀국 항공사": rt_in_airline,
            "귀국 시간": rt_in_time,
            "예약처": "미확인",
        },
        {
            "구분": "편도 조합",
            "전체 인원 가격": won(oneway_total),
            "출국 항공사": out_airline,
            "출국 시간": out_time,
            "귀국 항공사": in_airline,
            "귀국 시간": in_time,
            "예약처": "미확인",
        },
        {
            "구분": "예약처별 조합",
            "전체 인원 가격": won(provider_total),
            "출국 항공사": (
                out_airline if provider_total is not None else "-"
            ),
            "출국 시간": (
                out_time if provider_total is not None else "-"
            ),
            "귀국 항공사": (
                in_airline if provider_total is not None else "-"
            ),
            "귀국 시간": (
                in_time if provider_total is not None else "-"
            ),
            "예약처": (
                f"{provider_out.get('provider', '-')} / "
                f"{provider_in.get('provider', '-')}"
                if provider_total is not None else "-"
            ),
        },
    ]

    st.dataframe(
        rows,
        use_container_width=True,
        hide_index=True,
    )

    prices = [
        (label, total)
        for label, total in [
            ("왕복", roundtrip_total),
            ("편도 조합", oneway_total),
            ("예약처별 조합", provider_total),
        ]
        if isinstance(total, (int, float))
        and not isinstance(total, bool)
        and total > 0
    ]

    if prices:
        prices.sort(key=lambda item: item[1])
        cheapest = prices[0]
        if st.session_state.get("conditions") and len(prices) > 1:
            gap = prices[1][1] - cheapest[1]
            if gap:
                st.success(f"가격 기준 추천은 {cheapest[0]}입니다. {prices[1][0]}보다 전체 {won(gap)} 저렴합니다.")
            else:
                st.info("최저 표시 가격이 같은 조합이 있습니다.")

        st.info(
            f"조회된 표시 가격 기준 최저가: "
            f"{cheapest[0]} · {won(cheapest[1])} "
            f"(1인당 {won(cheapest[1] / adults)})"
        )

    st.warning(
        "위탁수하물 15kg 포함 여부, 실제 예약 가능 여부 및 "
        "최종 결제금액은 검증되지 않았습니다."
    )


# -------------------------
# 화면 시작
# -------------------------

from app.flight_ui import render_search

(origin, destination, departure_date, return_date, adults,
 outbound_start, outbound_end, inbound_start, inbound_end,
 max_departures, inspect_baggage, submitted) = render_search(get_airport_options())


if submitted:

    if origin == destination:
        st.error("출발 공항과 도착 공항을 다르게 선택해 주세요.")
        st.stop()

    if return_date <= departure_date:
        st.error("귀국 날짜는 출국 날짜보다 늦어야 합니다.")
        st.stop()

    if outbound_start > outbound_end:
        st.error("출국 시작 시간이 종료 시간보다 늦습니다.")
        st.stop()

    if inbound_start > inbound_end:
        st.error("귀국 시작 시간이 종료 시간보다 늦습니다.")
        st.stop()

    try:
        with st.spinner("항공권을 검색하고 있습니다..."):

            result = compare_real_flights(
                departure_date=departure_date.isoformat(),
                return_date=return_date.isoformat(),
                adults=int(adults),
                max_departures=max_departures,
                origin=origin,
                destination=destination,
                outbound_start=outbound_start.strftime("%H:%M"),
                outbound_end=outbound_end.strftime("%H:%M"),
                inbound_start=inbound_start.strftime("%H:%M"),
                inbound_end=inbound_end.strftime("%H:%M"),
            )

            result = build_verified_comparison(
                comparison=result,
                roundtrip_candidates=[],
                oneway_candidates=[],
            )

        provider_comparison = None
        outbound_results = []
        inbound_results = []

        if inspect_baggage:
            candidates = result.get("candidates", {})

            with st.spinner("예약처별 가격을 조회하고 있습니다..."):

                outbound_results = inspect_top_candidates(
                    candidates=candidates.get("outbound", []),
                    origin=origin,
                    destination=destination,
                    departure_date=departure_date.isoformat(),
                    adults=int(adults),
                    limit=1,
                )

                inbound_results = inspect_top_candidates(
                    candidates=candidates.get("inbound", []),
                    origin=destination,
                    destination=origin,
                    departure_date=return_date.isoformat(),
                    adults=int(adults),
                    limit=1,
                )

            provider_comparison = compare_provider_prices(
                outbound_results=outbound_results,
                inbound_results=inbound_results,
                adults=int(adults),
            )

        st.success("항공권 검색 완료")

        st.write(
            f"**{format_airport(origin)} → "
            f"{format_airport(destination)}**"
        )

        st.caption(
            f"{departure_date} ~ {return_date} "
            f"· 성인 {adults}명 · 직항"
        )

        show_comparison(
            result=result,
            adults=int(adults),
            provider_comparison=provider_comparison,
        )

        show_candidates(result)

        if inspect_baggage:
            show_booking_options("출국", outbound_results)
            show_booking_options("귀국", inbound_results)

            st.caption(
                "UNKNOWN: 확인 불가 / "
                "WEIGHT_UNKNOWN: 무료 위탁수하물 안내는 있으나 "
                "무게 확인 불가 / "
                "INCLUDED: 제공된 정보에서 수하물 포함으로 분류됨. "
                "승객 각각의 수하물 조건은 별도 검증이 필요합니다."
            )

    except Exception:
        st.error("검색에 실패했습니다. 조건과 API 설정을 확인해 주세요.")
