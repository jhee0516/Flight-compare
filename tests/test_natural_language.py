import json
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

from app import gemini_service, natural_language_service as nl
from app.providers import serpapi_provider as provider


TRIP = dict(origin="ICN", destination="KIX", departure_date="2030-02-10",
            return_date="2030-02-14", adults=3, outbound_start="06:00:00")


@pytest.mark.parametrize("bad", [
    {"origin": "XXX"}, {"destination": "ICN"}, {"adults": 0}, {"adults": 10},
    {"departure_date": "2000-01-01"}, {"return_date": "2030-02-09"},
    {"outbound_end": "05:00:00"}, {"unsupported": True}, {"adults": True},
])
def test_invalid(bad):
    with patch.object(nl, "ask_gemini", return_value=json.dumps(TRIP | bad)):
        with pytest.raises(ValueError):
            nl.extract_conditions("test")


def test_safe_errors(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "secret")
    monkeypatch.setenv("SERPAPI_KEY", "secret")
    for client, call in [(gemini_service.genai, lambda: gemini_service.ask_gemini("hello")),
                         (provider.serpapi, lambda: provider.search_flights("ICN","KIX","a","b"))]:
        with patch.object(client, "Client", side_effect=Exception("api_key=secret")):
            with pytest.raises(RuntimeError) as error:
                call()
            assert "secret" not in str(error.value)
            assert error.value.__suppress_context__


def test_followup_and_search():
    replies = [json.dumps(TRIP | {"adults": None}), json.dumps(TRIP)]
    with patch.object(nl, "ask_gemini", side_effect=replies) as ask, patch(
        "app.flight_search_service.compare_real_flights",
        return_value={"roundtrip_total": 500000, "oneway_total": 550000},
    ) as search:
        app = AppTest.from_file("../streamlit_app.py").run()
        assert not app.exception
        app.text_input[0].input("인천에서 오사카 2030년 2월 10일부터 14일")
        app.button[0].click().run()
        assert "성인" in app.info[0].value
        app.text_input[0].input("성인 3명")
        app.button[0].click().run()
        assert "KIX" in ask.call_args.args[0]
        assert not app.exception and not app.error
        search.assert_not_called()
        app.button[-1].click().run()
        search.assert_called_once_with(origin="ICN", destination="KIX", adults=3,
            departure_date="2030-02-10", return_date="2030-02-14", max_departures=3,
            outbound_start="06:00", outbound_end="23:59", inbound_start="00:00", inbound_end="23:59")
        assert not app.exception and not app.error
        assert any("50,000" in s.value for s in app.success)


def test_provider_error_body_is_hidden(monkeypatch):
    monkeypatch.setenv("SERPAPI_KEY", "secret")
    with patch.object(provider.serpapi, "Client") as client:
        client.return_value.search.return_value.as_dict.return_value = {"error": "api_key=secret"}
        with pytest.raises(RuntimeError) as error:
            provider.search_flights("ICN", "KIX", "2030-02-10", "2030-02-14")
        assert "secret" not in str(error.value)


def test_manual_search_without_gemini(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    with patch("app.flight_search_service.compare_real_flights", return_value={}) as search:
        app = AppTest.from_file("../streamlit_app.py").run()
        app.text_input[0].input("오사카")
        app.button[0].click().run()
        assert "GEMINI_API_KEY" in app.error[0].value
        search.assert_not_called()
        app.button[-1].click().run()
        search.assert_called_once()
        assert not app.exception and not app.error


def test_bad_model_output():
    with patch.object(nl, "ask_gemini", return_value="invalid secret"):
        with pytest.raises(ValueError) as error:
            nl.extract_conditions("test")
        assert "secret" not in str(error.value)
