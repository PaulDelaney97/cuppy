import "@testing-library/jest-dom/vitest";
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { EvidenceQuotes } from "../../src/sidepanel/components/EvidenceQuotes";

describe("US2 evidence rendering", () => {
  it("renders supporting quotes for a country result", () => {
    render(
      <EvidenceQuotes
        quotes={[
          {
            quoteText: "Brazil looked unstoppable.",
            relevanceScore: 0.9
          }
        ]}
      />
    );

    expect(screen.getByText(/Brazil looked unstoppable\./)).toBeInTheDocument();
    expect(screen.getByText(/relevance 0\.90/i)).toBeInTheDocument();
  });

  it("shows fallback message when no evidence quotes are available", () => {
    render(<EvidenceQuotes quotes={[]} />);

    expect(screen.getByText(/No evidence quotes available\./i)).toBeInTheDocument();
  });
});
