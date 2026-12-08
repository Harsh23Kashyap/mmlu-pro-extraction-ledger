import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

type Rule = "strict" | "paper" | "code_l2";
type Stage = "first" | "second" | "last_letter" | "none";
interface RuleScore { correct: number; accuracy_pct: number; stage_counts: Record<Stage, number>; stage_correct: Record<Stage, number>; }
interface Model { model: string; group: "base" | "tuned"; reported_pct: number | null; n: number; rescue_pts: number; unparsed_pct: number; rules: Record<Rule, RuleScore>; }

const PREFS_KEY = "mmlu-pro-ledger-prefs";
const STAGES: Stage[] = ["first", "second", "last_letter", "none"];
const STAGE_LABEL: Record<Stage, string> = {
  first: "regex 1, \"answer is (X)\"",
  second: "regex 2, \"Answer: X\"",
  last_letter: "last standalone letter",
  none: "no match",
};
const RULE_LABEL: Record<Rule, string> = { strict: "strict", paper: "paper", code_l2: "code level 2" };
const FALLBACK_STAGES = new Set<Stage>(["last_letter", "none"]);

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const themeBtn = document.querySelector<HTMLButtonElement>("#theme")!;

const prefs = readPrefs(PREFS_KEY, { theme: "auto", model: "Qwen1.5-7B-Chat", compare: "Llama-3.1-70B", rule: "code_l2" as Rule });
const fmt = (v: number, d = 3) => v.toFixed(d);
const count = (v: number) => v.toLocaleString("en-US");
const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);

function applyTheme(): void {
  const dark = prefs.theme === "dark" || (prefs.theme === "auto" && window.matchMedia("(prefers-color-scheme: dark)").matches);
  document.documentElement.dataset.theme = dark ? "dark" : "light";
  themeBtn.setAttribute("aria-pressed", String(dark));
  themeBtn.textContent = dark ? "Light page" : "Dark page";
}

function ruleStage(rule: Rule, stage: Stage): string {
  if (stage === "none") return rule === "strict" ? "counted wrong" : "random letter";
  return STAGE_LABEL[stage];
}

function ledgerBar(m: Model, rule: Rule, active: number | null): string {
  const r = m.rules[rule];
  const segs = STAGES.map((s, i) => {
    const n = r.stage_counts[s];
    if (n === 0) return "";
    const right = r.stage_correct[s];
    const cls = `seg ${FALLBACK_STAGES.has(s) ? "fallback" : "regex"}${active !== null && active !== i ? " dim" : ""}`;
    return `<div class="${cls}" style="flex-grow:${n}"><div class="right" style="width:${(100 * right) / n}%"></div></div>`;
  }).join("");
  const rows = STAGES.map((s, i) => {
    const n = r.stage_counts[s];
    const cls = `${FALLBACK_STAGES.has(s) ? "fallback" : "regex"}${active !== null && active !== i ? " dim" : ""}`;
    return `<li class="${cls}"><span class="key" aria-hidden="true"></span><span class="lbl">${esc(ruleStage(rule, s))}</span><span class="num">${count(n)} rows, ${count(r.stage_correct[s])} right</span></li>`;
  }).join("");
  return `<div class="bar" role="img" aria-label="${esc(m.model)}: ${count(m.n)} rows by extraction stage under the ${RULE_LABEL[rule]} rule">${segs}</div><ul class="stage-list">${rows}</ul>`;
}

function card(m: Model, rule: Rule, active: number | null): string {
  const r = m.rules[rule];
  const reported = m.reported_pct === null ? "not in Table 2" : `Table 2: ${fmt(m.reported_pct, 1)}`;
  return `<h3>${esc(m.model)} <span class="group">${m.group}</span></h3>
    <dl class="pair-list">
      <dt>Accuracy, ${RULE_LABEL[rule]} rule</dt><dd class="num">${fmt(r.accuracy_pct)} (${count(r.correct)} of ${count(m.n)})</dd>
      <dt>Rescue share</dt><dd class="num">${fmt(m.rescue_pts)} points</dd>
      <dt>Unparsed by both regexes</dt><dd class="num">${fmt(m.unparsed_pct)}%</dd>
      <dt>Reported</dt><dd class="num">${reported}</dd>
    </dl>${ledgerBar(m, rule, active)}`;
}

function scatter(models: Model[], selected: string, compare: string): string {
  const W = 640, H = 340, L = 56, R = 16, T = 16, B = 48;
  const xMax = 25, yMax = 4;
  const x = (v: number) => L + (v / xMax) * (W - L - R);
  const y = (v: number) => H - B - (v / yMax) * (H - T - B);
  let g = "";
  for (let t = 0; t <= xMax; t += 5) g += `<line class="grid" x1="${x(t)}" x2="${x(t)}" y1="${T}" y2="${H - B}"/><text class="tick" x="${x(t)}" y="${H - B + 18}" text-anchor="middle">${t}</text>`;
  for (let t = 0; t <= yMax; t += 1) g += `<line class="grid" x1="${L}" x2="${W - R}" y1="${y(t)}" y2="${y(t)}"/><text class="tick" x="${L - 8}" y="${y(t) + 4}" text-anchor="end">${t}</text>`;
  g += `<text class="axis" x="${(L + W - R) / 2}" y="${H - 8}" text-anchor="middle">unparsed by both regexes, % of rows</text>`;
  g += `<text class="axis" transform="translate(14 ${(T + H - B) / 2}) rotate(-90)" text-anchor="middle">rescue share, points</text>`;
  const order = [...models].sort((a, b) => Number(a.model === selected || a.model === compare) - Number(b.model === selected || b.model === compare));
  for (const m of order) {
    const hi = m.model === selected ? " sel" : m.model === compare ? " cmp" : "";
    const cx = x(m.unparsed_pct), cy = y(m.rescue_pts);
    g += m.group === "base"
      ? `<circle class="mark base${hi}" cx="${cx}" cy="${cy}" r="5"><title>${esc(m.model)}</title></circle>`
      : `<rect class="mark tuned${hi}" x="${cx - 5}" y="${cy - 5}" width="10" height="10"><title>${esc(m.model)}</title></rect>`;
    if (hi) { const right = cx > W - 170; g += `<text class="mlabel${hi}" x="${right ? cx - 9 : cx + 9}" y="${cy - 8}" text-anchor="${right ? "end" : "start"}">${esc(m.model)}</text>`; }
  }
  return `<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="Scatter of unparsed rate against rescue share for ${models.length} models; selected ${esc(selected)}">${g}</svg>`;
}

function render(data: StudyData): void {
  const models = data.models as Model[];
  const byName = new Map(models.map((m) => [m.model, m]));
  if (!byName.has(prefs.model)) prefs.model = "Qwen1.5-7B-Chat";
  if (!byName.has(prefs.compare)) prefs.compare = "Llama-3.1-70B";
  if (!["strict", "paper", "code_l2"].includes(prefs.rule)) prefs.rule = "code_l2";
  let active: number | null = null;

  const selA = document.querySelector<HTMLSelectElement>("#model")!;
  const selB = document.querySelector<HTMLSelectElement>("#compare")!;
  const opts = ["base", "tuned"].map((grp) => `<optgroup label="${grp} models">${models.filter((m) => m.group === grp).map((m) => `<option value="${esc(m.model)}">${esc(m.model)}</option>`).join("")}</optgroup>`).join("");
  selA.innerHTML = opts;
  selB.innerHTML = opts;
  const ruleBtns = [...document.querySelectorAll<HTMLButtonElement>("[data-rule]")];
  const stageNote = document.querySelector<HTMLElement>("#stage-note")!;
  const playState = document.querySelector<HTMLElement>("#playstate")!;

  const lead = byName.get("Qwen1.5-7B-Chat")!;
  document.querySelector("#lead-model")!.textContent = lead.model;
  document.querySelector("#lead-ledger")!.innerHTML = card(lead, "code_l2", null);

  const draw = () => {
    selA.value = prefs.model;
    selB.value = prefs.compare;
    ruleBtns.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.rule === prefs.rule)));
    document.querySelector("#card-a")!.innerHTML = card(byName.get(prefs.model)!, prefs.rule, active);
    document.querySelector("#card-b")!.innerHTML = card(byName.get(prefs.compare)!, prefs.rule, active);
    document.querySelector("#scatter")!.innerHTML = scatter(models, prefs.model, prefs.compare);
    stageNote.textContent = active === null ? "All four stages shown." : `Stage ${active + 1} of 4: ${ruleStage(prefs.rule, STAGES[active])}.`;
    writePrefs(PREFS_KEY, prefs);
  };

  const playback = new Playback(STAGES.length, 900, (i) => { active = i; draw(); }, (s) => {
    playState.textContent = s;
    if (s === "done") { active = null; draw(); }
  });
  const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
  const syncMotion = () => { playBtn.hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  playBtn.addEventListener("click", () => { playback.reset(); playback.play(); });
  document.querySelector("#prev")!.addEventListener("click", () => { playback.pause(); playback.jump(active === null ? 0 : active - 1); });
  document.querySelector("#next")!.addEventListener("click", () => { playback.pause(); playback.jump(active === null ? 0 : active + 1); });

  selA.addEventListener("change", () => { prefs.model = selA.value; draw(); });
  selB.addEventListener("change", () => { prefs.compare = selB.value; draw(); });
  ruleBtns.forEach((b) => b.addEventListener("click", () => { prefs.rule = b.dataset.rule as Rule; draw(); }));
  document.querySelector("#export")!.addEventListener("click", () => {
    const pick = (m: Model) => ({ model: m.model, group: m.group, n: m.n, rule: prefs.rule, ...m.rules[prefs.rule] });
    downloadJson("mmlu-pro-ledger.json", { ledgers: [pick(byName.get(prefs.model)!), pick(byName.get(prefs.compare)!)] }, data, ["C15"]);
  });
  draw();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.models) || data.models.length === 0) throw new Error("no models in data");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

applyTheme();
themeBtn.addEventListener("click", () => {
  prefs.theme = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  applyTheme();
  writePrefs(PREFS_KEY, prefs);
});
document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
