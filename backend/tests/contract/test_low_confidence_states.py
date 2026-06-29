from app.analyses.services.sentiment_pipeline import build_analysis_payload


class StubLowConfidenceLLM:
    def analyze_country_sentiment(self, page_text: str, tournament_id: str):
        return {
            "summary": "Unclear signals",
            "countries": [
                {
                    "countryCode": "BRA",
                    "countryName": "Brazil",
                    "sentimentLabel": "neutral",
                    "sentimentScore": 0.1,
                    "confidenceScore": 0.2,
                    "evidenceQuotes": [],
                }
            ],
        }


def test_low_confidence_contract_status_and_issue():
    payload = build_analysis_payload("Brazil looked okay.", "wc-2026", StubLowConfidenceLLM())

    assert payload["status"] == "low_confidence"
    assert payload["issues"]


class StubNoCountriesLLM:
    def analyze_country_sentiment(self, page_text: str, tournament_id: str):
        return {
            "summary": "No World Cup context",
            "countries": [],
        }


def test_no_country_contract_returns_recoverable_issue():
    payload = build_analysis_payload("The weather was mild in June.", "wc-2026", StubNoCountriesLLM())

    assert payload["status"] == "low_confidence"
    assert payload["countries"] == []
    assert payload["issues"][0]["issueType"] == "no_country_detected"
    assert payload["issues"][0]["recoverable"] is True
