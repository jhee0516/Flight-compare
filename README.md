# Flight Compare

여행 조건에 맞는 직항 항공권을 검색하고, **왕복 항공권과 출국·귀국 편도 조합의 표시 가격을 비교**하는 개인용 Python 프로젝트입니다.

SerpApi의 Google Flights 검색 결과를 사용합니다. 웹 화면 없이 터미널에서 결과를 확인할 수 있으며, Streamlit 화면은 선택적으로 사용할 수 있습니다.

## 주요 기능

- 출발·도착 공항, 날짜, 성인 인원에 따른 항공권 조회
- 출국·귀국 출발 시간 필터링
- 왕복 항공권과 편도 조합의 전체 인원 표시 가격 및 1인당 환산 가격 비교
- 왕복·편도 출국·편도 귀국 후보를 가격순으로 정렬하고 상위 후보 출력
- 편도 상위 후보의 예약처별 가격 및 위탁수하물 안내 추가 조회

## 실행 환경 준비

Python 3.10 이상을 사용합니다. 아래 명령은 Windows PowerShell 기준이며, 프로젝트 루트에서 실행합니다.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install serpapi python-dotenv
```

프로젝트 루트에 `.env` 파일을 만들고 SerpApi 키를 입력합니다.

```dotenv
SERPAPI_KEY=your_serpapi_key
```

`.env`는 `.gitignore`에 포함되어 있습니다. 실제 API 키는 코드나 README에 작성하지 않습니다.

## 터미널에서 사용하기

```powershell
.\.venv\Scripts\python.exe main.py
```

현재 `main.py`에는 다음 조건이 설정되어 있습니다.

| 항목 | 현재 설정 |
| --- | --- |
| 노선 | 인천(ICN) ↔ 나리타(NRT) |
| 출국일 | 2026-12-11 |
| 귀국일 | 2026-12-14 |
| 인원 | 성인 3명 |
| 경유 여부 | 직항 |
| 출국 출발 시간 | 00:00~10:30 |
| 귀국 출발 시간 | 09:30~15:00 |
| 왕복 귀국편 조회 대상 | 가격순 출국 후보 최대 3개 |
| 예약처·수하물 추가 조회 | 출국·귀국 편도 후보 각각 상위 1개 |

날짜와 인원은 `main.py`의 `departure_date`, `return_date`, `adults`를 변경합니다. 예약처·수하물 추가 조회를 생략하려면 `inspect_baggage = False`로 설정합니다.

현재 명령행 인자 입력은 지원하지 않습니다. 공항이나 시간 조건을 바꾸려면 `compare_real_flights()` 호출에 인자를 지정합니다. 아래는 설정 예시이며, 실제 조회를 실행합니다.

```python
result = compare_real_flights(
    origin="ICN",
    destination="NRT",
    departure_date="2026-12-11",
    return_date="2026-12-14",
    adults=3,
    max_departures=3,
    outbound_start="00:00",
    outbound_end="10:30",
    inbound_start="09:30",
    inbound_end="15:00",
)
```

노선을 변경할 때는 `main.py` 아래쪽의 `inspect_top_candidates()` 호출 두 곳에 있는 공항도 출국·귀국 방향에 맞춰 함께 변경해야 합니다. 터미널 보고서의 시간 조건 안내 문구는 현재 고정되어 있으므로, 시간을 변경했다면 실제 호출 인자를 기준으로 확인합니다.

실행 결과에는 왕복 표시 가격, 편도 출국·귀국 가격과 합계, 더 저렴한 방식, 후보 항공편, 예약처·수하물 조회 결과가 출력됩니다. 현재 CSV 저장이나 자동 예약 기능은 없습니다.

## 결과 해석과 현재 한계

- 가격은 검색 시점의 **표시 가격**입니다. 실제 예약 가능 여부와 최종 결제금액은 예약처에서 확인해야 합니다.
- 전체 인원 가격은 API 응답의 `price`를 기준으로 사용하고, 인원수로 나누어 1인당 가격을 계산합니다. 예약처의 인원·요금 표시와 일치하는지 확인이 필요합니다.
- 왕복 검색은 선택한 출국 후보에 대해서만 귀국편을 조회합니다. `max_departures`를 늘리면 비교 범위와 API 호출 수가 늘어나며, 전체 항공권 중 최저가를 보장하지 않습니다.
- 수하물 상태는 예약 옵션의 안내 문구를 분류한 결과입니다. `INCLUDED`도 모든 승객에게 위탁수하물 1개·15kg 이상이 보장된다는 뜻은 아닙니다.
- 현재 실행 경로는 수하물 검증 후보를 빈 목록으로 전달하므로, 보고서의 **위탁수하물 검증 최저가**는 확인 불가로 표시됩니다. 예약 옵션 추가 조회 결과가 이 항목에 자동 반영되지는 않습니다.
- API 호출에는 사용량이 발생합니다. 일부 테스트도 외부 API를 실제 호출하므로 전체 테스트 실행 전 코드를 확인합니다.

| 수하물 상태 | 의미 |
| --- | --- |
| `INCLUDED` | 안내 문구를 기준으로 무료 위탁수하물 15kg 이상 포함으로 분류 |
| `WEIGHT_UNKNOWN` | 무료 위탁수하물 안내가 있으나 무게를 확인하지 못함 |
| `EXTRA_FEE` | 위탁수하물 안내가 있으나 무료 포함으로 판단하지 못함 |
| `UNKNOWN` | 정보 부족 등으로 확인하지 못함 |

## 선택 사항: Streamlit 화면

입력 화면이 필요할 때만 실행합니다.

```powershell
.\.venv\Scripts\python.exe -m pip install streamlit
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

화면에서 공항·날짜·인원을 선택하고 상세 시간 조건과 예약처·수하물 조회 여부를 설정할 수 있습니다. 현재 왕복·편도 선택과 관계없이 두 방식의 가격을 함께 조회하며, 선택값은 후보 목록의 기본 펼침 항목에 반영됩니다.

## 프로젝트 구조

```text
flight-compare/
├── main.py                         # 터미널 실행 진입점
├── streamlit_app.py                # 선택적 웹 화면과 결과 표시
├── app/
│   ├── providers/serpapi_provider.py # 항공편·예약 옵션 API 호출
│   ├── flight_search_service.py    # 검색과 후보 수집
│   ├── flight_filter.py            # 출발 시간 필터
│   ├── flight_compare_service.py   # 왕복·편도 표시 가격 비교
│   ├── flight_report_service.py    # 터미널 보고서
│   ├── flight_baggage_service.py   # 후보별 예약 옵션 조회
│   ├── baggage_service.py          # 수하물 안내 문구 분류
│   ├── verified_flight_compare.py # 수하물 검증 후보 비교
│   ├── provider_price_compare.py  # 예약처별 편도 가격 조합 비교
│   ├── airports.py                # 공항 목록
│   └── flight_ui.py               # Streamlit 스타일과 입력 화면
├── assets/                        # 화면용 이미지
└── tests/                         # 단위 테스트와 API 호출 테스트
```

`app/gemini_service.py`와 관련 연결 테스트는 별도로 존재하며, 기본 항공권 검색 실행에는 사용하지 않습니다.

## 외부 API를 호출하지 않는 단위 테스트

```powershell
.\.venv\Scripts\python.exe -m pip install pytest
.\.venv\Scripts\python.exe -m pytest tests/test_flight_filter.py tests/test_flight_compare.py tests/test_baggage_service.py tests/test_booking_compare.py tests/test_provider_price_compare.py tests/test_verified_flight_compare.py
```

테스트 파일을 지정하지 않고 전체 실행하면 실제 API를 호출하는 테스트도 포함됩니다.
