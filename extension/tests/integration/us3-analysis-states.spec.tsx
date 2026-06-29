import "@testing-library/jest-dom/vitest";
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { AnalysisStates } from "../../src/sidepanel/components/AnalysisStates";

describe("US3 degraded state messaging", () => {
  it("shows low-confidence messaging when weak signals are returned", () => {
    render(<AnalysisStates status="low_confidence" issueMessages={[]} />);

    expect(screen.getByText(/Low confidence result/i)).toBeInTheDocument();
  });

  it("shows failed state and recoverable issue messages", () => {
    render(
      <AnalysisStates
        status="failed"
        issueMessages={["Timeout while processing article", "Please retry analysis"]}
      />
    );

    expect(screen.getByText(/Analysis failed\. Please retry\./i)).toBeInTheDocument();
    expect(screen.getByText(/Timeout while processing article/i)).toBeInTheDocument();
    expect(screen.getByText(/Please retry analysis/i)).toBeInTheDocument();
  });
});
