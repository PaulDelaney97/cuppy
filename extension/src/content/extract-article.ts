type ExtractResponse = {
  pageUrl: string;
  pageTitle: string;
  pageText: string;
};

function extractReadableText(): string {
  const paragraphText = Array.from(document.querySelectorAll("p"))
    .map((p) => p.textContent?.trim() ?? "")
    .filter((text) => text.length > 0)
    .join("\n");

  if (paragraphText.length > 200) {
    return paragraphText;
  }

  return document.body?.innerText?.trim() ?? "";
}

function buildExtraction(): ExtractResponse {
  return {
    pageUrl: window.location.href,
    pageTitle: document.title || "Untitled page",
    pageText: extractReadableText()
  };
}

chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
  if (message?.type !== "cuppy.extractArticle") {
    return;
  }

  sendResponse(buildExtraction());
});
