import os
import json
from typing import Any

from openai import OpenAI


class LLMClient:
    def __init__(self, model: str | None = None) -> None:
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def analyze_country_sentiment(self, page_text: str, tournament_id: str) -> dict[str, Any]:
        prompt = (
            "Analyze sentiment for 2026 World Cup teams only. "
            "Allowed countryCode values are exactly: "
            "CAN, MEX, USA, AUS, IRQ, IRN, JPN, JOR, KOR, QAT, SAU, UZB, "
            "ALG, CPV, COD, CIV, EGY, GHA, MAR, SEN, ZAF, TUN, CUW, HTI, PAN, "
            "ARG, BRA, COL, ECU, PAR, URU, NZL, AUT, BEL, BIH, CRO, CZE, ENG, "
            "FRA, GER, NED, NOR, POR, SCO, ESP, SWE, SUI, TUR. "
            "Return strict JSON with fields: countries (array), summary. "
            "For each country include countryCode, countryName, sentimentLabel, "
            "sentimentScore (-1..1), confidenceScore (0..1), favored, rationale, evidenceQuotes."
        )

        response = self.client.responses.create(
            model=self.model,
            input=[
                {
                    "role": "system",
                    "content": [{"type": "input_text", "text": prompt}],
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": f"Tournament: {tournament_id}\n\nText:\n{page_text[:12000]}",
                        }
                    ],
                },
            ],
            text={"format": {"type": "json_object"}},
        )

        text_output = getattr(response, "output_text", None)
        if not text_output:
            return {"countries": [], "summary": ""}

        try:
            parsed = json.loads(text_output)
        except json.JSONDecodeError:
            return {"countries": [], "summary": ""}

        if not isinstance(parsed, dict):
            return {"countries": [], "summary": ""}

        if not isinstance(parsed.get("countries"), list):
            parsed["countries"] = []

        if not isinstance(parsed.get("summary"), str):
            parsed["summary"] = ""

        parsed.setdefault("summary", "")
        return parsed
