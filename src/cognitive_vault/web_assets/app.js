const api = async (path, options = {}) => {
  const response = await fetch(path, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {})
    }
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || `HTTP ${response.status}`);
  }
  return data;
};

const qs = (selector, root = document) => root.querySelector(selector);
const qsa = (selector, root = document) => Array.from(root.querySelectorAll(selector));

let typingStartedAt = 0;
let typingChars = 0;
let backspaces = 0;
let typoMarkers = 0;
let lastReactionStart = 0;
let reactionMs = 450;
let mouseMoves = [];
let lastSample = null;

function toast(message) {
  const node = qs("#toast");
  node.textContent = message;
  node.classList.add("show");
  clearTimeout(window.__toastTimer);
  window.__toastTimer = setTimeout(() => node.classList.remove("show"), 3200);
}

function formJson(form) {
  const data = new FormData(form);
  return Object.fromEntries(data.entries());
}

function domainList(value) {
  return String(value || "")
    .split(/[\n,]/)
    .map(item => item.trim())
    .filter(Boolean);
}

function renderStatus(status) {
  const pill = qs("#vaultStatus");
  if (status.vault_unlocked) {
    pill.textContent = `Unlocked: ${status.vault.entries} entries`;
    pill.classList.add("ok");
  } else if (status.vault_exists) {
    pill.textContent = "Vault exists, locked";
    pill.classList.remove("ok");
  } else {
    pill.textContent = "No vault yet";
    pill.classList.remove("ok");
  }
  qs("#vaultPath").textContent = status.vault ? status.vault.path : "Vault file: data/vault.cvault";
}

async function refreshStatus() {
  const status = await api("/api/status");
  renderStatus(status);
  if (status.vault_unlocked) {
    await refreshEntries();
  }
}

async function refreshEntries() {
  try {
    const data = await api("/api/vault/list");
    const list = qs("#entriesList");
    if (!data.entries.length) {
      list.innerHTML = `<div class="empty">No entries yet.</div>`;
      return;
    }
    list.innerHTML = data.entries.map(entry => `
      <article class="entry">
        <strong>${escapeHtml(entry.service)}</strong>
        <div>${escapeHtml(entry.url)}</div>
        <div>${escapeHtml(entry.username)} · ${escapeHtml(entry.password)}</div>
      </article>
    `).join("");
  } catch (error) {
    qs("#entriesList").innerHTML = `<div class="empty">${escapeHtml(error.message)}</div>`;
  }
}

function renderRisk(data) {
  const risk = data.risk;
  const positive = risk.features
    .filter(feature => feature.contribution > 0.05)
    .sort((a, b) => b.contribution - a.contribution)
    .slice(0, 8);
  qs("#riskResult").innerHTML = `
    <h2>Risk Result</h2>
    <div class="risk-head">
      <div>
        <strong>${escapeHtml(risk.hostname)}</strong>
        <div class="muted">Model ${escapeHtml(risk.model)} · score ${Math.round(risk.score * 100)}%</div>
      </div>
      <span class="tier ${risk.tier}">${risk.tier}</span>
    </div>
    ${risk.explanation.map(item => `<div class="fact">${escapeHtml(item)}</div>`).join("")}
    <h3>Feature Contributions</h3>
    ${positive.length ? positive.map(feature => `
      <div class="feature-row">
        <span>${escapeHtml(feature.label)}</span>
        <div class="bar"><span style="width:${Math.min(100, Math.round(feature.contribution * 45))}%"></span></div>
        <strong>${feature.contribution.toFixed(2)}</strong>
      </div>
    `).join("") : `<div class="empty">No positive contribution above threshold.</div>`}
  `;
}

function currentSample() {
  const elapsedSeconds = typingStartedAt ? Math.max(1, (Date.now() - typingStartedAt) / 1000) : 1;
  const text = qs("#typingProbe").value;
  typingChars = text.length;
  typoMarkers = (text.match(/[!?]{2,}|teh|recieve|pasword/gi) || []).length;
  const typingCps = typingChars / elapsedSeconds;
  const typoRate = typingChars ? typoMarkers / Math.max(1, text.split(/\s+/).length) : 0.04;
  const correctionRate = typingChars ? backspaces / Math.max(1, typingChars + backspaces) : 0.05;
  const jitter = estimateJitter();
  lastSample = {
    typing_cps: Number(typingCps.toFixed(3)),
    typo_rate: Number(typoRate.toFixed(3)),
    correction_rate: Number(correctionRate.toFixed(3)),
    reaction_ms: Number(reactionMs.toFixed(1)),
    mouse_jitter: Number(jitter.toFixed(3))
  };
  renderSample(lastSample);
  return lastSample;
}

function renderSample(sample) {
  qs("#sampleMetrics").innerHTML = Object.entries({
    "Typing chars/s": sample.typing_cps,
    "Typo rate": sample.typo_rate,
    "Correction rate": sample.correction_rate,
    "Reaction ms": sample.reaction_ms,
    "Mouse jitter": sample.mouse_jitter
  }).map(([key, value]) => `<div><dt>${key}</dt><dd>${value}</dd></div>`).join("");
}

function renderCognitive(data) {
  const assessment = data.assessment || data;
  qs("#cognitiveResult").innerHTML = `
    <h2>Cognitive Result</h2>
    <div class="fatigue-head">
      <div>
        <strong>Score ${assessment.score}</strong>
        <div class="muted">Confidence ${Math.round(assessment.confidence * 100)}%</div>
      </div>
      <span class="tier state ${assessment.state}">${assessment.state}</span>
    </div>
    ${assessment.reasons.map(reason => `<div class="fact">${escapeHtml(reason)}</div>`).join("")}
  `;
}

function renderDecision(data) {
  const decision = data.decision;
  const className = decision.autofill_allowed ? "allowed" : decision.requires_review ? "blocked" : decision.cooldown_seconds ? "cooldown" : "confirm";
  qs("#decisionResult").innerHTML = `
    <h2>Decision Result</h2>
    <div class="decision-head">
      <div>
        <strong>${escapeHtml(decision.action)}</strong>
        <div class="muted">${data.matching_credentials} matching credential(s)</div>
      </div>
      <span class="tier ${className}">${decision.autofill_allowed ? "Allow" : decision.requires_review ? "Block" : "Friction"}</span>
    </div>
    ${decision.rationale.map(item => `<div class="fact">${escapeHtml(item)}</div>`).join("")}
    <div class="fact"><strong>Risk:</strong> ${data.risk.tier} · <strong>Cognitive:</strong> ${data.fatigue.state}</div>
  `;
}

function estimateJitter() {
  if (mouseMoves.length < 3) return 8;
  let total = 0;
  for (let i = 1; i < mouseMoves.length; i += 1) {
    const dx = mouseMoves[i].x - mouseMoves[i - 1].x;
    const dy = mouseMoves[i].y - mouseMoves[i - 1].y;
    total += Math.sqrt(dx * dx + dy * dy);
  }
  return total / (mouseMoves.length - 1);
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

qsa(".tab").forEach(tab => {
  tab.addEventListener("click", () => {
    qsa(".tab").forEach(item => item.classList.remove("active"));
    qsa(".panel").forEach(panel => panel.classList.remove("active"));
    tab.classList.add("active");
    qs(`#${tab.dataset.tab}`).classList.add("active");
  });
});

qs("#createVaultForm").addEventListener("submit", async event => {
  event.preventDefault();
  const payload = formJson(event.currentTarget);
  payload.protected_domains = domainList(payload.protected_domains);
  await api("/api/vault/create", { method: "POST", body: JSON.stringify(payload) });
  toast("Vault created.");
  await refreshStatus();
});

qs("#unlockVaultForm").addEventListener("submit", async event => {
  event.preventDefault();
  await api("/api/vault/unlock", { method: "POST", body: JSON.stringify(formJson(event.currentTarget)) });
  toast("Vault unlocked.");
  await refreshStatus();
});

qs("#addEntryForm").addEventListener("submit", async event => {
  event.preventDefault();
  await api("/api/vault/add", { method: "POST", body: JSON.stringify(formJson(event.currentTarget)) });
  toast("Credential saved.");
  await refreshStatus();
});

qs("#refreshVault").addEventListener("click", refreshEntries);

qs("#riskForm").addEventListener("submit", async event => {
  event.preventDefault();
  const payload = formJson(event.currentTarget);
  payload.live_tls = Boolean(qs("[name='live_tls']", event.currentTarget).checked);
  renderRisk(await api("/api/risk/analyze", { method: "POST", body: JSON.stringify(payload) }));
});

qsa(".quickRisk").forEach(button => button.addEventListener("click", () => {
  qs("#riskForm [name='url']").value = button.dataset.url;
  qs("#riskForm").requestSubmit();
}));

qs("#typingProbe").addEventListener("keydown", event => {
  if (!typingStartedAt) typingStartedAt = Date.now();
  if (event.key === "Backspace") backspaces += 1;
});

qs("#typingProbe").addEventListener("input", currentSample);

document.addEventListener("mousemove", event => {
  mouseMoves.push({ x: event.clientX, y: event.clientY });
  if (mouseMoves.length > 40) mouseMoves.shift();
});

qs("#reactionButton").addEventListener("click", event => {
  const button = event.currentTarget;
  button.disabled = true;
  button.textContent = "Wait";
  const delay = 700 + Math.random() * 1200;
  setTimeout(() => {
    button.disabled = false;
    button.textContent = "Click now";
    lastReactionStart = Date.now();
    const listener = () => {
      reactionMs = Date.now() - lastReactionStart;
      button.textContent = "Reaction Test";
      button.removeEventListener("click", listener);
      currentSample();
    };
    button.addEventListener("click", listener, { once: true });
  }, delay);
});

qs("#recordBaseline").addEventListener("click", async () => {
  const data = await api("/api/fatigue/baseline", { method: "POST", body: JSON.stringify({ sample: currentSample() }) });
  renderCognitive(data.assessment);
  toast("Baseline updated locally.");
});

qs("#assessCognitive").addEventListener("click", async () => {
  renderCognitive(await api("/api/fatigue/assess", { method: "POST", body: JSON.stringify({ sample: currentSample() }) }));
});

qs("#decisionForm").addEventListener("submit", async event => {
  event.preventDefault();
  const payload = formJson(event.currentTarget);
  if (qs("[name='include_sample']", event.currentTarget).checked) payload.sample = currentSample();
  renderDecision(await api("/api/decision", { method: "POST", body: JSON.stringify(payload) }));
});

currentSample();
refreshStatus().catch(error => toast(error.message));
