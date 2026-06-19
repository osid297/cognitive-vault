import fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import { pathToFileURL } from "node:url";

const artifactModulePath =
  process.env.ARTIFACT_TOOL_MODULE ||
  "C:/Users/osid-/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";

const { Presentation, PresentationFile } = await import(pathToFileURL(artifactModulePath).href);

const projectRoot = process.cwd();
const outputDir = path.join(projectRoot, "outputs");
const finalPptx = path.join(outputDir, "CognitiveVault_Defense.pptx");
const scratchRoot = path.join(os.tmpdir(), "codex-presentations", "manual-cognitive-vault", "defense-deck");
const tmpDir = path.join(scratchRoot, "tmp");
const previewDir = path.join(tmpDir, "preview");
const layoutDir = path.join(tmpDir, "layout");
const qaDir = path.join(tmpDir, "qa");

const W = 1280;
const H = 720;
const page = { left: 64, top: 52, width: 1152, height: 612 };

const colors = {
  ink: "#17212B",
  muted: "#66737F",
  bg: "#F4F7F8",
  panel: "#FFFFFF",
  line: "#D7DEE3",
  green: "#1F7A5A",
  greenDark: "#155D45",
  blue: "#2E5AAC",
  amber: "#A66412",
  red: "#AD3434",
};

const fonts = {
  heading: "Aptos Display",
  body: "Aptos",
  mono: "Consolas",
};

function addText(slide, text, position, options = {}) {
  const shape = slide.shapes.add({
    geometry: "textbox",
    position,
    fill: "none",
    line: { style: "solid", fill: "none", width: 0 },
  });
  shape.text = text;
  shape.text.style = {
    fontSize: options.size ?? 22,
    color: options.color ?? colors.ink,
    bold: options.bold ?? false,
    typeface: options.typeface ?? fonts.body,
    alignment: options.alignment ?? "left",
  };
  return shape;
}

function addTitle(slide, title, kicker = "COGNITIVEVAULT") {
  addText(slide, kicker, { left: page.left, top: 38, width: 360, height: 24 }, {
    size: 13,
    bold: true,
    color: colors.green,
  });
  addText(slide, title, { left: page.left, top: 78, width: 860, height: 72 }, {
    size: 38,
    bold: true,
    typeface: fonts.heading,
  });
}

function addFooter(slide, index, note = "Local research prototype | No cloud telemetry") {
  addText(slide, note, { left: page.left, top: 675, width: 760, height: 24 }, {
    size: 11,
    color: colors.muted,
  });
  addText(slide, String(index).padStart(2, "0"), { left: 1160, top: 675, width: 56, height: 24 }, {
    size: 11,
    bold: true,
    color: colors.muted,
    alignment: "right",
  });
}

function addPanel(slide, position, fill = colors.panel, line = colors.line) {
  return slide.shapes.add({
    geometry: "roundRect",
    position,
    fill,
    line: { style: "solid", fill: line, width: 1 },
    borderRadius: "rounded-lg",
  });
}

function addBulletPanel(slide, title, bullets, position, accent = colors.green) {
  addPanel(slide, position);
  slide.shapes.add({
    geometry: "rect",
    position: { left: position.left, top: position.top, width: 7, height: position.height },
    fill: accent,
    line: { style: "solid", fill: accent, width: 0 },
  });
  addText(slide, title, { left: position.left + 24, top: position.top + 20, width: position.width - 48, height: 32 }, {
    size: 22,
    bold: true,
  });
  addText(slide, bullets.map((item) => `- ${item}`).join("\n"), {
    left: position.left + 24,
    top: position.top + 68,
    width: position.width - 48,
    height: position.height - 86,
  }, {
    size: 18,
    color: colors.muted,
  });
}

function addChip(slide, text, position, fill) {
  addPanel(slide, position, fill, fill);
  addText(slide, text, {
    left: position.left + 12,
    top: position.top + 8,
    width: position.width - 24,
    height: position.height - 12,
  }, {
    size: 16,
    bold: true,
    color: "#FFFFFF",
    alignment: "center",
  });
}

function createDeck() {
  const presentation = Presentation.create({ slideSize: { width: W, height: H } });

  // 1. Cover
  {
    const slide = presentation.slides.add();
    slide.background.fill = colors.bg;
    addText(slide, "COGNITIVE CYBER DEFENSE", { left: page.left, top: 74, width: 420, height: 24 }, {
      size: 14,
      bold: true,
      color: colors.green,
    });
    addText(slide, "CognitiveVault", { left: page.left, top: 126, width: 650, height: 78 }, {
      size: 62,
      bold: true,
      typeface: fonts.heading,
    });
    addText(slide, "A local password-manager prototype that adds security friction when the site looks risky or the user appears overloaded.", {
      left: page.left,
      top: 222,
      width: 610,
      height: 92,
    }, {
      size: 24,
      color: colors.muted,
    });
    addPanel(slide, { left: 780, top: 96, width: 390, height: 450 }, colors.panel);
    ["Encrypted vault", "Explainable site risk", "Cognitive-state estimate", "Decision matrix"].forEach((item, i) => {
      const y = 136 + i * 88;
      addChip(slide, String(i + 1), { left: 820, top: y, width: 46, height: 46 }, [colors.green, colors.blue, colors.amber, colors.red][i]);
      addText(slide, item, { left: 892, top: y + 8, width: 230, height: 36 }, { size: 23, bold: true });
    });
    addFooter(slide, 1, "Defense deck | Fill student name before submission");
  }

  // 2. Problem
  {
    const slide = presentation.slides.add();
    slide.background.fill = colors.bg;
    addTitle(slide, "Problem: password managers are often context-blind");
    addBulletPanel(slide, "The normal benefit", [
      "Users no longer need to memorize many unique passwords.",
      "Strong generated passwords reduce reuse and guessing risk.",
      "A master password becomes the main human-facing secret.",
    ], { left: 74, top: 186, width: 500, height: 330 }, colors.green);
    addBulletPanel(slide, "The remaining risk", [
      "Autofill can still assist the user on a suspicious login page.",
      "Warnings are easy to ignore under pressure or fatigue.",
      "A local decision layer can add friction before credentials are exposed.",
    ], { left: 626, top: 186, width: 500, height: 330 }, colors.red);
    addFooter(slide, 2, "Claim boundary: adds risk-aware friction, does not prevent phishing by itself");
  }

  // 3. Architecture
  {
    const slide = presentation.slides.add();
    slide.background.fill = colors.bg;
    addTitle(slide, "Architecture: four local components");
    const boxes = [
      ["Vault", "Argon2id key derivation\nAES-256-GCM vault encryption", colors.green],
      ["Site Risk", "URL lexical checks\nDomain similarity\nOptional TLS certificate check", colors.blue],
      ["Cognitive State", "Typing speed\nTypo rate\nLocal baseline only", colors.amber],
      ["Decision Matrix", "Allow\nConfirm\nDelay\nBlock", colors.red],
    ];
    boxes.forEach(([title, body, color], i) => {
      const x = 74 + i * 284;
      addPanel(slide, { left: x, top: 202, width: 242, height: 250 });
      addChip(slide, title, { left: x + 24, top: 226, width: 156, height: 38 }, color);
      addText(slide, body, { left: x + 24, top: 288, width: 194, height: 120 }, { size: 18, color: colors.muted });
      if (i < boxes.length - 1) {
        slide.shapes.add({
          geometry: "rightArrow",
          position: { left: x + 248, top: 306, width: 46, height: 34 },
          fill: colors.line,
          line: { style: "solid", fill: colors.line, width: 0 },
        });
      }
    });
    addText(slide, "Everything runs locally. There is no vault cloud, no telemetry API, and no remote reputation service.", {
      left: 150,
      top: 520,
      width: 980,
      height: 42,
    }, { size: 22, bold: true, alignment: "center" });
    addFooter(slide, 3);
  }

  // 4. Crypto
  {
    const slide = presentation.slides.add();
    slide.background.fill = colors.bg;
    addTitle(slide, "Cryptographic foundation");
    addBulletPanel(slide, "Implemented", [
      "Master password is never stored.",
      "A 256-bit key is derived per session with Argon2id.",
      "Vault payload is encrypted with AES-256-GCM.",
      "Wrong password or tampered ciphertext fails decryption.",
    ], { left: 74, top: 180, width: 520, height: 360 }, colors.green);
    addPanel(slide, { left: 660, top: 196, width: 442, height: 260 }, "#F9FBFC");
    addText(slide, "Vault file shape", { left: 696, top: 224, width: 240, height: 30 }, { size: 22, bold: true });
    addText(slide, "{\n  \"version\": 1,\n  \"kdf\": \"argon2id\",\n  \"cipher\": \"aes-256-gcm\",\n  \"nonce\": \"...\",\n  \"ciphertext\": \"...\"\n}", {
      left: 696,
      top: 270,
      width: 360,
      height: 150,
    }, { size: 19, color: colors.ink, typeface: fonts.mono });
    addFooter(slide, 4, "Sources: RFC 9106 for Argon2id; NIST SP 800-38D for GCM");
  }

  // 5. Risk scoring
  {
    const slide = presentation.slides.add();
    slide.background.fill = colors.bg;
    addTitle(slide, "Site risk classifier: explainable by design");
    addPanel(slide, { left: 74, top: 178, width: 520, height: 376 });
    addText(slide, "Demo URL", { left: 104, top: 206, width: 160, height: 30 }, { size: 18, bold: true, color: colors.muted });
    addText(slide, "http://examp1e.com/login", { left: 104, top: 246, width: 420, height: 36 }, { size: 25, bold: true, typeface: fonts.mono });
    addChip(slide, "Critical 84/100", { left: 104, top: 308, width: 190, height: 42 }, colors.red);
    addText(slide, "Feature contributions", { left: 104, top: 386, width: 300, height: 28 }, { size: 19, bold: true });
    addText(slide, "+35  HTTP instead of HTTPS\n+35  Similar to example.com\n +4  Contains digit substitution", {
      left: 104,
      top: 424,
      width: 430,
      height: 96,
    }, { size: 20, color: colors.muted, typeface: fonts.mono });
    addBulletPanel(slide, "Why this is defendable", [
      "The prototype does not claim validated phishing detection.",
      "Every score is visible as a feature contribution.",
      "SHAP is future work because it needs a trained model and labeled data.",
    ], { left: 650, top: 178, width: 480, height: 376 }, colors.blue);
    addFooter(slide, 5, "Sources: Silver et al. 2014; Dhamija et al. 2006; Akhawe and Felt 2013");
  }

  // 6. Cognitive state + decision
  {
    const slide = presentation.slides.add();
    slide.background.fill = colors.bg;
    addTitle(slide, "Cognitive state changes the security action");
    addBulletPanel(slide, "Fatigue estimator", [
      "Records local aggregate typing speed and typo rate.",
      "Compares current sample to local baseline.",
      "Outputs Fresh, Routine, or Fatigued.",
      "Does not diagnose fatigue; it is a weak context signal.",
    ], { left: 74, top: 178, width: 474, height: 360 }, colors.amber);
    addPanel(slide, { left: 612, top: 178, width: 516, height: 360 });
    addText(slide, "Decision matrix example", { left: 646, top: 212, width: 340, height: 34 }, { size: 25, bold: true });
    const matrix = [
      ["Low", "Routine", "allow_autofill", colors.green],
      ["Medium", "Fatigued", "delay_and_confirm", colors.blue],
      ["High", "Fatigued", "block_and_cooldown", colors.amber],
      ["Critical", "Fatigued", "block_and_cooldown", colors.red],
    ];
    matrix.forEach(([risk, state, action, color], i) => {
      const y = 268 + i * 52;
      addChip(slide, risk, { left: 646, top: y, width: 106, height: 34 }, color);
      addText(slide, state, { left: 778, top: y + 5, width: 110, height: 28 }, { size: 17, color: colors.muted });
      addText(slide, action, { left: 900, top: y + 5, width: 210, height: 28 }, { size: 17, bold: true, typeface: fonts.mono });
    });
    addFooter(slide, 6, "Source: Zhuo et al. 2024 motivates workload/state as relevant context");
  }

  // 7. Demo flow
  {
    const slide = presentation.slides.add();
    slide.background.fill = colors.bg;
    addTitle(slide, "Demo flow to show during evaluation");
    const steps = [
      ["1", "Create vault", "Master password derives key; encrypted vault file is created.", colors.green],
      ["2", "Add credential", "Example Bank is stored locally and encrypted at rest.", colors.green],
      ["3", "Analyze URL", "examp1e.com is scored as Critical with visible reasons.", colors.red],
      ["4", "Run decision", "Fatigued + Critical returns block_and_cooldown.", colors.red],
    ];
    steps.forEach(([num, title, body, color], i) => {
      const y = 178 + i * 92;
      addChip(slide, num, { left: 92, top: y, width: 48, height: 48 }, color);
      addText(slide, title, { left: 170, top: y + 2, width: 260, height: 32 }, { size: 24, bold: true });
      addText(slide, body, { left: 170, top: y + 40, width: 820, height: 30 }, { size: 19, color: colors.muted });
    });
    addFooter(slide, 7, "Main demo URL: http://127.0.0.1:8765/");
  }

  // 8. Limitations
  {
    const slide = presentation.slides.add();
    slide.background.fill = colors.bg;
    addTitle(slide, "Limitations: strict but honest");
    addBulletPanel(slide, "Not production software", [
      "No browser extension or real autofill integration.",
      "No secure recovery, memory locking, sharing, or sync.",
      "No professional security audit.",
    ], { left: 74, top: 178, width: 340, height: 350 }, colors.red);
    addBulletPanel(slide, "Not validated ML", [
      "Risk classifier is transparent scoring.",
      "No labeled phishing dataset was used.",
      "SHAP belongs in future work with a trained local model.",
    ], { left: 464, top: 178, width: 340, height: 350 }, colors.amber);
    addBulletPanel(slide, "Human signal is weak", [
      "Typing speed can change for many reasons.",
      "Estimator should add friction, not lock users out permanently.",
      "Real deployment needs user study and privacy review.",
    ], { left: 854, top: 178, width: 340, height: 350 }, colors.blue);
    addFooter(slide, 8);
  }

  // 9. Defense closing
  {
    const slide = presentation.slides.add();
    slide.background.fill = colors.bg;
    addTitle(slide, "What I can defend");
    addBulletPanel(slide, "Implementation", [
      "The vault encrypts and decrypts real credential data.",
      "The UI and CLI call the same Python modules.",
      "The risk output is explainable feature by feature.",
      "Automated tests cover the core behavior.",
    ], { left: 74, top: 178, width: 500, height: 360 }, colors.green);
    addBulletPanel(slide, "Research posture", [
      "I avoid fake results and fake citations.",
      "I state limitations clearly.",
      "I frame the contribution as risk-aware friction.",
      "Future work is specific: extension, dataset, ML, SHAP, user study.",
    ], { left: 626, top: 178, width: 500, height: 360 }, colors.blue);
    addFooter(slide, 9, "Suggested final sentence: this is a working prototype, not a commercial password manager");
  }

  // 10. Sources
  {
    const slide = presentation.slides.add();
    slide.background.fill = colors.bg;
    addTitle(slide, "Sources used in the report");
    addText(slide, [
      "Biryukov et al., RFC 9106: Argon2 Memory-Hard Function, 2021.",
      "Dworkin, NIST SP 800-38D: Galois/Counter Mode, 2007.",
      "Temoshok et al., NIST SP 800-63B-4, 2025.",
      "Silver et al., Password Managers: Attacks and Defenses, USENIX Security 2014.",
      "Dhamija, Tygar, Hearst, Why Phishing Works, CHI 2006.",
      "Akhawe and Felt, Alice in Warningland, USENIX Security 2013.",
      "Zhuo et al., Impact of Workload on Phishing Susceptibility, USEC 2024.",
    ].map((item) => `- ${item}`).join("\n"), {
      left: 92,
      top: 180,
      width: 1050,
      height: 380,
    }, { size: 20, color: colors.ink });
    addFooter(slide, 10, "Full BibTeX is in report/references.bib");
  }

  return presentation;
}

async function writeBlob(filePath, blob) {
  await fs.writeFile(filePath, new Uint8Array(await blob.arrayBuffer()));
}

async function main() {
  await fs.mkdir(outputDir, { recursive: true });
  await fs.mkdir(previewDir, { recursive: true });
  await fs.mkdir(layoutDir, { recursive: true });
  await fs.mkdir(qaDir, { recursive: true });

  await fs.writeFile(path.join(tmpDir, "source-notes.txt"), [
    "CognitiveVault defense deck source notes",
    "",
    "Project files: README.md, docs/project_specification.md, docs/defense_briefing.md, report/main.tex.",
    "External sources: same sources listed in report/references.bib.",
    "No logos, external images, private data, or invented metrics are used.",
    "All UI screenshots are omitted; the live localhost dashboard is shown during the demo.",
    "",
  ].join("\n"));

  await fs.writeFile(path.join(tmpDir, "slide-plan.txt"), [
    "Create mode. 10-slide defense deck.",
    "Palette: background #F4F7F8, ink #17212B, dominant green #1F7A5A, supporting blue #2E5AAC, amber #A66412, red #AD3434.",
    "Fonts: Aptos Display for headings, Aptos for body, Consolas for code-like output.",
    "No generated images or unverified assets.",
  ].join("\n"));

  const presentation = createDeck();

  for (const [index, slide] of presentation.slides.items.entries()) {
    const stem = `slide-${String(index + 1).padStart(2, "0")}`;
    await writeBlob(path.join(previewDir, `${stem}.png`), await presentation.export({ slide, format: "png", scale: 1 }));
    await fs.writeFile(path.join(layoutDir, `${stem}.layout.json`), await (await slide.export({ format: "layout" })).text());
  }

  await writeBlob(path.join(previewDir, "deck-montage.webp"), await presentation.export({ format: "webp", montage: true, scale: 1 }));

  const pptx = await PresentationFile.exportPptx(presentation);
  await pptx.save(finalPptx);
  await fs.rm(`${finalPptx}.inspect.ndjson`, { force: true });

  await fs.writeFile(path.join(qaDir, "visual-qa.txt"), [
    "Visual QA summary",
    "",
    "- Rendered all 10 slides to PNG.",
    "- Created deck montage preview.",
    "- Layout uses large readable text and editable shapes.",
    "- No external logos or image assets used.",
    "- Remaining manual check: open PPTX in PowerPoint/Google Slides and confirm fonts render as expected on the submission machine.",
    "",
  ].join("\n"));

  const stat = await fs.stat(finalPptx);
  console.log(JSON.stringify({
    finalPptx,
    scratchRoot,
    slideCount: presentation.slides.items.length,
    bytes: stat.size,
  }, null, 2));
  process.exit(0);
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
