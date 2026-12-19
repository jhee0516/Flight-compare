import os
import serpapi

from dotenv import load_dotenv

load_dotenv()

def _search(params):
    key = os.getenv("SERPAPI_KEY")
    if not key:
        raise RuntimeError("SERPAPI_KEY 설정을 확인해 주세요.")
    try:
        data = serpapi.Client(api_key=key).search(params).as_dict()
    except Exception:
        raise RuntimeError("항공편 조회 실패. 연결과 API 설정을 확인해 주세요.") from None
    if data.get("error"):
        raise RuntimeError("항공편 조회 실패. 검색 조건과 API 사용량을 확인해 주세요.")
    return data


def search_flights(
    origin: str,
    destination: str,
    departure_date: str,
    return_date: str,
    adults: int = 1
)-> dict:
    """Google Flights 왕복 항공권의 출국편 후보를 조회"""

    return _search({
        "engine": "google_flights",
        "departure_id": origin,
        "arrival_id": destination,
        "outbound_date": departure_date,
        "return_date": return_date,
        "adults": adults,
        "currency": "KRW",
        "hl": "ko",
        "gl": "kr",
        "type": "1",  # 왕복
        "stops": "1", # 직항
    })


# 선택한 출국편에 대한 귀국편 검색
def search_return_flights(
    departure_token: str,
    origin: str,
    destination: str,
    departure_date: str,
    return_date: str,
    adults: int = 3
) -> dict:
    """선택한 출국편을 기준으로 귀국편 및 왕복 조합을 조회한다."""

    return _search({
        "engine": "google_flights",
        "departure_id": origin,
        "arrival_id": destination,
        "outbound_date": departure_date,
        "return_date": return_date,
        "adults": adults,
        "currency": "KRW",
        "hl": "ko",
        "gl": "kr",
        "type": "1",
        "stops": "1",
        "departure_token": departure_token
    })


# 편도 항공권 검색
def search_oneway_flights(
    origin: str,
    destination: str,
    departure_date: str,
    adults: int = 3
) -> dict:
    """Google Flights 편도 항공권을 조회"""

    return _search({
        "engine": "google_flights",
        "departure_id": origin,
        "arrival_id": destination,
        "outbound_date": departure_date,
        "adults": adults,
        "currency": "KRW",
        "hl": "ko",
        "gl": "kr",
        "type": "2",
        "stops": "1"
    })



def search_booking_options(
    booking_token: str,
    origin: str,
    destination: str,
    departure_date: str,
    adults: int = 3
) -> dict:
    """선택한 항공편의 예약 옵션을 조회한다."""

    return _search({
        "engine": "google_flights",
        "departure_id": origin,
        "arrival_id": destination,
        "outbound_date": departure_date,
        "adults": adults,
        "currency": "KRW",
        "hl": "ko",
        "gl": "kr",
        "type": "2",
        "booking_token": booking_token
    })
