import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import {
  Presentation,
  PresentationFile,
} from "file:///C:/Users/osid-/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");
const WORKSPACE = path.join(ROOT, "tmp", "presentation", "cognitive-vault-defense");
const TMP = path.join(WORKSPACE, "tmp");
const PREVIEW = path.join(TMP, "preview");
const LAYOUT = path.join(TMP, "layout");
const QA = path.join(TMP, "qa");
const OUTPUT = path.join(ROOT, "outputs", "presentation");
const FINAL = path.join(OUTPUT, "CognitiveVault_Defense.pptx");

const W = 1280;
const H = 720;
const colors = {
  ink: "#172033",
  muted: "#637089",
  line: "#d9e0ec",
  surface: "#f5f7fb",
  white: "#ffffff",
  brand: "#2156d9",
  brandDark: "#173fa5",
  teal: "#087f8c",
  amber: "#b86b00",
  danger: "#b42318",
  green: "#067647",
};

async function writeBlob(filePath, blob) {
  await fs.writeFile(filePath, new Uint8Array(await blob.arrayBuffer()));
}

function addText(slide, text, position, style = {}) {
  const shape = slide.shapes.add({
    geometry: "textbox",
    position,
    fill: "none",
    line: { style: "solid", fill: "none", width: 0 },
  });
  shape.text = text;
  shape.text.style = {
    typeface: style.typeface || "Aptos",
    fontSize: style.fontSize || 24,
    bold: Boolean(style.bold),
    color: style.color || colors.ink,
    alignment: style.alignment || "left",
  };
  return shape;
}

function addTitle(slide, eyebrow, title, subtitle) {
  addText(slide, eyebrow, { left: 72, top: 48, width: 460, height: 28 }, {
    fontSize: 13,
    bold: true,
    color: colors.teal,
  });
  addText(slide, title, { left: 72, top: 86, width: 760, height: 110 }, {
    fontSize: 42,
    bold: true,
    color: colors.ink,
  });
  if (subtitle) {
    addText(slide, subtitle, { left: 72, top: 202, width: 760, height: 64 }, {
      fontSize: 21,
      color: colors.muted,
    });
  }
}

function addFooter(slide, index) {
  addText(slide, "CognitiveVault research prototype", { left: 72, top: 674, width: 360, height: 24 }, {
    fontSize: 11,
    color: colors.muted,
  });
  addText(slide, String(index).padStart(2, "0"), { left: 1168, top: 670, width: 40, height: 28 }, {
    fontSize: 13,
    bold: true,
    color: colors.muted,
    alignment: "right",
  });
}

function addPanel(slide, x, y, w, h, title, body, accent = colors.brand) {
  slide.shapes.add({
    geometry: "roundRect",
    position: { left: x, top: y, width: w, height: h },
    fill: colors.white,
    line: { style: "solid", fill: colors.line, width: 1 },
    borderRadius: "rounded-lg",
    shadow: "shadow-sm",
  });
  slide.shapes.add({
    geometry: "rect",
    position: { left: x, top: y, width: 8, height: h },
    fill: accent,
    line: { style: "solid", fill: accent, width: 0 },
  });
  addText(slide, title, { left: x + 24, top: y + 18, width: w - 48, height: 34 }, {
    fontSize: 22,
    bold: true,
    color: colors.ink,
  });
  addText(slide, body, { left: x + 24, top: y + 60, width: w - 48, height: h - 74 }, {
    fontSize: 17,
    color: colors.muted,
  });
}

function addBadge(slide, text, x, y, fill) {
  slide.shapes.add({
    geometry: "roundRect",
    position: { left: x, top: y, width: 168, height: 36 },
    fill,
    line: { style: "solid", fill, width: 0 },
    borderRadius: "rounded-lg",
  });
  addText(slide, text, { left: x, top: y + 7, width: 168, height: 24 }, {
    fontSize: 13,
    bold: true,
    color: colors.white,
    alignment: "center",
  });
}

function addArrow(slide, text, x, y) {
  addText(slide, text, { left: x, top: y, width: 70, height: 32 }, {
    fontSize: 24,
    bold: true,
    color: colors.brand,
    alignment: "center",
  });
}

async function main() {
  await fs.mkdir(PREVIEW, { recursive: true });
  await fs.mkdir(LAYOUT, { recursive: true });
  await fs.mkdir(QA, { recursive: true });
  await fs.mkdir(OUTPUT, { recursive: true });

  await fs.writeFile(path.join(TMP, "source-notes.txt"), [
    "Source notes for CognitiveVault defense deck",
    "- Project source code in this repository supports implementation claims.",
    "- Report references support standards and related-work claims.",
    "- No external logos, product screenshots, or invented performance metrics are used.",
    "- The deck intentionally labels the system as a prototype.",
    "",
  ].join("\n"));

  await fs.writeFile(path.join(TMP, "slide-plan.txt"), [
    "Create-mode deck plan",
    "Palette: white/surface base, ink text, blue primary, teal accent, amber/danger/green status colors.",
    "Fonts: Aptos Display style for headings through Aptos typeface; Aptos body.",
    "Slides: cover, problem, architecture, crypto, site risk, cognitive state, demo flow, limitations/defense.",
    "All slides use editable shapes and text.",
    "",
  ].join("\n"));

  const presentation = Presentation.create({ slideSize: { width: W, height: H } });

  // 1. Cover
  {
    const slide = presentation.slides.add();
    slide.background.fill = colors.surface;
    addText(slide, "COGNITIVE CYBER DEFENSE", { left: 72, top: 64, width: 520, height: 30 }, {
      fontSize: 13,
      bold: true,
      color: colors.teal,
    });
    addText(slide, "CognitiveVault", { left: 72, top: 134, width: 650, height: 82 }, {
      fontSize: 58,
      bold: true,
      color: colors.ink,
    });
    addText(slide, "A local password-manager prototype that checks site risk and user state before releasing credentials.", { left: 72, top: 228, width: 670, height: 84 }, {
      fontSize: 24,
      color: colors.muted,
    });
    addBadge(slide, "Argon2id", 72, 354, colors.brand);
    addBadge(slide, "AES-GCM", 252, 354, colors.teal);
    addBadge(slide, "Local-first", 432, 354, colors.green);
    slide.shapes.add({
      geometry: "roundRect",
      position: { left: 820, top: 94, width: 344, height: 430 },
      fill: colors.white,
      line: { style: "solid", fill: colors.line, width: 1 },
      borderRadius: "rounded-lg",
      shadow: "shadow-sm",
    });
    addText(slide, "Before autofill", { left: 864, top: 134, width: 260, height: 34 }, {
      fontSize: 24,
      bold: true,
    });
    addPanel(slide, 858, 196, 268, 76, "Site risk", "URL, domain, TLS, similarity", colors.brand);
    addPanel(slide, 858, 292, 268, 76, "User state", "Fresh, Routine, Fatigued", colors.teal);
    addPanel(slide, 858, 388, 268, 76, "Decision", "Allow, confirm, delay, block", colors.amber);
    addFooter(slide, 1);
  }

  // 2. Problem
  {
    const slide = presentation.slides.add();
    slide.background.fill = colors.white;
    addTitle(slide, "WHY THIS PROJECT EXISTS", "Autofill is not just convenience", "A password manager should decide whether this is a safe moment to release a secret.");
    addPanel(slide, 72, 318, 330, 214, "Single unlock problem", "A master password unlocks many accounts. The next critical question is when the software should release a stored credential.", colors.brand);
    addPanel(slide, 474, 318, 330, 214, "Blind website context", "Classic autofill treats a trusted login and a lookalike phishing page too similarly unless strict matching is used.", colors.danger);
    addPanel(slide, 876, 318, 330, 214, "Human state matters", "Fatigue and workload can reduce careful inspection, so warnings and friction should adapt to the situation.", colors.teal);
    addFooter(slide, 2);
  }

  // 3. Architecture
  {
    const slide = presentation.slides.add();
    slide.background.fill = colors.surface;
    addTitle(slide, "SYSTEM DESIGN", "Four local components plus one UI layer", "The extension never reads the vault directly; it asks the local decision API.");
    const y = 330;
    addPanel(slide, 72, y, 180, 126, "Vault", "Argon2id\nAES-GCM\nlocal file", colors.brand);
    addArrow(slide, "->", 252, y + 42);
    addPanel(slide, 303, y, 180, 126, "Risk", "URL features\nTLS signals\nexplanations", colors.danger);
    addArrow(slide, "->", 483, y + 42);
    addPanel(slide, 534, y, 180, 126, "Fatigue", "baseline\naggregate\nstate class", colors.teal);
    addArrow(slide, "->", 714, y + 42);
    addPanel(slide, 765, y, 180, 126, "Matrix", "allow\nconfirm\ndelay/block", colors.amber);
    addArrow(slide, "->", 945, y + 42);
    addPanel(slide, 996, y, 180, 126, "UI", "dashboard\nextension", colors.green);
    addFooter(slide, 3);
  }

  // 4. Crypto
  {
    const slide = presentation.slides.add();
    slide.background.fill = colors.white;
    addTitle(slide, "CRYPTOGRAPHIC FOUNDATION", "Boring on purpose", "The vault layer uses standard primitives through a maintained library, not custom crypto.");
    addPanel(slide, 86, 318, 330, 210, "1. Master password", "The password is used only to derive a session key. It is not stored in the vault file.", colors.brand);
    addPanel(slide, 476, 318, 330, 210, "2. Argon2id KDF", "Random salt plus memory-hard derivation makes offline guessing more expensive than fast hashing.", colors.teal);
    addPanel(slide, 866, 318, 330, 210, "3. AES-256-GCM", "Encrypted vault content is authenticated. Tampering causes decryption failure.", colors.green);
    addFooter(slide, 4);
  }

  // 5. Risk model
  {
    const slide = presentation.slides.add();
    slide.background.fill = colors.surface;
    addTitle(slide, "SITE-RISK MODEL", "Explainable by construction", "The prototype uses a transparent linear model, so contribution = feature value times weight.");
    addPanel(slide, 72, 300, 272, 238, "URL signals", "- no HTTPS\n- IP hostname\n- punycode\n- digits/hyphens\n- login keywords", colors.brand);
    addPanel(slide, 376, 300, 272, 238, "Domain signals", "- protected-domain similarity\n- brand token in subdomain\n- suspicious TLD\n- subdomain depth", colors.danger);
    addPanel(slide, 680, 300, 272, 238, "TLS signals", "- unavailable TLS\n- invalid certificate\n- very new certificate\n- expires soon", colors.teal);
    addPanel(slide, 984, 300, 224, 238, "Output", "Low\nMedium\nHigh\nCritical\nplus top reasons", colors.amber);
    addFooter(slide, 5);
  }

  // 6. Cognitive state
  {
    const slide = presentation.slides.add();
    slide.background.fill = colors.white;
    addTitle(slide, "COGNITIVE-STATE ESTIMATOR", "Local aggregate behavior only", "This is a privacy-sensitive signal, so the prototype stores only baseline summaries.");
    addPanel(slide, 84, 314, 320, 218, "Signals", "- typing speed\n- typo markers\n- correction rate\n- reaction latency\n- mouse jitter", colors.teal);
    addPanel(slide, 480, 314, 320, 218, "Baseline", "A running mean creates a per-user reference. The demo can update it locally from the dashboard.", colors.brand);
    addPanel(slide, 876, 314, 320, 218, "States", "Fresh\nRoutine\nFatigued\n\nUsed by the decision matrix, not as a medical claim.", colors.amber);
    addFooter(slide, 6);
  }

  // 7. Demo flow
  {
    const slide = presentation.slides.add();
    slide.background.fill = colors.surface;
    addTitle(slide, "DEMO FLOW", "What I can show live", "The demo moves from vault creation to extension-controlled autofill.");
    const steps = [
      ["Start app", "python -m cognitive_vault.cli serve"],
      ["Create vault", "demo master password + protected domains"],
      ["Analyze URLs", "trusted vs lookalike hostname"],
      ["Assess state", "typing probe + reaction test"],
      ["Request autofill", "extension asks local API first"],
    ];
    steps.forEach(([title, body], index) => {
      const x = 78 + index * 232;
      slide.shapes.add({
        geometry: "ellipse",
        position: { left: x, top: 322, width: 52, height: 52 },
        fill: index % 2 ? colors.teal : colors.brand,
        line: { style: "solid", fill: "none", width: 0 },
      });
      addText(slide, String(index + 1), { left: x, top: 335, width: 52, height: 28 }, {
        fontSize: 20,
        bold: true,
        color: colors.white,
        alignment: "center",
      });
      addText(slide, title, { left: x - 26, top: 394, width: 170, height: 30 }, {
        fontSize: 20,
        bold: true,
        alignment: "center",
      });
      addText(slide, body, { left: x - 50, top: 434, width: 218, height: 78 }, {
        fontSize: 15,
        color: colors.muted,
        alignment: "center",
      });
      if (index < steps.length - 1) addArrow(slide, "->", x + 136, 330);
    });
    addFooter(slide, 7);
  }

  // 8. Limitations
  {
    const slide = presentation.slides.add();
    slide.background.fill = colors.white;
    addTitle(slide, "LIMITATIONS AND DEFENSE", "Strong project, modest claims", "The honest boundary is part of the research contribution.");
    addPanel(slide, 86, 304, 340, 236, "Not production-ready", "No sync, recovery, secure memory wipe, audit, or hardened extension permission model.", colors.danger);
    addPanel(slide, 470, 304, 340, 236, "Not validated ML", "Risk weights are calibrated for demonstration. Fatigue rules need a real user study.", colors.amber);
    addPanel(slide, 854, 304, 340, 236, "What works", "A full local loop: encrypted vault, risk explanations, cognitive state, decision API, dashboard, extension.", colors.green);
    addFooter(slide, 8);
  }

  for (const [index, slide] of presentation.slides.items.entries()) {
    const stem = `slide-${String(index + 1).padStart(2, "0")}`;
    await writeBlob(path.join(PREVIEW, `${stem}.png`), await presentation.export({ slide, format: "png", scale: 1 }));
    const layout = await slide.export({ format: "layout" });
    await fs.writeFile(path.join(LAYOUT, `${stem}.layout.json`), await layout.text());
  }

  await writeBlob(path.join(PREVIEW, "deck-montage.webp"), await presentation.export({ format: "webp", montage: true, scale: 1 }));
  const pptx = await PresentationFile.exportPptx(presentation);
  await pptx.save(FINAL);

  await fs.writeFile(path.join(QA, "visual-qa.txt"), [
    "Visual QA",
    "- Rendered all 8 slides to PNG.",
    "- Rendered deck montage to preview/deck-montage.webp.",
    "- Slides use editable text and shapes, not full-slide bitmaps.",
    "- No invented metrics, screenshots, or logos are used.",
    "- Final file: " + FINAL,
    "",
  ].join("\n"));

  console.log(JSON.stringify({ final: FINAL, preview: PREVIEW, slides: presentation.slides.items.length }, null, 2));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
