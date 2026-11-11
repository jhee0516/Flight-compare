import os
import serpapi

from dotenv import load_dotenv

load_dotenv()

def search_flights(
    origin: str,
    destination: str,
    departure_date: str,
    return_date: str,
    adults: int = 1
)-> dict:
    """Google Flights 왕복 항공권의 출국편 후보를 조회"""

    client = serpapi.Client(
        api_key=os.environ["SERPAPI_KEY"]
    )

    results = client.search({
        "engine": "google_flights",
        "departure_id": origin,
        "arrival_id": destination,
        "outbound_date": departure_date,
        "return_date": return_date,
        "adults": adults,
        "currency": "KRW",
        "hi": "ko",
        "gl": "kr",
        "type": "1",  # 왕복
        "stops": "1", # 직항
    })

    return results.as_dict()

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

    client = serpapi.Client(
        api_key=os.environ["SERPAPI_KEY"]
    )

    results = client.search({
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

    data = results.as_dict()

    if data.get("error"):
        raise RuntimeError(data["error"])

    return data    

# 편도 항공권 검색
def search_oneway_flights(
    origin: str,
    destination: str,
    departure_date: str,
    adults: int = 3
) -> dict:
    """Google Flights 편도 항공권을 조회"""

    client = serpapi.Client(
        api_key=os.environ["SERPAPI_KEY"]
    )

    results = client.search({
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

    data = results.as_dict()

    if data.get("error"):
        raise RuntimeError(data["error"])

    return data


def search_booking_options(
    booking_token: str,
    origin: str,
    destination: str,
    departure_date: str,
    adults: int = 3
) -> dict:
    """선택한 항공편의 예약 옵션을 조회한다."""

    client = serpapi.Client(
        api_key=os.environ["SERPAPI_KEY"]
    )

    results = client.search({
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

    data = results.as_dict()

    if data.get("error"):
        raise RuntimeError(data["error"])

    return data

