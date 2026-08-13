/* Redraft Lab: 2020 — alternate-timeline results view.
   Rendering is shared by the local Python app and the standalone offline export.
   The only difference is the adapter that supplies bootstrap + report data. */

const FALLOUT_SEASONS = ["2020-21", "2021-22", "2022-23", "2023-24", "2024-25"];
const DEFAULT_SEASON = "2024-25";

function seasonBaselineMeta(sd, season) {
  return ((sd && sd.actual_standings_reference) || {})[season] || {};
}

function seasonBaselineIsUnverified(sd, season) {
  const meta = seasonBaselineMeta(sd, season);
  if (meta.verified === true || meta.baseline_trust === "source_backed") return false;
  if (meta.baseline_trust === "unverified_provisional") return true;
  const status = String(meta.verification_status || "");
  if (status.includes("unverified") || status.includes("pending") || status.includes("PLACEHOLDER")) {
    return true;
  }
  // Fail closed for early seasons when metadata is missing.
  return season !== DEFAULT_SEASON;
}

function seasonBaselineLabel(sd, season) {
  const meta = seasonBaselineMeta(sd, season);
  if (meta.baseline_label) return meta.baseline_label;
  return seasonBaselineIsUnverified(sd, season)
    ? "Unverified provisional baseline"
    : "Source-backed baseline";
}
const BAND_LABELS = {
  home: "1-4 · Home court",
  playoff: "5-6 · Playoff",
  playin: "7-10 · Play-in",
  lottery: "11-15 · Lottery",
};

let bootstrap = null;
let activeReport = null;
let activeReportSelections = null;
let reportStale = false;
let falloutSeason = DEFAULT_SEASON;
let expandedConferences = false;
let reportRequestSeq = 0;
let lastChaosKey = "";
let shareStatusTimer = 0;
const SCENARIO_QUERY_PARAM = "s";
const INVALID_SCENARIO_LINK_MESSAGE =
  "That link isn’t a valid 2020 Top 3 scenario. Pick three players to start.";

const $ = (id) => document.getElementById(id);

/* Data source is injected before this file loads: api-adapter.js for the local
   Python app, demo-engine.js for the offline export. This file never talks to a
   network itself, which is what lets the export ship with zero fetch calls. */
const adapter = window.REDRAFT_ADAPTER;
if (!adapter) {
  throw new Error("No REDRAFT_ADAPTER installed. Load api-adapter.js or demo-engine.js first.");
}

async function init() {
  try {
    bootstrap = await adapter.loadBootstrap();
  } catch (err) {
    $("metaLine").textContent = `Failed to load: ${err.message}`;
    return;
  }

  $("metaLine").textContent = "2020 Top 3 only · plausible five-year timeline";
  $("packWarnText").textContent =
    bootstrap.prediction_disclaimer ||
    "Static local sandbox. Plausible timelines — not exact season predictions.";

  const assumptions = bootstrap.assumptions || [];
  if (assumptions.length) {
    $("assumptionsPanel").hidden = false;
    $("assumptionsList").innerHTML = assumptions
      .map((a) => `<li>${escapeHtml(a)}</li>`)
      .join("");
  }

  renderEditor(true);
  renderReadonly();
  renderFeaturedForks();
  renderLandscape();

  $("resetBtn").addEventListener("click", onReset);
  $("generateBtn").addEventListener("click", onGenerate);
  const chaosBtn = $("chaosBtn");
  if (chaosBtn) chaosBtn.addEventListener("click", onChaos);
  const shareBtn = $("shareBtn");
  if (shareBtn) shareBtn.addEventListener("click", onShare);
  const editPicksBtn = $("editPicksBtn");
  if (editPicksBtn) editPicksBtn.addEventListener("click", onEditPicks);
  if (window.addEventListener) {
    window.addEventListener("popstate", onPopState);
  }
  await hydrateFromLocation({ replaceInvalid: true });
}

function featuredForkList() {
  const forks = bootstrap.featured_forks || bootstrap.presets || [];
  return Array.isArray(forks) ? forks.slice(0, 3) : [];
}

function syncInterestingScenariosPanel() {
  const panel = $("interestingScenariosPanel");
  if (!panel) return;
  const featuredGroup = $("featuredGroup");
  const landscapeGroup = $("landscapeGroup");
  const hasFeatured = featuredGroup && !featuredGroup.hidden;
  const hasLandscape = landscapeGroup && !landscapeGroup.hidden;
  panel.hidden = !(hasFeatured || hasLandscape);
}

function renderFeaturedForks() {
  const group = $("featuredGroup");
  const root = $("featuredRoot");
  if (!group || !root) return;

  const forks = featuredForkList();
  if (!forks.length) {
    group.hidden = true;
    root.innerHTML = "";
    syncInterestingScenariosPanel();
    return;
  }

  group.hidden = false;
  root.innerHTML = forks
    .map((fork) => {
      const picks = (fork.selections || [])
        .map((sel) => {
          const name = sel.player_name || playerName(sel.player_id);
          return `<li><span class="featured-pick-n">#${sel.pick_number}</span> ${escapeHtml(name)}</li>`;
        })
        .join("");
      return `
        <button type="button" class="featured-card" data-fork-id="${escapeHtml(fork.id || "")}">
          <p class="featured-kicker">${escapeHtml(fork.label || "Famous fork")}</p>
          <h3>${escapeHtml(fork.hook || fork.label || "")}</h3>
          <p class="featured-line">${escapeHtml(fork.pick_line || "")}</p>
          <ul class="featured-picks">${picks}</ul>
          <p class="featured-blurb">${escapeHtml(fork.blurb || "")}</p>
          <p class="featured-action">Load &amp; run timeline</p>
        </button>`;
    })
    .join("");

  root.querySelectorAll(".featured-card").forEach((card) => {
    card.addEventListener("click", () => {
      const fork = forks.find((row) => row.id === card.getAttribute("data-fork-id"));
      if (fork) loadFeaturedFork(fork);
    });
  });
  syncInterestingScenariosPanel();
}

async function loadFeaturedFork(fork) {
  const picks = fork.selections || [];
  for (const pick of picks) {
    const select = $(`pick-${pick.pick_number}`);
    if (select && pick.player_id) select.value = pick.player_id;
  }
  $("editorError").hidden = true;
  await onGenerate();
}

function renderLandscape() {
  const group = $("landscapeGroup");
  const root = $("landscapeRoot");
  if (!group || !root) return;

  const landscape = bootstrap.scenario_landscape;
  const insights = (landscape && landscape.insights) || [];
  if (!insights.length) {
    group.hidden = true;
    root.innerHTML = "";
    syncInterestingScenariosPanel();
    return;
  }

  group.hidden = false;
  root.innerHTML = insights
    .map((insight) => {
      const picks = (insight.picks || [])
        .map(
          (pick) =>
            `<li><span class="landscape-pick-n">#${pick.pick_number}</span> ` +
            `${escapeHtml(pick.team_name || "")} → ${escapeHtml(pick.player_name || "")}</li>`
        )
        .join("");
      const metric = insight.metric || {};
      const metricDisplay = metric.display || metric.value || "";
      return `
        <button type="button" class="landscape-card" data-insight-id="${escapeHtml(insight.id || "")}">
          <p class="landscape-kicker">${escapeHtml(insight.card_title || insight.label || "")}</p>
          <h3>${escapeHtml(insight.label || "")}</h3>
          <p class="landscape-metric">${escapeHtml(String(metricDisplay))}</p>
          <ul class="landscape-picks">${picks}</ul>
          <p class="landscape-summary">${escapeHtml(insight.summary || "")}</p>
          <p class="landscape-action">Run this Top 3</p>
        </button>`;
    })
    .join("");

  root.querySelectorAll(".landscape-card").forEach((card) => {
    card.addEventListener("click", () => {
      const insight = insights.find((row) => row.id === card.getAttribute("data-insight-id"));
      if (insight) loadLandscapeScenario(insight);
    });
  });
  syncInterestingScenariosPanel();
}

async function loadLandscapeScenario(insight) {
  const picks = insight.picks || [];
  for (const pick of picks) {
    const select = $(`pick-${pick.pick_number}`);
    if (select && pick.player_id) select.value = pick.player_id;
  }
  $("editorError").hidden = true;
  await onGenerate();
}

function renderEditor(resetToReality = true) {
  const root = $("editablePicks");
  const previous = {};
  if (!resetToReality) {
    for (const pick of bootstrap.editable_picks) {
      const el = $(`pick-${pick.pick_number}`);
      if (el) previous[pick.pick_number] = el.value;
    }
  }

  root.innerHTML = "";
  for (const pick of bootstrap.editable_picks) {
    const row = document.createElement("div");
    row.className = "pick-row";
    const selected = previous[pick.pick_number] || pick.real_player_id;
    row.innerHTML = `
      <label for="pick-${pick.pick_number}">Pick ${pick.pick_number}</label>
      <div class="team-name">${escapeHtml(pick.team_name)}</div>
      <select id="pick-${pick.pick_number}" data-pick="${pick.pick_number}"></select>
    `;
    root.appendChild(row);
    const select = row.querySelector("select");
    for (const player of bootstrap.curated_board) {
      const opt = document.createElement("option");
      opt.value = player.player_id;
      opt.textContent = `${player.name} · ${player.position || "?"} · real #${player.original_pick}`;
      if (player.player_id === selected) opt.selected = true;
      select.appendChild(opt);
    }
    select.value = selected;
    select.addEventListener("change", () => {
      $("editorError").hidden = true;
      syncReportStaleState();
    });
  }
}

function selectionsEqual(a, b) {
  if (!a || !b || a.length !== b.length) return false;
  const byPick = Object.fromEntries(b.map((row) => [row.pick_number, row.player_id]));
  return a.every((row) => byPick[row.pick_number] === row.player_id);
}

function setPickControlsEnabled(enabled) {
  if (!bootstrap) return;
  for (const pick of bootstrap.editable_picks || []) {
    const el = $(`pick-${pick.pick_number}`);
    if (el) el.disabled = !enabled;
  }
}

function toggleClass(el, name, on) {
  if (!el) return;
  if (el.classList && typeof el.classList.toggle === "function") {
    el.classList.toggle(name, Boolean(on));
    return;
  }
  const parts = String(el.className || "")
    .split(/\s+/)
    .filter(Boolean)
    .filter((c) => c !== name);
  if (on) parts.push(name);
  el.className = parts.join(" ");
}

function syncReportStaleState() {
  // Banner/dim track whether the editor still matches the submitted report picks.
  const panel = $("reportPanel");
  const banner = $("staleReportBanner");
  if (!activeReport || !activeReportSelections) {
    reportStale = false;
    toggleClass(panel, "is-stale", false);
    if (banner) banner.hidden = true;
    return;
  }
  const stale = !selectionsEqual(activeReportSelections, currentSelections());
  reportStale = stale;
  toggleClass(panel, "is-stale", stale);
  if (banner) banner.hidden = !stale;
}

function onEditPicks() {
  const stage = document.querySelector(".draft-stage");
  if (stage && typeof stage.scrollIntoView === "function") {
    stage.scrollIntoView({
      behavior: prefersReducedMotion() ? "auto" : "smooth",
      block: "start",
    });
  }
  const first = $("pick-1");
  if (first && typeof first.focus === "function") first.focus();
}

function renderReadonly() {
  $("readonlyPicks").innerHTML = bootstrap.readonly_picks
    .map(
      (p) => `
      <div class="readonly-row">
        <div>Pick ${p.pick_number}</div>
        <div>${escapeHtml(p.team_name)}</div>
        <div>${escapeHtml(p.player_name)}</div>
      </div>`
    )
    .join("");
}

function currentSelections() {
  return bootstrap.editable_picks.map((pick) => ({
    pick_number: pick.pick_number,
    player_id: $(`pick-${pick.pick_number}`).value,
  }));
}

function clientDuplicateCheck(selections) {
  const seen = new Map();
  for (const row of selections) {
    if (seen.has(row.player_id)) {
      return `Duplicate player on picks ${seen.get(row.player_id)} and ${row.pick_number}.`;
    }
    seen.set(row.player_id, row.pick_number);
  }
  return null;
}

async function onGenerate(options) {
  $("editorError").hidden = true;
  const selections = currentSelections();
  const dup = clientDuplicateCheck(selections);
  if (dup) {
    // Invalid editor state must not keep describing an older valid dossier.
    clearReport();
    $("editorError").hidden = false;
    $("editorError").textContent = dup;
    return;
  }

  const writeUrl = !(options && options.writeUrl === false);
  const requestId = ++reportRequestSeq;
  const requestSelections = selections.map((row) => ({ ...row }));
  // Drop any prior dossier before this request owns the current picks.
  // Prevents Reset/Run from leaving an old alternate timeline on screen
  // while a new request is in flight — or after it fails.
  clearReport();
  setActionButtonsEnabled(false);
  setPickControlsEnabled(false);
  try {
    const envelope = await adapter.requestReport(requestSelections);
    // Ignore stale / mismatched responses when Reset / Run / presets overlap.
    if (requestId !== reportRequestSeq) return;
    if (!selectionsEqual(requestSelections, currentSelections())) return;
    renderWarnings(envelope.validation && envelope.validation.warnings);
    if (!envelope.ok) {
      const errs =
        (envelope.validation && envelope.validation.errors) ||
        envelope.errors || ["Report generation failed"];
      // Prior dossier was already cleared at request start; do not clearReport()
      // here or current-envelope validation warnings would be wiped.
      $("editorError").hidden = false;
      $("editorError").textContent = errs.join(" ");
      return;
    }
    renderReport(envelope.report, requestSelections);
    if (writeUrl) {
      writeScenarioUrl(requestSelections, { push: true });
    }
  } catch (err) {
    if (requestId !== reportRequestSeq) return;
    clearReport();
    $("editorError").hidden = false;
    $("editorError").textContent = err.message || String(err);
  } finally {
    if (requestId === reportRequestSeq) {
      setActionButtonsEnabled(true);
      setPickControlsEnabled(true);
    }
  }
}

async function onReset() {
  // Same canonical path as famous forks: restore baseline picks, then generate.
  // onGenerate clears any prior report before the new request starts.
  renderEditor(true);
  $("editorError").hidden = true;
  await onGenerate({ writeUrl: false });
  writeScenarioUrl(null, { push: true });
}

async function onChaos() {
  const keys = chaosPoolKeys();
  if (!keys.length) {
    $("editorError").hidden = false;
    $("editorError").textContent = "Chaos pool is empty.";
    return;
  }
  const currentKey = scenarioKeyFromSelections(currentSelections());
  const chosen = chooseChaosScenarioKey(keys, lastChaosKey, currentKey);
  const playerIds = playerIdsFromScenarioKey(chosen);
  if (!chosen || !playerIds || !isPlayableTriplet(playerIds)) {
    $("editorError").hidden = false;
    $("editorError").textContent = "Chaos could not load a valid scenario.";
    return;
  }
  lastChaosKey = chosen;
  applyPlayerIdsToEditor(playerIds);
  $("editorError").hidden = true;
  await onGenerate();
}

function renderWarnings(warnings) {
  const panel = $("warningsPanel");
  const list = $("warningsList");
  if (!warnings || !warnings.length) {
    panel.hidden = true;
    list.innerHTML = "";
    return;
  }
  panel.hidden = false;
  list.innerHTML = warnings.map((w) => `<li>${escapeHtml(w)}</li>`).join("");
}

function clearReport() {
  $("reportPanel").hidden = true;
  toggleClass($("reportPanel"), "is-stale", false);
  $("reportRoot").innerHTML = "";
  $("warningsPanel").hidden = true;
  $("warningsList").innerHTML = "";
  $("noChangeCallout").hidden = true;
  const banner = $("staleReportBanner");
  if (banner) banner.hidden = true;
  activeReport = null;
  activeReportSelections = null;
  reportStale = false;
  syncShareControl(false);
}

/* ---------------------------------------------------------------- dashboard
   Simplify Results v2 — answer first, then evidence:
   Quick Verdict → Your Rewrite → 5-Year Timeline → Team Fallout →
   Why It Happened → Conference board / Ripple (detail) → Trust

   Most Fascinating only when a genuine landscape insight exists.
   Mobile Dossier Scan Pass — sticky jump nav + section anchors.
   Hierarchy and model ownership stay unchanged (Python owns math).
*/

function trustChip(label, kind) {
  const cls = kind === "verified" ? "verified" : "assumption";
  return `<span class="source-pill ${cls}">${escapeHtml(label)}</span>`;
}

function cardCaveat(blurb, card) {
  /* Prefer a unique uncertainty note; skip generic mock/disclaimer echoes. */
  const raw = ((blurb && blurb.caveats) || [])[0] || (card && card.uncertainty_note) || "";
  if (!raw) return "";
  const lower = String(raw).toLowerCase();
  if (
    lower.includes("deterministic mock") ||
    lower.includes("fallout estimate inside this transparent") ||
    lower.includes("fallout estimate · internal model assumption") ||
    lower.includes("schedule, health, and roster chaos")
  ) {
    return "";
  }
  return String(raw);
}

const AXIS_BASKETBALL = {
  creation: "creation",
  shooting: "spacing",
  defense: "defense",
  identity: "timeline fit",
};

function renderReport(report, boundSelections) {
  activeReport = report;
  activeReportSelections = (boundSelections || currentSelections()).map((row) => ({
    ...row,
  }));
  reportStale = false;
  falloutSeason = DEFAULT_SEASON;
  expandedConferences = false;

  $("reportPanel").hidden = false;
  toggleClass($("reportPanel"), "is-stale", false);
  const banner = $("staleReportBanner");
  if (banner) banner.hidden = true;
  const badge = $("materialBadge");
  const callout = $("noChangeCallout");
  if (report.material_change) {
    badge.textContent = "Material draft change";
    badge.className = "badge material";
    callout.hidden = true;
  } else {
    badge.textContent = "No material draft change";
    badge.className = "badge none";
    callout.hidden = false;
    callout.textContent =
      "Top 3 matches real life. This is the baseline board — no alternate timeline to score.";
  }

  // Verdict first — rewrite cards are evidence, not the answer.
  // Results Brain v2: suppress redundant landscape callout when a hero package leads.
  $("reportRoot").innerHTML = `
    ${renderDossierNav(report)}
    ${renderDossierHeader(report)}
    ${renderMostFascinatingScenario(report)}
    ${renderRewriteBoard(report)}
    ${renderFiveYearTimeline(report)}
    ${renderTeamDossiers(report)}
    ${renderWhyItHappened(report)}
    <div id="falloutBoardRoot">${renderConferenceFallout(report, falloutSeason)}</div>
    ${renderRippleEffects(report)}
    ${renderTrustAndDetail(report)}
  `;
  bindFalloutControls();
  bindDossierNav();
  syncShareControl(true);
  scrollReportIntoView();
  focusReportHeading();
}

function dossierNavItems(report) {
  const lf = report.league_fallout || {};
  const block = lf.value_removed_elsewhere || report.displacement || {};
  const entries = block.entries || [];
  const hasRipple = entries.length > 0;
  const blurbs = report.franchise_impact || [];
  const cards = (report.standings_delta || {}).impact_cards || [];
  const hasTeams = blurbs.length > 0 || cards.length > 0;
  const hasWhy =
    (((report.basketball_brain || {}).explanations) || []).length > 0 ||
    ((report.what_changed && report.what_changed.changes) || []).length > 0;

  const items = [{ id: "dossier-verdict", label: "Verdict" }];
  if (mostFascinatingScenario(report)) {
    items.push({ id: "dossier-fascinating", label: "Fascinating" });
  }
  items.push({ id: "dossier-rewrite", label: "Rewrite" });
  items.push({ id: "dossier-timeline", label: "Timeline" });
  if (hasTeams) items.push({ id: "dossier-teams", label: "Teams" });
  if (hasWhy) items.push({ id: "dossier-why", label: "Why" });
  items.push({ id: "dossier-conference", label: "Board" });
  if (hasRipple) items.push({ id: "dossier-ripple", label: "Ripple" });
  items.push({ id: "dossier-trust", label: "Trust" });
  return items;
}

function renderDossierNav(report) {
  const items = dossierNavItems(report);
  return `
    <nav class="dossier-nav" aria-label="Dossier sections">
      <p class="dossier-nav-label">Scan</p>
      <div class="dossier-nav-track" role="list">
        ${items
          .map(
            (item) =>
              `<a class="dossier-nav-chip" role="listitem" href="#${escapeHtml(item.id)}">${escapeHtml(item.label)}</a>`
          )
          .join("")}
      </div>
    </nav>`;
}

function bindDossierNav() {
  const root = $("reportRoot");
  if (!root) return;
  root.querySelectorAll(".dossier-nav-chip").forEach((chip) => {
    chip.addEventListener("click", (event) => {
      const href = chip.getAttribute("href") || "";
      if (!href.startsWith("#")) return;
      const target = document.getElementById(href.slice(1));
      if (!target) return;
      event.preventDefault();
      target.scrollIntoView({
        behavior: prefersReducedMotion() ? "auto" : "smooth",
        block: "start",
      });
      replaceLocationHash(href.slice(1));
    });
  });
}

function heroPackageFromReport(report) {
  const lf = report.league_fallout || {};
  const lead = ((lf.lead_story || {}).lead) || {};
  const hero = lead.hero_package;
  if (hero && typeof hero === "object" && (hero.declaration || hero.kicker)) {
    return hero;
  }
  return null;
}

function renderHeroReceipts(receipts) {
  const rows = Array.isArray(receipts) ? receipts.slice(0, 4) : [];
  if (!rows.length) return "";
  return `
    <div class="hero-receipts" aria-label="Causal receipts">
      <p class="hero-subkicker">How this was earned</p>
      <ol class="hero-receipt-list">
        ${rows
          .map((row) => {
            const tier = String(row.tier || "strong_inference").replace(/_/g, " ");
            const year = row.year != null ? String(row.year) : "";
            const label = row.label ? String(row.label) : "";
            const meta = [year, label, tier].filter(Boolean).join(" · ");
            return `<li class="hero-receipt tier-${escapeHtml(
              String(row.tier || "strong_inference")
            )}">
              <span class="hero-receipt-meta">${escapeHtml(meta)}</span>
              <span class="hero-receipt-text">${escapeHtml(row.text || "")}</span>
            </li>`;
          })
          .join("")}
      </ol>
    </div>`;
}

function renderHeroRabbitHoles(holes) {
  const rows = Array.isArray(holes) ? holes.slice(0, 3) : [];
  if (!rows.length) return "";
  return `
    <div class="hero-rabbit-holes" aria-label="Supporting rabbit holes">
      <p class="hero-subkicker">Keep going</p>
      <div class="hero-rabbit-grid">
        ${rows
          .map((row) => {
            const domain = String(row.impact_domain || "supporting").replace(/_/g, " ");
            const certainty = String(row.certainty || "").replace(/_/g, " ");
            const meta = [domain, certainty].filter(Boolean).join(" · ");
            return `<article class="hero-rabbit-card">
              <p class="hero-rabbit-meta">${escapeHtml(meta)}</p>
              <h4>${escapeHtml(row.title || "Supporting path")}</h4>
              <p>${escapeHtml(row.summary || "")}</p>
            </article>`;
          })
          .join("")}
      </div>
    </div>`;
}

function renderDossierHeader(report) {
  const lf = report.league_fallout || {};
  const kind = lf.result_kind === "baseline" ? "flat" : "live";
  const lead = ((lf.lead_story || {}).lead) || {};
  const hero = heroPackageFromReport(report);
  const hist = lead.certainty;
  const falloutConf = lf.confidence || "Low";
  const chips = [];
  const terminalTier =
    (hero && (hero.terminal_claim_tier || hero.declaration_claim_tier)) || null;
  if (terminalTier) {
    chips.push(
      `<span class="trust-pill claim">${escapeHtml(
        `Lead claim: ${String(terminalTier).replace(/_/g, " ")}`
      )}</span>`
    );
  }
  if (hero && hero.confidence) {
    chips.push(
      `<span class="trust-pill hist">${escapeHtml(
        `Hero confidence: ${hero.confidence}`
      )}</span>`
    );
  }
  if (hist && ["certain", "strong_inference", "speculative"].includes(String(hist))) {
    chips.push(
      `<span class="trust-pill hist">${escapeHtml(
        `Historical dependency: ${String(hist).replace(/_/g, " ")}`
      )}</span>`
    );
  }
  if (lf.result_kind !== "baseline") {
    chips.push(
      `<span class="trust-pill fallout">${escapeHtml(
        `Modeled fallout: ${falloutConf}`
      )}</span>`
    );
  } else {
    chips.push(
      `<span class="trust-pill">${escapeHtml(
        `${report.confidence || "Medium"} report`
      )}</span>`
    );
  }

  if (hero) {
    const timeLabel =
      (hero.time_span && hero.time_span.label) || hero.kicker || "Quick verdict";
    const declaration = hero.declaration || lf.headline || "No timeline shift to report";
    const impact = hero.impact_summary || lf.result_line || report.summary || "";
    const bow = hero.closing_bow
      ? `<p class="hero-bow">${escapeHtml(hero.closing_bow)}</p>`
      : "";
    return `
    <section id="dossier-verdict" class="fallout-headline dossier-header dossier-anchor hero-package ${kind}">
      <div class="dossier-header-top">
        <p class="hero-kicker">${escapeHtml(timeLabel)}</p>
        <div class="trust-pill-row">${chips.join("")}</div>
      </div>
      <h3>${escapeHtml(declaration)}</h3>
      <p class="headline-result hero-impact">${escapeHtml(impact)}</p>
      ${bow}
      ${renderHeroReceipts(hero.causal_receipts)}
      ${renderHeroRabbitHoles(hero.rabbit_holes)}
      ${renderTakeStrip(lf)}
    </section>`;
  }

  // Graceful fallback for older cached reports without hero_package.
  return `
    <section id="dossier-verdict" class="fallout-headline dossier-header dossier-anchor ${kind}">
      <div class="dossier-header-top">
        <p class="hero-kicker">Quick verdict</p>
        <div class="trust-pill-row">${chips.join("")}</div>
      </div>
      <h3>${escapeHtml(lf.headline || "No timeline shift to report")}</h3>
      <p class="headline-result">${escapeHtml(lf.result_line || report.summary || "")}</p>
      ${renderTakeStrip(lf)}
    </section>`;
}

function scenarioKeyFromSelections(selections) {
  const byPick = {};
  for (const sel of selections || []) {
    byPick[sel.pick_number] = sel.player_id;
  }
  if (!byPick[1] || !byPick[2] || !byPick[3]) return "";
  return `p1=${byPick[1]}|p2=${byPick[2]}|p3=${byPick[3]}`;
}

function playerIdsFromSelections(selections) {
  const byPick = {};
  for (const sel of selections || []) {
    byPick[sel.pick_number] = sel.player_id;
  }
  if (!byPick[1] || !byPick[2] || !byPick[3]) return null;
  return [byPick[1], byPick[2], byPick[3]];
}

function compactTokenFromPlayerIds(playerIds) {
  const ids = (playerIds || []).map((id) => String(id || "").trim());
  if (ids.length !== 3) return "";
  const valid = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
  if (ids.some((id) => !valid.test(id))) return "";
  if (new Set(ids).size !== 3) return "";
  return ids.join(".");
}

function playerIdsFromCompactToken(token) {
  const raw = String(token || "").trim();
  if (!raw) return null;
  const ids = raw.split(".");
  if (ids.length !== 3) return null;
  const valid = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
  if (ids.some((id) => !valid.test(id))) return null;
  if (new Set(ids).size !== 3) return null;
  return ids;
}

function playerIdsFromScenarioKey(key) {
  const parts = String(key || "").split("|");
  if (parts.length !== 3) return null;
  const ids = [];
  for (let i = 0; i < 3; i += 1) {
    const prefix = `p${i + 1}=`;
    if (parts[i].indexOf(prefix) !== 0) return null;
    const id = parts[i].slice(prefix.length);
    if (!id) return null;
    ids.push(id);
  }
  if (new Set(ids).size !== 3) return null;
  return ids;
}

function boardIdSet() {
  return new Set((bootstrap.curated_board || []).map((row) => row.player_id));
}

function isPlayableTriplet(playerIds) {
  if (!playerIds || playerIds.length !== 3) return false;
  const board = boardIdSet();
  return playerIds.every((id) => board.has(id)) && new Set(playerIds).size === 3;
}

function applyPlayerIdsToEditor(playerIds) {
  (playerIds || []).forEach((id, index) => {
    const el = $(`pick-${index + 1}`);
    if (el) el.value = id;
  });
}

function setActionButtonsEnabled(enabled) {
  ["generateBtn", "resetBtn", "chaosBtn"].forEach((id) => {
    const el = $(id);
    if (el) el.disabled = !enabled;
  });
}

function prefersReducedMotion() {
  return Boolean(
    window.matchMedia &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches
  );
}

function scrollReportIntoView() {
  const panel = $("reportPanel");
  if (!panel || typeof panel.scrollIntoView !== "function") return;
  panel.scrollIntoView({
    behavior: prefersReducedMotion() ? "auto" : "smooth",
    block: "start",
  });
}

function focusReportHeading() {
  const heading = $("reportHeading");
  if (heading && typeof heading.focus === "function") {
    heading.focus({ preventScroll: true });
  }
}

function currentUrl() {
  try {
    if (!window.location || !window.location.href) return null;
    return new URL(window.location.href);
  } catch (err) {
    return null;
  }
}

function locationSearchParams() {
  const url = currentUrl();
  if (url) return url.searchParams;
  try {
    const search = (window.location && window.location.search) || "";
    return new URLSearchParams(search);
  } catch (err) {
    return new URLSearchParams();
  }
}

function readScenarioTokenFromLocation() {
  const params = locationSearchParams();
  const all = params.getAll ? params.getAll(SCENARIO_QUERY_PARAM) : [];
  if (all.length > 1) return { status: "invalid", token: "" };
  const token = params.get(SCENARIO_QUERY_PARAM);
  if (token == null || token === "") return { status: "empty", token: "" };
  return { status: "present", token };
}

function scenarioPathForToken(token) {
  const url = currentUrl();
  if (!url) {
    const path = (window.location && window.location.pathname) || "";
    return token ? `${path}?${SCENARIO_QUERY_PARAM}=${encodeURIComponent(token)}` : path;
  }
  if (token) url.searchParams.set(SCENARIO_QUERY_PARAM, token);
  else url.searchParams.delete(SCENARIO_QUERY_PARAM);
  url.hash = "";
  return url.pathname + url.search;
}

function writeScenarioUrl(selectionsOrNull, options) {
  const hist = window.history;
  if (!hist || (typeof hist.pushState !== "function" && typeof hist.replaceState !== "function")) {
    return;
  }
  const push = !(options && options.push === false);
  const playerIds = selectionsOrNull ? playerIdsFromSelections(selectionsOrNull) : null;
  const token = playerIds ? compactTokenFromPlayerIds(playerIds) : "";
  const next = scenarioPathForToken(token || "");
  const loc = window.location || {};
  const current = `${loc.pathname || ""}${loc.search || ""}`;
  if (next === current) return;
  const state = { scenario: token || null };
  if (push && typeof hist.pushState === "function") {
    hist.pushState(state, "", next);
  } else if (typeof hist.replaceState === "function") {
    hist.replaceState(state, "", next);
  }
}

function replaceLocationHash(fragment) {
  const hist = window.history;
  if (!hist || typeof hist.replaceState !== "function") return;
  const url = currentUrl();
  const hash = fragment ? `#${fragment}` : "";
  const loc = window.location || {};
  const next = url
    ? `${url.pathname}${url.search}${hash}`
    : `${loc.pathname || ""}${loc.search || ""}${hash}`;
  hist.replaceState(hist.state || null, "", next);
}

function shareableScenarioHref(selections) {
  const playerIds = playerIdsFromSelections(selections);
  const token = compactTokenFromPlayerIds(playerIds || []);
  if (!token) return "";
  const relative = scenarioPathForToken(token);
  try {
    return new URL(relative, window.location.href).href;
  } catch (err) {
    return relative;
  }
}

async function hydrateFromLocation(options) {
  const replaceInvalid = !(options && options.replaceInvalid === false);
  const read = readScenarioTokenFromLocation();
  if (read.status === "empty") return;
  const playerIds = playerIdsFromCompactToken(read.token);
  if (read.status === "invalid" || !playerIds || !isPlayableTriplet(playerIds)) {
    renderEditor(true);
    clearReport();
    $("editorError").hidden = false;
    $("editorError").textContent = INVALID_SCENARIO_LINK_MESSAGE;
    if (replaceInvalid) writeScenarioUrl(null, { push: false });
    const err = $("editorError");
    if (err && typeof err.focus === "function") {
      err.setAttribute("tabindex", "-1");
      err.focus({ preventScroll: true });
    }
    return;
  }
  applyPlayerIdsToEditor(playerIds);
  $("editorError").hidden = true;
  await onGenerate({ writeUrl: false });
}

async function onPopState() {
  const read = readScenarioTokenFromLocation();
  if (read.status === "empty") {
    renderEditor(true);
    $("editorError").hidden = true;
    clearReport();
    return;
  }
  await hydrateFromLocation({ replaceInvalid: true });
}

function chaosPoolKeys() {
  const pool = (bootstrap && bootstrap.chaos_pool) || {};
  const keys = pool.scenario_keys;
  return Array.isArray(keys) ? keys.filter(Boolean) : [];
}

function chooseChaosScenarioKey(pool, lastKey, currentKey, rand) {
  const keys = (pool || []).filter(Boolean);
  if (!keys.length) return "";
  const avoid = {};
  if (lastKey) avoid[lastKey] = true;
  if (currentKey) avoid[currentKey] = true;
  let choices = keys.filter((key) => !avoid[key]);
  if (!choices.length) choices = keys.filter((key) => key !== lastKey);
  if (!choices.length) choices = keys;
  const roll = typeof rand === "function" ? rand() : Math.random();
  const index = Math.floor(roll * choices.length);
  return choices[Math.min(Math.max(index, 0), choices.length - 1)];
}

function syncShareControl(visible) {
  const btn = $("shareBtn");
  const status = $("shareStatus");
  if (btn) btn.hidden = !visible;
  if (status && !visible) status.textContent = "";
}

function setShareStatus(message) {
  const status = $("shareStatus");
  if (!status) return;
  status.textContent = message || "";
  if (shareStatusTimer) clearTimeout(shareStatusTimer);
  if (message) {
    shareStatusTimer = setTimeout(() => {
      if (status.textContent === message) status.textContent = "";
    }, 2400);
  }
}

function fallbackCopyText(text) {
  try {
    if (!document.body || typeof document.createElement !== "function") return false;
    const field = document.createElement("textarea");
    field.value = text;
    field.setAttribute("readonly", "readonly");
    field.style.position = "fixed";
    field.style.left = "-9999px";
    document.body.appendChild(field);
    field.select();
    const ok = typeof document.execCommand === "function" && document.execCommand("copy");
    document.body.removeChild(field);
    return Boolean(ok);
  } catch (err) {
    return false;
  }
}

async function onShare() {
  const href = shareableScenarioHref(activeReportSelections);
  if (!href) {
    setShareStatus("Nothing to share yet.");
    return;
  }
  const payload = {
    title: document.title || "Redraft Lab: 2020",
    text: "Alternate 2020 Top 3 timeline",
    url: href,
  };
  const nav = window.navigator || {};
  if (nav.share) {
    try {
      if (!nav.canShare || nav.canShare(payload)) {
        await nav.share(payload);
        return;
      }
    } catch (err) {
      if (err && err.name === "AbortError") return;
    }
  }
  try {
    if (nav.clipboard && typeof nav.clipboard.writeText === "function") {
      await nav.clipboard.writeText(href);
      setShareStatus("Link copied.");
      return;
    }
  } catch (err) {
    /* fall through */
  }
  if (fallbackCopyText(href)) {
    setShareStatus("Link copied.");
    return;
  }
  setShareStatus("Copy failed. Copy from the address bar.");
}

function landscapeInsightForReport(report) {
  const landscape = (bootstrap && bootstrap.scenario_landscape) || {};
  const insights = landscape.insights || [];
  if (!insights.length) return null;
  // Bind to the report's scenario only — never the live editor (stale-mix risk).
  const key =
    typeof report.scenario_id === "string" && report.scenario_id.indexOf("p1=") === 0
      ? report.scenario_id
      : scenarioKeyFromSelections(activeReportSelections || []);
  if (!key) return null;
  return insights.find((row) => row.scenario_key === key) || null;
}

function mostFascinatingScenario(report) {
  const lf = report.league_fallout || {};
  if (lf.result_kind === "baseline") return null;

  // Results Brain v2: when Python already owns a strong hero package, do not
  // place a competing "Most Fascinating Scenario" card on the results page.
  // Landing Interesting Scenarios accordion behavior is unchanged.
  const hero = heroPackageFromReport(report);
  if (hero && hero.declaration && (hero.rabbit_holes || []).length) {
    return null;
  }
  if (hero && hero.declaration && lf.result_kind === "material") {
    return null;
  }

  // Suppress the redundant winner/loser fallback — take-strip already covers that.
  const matched = landscapeInsightForReport(report);
  if (!matched) return null;

  const metric = matched.metric || {};
  const metricDisplay = metric.display || metric.value || "";
  return {
    kicker: matched.card_title || "Landscape highlight",
    title: matched.label || "Most fascinating angle",
    line: metricDisplay ? String(metricDisplay) : "",
    explanation: matched.summary || matched.metric_explanation || "",
    note: "Landscape highlight for this Top 3 — ranked inside this model, not a prediction.",
  };
}

function renderMostFascinatingScenario(report) {
  const featured = mostFascinatingScenario(report);
  if (!featured) return "";
  const tone = featured.tone ? ` ${featured.tone}` : "";
  return `
    <section id="dossier-fascinating" class="dossier-section fascinating-scenario dossier-anchor${tone}">
      <div class="section-head">
        <p class="hero-kicker">Most Fascinating Scenario</p>
        <h3>${escapeHtml(featured.title)}</h3>
        <p class="muted">${escapeHtml(featured.kicker)}</p>
      </div>
      ${featured.line ? `<p class="fascinating-line">${escapeHtml(featured.line)}</p>` : ""}
      ${
        featured.explanation
          ? `<p class="fascinating-explanation">${escapeHtml(featured.explanation)}</p>`
          : ""
      }
      <p class="fascinating-note">${escapeHtml(featured.note)}</p>
    </section>`;
}

function renderTakeStrip(lf) {
  if (lf.result_kind === "baseline") {
    return `
      <div class="take-strip">
        <div class="take-cell">
          <span class="take-label">Take</span>
          <strong>Reality holds</strong>
          <em>Change a Top 3 pick to open an alternate timeline.</em>
        </div>
      </div>`;
  }
  const cells = [
    takeCell("Biggest winner", lf.biggest_winner, "good"),
    takeCell("Biggest loser", lf.biggest_loser, "bad"),
    takeCell("Most changed identity", lf.most_changed_identity, "flat"),
  ].filter(Boolean);
  if (!cells.length) return "";
  return `<div class="take-strip">${cells.join("")}</div>`;
}

function takeCell(label, spot, tone) {
  if (!spot) return "";
  const delta = Number(spot.peak_win_delta || 0);
  const deltaText = `${delta > 0 ? "+" : ""}${delta} W peak`;
  return `
    <div class="take-cell ${tone}">
      <span class="take-label">${escapeHtml(label)}</span>
      <strong>${escapeHtml(spot.short_name || spot.team_name || "")}</strong>
      <em>${escapeHtml(deltaText)} · ${escapeHtml(spot.player_line || "")}</em>
    </div>`;
}

function brainByTeam(report) {
  const rows = ((report.basketball_brain || {}).explanations) || [];
  return Object.fromEntries(rows.map((row) => [row.team_id, row]));
}

function renderBrainFitBlock(brain, opts) {
  if (!brain || !brain.fit_summary) return "";
  const compact = opts && opts.compact;
  const reasons = (brain.basketball_reasons || []).slice(0, 4);
  const reasonLine = reasons.length
    ? `<p class="brain-reasons">${reasons.map((r) => escapeHtml(r)).join(" · ")}</p>`
    : "";
  if (compact) {
    return `
      <div class="brain-fit compact">
        <div class="brain-head">
          <p class="brain-kicker">Basketball Brain</p>
          ${trustChip("Model assumption", "assumption")}
        </div>
        <p class="brain-summary">${escapeHtml(brain.fit_summary)}</p>
        ${reasonLine}
      </div>`;
  }
  return `
    <div class="brain-fit">
      <div class="brain-head">
        <p class="brain-kicker">Basketball Brain</p>
        ${trustChip("Model assumption", "assumption")}
      </div>
      <p class="brain-summary">${escapeHtml(brain.fit_summary)}</p>
      ${brain.role_gain ? `<p class="brain-line"><span>Role gain</span> ${escapeHtml(brain.role_gain)}</p>` : ""}
      ${brain.role_loss ? `<p class="brain-line"><span>Role loss</span> ${escapeHtml(brain.role_loss)}</p>` : ""}
      ${brain.runway_note ? `<p class="brain-line"><span>Runway</span> ${escapeHtml(brain.runway_note)}</p>` : ""}
      ${brain.translation_risk ? `<p class="brain-line"><span>Translation</span> ${escapeHtml(brain.translation_risk)}</p>` : ""}
      ${reasonLine}
    </div>`;
}

function renderRewriteBoard(report) {
  const board = report.reality_vs_rewrite;
  if (!board || !Array.isArray(board.rows) || !board.rows.length) {
    return renderRewriteBoardFallback(report);
  }
  const brainMap = brainByTeam(report);
  const cards = board.rows
    .map((row) => {
      const changed = Boolean(row.changed);
      const brain = brainMap[row.team_id] || {};
      const cueClass = movementCueClass(row.movement_cue);
      const realCue = row.real_player_cue
        ? `<span class="compare-cue real-cue">${escapeHtml(row.real_player_cue)}</span>`
        : "";
      const archetypeBit =
        changed && brain.alt_archetype_label
          ? `<p class="rewrite-archetype">${escapeHtml(brain.real_archetype_label || "real profile")} → ${escapeHtml(brain.alt_archetype_label)}</p>`
          : "";
      return `
        <article class="rewrite-card compare-card ${changed ? "changed" : "unchanged"}">
          <div class="compare-top">
            <p class="hero-kicker">Pick ${Number(row.pick_number)} · ${escapeHtml(row.team_short || shortTeam(row.team_name || teamName(row.team_id)))}</p>
            <p class="rewrite-state">${escapeHtml(row.status_label || (changed ? "Changed" : "Unchanged"))}</p>
          </div>
          <div class="compare-columns">
            <div class="compare-col reality">
              <span>${escapeHtml(board.reality_label || "Real 2020 Board")}</span>
              <strong>${escapeHtml(row.real_player_name || playerName(row.real_player_id))}</strong>
              ${realCue}
            </div>
            <div class="rewrite-arrow" aria-hidden="true">→</div>
            <div class="compare-col timeline">
              <span>${escapeHtml(board.timeline_label || "Your Timeline")}</span>
              <strong>${escapeHtml(row.alt_player_name || playerName(row.alt_player_id))}</strong>
              <span class="compare-cue ${cueClass}">${escapeHtml(row.movement_cue || "")}</span>
            </div>
          </div>
          ${changed ? archetypeBit : ""}
        </article>`;
    })
    .join("");
  return `
    <section id="dossier-rewrite" class="dossier-section rewrite-board compare-board dossier-anchor compact-rewrite">
      <div class="section-head compact">
        <p class="hero-kicker">Your Rewrite</p>
        <h3>Picks 1–3 · Reality vs Rewrite</h3>
      </div>
      <div class="rewrite-grid compare-grid">${cards}</div>
      <p class="trust-cue compare-context">Picks 4–14 stay real-history context; this MVP does not cascade the rest of the draft.</p>
    </section>`;
}

function movementCueClass(cue) {
  const value = String(cue || "").toLowerCase();
  if (value.includes("pulled")) return "cue-pulled";
  if (value.includes("displaced")) return "cue-displaced";
  if (value.includes("moved within")) return "cue-moved";
  if (value.includes("stayed")) return "cue-stayed";
  return "";
}

function renderRewriteBoardFallback(report) {
  /* Legacy path if an old cached report lacks reality_vs_rewrite. */
  const changes = (report.what_changed && report.what_changed.changes) || [];
  const byPick = Object.fromEntries(changes.map((c) => [Number(c.pick_number), c]));
  const slots = bootstrap.editable_picks || [];
  const cards = slots
    .map((slot) => {
      const pick = Number(slot.pick_number);
      const change = byPick[pick];
      const realId = change ? change.real_player_id : slot.real_player_id;
      const altId = change ? change.alt_player_id : slot.real_player_id;
      const changed = Boolean(change && change.changed !== false && realId !== altId);
      return `
        <article class="rewrite-card ${changed ? "changed" : "unchanged"}">
          <p class="hero-kicker">Pick ${pick} · ${escapeHtml(shortTeam(slot.team_name || teamName(slot.team_id)))}</p>
          <p class="rewrite-state">${changed ? "Changed" : "Unchanged"}</p>
          <div class="rewrite-swap">
            <div><span>Real 2020 Board</span><strong>${escapeHtml(playerName(realId))}</strong></div>
            <div class="rewrite-arrow" aria-hidden="true">→</div>
            <div><span>Your Timeline</span><strong>${escapeHtml(playerName(altId))}</strong></div>
          </div>
        </article>`;
    })
    .join("");
  return `
    <section id="dossier-rewrite" class="dossier-section rewrite-board dossier-anchor">
      <div class="section-head">
        <p class="hero-kicker">Your Rewrite</p>
        <h3>Picks 1–3</h3>
        <p class="muted">Fixed 2020 draft order. Only picks 1–3 can move.</p>
      </div>
      <div class="rewrite-grid">${cards}</div>
      <p class="trust-cue compare-context">Picks 4–14 remain real-history context; this MVP does not cascade the rest of the draft.</p>
    </section>`;
}

/* Kept for deep-detail / tests: spotlights + swing cards still available, but
   Simplify Results v1 no longer puts this dense block in the main story. */
function renderLeagueFalloutSection(report) {
  const lf = report.league_fallout || {};
  return `
    <section id="dossier-fallout" class="dossier-section league-fallout-section dossier-anchor">
      <div class="section-head">
        <p class="hero-kicker">League fallout</p>
        <h3>Who got better, who got worse</h3>
        <p class="muted">Detail view — main story uses Verdict, Timeline, and Teams.</p>
      </div>
      ${renderSpotlights(lf)}
      ${renderKeyMetrics(lf)}
      <div class="swing-grid">${renderTeamSwingCards(report)}</div>
    </section>`;
}

const SEASON_CHAPTER = {
  "2020-21": "Rookie year",
  "2021-22": "Year two",
  "2022-23": "Identity sets",
  "2023-24": "Window pressure",
  "2024-25": "Five-year mark",
};

function seasonBeatProse(season, moves) {
  const chapter = SEASON_CHAPTER[season] || season;
  if (!moves.length) {
    return `${chapter}: the rewrite teams sit near their real path in this estimate.`;
  }
  const lead = moves[0];
  const player = lead.player || "the new pick";
  const factor = lead.factor ? ` (${lead.factor})` : "";
  if (lead.delta > 0) {
    return `${chapter}: ${lead.team} gain with ${player}${factor} — about ${fmtDelta(lead.delta)}W versus reality.`;
  }
  if (lead.delta < 0) {
    return `${chapter}: ${lead.team} pay for the swap${factor} — about ${fmtDelta(lead.delta)}W versus reality.`;
  }
  return `${chapter}: ${lead.team} hold serve while the board reshuffles around them.`;
}

function timelineArcSummary(cards, lf) {
  if (!cards.length) return "";
  const winner = lf.biggest_winner;
  const loser = lf.biggest_loser;
  const parts = [];
  if (winner && winner.short_name) {
    parts.push(
      `${winner.short_name} are the clearest risers` +
        (winner.player_line ? ` (${winner.player_line})` : "")
    );
  }
  if (loser && loser.short_name) {
    parts.push(
      `${loser.short_name} absorb the heaviest cost` +
        (loser.player_line ? ` (${loser.player_line})` : "")
    );
  }
  if (!parts.length) {
    const lead = cards[0];
    parts.push(
      `${shortTeam(lead.team_name || teamName(lead.team_id))} carry the loudest five-year path with ${lead.alt_player_name || "the rewrite pick"}`
    );
  }
  return `Across 2020–21 → 2024–25, ${parts.join(", and ")}. This is a plausible season arc from the win-delta path — not a game-by-game sim.`;
}

function renderFiveYearTimeline(report) {
  const lf = report.league_fallout || {};
  const cards = ((report.standings_delta || {}).impact_cards || []).slice(0, 3);
  if (lf.result_kind === "baseline" || !cards.length) {
    return `
      <section id="dossier-timeline" class="dossier-section timeline-arc dossier-anchor">
        <div class="section-head">
          <p class="hero-kicker">5-year timeline</p>
          <h3>Alternate season arc</h3>
          <p class="muted">A plausible 2020–21 → 2024–25 path once you rewrite the Top 3.</p>
        </div>
      </section>`;
  }

  const beats = FALLOUT_SEASONS.map((season) => {
    const moves = cards
      .map((card) => {
        const step = (card.season_path || []).find((s) => s.season_id === season);
        const delta = step ? Number(step.win_delta || 0) : 0;
        return {
          team: shortTeam(card.team_name || teamName(card.team_id)),
          delta,
          player: card.alt_player_name || "",
          factor: card.primary_factor || "",
          card,
        };
      })
      .filter((row) => row.delta !== 0)
      .sort((a, b) => Math.abs(b.delta) - Math.abs(a.delta));
    const line = moves.length
      ? moves
          .slice(0, 3)
          .map((m) => `${m.team} ${fmtDelta(m.delta)}W`)
          .join(" · ")
      : "Quiet season for the rewrite teams";
    const tone = moves[0]
      ? moves[0].delta > 0
        ? "good"
        : moves[0].delta < 0
          ? "bad"
          : "flat"
      : "flat";
    return {
      season,
      line,
      tone,
      story: seasonBeatProse(season, moves),
    };
  });

  const teamPaths = cards
    .map((card) => {
      const path = (card.season_path || [])
        .map((s) => {
          const d = Number(s.win_delta || 0);
          const cls = d > 0 ? "good" : d < 0 ? "bad" : "flat";
          return `<span class="path-chip ${cls}" title="${escapeHtml(s.season_id)}">${escapeHtml(fmtDelta(d))}</span>`;
        })
        .join("");
      return `
        <article class="timeline-team">
          <header>
            <strong>${escapeHtml(shortTeam(card.team_name || teamName(card.team_id)))}</strong>
            <span>${escapeHtml(card.alt_player_name || "")}</span>
          </header>
          <div class="path-row" aria-label="Season win deltas">${path}</div>
        </article>`;
    })
    .join("");

  const metrics = renderKeyMetrics(lf);
  const arc = timelineArcSummary(cards, lf);

  const sd = report.standings_delta || {};
  return `
    <section id="dossier-timeline" class="dossier-section timeline-arc dossier-anchor">
      <div class="section-head compact">
        <p class="hero-kicker">5-year timeline</p>
        <h3>2020–21 → 2024–25</h3>
      </div>
      <p class="timeline-arc-summary">${escapeHtml(arc)}</p>
      <ol class="timeline-beats">
        ${beats
          .map((beat) => {
            const unverified = seasonBaselineIsUnverified(sd, beat.season);
            const trust = unverified ? "Unverified provisional baseline" : "Source-backed baseline";
            return `
          <li class="timeline-beat ${beat.tone}">
            <span class="beat-season">${escapeHtml(beat.season)}${unverified ? `<em class="beat-trust">unverified</em>` : ""}</span>
            <div class="beat-copy">
              <span class="beat-line">${escapeHtml(beat.line)}</span>
              <p class="beat-story">${escapeHtml(beat.story)}</p>
              <p class="beat-trust-note">${escapeHtml(trust)}</p>
            </div>
          </li>`;
          })
          .join("")}
      </ol>
      <div class="timeline-paths">${teamPaths}</div>
      ${metrics}
    </section>`;
}

function renderWhyItHappened(report) {
  const brainRows = ((report.basketball_brain || {}).explanations) || [];
  const cards = (report.standings_delta || {}).impact_cards || [];
  const byTeam = Object.fromEntries(cards.map((c) => [c.team_id, c]));
  if (!brainRows.length && !cards.length) return "";

  const rows = brainRows.length
    ? brainRows
    : cards.slice(0, 3).map((c) => ({
        team_id: c.team_id,
        fit_summary: c.fit_note || c.story_line || "",
        basketball_reasons: [],
      }));

  const body = rows
    .slice(0, 3)
    .map((brain) => {
      const card = byTeam[brain.team_id] || {};
      const reason = basketballReason(card);
      return `
        <article class="why-card">
          <header>
            <p class="hero-kicker">${card.pick_number != null ? `Pick ${card.pick_number}` : "Franchise"}</p>
            <h4>${escapeHtml(card.team_name || teamName(brain.team_id))}</h4>
          </header>
          ${
            card.alt_player_name && card.real_player_name
              ? `<p class="swing-replace">${escapeHtml(card.alt_player_name)} instead of ${escapeHtml(card.real_player_name)}</p>`
              : ""
          }
          ${reason ? `<p class="factor-pill">Axes · ${escapeHtml(reason)}</p>` : ""}
          ${renderBrainFitBlock(brain)}
          ${renderSkillSwing(card)}
        </article>`;
    })
    .join("");

  return `
    <section id="dossier-why" class="dossier-section why-section dossier-anchor">
      <details class="dossier-fold">
        <summary>
          <span class="hero-kicker">Why it happened</span>
          <strong>Fit, archetype, runway</strong>
          <span class="fold-hint">Optional depth</span>
        </summary>
        <div class="why-grid">${body}</div>
      </details>
    </section>`;
}

function renderSpotlights(lf) {
  if (lf.result_kind === "baseline") {
    return `
      <div class="spotlight-grid">
        <article class="spotlight empty full">
          <p class="spot-kicker">Nothing moved</p>
          <h4>Reality holds</h4>
          <p>Change a pick above to see who gains, who pays, and whose identity flips.</p>
        </article>
      </div>`;
  }

  /* Always render three slots. An empty slot says why it is empty instead of
     leaving a hole where a reader expects a result. */
  const changed = spotlightChangedCount(lf);
  const cards = [
    spotlightCard("Biggest winner", lf.biggest_winner, "good") ||
      emptySpotlight("Biggest winner", "Nobody gains", "No franchise in this rewrite comes out ahead in the win column."),
    spotlightCard("Biggest loser", lf.biggest_loser, "bad") ||
      emptySpotlight("Biggest loser", "Nobody pays", "Only the franchises in the rewrite can lose wins, and none of them finish behind."),
    spotlightCard("Most changed identity", lf.most_changed_identity, "flat") ||
      emptySpotlight(
        "Most changed identity",
        changed <= 1 ? "Only one franchise moves" : "Already spotlighted",
        changed <= 1
          ? "This rewrite touches a single team, and it is the card on the left."
          : "Every franchise that changed direction is already shown above."
      ),
  ];
  return `<div class="spotlight-grid">${cards.join("")}</div>`;
}

function spotlightChangedCount(lf) {
  const metric = (lf.key_metrics || []).find((m) => m.label === "Franchises changed");
  return metric ? Number(metric.value) || 0 : 0;
}

function emptySpotlight(kicker, title, body) {
  return `
    <article class="spotlight empty">
      <p class="spot-kicker">${escapeHtml(kicker)}</p>
      <div class="spot-head"><h4>${escapeHtml(title)}</h4></div>
      <p class="spot-why">${escapeHtml(body)}</p>
    </article>`;
}

function spotlightCard(kicker, spot, tone) {
  if (!spot) return "";
  const delta = Number(spot.peak_win_delta || 0);
  const deltaText = `${delta > 0 ? "+" : ""}${delta}`;
  const seedBit =
    spot.final_actual_seed != null && spot.final_seed != null
      ? `${spot.final_actual_seed} → ${spot.final_seed}`
      : "—";
  const bandBit = spot.band_changed
    ? `<span class="band-chip ${spot.band_to}">${escapeHtml(bandName(spot.band_from))} → ${escapeHtml(bandName(spot.band_to))}</span>`
    : "";
  return `
    <article class="spotlight ${tone}">
      <p class="spot-kicker">${escapeHtml(kicker)}</p>
      <div class="spot-head">
        <h4>${escapeHtml(spot.short_name || spot.team_name || "")}</h4>
        <span class="spot-delta ${tone}">${escapeHtml(deltaText)} W</span>
      </div>
      <p class="spot-swap">${escapeHtml(spot.player_line || "")}</p>
      <p class="spot-headline">${escapeHtml(spot.headline || "")}</p>
      <p class="spot-why">${escapeHtml(spot.why || "")}</p>
      <div class="spot-foot">
        <span>2024-25 seed <strong>${escapeHtml(seedBit)}</strong></span>
        ${bandBit}
        <span class="source-pill assumption">${escapeHtml(spot.confidence || "Low")} · Fallout estimate</span>
      </div>
    </article>`;
}

function renderKeyMetrics(lf) {
  const metrics = lf.key_metrics || [];
  if (!metrics.length) return "";
  return `
    <div class="metric-strip">
      ${metrics
        .map(
          (m) => `
        <div class="metric-cell">
          <span class="metric-label">${escapeHtml(m.label)}</span>
          <strong class="metric-value">${escapeHtml(m.value)}</strong>
          <span class="metric-note">${escapeHtml(m.note || "")}</span>
        </div>`
        )
        .join("")}
    </div>`;
}

/* ------------------------------------------------------ conference fallout */

function renderConferenceFallout(report, seasonId) {
  const sd = report.standings_delta || {};
  const lf = report.league_fallout || {};
  const season = seasonId || DEFAULT_SEASON;
  const seasons = (sd.seasons && sd.seasons.length ? sd.seasons : FALLOUT_SEASONS).filter(
    (s) => FALLOUT_SEASONS.includes(s)
  );

  const strip = seasons
    .map((s) => {
      const unverified = seasonBaselineIsUnverified(sd, s);
      const trust = unverified ? " · unverified" : "";
      return `<button type="button" class="season-chip ${s === season ? "active" : ""} ${unverified ? "season-unverified" : ""}" data-season="${escapeHtml(s)}" title="${escapeHtml(seasonBaselineLabel(sd, s))}">${escapeHtml(s)}${trust}</button>`;
    })
    .join('<span class="season-sep">|</span>');

  const tables = conferenceTablesForSeason(sd, season);
  if (!tables) {
    return `
      <article class="fallout-board">
        <div class="season-strip">${strip}</div>
        <p class="hint">Standings unavailable for ${escapeHtml(season)}.</p>
      </article>`;
  }

  const isFinal = season === DEFAULT_SEASON;
  const confBlocks = ["east", "west"]
    .map((conf) =>
      renderConferenceColumn(
        conf,
        tables[conf] || [],
        season,
        isFinal ? (lf.conference_fallout || {})[conf] : null
      )
    )
    .join("");

  const seasonTrust = seasonBaselineLabel(sd, season);
  const seasonUnverified = seasonBaselineIsUnverified(sd, season);
  const balance =
    isFinal && (lf.conference_fallout || {}).balance_note
      ? lf.conference_fallout.balance_note
      : sd.material_standings_shift
        ? "Only teams in the rewrite get win deltas. Everyone else keeps their baseline record and may still shift a seat."
        : "Baseline board — conference shape stays on the loaded baseline.";
  const trustNote = seasonUnverified
    ? `${seasonTrust}: ${season} W-L/seeds are not cited historical facts.`
    : `${seasonTrust}: ${season} is the reviewed final-horizon table.`;

  return `
    <article id="dossier-conference" class="fallout-board dossier-section dossier-anchor">
      <div class="fallout-head">
        <div>
          <p class="hero-kicker">Conference board · detail</p>
          <h3>${escapeHtml(season)} · playoff-race bands</h3>
          <p class="muted">${escapeHtml(balance)}</p>
          <p class="muted tiny"><span class="source-pill ${seasonUnverified ? "assumption" : "verified"}">${escapeHtml(seasonTrust)}</span> ${escapeHtml(trustNote)}</p>
        </div>
        <div class="band-legend">
          <span><i class="band-dot home"></i>Home court</span>
          <span><i class="band-dot playoff"></i>Playoff</span>
          <span><i class="band-dot playin"></i>Play-in</span>
          <span><i class="band-dot lottery"></i>Lottery</span>
        </div>
      </div>
      <div class="move-legend">
        <span><strong>●</strong> Direct Top 3 impact</span>
        <span><strong>◇</strong> Reshuffle mover</span>
        <span><strong>✕</strong> Crossed a band</span>
      </div>
      <div class="season-strip" role="tablist" aria-label="Standings season">
        ${strip}
        <span class="strip-spacer"></span>
        <button type="button" class="season-chip toggle" id="expandTablesBtn">
          ${expandedConferences ? "Show key rows" : "Show all 15"}
        </button>
      </div>
      <div class="conference-grid">${confBlocks}</div>
      <p class="muted tiny">Baseline vs modeled adjustment where seats moved. Full method notes live in Trust.</p>
    </article>`;
}

function conferenceTablesForSeason(sd, season) {
  const projected = sd.projected_adjusted_standings;
  if (projected && projected[season]) return projected[season];
  if (season === DEFAULT_SEASON && sd.final_horizon_standings) {
    return {
      east: sd.final_horizon_standings.east || [],
      west: sd.final_horizon_standings.west || [],
    };
  }
  return null;
}

function renderConferenceColumn(conf, rows, season, fallout) {
  if (!rows.length) {
    return `<div class="conference-card"><h4>${conf.toUpperCase()}</h4><p class="hint">No rows.</p></div>`;
  }

  const summary = fallout
    ? `<p class="conf-summary">${escapeHtml(fallout.summary || "")}</p>`
    : "";
  const lines =
    fallout && (fallout.band_changes || []).length
      ? `<ul class="conf-lines">${fallout.band_changes
          .map((l) => `<li>${escapeHtml(l)}</li>`)
          .join("")}</ul>`
      : "";

  const visible = expandedConferences ? rows.map((r) => ({ row: r })) : condenseRows(rows);
  const body = [];
  let lastBand = null;
  for (const item of visible) {
    if (item.gap) {
      body.push(
        `<tr class="gap-row"><td colspan="4">${item.gap} unchanged</td></tr>`
      );
      continue;
    }
    const row = item.row;
    const band = row.band || bandForSeed(row.seed);
    if (band !== lastBand) {
      body.push(
        `<tr class="band-row ${band}"><td colspan="4"><span>${escapeHtml(BAND_LABELS[band] || band)}</span></td></tr>`
      );
      lastBand = band;
    }
    body.push(renderStandingsRow(row, band));
  }

  return `
    <div class="conference-card">
      <h4>${conf.toUpperCase()} · ${escapeHtml(season)}</h4>
      ${summary}
      <table class="standings-table fallout-table">
        <thead><tr><th>#</th><th>Team</th><th>W-L</th><th>Move</th></tr></thead>
        <tbody>${body.join("")}</tbody>
      </table>
      ${lines}
    </div>`;
}

/* Keep the rows that carry information: anything that moved, plus the row at
   the top of each band so the shape of the conference stays readable. */
function condenseRows(rows) {
  const anchors = new Set([1, 5, 7, 11]);
  const keep = new Set();
  rows.forEach((row, index) => {
    const moved = row.note_kind && row.note_kind !== "none";
    if (moved || anchors.has(Number(row.seed))) {
      keep.add(index);
      if (moved) {
        if (index > 0) keep.add(index - 1);
        if (index < rows.length - 1) keep.add(index + 1);
      }
    }
  });

  const out = [];
  let skipped = 0;
  rows.forEach((row, index) => {
    if (keep.has(index)) {
      if (skipped) {
        out.push({ gap: skipped });
        skipped = 0;
      }
      out.push({ row });
    } else {
      skipped += 1;
    }
  });
  if (skipped) out.push({ gap: skipped });
  return out;
}

function renderStandingsRow(row, band) {
  const kind = row.note_kind || "none";
  const cls = [
    `band-${band}`,
    kind === "direct" ? "direct-row" : "",
    kind === "relative" ? "relative-row" : "",
    row.band_changed ? "band-cross" : "",
  ]
    .filter(Boolean)
    .join(" ");

  const record = formatRecord(row);
  const mark = kind === "direct" ? "● " : kind === "relative" ? "◇ " : "";
  const cross = row.band_changed ? " ✕" : "";
  const note = row.row_note || (row.win_delta ? `${fmtDelta(row.win_delta)}W` : "");

  return `<tr class="${cls}">
    <td>${row.seed}</td>
    <td>${mark}${escapeHtml(shortTeam(row.team_name || row.team_id))}${cross}</td>
    <td>${escapeHtml(record)}</td>
    <td class="move-cell ${kind}">${escapeHtml(note)}</td>
  </tr>`;
}

function formatRecord(row) {
  if (row.wins == null || row.losses == null) return "—";
  const adjusted = `${row.wins}-${row.losses}`;
  const actualWins = row.actual_wins;
  const winDelta = Number(row.win_delta || 0);
  if (actualWins != null && winDelta !== 0 && Number(actualWins) !== Number(row.wins)) {
    const games = Number(row.wins) + Number(row.losses);
    const actualLosses =
      row.actual_losses != null ? row.actual_losses : games - Number(actualWins);
    return `${actualWins}-${actualLosses} → ${adjusted}`;
  }
  return adjusted;
}

function bindFalloutControls() {
  const root = $("falloutBoardRoot");
  if (!root) return;
  root.querySelectorAll(".season-chip[data-season]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const season = btn.getAttribute("data-season");
      if (!season || !activeReport) return;
      falloutSeason = season;
      redrawFallout();
    });
  });
  const toggle = $("expandTablesBtn");
  if (toggle) {
    toggle.addEventListener("click", () => {
      expandedConferences = !expandedConferences;
      redrawFallout();
    });
  }
}

function redrawFallout() {
  const root = $("falloutBoardRoot");
  if (!root || !activeReport) return;
  root.innerHTML = renderConferenceFallout(activeReport, falloutSeason);
  bindFalloutControls();
}

/* ------------------------------------------------------------ ripple / displacement */

function renderRippleEffects(report) {
  const lf = report.league_fallout || {};
  const block = lf.value_removed_elsewhere || report.displacement || {};
  const entries = block.entries || [];
  if (!entries.length) {
    if (lf.result_kind === "baseline") return "";
    return `
      <section id="dossier-ripple" class="dossier-section displacement-card quiet dossier-anchor">
        <div class="section-head">
          <p class="hero-kicker">Ripple effects</p>
          <h3>Value removed elsewhere</h3>
        </div>
        <p>${escapeHtml(block.summary || "Nobody was pulled out of a real-world path.")}</p>
        <p class="muted tiny">No outside destination lost a later pick in this fallout estimate.</p>
      </section>`;
  }
  return `
    <section id="dossier-ripple" class="dossier-section displacement-card dossier-anchor">
      <div class="displacement-head">
        <div class="section-head">
          <p class="hero-kicker">Ripple effects · detail</p>
          <h3>Value pulled from reality</h3>
          <p class="displacement-summary">${escapeHtml(block.summary || "")}</p>
        </div>
      </div>
      <div class="displacement-grid">
        ${entries.map(displacementEntry).join("")}
      </div>
    </section>`;
}

function displacementEntry(entry) {
  const tier = entry.lost_value_tier || entry.value_lost_tier || "low";
  const effectKind =
    entry.effect_kind ||
    (entry.direct_or_downstream === "downstream"
      ? "Downstream displacement — value pulled from a later real-world destination"
      : "Direct displacement — value pulled from the original drafting team");
  const lostTeam =
    entry.real_world_team_name ||
    entry.eventual_team_name ||
    entry.original_team_name ||
    "a real-world destination";
  const headline =
    entry.path_removed_summary || entry.headline || "Real-world path removed";
  const tags = (entry.basketball_value_tags || []).slice(0, 4);
  const tagRow = tags.length
    ? `<p class="entry-tags">${tags
        .map((tag) => `<span class="value-tag">${escapeHtml(tag)}</span>`)
        .join("")}</p>`
    : "";
  const roleBit = entry.real_world_role
    ? `<p class="entry-role"><span>Real-world role</span> ${escapeHtml(entry.real_world_role)}</p>`
    : "";
  const valueType = entry.value_type
    ? `<span class="value-type-pill">${escapeHtml(entry.value_type)}</span>`
    : "";
  const why = entry.why_it_mattered || entry.confidence_note || "—";
  const confNote = entry.confidence_note || "";
  const whyDup =
    confNote &&
    why &&
    confNote.trim().toLowerCase() === String(why).trim().toLowerCase();
  return `
    <article class="displacement-entry tier-${escapeHtml(tier)}">
      <div class="entry-top">
        <p class="entry-effect">${escapeHtml(effectKind)}</p>
        ${valueType}
      </div>
      <p class="entry-headline">${escapeHtml(headline)}</p>
      <p class="entry-meta">
        <span>${escapeHtml(entry.player_name || "Player")}</span>
        <span aria-hidden="true">·</span>
        <span>Removed from ${escapeHtml(lostTeam)}</span>
        <span aria-hidden="true">·</span>
        <span>${escapeHtml(String(tier).toUpperCase())} value lost</span>
      </p>
      ${roleBit}
      <p class="entry-lost"><span>Value removed</span> ${escapeHtml(entry.value_lost_summary || "—")}</p>
      <p class="entry-why"><span>Why it mattered</span> ${escapeHtml(why)}</p>
      <p class="entry-path"><span>Real-world path no longer exists here</span> ${escapeHtml(entry.real_world_path || "—")}</p>
      ${tagRow}
      <div class="entry-confidence">
        ${whyDup || !confNote ? "" : `<span>${escapeHtml(confNote)}</span>`}
        <span class="source-pill assumption">${escapeHtml(entry.confidence || "Low")} · Fallout estimate</span>
      </div>
    </article>`;
}

/* ------------------------------------------------------------ team dossiers */

function renderTeamDossiers(report) {
  const blurbs = report.franchise_impact || [];
  const cards = (report.standings_delta || {}).impact_cards || [];
  if (!blurbs.length && !cards.length) return "";

  const byTeam = Object.fromEntries(cards.map((c) => [c.team_id, c]));
  const teams = blurbs.length
    ? blurbs
    : cards.slice(0, 3).map((c) => ({
        team_id: c.team_id,
        summary: c.story_line || c.headline || "",
        confidence: c.confidence || "Low",
        caveats: [c.uncertainty_note].filter(Boolean),
      }));

  const body = teams
    .slice(0, 3)
    .map((blurb) => {
      const card = byTeam[blurb.team_id] || {};
      const delta = Number(card.peak_win_delta || 0);
      const cls = delta > 0 ? "delta-good" : delta < 0 ? "delta-bad" : "delta-flat";
      const swap =
        card.alt_player_name && card.real_player_name
          ? `${card.alt_player_name} instead of ${card.real_player_name}`
          : "";
      const why = basketballReason(card) || card.primary_factor || "";
      const fallout =
        card.final_row_note ||
        (card.final_seed != null && card.final_actual_seed != null
          ? `2024-25 seed ${card.final_actual_seed} → ${card.final_seed}`
          : "2025 seat holds in this estimate");
      return `
        <article class="dossier-card">
          <header>
            <div>
              <p class="hero-kicker">${card.pick_number != null ? `Pick ${card.pick_number}` : "Franchise"}</p>
              <h4>${escapeHtml(card.team_name || teamName(blurb.team_id))}</h4>
            </div>
            <span class="trust-pill">${escapeHtml(fmtDelta(delta))} peak</span>
          </header>
          ${swap ? `<p class="swing-replace">${escapeHtml(swap)}</p>` : ""}
          ${why ? `<p class="factor-pill">${escapeHtml(why)}</p>` : ""}
          <p class="dossier-summary">${escapeHtml(blurb.summary || card.story_line || "")}</p>
          <div class="metric-row">
            <span>2025 seat <strong>${escapeHtml(fallout)}</strong></span>
            <span>Five-year ΔW <strong class="${cls}">${escapeHtml(fmtDelta(Number(card.total_win_delta != null ? card.total_win_delta : delta)))}</strong></span>
          </div>
          ${(() => {
            const note = cardCaveat(blurb, card);
            return note ? `<p class="trust-cue">${escapeHtml(note)}</p>` : "";
          })()}
        </article>`;
    })
    .join("");

  return `
    <section id="dossier-teams" class="dossier-section dossier-anchor">
      <div class="section-head compact">
        <p class="hero-kicker">Team fallout</p>
        <h3>Most affected franchises</h3>
      </div>
      <div class="dossier-grid">${body}</div>
    </section>`;
}

function basketballReason(card) {
  if (!card || !Object.keys(card).length) return "";
  const all = card.skill_swing_all || {};
  const ranked = Object.keys(AXIS_BASKETBALL)
    .map((axis) => ({ axis, delta: Number(all[axis] || 0) }))
    .filter((row) => row.delta !== 0)
    .sort((a, b) => Math.abs(b.delta) - Math.abs(a.delta));
  const bits = ranked.slice(0, 2).map((row) => {
    const label = AXIS_BASKETBALL[row.axis] || row.axis;
    return `${label} ${fmtDelta(row.delta)}`;
  });
  if (card.primary_factor) bits.unshift(card.primary_factor);
  if (card.fit_note && bits.length < 3) {
    /* keep fit note for dossier prose elsewhere; reason line stays short */
  }
  return bits.slice(0, 3).join(" · ");
}

/* ------------------------------------------------------------ trust + detail */

function renderTrustAndDetail(report) {
  const sd = report.standings_delta || {};
  const appendixList = (items) =>
    `<ul>${(items || []).map((x) => `<li>${escapeHtml(x)}</li>`).join("")}</ul>`;

  return `
    <section id="dossier-trust" class="dossier-section trust-section dossier-anchor">
      <div class="section-head">
        <p class="hero-kicker">Trust / method</p>
        <h3>How to read this timeline</h3>
        <p class="muted">Quiet by design — the story above; the caveats here.</p>
      </div>
      <div class="trust-strip">
        <span class="source-pill verified">Source-backed fact</span>
        <span class="source-pill verified">Reviewed static input</span>
        <span class="source-pill assumption">Internal model assumption</span>
        <span class="source-pill assumption">Fallout estimate</span>
      </div>
      <p class="trust-cue">
        Report confidence: <strong>${escapeHtml(report.confidence || "Medium")}</strong>
        · Modeled fallout confidence is separate from historical-dependency strength above.
        Directional heuristic overlay on the Top 3 drafting teams — a plausible simulated timeline, not a full-league simulator.
        Pick/team identities are source-backed facts; fit scores, win deltas, and displacement judgments are internal model assumptions inside a fallout estimate within this model.
      </p>
      <div class="report-disclosure">
        <details>
          <summary>Full standings movement, all five seasons</summary>
          ${renderStandingsDetails(sd)}
        </details>
        <details>
          <summary>Methodology and source notes</summary>
          <h4>How the model works</h4>
          ${renderMethodology(report.methodology)}
          <h4>Facts vs assumptions</h4>
          ${renderSourceStatus(report.source_status || bootstrap.source_status)}
          ${renderKnowledgeStatus(report.knowledge_status)}
        </details>
        <details>
          <summary>Appendix</summary>
          <h4>Confidence</h4>
          <p><strong>${escapeHtml(report.confidence)}</strong></p>
          ${appendixList(report.confidence_rationale)}
          <h4>Facts</h4>
          ${appendixList(report.appendix.facts)}
          <h4>Model notes</h4>
          ${appendixList(report.appendix.assumptions)}
          <h4>Uncertainty</h4>
          ${appendixList(report.appendix.speculation)}
        </details>
      </div>
    </section>`;
}

function renderTeamSwingCards(report) {
  const cards = (report.standings_delta || {}).impact_cards || [];
  const changes = (report.what_changed && report.what_changed.changes) || [];
  const brainMap = brainByTeam(report);
  if (!changes.length) return "";
  return changes
    .map((change) => {
      const card = cards.find((c) => c.team_id === change.team_id) || {};
      const brain = brainMap[change.team_id] || card.basketball_brain || {};
      const delta = Number(card.peak_win_delta || 0);
      const total = Number(card.total_win_delta != null ? card.total_win_delta : delta);
      const cls = delta > 0 ? "delta-good" : delta < 0 ? "delta-bad" : "delta-flat";
      const reason = basketballReason(card);
      return `
      <article class="swing-card">
        <header>
          <div>
            <p class="hero-kicker">Pick ${change.pick_number}</p>
            <h4>${escapeHtml(shortTeam(teamName(change.team_id)))}</h4>
          </div>
          <span class="${cls} swing-delta">${escapeHtml(fmtDelta(delta))} peak</span>
        </header>
        <p class="swing-replace"><strong>${escapeHtml(playerName(change.alt_player_id))}</strong> replaces ${escapeHtml(playerName(change.real_player_id))}</p>
        <p class="factor-pill">Basketball reason · ${escapeHtml(reason || card.primary_factor || "franchise identity")}</p>
        ${renderBrainFitBlock(brain, { compact: true })}
        <p class="swing-story">${escapeHtml(card.story_line || card.fit_note || "")}</p>
        <div class="metric-row">
          <span>Peak ΔW <strong class="${cls}">${escapeHtml(fmtDelta(delta))}</strong></span>
          <span>Five-year ΔW <strong>${escapeHtml(fmtDelta(total))}</strong></span>
          <span>2024-25 <strong>${escapeHtml(card.final_row_note || "seed holds")}</strong></span>
        </div>
        ${renderSkillSwing(card)}
      </article>`;
    })
    .join("");
}

function renderSkillSwing(card) {
  const all = card.skill_swing_all;
  if (!all) return "";
  const order = ["creation", "shooting", "defense", "identity"];
  return `<div class="skill-swing">${order
    .map((axis) => {
      const v = Number(all[axis] || 0);
      const tone = v > 0 ? "good" : v < 0 ? "bad" : "flat";
      return `<span class="skill-cell ${tone}"><em>${axis}</em><strong>${fmtDelta(v)}</strong></span>`;
    })
    .join("")}</div>`;
}

function renderStandingsDetails(sd) {
  if (!sd || !Object.keys(sd).length) return `<p class="hint">No standings overlay.</p>`;
  if (!sd.material_standings_shift) {
    return `
      <p class="hint">${escapeHtml((sd.playoff_seed_notes || [])[0] || "No standings shift.")}</p>
      <details class="estimate-details">
        <summary>How this estimate works</summary>
        ${listHtml(sd.how_this_estimate_works)}
      </details>`;
  }
  const expanded = seasonsWithAffectedMovement(sd)
    .map((season) => renderSeasonCompare(sd, season))
    .join("");
  return `
    <p class="hint">${escapeHtml(sd.unaffected_teams_note || "")}</p>
    ${renderThresholds(sd)}
    <details class="estimate-details">
      <summary>How this estimate works</summary>
      ${listHtml(sd.how_this_estimate_works)}
    </details>
    <details class="estimate-details">
      <summary>Baseline vs modeled adjustment, season by season</summary>
      ${expanded || "<p class='hint'>No seed movement large enough to highlight.</p>"}
    </details>
    <details class="estimate-details">
      <summary>Uncertainty notes</summary>
      ${listHtml(sd.uncertainty_notes)}
    </details>`;
}

function renderThresholds(sd) {
  const t = (sd.thresholds || {})[DEFAULT_SEASON];
  if (!t) return "";
  const cell = (conf) => {
    const row = t[conf] || {};
    return `<tr><td>${conf.toUpperCase()}</td><td>${row.home_court_line ?? "—"}</td><td>${row.playoff_line ?? "—"}</td><td>${row.play_in_line ?? "—"}</td></tr>`;
  };
  return `
    <table class="source-table">
      <thead><tr><th>2024-25 lines</th><th>Home court (4)</th><th>Playoff (6)</th><th>Play-in (10)</th></tr></thead>
      <tbody>${cell("east")}${cell("west")}</tbody>
    </table>`;
}

function seasonsWithAffectedMovement(sd) {
  const projected = sd.projected_adjusted_standings || {};
  const seasons = sd.seasons || Object.keys(projected);
  return seasons.filter((season) => {
    const tables = projected[season] || {};
    return ["east", "west"].some((conf) => (tables[conf] || []).some((r) => r.affected));
  });
}

function renderSeasonCompare(sd, season) {
  const tables = (sd.projected_adjusted_standings || {})[season] || {};
  const confBlocks = ["east", "west"]
    .map((conf) => {
      const rows = tables[conf] || [];
      if (!rows.length || !rows.some((r) => r.affected)) return "";
      const actualOrder = [...rows].sort(
        (a, b) => (a.actual_seed || 0) - (b.actual_seed || 0)
      );
      const line = (r, seed, wins, extra) =>
        `<tr class="${r.affected ? "affected-row" : ""}"><td>${seed}</td><td>${r.affected ? "● " : ""}${escapeHtml(r.team_name)}${escapeHtml(extra || "")}</td><td>${wins ?? "—"}</td></tr>`;
      const actualBody = actualOrder
        .map((r) => line(r, r.actual_seed, r.actual_wins))
        .join("");
      const adjustedBody = rows
        .map((r) =>
          line(
            r,
            r.seed,
            `${r.wins}${r.win_delta ? ` (${fmtDelta(r.win_delta)})` : ""}`,
            r.affected && r.actual_seed !== r.seed ? ` · was ${r.actual_seed}` : ""
          )
        )
        .join("");
      return `
        <div class="standings-table-wrap">
          <h4>${season} · ${conf.toUpperCase()} · ${escapeHtml(seasonBaselineLabel(sd, season))}</h4>
          <div class="standings-pair">
            <div>
              <h5>Baseline</h5>
              <table class="standings-table"><thead><tr><th>#</th><th>Team</th><th>W</th></tr></thead><tbody>${actualBody}</tbody></table>
            </div>
            <div>
              <h5>Adjusted</h5>
              <table class="standings-table"><thead><tr><th>#</th><th>Team</th><th>W</th></tr></thead><tbody>${adjustedBody}</tbody></table>
            </div>
          </div>
        </div>`;
    })
    .join("");
  return confBlocks ? `<div class="season-compare">${confBlocks}</div>` : "";
}

function renderMethodology(items) {
  const rows = items || [];
  if (!rows.length) return `<p class="hint">Methodology notes unavailable.</p>`;
  return `<div class="method-grid">${rows
    .map(
      (row) =>
        `<article class="method-card"><span class="layer">${escapeHtml(row.label)}</span><p>${escapeHtml(row.body)}</p></article>`
    )
    .join("")}</div>`;
}

function sourceStatusLabel(row) {
  const kind = row.input_kind || "";
  if (kind === "unverified_provisional_baseline") return "unverified provisional baseline";
  if (kind === "source_backed_fact" || row.verified) return "source-backed fact";
  if (kind === "mixed_fact_and_assumption") return "mixed / reviewed static input";
  return "internal model assumption";
}

function renderSourceStatus(status) {
  if (!status) return `<p class="hint">Source-status notes unavailable.</p>`;
  const body = (status.datasets || [])
    .map((row) => {
      const state = sourceStatusLabel(row);
      const cls = row.verified ? "verified" : "assumption";
      return `<tr><td>${escapeHtml(shortPath(row.path || "data"))}</td><td><span class="source-pill ${cls}">${escapeHtml(state)}</span></td><td>${escapeHtml(row.note || "")}</td></tr>`;
    })
    .join("");
  return `<p class="hint">${escapeHtml(status.model_disclaimer || "The alternate timeline cannot be source-verified.")} Sources accessed ${escapeHtml(status.accessed_date || "unknown")}.</p>
    <table class="source-table"><thead><tr><th>Data</th><th>Status</th><th>Note</th></tr></thead><tbody>${body}</tbody></table>`;
}

function renderKnowledgeStatus(ks) {
  if (!ks) return "";
  const cells = [
    ["Player impact rows", ks.player_impact_rows],
    ["Displacement notes", ks.displacement_rows],
    ["Team fit rows", ks.team_fit_rows],
    ["Franchise timelines", ks.team_timeline_rows],
    ["Threshold seasons", ks.threshold_seasons],
  ];
  return `
    <h4>Static knowledge layer</h4>
    <p class="hint">Hand-authored internal model assumptions loaded from local JSON. Impact scores, fit tags, identity shifts, and displacement judgments remain verified=false.</p>
    <div class="metric-strip small">
      ${cells
        .map(
          ([label, value]) =>
            `<div class="metric-cell"><span class="metric-label">${escapeHtml(label)}</span><strong class="metric-value">${escapeHtml(String(value ?? 0))}</strong></div>`
        )
        .join("")}
    </div>`;
}

/* ------------------------------------------------------------------ helpers */

function listHtml(items) {
  return `<ul>${(items || []).map((x) => `<li>${escapeHtml(x)}</li>`).join("")}</ul>`;
}

function bandForSeed(seed) {
  const n = Number(seed || 0);
  if (n <= 4) return "home";
  if (n <= 6) return "playoff";
  if (n <= 10) return "playin";
  return "lottery";
}

function bandName(key) {
  return ({ home: "Home court", playoff: "Playoff", playin: "Play-in", lottery: "Lottery" })[key] || key || "";
}

function fmtDelta(v) {
  const n = Number(v || 0);
  return `${n > 0 ? "+" : ""}${n}`;
}

function shortTeam(name) {
  const parts = String(name || "").split(" ");
  return parts.length > 1 ? parts[parts.length - 1] : String(name || "");
}

function shortPath(path) {
  return String(path).replace(/^data\//, "");
}

function playerName(id) {
  const p = (bootstrap.curated_board || []).find((x) => x.player_id === id);
  if (p) return p.name;
  for (const row of bootstrap.editable_picks || []) {
    if (row.real_player_id === id) return row.real_player_name;
  }
  for (const row of bootstrap.readonly_picks || []) {
    if (row.player_id === id) return row.player_name;
  }
  return id;
}

function teamName(id) {
  for (const row of [
    ...(bootstrap.editable_picks || []),
    ...(bootstrap.readonly_picks || []),
  ]) {
    if (row.team_id === id) return row.team_name;
  }
  return id;
}

function escapeHtml(value) {
  return String(value == null ? "" : value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

init();
