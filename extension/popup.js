const API = "http://127.0.0.1:8765";
let currentTab = null;
let lastDecision = null;

async function activeTab() {
  const tabs = await chrome.tabs.query({ active: true, currentWindow: true });
  return tabs[0];
}

async function post(path, body) {
  const response = await fetch(`${API}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body)
  });
  const data = await response.json();
  if (!response.ok) {
    const error = new Error(data.error || `HTTP ${response.status}`);
    error.data = data;
    throw error;
  }
  return data;
}

function renderDecision(data) {
  const risk = data.risk;
  const decision = data.decision;
  document.getElementById("state").textContent = risk.tier;
  document.getElementById("result").innerHTML = `
    <strong>${new URL(data.risk.url).hostname}</strong><br>
    Risk: <span class="tier ${risk.tier}">${risk.tier}</span><br>
    Action: ${decision.action}<br>
    ${decision.rationale.map(item => `<small>${escapeHtml(item)}</small>`).join("<br>")}
  `;
  const confirmable = decision.requires_confirmation && !decision.requires_review && decision.cooldown_seconds === 0;
  document.getElementById("fillButton").disabled = !(decision.autofill_allowed || confirmable);
  document.getElementById("fillButton").textContent = decision.autofill_allowed ? "Request Autofill" : confirmable ? "Confirm And Autofill" : "Request Autofill";
  lastDecision = data;
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

document.getElementById("decisionButton").addEventListener("click", async () => {
  try {
    currentTab = await activeTab();
    const data = await post("/api/extension/decision", { url: currentTab.url });
    renderDecision(data);
  } catch (error) {
    document.getElementById("result").textContent = error.message;
    document.getElementById("state").textContent = "Error";
  }
});

document.getElementById("fillButton").addEventListener("click", async () => {
  try {
    currentTab = currentTab || await activeTab();
    const data = await post("/api/extension/autofill", { url: currentTab.url, confirmed: true });
    await chrome.tabs.sendMessage(currentTab.id, { type: "CV_FILL", credentials: data.credentials });
    window.close();
  } catch (error) {
    renderDecision(error.data || lastDecision);
  }
});

document.getElementById("decisionButton").click();
