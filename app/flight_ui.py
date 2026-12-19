"""Compact, lavender flight-search presentation."""

import streamlit as st
import base64
from pathlib import Path
from datetime import date, time
from app.airports import AIRPORTS


def render_natural_search():
    from app.natural_language_service import REQUIRED, extract_conditions

    with st.form("natural_query", clear_on_submit=True):
        query = st.text_input("여행 조건을 문장으로 입력하세요",
                              placeholder="내년 2월 10일 인천에서 오사카 4박, 성인 3명")
        apply = st.form_submit_button("조건 적용")
        reset = st.form_submit_button("대화 초기화")
    if reset:
        st.session_state.pop("conditions", None)
    previous = st.session_state.get("conditions")
    if apply and query.strip():
        try:
            with st.spinner("여행 조건을 확인하고 있습니다…"):
                current = extract_conditions(query, previous)
        except (RuntimeError, ValueError) as exc:
            st.error(str(exc))
        else:
            st.session_state.conditions = previous = current
            if all(getattr(current, k) is not None for k in REQUIRED):
                values = current.model_dump(exclude_none=True, exclude={"unsupported"})
                for direction in ("outbound", "inbound"):
                    values.setdefault(direction + "_start", time.min)
                    values.setdefault(direction + "_end", time(23, 59))
                values.setdefault("inspect_baggage", False)
                st.session_state.update(values)
                st.success("아래 조건을 확인한 뒤 항공권 검색을 눌러 주세요.")
    if previous:
        missing = [label for k, label in REQUIRED.items() if getattr(previous, k) is None]
        if missing:
            st.info(", ".join(missing) + " 정보를 추가로 알려 주세요. 아직 검색 폼에 반영되지 않았습니다.")
        st.caption("후속 입력은 마지막 자연어 조건을 기준으로 합니다. 대화 초기화 시 검색 폼은 유지됩니다.")


def render_search(airport_options):
    apply_theme()
    render_header()
    render_natural_search()
    with st.form("flight_search", border=False):
        st.radio("여정 유형", ["⇄  왕복", "→  편도"], horizontal=True, label_visibility="collapsed", key="trip_preference")
        left, right = st.columns(2, gap="small")
        with left:
            origin = st.selectbox("♧  출발지", airport_options, index=airport_options.index("ICN"), format_func=compact_airport, key="origin")
        with right:
            destination = st.selectbox("♧  도착지", airport_options, index=airport_options.index("NRT"), format_func=compact_airport, key="destination")
        left, right = st.columns(2, gap="small")
        with left:
            departure_date = st.date_input("▢  가는 날", value=date(2026, 12, 11), format="YYYY-MM-DD", key="departure_date")
        with right:
            return_date = st.date_input("▢  오는 날", value=date(2026, 12, 14), format="YYYY-MM-DD", key="return_date")
        adults = st.selectbox("♙  성인", range(1, 10), format_func=lambda n: f"{n}명", key="adults")
        with st.expander("상세 검색 옵션"):
            st.caption("왕복과 출국·귀국 편도 조합의 가격을 함께 비교합니다.")
            left, right = st.columns(2)
            with left:
                outbound_start = st.time_input("출국 시작 시간", value=time(0, 0), key="outbound_start")
                outbound_end = st.time_input("출국 종료 시간", value=time(10, 30), key="outbound_end")
            with right:
                inbound_start = st.time_input("귀국 시작 시간", value=time(9, 30), key="inbound_start")
                inbound_end = st.time_input("귀국 종료 시간", value=time(15, 0), key="inbound_end")
            max_departures = st.slider("왕복 출국편 상세 조회 개수", 1, 5, 3)
            inspect_baggage = st.checkbox("예약처별 가격 및 수하물 상세 조회", value=False, key="inspect_baggage")
        submitted = st.form_submit_button("⌕  항공권 검색", type="primary", use_container_width=True)
    return (origin, destination, departure_date, return_date, adults,
            outbound_start, outbound_end, inbound_start, inbound_end,
            max_departures, inspect_baggage, submitted)


def compact_airport(code):
    names = {"ICN": "인천", "NRT": "나리타"}
    for _, city, _, airport_code in AIRPORTS:
        if airport_code == code:
            return f"{code}  {names.get(code, city)}"
    return code


def apply_theme():
    st.markdown("""<style>
    :root { --ink:#202b50; --accent:#889beb; }
    [data-testid="stAppViewContainer"] { background:radial-gradient(ellipse at 25% 10%,#fafaff 0,#f0efff 65%,#e9eaff 100%); color:var(--ink); }
    [data-testid="stHeader"], footer { display:none; }
    .stMainBlockContainer { max-width:480px; margin:50px auto; padding:0 22px 24px; background:linear-gradient(135deg,#ffffff,#f9faff); border:1px solid #fff; border-radius:24px; box-shadow:0 16px 45px #7d82c229; }
    .brand { margin:0 -22px; padding:17px 22px; border-bottom:1px solid #eff0fb; display:flex; align-items:center; gap:9px; font-size:16px; font-weight:800; letter-spacing:-.6px; }
    .brand .plane { color:#8b9ef2; font-size:29px; line-height:1; }
    .brand .moon { margin-left:auto; border-radius:50%; background:#eff0ff; padding:3px 8px; color:#56618c; font-size:19px; }
    .hero { position:relative; padding:26px 0 18px; min-height:115px; }
    .hero h1 { font-size:26px; letter-spacing:-1.4px; line-height:1.3; margin:0 0 7px; padding:0; color:#202b50; font-weight:850; }
    .hero h1 span { color:#8498e9; }
    .hero p { font-size:11px; color:#858aa5; margin:0; letter-spacing:-.45px; }
    .crew { position:absolute; width:142px; right:-5px; bottom:8px; filter:drop-shadow(0 3px 2px #a0a9d32b); }
    .hero-plane { position:absolute; width:44px; height:30px; right:125px; top:9px; }
    [data-testid="stForm"] { padding:14px; border-radius:18px; background:#fff; box-shadow:0 8px 24px #777fb51a; }
    [data-testid="stVerticalBlock"] { gap:10px; }
    [data-testid="stWidgetLabel"] p { font-size:11px; font-weight:600; color:#657094; }
    [data-baseweb="select"] > div, [data-baseweb="input"] { background:#fdfdff; border:1px solid #ecedf8; border-radius:10px; min-height:41px; box-shadow:none; }
    [data-baseweb="select"] span, input { color:#29355b !important; font-size:13px !important; font-weight:600 !important; }
    .st-key-trip_preference [role="radiogroup"] { background:#f0f1fd; border-radius:999px; padding:0 !important; display:flex; flex-direction:row; gap:0 !important; width:62%; max-width:240px; min-width:178px; overflow:hidden; }
    .st-key-trip_preference label[data-baseweb="radio"] { flex:1 1 0; min-width:0; margin:0 !important; height:29px; justify-content:center; padding:0 10px !important; border-radius:999px; cursor:pointer; transition:background .15s; }
    .st-key-trip_preference label[data-baseweb="radio"]:has(input:checked) { background:linear-gradient(110deg,#98adee,#889ce6); box-shadow:0 2px 5px #879ce61a; }
    .st-key-trip_preference label:has(input:checked) p { color:#fff !important; }
    .st-key-trip_preference label[data-baseweb="radio"] > div:first-child { position:absolute; opacity:0; width:0; height:0; overflow:hidden; }
    .st-key-trip_preference label[data-baseweb="radio"] > div:last-child { padding:0 !important; margin:0 !important; }
    .st-key-trip_preference p { font-size:12px !important; line-height:29px !important; color:#8c93b5; font-weight:600; white-space:nowrap; }
    .st-key-trip_preference label:has(input:focus-visible) { outline:2px solid #637bd1; outline-offset:-2px; }
    [data-testid="stFormSubmitButton"] button { border:0; border-radius:22px; background:linear-gradient(110deg,#99adee,#8294e7); min-height:38px; color:white; box-shadow:0 4px 10px #889bea20; }
    [data-testid="stFormSubmitButton"] button:hover { background:#7e91e1; color:white; }
    [data-testid="stExpander"] { border:0; background:#f8f9ff; border-radius:10px; }
    [data-testid="stExpander"] summary { font-size:11px; color:#8790ad; padding:5px 9px; min-height:27px; }
    @media(max-width:600px) {
      .stMainBlockContainer { max-width:calc(100% - 32px); margin:34px auto; padding:0 16px 18px; }
      .brand { margin:0 -16px; padding:14px 20px; }
      [data-testid="stHorizontalBlock"] { flex-wrap:nowrap !important; gap:10px; }
      [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { min-width:0 !important; width:calc(50% - 5px) !important; flex:1 1 0 !important; }
      .hero h1 { font-size:24px; }
      .crew { width:124px; right:-7px; }
      .hero p { font-size:10px; }
      [data-testid="stForm"] { padding:12px; }
    }
    </style>""", unsafe_allow_html=True)


def render_header():
    crew_image = _crew_image()
    st.markdown(f'''<div class="brand"><span class="plane">&#9992;</span> Flight Compare <span class="moon" title="Flight Compare">☾</span></div>
    <div class="hero"><h1>항공권 <span>가격 비교</span></h1><p>원하는 일정의 항공권을 한눈에 비교해보세요.</p>
    <svg class="hero-plane" viewBox="0 0 50 35" aria-hidden="true"><path d="M2 32Q31 17 20 10" fill="none" stroke="#b4bff1" stroke-dasharray="2 3"/><path d="M23 9L46 3 32 18 31 10 23 9M31 10L46 3" fill="#f2f4ff" stroke="#91a2ed" stroke-width="1.6"/></svg>
    {crew_image}</div>''', unsafe_allow_html=True)


@st.cache_data
def _crew_image():
    asset = Path(__file__).resolve().parent.parent / "assets" / "flight-crew.png"
    if not asset.is_file():
        return ""
    encoded = base64.b64encode(asset.read_bytes()).decode("ascii")
    return f'<img class="crew" src="data:image/png;base64,{encoded}" alt="Flight crew">'
