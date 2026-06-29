import { useEffect, useMemo, useState } from "react";
import type { ComponentType, SVGProps } from "react";
import * as FlagIcons from "country-flag-icons/react/3x2";
import {
  Alert,
  Box,
  Button,
  Chip,
  Collapse,
  LinearProgress,
  Paper,
  Stack,
  Typography,
} from "@mui/material";
import type { AnalysisResponse, CountrySentimentResult } from "../api/analyses";
import { EvidenceQuotes } from "./components/EvidenceQuotes";
import englandFlag from "./flags/england.svg";
import scotlandFlag from "./flags/scotland.svg";

type PanelState = {
  status: "idle" | "pending" | "completed" | "low_confidence" | "failed";
  analysisId?: string;
  pageUrl?: string;
  summary?: string;
  countries: CountrySentimentResult[];
  issues: { message: string }[];
};

const initialState: PanelState = {
  status: "idle",
  countries: [],
  issues: []
};

const ALPHA2_BY_COUNTRY_CODE: Record<string, string> = {
  // Co-hosts
  CAN: "CA",
  MEX: "MX",
  USA: "US",
  // AFC
  AUS: "AU",
  IRQ: "IQ",
  IRN: "IR",
  JPN: "JP",
  JOR: "JO",
  KOR: "KR",
  QAT: "QA",
  SAU: "SA",
  UZB: "UZ",
  // CAF
  ALG: "DZ",
  CPV: "CV",
  COD: "CD",
  CIV: "CI",
  EGY: "EG",
  GHA: "GH",
  MAR: "MA",
  SEN: "SN",
  ZAF: "ZA",
  TUN: "TN",
  // Concacaf
  CUW: "CW",
  HTI: "HT",
  PAN: "PA",
  // CONMEBOL
  ARG: "AR",
  BRA: "BR",
  COL: "CO",
  ECU: "EC",
  PAR: "PY",
  URU: "UY",
  // OFC
  NZL: "NZ",
  // UEFA
  AUT: "AT",
  BEL: "BE",
  BIH: "BA",
  CRO: "HR",
  CZE: "CZ",
  ENG: "GB",
  ESP: "ES",
  FRA: "FR",
  GER: "DE",
  NED: "NL",
  NOR: "NO",
  POR: "PT",
  SCO: "GB",
  SWE: "SE",
  SUI: "CH",
  TUR: "TR",
};

function Flag({ code, label }: { code: string; label: string }) {
  if (code === "ENG" || code === "SCO") {
    const src = code === "ENG" ? englandFlag : scotlandFlag;
    return <img src={src} alt={`${label} flag`} style={{ width: 20, height: 14, borderRadius: 2 }} />;
  }

  const alpha2 = ALPHA2_BY_COUNTRY_CODE[code];
  if (!alpha2) {
    return <span aria-label={`${label} flag`}>🌍</span>;
  }

  const FlagComponent = FlagIcons[alpha2 as keyof typeof FlagIcons] as ComponentType<SVGProps<SVGSVGElement>>;
  if (!FlagComponent) {
    return <span aria-label={`${label} flag`}>🌍</span>;
  }

  return <FlagComponent title={`${label} flag`} style={{ width: 20, height: 14, borderRadius: 2 }} />;
}

function parseHost(url: string | undefined): string {
  if (!url) {
    return "unknown";
  }

  try {
    return new URL(url).hostname.replace(/^www\./, "");
  } catch {
    return "unknown";
  }
}

function biasPercent(score: number): number {
  const normalized = ((score + 1) / 2) * 100;
  return Math.max(0, Math.min(100, Math.round(normalized)));
}

function topBiasCountries(countries: CountrySentimentResult[]): CountrySentimentResult[] {
  return [...countries]
    .sort((a, b) => biasPercent(b.sentimentScore) - biasPercent(a.sentimentScore))
    .slice(0, 3);
}

export default function App() {
  const [state, setState] = useState<PanelState>(initialState);
  const [showDetails, setShowDetails] = useState(false);

  const currentPage = useMemo(() => parseHost(state.pageUrl), [state.pageUrl]);
  const rankedCountries = useMemo(() => topBiasCountries(state.countries), [state.countries]);
  const confidence = useMemo(() => {
    if (state.countries.length === 0) {
      return 0;
    }

    const maxConfidence = Math.max(...state.countries.map((country) => country.confidenceScore));
    return Math.round(Math.max(0, Math.min(1, maxConfidence)) * 100);
  }, [state.countries]);

  useEffect(() => {
    function onMessage(message: { type?: string; payload?: AnalysisResponse }) {
      if (message?.type !== "cuppy.analysisUpdate" || !message.payload) {
        return;
      }

      setState({
        status: message.payload.status,
        analysisId: message.payload.analysisId,
        pageUrl: message.payload.pageUrl,
        summary: message.payload.summary,
        countries: message.payload.countries ?? [],
        issues: (message.payload.issues ?? []).map((issue) => ({ message: issue.message }))
      });
    }

    chrome.runtime.onMessage.addListener(onMessage);
    return () => chrome.runtime.onMessage.removeListener(onMessage);
  }, []);

  async function handleAnalyze() {
    setState((prev) => ({ ...prev, status: "pending", issues: [] }));
    await chrome.runtime.sendMessage({ type: "cuppy.startAnalysis" });
  }

  async function handleRetry() {
    await handleAnalyze();
  }

  return (
    <Box
      component="main"
      sx={{
        minHeight: "100vh",
        p: 2,
        display: "flex",
        flexDirection: "column",
        gap: 1.5,
        background:
          "linear-gradient(140deg, rgba(255, 255, 255, 0.06), rgba(255, 255, 255, 0)), radial-gradient(circle at 85% 20%, rgba(255, 182, 92, 0.18), rgba(255, 182, 92, 0))",
      }}
    >
      <Stack spacing={0.5}>
        <Typography variant="h5">⚽ Cuppy Sentiment</Typography>
        <Typography variant="overline" color="text.secondary">
          Current page
        </Typography>
        <Typography variant="body1">{currentPage}</Typography>
      </Stack>

      <Stack direction="row" spacing={1} flexWrap="wrap">
        <Button variant="contained" onClick={handleAnalyze} disabled={state.status === "pending"}>
          {state.status === "pending" ? "Cuppy is analyzing..." : "Analyze with Cuppy"}
        </Button>
        {(state.status === "failed" || state.status === "low_confidence") && (
          <Button variant="outlined" color="secondary" onClick={handleRetry}>
            Retry
          </Button>
        )}
      </Stack>

      {state.status === "pending" && (
        <Paper sx={{ p: 1.5 }}>
          <Typography variant="body2" sx={{ mb: 1 }}>
            Cuppy is crunching article sentiment...
          </Typography>
          <LinearProgress />
        </Paper>
      )}

      {state.status === "idle" && (
        <Alert severity="info" variant="outlined">
          Run Cuppy analysis to generate a bias snapshot.
        </Alert>
      )}

      {state.status === "failed" && (
        <Alert severity="error" variant="filled">
          <Typography variant="body2" sx={{ mb: state.issues.length > 0 ? 0.5 : 0 }}>
            Cuppy analysis failed. Please retry.
          </Typography>
          {state.issues.map((issue, idx) => (
            <Typography key={`${issue.message}-${idx}`} variant="caption" display="block">
              {issue.message}
            </Typography>
          ))}
        </Alert>
      )}

      {(state.status === "completed" || state.status === "low_confidence") && (
        <>
          {state.status === "low_confidence" && (
            <Alert severity="warning" variant="outlined">
              Cuppy detected weak or ambiguous sentiment signals.
            </Alert>
          )}

          <Paper sx={{ p: 1.5 }}>
            <Typography variant="subtitle1" sx={{ mb: 1 }}>
              Cuppy Bias Score
            </Typography>
            {rankedCountries.length === 0 && (
              <Typography variant="body2" color="text.secondary">
                No country sentiment results returned.
              </Typography>
            )}
            <Stack spacing={1.5}>
              {rankedCountries.map((country) => {
                const score = biasPercent(country.sentimentScore);
                return (
                  <Box key={country.countryCode}>
                    <Stack direction="row" justifyContent="space-between" alignItems="center" sx={{ mb: 0.5 }}>
                      <Typography variant="body2" fontWeight={600}>
                        <Flag code={country.countryCode} label={country.countryName} /> {country.countryName}
                      </Typography>
                      <Chip size="small" label={`${score}%`} color={country.favored ? "primary" : "default"} />
                    </Stack>
                    <LinearProgress variant="determinate" value={score} />
                  </Box>
                );
              })}
            </Stack>
          </Paper>

          <Paper sx={{ p: 1.5 }}>
            <Typography variant="subtitle1">Cuppy Confidence</Typography>
            <Typography variant="h4" color="warning.main">
              {confidence}%
            </Typography>
          </Paper>

          <Paper sx={{ p: 1.5 }}>
            <Typography variant="subtitle1" sx={{ mb: 0.5 }}>
              Summary
            </Typography>
            <Typography variant="body2" color="text.secondary">
              "{state.summary ?? "This article sentiment profile is ready for review."}"
            </Typography>
          </Paper>

          <Button variant="outlined" onClick={() => setShowDetails((prev) => !prev)}>
            {showDetails ? "Hide Details" : "View Details"}
          </Button>

          <Collapse in={showDetails}>
            <Paper sx={{ p: 1.5 }}>
              <Typography variant="subtitle1" sx={{ mb: 1 }}>
                Details
              </Typography>
              <Stack spacing={1.5}>
                {state.countries.map((country) => (
                  <Box key={`details-${country.countryCode}`}>
                    <Typography variant="body2" fontWeight={700} sx={{ mb: 0.5 }}>
                      <Flag code={country.countryCode} label={country.countryName} /> {country.countryName}
                    </Typography>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
                      {country.rationale || "No rationale provided."}
                    </Typography>
                    <EvidenceQuotes quotes={(country.evidenceQuotes ?? []).slice(0, 2)} />
                  </Box>
                ))}
              </Stack>
            </Paper>
          </Collapse>
        </>
      )}
    </Box>
  );
}
