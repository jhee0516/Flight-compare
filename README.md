# Flight Compare

**같은 일정이라면 왕복 항공권 한 장과 편도 두 장 중 어느 쪽이 더 저렴할까?**

Flight Compare는 한국어로 입력한 여행 일정에서 검색 조건을 추출하고, 직항 왕복 항공권과 출국·귀국 편도 조합의 표시 가격을 비교합니다. Gemini가 해석한 조건을 사용자가 확인한 뒤 검색하면, Python이 SerpApi의 Google Flights 조회 결과로 전체 인원 총액과 1인당 가격을 계산합니다.

[실행 방법](#실행-방법) · [검색 흐름](#검색-흐름) · [테스트](#테스트) · [결과 해석과 한계](#결과-해석과-한계)

## 사용 예시

> 2027년 2월 10일 인천에서 오사카 4박 성인 3명

**조건 적용**을 누르면 인천(ICN)에서 간사이(KIX)로 가는 2월 10일 출국, 14일 귀국 일정이 검색 폼에 채워집니다. 공항과 날짜를 확인하고 **항공권 검색**을 누릅니다.

| 이전 실시간 조회 결과 | 성인 3명 총액 |
| --- | ---: |
| 왕복 항공권 | **1,017,078원** |
| 출국·귀국 편도 조합 | 1,017,079원 |

이 예시에서는 왕복이 **1원** 저렴했습니다. 왕복 출국 후보 1개에 대해 귀국편을 조회했고, 예약처·수하물 상세 조회는 생략했습니다. 가격은 조회 시점과 후보 범위에 따라 달라집니다.

<details>
<summary>Streamlit 첫 화면 보기 · 조건 적용 전</summary>

<img src="docs/flight-compare.png" width="400" alt="여행 조건 입력창과 출발지, 도착지, 날짜, 성인 인원 및 상세 검색 옵션이 있는 Flight Compare 첫 화면">

</details>

## 검색 흐름

```mermaid
flowchart TD
    A["한국어 여행 요청"] --> B["Gemini · 검색 조건 추출"]
    B --> C["Pydantic 및 Python · 조건 검증"]
    C -->|필수 항목 누락| D["누락 항목 안내 및 후속 입력"]
    D --> B
    C -->|조건 충족| E["Streamlit · 검색 폼 확인 및 수정"]
    F["수동 입력"] --> E
    E -->|항공권 검색| G["SerpApi · Google Flights 직항 조회"]
    G --> H["왕복 · 출국 후보별 귀국편 조회"]
    G --> I["편도 · 출국편과 귀국편 각각 조회"]
    I -->|상세 조회 선택| J["예약처별 가격 및 수하물 안내 확인"]
    H --> K["Python · 총액과 1인당 가격 비교"]
    I --> K
    J --> K
```

- **후속 질문** — 인원을 빠뜨렸다면 “성인 3명이야”처럼 이어서 입력할 수 있습니다. 같은 세션의 이전 자연어 조건을 활용하며, 폼에서 직접 바꾼 값은 대화에 반영되지 않습니다. **대화 초기화**는 대화 기록만 지우고 폼은 유지합니다.
- **조건 검증** — 공항 목록, 출발지와 도착지 중복, 과거 날짜, 출국·귀국 순서, 시간 범위와 성인 인원(1~9명)을 검사합니다. 조건이 불완전하거나 잘못되면 기존 폼을 유지합니다.
- **조회 범위 조절** — 출국 시간에 맞는 왕복 후보를 가격순으로 정렬하고 귀국편 조회용 토큰이 있는 후보를 최대 `max_departures`개 선택합니다. 기본값은 3개입니다.
- **추천 기준** — 자연어 검색에서 유효한 가격이 두 개 이상이면 최저가와 차순위의 총액 차이를 표시합니다. 최저가가 같으면 동률로 안내합니다.

## 실행 방법

Python 3.11 이상을 사용합니다. 아래 명령은 Windows PowerShell 기준이며, 프로젝트 루트에서 실행합니다.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

프로젝트 루트에 `.env` 파일을 만들고 SerpApi 키를 입력합니다.

```dotenv
SERPAPI_KEY=your_serpapi_key
# 자연어 입력을 사용할 때만 필요
GEMINI_API_KEY=your_gemini_key
# 생략하면 아래 모델 사용
GEMINI_MODEL=gemini-3.5-flash-lite
```

`.env`는 `.gitignore`에 포함되어 있습니다. 실제 API 키는 코드나 README에 작성하지 않습니다.

### 웹에서 검색하기

```powershell
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py --server.address 127.0.0.1 --server.port 8502
```

터미널을 열어 둔 상태에서 [http://127.0.0.1:8502](http://127.0.0.1:8502/)에 접속합니다. 종료할 때는 터미널에서 `Ctrl+C`를 누릅니다.

- **자연어 입력**은 성인 직항 왕복 일정에 사용할 수 있습니다. 새 대화에서 시간을 생략하면 현지 00:00~23:59로 설정되고, 수하물 상세 조회는 기본적으로 꺼져 있습니다. 상대 날짜는 서버 날짜를 기준으로 해석합니다.
- **수동 입력**은 Gemini 키 없이 사용할 수 있습니다. 초기 날짜는 고정되어 있으므로 검색 전에 미래 일정으로 변경하세요. 왕복·편도 선택은 먼저 펼쳐지는 후보 목록을 정하며, 두 방식의 가격은 항상 함께 조회합니다.
- **API 사용** — 조건 적용 시 입력 문장과 이전 자연어 조건이 Gemini로 전송됩니다. 개인정보나 키를 입력하지 마세요. 항공권 검색 시 SerpApi 사용량이 발생하고, 상세 조회를 켜면 출국·귀국 편도 상위 후보 각각 1개의 예약 옵션을 추가로 조회합니다.

<details>
<summary>터미널에서 실행하기 · 기본 일정과 설정 변경 방법</summary>

```powershell
.\.venv\Scripts\python.exe main.py
```

실행 전에 `main.py`의 고정 날짜를 확인하고 필요한 경우 미래 일정으로 변경하세요.

| 항목 | 현재 설정 |
| --- | --- |
| 노선 | 인천(ICN) ↔ 나리타(NRT) |
| 출국일 | 2027-01-15 |
| 귀국일 | 2027-01-18 |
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
    departure_date="2027-01-15",
    return_date="2027-01-18",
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

</details>

## 기술 스택과 코드 구성

| 역할 | 기술 | 주요 코드 |
| --- | --- | --- |
| 검색 화면과 세션 관리 | Streamlit | [streamlit_app.py](streamlit_app.py), [flight_ui.py](app/flight_ui.py) |
| 자연어 해석과 검증 | Google Gen AI SDK, Pydantic | [gemini_service.py](app/gemini_service.py), [natural_language_service.py](app/natural_language_service.py) |
| 직항 조회와 시간 필터 | SerpApi, Python | [serpapi_provider.py](app/providers/serpapi_provider.py), [flight_search_service.py](app/flight_search_service.py), [flight_filter.py](app/flight_filter.py) |
| 항공권·예약처 가격 비교 | Python | [flight_compare_service.py](app/flight_compare_service.py), [provider_price_compare.py](app/provider_price_compare.py) |
| 수하물 안내 분류 | Python 정규식 | [baggage_service.py](app/baggage_service.py), [flight_baggage_service.py](app/flight_baggage_service.py) |
| 기능 검증 | pytest, Streamlit AppTest | [테스트 코드](tests/) |

## 테스트

| 검증 범위 | 확인 결과 |
| --- | --- |
| 조건 검증, 후속 입력, 검색 연계, 예외 메시지, 가격 비교와 수하물 분류 | 오프라인 테스트 **22개 통과** |
| Gemini 연결과 한국어 후속 질의 | 이전 실시간 테스트 **2개 통과** |

외부 API 없이 검증하려면 다음 명령을 실행합니다.

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_natural_language.py tests/test_flight_filter.py tests/test_flight_compare.py tests/test_baggage_service.py tests/test_booking_compare.py tests/test_provider_price_compare.py tests/test_verified_flight_compare.py tests/test_top_candidates.py -q
```

실제 Gemini 키와 모델로 연결 및 후속 질의를 검증하려면 아래 명령을 실행합니다. API 사용량이 발생합니다.

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_gemini.py -q
```

전체 pytest 실행에는 실제 SerpApi 호출도 포함됩니다. 일부 기존 테스트에는 고정 일정이 있어 실행 시점에 과거 날짜가 될 수 있습니다.

## 결과 해석과 한계

- 가격은 검색 시점의 **표시 가격**입니다. 실제 예약 가능 여부와 최종 결제금액은 예약처에서 확인해야 합니다.
- 전체 인원 가격은 API 응답의 `price`를 기준으로 사용하고, 인원수로 나누어 1인당 가격을 계산합니다. 예약처의 인원·요금 표시와 일치하는지 확인이 필요합니다.
- 왕복 검색은 선택한 출국 후보에 대해서만 귀국편을 조회합니다. `max_departures`를 늘리면 비교 범위와 API 호출 수가 늘어나며, 전체 항공권 중 최저가를 보장하지 않습니다.
- 수하물 상태는 예약 옵션의 안내 문구를 분류한 결과입니다. `INCLUDED`도 모든 승객에게 위탁수하물 1개·15kg 이상이 보장된다는 뜻은 아닙니다.
- 현재 실행 경로는 수하물 검증 후보를 빈 목록으로 전달하므로, 보고서의 **위탁수하물 검증 최저가**는 확인 불가로 표시됩니다. 예약 옵션 추가 조회 결과가 이 항목에 자동 반영되지는 않습니다.

| 수하물 상태 | 의미 |
| --- | --- |
| `INCLUDED` | 안내 문구를 기준으로 무료 위탁수하물 15kg 이상 포함으로 분류 |
| `WEIGHT_UNKNOWN` | 무료 위탁수하물 안내가 있으나 무게를 확인하지 못함 |
| `EXTRA_FEE` | 위탁수하물 안내가 있으나 무료 포함으로 판단하지 못함 |
| `UNKNOWN` | 정보 부족 등으로 확인하지 못함 |
