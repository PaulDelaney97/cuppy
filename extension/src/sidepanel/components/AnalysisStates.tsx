import { Alert, LinearProgress, Stack, Typography } from "@mui/material";

type AnalysisStateProps = {
  status: "idle" | "pending" | "completed" | "low_confidence" | "failed";
  issueMessages: string[];
};

export function AnalysisStates({ status, issueMessages }: AnalysisStateProps) {
  if (status === "idle") {
    return <Alert severity="info" variant="outlined">Run Cuppy analysis to see country sentiment results.</Alert>;
  }

  if (status === "pending") {
    return (
      <Stack spacing={1}>
        <Typography variant="body2">Cuppy analysis in progress...</Typography>
        <LinearProgress />
      </Stack>
    );
  }

  if (status === "low_confidence") {
    return <Alert severity="warning" variant="outlined">Low confidence result: signals were weak or ambiguous.</Alert>;
  }

  if (status === "failed") {
    return (
      <Alert severity="error" variant="filled">
        <Typography variant="body2" sx={{ mb: issueMessages.length > 0 ? 0.5 : 0 }}>
          Cuppy analysis failed. Please retry.
        </Typography>
        {issueMessages.map((message, idx) => (
          <Typography key={`${message}-${idx}`} variant="caption" display="block">
            {message}
          </Typography>
        ))}
      </Alert>
    );
  }

  return <Alert severity="success">Cuppy analysis completed.</Alert>;
}
