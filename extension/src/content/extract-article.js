function extractReadableText() {
  const paragraphText = Array.from(document.querySelectorAll("p"))
    .map((p) => (p.textContent || "").trim())
    .filter((text) => text.length > 0)
    .join("\n");

  if (paragraphText.length > 200) {
    return paragraphText;
  }

  return (document.body && document.body.innerText ? document.body.innerText.trim() : "");
}

function buildExtraction() {
  return {
    pageUrl: window.location.href,
    pageTitle: document.title || "Untitled page",
    pageText: extractReadableText()
  };
}

chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
  if (!message || message.type !== "cuppy.extractArticle") {
    return;
  }

  sendResponse(buildExtraction());
});
