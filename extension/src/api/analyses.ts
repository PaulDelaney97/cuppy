export type CreateAnalysisRequest = {
  pageUrl: string;
  pageTitle: string;
  pageText: string;
  tournamentId: string;
  language?: string;
};

export type CreateAnalysisResponse = {
  analysisId: string;
  status: "pending";
  submittedAt?: string;
};

export type EvidenceQuote = {
  quoteText: string;
  startOffset?: number;
  endOffset?: number;
  relevanceScore: number;
};

export type CountrySentimentResult = {
  countryCode: string;
  countryName: string;
  sentimentLabel: "positive" | "neutral" | "negative";
  sentimentScore: number;
  confidenceScore: number;
  favored: boolean;
  rationale?: string;
  evidenceQuotes?: EvidenceQuote[];
};

export type AnalysisIssue = {
  issueType:
    | "extraction_error"
    | "timeout"
    | "no_country_detected"
    | "low_confidence"
    | "model_error"
    | "validation_error";
  message: string;
  recoverable: boolean;
};

export type AnalysisResponse = {
  analysisId: string;
  status: "pending" | "completed" | "low_confidence" | "failed";
  pageUrl?: string;
  summary?: string;
  processingTimeMs?: number;
  countries?: CountrySentimentResult[];
  issues?: AnalysisIssue[];
};

const API_BASE_URL = "http://localhost:8000/api/v1";

async function parseJsonOrThrow(response: Response) {
  if (!response.ok) {
    const body = await response.text();
    throw new Error(`API ${response.status}: ${body}`);
  }

  return response.json();
}

export async function createAnalysis(payload: CreateAnalysisRequest): Promise<CreateAnalysisResponse> {
  const response = await fetch(`${API_BASE_URL}/analyses`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify(payload)
  });

  return parseJsonOrThrow(response);
}

export async function getAnalysis(analysisId: string): Promise<AnalysisResponse> {
  const response = await fetch(`${API_BASE_URL}/analyses/${analysisId}`, {
    method: "GET",
    headers: {
      Accept: "application/json"
    }
  });

  return parseJsonOrThrow(response);
}
