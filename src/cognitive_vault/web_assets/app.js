const sectionTitles = {
  vault: "Encrypted Vault",
  risk: "Site Risk",
  fatigue: "Cognitive State",
  decision: "Decision Matrix"
};

const timers = {
  calibrate: null,
  assess: null
};

const $ = (id) => document.getElementById(id);

async function postJson(path, payload) {
  const response = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || `Request failed with ${response.status}`);
  }
  return data;
}

function sharedVaultPayload() {
  return {
    vaultPath: $("vaultPath").value.trim(),
    masterPassword: $("masterPassword").value
  };
}

function domainsFrom(textareaId) {
  return $(textareaId).value
    .split(/[\n,]/)
    .map((item) => item.trim())
    .filter(Boolean);
}

function setResult(id, html) {
  $(id).innerHTML = html;
}

function showError(id, error) {
  setResult(id, `<div class="error-box">${escapeHtml(error.message || String(error))}</div>`);
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function tierClass(tier) {
  return String(tier || "low").toLowerCase();
}

function renderAnalysis(analysis) {
  const features = analysis.features.length
    ? analysis.features.map((feature) => {
        const sign = feature.contribution >= 0 ? "+" : "";
        return `
          <li>
            <div class="feature-meta">
              <span>${escapeHtml(feature.name)}: <span class="muted">${escapeHtml(feature.value)}</span></span>
              <span>${sign}${feature.contribution}</span>
            </div>
            <div class="muted">${escapeHtml(feature.explanation)}</div>
          </li>
        `;
      }).join("")
    : `<li><div class="muted">No notable risk features were detected.</div></li>`;

  return `
    <div class="analysis-box">
      <div class="risk-head">
        <div>
          <strong>${escapeHtml(analysis.host)}</strong>
          <div class="muted">${escapeHtml(analysis.url)}</div>
        </div>
        <span class="badge ${tierClass(analysis.tier)}">${escapeHtml(analysis.tier)} ${analysis.score}/100</span>
      </div>
      <div class="scorebar"><div style="width: ${analysis.score}%"></div></div>
      <ul class="features">${features}</ul>
    </div>
  `;
}

function renderEntries(entries, protectedDomains) {
  if (!entries.length) {
    return `<div class="notice">Vault is empty.</div>`;
  }
  const rows = entries.map((entry) => `
    <tr>
      <td>${escapeHtml(entry.service)}</td>
      <td>${escapeHtml(entry.username)}</td>
      <td>${escapeHtml(entry.url)}</td>
      <td>${escapeHtml(entry.notes || "")}</td>
    </tr>
  `).join("");
  return `
    <table class="entries-table">
      <thead>
        <tr><th>Service</th><th>Username</th><th>URL</th><th>Notes</th></tr>
      </thead>
      <tbody>${rows}</tbody>
    </table>
    <p class="muted">Protected domains: ${escapeHtml(protectedDomains.join(", ") || "none")}</p>
  `;
}

function renderDecision(decision) {
  return `
    <div class="decision-box">
      <div class="risk-head">
        <div>
          <strong>${escapeHtml(decision.action)}</strong>
          <div class="muted">${escapeHtml(decision.explanation)}</div>
        </div>
        <span class="badge ${tierClass(decision.severity)}">${escapeHtml(decision.severity)}</span>
      </div>
    </div>
  `;
}

function renderAssessment(assessment) {
  const reasons = assessment.reasons.map((reason) => `<li>${escapeHtml(reason)}</li>`).join("");
  return `
    <div class="analysis-box">
      <div class="risk-head">
        <div>
          <strong>${escapeHtml(assessment.state)}</strong>
          <div class="muted">${assessment.charactersPerSecond.toFixed(2)} chars/sec, ${(assessment.typoRate * 100).toFixed(2)}% typo rate</div>
        </div>
        <span class="badge ${assessment.state === "Fatigued" ? "critical" : assessment.state === "Fresh" ? "low" : "medium"}">${assessment.score}/100</span>
      </div>
      <ul class="features">${reasons}</ul>
    </div>
  `;
}

function syncSummary() {
  $("summaryVault").textContent = $("vaultPath").value.trim() || "cognitive.vault.json";
}

function newDemoPath() {
  $("vaultPath").value = `demo-data/demo-${Date.now()}.vault.json`;
  syncSummary();
}

function activateTab(name) {
  document.querySelectorAll(".tab").forEach((tab) => tab.classList.toggle("active", tab.dataset.tab === name));
  document.querySelectorAll(".tab-panel").forEach((panel) => panel.classList.toggle("active", panel.id === `panel-${name}`));
  $("sectionTitle").textContent = sectionTitles[name];
}

async function checkStatus() {
  try {
    const response = await fetch("/api/status");
    const data = await response.json();
    $("apiStatus").textContent = `Local API ${data.version}`;
    document.querySelector(".dot").className = "dot ready";
  } catch (error) {
    $("apiStatus").textContent = "Local API unavailable";
    document.querySelector(".dot").className = "dot error";
  }
}

async function createVault() {
  try {
    const data = await postJson("/api/vault/init", sharedVaultPayload());
    setResult("vaultResult", `<div class="notice">${escapeHtml(data.message)}</div>`);
    syncSummary();
  } catch (error) {
    showError("vaultResult", error);
  }
}

async function addCredential() {
  try {
    const data = await postJson("/api/vault/add", {
      ...sharedVaultPayload(),
      service: $("service").value,
      url: $("credentialUrl").value,
      username: $("username").value,
      password: $("credentialPassword").value,
      generate: $("generatePassword").checked,
      notes: $("notes").value
    });
    const generated = data.generatedPassword
      ? `<div class="generated">${escapeHtml(data.generatedPassword)}</div>`
      : "";
    setResult("vaultResult", `<div class="notice">${escapeHtml(data.message)}</div>${generated}`);
    await listVault();
  } catch (error) {
    showError("vaultResult", error);
  }
}

async function listVault() {
  try {
    const data = await postJson("/api/vault/list", sharedVaultPayload());
    setResult("vaultResult", renderEntries(data.entries, data.protectedDomains));
    syncSummary();
  } catch (error) {
    showError("vaultResult", error);
  }
}

async function analyzeRisk() {
  try {
    const data = await postJson("/api/risk/analyze", {
      ...sharedVaultPayload(),
      url: $("riskUrl").value,
      knownDomains: domainsFrom("knownDomains"),
      includeVaultDomains: $("riskUseVault").checked,
      includeNetwork: $("riskNetwork").checked
    });
    setResult("riskResult", renderAnalysis(data.analysis));
    $("summaryRisk").textContent = `${data.analysis.tier} ${data.analysis.score}/100`;
  } catch (error) {
    showError("riskResult", error);
  }
}

function startTimer(kind, inputId) {
  timers[kind] = performance.now();
  $(inputId).value = "";
  $(inputId).focus();
}

function elapsedSeconds(kind) {
  if (!timers[kind]) {
    return 0.001;
  }
  return Math.max(0.001, (performance.now() - timers[kind]) / 1000);
}

async function saveCalibration() {
  try {
    const data = await postJson("/api/fatigue/calibrate", {
      baselinePath: $("baselinePath").value,
      phrase: $("fatiguePhrase").value,
      typed: $("calibrateTyped").value,
      elapsedSeconds: elapsedSeconds("calibrate")
    });
    setResult("fatigueResult", `
      <div class="notice">
        ${escapeHtml(data.message)}<br>
        <span class="muted">${data.sample.charactersPerSecond.toFixed(2)} chars/sec, ${(data.sample.typoRate * 100).toFixed(2)}% typo rate</span>
      </div>
    `);
  } catch (error) {
    showError("fatigueResult", error);
  }
}

async function assessState() {
  try {
    const data = await postJson("/api/fatigue/assess", {
      baselinePath: $("baselinePath").value,
      phrase: $("fatiguePhrase").value,
      typed: $("assessTyped").value,
      elapsedSeconds: elapsedSeconds("assess")
    });
    setResult("fatigueResult", renderAssessment(data.assessment));
    $("summaryState").textContent = data.assessment.state;
    $("decisionState").value = data.assessment.state;
  } catch (error) {
    showError("fatigueResult", error);
  }
}

async function runDecision() {
  try {
    const data = await postJson("/api/decision", {
      ...sharedVaultPayload(),
      url: $("decisionUrl").value,
      state: $("decisionState").value,
      knownDomains: domainsFrom("decisionDomains"),
      includeVaultDomains: $("decisionUseVault").checked,
      includeNetwork: $("decisionNetwork").checked
    });
    setResult("decisionResult", renderAnalysis(data.analysis) + renderDecision(data.decision));
    $("summaryRisk").textContent = `${data.analysis.tier} ${data.analysis.score}/100`;
    $("summaryState").textContent = $("decisionState").value;
    $("summaryAction").textContent = data.decision.action;
  } catch (error) {
    showError("decisionResult", error);
  }
}

document.querySelectorAll(".tab").forEach((tab) => {
  tab.addEventListener("click", () => activateTab(tab.dataset.tab));
});

$("vaultPath").addEventListener("input", syncSummary);
$("newDemoPathBtn").addEventListener("click", newDemoPath);
$("createVaultBtn").addEventListener("click", createVault);
$("addCredentialBtn").addEventListener("click", addCredential);
$("listVaultBtn").addEventListener("click", listVault);
$("analyzeBtn").addEventListener("click", analyzeRisk);
$("startCalibrateBtn").addEventListener("click", () => startTimer("calibrate", "calibrateTyped"));
$("saveCalibrateBtn").addEventListener("click", saveCalibration);
$("startAssessBtn").addEventListener("click", () => startTimer("assess", "assessTyped"));
$("assessBtn").addEventListener("click", assessState);
$("decideBtn").addEventListener("click", runDecision);

syncSummary();
checkStatus();
