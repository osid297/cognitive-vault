function findLoginFields() {
  const password = document.querySelector("input[type='password']");
  if (!password) return null;
  const candidates = Array.from(document.querySelectorAll("input"))
    .filter(input => input !== password && ["text", "email", "tel", "search", ""].includes(input.type));
  const username = candidates.find(input => /user|email|login|name/i.test(`${input.name} ${input.id} ${input.autocomplete}`)) || candidates[0];
  return { username, password };
}

function showBadge(message, blocked = false) {
  let badge = document.getElementById("cognitive-vault-badge");
  if (!badge) {
    badge = document.createElement("div");
    badge.id = "cognitive-vault-badge";
    badge.style.position = "fixed";
    badge.style.right = "16px";
    badge.style.bottom = "16px";
    badge.style.zIndex = "2147483647";
    badge.style.padding = "10px 12px";
    badge.style.borderRadius = "7px";
    badge.style.font = "700 13px Arial, sans-serif";
    badge.style.boxShadow = "0 12px 35px rgba(0,0,0,.18)";
    document.documentElement.appendChild(badge);
  }
  badge.textContent = message;
  badge.style.background = blocked ? "#fee2e2" : "#dcfce7";
  badge.style.color = blocked ? "#991b1b" : "#166534";
}

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message.type === "CV_HAS_LOGIN") {
    sendResponse({ hasLogin: Boolean(findLoginFields()), url: location.href });
    return true;
  }
  if (message.type === "CV_FILL") {
    const fields = findLoginFields();
    if (!fields) {
      showBadge("CognitiveVault: no login fields", true);
      sendResponse({ ok: false, error: "No login fields found." });
      return true;
    }
    fields.username.value = message.credentials.username || "";
    fields.password.value = message.credentials.password || "";
    fields.username.dispatchEvent(new Event("input", { bubbles: true }));
    fields.password.dispatchEvent(new Event("input", { bubbles: true }));
    showBadge("CognitiveVault filled after local approval");
    sendResponse({ ok: true });
    return true;
  }
  return false;
});

