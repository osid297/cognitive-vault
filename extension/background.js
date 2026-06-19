chrome.runtime.onInstalled.addListener(() => {
  chrome.action.setBadgeText({ text: "CV" });
  chrome.action.setBadgeBackgroundColor({ color: "#2156d9" });
});

