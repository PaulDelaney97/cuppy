import hashlib
from typing import Any


WORLD_CUP_2026_TEAM_CODES = {
    # Co-hosts
    "CAN", "MEX", "USA",
    # AFC
    "AUS", "IRQ", "IRN", "JPN", "JOR", "KOR", "QAT", "SAU", "UZB",
    # CAF
    "ALG", "CPV", "COD", "CIV", "EGY", "GHA", "MAR", "SEN", "ZAF", "TUN",
    # Concacaf
    "CUW", "HTI", "PAN",
    # CONMEBOL
    "ARG", "BRA", "COL", "ECU", "PAR", "URU",
    # OFC
    "NZL",
    # UEFA
    "AUT", "BEL", "BIH", "CRO", "CZE", "ENG", "FRA", "GER", "NED", "NOR", "POR", "SCO", "ESP", "SWE", "SUI", "TUR",
}

LOW_CONFIDENCE_THRESHOLD = 0.55


def content_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def normalize_countries(raw_countries: Any) -> list[dict[str, Any]]:
    if not isinstance(raw_countries, list):
        return []

    countries: list[dict[str, Any]] = []
    for item in raw_countries:
        if not isinstance(item, dict):
            continue

        code = (item.get("countryCode") or "").upper().strip()
        if code not in WORLD_CUP_2026_TEAM_CODES:
            continue

        item["countryCode"] = code
        item.setdefault("confidenceScore", 0.0)
        item.setdefault("sentimentLabel", "neutral")
        item.setdefault("sentimentScore", 0.0)
        item.setdefault("favored", False)
        item.setdefault("countryName", code)
        item.setdefault("evidenceQuotes", [])
        countries.append(item)

    if not countries:
        return countries

    favored = max(countries, key=lambda c: c.get("sentimentScore", 0.0))
    for item in countries:
        item["favored"] = item is favored and item.get("sentimentScore", 0.0) > 0

    return countries


def sentence_candidates(page_text: str) -> list[str]:
    normalized = page_text.replace("\n", " ")
    return [sentence.strip() for sentence in normalized.split(".") if sentence.strip()]


def build_evidence_quotes(page_text: str, country_name: str, country_code: str) -> list[dict[str, Any]]:
    candidates = sentence_candidates(page_text)
    matches: list[dict[str, Any]] = []

    for sentence in candidates:
        lower = sentence.lower()
        score = 0.0
        if country_name and country_name.lower() in lower:
            score += 0.6
        if country_code and country_code.lower() in lower:
            score += 0.4
        if score <= 0:
            continue

        matches.append({
            "quoteText": sentence[:500],
            "relevanceScore": min(score, 1.0),
        })

    return matches[:3]


def normalize_evidence_quotes(raw_quotes: Any) -> list[dict[str, Any]]:
    if not isinstance(raw_quotes, list):
        return []

    normalized: list[dict[str, Any]] = []
    for quote in raw_quotes:
        if not isinstance(quote, dict):
            continue

        quote_text = quote.get("quoteText")
        if not isinstance(quote_text, str) or not quote_text.strip():
            continue

        normalized.append(
            {
                "quoteText": quote_text[:500],
                "startOffset": quote.get("startOffset"),
                "endOffset": quote.get("endOffset"),
                "relevanceScore": float(quote.get("relevanceScore", 0.0)),
            }
        )

    return normalized[:3]


def enrich_country_evidence(page_text: str, countries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    for country in countries:
        quotes = normalize_evidence_quotes(country.get("evidenceQuotes"))
        if not quotes:
            quotes = build_evidence_quotes(
                page_text=page_text,
                country_name=country.get("countryName", ""),
                country_code=country.get("countryCode", ""),
            )
        country["evidenceQuotes"] = quotes
    return countries


def classify_status(countries: list[dict[str, Any]]) -> str:
    if not countries:
        return "low_confidence"

    max_confidence = max(country.get("confidenceScore", 0.0) for country in countries)
    if max_confidence < LOW_CONFIDENCE_THRESHOLD:
        return "low_confidence"

    return "completed"


def build_analysis_payload(page_text: str, tournament_id: str, llm_client: Any) -> dict[str, Any]:
    raw_any = llm_client.analyze_country_sentiment(page_text=page_text, tournament_id=tournament_id)
    raw = raw_any if isinstance(raw_any, dict) else {"countries": [], "summary": ""}
    countries = normalize_countries(raw.get("countries", []))
    countries = enrich_country_evidence(page_text=page_text, countries=countries)
    status = classify_status(countries)

    if not countries:
        return {
            "status": "low_confidence",
            "summary": "No confident World Cup country sentiment found.",
            "countries": [],
            "issues": [
                {
                    "issueType": "no_country_detected",
                    "message": "No World Cup country sentiment could be extracted.",
                    "recoverable": True,
                }
            ],
        }

    if status == "low_confidence":
        return {
            "status": "low_confidence",
            "summary": "Sentiment signal detected but confidence is low.",
            "countries": countries,
            "issues": [
                {
                    "issueType": "low_confidence",
                    "message": "Detected country sentiment is below confidence threshold.",
                    "recoverable": True,
                }
            ],
        }

    return {
        "status": "completed",
        "summary": raw.get("summary", "Country sentiment extracted."),
        "countries": countries,
        "issues": [],
    }
