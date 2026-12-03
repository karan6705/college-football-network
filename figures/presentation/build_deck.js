// Final presentation: "Who Plays Whom?"
// Every number comes from figures/presentation/facts.json (made by facts.py from the repo files).
//
// From the repo root:
//   python figures/presentation/facts.py
//   npm install pptxgenjs@3.12.0        (once, in any folder; then set NODE_PATH to its node_modules)
//   node figures/presentation/build_deck.js report/final_presentation.pptx
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");

const REPO = path.resolve(__dirname, "..", "..");
const F = JSON.parse(fs.readFileSync(path.join(__dirname, "facts.json"), "utf8"));
const FIG = (f) => path.join(REPO, "figures", f);
const OUT = process.argv[2] || path.join(REPO, "report", "final_presentation.pptx");
const [Y00, Y25, Y26] = [F["2000"], F["2025"], F["2026"]];
const MV = F.movers;
const BC = F.by_conference;
const n = (x) => x.toLocaleString("en-US");
const f3 = (x) => x.toFixed(3);

// Colors: turf green, chalk white, goalpost gold. Blue/orange match the map figure.
const C = { turf: "12301F", green: "1F6B3A", gold: "E0A526", chalk: "EDF3EE", ink: "1B1F1C",
  muted: "5E6B62", white: "FFFFFF", blue: "2A78D6", orange: "EB6834", red: "9C2B2B", rule: "D5DDD7", mist: "C9D6CC" };
const HEAD = "Cambria", BODY = "Calibri";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5 in
pres.theme = { headFontFace: HEAD, bodyFontFace: BODY };
pres.title = "Who Plays Whom? Community Structure in the 2026 College Football Network";
pres.author = "Nimran Kazi, Sarah Khadder, Karan Raval";
pres.subject = "Community structure in the 2026 college football network";
pres.company = "Who Plays Whom? project team";

// ---------- layouts ----------
const slideNum = (color) => ({ x: 12.3, y: 6.95, w: 0.6, h: 0.35, fontFace: BODY, fontSize: 12, color, align: "right" });
pres.defineSlideMaster({
  title: "TITLE_DARK", background: { color: C.turf },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.0, w: 11.7, h: 1.9, fontFace: HEAD,
      fontSize: 48, bold: true, color: C.white, valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 4.05, w: 11.7, h: 1.0, fontFace: BODY,
      fontSize: 22, color: C.gold, valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
  slideNumber: slideNum(C.mist),
});
pres.defineSlideMaster({
  title: "CLOSING_DARK", background: { color: C.turf },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 0.55, w: 11.7, h: 0.9, fontFace: HEAD,
      fontSize: 40, bold: true, color: C.white, valign: "middle", align: "left", margin: 0 }, text: "" } },
  ],
  slideNumber: slideNum(C.mist),
});
pres.defineSlideMaster({
  title: "CONTENT", background: { color: C.white },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.85, fontFace: HEAD,
      fontSize: 32, bold: true, color: C.turf, valign: "middle", align: "left", margin: 0 }, text: "" } },
  ],
  slideNumber: slideNum(C.muted),
});

// ---------- building blocks ----------
function presenter(slide, who, dark = false) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 6.93, w: 2.2, h: 0.34, rectRadius: 0.17,
    fill: { color: dark ? C.gold : C.chalk }, line: { type: "none" }, objectName: "Presenter tag" });
  slide.addText(`Presenter: ${who}`, { x: 0.6, y: 6.93, w: 2.2, h: 0.34, isTextBox: true, align: "center",
    valign: "middle", margin: 0, fontSize: 11, bold: true, color: dark ? C.turf : C.green });
}

function source(slide, text) {
  slide.addText(`Source: ${text}`, { x: 3.0, y: 6.95, w: 9.1, h: 0.32, isTextBox: true, margin: 0,
    fontSize: 10, color: C.muted, valign: "middle", objectName: "Source line" });
}

function content(title, who, section, src) {
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: section });
  s.addText(title, { placeholder: "title" });
  presenter(s, who);
  if (src) source(s, src);
  return s;
}

function stat(slide, x, y, w, h, value, label, color = C.green) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: C.chalk },
    line: { type: "none" }, objectName: `Stat: ${label}` });
  slide.addText(value, { x: x + 0.22, y: y + 0.12, w: w - 0.44, h: 0.75, isTextBox: true, margin: 0,
    fontFace: HEAD, fontSize: 36, bold: true, color, valign: "middle" });
  slide.addText(label, { x: x + 0.22, y: y + 0.9, w: w - 0.44, h: h - 1.0, isTextBox: true, margin: 0,
    fontSize: 14, color: C.ink, valign: "top" });
}

// The motif: three labeled blocks, "What we found", "How we got it", "What it means".
function fhm(slide, x, y, w, found, how, means, gap = 0.3, size = 15) {
  const blocks = [["What we found", found, C.green], ["How we got it", how, C.muted], ["What it means", means, C.gold]];
  let cy = y;
  blocks.forEach(([label, text, color]) => {
    const lines = Math.ceil(text.length / Math.floor(w * (size === 15 ? 10.3 : 11.5))) || 1;
    const lh = size === 15 ? 0.29 : 0.27;
    const h = 0.34 + lines * lh;
    slide.addShape(pres.shapes.OVAL, { x, y: cy + 0.06, w: 0.2, h: 0.2, fill: { color }, line: { type: "none" },
      objectName: `${label} marker` });
    slide.addText(label, { x: x + 0.32, y: cy, w: w - 0.32, h: 0.32, isTextBox: true, margin: 0,
      fontSize: size + 1, bold: true, color: C.turf, valign: "middle" });
    slide.addText(text, { x: x + 0.32, y: cy + 0.34, w: w - 0.32, h: lines * lh + 0.06, isTextBox: true,
      margin: 0, fontSize: size, color: C.ink, valign: "top" });
    cy += h + gap;
  });
}

function step(slide, x, y, w, num, head, body) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: 0.62, h: 0.62, fill: { color: C.green }, line: { type: "none" },
    objectName: `Step ${num}` });
  slide.addText(String(num), { x, y, w: 0.62, h: 0.62, isTextBox: true, align: "center", valign: "middle",
    margin: 0, fontFace: HEAD, fontSize: 22, bold: true, color: C.white });
  slide.addText(head, { x: x + 0.8, y: y - 0.02, w: w - 0.8, h: 0.38, isTextBox: true, margin: 0,
    fontSize: 18, bold: true, color: C.turf });
  slide.addText(body, { x: x + 0.8, y: y + 0.36, w: w - 0.8, h: 0.62, isTextBox: true, margin: 0,
    fontSize: 14, color: C.ink, valign: "top" });
}

const hdr = (t) => ({ text: t, options: { bold: true, color: C.white, fill: { color: C.turf } } });
const tableOpts = (x, y, colW, fontSize = 15) => ({ x, y, w: colW.reduce((a, b) => a + b, 0), colW, fontSize,
  color: C.ink, border: { type: "solid", pt: 0.5, color: C.rule }, rowH: 0.5, valign: "middle", margin: 0.08 });
const chartText = { catAxisLabelFontFace: BODY, valAxisLabelFontFace: BODY, dataLabelFontFace: BODY,
  titleFontFace: BODY, legendFontFace: BODY, catAxisLabelColor: C.ink, valAxisLabelColor: C.muted,
  dataLabelColor: C.ink, catAxisLabelFontSize: 13, valAxisLabelFontSize: 11, dataLabelFontSize: 12,
  catGridLine: { style: "none" } };

// ======================= NIMRAN: introduction and data =======================
const S1 = "Introduction and data", S2 = "Analysis and results", S3 = "Comparisons and takeaways";
pres.addSection({ title: S1 });

// 1. Title
let s = pres.addSlide({ masterName: "TITLE_DARK", sectionTitle: S1 });
s.addText("Who Plays Whom?", { placeholder: "title" });
s.addText("Finding college football conferences from the schedule alone", { placeholder: "body" });
s.addText("Nimran Kazi  ·  Sarah Khadder  ·  Karan Raval", { x: 0.8, y: 5.2, w: 11.7, h: 0.5, isTextBox: true,
  margin: 0, fontSize: 18, color: C.white });
presenter(s, "Nimran", true);
s.addNotes([
  "NIMRAN · slide 1 of 5 · 0:00–0:20 of your 4:00",
  "Hi, we're Nimran, Sarah and Karan.",
  "Our question is simple. If you only know who plays whom in college football, can you find the conferences?",
  "I'll explain the question and the data. Sarah will show the analysis. Karan will show what changed over time.",
].join("\n"));

// 2. Question and short answer
s = content("Our question, and the short answer", "Nimran", S1, "results/gn_2026_summary.csv, data/football_2026.graphml");
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 1.45, w: 7.0, h: 2.2, rectRadius: 0.12, fill: { color: C.turf },
  line: { type: "none" }, objectName: "Question card" });
s.addText([
  { text: "Question", options: { bold: true, color: C.gold, fontSize: 16, breakLine: true } },
  { text: "Can a computer find the conferences using only the schedule (who plays whom)?", options: { color: C.white, fontSize: 22 } },
], { x: 0.9, y: 1.6, w: 6.4, h: 1.9, isTextBox: true, margin: 0, valign: "middle", fontFace: BODY });
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 3.85, w: 7.0, h: 2.6, rectRadius: 0.12, fill: { color: C.chalk },
  line: { type: "none" }, objectName: "Answer card" });
s.addText([
  { text: "Short answer: yes", options: { bold: true, color: C.green, fontSize: 16, breakLine: true } },
  { text: `In 2026 our communities match the real conferences with a score of ${f3(Y26.ari)} out of 1.`, options: { color: C.ink, fontSize: 20, breakLine: true } },
  { text: `Only ${Y26.misplaced} of ${Y26.teams} teams end up in the "wrong" group, and both are independents.`, options: { color: C.ink, fontSize: 16 } },
], { x: 0.9, y: 4.0, w: 6.4, h: 2.3, isTextBox: true, margin: 0, valign: "middle", paraSpaceAfter: 8 });
stat(s, 8.0, 1.45, 2.25, 1.55, String(Y26.teams), "FBS teams (nodes)");
stat(s, 10.45, 1.45, 2.25, 1.55, String(Y26.edges), "games between them (edges)");
stat(s, 8.0, 3.2, 2.25, 1.55, String(Y26.movers), "schools changed conference for 2026", C.orange);
stat(s, 10.45, 3.2, 2.25, 1.55, "3", "seasons compared: 2000, 2025, 2026", C.orange);
s.addText("Why 2026? It is the first season after a big conference shake-up (realignment).", { x: 8.0, y: 4.95,
  w: 4.7, h: 0.9, isTextBox: true, margin: 0, fontSize: 14, italic: true, color: C.muted });
s.addNotes([
  "NIMRAN · slide 2 of 5 · 0:20–1:10",
  "Think of every team as a dot, and every game as a line between two dots.",
  "We give the computer only those dots and lines. We never tell it the conferences.",
  "Then we ask: can it find the conferences by itself?",
  `The short answer is yes. In 2026 the match score is ${f3(Y26.ari)} out of 1.`,
  `Only ${Y26.misplaced} of the ${Y26.teams} teams land in the wrong group, and both are independents, so they have no conference anyway.`,
  `2026 has ${Y26.teams} teams and ${Y26.edges} games. ${Y26.movers} schools changed conference this year, so we compare 2026 with 2025, the year before, and with 2000, the season from the original research paper.`,
].join("\n"));

// 3. How we built it
s = content("How we built the network", "Nimran", S1, "data/build_network.py, data/raw/ (CollegeFootballData.com API)");
step(s, 0.6, 1.55, 6.0, 1, "Download", "Every 2025 and 2026 regular-season game and the list of FBS teams, from the CollegeFootballData.com API.");
step(s, 0.6, 2.85, 6.0, 2, "Filter", "Keep only games where both teams are FBS. Remove postseason and conference championship games.");
step(s, 0.6, 4.15, 6.0, 3, "Build", "One dot per team (with its conference and campus location), one line per matchup (with its game ID).");
const funnel = [[n(Y26.raw_games), "games in the 2026 download (all divisions)", C.muted],
  [n(Y26.both_fbs_games), "games with two FBS teams", C.green],
  [`${Y26.teams} / ${Y26.edges}`, "teams / edges in the 2026 network", C.turf]];
funnel.forEach(([v, label, color], i) => {
  const y = 1.45 + i * 1.65;
  stat(s, 7.3, y, 5.4, 1.35, v, label, color);
  if (i < 2) s.addText("▼", { x: 9.75, y: y + 1.33, w: 0.5, h: 0.3, isTextBox: true, margin: 0, align: "center", fontSize: 14, color: C.muted });
});
s.addText("Raw downloads are saved in the repo, so every line can be traced back to a real game.", { x: 0.6, y: 5.55,
  w: 6.0, h: 0.8, isTextBox: true, margin: 0, fontSize: 14, italic: true, color: C.muted });
s.addNotes([
  "NIMRAN · slide 3 of 5 · 1:10–2:00",
  "We built the network in three steps.",
  "First, we downloaded every regular-season game and the list of FBS teams from the CollegeFootballData API.",
  "Second, we filtered. We keep a game only if both teams are FBS. We remove bowl games and conference championship games, so our data matches the 2000 data.",
  "Third, we build the network: one dot per team, one line per matchup.",
  `For 2026 the download had ${n(Y26.raw_games)} games across all divisions. ${n(Y26.both_fbs_games)} of them were between two FBS teams. That gives ${Y26.teams} teams and ${Y26.edges} edges.`,
  "We saved the raw downloads, so every line can be traced back to a real game ID.",
].join("\n"));

// 4. Graph stats, 2000 vs 2025 vs 2026
const T = { "2000": Y00.stats, "2025": Y25.stats, "2026": Y26.stats };
const row = (label, fn) => [label, fn("2000", Y00), fn("2025", Y25), fn("2026", Y26)];
s = content("Graph stats: 2000 vs 2025 vs 2026", "Nimran", S1, "figures/graph_stats.csv (make_figures_stats.py), results/metrics_<season>.csv (analysis/metrics.py)");
s.addTable([
  [hdr("Statistic"), hdr("2000"), hdr("2025"), hdr("2026")],
  row("Teams (nodes)", (y) => String(T[y].nodes)),
  row("Games (edges)", (y) => String(T[y].edges)),
  row("Connected components", (y, Y) => String(Y.components)),
  row("Density", (y) => T[y].density.toFixed(4)),
  row("Average degree", (y) => T[y].degree_mean.toFixed(2)),
  row("Degree range (std. dev.)", (y) => `${T[y].degree_min}–${T[y].degree_max} (${T[y].degree_std.toFixed(2)})`),
  row("Diameter", (y) => String(T[y].diameter)),
  row("Average shortest path", (y) => T[y].avg_shortest_path.toFixed(3)),
  row("Average clustering", (y) => T[y].avg_clustering.toFixed(3)),
  row("Games inside conferences", (y, Y) => `${Y.share_inside_pct.toFixed(1)}%`),
  row("Modularity of real conferences", (y, Y) => f3(Y.modularity_real)),
], { ...tableOpts(0.6, 1.4, [3.5, 1.4, 1.4, 1.4], 14), rowH: 0.42 });
fhm(s, 9.0, 1.45, 3.7,
  `2026 is bigger and sparser than 2000, its schedules are more even (degree std. dev. ${T["2026"].degree_std.toFixed(2)} vs ${T["2000"].degree_std.toFixed(2)}), and more of its games are conference games (${Y26.share_inside_pct}% vs ${Y00.share_inside_pct}%).`,
  "NetworkX on each season's network, built with the same rules.",
  "Modern schedules are more regular and more conference-centered, which is why the conferences are easier to find in 2025–26.", 0.25, 14);
s.addNotes([
  "NIMRAN · slide 4 of 5 · 2:00–3:00",
  "Here are the graph statistics for all three seasons side by side.",
  `2026 has ${T["2026"].nodes} teams and ${T["2026"].edges} games. 2000 had ${T["2000"].nodes} teams and ${T["2000"].edges} games. Every season is one connected network, with diameter ${T["2026"].diameter}.`,
  `Comparing 2000 with today: density went down, from ${T["2000"].density.toFixed(4)} to ${T["2026"].density.toFixed(4)}, because there are more teams but each still plays about 11 games.`,
  `Schedules became more even. In 2000 teams played between ${T["2000"].degree_min} and ${T["2000"].degree_max} FBS opponents. In 2026 every team plays ${T["2026"].degree_min} to ${T["2026"].degree_max}.`,
  `And more games are conference games: ${Y26.share_inside_pct} percent in 2026 versus ${Y00.share_inside_pct} percent in 2000. The modularity of the real conferences rises the same way, from ${f3(Y00.modularity_real)} to ${f3(Y26.modularity_real)}.`,
  "So today's schedules are more regular and more conference-centered. Keep that in mind; it explains our main result.",
].join("\n"));

// 5. Small world
const rng = (k) => { const v = ["2000", "2025", "2026"].map((y) => T[y][k]); return `${Math.min(...v).toFixed(2)}–${Math.max(...v).toFixed(2)}`; };
s = content("Small world: high clustering, short paths", "Nimran", S1, `figures/graph_stats.csv (compared with ${T["2026"].random_graphs} random graphs per season, make_figures_stats.py)`);
s.addTable([
  [hdr("Season"), hdr("Clustering C"), hdr("Random C"), hdr("Path L"), hdr("Random L"), hdr("σ")],
  ...["2000", "2025", "2026"].map((y) => [y, T[y].avg_clustering.toFixed(3), T[y].random_avg_clustering.toFixed(3),
    T[y].avg_shortest_path.toFixed(3), T[y].random_avg_shortest_path.toFixed(3),
    { text: T[y].small_world_sigma.toFixed(2), options: { bold: true, color: C.green } }]),
], { ...tableOpts(0.6, 1.45, [1.3, 1.5, 1.4, 1.3, 1.4, 0.9], 15), rowH: 0.5 });
stat(s, 0.6, 3.75, 3.85, 1.6, `${T["2026"].clustering_ratio.toFixed(2)}×`, "2026 clustering vs a random graph of the same size");
stat(s, 4.6, 3.75, 3.85, 1.6, `${T["2026"].path_ratio.toFixed(2)}×`, "2026 path length vs the same random graphs", C.orange);
s.addText("σ = (C / random C) ÷ (L / random L). σ well above 1 means small world.", { x: 0.6, y: 5.6, w: 7.85, h: 0.5,
  isTextBox: true, margin: 0, fontSize: 14, italic: true, color: C.muted });
fhm(s, 8.9, 1.45, 3.8,
  `All three seasons are small worlds: clustering is ${rng("clustering_ratio")}× higher than random, while paths are only ${rng("path_ratio")}× longer.`,
  `For each season we built ${T["2026"].random_graphs} random graphs with the same number of teams and games (Erdős–Rényi) and averaged C and L.`,
  "Conferences make tight clusters, and a few non-conference games keep every team close to every other.", 0.25, 14);
s.addNotes([
  "NIMRAN · slide 5 of 5 · 3:00–4:00, then hand over to Sarah",
  "Is this a small-world network? That needs two things: high clustering and short paths, both compared with a random network of the same size.",
  `For each season we made ${T["2026"].random_graphs} random graphs with the same number of teams and games.`,
  `Clustering: in 2026 it's ${T["2026"].avg_clustering.toFixed(3)}, versus ${T["2026"].random_avg_clustering.toFixed(3)} for random graphs. That's ${T["2026"].clustering_ratio.toFixed(2)} times higher.`,
  `Path length: ${T["2026"].avg_shortest_path.toFixed(3)} versus ${T["2026"].random_avg_shortest_path.toFixed(3)}, only ${T["2026"].path_ratio.toFixed(2)} times longer.`,
  `The small-world coefficient sigma combines the two. It's ${T["2000"].small_world_sigma.toFixed(2)} in 2000, ${T["2025"].small_world_sigma.toFixed(2)} in 2025 and ${T["2026"].small_world_sigma.toFixed(2)} in 2026, well above 1. So all three seasons are small worlds.`,
  "The reason: conferences form tight clusters, and non-conference games act as shortcuts. Sarah will look at the degree distribution next.",
].join("\n"));

// ======================= SARAH: analysis and results =======================
pres.addSection({ title: S2 });

// 6. Degree distribution / power law
const SF = F.scale_free_reference;
const d26 = Y26.degree_counts;
s = content(`Not a power law: no team plays more than ${Math.max(T["2000"].degree_max, T["2025"].degree_max, T["2026"].degree_max)} opponents`, "Sarah", S2, "figures/fig_e_degree_distribution.png, degree_distribution.csv, scale_free_reference.csv (make_figures_stats.py)");
s.addImage({ path: FIG("fig_e_degree_distribution.png"), x: 0.6, y: 1.3, w: 12.1, h: 12.1 * 1662 / 4172,
  altText: "Degree distribution for 2000, 2025 and 2026 as bars and on log-log axes, with a scale-free reference graph" });
s.addText([
  { text: "2026: ", options: { bold: true, color: C.turf } },
  { text: `${d26["11"]} of ${Y26.teams} teams play exactly 11 FBS opponents (max ${T["2026"].degree_max}). ` },
  { text: `A scale-free graph of the same size has hubs with up to ${SF.degree_max} links.`, options: { bold: true, color: C.orange } },
], { x: 0.6, y: 6.28, w: 12.1, h: 0.4, isTextBox: true, margin: 0, fontSize: 15, color: C.ink });
s.addNotes([
  "SARAH · slide 1 of 5 · 0:00–0:50 of your 4:00",
  "Thanks Nimran. A power-law, or scale-free, network has a few hubs with a huge number of links. On a log-log plot its degree distribution is a long straight tail.",
  `Our schedule doesn't look like that. In 2026, ${d26["11"]} of the ${Y26.teams} teams play exactly 11 FBS opponents, and nobody plays more than ${T["2026"].degree_max}.`,
  `The dashed line is a scale-free network of the same size, made with the Barabási–Albert model. Its biggest hub has ${SF.degree_max} links.`,
  "The reason is simple: the season has a fixed number of games, so no team can become a hub.",
  "So the network is a small world, but not scale-free. Next, which teams act as bridges?",
].join("\n"));

// 7. Top 5 betweenness and clustering, every season
const tb = Y26.top_betweenness;
const SEAS = [["2000", Y00], ["2025", Y25], ["2026", Y26]];
const isInd = (c) => /independ/i.test(c);
const cell = (t, digits, highlight) => ({ text: `${t[0]}  ${t[1].toFixed(digits)}`,
  options: highlight ? { bold: true, color: "9A6B00" } : {} });
const topTable = (key, digits, y, title, hl) => {
  s.addText(title, { x: 0.6, y, w: 8.3, h: 0.35, isTextBox: true, margin: 0, fontSize: 16, bold: true, color: C.turf });
  s.addTable([
    [hdr("#"), ...SEAS.map(([yr]) => hdr(yr))],
    ...[0, 1, 2, 3, 4].map((i) => [String(i + 1), ...SEAS.map(([, Y]) => cell(Y[key][i], digits, hl(Y[key][i])))]),
  ], { x: 0.6, y: y + 0.4, w: 8.3, colW: [0.4, 2.63, 2.63, 2.64], fontSize: 13, color: C.ink,
    border: { type: "solid", pt: 0.5, color: C.rule }, rowH: 0.34, valign: "middle", margin: 0.05 });
};
s = content("Who stands out: bridges and tight clusters", "Sarah", S2, "results/metrics_<season>.csv (betweenness and clustering, analysis/metrics.py)");
topTable("top_betweenness", 4, 1.3, "Top 5 betweenness (bridges)", (t) => isInd(t[2]));
topTable("top_clustering", 3, 3.95, "Top 5 clustering coefficient (tight neighborhoods)", () => false);
const accTop = Y00.top_clustering.filter((t) => t[2] === "Atlantic Coast").length;
const small26 = Y26.top_clustering.filter((t) => ["Mountain West", "Pac-12"].includes(t[2])).length;
fhm(s, 9.3, 1.35, 3.4,
  `An independent is #1 in betweenness every season (gold). Highest clustering: ${accTop} of 5 in 2000 from the ${Y00.conference_sizes["Atlantic Coast"]}-team ACC; ${small26} of 5 in 2026 from the Mountain West (${Y26.conference_sizes["Mountain West"]}) or Pac-12 (${Y26.conference_sizes["Pac-12"]}).`,
  "Betweenness: how often a team is on the shortest path between others. Clustering: how many of a team's opponents also play each other.",
  "Independents hold the network together. Small conferences, where teams play nearly every rival, form the tightest groups.", 0.22, 14);
s.addNotes([
  "SARAH · slide 2 of 5 · 0:50–1:50",
  "Which teams stand out? Two measures, all three seasons. Betweenness is a bridge score: how often a team is on the shortest path between two others.",
  `An independent is number one every season. Notre Dame is first in 2000, 2025 and 2026. ${tb[1][0]} is second in 2025 and 2026. They have no conference, so every game links them to a different group.`,
  "Clustering asks: how many of a team's opponents also play each other?",
  `In 2000, ${accTop} of the top 5 are from the ACC, which had only ${Y00.conference_sizes["Atlantic Coast"]} teams. In 2026, all ${small26} are from the Mountain West or the Pac-12, the small conferences where teams play almost every rival.`,
  `2025 is the exception: its top values are lower, at most ${f3(Y25.top_clustering[0][1])}, and come from the Big 12 and the American.`,
  "So independents are the bridges, and small conferences are the tightest clusters.",
].join("\n"));

// 8. Method
const mod = Y26.modularity_by_communities;
const best = mod.reduce((a, b) => (b[1] > a[1] ? b : a));
s = content("How Girvan-Newman finds groups", "Sarah", S2, "analysis/girvan_newman.py → results/gn_2026_levels.csv");
step(s, 0.6, 1.55, 5.7, 1, "Find the busiest line", "The game that the most shortest paths run through (edge betweenness).");
step(s, 0.6, 2.75, 5.7, 2, "Cut it, and repeat", "Keep cutting until the network breaks into one more piece.");
step(s, 0.6, 3.95, 5.7, 3, "Score each split", "Modularity: how much more connected the groups are inside than chance.");
step(s, 0.6, 5.15, 5.7, 4, "Keep the best split", "We wrote our own loop and checked it against NetworkX.");
s.addChart(pres.charts.LINE, [{ name: "Modularity, 2026", labels: mod.map((m) => String(m[0])), values: mod.map((m) => m[1]) }], {
  x: 6.8, y: 1.45, w: 5.9, h: 5.0, chartColors: [C.green], lineSize: 3, lineDataSymbol: "circle", lineDataSymbolSize: 8,
  showTitle: true, title: `2026: best split = ${best[0]} groups (modularity ${f3(best[1])})`, titleFontSize: 15, titleColor: C.turf,
  showLegend: false, valAxisMinVal: 0.2, valAxisMaxVal: 0.7, valAxisLabelFormatCode: "0.00",
  showCatAxisTitle: true, catAxisTitle: "Number of groups", catAxisTitleFontSize: 12, catAxisTitleColor: C.muted,
  showValAxisTitle: true, valAxisTitle: "Modularity", valAxisTitleFontSize: 12, valAxisTitleColor: C.muted,
  ...chartText, valGridLine: { color: "DDE3DE", size: 0.5 } });
s.addNotes([
  "SARAH · slide 3 of 5 · 1:50–2:40",
  "Here's how Girvan-Newman works, in four steps.",
  "One: find the busiest line, the game that the most shortest paths run through.",
  "Two: cut it, and repeat until the network breaks into one more piece.",
  "Three: score each split with modularity. Modularity is high when groups have many games inside and few games between them.",
  "Four: keep the split with the best score.",
  "We wrote this loop ourselves, and our first split matches the NetworkX library exactly in all three seasons.",
  `The chart shows 2026. The score keeps rising until ${best[0]} groups, at ${f3(best[1])}, then drops. ${best[0]} is exactly the number of real conferences.`,
].join("\n"));

// 9. Results
s = content("The schedule finds the conferences", "Sarah", S2, "results/gn_<season>_summary.csv (ARI and NMI from scikit-learn)");
s.addChart(pres.charts.BAR, [
  { name: "ARI", labels: ["2000", "2025", "2026"], values: [Y00.ari, Y25.ari, Y26.ari] },
  { name: "NMI", labels: ["2000", "2025", "2026"], values: [Y00.nmi, Y25.nmi, Y26.nmi] },
], { x: 0.6, y: 1.45, w: 6.6, h: 5.0, barDir: "col", barGrouping: "clustered", chartColors: [C.green, C.gold],
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.000", valAxisMinVal: 0, valAxisMaxVal: 1.1,
  valAxisHidden: true, showLegend: true, legendPos: "t", legendFontSize: 13, legendColor: C.ink, showTitle: true,
  title: "Match with the real conferences (1 = perfect)", titleFontSize: 15, titleColor: C.turf, barGapWidthPct: 60,
  ...chartText, valGridLine: { style: "none" } });
fhm(s, 7.6, 1.5, 5.1,
  `2026 scores ${f3(Y26.ari)} (ARI). 2025 scores ${f3(Y25.ari)}. 2000 scores only ${f3(Y00.ari)}. Teams in the wrong group: ${Y26.misplaced} in 2026, ${Y25.misplaced} in 2025, ${Y00.misplaced} in 2000.`,
  "ARI and NMI compare our groups with the real conferences. 1 means a perfect match.",
  "Today's schedules are so conference-heavy that the conferences almost jump out of the network.");
s.addNotes([
  "SARAH · slide 4 of 5 · 2:40–3:20",
  "Now the main result. How well do our groups match the real conferences?",
  "We use two scores, ARI and NMI. Both equal 1 for a perfect match.",
  `In 2026 the ARI is ${f3(Y26.ari)}. In 2025 it's ${f3(Y25.ari)}. In 2000 it's only ${f3(Y00.ari)}.`,
  `Counting teams in the wrong group: ${Y26.misplaced} in 2026, ${Y25.misplaced} in 2025, and ${Y00.misplaced} in 2000.`,
  "So modern schedules are so conference-heavy that the conferences almost jump out of the network.",
].join("\n"));

// 10. Figures (a)+(b)
s = content("2026: the computer's groups look like the conferences", "Sarah", S2, "figures/make_figures.py → figures/fig_ab_2026_panel.png");
s.addImage({ path: FIG("fig_ab_2026_panel.png"), x: 0.6, y: 1.35, w: 8.9, h: 8.9 * 1999 / 3570,
  altText: "2026 network colored by real conference (left) and by Girvan-Newman community (right); Notre Dame and UConn outlined" });
fhm(s, 9.8, 1.45, 2.95,
  "Left and right look almost the same. Only Notre Dame and UConn are outlined.",
  "Same layout on both sides. Left: real conferences. Right: our groups, colored by their main conference.",
  "Independents are the only teams with no natural group.", 0.2, 14);
s.addNotes([
  "SARAH · slide 5 of 5 · 3:20–4:00, then hand over to Karan",
  "This picture shows that result.",
  "Both sides use the same layout. On the left, each team is colored by its real conference. On the right, by the group the computer found.",
  "The two sides look almost the same.",
  "The only outlined teams are Notre Dame, which lands with the ACC, and UConn, which lands with the Sun Belt. They're independents, so they have no conference to join.",
  "Karan will now compare this with 2000 and show what realignment changed.",
].join("\n"));

// ======================= KARAN: comparisons and takeaways =======================
pres.addSection({ title: S3 });

// 11. 2000
s = content("In 2000, the groups were much messier", "Karan", S3, "figures/fig_ab_2000_panel.png, figures/fig_b_2000_misplaced.csv");
s.addImage({ path: FIG("fig_ab_2000_panel.png"), x: 0.6, y: 1.35, w: 8.9, h: 8.9 * 1999 / 3570,
  altText: "2000 network colored by conference (left) and by Girvan-Newman community (right); 19 teams outlined" });
fhm(s, 9.8, 1.45, 2.95,
  `${Y00.misplaced} teams in the wrong group (vs ${Y26.misplaced} in 2026). All ${Y00.mwc_in_pac10_community} Mountain West teams merged with the Pac-10.`,
  "Same method and same figures, run on the 2000 network.",
  `In 2000 only ${Y00.share_inside_pct}% of games were conference games, so the borders were blurrier.`, 0.2, 14);
s.addNotes([
  "KARAN · slide 1 of 5 · 0:00–0:45 of your 4:00",
  "Thanks Sarah. Here's the same picture for 2000: real conferences on the left, the computer's groups on the right, same layout and same colors as before.",
  `The two sides look much less alike. ${Y00.misplaced} teams are outlined, compared with ${Y26.misplaced} in 2026.`,
  `The biggest miss: all ${Y00.mwc_in_pac10_community} Mountain West teams merged with the Pac-10 into one western group.`,
  `The Sun Belt also split up. ${Y00.sunbelt_in_sec_community} of its ${Y00.sunbelt_teams} teams landed in a group that's mostly SEC.`,
  `Why? In 2000 only ${Y00.share_inside_pct} percent of games were conference games, so the borders were blurrier.`,
].join("\n"));

// 12. Map
s = content("Conference games now travel farther", "Karan", S3, "figures/make_figures_cd.py → figures/fig_c_2026_map.png, figures/geography.csv");
s.addImage({ path: FIG("fig_c_2026_map.png"), x: 0.6, y: 1.3, w: 12.1, h: 12.1 * 1920 / 4770,
  altText: "Two US maps of 2026 FBS games: conference games in blue, non-conference games in orange" });
s.addText([
  { text: "Median conference game: ", options: { bold: true, color: C.turf } },
  { text: `${Y25.median_conf_game_miles} mi (2025) → ${Y26.median_conf_game_miles} mi (2026), ` },
  { text: `now longer than the median non-conference game (${Y26.median_nonconf_game_miles} mi)`, options: { bold: true, color: C.orange } },
], { x: 0.6, y: 6.3, w: 12.1, h: 0.45, isTextBox: true, margin: 0, fontSize: 16, color: C.ink });
s.addNotes([
  "KARAN · slide 2 of 5 · 0:45–1:30",
  "Next, geography. We put every team at its campus.",
  "Each dot is a campus and each line is one game. Left map: conference games in blue. Right map: non-conference games in orange. Hawaii is the small box.",
  "For each game we measured the straight-line distance between the two campuses.",
  `The median conference game went from ${Y25.median_conf_game_miles} miles in 2025 to ${Y26.median_conf_game_miles} miles in 2026.`,
  `And in 2026 it's now longer than the median non-conference game, which is ${Y26.median_nonconf_game_miles} miles.`,
  "So after realignment, conference games are no longer the short, regional ones.",
].join("\n"));

// 13. By conference
const confs = Object.keys(BC).filter((c) => BC[c]["2026"]).sort((a, b) => BC[b]["2026"].median - BC[a]["2026"].median);
const mw = BC["Mountain West"], pac = BC["Pac-12"];
s = content("The Mountain West and Pac-12 stretched the most", "Karan", S3, "figures/geography_by_conference.csv (make_figures_cd.py)");
s.addChart(pres.charts.BAR, [
  { name: "2025", labels: confs, values: confs.map((c) => (BC[c]["2025"] ? BC[c]["2025"].median : 0)) },
  { name: "2026", labels: confs, values: confs.map((c) => BC[c]["2026"].median) },
], { x: 0.6, y: 1.4, w: 7.9, h: 5.3, barDir: "col", barGrouping: "clustered", chartColors: ["A9B5AC", C.green],
  showValue: true, dataLabelPosition: "outEnd", valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 1000,
  showLegend: true, legendPos: "t", legendFontSize: 13, legendColor: C.ink, showTitle: true,
  title: "Median conference-game distance (miles)", titleFontSize: 15, titleColor: C.turf, barGapWidthPct: 40,
  ...chartText, catAxisLabelFontSize: 11, dataLabelFontSize: 10, valGridLine: { style: "none" } });
fhm(s, 8.9, 1.5, 3.8,
  `Mountain West: ${mw["2025"].median} → ${mw["2026"].median} miles. Pac-12: ${pac["2025"].teams} teams → ${pac["2026"].teams} teams, median ${pac["2026"].median} miles.`,
  "Same distances as the map, grouped by conference.",
  `Adding far-apart members stretches a conference. The Mountain West's longest game is now ${n(Y26.mwc_longest_game[0])} miles (${Y26.mwc_longest_game[1].join(" vs ")}).`);
s.addNotes([
  "KARAN · slide 3 of 5 · 1:30–2:10",
  "Here are the same distances, broken down by conference. Each pair of bars is one conference: gray is 2025, green is 2026.",
  `The Mountain West stretched the most: its median conference game went from ${mw["2025"].median} to ${mw["2026"].median} miles. It added North Dakota State, Northern Illinois and UTEP.`,
  `Its longest conference game is now ${n(Y26.mwc_longest_game[0])} miles, ${Y26.mwc_longest_game[1].join(" against ")}.`,
  `The Pac-12 grew from ${pac["2025"].teams} teams to ${pac["2026"].teams}, and its median game is ${pac["2026"].median} miles.`,
  "Regional conferences like the MAC, Sun Belt and SEC stay compact.",
].join("\n"));

// 14. Movers
s = content("Movers join their new conference's group right away", "Karan", S3, "figures/make_figures_cd.py → fig_d_2025_vs_2026_movers.png, fig_d_movers.csv");
s.addImage({ path: FIG("fig_d_2025_vs_2026_movers.png"), x: 1.45, y: 1.3, w: 10.4, h: 10.4 * 2273 / 4770,
  altText: "2025 and 2026 networks side by side, colored by Girvan-Newman community, with the movers outlined and labeled" });
s.addText([
  { text: "2025: ", options: { bold: true, color: C.turf } },
  { text: `${MV.with_old_conf_2025} of ${MV.in_both_seasons} movers sit with their old conference.   ` },
  { text: "2026: ", options: { bold: true, color: C.turf } },
  { text: `${MV.with_new_conf_2026} of ${MV.total} sit with their new conference.`, options: { bold: true, color: C.orange } },
], { x: 0.6, y: 6.33, w: 12.1, h: 0.45, isTextBox: true, margin: 0, fontSize: 16, color: C.ink, align: "center" });
s.addNotes([
  "KARAN · slide 4 of 5 · 2:10–2:55",
  "Last output: the schools that changed conference. Each outlined, labeled dot is a mover, and its color shows which group the computer put it in.",
  `Left is 2025. All ${MV.with_old_conf_2025} movers that were already FBS sit with their old conference. For example, Boise State sits with the Mountain West.`,
  `Right is 2026. All ${MV.with_new_conf_2026} movers now sit with their new conference.`,
  `${MV.to_pac12.length} schools form the new Pac-12 group on the right: ${MV.to_pac12.join(", ")}.`,
  "So realignment shows up in the schedule right away.",
].join("\n"));

// 15. Takeaways
s = pres.addSlide({ masterName: "CLOSING_DARK", sectionTitle: S3 });
s.addText("What we got out of it", { placeholder: "title" });
const take = [
  [f3(Y26.ari), `The schedule alone finds the 2026 conferences (2000: ${f3(Y00.ari)}). Only ${Y26.misplaced} teams are misplaced, both independents.`],
  [`σ = ${T["2026"].small_world_sigma.toFixed(2)}`, `A small world (high clustering, short paths) in every season, but not a power law: no hubs.`],
  [`${MV.with_new_conf_2026} / ${MV.total}`, "movers join their new conference's group in the first season."],
  [`${Y26.median_conf_game_miles} mi`, `median conference game in 2026, up from ${Y25.median_conf_game_miles} and longer than non-conference games.`],
];
take.forEach(([v, t], i) => {
  const x = 0.8 + (i % 2) * 6.0, y = 1.75 + Math.floor(i / 2) * 1.9;
  s.addText(v, { x, y, w: 5.6, h: 0.8, isTextBox: true, margin: 0, fontFace: HEAD, fontSize: 40, bold: true, color: C.gold });
  s.addText(t, { x, y: y + 0.8, w: 5.4, h: 0.8, isTextBox: true, margin: 0, fontSize: 16, color: C.white, valign: "top" });
});
s.addText(`Limitation: 2026 lines are the full schedule as of our Nov 9 download (${Y26.played_edges} of ${Y26.edges} played then). 2000 has no campus locations, so no map for 2000.`,
  { x: 0.8, y: 5.6, w: 11.7, h: 0.6, isTextBox: true, margin: 0, fontSize: 14, italic: true, color: C.mist });
s.addText("Thank you. Questions?", { x: 0.8, y: 6.2, w: 11.7, h: 0.5, isTextBox: true, margin: 0, fontFace: HEAD,
  fontSize: 22, bold: true, color: C.white });
presenter(s, "Karan", true);
s.addNotes([
  "KARAN · slide 5 of 5 · 2:55–4:00",
  "So what did we get out of it? Four things.",
  `One: the schedule alone finds the 2026 conferences, with a score of ${f3(Y26.ari)}, much better than ${f3(Y00.ari)} in 2000. Only the ${Y26.misplaced} independents are misplaced.`,
  `Two: the network is a small world in every season, with sigma ${T["2026"].small_world_sigma.toFixed(2)} in 2026, but it is not a power law. The fixed number of games means there are no hubs.`,
  `Three: all ${MV.total} movers join their new conference's group in the very first season.`,
  `Four: realignment made conferences more spread out. The median conference game is now ${Y26.median_conf_game_miles} miles.`,
  `One limitation: we used the full 2026 schedule as of November 9, when ${Y26.played_edges} of the ${Y26.edges} matchups had been played.`,
  "Thank you. We're happy to take questions.",
].join("\n"));

// 16. References
s = content("References", "Karan", S3, null);
const refs = [
  ["Data", [
    "CollegeFootballData.com API: 2025 and 2026 games and teams. https://collegefootballdata.com",
    "Girvan, M. and Newman, M. E. J. American football network (2000 season), football.gml. https://websites.umich.edu/~mejn/netdata/",
    "US Atlas TopoJSON 3.0.1 (state outlines, from U.S. Census Bureau data). https://github.com/topojson/us-atlas",
  ]],
  ["Methods", [
    "Girvan, M. and Newman, M. E. J. (2002). Community structure in social and biological networks. PNAS 99, 7821–7826.",
    "Watts, D. J. and Strogatz, S. H. (1998). Collective dynamics of \"small-world\" networks. Nature 393, 440–442.",
    "Barabási, A.-L. and Albert, R. (1999). Emergence of scaling in random networks. Science 286, 509–512.",
    "Humphries, M. D. and Gurney, K. (2008). Network \"small-world-ness\". PLoS ONE 3(4), e0002051.",
    "Brandes, U. (2001). A faster algorithm for betweenness centrality. J. Mathematical Sociology 25(2), 163–177.",
  ]],
  ["Software", [
    "Hagberg, A., Schult, D. and Swart, P. (2008). Exploring network structure, dynamics, and function using NetworkX. Proc. SciPy 2008.",
    "Pedregosa, F. et al. (2011). Scikit-learn: Machine learning in Python. JMLR 12, 2825–2830.",
    "Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. Computing in Science & Engineering 9(3), 90–95.",
  ]],
];
let ry = 1.35;
refs.forEach(([head, items]) => {
  s.addText(head, { x: 0.6, y: ry, w: 12.1, h: 0.36, isTextBox: true, margin: 0, fontSize: 16, bold: true, color: C.green });
  ry += 0.4;
  s.addText(items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1, paraSpaceAfter: 3 } })),
    { x: 0.6, y: ry, w: 12.1, h: items.length * 0.33 + 0.05, isTextBox: true, margin: 0, fontSize: 13, color: C.ink, valign: "top" });
  ry += items.length * 0.33 + 0.25;
});
s.addNotes([
  "KARAN · reference slide, shown after the talk (not timed)",
  "No need to read this slide. Leave it up during questions, or show it briefly after the thank-you slide.",
].join("\n"));

pres.writeFile({ fileName: OUT }).then(() => console.log("wrote", OUT));
