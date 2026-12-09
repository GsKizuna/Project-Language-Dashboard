/*
 * This Source Code Form is subject to the terms of the Mozilla Public
 * License, v. 2.0. If a copy of the MPL was not distributed with this
 * file, You can obtain one at https://mozilla.org/MPL/2.0/.
 */


const LANGUAGE_COLORS = {
  "C#": "#a970ff",
  "C++": "#4ea1ff",
  "C": "#7aa2f7",
  "C/C++ Header": "#6fd3ff",
  "PHP": "#8f7cff",
  "Python": "#ffd43b",
  "PowerShell": "#35c6f4",
  "Shell": "#72e06a",
  "Batch": "#9acd32",
  "XML": "#ff9f43",
  "JSON": "#f2c14e",
  "INI": "#d7d7a8",
  "CFG": "#c8b6ff",
  "GSC": "#ff8fd8",
  "XSLT": "#ff7f50",
  "CMake": "#e85d75",
  "Makefile": "#ffb347",
  "JavaScript": "#f7df1e",
  "TypeScript": "#3178c6",
  "HTML": "#ff6b35",
  "CSS": "#4da3ff",
  "SCSS": "#ff78b4",
  "Sass": "#ff78b4",
  "Less": "#5b80d6",
  "Java": "#ff8f3f",
  "Kotlin": "#b57cff",
  "Go": "#00c7d9",
  "Rust": "#ff7a45",
  "Ruby": "#ff4d5a",
  "Swift": "#ff7043",
  "Dart": "#25c2e8",
  "Lua": "#6c7cff",
  "SQL": "#45d4a8",
  "R": "#6aa9ff",
  "Scala": "#ff4f64",
  "Groovy": "#6bc7d6",
  "Vue": "#42d392",
  "Svelte": "#ff5f2e",
  "Astro": "#ff7ac8",
  "Elixir": "#b47cff",
  "Erlang": "#d85ca4",
  "Haskell": "#a678ff",
  "F#": "#45b6fe",
  "Visual Basic": "#8e7dff",
  "Perl": "#6aa6ff",
  "Objective-C": "#61aefc",
  "Objective-C++": "#7e9cff",
  "Assembly": "#b2f25f",
  "Solidity": "#c4cad4",
  "Zig": "#f7a41d",
  "Nim": "#ffe45e",
  "TeX": "#7bd6a6",
  "Dockerfile": "#4cb3ff",
  "Gs++": "#ff5fd2",
  "Unreal Engine Assets": "#29b6f6"
};


const UNREAL_ASSET_COLORS = {
  "Map": "#40c4ff",
  "Widget Blueprint": "#ff70d7",
  "Animation Blueprint": "#d38cff",
  "Blueprint": "#8f7cff",
  "Material Instance": "#ff9f43",
  "Material": "#ff7043",
  "Texture": "#40e0d0",
  "Static Mesh": "#64b5f6",
  "Skeletal Mesh": "#5c9cff",
  "Skeleton": "#90caf9",
  "Physics Asset": "#ef6caa",
  "Animation": "#d4ff58",
  "Niagara": "#42f5d7",
  "Audio": "#f06292",
  "Data Table": "#66e08a",
  "Data Asset": "#81c784",
  "Level Sequence": "#ffd166",
  "Particle System": "#58e6c2",
  "Font": "#c5a3ff",
  "User Defined Struct": "#ffb74d",
  "User Defined Enum": "#ffcc80",
  "Generic Unreal Asset": "#9aa4b8"
};

function unrealAssetColor(name) {
  return UNREAL_ASSET_COLORS[name] || languageColor(`Unreal:${name}`);
}

const FALLBACK_LANGUAGE_COLORS = [
  "#36d7ff",
  "#7cff6b",
  "#ff72d2",
  "#b68cff",
  "#ff9d57",
  "#56e0c4",
  "#ffd75f",
  "#6fa8ff",
  "#ff6f7f",
  "#b7e35b",
  "#a58bff",
  "#53d1ff"
];

function languageColor(name) {
  if (LANGUAGE_COLORS[name]) return LANGUAGE_COLORS[name];

  let hash = 0;
  for (const char of String(name)) {
    hash = ((hash << 5) - hash + char.codePointAt(0)) | 0;
  }

  return FALLBACK_LANGUAGE_COLORS[
    Math.abs(hash) % FALLBACK_LANGUAGE_COLORS.length
  ];
}



const I18N_STORAGE_KEY = "project-language-dashboard-language";
const FALLBACK_LOCALE = "en";

let availableLocales = [];
let currentLocale = FALLBACK_LOCALE;
let currentTranslations = {};
let fallbackTranslations = {};
let dashboardConfig = { footer: {} };

function normalizeLocale(value) {
  const raw = String(value || "").trim().toLowerCase();
  if (!raw) return FALLBACK_LOCALE;

  const exact = availableLocales.find((item) => item.code === raw);
  if (exact) return exact.code;

  const short = raw.split("-")[0];
  const shortMatch = availableLocales.find((item) => item.code === short);
  return shortMatch?.code || FALLBACK_LOCALE;
}

function browserLocale() {
  return (
    (navigator.languages && navigator.languages[0]) ||
    navigator.language ||
    FALLBACK_LOCALE
  );
}

function savedLocale() {
  try {
    return localStorage.getItem(I18N_STORAGE_KEY) || "";
  } catch {
    return "";
  }
}

async function fetchJson(url) {
  const response = await fetch(url, { cache: "no-store" });
  if (!response.ok) {
    throw new Error(`HTTP ${response.status} for ${url}`);
  }
  return response.json();
}

async function loadTranslationFile(locale) {
  const data = await fetchJson(`/api/lang/${encodeURIComponent(locale)}`);
  const strings = data?.strings;
  return strings && typeof strings === "object" ? strings : {};
}


function formatTranslation(template, values = {}) {
  return String(template || "").replace(/\{(\w+)\}/g, (_, key) => (
    Object.prototype.hasOwnProperty.call(values, key) ? String(values[key]) : `{${key}}`
  ));
}

function t(key) {
  return currentTranslations[key] ?? fallbackTranslations[key] ?? key;
}


function populateLanguageSelect() {
  const select = document.getElementById("languageSelect");
  if (!select) return;

  select.innerHTML = availableLocales.map((item) =>
    `<option value="${escapeHtml(item.code)}">${escapeHtml(item.native_name || item.name || item.code)}</option>`
  ).join("");
  select.value = currentLocale;
}

function applyStaticTranslations() {
  document.documentElement.lang = currentLocale;
  const localeMeta = availableLocales.find((item) => item.code === currentLocale);
  document.documentElement.dir = localeMeta?.direction || "ltr";

  document.querySelectorAll("[data-i18n]").forEach((element) => {
    element.textContent = t(element.dataset.i18n);
  });

  document.querySelectorAll("[data-i18n-placeholder]").forEach((element) => {
    element.placeholder = t(element.dataset.i18nPlaceholder);
  });

  const select = document.getElementById("languageSelect");
  if (select) {
    select.value = currentLocale;
    select.setAttribute("aria-label", t("languageLabel"));
  }

  renderFooter();
  renderVersionStatus();
}

function renderFooter() {
  const footer = dashboardConfig?.footer || {};
  const author = String(footer.author || "").trim();
  const year = footer.year || new Date().getFullYear();
  const mode = footer.mode === "powered_by" ? "powered_by" : "copyright";
  const profileUrl = String(
    footer.profile_url || els.footerGithubLink?.getAttribute("href") || ""
  ).trim();
  const presentationUrl = String(
    footer.presentation_url || els.footerPresentationLink?.getAttribute("href") || ""
  ).trim();

  if (els.footerMainText) {
    if (author) {
      const key = mode === "powered_by" ? "footerPoweredBy" : "footerCopyright";
      els.footerMainText.textContent = formatTranslation(t(key), { author, year });
      els.footerMainText.hidden = false;
    } else {
      els.footerMainText.textContent = "";
      els.footerMainText.hidden = true;
    }
  }

  if (els.footerGithubLink) {
    els.footerGithubLink.textContent = t("footerGithub");
    if (profileUrl) els.footerGithubLink.href = profileUrl;
    els.footerGithubLink.hidden = !profileUrl;
  }

  if (els.footerPresentationLink) {
    els.footerPresentationLink.textContent = t("footerPresentation");
    if (presentationUrl) els.footerPresentationLink.href = presentationUrl;
    els.footerPresentationLink.hidden = !presentationUrl;
  }

  const separator = document.querySelector(".footer-separator");
  if (separator) {
    separator.hidden = !(profileUrl && presentationUrl);
  }
}

function renderUpdateCheckButton() {
  if (!els.updateCheckBtn) return;

  const disabledByConfig = state.versionInfo?.state === "disabled";
  els.updateCheckBtn.disabled = state.versionCheckInProgress || disabledByConfig;
  els.updateCheckBtn.textContent = state.versionCheckInProgress
    ? t("versionRefreshRunning")
    : t("versionRefreshButton");
  els.updateCheckBtn.title = disabledByConfig
    ? t("versionRefreshDisabled")
    : t("versionRefreshTitle");
  els.updateCheckBtn.setAttribute("aria-label", els.updateCheckBtn.title);
}

function renderVersionStatus() {
  if (!els.versionStatus) return;

  const info = state.versionInfo;
  const current = String(
    info?.current_version || els.versionStatus.dataset.currentVersion || ""
  ).trim();
  const latest = String(info?.latest_version || "").trim();

  let key = "versionChecking";
  let cssState = "version-checking";
  let values = { version: current || "—", current: current || "—", latest: latest || "—" };

  if (info?.state === "latest") {
    key = "versionLatest";
    cssState = "version-latest";
  } else if (info?.state === "update_available") {
    key = "versionUpdateAvailable";
    cssState = "version-update";
  } else if (info?.state === "ahead") {
    key = "versionAhead";
    cssState = "version-latest";
  } else if (info?.state === "disabled") {
    key = "versionDisabled";
    cssState = "version-disabled";
  } else if (info?.state === "unavailable") {
    key = "versionUnavailable";
    cssState = "version-unavailable";
  }

  els.versionStatus.className = `version-status ${cssState}`;
  els.versionStatus.textContent = formatTranslation(t(key), values);

  const canOpenRelease = info?.state === "update_available" && info?.release_url;
  if (canOpenRelease) {
    els.versionStatus.href = info.release_url;
    els.versionStatus.removeAttribute("aria-disabled");
    els.versionStatus.title = formatTranslation(t("versionOpenRelease"), {
      version: latest || "—",
    });
  } else {
    els.versionStatus.removeAttribute("href");
    els.versionStatus.setAttribute("aria-disabled", "true");
    els.versionStatus.removeAttribute("title");
  }

  renderUpdateCheckButton();
}

async function checkForUpdates({ force = false } = {}) {
  if (state.versionCheckInProgress) return;

  state.versionCheckInProgress = true;
  renderUpdateCheckButton();

  if (force) {
    const current = String(
      state.versionInfo?.current_version || els.versionStatus?.dataset.currentVersion || ""
    ).trim();
    state.versionInfo = {
      current_version: current,
      latest_version: null,
      state: "checking",
      update_available: false,
      is_latest: null,
      release_url: null,
    };
    renderVersionStatus();
  }

  try {
    const url = force ? "/api/version?force=1" : "/api/version";
    state.versionInfo = await fetchJson(url);
  } catch (error) {
    state.versionInfo = {
      current_version: els.versionStatus?.dataset.currentVersion || "",
      latest_version: null,
      state: "unavailable",
      update_available: false,
      is_latest: null,
      release_url: null,
    };
    console.info("Release check unavailable", error);
  } finally {
    state.versionCheckInProgress = false;
  }
  renderVersionStatus();
}

async function setLocale(locale, { persist = true } = {}) {
  const normalized = normalizeLocale(locale);
  currentLocale = normalized;
  currentTranslations = await loadTranslationFile(currentLocale);

  if (persist) {
    try {
      localStorage.setItem(I18N_STORAGE_KEY, currentLocale);
    } catch {}
  }

  applyStaticTranslations();
  if (typeof renderStatus === "function") renderStatus();
  if (typeof renderProjects === "function") renderProjects();
}

async function initializeI18n() {
  const [languagesPayload, publicConfig] = await Promise.all([
    fetchJson("/api/languages"),
    fetchJson("/api/config").catch(() => dashboardConfig),
  ]);

  availableLocales = Array.isArray(languagesPayload?.languages)
    ? languagesPayload.languages
    : [];

  if (!availableLocales.length) {
    throw new Error("No language files found in lang/");
  }

  dashboardConfig = publicConfig || dashboardConfig;

  const configuredFallback = String(languagesPayload?.default || FALLBACK_LOCALE);
  const fallbackLocale = availableLocales.some((item) => item.code === configuredFallback)
    ? configuredFallback
    : availableLocales[0].code;

  fallbackTranslations = await loadTranslationFile(fallbackLocale);

  const requestedLocale = savedLocale() || browserLocale() || fallbackLocale;
  currentLocale = normalizeLocale(requestedLocale);
  currentTranslations = currentLocale === fallbackLocale
    ? fallbackTranslations
    : await loadTranslationFile(currentLocale);

  populateLanguageSelect();
  applyStaticTranslations();
}

const UI_STORAGE_KEY = "project-language-dashboard-ui";

function loadUiState() {
  try {
    const parsed = JSON.parse(localStorage.getItem(UI_STORAGE_KEY) || "{}");
    return {
      openUnrealProjects: new Set(
        Array.isArray(parsed.openUnrealProjects)
          ? parsed.openUnrealProjects.map(String)
          : []
      ),
    };
  } catch {
    return { openUnrealProjects: new Set() };
  }
}

const uiState = loadUiState();

function saveUiState() {
  try {
    localStorage.setItem(
      UI_STORAGE_KEY,
      JSON.stringify({
        openUnrealProjects: [...uiState.openUnrealProjects],
      })
    );
  } catch {
    // Le dashboard continue de fonctionner si localStorage est indisponible.
  }
}

const state = {
  projects: [],
  status: null,
  versionInfo: null,
  versionCheckInProgress: false,
};

const $ = (id) => document.getElementById(id);

const els = {
  rootPath: $("rootPath"),
  projectCount: $("projectCount"),
  ignoredCount: $("ignoredCount"),
  watcherStatus: $("watcherStatus"),
  scanBanner: $("scanBanner"),
  scanText: $("scanText"),
  scanProgress: $("scanProgress"),
  projectGrid: $("projectGrid"),
  emptyState: $("emptyState"),
  ignoredList: $("ignoredList"),
  searchInput: $("searchInput"),
  sortSelect: $("sortSelect"),
  settingsDialog: $("settingsDialog"),
  settingsForm: $("settingsForm"),
  rootInput: $("rootInput"),
  settingsError: $("settingsError"),
  settingsBtn: $("settingsBtn"),
  emptySettingsBtn: $("emptySettingsBtn"),
  cancelSettings: $("cancelSettings"),
  rescanBtn: $("rescanBtn"),
  languageSelect: $("languageSelect"),
  versionStatus: $("versionStatus"),
  updateCheckBtn: $("updateCheckBtn"),
  footerMainText: $("footerMainText"),
  footerGithubLink: $("footerGithubLink"),
  footerPresentationLink: $("footerPresentationLink"),
};

function formatBytes(bytes) {
  const units = Array.isArray(t("byteUnits")) ? t("byteUnits") : ["B", "KB", "MB", "GB", "TB"];
  if (!bytes) return `0 ${units[0]}`;
  let value = bytes;
  let i = 0;
  while (value >= 1024 && i < units.length - 1) {
    value /= 1024;
    i++;
  }
  const digits = value >= 100 || i === 0 ? 0 : 1;
  return `${value.toFixed(digits)} ${units[i]}`;
}

function formatDate(value) {
  if (!value) return t("never");
  const d = new Date(value);
  if (Number.isNaN(d.getTime())) return value;
  return new Intl.DateTimeFormat(currentLocale, {
    dateStyle: "short",
    timeStyle: "short",
  }).format(d);
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function filteredProjects() {
  const query = els.searchInput.value.trim().toLocaleLowerCase(currentLocale);
  let items = [...state.projects];
  const source = $("sourceFilter").value;
  if (source) items = items.filter(p => (p.sources || []).includes(source));

  if (query) {
    items = items.filter((project) => {
      const haystack = [
        project.name,
        project.display_name,
        project.description,
        project.path,
        ...(project.languages || []).map((lang) => lang.name),
        ...(project.unreal_assets || []).map((asset) => asset.name),
      ].join(" ").toLocaleLowerCase(currentLocale);
      return haystack.includes(query);
    });
  }

  switch (els.sortSelect.value) {
    case "size":
      items.sort((a, b) => b.total_bytes - a.total_bytes);
      break;
    case "files":
      items.sort((a, b) => b.source_files - a.source_files);
      break;
    case "date":
      items.sort((a, b) =>
        String(b.last_scanned_at || "").localeCompare(String(a.last_scanned_at || ""))
      );
      break;
    default:
      items.sort((a, b) => (a.display_name || a.name).localeCompare(b.display_name || b.name, currentLocale, { sensitivity: "base" }));
  }

  return items;
}

function renderProjects() {
  const projects = filteredProjects();

  els.projectCount.textContent = String(state.projects.length);
  const renderCard = (project) => {
    const languageRows = (project.languages || []).slice(0, 12).map((lang) => {
      const color = languageColor(lang.name);
      return `
        <div class="language-row" style="--language-color:${color}">
          <span class="language-name" title="${escapeHtml(lang.name)}">${escapeHtml(lang.name)}</span>
          <span class="bar"><i style="width:${Math.max(1, lang.percent)}%"></i></span>
          <strong>${lang.percent.toFixed(1)}%</strong>
        </div>
      `;
    }).join("");

    const unrealAssets = project.unreal_assets || [];
    const unrealFileCount = unrealAssets.reduce(
      (sum, asset) => sum + Number(asset.count || 0),
      0
    );
    const unrealAssetRows = unrealAssets.slice(0, 16).map((asset) => {
      const color = unrealAssetColor(asset.name);
      return `
        <div class="asset-row" style="--asset-color:${color}">
          <span class="asset-name" title="${escapeHtml(asset.name)}">${escapeHtml(asset.name)}</span>
          <span class="asset-count">${Number(asset.count || 0).toLocaleString(currentLocale)}</span>
          <span class="asset-bar"><i style="width:${Math.max(1, asset.percent)}%"></i></span>
          <strong>${asset.percent.toFixed(1)}%</strong>
        </div>
      `;
    }).join("");

    const projectUiKey = String(project.id);
    const unrealOpen = uiState.openUnrealProjects.has(projectUiKey);

    const unrealDetails = unrealAssets.length ? `
      <details
        class="unreal-details"
        data-unreal-project="${escapeHtml(projectUiKey)}"
        ${unrealOpen ? "open" : ""}
      >
        <summary>
          <span>${escapeHtml(t("unrealAssetTypes"))}</span>
          <small>${unrealFileCount.toLocaleString(currentLocale)} ${escapeHtml(t("files"))} · ${unrealAssets.length} ${escapeHtml(t("types"))}</small>
        </summary>
        <div class="asset-list">
          ${unrealAssetRows}
        </div>
        <p class="asset-note">${escapeHtml(t("unrealDetectionNote"))}</p>
      </details>
    ` : "";

    return `
      <article class="project-card">
        ${project.banner_revision ? `<img class="project-banner" src="/api/projects/${Number(project.id)}/media/banner?v=${encodeURIComponent(project.banner_revision)}" alt="" loading="lazy">` : ""}
        <div class="project-head">
          <div>
            <h2 class="project-title">${project.icon_revision ? `<img class="project-icon" src="/api/projects/${Number(project.id)}/media/icon?v=${encodeURIComponent(project.icon_revision)}" alt="" loading="lazy">` : ""}<span>${escapeHtml(project.display_name || project.name)}</span></h2>
            <p class="path">${escapeHtml(project.path)}</p>
            ${project.description ? `<p class="project-description" style="white-space:pre-wrap;overflow-wrap:anywhere">${escapeHtml(project.description)}</p>` : ""}
          </div>
          <button class="small-button" data-rescan="${project.id}">↻</button>
        </div>

        <div class="meta">
          <span>${project.source_files.toLocaleString(currentLocale)} ${escapeHtml(t("analyzedFiles"))}</span>
          <span>${formatBytes(project.total_bytes)} ${escapeHtml(t("analyzedSize"))}</span>
          <span>${formatDate(project.last_scanned_at)}</span>
        </div>

        <div class="languages">
          ${languageRows || '<span class="hint">' + escapeHtml(t("noRecognizedFiles")) + "</span>"}
        </div>

        ${unrealDetails}

        ${project.scan_error ? `<p class="warning">${escapeHtml(project.scan_error)}</p>` : ""}
      </article>
    `;
  };
  els.projectGrid.innerHTML = window.renderProjectGroups(projects, renderCard);

  document.querySelectorAll("[data-rescan]").forEach((button) => {
    button.addEventListener("click", async () => {
      button.disabled = true;
      try {
        await fetch(`/api/projects/${button.dataset.rescan}/rescan`, { method: "POST" });
      } finally {
        setTimeout(() => { button.disabled = false; }, 1000);
      }
    });
  });

  document.querySelectorAll("[data-unreal-project]").forEach((details) => {
    details.addEventListener("toggle", () => {
      const projectId = String(details.dataset.unrealProject || "");
      if (!projectId) return;

      if (details.open) {
        uiState.openUnrealProjects.add(projectId);
      } else {
        uiState.openUnrealProjects.delete(projectId);
      }

      saveUiState();
    });
  });
}

function renderStatus() {
  const s = state.status || {};
  els.rootPath.textContent = s.root_path || t("notConfigured");
  els.watcherStatus.textContent = s.watcher_active ? t("active") : t("inactive");
  els.ignoredCount.textContent = String((s.ignored || []).length);

  const dockerMode = Boolean(s.docker_mode);
  els.settingsBtn.classList.toggle("hidden", dockerMode);
  els.emptySettingsBtn.classList.toggle("hidden", dockerMode);

  const scanning = Boolean(s.scanning);
  els.scanBanner.classList.toggle("hidden", !scanning);
  els.rescanBtn.disabled = scanning;

  if (scanning) {
    const total = Math.max(1, Number(s.scan_total || 0));
    const done = Number(s.scan_done || 0);
    els.scanText.textContent = `${done} / ${s.scan_total || 0}`;
    els.scanProgress.max = total;
    els.scanProgress.value = done;
  }

  const ignored = s.ignored || [];
  els.ignoredList.innerHTML = ignored.length
    ? ignored.map((name) => `<span class="chip">${escapeHtml(name)}</span>`).join("")
    : '<span class="hint">' + escapeHtml(t("noIgnoredFolders")) + "</span>";

  els.emptyState.classList.toggle(
    "hidden",
    Boolean(s.root_path) && state.projects.length > 0
  );
}

async function loadData() {
  const [statusResponse, projectsResponse, groups] = await Promise.all([
    fetch("/api/status"),
    fetch("/api/projects"),
    fetch("/api/groups").then(r => { if (!r.ok) throw new Error("Groups unavailable"); return r.json(); }),
  ]);

  window.projectGroups = groups;
  state.status = await statusResponse.json();
  state.projects = await projectsResponse.json();

  const filter = $("sourceFilter");
  const selected = filter.value;
  filter.replaceChildren(new Option(t("allSources"), ""), ...(state.status.sources || []).filter(x => x.enabled).map(x => new Option(x.path, x.path)));
  filter.value = [...filter.options].some(o => o.value === selected) ? selected : "";
  renderStatus();
  renderProjects();
}

function addSourceRow(source = {path: "", enabled: true}) {
  const row = document.createElement("div");
  row.className = "source-row";
  const enabled = document.createElement("input");
  enabled.type = "checkbox"; enabled.checked = source.enabled; enabled.setAttribute("aria-label", t("sourceEnabled"));
  const path = document.createElement("input");
  path.type = "text"; path.value = source.path; path.required = true; path.placeholder = "D:/"; path.setAttribute("aria-label", t("pathLabel"));
  const remove = document.createElement("button");
  remove.type = "button"; remove.className = "button secondary"; remove.textContent = t("removeSource"); remove.onclick = () => row.remove();
  const scan = document.createElement("button");
  scan.type = "button"; scan.className = "button secondary"; scan.textContent = t("scanSource");
  scan.disabled = !source.path || !source.enabled;
  scan.onclick = async () => {
    const r = await fetch("/api/rescan", {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({source:source.path})});
    const data = await r.json();
    if (!r.ok || !data.started) { els.settingsError.textContent = t(data.error_code || "scanBusy"); els.settingsError.classList.remove("hidden"); }
    else { els.settingsDialog.close(); await loadData(); }
  };
  const info = document.createElement("small");
  info.textContent = source.path ? (source.available === false ? t("sourceOffline") : source.watching ? t("active") : t("inactive")) : "";
  row.append(enabled,path,remove,scan,info); $("sourceRows").append(row);
}
function openSettings() {
  if (state.status?.docker_mode) return;
  $("sourceRows").replaceChildren();
  (state.status?.sources || []).forEach(addSourceRow);
  els.settingsError.classList.add("hidden");
  els.settingsDialog.showModal();
}
$("addSource").onclick = () => addSourceRow();
$("sourceFilter").onchange = renderProjects;
els.settingsBtn.addEventListener("click", openSettings);
els.emptySettingsBtn.addEventListener("click", openSettings);
els.cancelSettings.addEventListener("click", () => els.settingsDialog.close());
els.settingsForm.addEventListener("submit", async event => {
  event.preventDefault();
  els.settingsError.classList.add("hidden");
  const sources = [...$("sourceRows").children].map(row => ({path:row.children[1].value.trim(), enabled:row.children[0].checked}));
  try {
    const response = await fetch("/api/settings/sources", {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({sources})});
    const result = await response.json();
    if (!response.ok) throw new Error(result.error_code || "unknownError");
    els.settingsDialog.close(); await loadData();
  } catch (error) { els.settingsError.textContent = t(error.message); els.settingsError.classList.remove("hidden"); }
});

els.rescanBtn.addEventListener("click", async () => {
  await fetch("/api/rescan", { method: "POST" });
  await loadData();
});

els.languageSelect.addEventListener("change", async (event) => {
  try {
    await setLocale(event.target.value);
  } catch (error) {
    console.error(error);
  }
});

els.updateCheckBtn?.addEventListener("click", () => {
  checkForUpdates({ force: true }).catch(console.error);
});

els.searchInput.addEventListener("input", renderProjects);
els.sortSelect.addEventListener("change", renderProjects);

async function startDashboard() {
  await initializeI18n();
  await loadData();
  renderVersionStatus();
  checkForUpdates().catch(console.error);

  setInterval(() => {
    loadData().catch(console.error);
  }, 2000);

  setInterval(() => {
    checkForUpdates().catch(console.error);
  }, 6 * 60 * 60 * 1000);
}

startDashboard().catch((error) => {
  console.error("Dashboard startup failed", error);
});
