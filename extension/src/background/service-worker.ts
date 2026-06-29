import { createAnalysis, getAnalysis } from "../api/analyses";

const POLL_INTERVAL_MS = 1500;
const MAX_POLLS = 20;

async function configureSidePanelBehavior(): Promise<void> {
  if (!chrome.sidePanel?.setPanelBehavior) {
    return;
  }

  try {
    await chrome.sidePanel.setPanelBehavior({ openPanelOnActionClick: true });
  } catch (_error) {
    // Ignore unsupported runtime/browser contexts.
  }
}

void configureSidePanelBehavior();
chrome.runtime.onInstalled.addListener(() => {
  void configureSidePanelBehavior();
});
chrome.runtime.onStartup.addListener(() => {
  void configureSidePanelBehavior();
});

async function getActiveTab(): Promise<chrome.tabs.Tab> {
  const tabs = await chrome.tabs.query({ active: true, currentWindow: true });
  if (!tabs[0]?.id) {
    throw new Error("No active tab found");
  }

  return tabs[0];
}

function isSupportedUrl(url: string | undefined): boolean {
  return typeof url === "string" && (url.startsWith("http://") || url.startsWith("https://"));
}

async function ensureExtractorReady(tabId: number): Promise<void> {
  try {
    await chrome.tabs.sendMessage(tabId, { type: "cuppy.extractArticle.ping" });
    return;
  } catch (_error) {
    await chrome.scripting.executeScript({
      target: { tabId },
      files: ["src/content/extract-article.js"]
    });
  }
}

async function requestArticleExtraction(tabId: number) {
  await ensureExtractorReady(tabId);
  return chrome.tabs.sendMessage(tabId, { type: "cuppy.extractArticle" }) as Promise<{
    pageUrl: string;
    pageTitle: string;
    pageText: string;
  }>;
}

async function pollAnalysis(analysisId: string) {
  for (let i = 0; i < MAX_POLLS; i += 1) {
    const result = await getAnalysis(analysisId);
    if (result.status !== "pending") {
      return result;
    }
    await new Promise((resolve) => setTimeout(resolve, POLL_INTERVAL_MS));
  }

  throw new Error("Analysis polling timed out");
}

chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
  if (message?.type !== "cuppy.startAnalysis") {
    return;
  }

  void (async () => {
    let activePageUrl: string | undefined;

    try {
      const tab = await getActiveTab();
      activePageUrl = tab.url;
      if (!isSupportedUrl(tab.url)) {
        throw new Error("This page cannot be analyzed. Open a regular http/https article page.");
      }

      const extraction = await requestArticleExtraction(tab.id!);

      const created = await createAnalysis({
        pageUrl: extraction.pageUrl,
        pageTitle: extraction.pageTitle,
        pageText: extraction.pageText,
        tournamentId: "wc-2026",
        language: "en"
      });

      chrome.runtime.sendMessage({
        type: "cuppy.analysisUpdate",
        payload: {
          status: "pending",
          analysisId: created.analysisId,
          pageUrl: extraction.pageUrl
        }
      });

      const result = await pollAnalysis(created.analysisId);

      chrome.runtime.sendMessage({
        type: "cuppy.analysisUpdate",
        payload: result
      });

      sendResponse({ ok: true, analysisId: created.analysisId });
    } catch (error) {
      const messageText = error instanceof Error ? error.message : "Unknown analysis error";
      chrome.runtime.sendMessage({
        type: "cuppy.analysisUpdate",
        payload: {
          status: "failed",
          pageUrl: activePageUrl,
          issues: [{ issueType: "model_error", message: messageText, recoverable: true }]
        }
      });
      sendResponse({ ok: false, error: messageText });
    }
  })();

  return true;
});
