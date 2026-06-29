import { List, ListItem, ListItemText, Typography } from "@mui/material";
import type { EvidenceQuote } from "../../api/analyses";

type EvidenceQuotesProps = {
  quotes: EvidenceQuote[];
};

export function EvidenceQuotes({ quotes }: EvidenceQuotesProps) {
  if (quotes.length === 0) {
    return (
      <Typography variant="body2" color="text.secondary">
        No evidence quotes available.
      </Typography>
    );
  }

  return (
    <List dense disablePadding>
      {quotes.map((quote, idx) => (
        <ListItem key={`${quote.quoteText}-${idx}`} disableGutters sx={{ alignItems: "flex-start", py: 0.5 }}>
          <ListItemText
            primary={<Typography variant="body2">"{quote.quoteText}"</Typography>}
            secondary={
              <Typography variant="caption" color="text.secondary">
                relevance {quote.relevanceScore.toFixed(2)}
              </Typography>
            }
          />
        </ListItem>
      ))}
    </List>
  );
}
