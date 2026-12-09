const $ = (id) => document.getElementById(id);
const statuses = { running: "Running", finished: "Finished", timeout: "Timeout", error: "Error" };
const tabNames = { execution: "Execution", results: "Results", diff: "Diff" };
const phases = {
  environment_setup: "Environment setup", agent_setup: "Agent setup",
  agent_execution: "Agent execution", verifier: "Verifier",
};
const sections = { overview: "Overview", environment: "Environment", verification: "Verification", instruction: "Instruction" };
const route = location.pathname.replace(/\/$/, "") || "/";
const state = { page: 1, q: "", status: "", agent: "", selected: null, tab: "execution", collapsed: new Map() };
const inflight = new Map();
const panelRefresh = new WeakMap();
const LIVE_INTERVAL_MS = 1000;

function el(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function button(text, action, className) {
  const node = el("button", text, className);
  node.type = "button";
  node.addEventListener("click", action);
  return node;
}

function link(text, href, className) {
  const node = el("a", text, className);
  node.href = href;
  return node;
}

function append(parent, ...children) {
  parent.append(...children);
  return parent;
}

function markCurrent(node, current) {
  if (current) node.setAttribute("aria-current", "page");
  return node;
}

function badge(status) {
  return el("span", statuses[status] || status || "—", `badge ${statuses[status] ? status : ""}`);
}

function number(value, digits = 3) {
  return Number.isFinite(value) ? value.toLocaleString("en-US", { maximumFractionDigits: digits }) : "—";
}

function duration(seconds) {
  if (!Number.isFinite(seconds) || seconds < 0) return "—";
  if (seconds < 60) return `${seconds.toFixed(1)}s`;
  const minutes = Math.floor(seconds / 60);
  const remainder = Math.floor(seconds % 60);
  return remainder ? `${minutes}m ${remainder}s` : `${minutes}m`;
}

function elapsed(start, end) {
  return duration((Date.parse(end) - Date.parse(start)) / 1000);
}

function date(value) {
  return Number.isFinite(Date.parse(value)) ? new Date(value).toLocaleString("en-US", { hour12: false }) : "—";
}

function metric(rewards = {}) {
  const entries = Object.entries(rewards);
  if (entries.length === 1) return number(entries[0][1]);
  return entries.map(([key, value]) => `${key} ${number(value)}`).join(" · ") || "—";
}

function multiplier(value) {
  return Number.isFinite(value) ? `${value.toFixed(2)}×` : "—";
}

function setNotice(text = "") {
  $("notice").textContent = text;
}

async function request(key, url) {
  inflight.get(key)?.abort();
  const controller = new AbortController();
  inflight.set(key, controller);
  try {
    const signal = AbortSignal.any([controller.signal, AbortSignal.timeout(7000)]);
    const response = await fetch(url, { signal });
    if (!response.ok) throw new Error(response.status === 404 ? "Record not found." : `Request failed (HTTP ${response.status}).`);
    return await response.json();
  } catch (error) {
    if (error.name !== "AbortError") throw error;
    return null;
  } finally {
    if (inflight.get(key) === controller) inflight.delete(key);
  }
}

function showError(error) {
  setNotice(error.message);
}

function query(params) {
  return new URLSearchParams(Object.entries(params).filter(([, value]) => value !== "" && value !== undefined)).toString();
}

function debounce(action) {
  let timer;
  return () => { clearTimeout(timer); timer = setTimeout(action, 160); };
}

function groupBy(rows, key) {
  const groups = new Map();
  for (const row of rows) {
    const name = key(row);
    if (!groups.has(name)) groups.set(name, []);
    groups.get(name).push(row);
  }
  return groups;
}

function panel(title, ...children) {
  const box = el("section", undefined, "panel");
  if (title) box.append(el("h2", title, "panel-title"));
  return append(box, ...children);
}

function pageHeading(title, subtitle) {
  return append(el("div", undefined, "page-heading"), el("h1", title), el("p", subtitle, "muted"));
}

function card(label, value, note) {
  const item = append(el("article", undefined, "stat"), el("p", label), el("strong", value));
  if (note) item.append(el("p", note, "stat-note"));
  return item;
}

function table(headers, rows, numeric = []) {
  const node = el("table");
  const header = node.createTHead().insertRow();
  for (const [i, label] of headers.entries()) {
    const cell = el("th", label, numeric.includes(i) ? "number" : undefined);
    cell.scope = "col";
    header.append(cell);
  }
  const body = node.createTBody();
  for (const values of rows) {
    const row = body.insertRow();
    for (const [i, value] of values.entries()) {
      const cell = row.insertCell();
      if (numeric.includes(i)) cell.className = "number";
      if (value instanceof Node) cell.append(value);
      else cell.textContent = value ?? "—";
    }
  }
  return append(el("div", undefined, "table-wrap"), node);
}

function empty(text) {
  return el("p", text, "empty muted");
}

function selectBox(label, options, onChange) {
  const select = el("select");
  select.setAttribute("aria-label", label);
  fillSelect(select, options);
  select.addEventListener("change", () => onChange(select.value));
  return select;
}

function fillSelect(select, options, value = "") {
  select.replaceChildren(...options.map(([option, label]) => {
    const item = el("option", label);
    item.value = option;
    return item;
  }));
  select.value = value;
}

function searchBox(label, hint, onInput) {
  const input = el("input");
  input.type = "search";
  input.placeholder = hint;
  input.setAttribute("aria-label", label);
  input.addEventListener("input", debounce(() => onInput(input.value.trim())));
  return input;
}

function detailsGroup(title, count, key, open) {
  const node = el("details", undefined, "tree-group");
  node.open = state.collapsed.has(key) ? state.collapsed.get(key) : open;
  node.append(append(el("summary"), el("span", title), el("small", count)));
  node.addEventListener("toggle", () => {
    if (node.isConnected) state.collapsed.set(key, node.open);
  });
  return node;
}

function pagination(data, navigate) {
  const footer = el("div", undefined, "pagination");
  if (data.pages > 1) {
    const prev = button("Previous", () => navigate(data.page - 1));
    const next = button("Next", () => navigate(data.page + 1));
    prev.disabled = data.page === 1;
    next.disabled = data.page === data.pages;
    footer.append(prev, el("span", `${data.page} / ${data.pages}`), next);
  }
  return footer;
}

function runURL(row, tab = "") {
  return `/?${query({ job: row.job, trial: row.id, tab })}`;
}

function taskURL(task = "", section = "") {
  return task ? `/tasks#${query({ task, section })}` : "/tasks";
}

function currentRun(row) {
  return row.job === state.selected?.job && row.id === state.selected?.id;
}

function renderRunLeaf(row, label) {
  const active = currentRun(row);
  const item = markCurrent(link("", runURL(row), "run-leaf"), active);
  const meta = append(el("span", undefined, "run-meta"), el("time", date(row.started_at)), badge(row.status));
  item.append(el("strong", label), meta);
  item.addEventListener("click", (event) => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    if (!active) {
      history.pushState(null, "", runURL(row));
      state.selected = row;
      state.tab = "execution";
      loadRuns();
    }
    closeMobileRail();
  });
  const remove = button("Delete", () => openDeleteTrial(row), "remove-trial");
  remove.setAttribute("aria-label", `Delete trial ${row.id}`);
  remove.disabled = !row.finished_at || state.deletingTrial;
  if (!row.finished_at) remove.title = "Available once the trial finishes";
  return append(el("div", undefined, "run-entry"), item, remove);
}

function openDeleteTrial(row) {
  if (state.deletingTrial) return;
  state.pendingDeletion = row;
  const dialog = $("delete-trial");
  dialog.returnValue = "";
  $("delete-trial-description").textContent = `Move ${row.job} / ${row.id} to the trash directory?`;
  dialog.showModal();
}

$("delete-trial").addEventListener("close", async () => {
  const row = state.pendingDeletion;
  state.pendingDeletion = null;
  if ($("delete-trial").returnValue !== "delete" || !row || state.deletingTrial) return;
  state.deletingTrial = true;
  const notice = $("run-action-notice");
  notice.textContent = "Moving trial…";
  try {
    const path = `/api/jobs/${encodeURIComponent(row.job)}/trials/${encodeURIComponent(row.id)}`;
    const response = await fetch(path, { method: "DELETE", headers: { "X-EmbeddedGym-Action": "delete-trial" } });
    if (!response.ok) throw new Error(response.status === 409 ? "The trial is still running; it can be deleted once it finishes." : `Delete failed (HTTP ${response.status}).`);
    const { trash } = await response.json();
    if (currentRun(row)) {
      inflight.get("trial")?.abort();
      state.selected = null;
      state.renderedPath = null;
      state.tab = "execution";
      $("content").replaceChildren();
      const task = new URLSearchParams(location.search).get("task");
      history.replaceState(null, "", task ? `/?${query({ task })}` : "/");
    }
    notice.textContent = `Moved to ${trash} in the results directory`;
    await loadRuns();
  } catch (error) {
    notice.textContent = error.message;
  } finally {
    state.deletingTrial = false;
    // The list may have been rebuilt while the deletion was in progress.
    for (const item of document.querySelectorAll(".remove-trial:not([title])")) item.disabled = false;
  }
});

function renderRunDirectory(data) {
  const directory = $("directory");
  directory.replaceChildren();
  for (const [task, taskRows] of groupBy(data.items, (row) => row.task)) {
    const tree = detailsGroup(task, `${taskRows.length} runs`, task, true);
    for (const [agent, agentRows] of groupBy(taskRows, (row) => row.agent || "Unknown agent")) {
      const branch = detailsGroup(agent, `${agentRows.length} runs`, `${task}/${agent}`, true);
      for (const [model, modelRows] of groupBy(agentRows, (row) => row.model || "")) {
        const group = model ? detailsGroup(model, `${modelRows.length} runs`, `${task}/${agent}/${model}`, modelRows.some(currentRun)) : branch;
        for (const [job, jobRows] of groupBy(modelRows, (row) => row.job)) {
          if (jobRows.length === 1) group.append(renderRunLeaf(jobRows[0], job));
          else {
            const batch = detailsGroup(job, `${jobRows.length} runs`, `${task}/${agent}/${model}/${job}`, jobRows.some(currentRun));
            for (const row of jobRows) batch.append(renderRunLeaf(row, row.id));
            group.append(batch);
          }
        }
        if (model) branch.append(group);
      }
      tree.append(branch);
    }
    directory.append(tree);
  }
  if (!data.items.length) directory.append(empty("No runs match the current filter."));
  directory.append(pagination(data, (next) => { state.page = next; loadRuns(false); }));
}

function initRuns() {
  const params = new URLSearchParams(location.search);
  state.selected = params.get("job") ? { job: params.get("job"), id: params.get("trial") } : null;
  state.tab = tabNames[params.get("tab")] ? params.get("tab") : "execution";
  state.directoryVersion = null;
  state.agentVersion = null;
  state.renderedPath = null;
  const counter = el("p", "", "rail-counter");
  counter.id = "run-count";
  const search = searchBox("Search runs", "Search tasks, runs, or models", (value) => {
    state.q = value;
    state.page = 1;
    loadRuns(false);
  });
  const status = selectBox("Filter status", [["", "All statuses"], ...Object.entries(statuses)], (value) => {
    state.status = value;
    state.page = 1;
    loadRuns(false);
  });
  const agent = selectBox("Filter agent", [["", "All agents"]], (value) => {
    state.agent = value;
    state.page = 1;
    loadRuns(false);
  });
  agent.id = "run-agent";
  $("rail-controls").replaceChildren(counter, search, append(el("div", undefined, "filters"), status, agent));
  loadRuns();
}

async function loadRuns(showDetail = true) {
  try {
    const task = new URLSearchParams(location.search).get("task") || "";
    const data = await request("runs", `/api/runs?${query({ page: state.page, q: state.q, status: state.status, agent: state.agent, task })}`);
    if (!data) return;
    $("run-count").textContent = `${number(data.total)} runs · Harbor`;
    const agentVersion = JSON.stringify(data.agents);
    if (state.agentVersion !== agentVersion) {
      fillSelect($("run-agent"), [["", "All agents"], ...data.agents.map((agent) => [agent, agent])], state.agent);
      state.agentVersion = agentVersion;
    }
    if (!state.selected?.id) {
      const first = data.items.find((row) => row.job === state.selected?.job) || data.items[0];
      state.selected = first || null;
      if (first && !task) history.replaceState(null, "", runURL(first));
    }
    const directoryVersion = JSON.stringify([data, state.selected?.job, state.selected?.id]);
    if (state.directoryVersion !== directoryVersion) {
      const scroll = $("rail").scrollTop;
      renderRunDirectory(data);
      $("rail").scrollTop = scroll;
      state.directoryVersion = directoryVersion;
    }
    if (!state.selected) {
      setNotice("No Harbor runs yet.");
      $("content").replaceChildren();
    } else if (showDetail || !$("run-tabs")) {
      if (!inflight.has("trial") || state.renderedPath !== runPath()) await loadTrial();
    }
  } catch (error) {
    showError(error);
  }
}

function runPath() {
  return `/api/jobs/${encodeURIComponent(state.selected.job)}/trials/${encodeURIComponent(state.selected.id)}`;
}

async function loadTrial() {
  const path = runPath();
  const trial = await request("trial", path);
  if (!trial || !state.selected || path !== runPath()) return;
  setNotice();
  const sameTrial = state.renderedPath === path && $("run-tabs");
  const version = JSON.stringify(trial);
  const previous = sameTrial ? state.detail : null;
  if (!sameTrial || version !== state.trialVersion) {
    state.detail = trial;
    state.renderedPath = path;
    state.trialVersion = version;
    renderTrial(trial, previous);
  }
  if (trial.status === "running" || previous?.status === "running") {
    refreshRunPanel();
  }
}

function renderTrial(trial, previous) {
  const name = el("h1", state.selected.job);
  const heading = append(el("header", undefined, "page-heading"),
    el("p", `${trial.task} / ${trial.id}`, "breadcrumb"),
    append(el("div", undefined, "title-row"), name, badge(trial.status)),
    el("p", [trial.agent, trial.model, date(trial.started_at)].filter(Boolean).join(" · "), "muted"));
  const reports = trial.fir_metrics?.workloads || [];
  const stats = [
    card("Elapsed", elapsed(trial.started_at, trial.finished_at), "From start to finish"),
    card("Correctness samples", number(trial.fir_metrics?.correctness?.samples), "Cross-frame check"),
    card("Minimum speedup", reports.length ? multiplier(Math.min(...reports.map((row) => row.speedup))) : "—", "Relative to baseline instructions"),
    card("Harbor reward", metric(trial.rewards)),
  ];
  if (!trial.fir_metrics) {
    stats.splice(1, 2,
      card("Agent execution", elapsed(trial.phases.agent_execution?.started_at, trial.phases.agent_execution?.finished_at)),
      card("Verifier", elapsed(trial.phases.verifier?.started_at, trial.phases.verifier?.finished_at)));
  }
  const cards = append(el("div", undefined, "stats"), ...stats);
  if (previous) {
    const content = $("content");
    content.children[0].replaceWith(heading);
    content.children[1].replaceWith(cards);
    if (state.tab === "execution") updateExecution(trial, previous);
    else renderTab();
    return;
  }
  const tabs = el("div", undefined, "tabs");
  tabs.id = "run-tabs";
  tabs.setAttribute("role", "tablist");
  tabs.setAttribute("aria-label", "Trial details");
  tabs.addEventListener("keydown", (event) => {
    const values = Object.keys(tabNames);
    const pos = values.indexOf(state.tab);
    const keys = { ArrowLeft: (pos + values.length - 1) % values.length, ArrowRight: (pos + 1) % values.length, Home: 0, End: values.length - 1 };
    if (keys[event.key] === undefined) return;
    event.preventDefault();
    chooseTab(values[keys[event.key]]);
    $(`tab-${state.tab}`).focus();
  });
  for (const [key, label] of Object.entries(tabNames)) {
    const tab = button(label, () => chooseTab(key));
    tab.id = `tab-${key}`;
    tab.setAttribute("role", "tab");
    tab.setAttribute("aria-controls", "run-panel");
    tabs.append(tab);
  }
  const content = el("div", undefined, "tab-content");
  content.id = "run-panel";
  content.setAttribute("role", "tabpanel");
  $("content").replaceChildren(heading, cards, tabs, content);
  renderTab();
}

function chooseTab(key) {
  state.tab = key;
  history.replaceState(null, "", runURL(state.selected, key === "execution" ? "" : key));
  renderTab();
}

function logEntry(label, url, open = false) {
  const entry = el("details", undefined, "log");
  entry.dataset.log = label;
  let loading = false;
  const load = async () => {
    if (!entry.open || loading) return;
    let pre = entry.querySelector("pre");
    if (!pre) {
      pre = el("pre", "Reading log…");
      entry.append(pre);
    }
    loading = true;
    try {
      const response = await fetch(url, { signal: AbortSignal.timeout(5000) });
      if (!response.ok) throw new Error(`Failed to read log (HTTP ${response.status}).`);
      const latest = await response.text() || "Log is empty.";
      if (latest !== pre.textContent) {
        const atEnd = pre.scrollHeight - pre.scrollTop - pre.clientHeight < 4;
        pre.textContent = latest;
        if (atEnd) pre.scrollTop = pre.scrollHeight;
      }
    } catch (error) {
      if (pre.textContent === "Reading log…") pre.textContent = error.message;
    } finally {
      loading = false;
    }
  };
  panelRefresh.set(entry, load);
  entry.append(el("summary", label));
  entry.addEventListener("toggle", load);
  entry.open = open;
  if (open) load();
  return entry;
}

function trajectory() {
  const path = runPath();
  const count = el("p", "", "muted");
  const steps = el("div", undefined, "step-list");
  const pages = el("div", undefined, "step-pages");
  const detail = el("div", undefined, "step-detail");
  let filter = "";
  let page = 1;
  let selectedStep;
  let version;
  const labels = { system: "System", user: "Task instruction", agent: "Agent" };
  const title = (step) => `#${step.id} · ${labels[step.source] || step.source || "Step"}`;
  const search = searchBox("Search trajectory steps", "Search messages, tools, or step numbers", (text) => { filter = text; page = 1; load(); });
  const list = panel("Trajectory", append(el("div", undefined, "step-filters"), search, count), steps, pages);
  const body = append(el("div", undefined, "execution-grid trajectory"), list, panel("Step details", detail));

  function render(data, index) {
    const chosen = data.items[index];
    selectedStep = chosen?.id;
    count.textContent = `${number(data.total)} steps`;
    for (const [i, item] of [...steps.children].entries()) {
      if (index === i) item.setAttribute("aria-current", "step");
      else item.removeAttribute("aria-current");
    }
    if (!chosen) {
      detail.replaceChildren(empty(filter ? "No steps match the current filter." : "No readable trajectory steps yet."));
      return;
    }
    const prev = button("Previous step", () => index > 0 ? render(data, index - 1) : go(data.page - 1, true));
    const next = button("Next step", () => index + 1 < data.items.length ? render(data, index + 1) : go(data.page + 1));
    prev.disabled = index === 0 && data.page === 1;
    next.disabled = index === data.items.length - 1 && data.page === data.pages;
    const controls = append(el("div", undefined, "step-nav"), prev, next);
    detail.replaceChildren(controls, el("h3", title(chosen)), el("p", date(chosen.timestamp), "muted"));
    if (chosen.message) detail.append(el("pre", chosen.message));
    for (const tool of chosen.tools) detail.append(el("h3", tool.name), el("pre", tool.arguments));
    if (chosen.outputs.length) detail.append(el("h3", "Tool output"), ...chosen.outputs.map((text) => el("pre", text)));
  }

  function go(next, last = false) {
    page = next;
    load(last);
  }

  async function load(last = false, preserve = false) {
    try {
      const data = await request("trajectory", `${path}/trajectory?${query({ page, q: filter })}`);
      if (!data || !body.isConnected) return;
      const nextVersion = JSON.stringify(data);
      if (preserve && version === nextVersion) return;
      version = nextVersion;
      const previousIndex = preserve ? data.items.findIndex((step) => step.id === selectedStep) : -1;
      steps.replaceChildren(...data.items.map((step, i) => {
        const item = button("", () => render(data, i), "step-link");
        const preview = step.message || step.tools.map((tool) => tool.name).join(" · ");
        return append(item, el("strong", title(step)), el("span", preview.slice(0, 240), "muted"));
      }));
      pages.replaceChildren(pagination(data, go));
      render(data, last ? data.items.length - 1 : Math.max(0, previousIndex));
    } catch (error) {
      version = null;
      if (body.isConnected) detail.replaceChildren(empty(error.message));
    }
  }

  panelRefresh.set(body, () => { if (!inflight.has("trajectory")) return load(false, true); });
  load();
  return body;
}

function executionTiming(trial) {
  const timing = el("dl", undefined, "phase-list");
  for (const [key, label] of Object.entries(phases)) {
    const value = trial.phases[key] || {};
    timing.append(append(el("div"), el("dt", label), el("dd", elapsed(value.started_at, value.finished_at))));
  }
  for (const [key, label] of Object.entries({ n_input_tokens: "Input tokens", n_output_tokens: "Output tokens", cost_usd: "Cost (USD)" })) {
    if (trial.usage[key] !== undefined) timing.append(append(el("div"), el("dt", label), el("dd", number(trial.usage[key]))));
  }
  return timing;
}

function updateExecution(trial, previous) {
  const box = $("run-panel");
  const timing = box.querySelector(".phase-list");
  if (!previous || JSON.stringify([trial.phases, trial.usage]) !== JSON.stringify([previous.phases, previous.usage])) {
    timing.replaceWith(executionTiming(trial));
  }
  if (trial.logs.includes("trajectory.json") && !box.querySelector(".trajectory")) {
    box.querySelector(".stack").prepend(trajectory());
  }
  const logPanel = box.querySelector(".log-panel");
  const order = ["trajectory.json", "oracle.txt", "trial.log", "test-stdout.txt", "test-stderr.txt", "metrics.json"];
  const logs = [...trial.logs].sort((a, b) => order.indexOf(a) - order.indexOf(b));
  const entries = new Map([...logPanel.querySelectorAll("details")].map((entry) => [entry.dataset.log, entry]));
  for (const [i, name] of logs.entries()) {
    if (entries.has(name)) continue;
    const entry = logEntry(name, `${runPath()}/log/${encodeURIComponent(name)}`, !previous && i === 0);
    logPanel.insertBefore(entry, logPanel.lastElementChild);
  }
}

function execution(trial) {
  const batchLog = logEntry("Batch log", `/api/jobs/${encodeURIComponent(state.selected.job)}/log`, !trial.logs.length);
  const logPanel = panel("Run logs", batchLog);
  logPanel.classList.add("log-panel");
  return append(el("div", undefined, "stack"), append(el("div", undefined, "execution-grid"),
    panel("Execution phases", executionTiming(trial)), logPanel));
}

function refreshRunPanel() {
  if (state.tab !== "execution") return;
  for (const section of $("run-panel").querySelectorAll(".trajectory, .log[open]")) {
    panelRefresh.get(section)?.();
  }
}

function results(trial) {
  const metrics = trial.fir_metrics;
  const rows = Object.entries(trial.rewards);
  const content = el("div", undefined, "stack");
  const error = [trial.error.exception_type, trial.error.exception_message].filter(Boolean).join(" · ");
  if (rows.length) content.append(panel("Harbor rewards", table(["Metric", "Reward"], rows.map(([key, value]) => [key, number(value)]), [1])));
  if (metrics) {
    const description = metrics.correctness ? `Cross-frame check passed · ${number(metrics.correctness.frames)} frames · ${number(metrics.correctness.samples)} samples` : "Cross-frame check incomplete.";
    const check = panel("Correctness and performance", el("p", description, "panel-copy"));
    if (metrics.workloads?.length) {
      check.append(table(["Workload", "Verified samples", "Baseline instructions", "Candidate instructions", "Speedup", "Status"], metrics.workloads.map((row) => [
        row.profile, number(row.samples), number(row.baseline_instructions), number(row.candidate_instructions),
        multiplier(row.speedup), el("span", row.speedup >= metrics.minimum_speedup ? "Pass" : "Below target", row.speedup >= metrics.minimum_speedup ? "pass-text" : "error-text"),
      ]), [1, 2, 3, 4, 5]), el("p", `Pass threshold per workload ${multiplier(metrics.minimum_speedup)}`, "panel-copy muted"));
    }
    if (metrics.error) check.append(el("p", metrics.error, "panel-copy error-text"));
    content.append(check);
  }
  if (error) content.append(panel("Run error", el("p", error, "panel-copy error-text")));
  if (!content.childElementCount) content.append(empty("No verification results for this trial yet."));
  return content;
}

async function loadDiff(target) {
  try {
    const data = await request("diff", `${runPath()}/diff`);
    if (!data || !target.isConnected || state.tab !== "diff") return;
    if (!data.length) {
      target.replaceChildren(panel("Task baseline vs. submitted files", empty("No text artifacts can be compared with the task baseline.")));
      return;
    }
    target.replaceChildren(...data.map((file) => {
      const box = panel(file.name);
      if (!file.lines.length) return append(box, empty("The submission matches the current task baseline."));
      const patch = el("pre", undefined, "diff");
      for (const line of file.lines) {
        const style = line.startsWith("+") ? "added" : line.startsWith("-") ? "removed" : line.startsWith("@@") ? "hunk" : "";
        patch.append(el("span", line + "\n", style));
      }
      box.append(patch);
      if (file.truncated) box.append(el("p", "Diff is long; only the first 1,200 lines are shown.", "panel-copy muted"));
      return box;
    }));
  } catch (error) {
    if (target.isConnected) target.replaceChildren(empty(error.message));
  }
}

function renderTab() {
  const trial = state.detail;
  for (const tab of $("run-tabs").children) {
    const active = tab.id === `tab-${state.tab}`;
    tab.setAttribute("aria-selected", String(active));
    tab.tabIndex = active ? 0 : -1;
  }
  const target = $("run-panel");
  target.setAttribute("aria-labelledby", `tab-${state.tab}`);
  if (state.tab === "execution") {
    target.replaceChildren(execution(trial));
    updateExecution(trial, null);
  }
  else if (state.tab === "results") target.replaceChildren(results(trial));
  else {
    const diff = append(el("div", undefined, "stack"), empty("Reading submission diff…"));
    target.replaceChildren(diff);
    loadDiff(diff);
  }
}

function taskRoute() {
  return new URLSearchParams(location.hash.slice(1));
}

function renderTaskDirectory(tasks) {
  const hash = taskRoute();
  const active = hash.get("task");
  const project = hash.get("project");
  const directory = $("directory");
  const all = markCurrent(link("All tasks", "/tasks", "directory-link"), !active && !project);
  all.append(el("small", number(tasks.length)));
  directory.replaceChildren(all);
  for (const [name, rows] of groupBy(tasks, (task) => task.project)) {
    const branch = detailsGroup(name, number(rows.length), name, true);
    const projectLink = link("Project tasks", `/tasks#${query({ project: name })}`, "task-branch");
    branch.append(markCurrent(projectLink, !active && project === name));
    for (const task of rows) {
      const item = link(task.title, taskURL(task.id), "task-branch");
      item.append(el("small", task.id, "mono"));
      branch.append(markCurrent(item, task.id === active));
    }
    directory.append(branch);
  }
  if (active && tasks.some((task) => task.id === active)) {
    const toc = append(el("div", undefined, "toc"), el("h3", "On this page"));
    for (const [key, name] of Object.entries(sections)) {
      toc.append(markCurrent(link(name, taskURL(active, key), "directory-link"), key === (hash.get("section") || "overview")));
    }
    directory.append(toc);
  }
}

function taskList(tasks, project) {
  const listed = project ? tasks.filter((task) => task.project === project) : tasks;
  const onlyProject = project ? `${project} tasks` : "Harbor task list";
  const heading = pageHeading(onlyProject, `${listed.length} tasks across ${new Set(listed.map((task) => task.project)).size} projects.`);
  const result = el("div");
  let filter = "";
  let category = "";
  const render = () => {
    const rows = listed.filter((task) => (!category || task.category === category) &&
      [task.title, task.name, task.id, task.description, ...task.tags].join(" ").toLowerCase().includes(filter.toLowerCase()));
    result.replaceChildren(rows.length ? table(["Task name / ID", "Project", "Category", "Difficulty", "Time budget"], rows.map((task) => [
      append(el("div"), link(task.title, taskURL(task.id), "task-name"), el("small", task.name, "mono block muted")),
      task.project, task.category, task.difficulty, duration(task.budget),
    ])) : empty("No tasks match the current filter."));
  };
  const filterInput = searchBox("Search tasks", "Task name, ID, or keyword", (value) => { filter = value; render(); });
  const categories = [...new Set(listed.map((task) => task.category).filter(Boolean))].sort();
  const select = selectBox("Task category", [["", "All categories"], ...categories.map((value) => [value, value])],
    (value) => { category = value; render(); });
  const controls = append(el("div", undefined, "task-filters"),
    append(el("label", "Search tasks"), filterInput), append(el("label", "Task category"), select));
  render();
  $("content").replaceChildren(heading, panel("", controls, result));
}

function facts(entries) {
  const list = el("dl", undefined, "facts");
  for (const [name, value] of entries) {
    if (value === null || value === undefined || value === "—") continue;
    list.append(append(el("div"), el("dt", name), el("dd", value)));
  }
  return list;
}

function inline(text) {
  const fragment = document.createDocumentFragment();
  for (const chunk of text.split(/(`[^`]+`|\*\*[^*]+\*\*)/g)) {
    if (chunk.startsWith("`") && chunk.endsWith("`")) fragment.append(el("code", chunk.slice(1, -1)));
    else if (chunk.startsWith("**") && chunk.endsWith("**")) fragment.append(el("strong", chunk.slice(2, -2)));
    else fragment.append(chunk);
  }
  return fragment;
}

function markdown(source) {
  const article = el("div", undefined, "markdown");
  for (const [index, block] of source.split(/^\s*```[^\n]*$/m).entries()) {
    if (index % 2 === 1) {
      article.append(append(el("pre"), el("code", block.trim())));
      continue;
    }
    for (const paragraph of block.trim().split(/\n\s*\n/)) {
      if (!paragraph || /^# [^\n]+$/.test(paragraph)) continue;
      const header = paragraph.match(/^#{2,6} ([^\n]+)$/);
      const lines = paragraph.split("\n");
      const listed = lines.every((line) => /^[-*] /.test(line));
      if (listed) article.append(append(el("ul"), ...lines.map((line) => append(el("li"), inline(line.slice(2))))));
      else article.append(append(el(header ? "h3" : "p"), inline(header ? header[1] : paragraph)));
    }
  }
  return article;
}

function renderTask(task) {
  const basic = panel(sections.overview, el("p", task.description, "panel-copy"),
    facts([["Task directory", `tasks/${task.id}`], ["Category", task.category], ["Difficulty", task.difficulty], ["Task version", task.version], ["Harbor config schema", task.schema], ["Tags", task.tags.join(" · ") || null]]));
  const env = task.environment;
  const environment = panel(sections.environment, facts([
    ["External hardware", task.hardware], ["Agent budget", duration(task.budget)], ["Build timeout", duration(env.build_timeout_sec)],
    ["CPU", env.cpus === undefined ? null : `${number(env.cpus)} cores`],
    ["Memory", env.memory_mb === undefined ? null : `${number(env.memory_mb)} MB`],
    ["Storage", env.storage_mb === undefined ? null : `${number(env.storage_mb)} MB`],
  ]));
  const verification = panel(sections.verification, facts([
    ["Verification environment", task.verifier_mode === "separate" ? "Separate container" : "Shared container"],
    ["Verifier budget", duration(task.verifier_budget)],
    ["Submitted files", task.artifacts.join(" · ") || null],
  ]), append(el("div", undefined, "panel-copy"), link("View task runs", `/?${query({ task: task.name })}`)));
  const instruction = panel(sections.instruction, markdown(task.instruction));
  const parts = [basic, environment, verification, instruction];
  Object.keys(sections).forEach((key, i) => { parts[i].id = `task-${key}`; });
  $("content").replaceChildren(link("← Back to task list", "/tasks", "back"),
    pageHeading(task.title, task.name), append(el("div", undefined, "stack"), ...parts));
  const section = taskRoute().get("section");
  if (section && sections[section]) $(`task-${section}`).scrollIntoView({ block: "start" });
  else window.scrollTo(0, 0);
}

async function loadTasks(reload = false) {
  try {
    if (!state.tasks || reload) state.tasks = await request("tasks", "/api/tasks");
    if (!state.tasks) return;
    const hash = taskRoute();
    const current = hash.get("task");
    renderTaskDirectory(state.tasks);
    if (!current) taskList(state.tasks, hash.get("project"));
    else {
      const detail = await request("task", `/api/tasks/${encodeURIComponent(current)}`);
      if (!detail || taskRoute().get("task") !== current) return;
      renderTask(detail);
    }
    setNotice();
  } catch (error) {
    showError(error);
  }
}

function loadRankingLink(task) {
  return task ? `/leaderboard?${query({ task })}` : "/leaderboard";
}

function modelRow(model) {
  const tree = el("details", undefined, "model-runs");
  tree.dataset.model = model.model;
  tree.append(el("summary", model.model));
  for (const trial of model.trials) {
    const item = link(trial.job, runURL(trial), "model-trial");
    item.append(el("small", `${trial.agent || "Agent"} · ${number(trial.reward)}`));
    tree.append(item);
  }
  return tree;
}

async function loadLeaderboard() {
  try {
    const task = new URLSearchParams(location.search).get("task") || "";
    const data = await request("leaderboard", `/api/leaderboard?${query({ task })}`);
    if (!data) return;
    setNotice();
    const version = JSON.stringify(data);
    if (state.leaderboardVersion === version) return;
    state.leaderboardVersion = version;
    const expanded = new Set([...document.querySelectorAll(".model-runs[open]")].map((item) => item.dataset.model));
    $("directory").replaceChildren(...data.groups.map((group) => {
      const item = markCurrent(link(group.task, loadRankingLink(group.task), "ranking-group"), group.task === data.task);
      return append(item, el("small", `${number(group.runs)} runs`));
    }));
    const total = data.rankings.reduce((sum, entry) => sum + entry.trials.length, 0);
    const stats = append(el("div", undefined, "stats three"), card("Models evaluated", number(data.rankings.length)),
      card("Valid trials", number(total)), card("Best mean reward", number(data.rankings[0]?.mean)));
    let rank = 0;
    let previousMean;
    const rows = data.rankings.map((row, i) => {
      if (row.mean !== previousMean) rank = i + 1;
      previousMean = row.mean;
      const model = modelRow(row);
      model.open = expanded.has(row.model);
      return [rank, model, number(row.mean), number(row.best), number(row.trials.length)];
    });
    const ranking = panel("Model results",
      rows.length ? table(["Rank", "Model / trial details", "Mean reward", "Best reward", "Samples"], rows, [2, 3, 4])
        : empty("No model trials with valid rewards for this task yet."),
      el("p", "Sorted by mean valid reward within the same task; ties share a rank. Expand a model to see individual runs.", "panel-copy muted"));
    $("content").replaceChildren(pageHeading("Leaderboard", data.task || "No task"), stats, ranking);
    setNotice();
  } catch (error) {
    showError(error);
  }
}

const mobile = matchMedia("(max-width: 760px)");

function setRail(visible) {
  $("shell").classList.toggle("rail-hidden", !visible);
  $("rail-toggle").setAttribute("aria-expanded", String(visible));
}

function closeMobileRail() {
  if (mobile.matches) setRail(false);
}

const railTitle = route === "/tasks" ? "Task directory" : route === "/leaderboard" ? "Rank groups" : "Run directory";
$("rail-title").textContent = railTitle;
$("rail-toggle").textContent = railTitle;
$("rail-toggle").addEventListener("click", () => setRail($("rail-toggle").getAttribute("aria-expanded") !== "true"));
mobile.addEventListener("change", () => setRail(!mobile.matches));
setRail(!mobile.matches);
for (const anchor of document.querySelectorAll(".top-nav a")) markCurrent(anchor, anchor.pathname === route);
$("refresh").addEventListener("click", () => {
  if (route === "/tasks") loadTasks(true);
  else if (route === "/leaderboard") loadLeaderboard();
  else loadRuns();
});
if (route === "/tasks") {
  window.addEventListener("hashchange", () => { closeMobileRail(); loadTasks(); });
  loadTasks();
} else if (route === "/leaderboard") loadLeaderboard();
else {
  window.addEventListener("popstate", initRuns);
  initRuns();
}

function refreshProgress() {
  if (document.hidden) return;
  if (route === "/" && !inflight.has("runs") && !inflight.has("trial")) loadRuns();
  if (route === "/leaderboard" && !inflight.has("leaderboard")) loadLeaderboard();
}

if (route !== "/tasks") {
  setInterval(refreshProgress, LIVE_INTERVAL_MS);
  document.addEventListener("visibilitychange", refreshProgress);
}
