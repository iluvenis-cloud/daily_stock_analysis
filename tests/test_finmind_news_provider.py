from __future__ import annotations

from datetime import date
from unittest.mock import patch

from src.search_service import FinMindNewsProvider, SearchService


class _FakeResponse:
    status_code = 200

    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict:
        today = date.today().isoformat()
        return {
            "status": 200,
            "msg": "success",
            "data": [
                {
                    "date": today,
                    "stock_id": "2330",
                    "title": "台積電 2330 先進製程需求升溫",
                    "description": "市場關注台積電先進製程與 AI 需求。",
                    "link": "https://example.com/news/tsmc-ai",
                    "source": "FinMind",
                }
            ],
        }


def test_finmind_provider_fetches_tw_suffix_news() -> None:
    provider = FinMindNewsProvider(["token"])

    with patch("src.search_service._get_with_retry", return_value=_FakeResponse()) as mocked_get:
        response = provider.search("台積電 2330.TW 最新新聞", max_results=3, days=3)

    assert response.success is True
    assert response.provider == "FinMind"
    assert len(response.results) == 1
    assert response.results[0].title == "台積電 2330 先進製程需求升溫"
    assert response.results[0].published_date == date.today().isoformat()

    params = mocked_get.call_args.kwargs["params"]
    assert params["dataset"] == "TaiwanStockNews"
    assert params["data_id"] == "2330"


def test_finmind_provider_ignores_bare_numeric_codes() -> None:
    provider = FinMindNewsProvider(["token"])

    with patch("src.search_service._get_with_retry") as mocked_get:
        response = provider.search("台積電 2330 最新新聞", max_results=3, days=3)

    assert response.success is True
    assert response.results == []
    mocked_get.assert_not_called()


def test_search_service_can_use_finmind_for_tw_stock_news() -> None:
    service = SearchService(
        finmind_keys=["token"],
        searxng_public_instances_enabled=False,
        news_max_age_days=3,
    )

    with patch("src.search_service._get_with_retry", return_value=_FakeResponse()):
        response = service.search_stock_news("2330.TW", "台積電", max_results=3)

    assert response.success is True
    assert response.provider == "FinMind"
    assert response.results
    assert response.results[0].source == "FinMind"
