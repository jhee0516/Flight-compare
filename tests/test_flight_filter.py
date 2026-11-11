from app.flight_filter import filter_flights_by_time


def test_filter_flights_by_time():

    flights = [
        {
            "price": 900000,
            "flights": [
                {
                    "airline": "EASTAR JET",
                    "departure_airport": {
                        "time": "2026-12-11 08:40"
                    }
                }
            ]
        },
        {
            "price": 850000,
            "flights": [
                {
                    "airline": "Air Seoul",
                    "departure_airport": {
                        "time": "2026-12-11 16:40"
                    }
                }
            ]
        }
    ]

    filtered = filter_flights_by_time(
        flights,
        end_time="10:30"
    )

    assert len(filtered) == 1
    assert filtered[0]["flights"][0]["airline"] == "EASTAR JET"

    print("\n필터링 성공:", filtered[0]["flights"][0]["airline"])      