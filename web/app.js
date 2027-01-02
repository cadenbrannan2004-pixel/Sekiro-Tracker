const root = document.documentElement;

const statusEl = document.getElementById("status");

const PLAY_ICON = `<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M3 1.8v8.4L10 6z"/></svg>`;

const LOCK_ICON = `<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M3 5V3.8a3 3 0 0 1 6 0V5h.5v6h-7V5zm1.4 0h3.2V3.8a1.6 1.6 0 0 0-3.2 0z"/></svg>`;

const noticeEl = document.getElementById("notice");
let noticeLabel = null;
let beforeNotice = null;
noticeEl.addEventListener("focusin", (event) => { beforeNotice = event.relatedTarget; });
new ResizeObserver(() => {
  const { offsetHeight } = noticeEl;
  root.style.setProperty("--notice", offsetHeight ? `${offsetHeight + 24}px` : "0px");
  if (offsetHeight) document.activeElement.closest(".page *")?.scrollIntoView({ block: "nearest" });
}).observe(noticeEl);

function clearNotice() {
  noticeEl.innerHTML = "";
  noticeLabel = null;
}

function showNotice(label, { unknown, reason }) {
  const text = unknown
    ? `Couldn't confirm that ${label} was saved. ${reason} Check it before trying again.`
    : `Couldn't save ${label}. ${reason} Try again.`;
  showNoticeText(text);
  noticeLabel = label;
}

function showNoticeText(text) {
  noticeLabel = null;
  noticeEl.innerHTML = `<div class="status error"><span>${esc(text)}</span>` +
                       `<button type="button" class="video-close" aria-label="Dismiss message">×</button></div>`;
  noticeEl.querySelector("button").addEventListener("click", () => {
    clearNotice();
    (document.getElementById(beforeNotice?.id) || beforeNotice)?.focus();
  });
}

const REQUEST_TIMEOUT_MS = 10_000;
let syncAfterPoll = false;
let postsStarted = 0;

const POST_HEADERS = { "Content-Type": "application/json", "X-Tracker-Token": document.documentElement.dataset.token };

async function sendPost(url, payload) {
  try {
    const res = await fetch(url, {
      method: "POST",
      headers: POST_HEADERS,
      body: JSON.stringify(payload),
      signal: AbortSignal.timeout(REQUEST_TIMEOUT_MS),
    });
    const body = await (res.ok ? res.json() : res.json().catch(() => ({})));
    return { ok: res.ok, body, reason: body.error ? `${body.error}.` : "The tracker had a problem." };
  } catch (e) {
    syncAfterPoll = true;
    const reason = e.name === "TimeoutError" ? "The tracker took too long." : "The tracker isn't responding.";
    return { ok: false, unknown: true, body: {}, reason };
  }
}

let lastPost = Promise.resolve();

function post(url, payload) {
  postsStarted++;
  lastPost = lastPost.then(() => sendPost(url, payload));
  return lastPost;
}

async function save(label, url, payload) {
  const result = await post(url, payload);
  if (!result.ok) showNotice(label, result);
  else if (noticeLabel === label) clearNotice();
  return result;
}

const savedSettings = { ...root.dataset };
const latestEdit = {};
const applySetting = { selectedSlot: () => {} };

async function saveSetting(label, key, value) {
  const edit = latestEdit[key] = {};
  applySetting[key](value);
  const { ok } = await save(label, "/api/settings", { [key]: value });
  if (ok) savedSettings[key] = value;
  if (latestEdit[key] === edit) applySetting[key](savedSettings[key]);
}

function setData(key, value) {
  if (value === undefined) delete root.dataset[key];
  else root.dataset[key] = value;
}

const rowLabel = (input) => `the “${input.closest("label").querySelector("span").firstChild.textContent}” setting`;

const setting = (key, fallback) => root.dataset[key] ?? fallback;

for (const input of document.querySelectorAll("[data-setting]")) {
  const key = input.dataset.setting;
  const show = () => {
    const current = setting(key, input.dataset.default);
    if (input.type === "checkbox") input.checked = current === "on";
    else input.value = current;
  };
  show();
  applySetting[key] = (value) => {
    if (value === root.dataset[key]) return;
    setData(key, value);
    show();
    if (key === "refresh") poller.schedule();
    if (key === "textSize") {
      fitWindow();
      positionPlayer();
      input.scrollIntoView({ block: "nearest" });
    }
    if (["newHighlight", "hideCollected", "hideSpoilers"].includes(key)) renderAll();
  };
  input.addEventListener("change", () => {
    saveSetting(rowLabel(input), key, input.type === "checkbox" ? (input.checked ? "on" : "off") : input.value);
  });
}

const topbar = document.querySelector(".topbar");
new ResizeObserver(() => root.style.setProperty("--bar", `${topbar.offsetHeight}px`)).observe(topbar);

const isNarrow = () => innerWidth <= 9 * setting("textSize", "100");
let narrow = isNarrow();
const sidebar = document.getElementById("sidebar");
const sidebarToggle = document.getElementById("sidebar-toggle");

const sidebarOpen = () => (narrow ? root.classList.contains("nav-open") : setting("sidebar", "open") === "open");

function syncSidebar() {
  const open = sidebarOpen();
  sidebarToggle.setAttribute("aria-expanded", open);
  sidebarToggle.title = open ? "Hide sidebar" : "Show sidebar";
  document.querySelector(".page").inert = player.inert = open && narrow;
  if (!open && sidebar.contains(document.activeElement)) sidebarToggle.focus();
  positionPlayer();
}

function openMenu(open) {
  root.classList.toggle("nav-open", open);
  syncSidebar();
}

applySetting.sidebar = (value) => {
  setData("sidebar", value);
  syncSidebar();
};
sidebarToggle.addEventListener("click", () => {
  if (narrow) openMenu(!sidebarOpen());
  else saveSetting("the sidebar choice", "sidebar", sidebarOpen() ? "closed" : "open");
});
document.getElementById("scrim").addEventListener("click", () => openMenu(false));
document.addEventListener("keydown", (event) => {
  if (event.key !== "Escape") return;
  if (narrow && sidebarOpen()) openMenu(false);
  else if (openVideoKey) dismissVideo();
});
const skipLink = document.getElementById("skip-link");
skipLink.addEventListener("click", (event) => {
  event.preventDefault();
  openMenu(false);
  focusPage();
});
let lastFocused = null;
document.addEventListener("focusin", (event) => { lastFocused = event.target; });
function fitWindow() {
  if (narrow === isNarrow()) return;
  narrow = !narrow;
  root.classList.toggle("narrow", narrow);
  openMenu(false);
  if (document.activeElement === document.body && sidebar.contains(lastFocused)) sidebarToggle.focus({ preventScroll: true });
}
addEventListener("resize", fitWindow);

for (const id of ["beads-regions", "gourds-list", "tools-list", "skills-list", "texts-list", "ninjutsu-list", "boss-cards", "hidden-boss-cards"]) {
  document.getElementById(id).insertAdjacentHTML("afterend",
    `<p class="hidden-note">Everything here is done and hidden.</p>`);
}

const sectionToggles = [...document.querySelectorAll("[data-section-toggle]")];
savedSettings.hiddenSections = (root.dataset.hiddenSections || "").split(" ");

function showSections(hidden = []) {
  root.dataset.hiddenSections = hidden.join(" ");
  for (const input of sectionToggles) input.checked = !hidden.includes(input.dataset.sectionToggle);
}

showSections(savedSettings.hiddenSections);
applySetting.hiddenSections = (hidden) => {
  showSections(hidden);
  showPage();
};
for (const input of sectionToggles) {
  input.addEventListener("change", () => {
    const hidden = sectionToggles.filter((i) => !i.checked).map((i) => i.dataset.sectionToggle);
    saveSetting("your choice of pages", "hiddenSections", hidden);
  });
}

const sidebarPages = new Map([...sidebar.querySelectorAll("li")].map((li) => [li.querySelector("a").hash.slice(2), li]));
const settingsLink = sidebarPages.get("settings");
sidebarPages.delete("settings");
const normalOrder = [...sidebarPages.keys()];
const pageList = document.getElementById("page-list");
const pageRow = (name) => pageList.querySelector(`[data-page-row="${name}"]`);
const pageName = (name) => pageRow(name).querySelector("span").textContent;
const normalOrderButton = document.getElementById("normal-order");
const orderStatus = document.getElementById("order-status");
let pageOrder = normalOrder;
savedSettings.pageOrder = (root.dataset.pageOrder || "").split(" ");

for (const name of normalOrder) {
  const buttons = document.createElement("div");
  buttons.className = "move-buttons";
  buttons.innerHTML = [["up", -1, "↑"], ["down", 1, "↓"]].map(([way, step, arrow]) =>
    `<button type="button" class="button plain" data-step="${step}" aria-label="Move ${esc(pageName(name))} ${way}">${arrow}</button>`).join("");
  buttons.addEventListener("click", (event) => {
    const button = event.target.closest("button");
    if (button) movePage(name, Number(button.dataset.step), button);
  });
  pageRow(name).prepend(buttons);
}

function showOrder(saved = []) {
  const focused = document.activeElement;
  const order = fullOrder(saved, normalOrder);
  if (order.join() !== pageOrder.join()) {
    orderStatus.textContent = "";
    for (const name of order) {
      settingsLink.before(sidebarPages.get(name));
      pageList.append(pageRow(name));
    }
    if (document.activeElement !== focused) focused.focus({ preventScroll: true });
  }
  pageOrder = order;
  order.forEach((name, i) => {
    const [up, down] = pageRow(name).querySelectorAll(".move-buttons button");
    up.setAttribute("aria-disabled", i === 0);
    down.setAttribute("aria-disabled", i === order.length - 1);
  });
  normalOrderButton.setAttribute("aria-disabled", order.join() === normalOrder.join());
}

const saveOrder = (order) => saveSetting("the page order", "pageOrder", order.join() === normalOrder.join() ? [] : order);

function movePage(name, step, button) {
  button.focus();
  const to = pageOrder.indexOf(name) + step;
  if (!pageOrder[to]) return;
  const order = pageOrder.filter((other) => other !== name);
  order.splice(to, 0, name);
  saveOrder(order);
  button.scrollIntoView({ block: "nearest" });
  orderStatus.textContent = `${pageName(name)} is now ${to + 1} of ${order.length}.`;
}

showOrder(savedSettings.pageOrder);
applySetting.pageOrder = showOrder;
normalOrderButton.addEventListener("click", () => {
  if (normalOrderButton.ariaDisabled === "true") return;
  saveOrder(normalOrder);
  orderStatus.textContent = "The pages are back in the normal order.";
});

const pathInput = document.getElementById("save-path");
const pathForm = document.getElementById("save-path-form");
const chooseButton = document.getElementById("choose-save");
const findButton = document.getElementById("find-save");
const saveWhere = document.getElementById("save-where");
const pickerWait = 400;
let canPickSave = null;
let choosingSave = false;

function showSaveMessage(text = "", cls = "") {
  for (const line of document.querySelectorAll(".save-message")) {
    line.textContent = text;
    line.className = `path-message save-message ${cls}`;
  }
}

function showSaveInfo(info) {
  const path = info.savePath || info.detectedSavePath;
  const found = path ? "Using the save the tracker found." : "No Sekiro save was found.";
  setText("save-used", info.savePath ? "Using the save you chose." : found);
  saveWhere.hidden = !path;
  saveWhere.querySelector("p").textContent = path;
  canPickSave = info.canPickSave;
  chooseButton.hidden = !canPickSave;
  pathForm.hidden = canPickSave;
  for (const button of [backUpButton, restoreButton]) button.hidden = !canPickSave;
  undoButton.hidden = !info.canUndoRestore;
  document.getElementById("backup-browser").hidden = canPickSave;
  const hadFocus = document.activeElement === findButton;
  findButton.hidden = !info.savePath;
  if (hadFocus && findButton.hidden) (canPickSave ? chooseButton : pathInput).focus();
}

const loadSaveInfo = () => fetch("/api/settings").then((res) => res.json()).then(showSaveInfo).catch(() => {});

const firstSaveInfo = loadSaveInfo();

async function finishSave({ ok, unknown, reason }) {
  resetPickups();
  if (ok) showSaveMessage("Saved. Your progress will update in a moment.", "ok");
  else showSaveMessage(unknown ? `Couldn't confirm the change. ${reason}` : `${reason} Nothing was changed.`, "error");
  await loadSaveInfo();
  if (ok) setTimeout(poller.refresh, 1500);
}

async function useSave(savePath) {
  resetPickups();
  showSaveMessage();
  const result = await post("/api/settings", { savePath });
  if (result.ok) pathInput.value = "";
  await finishSave(result);
}

const readPicker = () => fetch("/api/save-picker", { signal: AbortSignal.timeout(REQUEST_TIMEOUT_MS) })
  .then(async (res) => ({ ok: res.ok, body: await res.json() }))
  .catch(() => ({ ok: false, unknown: true, reason: "The tracker isn't responding." }));

async function chooseSave() {
  if (choosingSave) return;
  choosingSave = true;
  resetPickups();
  showSaveMessage();
  const result = await useFileWindow("/api/save-picker", {});
  if (!result.ok || result.body.saved) await finishSave(result);
}

async function useFileWindow(url, payload) {
  choosingSave = true;
  let result = await post(url, payload);
  while (result.ok && result.body.open) {
    await new Promise((resolve) => setTimeout(resolve, pickerWait));
    result = await readPicker();
  }
  choosingSave = false;
  return result.ok && result.body.error ? { ok: false, reason: `${result.body.error}.` } : result;
}

const recovery = Number(root.dataset.recovery);
const backUpButton = document.getElementById("back-up");
const restoreButton = document.getElementById("restore");
const undoButton = document.getElementById("undo-restore");
const backupMessage = document.getElementById("backup-message");

function showBackupMessage(text = "", cls = "") {
  backupMessage.textContent = text;
  backupMessage.className = `path-message ${cls}`;
}

function showBackupError({ unknown, reason }) {
  showBackupMessage(unknown ? `Couldn't confirm the change. ${reason}` : reason, "error");
  loadSaveInfo();
  poller.refresh();
}

async function changeAll(step, done) {
  const result = await post("/api/restore", { step, recovery });
  if (!result.ok) {
    showBackupError(result);
    return;
  }
  reloadWith(done);
}

function reloadWith(text) {
  sessionStorage.setItem("backupDone", text);
  location.reload();
}

backUpButton.addEventListener("click", async () => {
  if (choosingSave) return;
  showBackupMessage();
  const result = await useFileWindow("/api/backup", { step: "save", recovery });
  if (!result.ok) showBackupError(result);
  else if (result.body.saved) showBackupMessage("Backed up.", "ok");
});
restoreButton.addEventListener("click", async () => {
  if (choosingSave) return;
  showBackupMessage();
  const result = await useFileWindow("/api/backup", { step: "choose", recovery });
  if (!result.ok) showBackupError(result);
  else if (result.body.saved && confirm("Replace your names, ticks and settings?")) await changeAll("restore", "Restored.");
});
undoButton.addEventListener("click", () => {
  if (!choosingSave && confirm("Undo the restore? Anything you changed since then is lost.")) changeAll("undo", "The restore was undone.");
});
if (sessionStorage.getItem("backupDone")) {
  showBackupMessage(sessionStorage.getItem("backupDone"), "ok");
  if (location.hash !== "#/settings") showNoticeText(sessionStorage.getItem("backupDone"));
  sessionStorage.removeItem("backupDone");
  firstSaveInfo.then(() => [undoButton, restoreButton, backupMessage].find((el) => el.checkVisibility())?.focus());
}

chooseButton.addEventListener("click", chooseSave);
findButton.addEventListener("click", () => useSave(""));
pathForm.addEventListener("submit", (event) => {
  event.preventDefault();
  if (pathInput.value.trim()) useSave(pathInput.value);
});

document.getElementById("reset-settings").addEventListener("click", async () => {
  if (!confirm("Reset all settings? Save names and checklists are kept.")) return;
  const { ok } = await save("the settings reset", "/api/settings/reset", {});
  if (ok) location.reload();
});

const themeSwitch = document.getElementById("theme-toggle");
applySetting.theme = (theme) => {
  setData("theme", theme);
  themeSwitch.checked = theme === "dark";
};
applySetting.theme(root.dataset.theme);
themeSwitch.addEventListener("change", () => {
  saveSetting(rowLabel(themeSwitch), "theme", themeSwitch.checked ? "dark" : "light");
});

function setStatus(text, cls, age = "") {
  setText("status-text", text);
  setText("status-age", age);
  statusEl.className = `status ${cls || ""}`;
}

function esc(text) {
  return String(text ?? "").replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
}

function markFor(value) {
  if (value === true) return "yes";
  if (value === false) return "no";
  return "unknown";
}

const spoilers = createSpoilers();
const { isHidden } = spoilers;

const SHOW_IT = "Click to show it";
const SHOW_ENDING = `${SHOW_IT}. Its steps name bosses and areas.`;
const HIDDEN_WARNING = { label: "Hidden warning", help: `You could miss something. ${SHOW_IT}.` };

function cover(key, label, html, help = SHOW_IT) {
  if (isHidden(key)) return `<button type="button" class="spoiler" data-spoiler="${esc(key)}" title="${help}">${label}</button>`;
  return spoilers.wasShown(key) ? `<span data-shown="${esc(key)}" tabindex="-1">${html}</span>` : html;
}

const shownMark = (key) => spoilers.wasShown(key) ? ` data-shown="${esc(key)}"` : "";
const coverArea = (name) => cover(areaKey(name), "Hidden area", esc(name));
const coverText = (text, label = "Hidden tip") => cover(`text:${text}`, label, esc(text));

function readSpoilers() {
  const character = characterIn(selectedSlot);
  const ticked = new Set(character?.endings);
  const done = endings.filter((ending) => isLocked(ending) || ending.requirements.every((req) => ticked.has(req.id))).map(({ id }) => id);
  spoilers.update(setting("hideSpoilers", "off") === "on",
    reachedKeys(lastData?.slots?.[selectedSlot], lastData?.bosses, [...done, ...(lastData?.endings_completed ?? [])]));
}

const pageTips = [...document.querySelectorAll('.page details[data-warning^="tip-"]')].map((tip) => {
  const button = document.createElement("button");
  const { label, help } = "canMiss" in tip.dataset ? HIDDEN_WARNING : { label: "Hidden tip", help: SHOW_IT };
  Object.assign(button, { type: "button", className: "spoiler", title: help, textContent: label });
  button.classList.toggle("warning", "canMiss" in tip.dataset);
  button.dataset.spoiler = `text:${tip.textContent}`;
  tip.before(button);
  return { tip, button };
});

function coverPageTips() {
  for (const { tip, button } of pageTips) {
    const key = button.dataset.spoiler;
    tip.hidden = isHidden(key);
    button.hidden = !tip.hidden;
    if (spoilers.wasShown(key)) tip.dataset.shown = key;
  }
}

function nameSpoilers() {
  const counts = {};
  for (const el of document.querySelectorAll(".spoiler, span[data-shown]")) {
    const { spoiler, shown } = el.dataset;
    const name = `${spoiler ? "spoiler" : "shown"}-${el.closest("[data-page]").dataset.page}-${spoiler ?? shown}`;
    counts[name] = (counts[name] ?? 0) + 1;
    el.id = `${name}-${counts[name]}`;
  }
}

document.addEventListener("click", (event) => {
  const button = event.target.closest("[data-spoiler]");
  if (!button) return;
  const key = button.dataset.spoiler;
  button.blur();
  spoilers.show(key);
  renderAll();
  const shown = [...document.querySelectorAll(`[data-shown="${CSS.escape(key)}"]`)].find((el) => el.checkVisibility());
  if (!shown) return;
  if (shown.matches("details")) shown.open = true;
  (shown.querySelector("summary") ?? shown).focus({ preventScroll: true });
});

const MARK_LABELS = { yes: "Collected", no: "Not yet", unknown: "Unknown" };

const linksFor = (key) => LINKS[key] || {};

function picturesLink(key, name) {
  const url = linksFor(key).pictures;
  if (!url) return "";
  const site = url.includes("fextralife") ? "Fextralife" : "Gamepressure";
  return `<a class="pictures" href="${esc(url)}" target="_blank" rel="noopener" id="${esc(`pictures-${key}`)}" title="Opens ${site} in your browser" ` +
         `aria-label="${esc(`See pictures: ${name}. Opens ${site} in your browser`)}">See pictures <span aria-hidden="true">↗</span></a>`;
}

function guideLinks(key, name, label) {
  const { video } = linksFor(key);
  const inPlayer = video && setting("videos", "inline") === "inline";
  return videoLink(video, false, key, name, label) + (inPlayer ? "" : picturesLink(key, name));
}

function videoLink(url, keepSpace, key, name, label = "") {
  if (!url || !url.startsWith("https://")) {
    return keepSpace ? `<span class="video placeholder" aria-hidden="true"></span>` : "";
  }
  return `<a class="${label ? "guide" : "video"}" href="${esc(url)}" target="_blank" rel="noopener" id="${esc(`video-${key}`)}" data-video-key="${esc(key)}" data-name="${esc(name)}" title="Watch video" aria-label="${esc(`Watch video: ${name}`)}">${PLAY_ICON}${label}</a>`;
}

const player = document.createElement("div");
player.id = "video-player";
player.hidden = true;
player.setAttribute("role", "region");
player.setAttribute("aria-label", "Video guide");
player.innerHTML = `<div class="video-bar"><a class="video-external" target="_blank" rel="noopener">Open on YouTube</a><span class="video-pictures"></span>` +
                   `<button type="button" class="video-close" aria-label="Close video">×</button></div>` +
                   `<iframe title="Video guide" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe><span class="video-end" tabindex="0"></span>`;
document.body.appendChild(player);
const playerFrame = player.querySelector("iframe");
let openVideoKey = null;

function embedUrl(url, autoplay = true) {
  let u;
  try { u = new URL(url); } catch (e) { return null; }
  const id = u.hostname === "youtu.be" ? u.pathname.slice(1) : null;
  if (!id || !/^[\w-]+$/.test(id)) return null;
  const start = parseInt(u.searchParams.get("t"), 10) || 0;
  return `https://www.youtube-nocookie.com/embed/${id}?${autoplay ? "autoplay=1&" : ""}rel=0` + (start ? `&start=${start}` : "");
}

function slideVideo(slot, closing) {
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return null;
  const open = { height: `${slot.scrollHeight}px`, marginTop: "6px", marginBottom: "12px" };
  const shut = { height: "0px", marginTop: "0px", marginBottom: "0px" };
  const shown = { clipPath: "inset(0 0 0 0)" };
  const hidden = { clipPath: "inset(0 0 100% 0)" };
  const timing = { duration: 280, easing: "cubic-bezier(0.2, 0.8, 0.2, 1)" };
  const anim = slot.animate(closing ? [open, shut] : [shut, open], timing);
  player.animate(closing ? [shown, hidden] : [hidden, shown], timing);
  const follow = () => { positionPlayer(); if (anim.playState === "running") requestAnimationFrame(follow); };
  requestAnimationFrame(follow);
  return anim;
}

function closeVideo(animate = false) {
  const slot = document.querySelector(".video-slot");
  openVideoKey = null;
  document.querySelector("a.playing")?.classList.remove("playing");
  const finish = () => {
    if (openVideoKey) return;
    playerFrame.src = "about:blank";
    player.hidden = true;
    placeVideo();
    if (document.activeElement.matches("a[data-video-key]")) document.activeElement.scrollIntoView({ block: "nearest" });
  };
  const anim = animate && slot ? slideVideo(slot, true) : null;
  if (anim) anim.finished.then(finish, () => {});
  else finish();
}

function positionPlayer() {
  const slot = document.querySelector(".video-slot");
  if (!slot) return;
  const r = slot.getBoundingClientRect();
  const zoom = root.currentCSSZoom ?? 1;
  Object.assign(player.style, {
    top: `${(r.top + scrollY) / zoom}px`, left: `${(r.left + scrollX) / zoom}px`, width: `${r.width / zoom}px`, height: `${slot.scrollHeight}px`,
  });
}

function placeVideo(animate = false) {
  document.querySelector(".video-slot")?.remove();
  if (!openVideoKey) return;
  const link = document.querySelector(`a[data-video-key="${CSS.escape(openVideoKey)}"]`);
  if (!link?.checkVisibility()) { closeVideo(); return; }
  link.classList.add("playing");
  const after = link.closest("li") || link;
  const slot = document.createElement(after.tagName === "LI" ? "li" : "div");
  slot.className = "video-slot";
  slot.innerHTML = `<div class="video-slot-bar"></div><div class="video-slot-frame"></div>`;
  after.after(slot);
  player.querySelector(".video-end").tabIndex = videoStops().next ? 0 : -1;
  positionPlayer();
  if (!animate) return;
  const show = () => document.querySelector(".video-slot")?.scrollIntoView({ block: "nearest" });
  const anim = slideVideo(slot, false);
  if (anim) anim.finished.then(show, () => {});
  else show();
}

document.addEventListener("click", (event) => {
  const link = event.target.closest("a[data-video-key]");
  if (!link || event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey) return;
  if (setting("videos", "inline") === "youtube") return;
  const src = embedUrl(link.href);
  if (!src) return;
  event.preventDefault();
  if (link.dataset.videoKey === openVideoKey) { closeVideo(true); return; }
  document.querySelector("a.playing")?.classList.remove("playing");
  openVideoKey = link.dataset.videoKey;
  playerFrame.src = src;
  player.querySelector(".video-external").href = link.href;
  const pictures = player.querySelector(".video-pictures");
  pictures.innerHTML = picturesLink(openVideoKey, link.dataset.name);
  pictures.firstChild?.removeAttribute("id");
  player.hidden = false;
  placeVideo(true);
  if (event.detail === 0) player.querySelector(".video-close").focus();
});
document.addEventListener("toggle", () => {
  if (openVideoKey && !document.querySelector("a.playing")?.checkVisibility()) closeVideo();
}, true);

function dismissVideo() {
  document.querySelector("a.playing")?.focus();
  closeVideo(true);
}

player.querySelector(".video-close").addEventListener("click", dismissVideo);

function videoStops() {
  const stops = [...document.querySelectorAll(".page :is(a, button, input, select, summary)")]
    .filter((el) => el.checkVisibility() && !el.disabled && el.tabIndex >= 0);
  const link = document.querySelector("a.playing");
  return { link, next: stops[stops.indexOf(link) + 1], last: stops.at(-1) };
}

player.querySelector(".video-end").addEventListener("focus", () => videoStops().next?.focus());
document.addEventListener("keydown", (event) => {
  if (event.key !== "Tab" || !openVideoKey || player.inert) return;
  const { link, next, last } = videoStops();
  const first = player.querySelector(".video-external");
  const jumps = event.shiftKey
    ? [[first, link], [next, player.querySelector(".video-close")], [next && skipLink, last]]
    : [[link, first]];
  const jump = jumps.find(([from]) => from === document.activeElement);
  if (jump) {
    event.preventDefault();
    jump[1].focus();
  } else if (next && !event.shiftKey && document.activeElement === last) {
    player.inert = true;
    setTimeout(syncSidebar);
  }
});
new ResizeObserver(positionPlayer).observe(document.body);
addEventListener("resize", positionPlayer);

const historyBySlot = {};
const newHistory = () => ({ seen: new Set(), missing: new Set() });
let slotHistory = newHistory();
const newSince = {};
const HIGHLIGHT_MS = { "1m": 60_000, "5m": 300_000 };

function markNew(li, key, collected) {
  li.id = `item-${key}`;
  const { seen, missing } = slotHistory;
  if (collected === false) missing.add(key);
  if (collected !== true || seen.has(key)) return;
  const mode = setting("newHighlight", "seen");
  if (!missing.has(key) || mode === "off") { seen.add(key); return; }
  const id = `${selectedSlot}:${key}`;
  if (!li.closest("[data-page][hidden]")) newSince[id] ??= Date.now();
  if (Date.now() - newSince[id] > HIGHLIGHT_MS[mode]) { seen.add(key); return; }
  li.classList.add("new");
  const clear = () => { seen.add(key); li.classList.replace("new", "just-seen"); };
  li.addEventListener("pointerenter", clear, { once: true });
  li.addEventListener("focusin", clear, { once: true });
}

function upgradeMeter({ have, total }) {
  if (have === null) return `<span class="upgrade"><span class="upgrade-count">Unknown</span></span>`;
  const pct = total ? (have / total) * 100 : 0;
  return `<span class="upgrade${have === total ? " done" : ""}" title="${have} of ${total} upgrades">` +
         `<span class="upgrade-track"><span class="upgrade-fill" style="width:${pct}%"></span></span>` +
         `<span class="upgrade-count">${have}/${total}</span></span>`;
}

function renderChecklist(listEl, rows, { tag, videos, group = listEl.id, kind } = {}) {
  listEl.innerHTML = "";
  for (const row of rows) {
    const li = document.createElement("li");
    const mark = markFor(row.collected);
    li.className = mark;
    if (row.upgrades && row.upgrades.have !== null && row.upgrades.have < row.upgrades.total) li.classList.add("upgrading");
    const area = areaKey(row.region);
    const inHiddenArea = tag === "region" && isHidden(area);
    const ownKey = `text:${row.name}`;
    const key = inHiddenArea || (tag === "region" && spoilers.wasShown(area) && !isHidden(ownKey)) ? area : ownKey;
    const hidden = kind && row.collected !== true && isHidden(key);
    const name = esc(row.name || "(unnamed)");
    let tagHtml = "";
    if (tag === "source" && row.source) tagHtml = `<span class="source">${esc(row.source)}</span>`;
    if (tag === "region" && row.region && !hidden) tagHtml = `<span class="region-tag">${esc(row.region)}</span>`;
    li.innerHTML = `<span class="mark ${mark}" role="img" aria-label="${MARK_LABELS[mark]}"></span>` +
                    `<span class="item-name">${kind && row.collected !== true ? cover(key, `Hidden ${inHiddenArea ? "area" : kind}`, name) : name}</span>` +
                    tagHtml +
                    (row.upgrades ? upgradeMeter(row.upgrades) : "") +
                    (videos ? videoLink(hidden ? "" : row.video, true, `${group}:${row.name}`, row.name) : "");
    listEl.appendChild(li);
    markNew(li, `${group}:${row.name}`, row.collected);
  }
  return rows.filter((r) => r.collected === true).length;
}

function tally(rows) {
  const count = (mark) => rows.filter((r) => markFor(r.collected) === mark).length;
  return { done: count("yes"), left: count("no"), unknown: count("unknown"), total: rows.length };
}

function remainingText({ done, left, unknown, total }) {
  if (done === total) return "Complete";
  if (unknown === total) return "Unknown";
  return [left && `${left} left`, unknown && `${unknown} unknown`].filter(Boolean).join(" · ");
}

const countText = (rows) => remainingText(tally(rows));

function showTotal(id, html, done, unknown) {
  for (const total of document.querySelectorAll(`[data-total="${id}"]`)) {
    total.querySelector(".stat-value").innerHTML = html;
    total.querySelector(".bar-fill").style.width = done;
    total.querySelector(".bar-track").style.setProperty("--unknown", unknown);
  }
}

function renderTotal(id, rows) {
  const counts = tally(rows);
  const { done, unknown, total } = counts;
  const percent = (n) => `${total ? (n / total) * 100 : 0}%`;
  const html = `${total && unknown === total ? "–" : done}<small> / ${total}</small>` +
    ` <span class="stat-left">${remainingText(counts)}</span>`;
  showTotal(id, html, percent(done), percent(unknown));
}

const normalizeRegion = (name) => (name || "Other").replace(/\s+/g, " ").trim();

function renderRegions(container, beads) {
  const groups = new Map();
  for (const bead of beads) {
    const region = normalizeRegion(bead.region);
    if (!groups.has(region)) groups.set(region, []);
    groups.get(region).push(bead);
  }
  const regions = [...groups.keys()];

  const hide = setting("hideCollected", "off") === "on";
  const size = (region) => {
    if (isHidden(areaKey(region))) return 2;
    const shown = groups.get(region).filter((bead) => !hide || bead.collected !== true).length;
    return shown && shown + 2;
  };
  const half = regions.reduce((sum, region) => sum + size(region), 0) / 2;
  let above = 0;

  container.innerHTML = "<div></div><div></div>";
  for (const region of regions) {
    const rows = groups.get(region);
    const column = container.children[above + size(region) / 2 <= half ? 0 : 1];
    above += size(region);
    const block = document.createElement("div");
    block.className = "region";
    block.innerHTML = `<h3><span>${coverArea(region)}</span><span class="count"></span></h3><ul class="checklist"></ul>`;
    column.appendChild(block);
    const regionDone = isHidden(areaKey(region)) ? 0 : renderChecklist(block.querySelector("ul"), rows, { kind: "bead", tag: "source", videos: true, group: `beads:${region}` });
    block.querySelector(".count").textContent = countText(rows);
    block.classList.toggle("complete", regionDone === rows.length);
  }
}

const materialKey = (name) => name.toLowerCase().replaceAll(" ", "-");

const laterText = (label, after) => !after ? label : isHidden(`text:${after}`) ? "Opens later" : `${label} ${after}`;
const statusText = (place) => place.status === "later" ? laterText(FOUND_STATUS.later.label, place.after) : placeStatus(place);

function placeItem(place, sharedStatus) {
  const { name, hint, dive, found, total, status } = place;
  const done = status === "found";
  const text = `${esc(name)}${hint && !done ? `<small>${esc(hint)}</small>` : ""}`;
  const tags = [
    dive && !done && "Needs diving",
    found && !done ? `${found} of ${total} found` : total > 1 && `${total} here`,
    status && !sharedStatus && statusText(place),
  ].filter(Boolean);
  const { label, mark } = found && !done ? { label: "Partly found", mark: "part" } : FOUND_STATUS[status] || {};
  return `<li class="${status || ""}">` +
    (status ? `<span class="mark ${mark}" role="img" aria-label="${esc(label)}"></span>` : "") +
    `<span class="place">${done ? text : cover(`text:${name} ${hint}`, "Hidden place", text)}</span>` +
    tags.map((tag) => `<span class="region-tag">${esc(tag)}</span>`).join("") + `</li>`;
}

function placeArea(key, { name, places }, tracked) {
  const left = places.filter((p) => p.status !== "found");
  const statuses = new Set(tracked ? left.map(statusText) : []);
  const { text, mark } = tracked ? foundText(places) : { text: `${sumOf(places, (p) => p.total)} here` };
  const allUnknown = mark === "unknown";
  const shared = statuses.size === 1 && (left.length > 1 || allUnknown) ? [...statuses][0] : "";
  const closed = tracked && left.length && left.length === places.length && mark === "no" && left.every((p) => p.status === "closed");
  const id = esc(`places-${key}-${materialKey(name)}`);
  const area = areaKey(name);
  const count = esc(text[0].toUpperCase() + text.slice(1));
  if (isHidden(area)) {
    return `<li>${tracked ? `<span class="mark ${closed ? "closed" : mark}" aria-hidden="true"></span>` : ""}` +
      `<span>${cover(area, "Hidden area")} <span class="region-tag">${count}</span></span></li>`;
  }
  return `<li class="${tracked && !left.length ? "found" : ""}">` +
    (tracked ? `<span class="mark ${closed ? "closed" : mark}" aria-hidden="true"></span>` : "") +
    `<details class="area" data-warning="${id}"><summary id="${id}"${shownMark(area)}>${esc(name)} ` +
    `<span class="region-tag">${count}${shared && !allUnknown ? ` · ${esc(shared)}` : ""}</span></summary>` +
    `<ul>${places.map((place) => placeItem(place, shared)).join("")}</ul></details></li>`;
}

function runSummary(run, account, ng) {
  return `<p class="run-found"><b>This run:</b> ${esc(runText(run))}</p>` +
    (pickupsReset(run, account, ng) ? `<p class="held-note">This list starts over in New Game+.</p>` : "") +
    (run.found === run.total ? `<p class="held-note all-found">Everything here is done and hidden.</p>` : "");
}

function goodToKnow(name, info, account) {
  const notes = [
    info.context,
    "The total counts every character the tracker has seen, including what they spent.",
    account?.at_least && "The total may be higher, because the tracker can't see what happened while it was closed or not installed.",
    ...(info.run?.notes || []),
  ].filter(Boolean);
  return `<details class="warning" data-warning="${esc(`notes:${name}`)}">` +
    `<summary id="${esc(`notes-${name}`)}" aria-label="${esc(`Good to know: ${name}`)}">Good to know</summary>` +
    `<ul>${notes.map((note) => `<li>${coverText(note)}</li>`).join("")}</ul></details>`;
}

function materialCard(name, { info, account, ng, guide }) {
  const key = materialKey(name);
  const recorded = account && (account.total || !account.saved);
  const stats = [
    (info || recorded) && ["Collected", "Whole account", accountText(account)],
    info && ["Held now", "This character", info.have ?? "Unknown"],
    info?.needed && ["For all upgrades", "This character", neededText(info)],
  ].filter(Boolean);
  const areas = info ? info.run?.areas : guide;
  return `<li><div class="held-head">${itemPicture(key)}` +
    `<h4 id="material-${esc(key)}" tabindex="-1">${esc(name)}</h4>${info ? guideLinks(`item:${info.id}`, name) : ""}</div>` +
    (stats.length ? `<dl class="held-stats">${stats.map(([label, scope, value]) =>
      `<div><dt>${label}<small>${scope}</small></dt><dd>${esc(value)}</dd></div>`).join("")}</dl>` : "") +
    (account && !account.saved
      ? `<p class="held-note record-warning">The tracker can't use its saved totals, so this may be too low.</p>` : "") +
    (!info && recorded ? `<p class="held-note">No characters in this save.</p>` : "") +
    (info?.run ? runSummary(info.run, account, ng) : "") +
    (areas ? `<ul class="place-areas">${areas.map((area) => placeArea(key, area, Boolean(info))).join("")}</ul>` : "") +
    (info ? goodToKnow(name, info, account) : "") + `</li>`;
}

const hasAccountTotals = () => Object.values(lastData?.account_materials || {}).some((a) => a.total || !a.saved);

function renderAccountOnly(listEl, materials = {}) {
  const guides = farming?.places || {};
  const names = Object.keys(farming ? guides : materials).filter((name) => farming || materials[name].total || !materials[name].saved);
  listEl.innerHTML = names.map((name) => materialCard(name, { account: materials[name], guide: guides[name] })).join("");
}

function renderQuantities(textsEl, listEl, ninjutsuEl, quantities, materials, ng) {
  const entries = Object.entries(quantities);
  const checkRows = (group) => entries
    .filter(([, info]) => info.checkbox && (info.group || "") === group)
    .map(([name, info]) => ({ name, collected: info.complete, video: info.video || linksFor(`item:${info.id}`).video }));
  renderChecklist(textsEl, checkRows(""), { videos: true, kind: "text" });
  const ninjutsuRows = checkRows("ninjutsu");
  renderChecklist(ninjutsuEl, ninjutsuRows, { videos: true, kind: "ninjutsu" });
  document.getElementById("ninjutsu-count").textContent = countText(ninjutsuRows);

  listEl.innerHTML = entries.filter(([, info]) => !info.checkbox)
    .map(([name, info]) => materialCard(name, { info, account: materials[name], ng })).join("");
}

function statusItem(name, { label, mark, id, noun }, kind, links = "") {
  return `<li class="${kind}"${id ? ` id="${esc(id)}"` : ""}><span class="mark ${mark}" aria-hidden="true"></span>` +
         `<span>${noun && mark !== "yes" ? coverText(name, `Hidden ${noun}`) : esc(name)}</span> <span class="region-tag">${esc(label)}</span>${links}</li>`;
}

function warningDetails(key, name, warning, links = "", canMiss = true) {
  if (!warning) return "";
  const spoiler = `text:${warning.summary} ${warning.detail}`;
  if (isHidden(spoiler)) {
    return canMiss ? `<div class="warning">${cover(spoiler, HIDDEN_WARNING.label, "", HIDDEN_WARNING.help)}</div>` : cover(spoiler, "Hidden tip");
  }
  return `<details class="warning" data-warning="${esc(key)}"${shownMark(spoiler)}>` +
         `<summary id="${esc(`warning-${key}`)}" aria-label="${esc(`${warning.summary}: ${name}`)}">${esc(warning.summary)}</summary>` +
         `<p>${esc(warning.detail)}</p>${links && `<div class="opened-links">${links}</div>`}</details>`;
}

const openWarnings = new Set();

function keepOpenAndFocused(container, render) {
  for (const { open, dataset } of container.querySelectorAll("details")) {
    if (open) openWarnings.add(dataset.warning);
    else openWarnings.delete(dataset.warning);
  }
  const focusedId = container.contains(document.activeElement) ? document.activeElement.id : "";
  const top = scrollY;
  render();
  nameSpoilers();
  for (const details of container.querySelectorAll("details")) details.open = openWarnings.has(details.dataset.warning);
  if (scrollY !== top) scrollTo(0, top);
  if (!focusedId) return;
  const focused = document.getElementById(focusedId);
  if (focused && !focused.disabled && focused.checkVisibility()) focused.focus({ preventScroll: true });
  else focusPage();
}

const TROPHY_ICON = `<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M3 1h6v1.5h2V4a2.5 2.5 0 0 1-2.2 2.5A3 3 0 0 1 6.8 8.4V10H8.5v1h-5v-1h1.7V8.4a3 3 0 0 1-2-1.9A2.5 2.5 0 0 1 1 4V2.5h2zm-1 2.5V4a1.5 1.5 0 0 0 1 1.4V3.5zm8 0H9v1.9A1.5 1.5 0 0 0 10 4z"/></svg>`;

function achievementLine(name) {
  return name
    ? `<span class="achievement">${TROPHY_ICON}${esc(name)}</span>`
    : `<span class="achievement none">No Steam achievement</span>`;
}

const BOSS_MARK_LABELS = { yes: "Defeated", no: "Not yet", unknown: "Unknown" };

function renderBossCards(listEl, bosses) {
  listEl.innerHTML = "";
  for (const boss of bosses) {
    const li = document.createElement("li");
    const mark = markFor(boss.defeated);
    li.className = `boss-card ${mark}`;
    const status = `<span class="mark ${mark}" role="img" aria-label="${BOSS_MARK_LABELS[mark]}"></span>`;
    const key = `boss:${boss.id}`;
    const links = guideLinks(key, boss.name, boss.warning ? "Watch video" : "");
    li.innerHTML = isHidden(key) ? `<div class="boss-top">${status}</div><h3>${cover(key, "Hidden boss")}</h3>` : `<div class="boss-top">${status}${boss.warning ? "" : links}</div>` +
                   `<h3>${cover(key, "", esc(boss.name))}</h3>` +
                   `<span class="region-tag">${coverArea(boss.region)}</span>` +
                   achievementLine(boss.achievement) +
                   (boss.note ? `<span class="boss-note">${coverText(boss.note)}</span>` : "") +
                   warningDetails(`tip-${boss.id}`, boss.name, boss.tip && { summary: "How to get it", detail: boss.tip }, "", false) +
                   warningDetails(`boss-${boss.id}`, boss.name, boss.warning, links);
    listEl.appendChild(li);
    markNew(li, `bosses:${boss.name}`, boss.defeated);
  }
}

function renderBosses(account) {
  const results = (rows) => rows.map((b) => ({ collected: b.defeated }));
  const required = account.required || [];
  const hidden = account.hidden || [];

  renderBossCards(document.getElementById("boss-cards"), required);
  renderTotal("bosses", results(required));
  let count = "";
  if (account.man_without_equal === true) count = "Man Without Equal unlocked";
  else if (!account.steam_available) count = "Steam achievements not found";
  document.getElementById("bosses-count").textContent = count;

  renderBossCards(document.getElementById("hidden-boss-cards"), hidden);
  document.getElementById("hidden-bosses-count").textContent = countText(results(hidden));
}

const RUN_STATUS = {
  beaten: { label: "Beaten", mark: "yes" },
  next: { label: "Up next", mark: "next" },
  ahead: { label: "Still ahead", mark: "no" },
  choice: { label: "Depends on a choice", mark: "no" },
  optional: { label: "Optional", mark: "no" },
  maybe_closed: { label: "May be cut off", mark: "unknown" },
  closed: { label: "Cut off this run", mark: "closed" },
  unknown: { label: "Unknown", mark: "unknown" },
};

function bossNames(bosses) {
  const shown = bosses.filter(({ id }) => !isHidden(`boss:${id}`));
  const hidden = bosses.length - shown.length;
  return [...shown.map(({ name }) => name), ...(hidden ? [hidden === 1 ? "Hidden boss" : `${hidden} hidden bosses`] : [])];
}

const orList = new Intl.ListFormat("en", { type: "disjunction" });

function runHeadline(run) {
  const names = (status) => bossNames(run.bosses.filter((b) => b.status === status));
  if (run.finished) {
    const left = [...names("optional"), ...names("maybe_closed").map((name) => `${name}, which may be cut off`)];
    return ["This run's bosses are done", left.length ? `Optional bosses left: ${left.join("; ")}` : "No optional bosses left"];
  }
  if (names("next").length) return ["Up next", orList.format(names("next"))];
  if (run.choice_next) return ["Up next", "A story choice"];
  return ["This run", "Can't be read from the save"];
}

function playTime(seconds) {
  const minutes = Math.floor(seconds / 60);
  return minutes < 60 ? `${minutes}m` : `${Math.floor(minutes / 60).toLocaleString("en-US")}h ${minutes % 60}m`;
}

function runStats(stats = {}) {
  const number = (n) => n.toLocaleString("en-US");
  return [
    ["Play time", stats.play_time, playTime],
    ["Sen", stats.sen, number],
    ["Unspent skill points", stats.skill_points, number],
  ].map(([label, value, format]) => `<div><dt>${label}</dt><dd>${value == null ? "Unknown" : format(value)}</dd></div>`).join("");
}

function renderRun(entry) {
  const run = entry?.report?.playthrough;
  const listEl = document.getElementById("run-list");
  const now = document.getElementById("run-now");
  const count = document.getElementById("run-count");
  document.getElementById("run-stats").innerHTML = entry ? runStats(entry.stats) : "";
  listEl.innerHTML = "";
  if (!run) {
    count.textContent = "";
    now.textContent = "This run's bosses can't be read yet.";
    return;
  }
  const ng = entry.stats?.ng_plus;
  const journey = ng === undefined ? "Run unknown" : ng === 0 ? "First playthrough" : `NG+${ng}`;
  const readable = run.bosses.some((b) => b.status !== "unknown");
  count.textContent = journey + (readable ? ` · ${run.bosses.filter((b) => b.status === "beaten").length} bosses beaten` : "");
  const [label, text] = runHeadline(run);
  now.innerHTML = `<span>${esc(label)}</span> <strong>${esc(text)}</strong>`;

  const choice = document.createElement("li");
  choice.className = `run-choice${run.choice_next ? " next" : ""}`;
  choice.innerHTML = warningDetails("run-choice", "this run's bosses", run.choice,
    run.route === "open" ? guideLinks("choice:owl", "the story choice", "Watch video") : "");

  for (const boss of run.bosses) {
    if (boss.id === "great_shinobi_owl" && run.choice) listEl.appendChild(choice);
    const { label, mark } = RUN_STATUS[boss.status];
    const key = `boss:${boss.id}`;
    const li = document.createElement("li");
    li.className = boss.status;
    li.innerHTML = `<span class="mark ${mark}" aria-hidden="true"></span>` +
                   `<div class="item-name">${cover(key, "Hidden boss", esc(boss.name))}` +
                   (boss.status === "next" && !isHidden(key) ? `<small>${coverArea(boss.region)}</small>` : "") +
                   (isHidden(key) ? "" : warningDetails(`run-${boss.id}`, boss.name, boss.warning)) +
                   `</div><span class="region-tag">${label}</span>`;
    listEl.appendChild(li);
  }
}

const AREA_STATUS = {
  not_found: { label: "No idols found yet", mark: "no" },
  choice: { label: "No idols found yet, depends on a choice", mark: "no" },
  closed: { label: "Cut off this run", mark: "closed" },
  unknown: { label: "Unknown", mark: "unknown" },
};

function areaSummary({ status, found, idols }) {
  if (status !== "found") return AREA_STATUS[status];
  const all = found === idols.length;
  const other = (kind) => idols.filter((i) => i.status === kind).length;
  const extra = [[other("closed"), "cut off"], [other("unknown"), "unknown"]].filter(([n]) => n).map(([n, text]) => ` · ${n} ${text}`);
  return { label: (all ? `All ${found} idols found` : `${found} of ${idols.length} idols found`) + extra.join(""), mark: all ? "yes" : "part" };
}

function idolLinks({ id, name, status }) {
  const key = `idol:${id}`;
  return ["found", "closed"].includes(status) && key !== openVideoKey ? "" : guideLinks(key, name);
}

function renderAreas(areas) {
  const listEl = document.getElementById("areas-list");
  const count = document.getElementById("areas-count");
  listEl.innerHTML = "";
  if (!areas) {
    count.textContent = "";
    return;
  }
  const unknown = areas.flatMap((a) => a.idols).filter((i) => i.status === "unknown").length;
  const readable = areas.some((a) => a.status !== "unknown");
  const withIdols = areas.filter((a) => a.found).length;
  count.textContent = readable
    ? `${areas.reduce((sum, a) => sum + a.found, 0)} idols found in ${withIdols} of ${areas.length} areas` + (unknown ? ` · ${unknown} unknown` : "")
    : "Can't be read from the save";
  for (const area of areas) {
    const { label, mark } = areaSummary(area);
    const li = document.createElement("li");
    const key = `area:${area.id}`;
    if (isHidden(key)) {
      li.innerHTML = `<span class="mark ${mark}" aria-hidden="true"></span>` +
        `<span>${cover(key, "Hidden area")} <span class="region-tag">${esc(label)}</span></span>`;
      listEl.appendChild(li);
      continue;
    }
    li.innerHTML = `<span class="mark ${mark}" aria-hidden="true"></span>` +
      `<details class="area" data-warning="${esc(`area-${area.id}`)}">` +
      `<summary id="${esc(`area-${area.id}`)}"${shownMark(key)}>${esc(area.name)} <span class="region-tag">${esc(label)}</span></summary>` +
      (area.note ? `<p>${coverText(area.note)}</p>` : "") +
      `<ul>${area.idols.map((idol) => {
        const { label, mark } = FOUND_STATUS[idol.status];
        return statusItem(idol.name, { label: laterText(label, idol.after), mark, id: `item-idol:${idol.id}`, noun: "idol" }, idol.status, isHidden(`text:${idol.name}`) ? "" : idolLinks(idol));
      }).join("")}</ul></details>`;
    listEl.appendChild(li);
  }
}

const plural = (count, word) => `${count} ${word}${count === 1 ? "" : "s"}`;
const pointsLeft = (skills) => skills.reduce((sum, skill) => sum + (skill.collected ? 0 : skill.points), 0);

function skillsNote(skills, unspent) {
  if (skills.every((skill) => skill.collected === null)) return "Your skills can't be read from this save.";
  if (typeof unspent !== "number") return "";
  const needed = Math.max(0, pointsLeft(skills) - unspent);
  return `${plural(unspent, "unspent point")}.` +
    (needed ? ` ${needed} more needed for the rest.` : pointsLeft(skills) ? " That's enough for the rest." : "");
}

function renderSkills(trees, unspent) {
  const all = trees.flatMap((tree) => tree.skills);
  const listEl = document.getElementById("skills-list");
  listEl.innerHTML = "";
  renderTotal("skills", all);
  setText("skills-note", skillsNote(all, unspent));
  if (all.every((skill) => skill.collected === null)) return;
  for (const { name, skills } of trees) {
    const learned = skills.filter((skill) => skill.collected).length;
    const mark = learned === skills.length ? "yes" : learned ? "part" : "no";
    const label = mark === "yes" ? `All ${learned} learned` : `${learned} of ${skills.length} learned · ${plural(pointsLeft(skills), "point")} to go`;
    const li = document.createElement("li");
    li.className = mark;
    li.innerHTML = `<span class="mark ${mark}" aria-hidden="true"></span>` +
      `<details class="area" data-warning="${esc(`skills-${name}`)}">` +
      `<summary id="${esc(`skills-${name}`)}">${esc(name)} <span class="region-tag">${esc(label)}</span></summary>` +
      `<ul>${skills.map((skill) => statusItem(skill.name, { label: skill.collected ? "Learned" : plural(skill.points, "point"), mark: markFor(skill.collected), noun: "skill" }, markFor(skill.collected))).join("")}</ul></details>`;
    listEl.appendChild(li);
    li.querySelectorAll("ul > li").forEach((row, i) => markNew(row, `skills:${skills[i].name}`, skills[i].collected));
  }
}

const ACHIEVEMENT_STATUS = { yes: "Complete", no: "Not yet", unknown: "Unknown" };

function piecesText(rows, label) {
  const found = rows.filter((r) => r.collected === true).length;
  const unreadable = rows.filter((r) => markFor(r.collected) === "unknown").length;
  if (unreadable === rows.length) return `${label[0].toUpperCase()}${label.slice(1)} on this character: unknown`;
  return `${found} / ${rows.length} ${label} on this character` + (unreadable ? ` · ${unreadable} unknown` : "");
}

function renderAchievements(achievements, pieces = {}) {
  const listEl = document.getElementById("achievements-list");
  listEl.innerHTML = "";
  const bosses = [...(lastData.bosses?.required ?? []), ...(lastData.bosses?.hidden ?? [])];
  for (const ach of achievements) {
    const boss = bosses.find(({ achievement }) => achievement === ach.name);
    const key = boss ? `boss:${boss.id}` : `text:${ach.name} ${ach.description}`;
    const text = `${esc(ach.name)}${ach.description ? `<small>${esc(ach.description)}</small>` : ""}`;
    const li = document.createElement("li");
    const mark = markFor(ach.complete);
    li.className = mark;
    li.innerHTML = `<span class="mark ${mark}" aria-hidden="true"></span>` +
                   `<span class="item-name">${ach.complete === true ? text : cover(key, "Hidden achievement", text)}` +
                   (pieces[ach.pieces] ? `<small class="pieces">${esc(pieces[ach.pieces])}</small>` : "") +
                   `</span><span class="region-tag">${ACHIEVEMENT_STATUS[mark]}</span>`;
    listEl.appendChild(li);
  }
  renderTotal("achievements", achievements.map((ach) => ({ collected: ach.complete })));
  document.getElementById("achievements-count").textContent =
    achievements.every((ach) => markFor(ach.complete) === "unknown") ? "Steam achievements not found" : "";
}

let selectedSlot = root.dataset.selectedSlot ?? null;
let lastData = null;

function ngLabel(entry) {
  const ng = entry.stats && entry.stats.ng_plus;
  if (ng === undefined) return "";
  return ng === 0 ? "NG" : `NG+${ng}`;
}

const slotNumber = (id) => `Slot ${Number(id) + 1}`;
const canEdit = () => lastData?.can_edit !== false;
const readOnlyNote = () => canEdit() ? "" : "You can't change this until your save file is found.";
const characterIn = (id) => lastData?.characters?.[id];
const slotLabel = (id) => characterIn(id)?.name || slotNumber(id);

const questionEl = document.getElementById("question");
const copiedNotice = document.getElementById("copied-notice");
let questionId = null;
let questionKey = null;

const keptText = ({ name, ticks }) => [name && `the name “${name}”`, ticks && `${ticks} ending tick${ticks === 1 ? "" : "s"}`].filter(Boolean).join(" and ");

async function answerQuestion(slot, character, answer, label) {
  const { ok } = await save(label, "/api/characters", { slot, character, answer });
  await poller.refresh();
  return ok;
}

function renderQuestion(slots) {
  const asked = (id) => id in slots && characterIn(id)?.ask;
  const slot = asked(selectedSlot) ? selectedSlot : Object.keys(slots).find(asked);
  const character = characterIn(slot);
  const id = character?.id ?? null;
  const key = character ? JSON.stringify([id, character.ask]) : null;
  if (key === questionKey) return;
  questionKey = key;
  questionId = id;
  questionEl.innerHTML = "";
  if (!character) return;
  const { name, instead } = character.ask;
  questionEl.innerHTML =
    `<p><strong>${esc(name ? `Is ${slotNumber(slot)} still “${name}”?` : `Is ${slotNumber(slot)} still the same character?`)}</strong> ` +
    (instead ? `“Same” uses ${esc(keptText(character.ask))} from your backup. “New” keeps ${esc(keptText(instead))}.`
      : `“Same” keeps ${esc(keptText(character.ask))}, and is right after restoring a backup too. “New” starts blank, and you can undo it in Settings.`) + `</p>` +
    `<div class="answers"><button type="button" class="button plain" id="${esc(controlId("same", slot, character))}" data-answer="same">Same character</button>` +
    `<button type="button" class="button plain" id="${esc(controlId("new", slot, character))}" data-answer="new">New character</button></div>`;
  for (const button of questionEl.querySelectorAll("button")) {
    button.addEventListener("click", async () => {
      const buttons = questionEl.querySelectorAll("button");
      for (const b of buttons) b.setAttribute("aria-disabled", "true");
      const hadFocus = questionEl.contains(document.activeElement);
      await answerQuestion(slot, id, button.dataset.answer, `your answer for ${slotNumber(slot)}`);
      if (questionId === id) for (const b of buttons) b.removeAttribute("aria-disabled");
      else if (hadFocus) document.getElementById(`slot-tab-${slot}`)?.focus();
    });
  }
}

function renderCopiedNotice() {
  if (Boolean(lastData.copied_notice) === copiedNotice.hasChildNodes()) return;
  copiedNotice.innerHTML = lastData.copied_notice
    ? `<p>Each character now has their own endings checklist. Your old ticks were copied to all of them, so untick any that don't fit.</p>` +
      `<div class="answers"><button id="got-it" type="button" class="button plain">Got it</button></div>`
    : "";
  copiedNotice.querySelector("button")?.addEventListener("click", async () => {
    const { ok } = await save("your answer", "/api/characters/notice", {});
    if (!ok) return;
    lastData.copied_notice = false;
    renderCopiedNotice();
    focusPage();
  });
}

function renderTabs(slots) {
  const nav = document.getElementById("slot-tabs");
  nav.innerHTML = "";
  for (const [id, entry] of Object.entries(slots)) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.id = `slot-tab-${id}`;
    btn.className = "tab" + (id === selectedSlot ? " active" : "");
    btn.setAttribute("aria-pressed", id === selectedSlot);
    const ng = ngLabel(entry);
    btn.innerHTML = esc(slotLabel(id)) + (characterIn(id)?.ask ? `<span class="ng" title="Same character or a new one?">?</span>` : "") + (ng ? `<span class="ng">${ng}</span>` : "");
    btn.addEventListener("click", () => {
      selectedSlot = id;
      saveSetting("your selected character", "selectedSlot", id);
      renderAll();
    });
    nav.appendChild(btn);
  }
}

let openPage = null;
let lastPage = null;
let stateChecked = false;
let shownHash = null;
let jump = null;
const pages = [...document.querySelectorAll("[data-page]")];
const noData = document.getElementById("no-data");
const CHARACTER_PAGES = ["beads", "gourds", "tools", "skills", "materials"];

function showPage() {
  const hidden = setting("hiddenSections", "").split(" ");
  const names = ["run", ...pageOrder, "settings"].filter((name) => !hidden.includes(name));
  const start = !openPage && !location.hash && setting("openOn", "run") === "last" ? setting("lastPage", "") : "";
  const [wanted, item = ""] = start ? [start] : location.hash.slice(2).split("/");
  const name = names.includes(wanted) || (wanted === "materials" && item) ? wanted : names[0];
  if (start || name !== wanted) history.replaceState(null, "", `#/${name}`);
  if (location.hash !== shownHash) {
    shownHash = location.hash;
    jump = name === wanted && item ? { item, top: null } : null;
  }

  const missing = CHARACTER_PAGES.includes(name) ? !Object.keys(lastData?.slots || {}).length
                                                 : ["bosses", "achievements"].includes(name) && !lastData;
  const accountOnly = name === "materials" && hasAccountTotals();
  noData.hidden = !(stateChecked && missing && !accountOnly);
  setText("no-data", name === "materials" && farming
    ? "No character yet, but you can still see where each material is found."
    : "Nothing to show until the tracker reads your save.");
  if (!noData.hidden) document.querySelector(`[data-page="${name}"] .panel-head`).after(noData);
  if (name !== openPage) switchPage(name);
  showTarget();
}

function rememberPage() {
  if (setting("openOn", "run") !== "last" || !lastPage || lastPage === root.dataset.lastPage) return;
  root.dataset.lastPage = lastPage;
  post("/api/settings", { lastPage });
}

document.getElementById("open-on").addEventListener("change", rememberPage);

function switchPage(name) {
  const focusInPage = pages.some((page) => page.contains(document.activeElement));
  hereId = null;
  openPage = name;
  if (name !== "settings") lastPage = name;
  rememberPage();
  openMenu(false);
  for (const page of pages) page.hidden = page.dataset.page !== name;
  for (const link of sidebar.querySelectorAll("a")) {
    if (link.hash === `#/${name}`) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  document.title = `${sidebar.querySelector("[aria-current]").textContent} · Sekiro Tracker`;
  renderAll();
  scrollTo(0, 0);
  if (focusInPage) focusPage();
}

const HIGHLIGHT_TARGET_MS = 2500;

function showTarget() {
  if (!jump || openPage !== "materials") return;
  const target = jump;
  const heading = document.getElementById(`material-${target.item}`);
  const row = heading?.closest("li");
  const settled = farming && lastData && !lastData.waiting;
  if (!settled && !row?.matches("#once-list > li, :has(.area)")) return;
  if (settled) jump = null;
  if (!row) return;
  if (target.top === null) {
    for (const area of row.querySelectorAll(".area")) area.open = true;
    highlighted = target;
    highlightTarget();
    setTimeout(() => {
      if (highlighted !== target) return;
      highlighted = null;
      highlightTarget();
    }, HIGHLIGHT_TARGET_MS);
    heading.focus({ preventScroll: true });
  }
  const top = Math.round(row.getBoundingClientRect().top + scrollY);
  if (top !== target.top) row.scrollIntoView();
  target.top = top;
}

for (const type of ["wheel", "touchstart", "pointerdown", "keydown"]) {
  addEventListener(type, () => { jump = null; }, { capture: true, passive: true });
}

let highlighted = null;

function highlightTarget() {
  document.querySelector(".held > .target")?.classList.remove("target");
  if (highlighted) document.getElementById(`material-${highlighted.item}`)?.closest("li").classList.add("target");
}

const finder = document.getElementById("finder");
const findOpen = document.getElementById("find-open");
const findBox = finder.querySelector(".find-box");
const findInput = document.getElementById("find-input");
const findResults = document.getElementById("find-results");
let hereId = null;
let found = [];
let foundAt = 0;
let shownOptions = "";

function findable() {
  const report = lastData?.slots?.[selectedSlot]?.report ?? {};
  const bosses = lastData?.bosses ?? {};
  const row = (page, kind, item, place, id, mark, label) => ({ page, kind, name: item.name, place, id: `item-${id}`, mark, label, spoilers: [areaKey(place), `text:${item.name}`] });
  const collected = (page, kind, item, id) => {
    const mark = markFor(item.collected);
    return row(page, kind, item, normalizeRegion(item.region), id, mark, { yes: "Found", no: "Not found", unknown: "Unknown" }[mark]);
  };
  return [
    ...(report.prayer_beads ?? []).map((b) => collected("beads", "Prayer bead", b, `beads:${normalizeRegion(b.region)}:${b.name}`)),
    ...(report.gourd_seeds ?? []).map((g) => collected("gourds", "Gourd seed", g, `gourds-list:${g.name}`)),
    ...(report.areas ?? []).flatMap((area) => area.idols.map((i) => {
      const mark = i.status === "unknown" ? "unknown" : i.status === "found" ? "yes" : "no";
      return { ...collected("run", "Idol", { ...i, region: area.name, collected: { yes: true, no: false }[mark] ?? null }, `idol:${i.id}`), area: `area-${area.id}` };
    })),
    ...(report.skills ?? []).flatMap((tree) => tree.skills.filter((skill) => skill.collected !== null).map((skill) =>
      ({ ...row("skills", "Skill", skill, tree.name, `skills:${skill.name}`, markFor(skill.collected), skill.collected ? "Learned" : "Not learned"), area: `skills-${tree.name}` }))),
    ...[...(bosses.required ?? []), ...(bosses.hidden ?? [])].map((b) => {
      const mark = markFor(b.defeated);
      return { ...row("bosses", "Boss, whole account", b, b.region, `bosses:${b.name}`, mark, BOSS_MARK_LABELS[mark]), spoilers: [`boss:${b.id}`] };
    }),
  ].filter(({ page, mark, spoilers: keys }) => !setting("hiddenSections", "").split(" ").includes(page) && (mark === "yes" || !keys.some(isHidden)))
    .map((item) => isHidden(areaKey(item.place)) ? { ...item, place: "" } : item);
}

const plain = (text) => text.toLowerCase().replace(/[^a-z0-9 ]/g, "");

function findItems(query) {
  const words = plain(query).split(" ").filter(Boolean);
  if (!words.length) return [];
  const has = (text) => words.every((word) => plain(text).includes(word));
  const matches = findable().filter(({ name, place }) => has(`${name} ${place}`));
  return [...matches.filter(({ name }) => has(name)), ...matches.filter(({ name }) => !has(name))];
}

function renderFinder(fresh = false) {
  findOpen.hidden = !findBox.hidden || !findable().length;
  if (findBox.hidden) return;
  const searching = Boolean(plain(findInput.value).trim());
  const selected = found[foundAt]?.id;
  found = findItems(findInput.value);
  foundAt = fresh ? 0 : found.findIndex(({ id }) => id === selected);
  const options = found.map((item, i) =>
    `<li id="find-${i}" role="option"><span>${esc(item.name)}<small>${esc([item.kind, item.place].filter(Boolean).join(" · "))}</small></span>` +
    `<span class="find-status">${esc(item.label)}</span></li>`).join("") ||
    `<li role="option" aria-disabled="true" aria-selected="false">Nothing found</li>`;
  findResults.hidden = !searching;
  findInput.setAttribute("aria-expanded", searching);
  const changed = options !== shownOptions;
  if (changed) {
    const { scrollTop } = findResults;
    findResults.innerHTML = shownOptions = options;
    findResults.scrollTop = fresh ? 0 : scrollTop;
  }
  fitResults(fresh);
  if (changed || fresh) selectFound();
  setText("find-count", !searching ? "" : found.length ? `${found.length} found` : "Nothing found");
}

function fitResults(moveBox = false) {
  if (findResults.hidden) return;
  const scale = setting("textSize", "100") / 100;
  const notice = parseFloat(root.style.getPropertyValue("--notice")) || 0;
  const below = () => innerHeight / scale - notice - findBox.getBoundingClientRect().bottom / (root.currentCSSZoom ?? 1) - 12;
  const covered = findBox.getBoundingClientRect().top < topbar.getBoundingClientRect().bottom;
  if (moveBox && (covered || below() < 160)) findBox.scrollIntoView({ block: "start" });
  findResults.style.maxHeight = `${Math.min(300, Math.max(80, below()))}px`;
}

function selectFound() {
  for (const option of findResults.querySelectorAll("li[id]")) option.setAttribute("aria-selected", option.id === `find-${foundAt}`);
  const option = document.getElementById(`find-${foundAt}`);
  if (!option || findResults.hidden) {
    findInput.removeAttribute("aria-activedescendant");
    return;
  }
  findInput.setAttribute("aria-activedescendant", option.id);
  const end = option.offsetTop + option.offsetHeight + 4 - findResults.clientHeight;
  findResults.scrollTop = Math.max(Math.min(findResults.scrollTop, option.offsetTop - 4), end);
}

function openFinder(open) {
  findBox.hidden = !open;
  if (open) findInput.focus();
  findInput.value = "";
  findResults.hidden = true;
  renderFinder(true);
}

function pickFound(item) {
  if (!item) return;
  openFinder(false);
  location.hash = `#/${item.page}`;
  showPage();
  if (item.area) document.getElementById(item.area).closest("details").open = true;
  hereId = item.id;
  markHere();
  const target = document.getElementById(hereId);
  target?.focus({ preventScroll: true });
  target?.scrollIntoView({ block: "center" });
}

function markHere() {
  document.querySelector(".here")?.classList.remove("here");
  const target = hereId && document.getElementById(hereId);
  if (!target) return;
  target.classList.add("here");
  target.tabIndex = -1;
}

findOpen.addEventListener("click", () => openFinder(true));
findInput.addEventListener("input", () => renderFinder(true));
addEventListener("resize", () => {
  fitResults(true);
  selectFound();
});
addEventListener("scroll", () => fitResults(), { passive: true });
finder.addEventListener("keydown", (event) => {
  if (findBox.hidden || event.isComposing) return;
  const step = { ArrowDown: 1, ArrowUp: -1 }[event.key];
  if (event.key === "Escape") {
    openFinder(false);
    findOpen.focus();
  } else if (event.key === "Enter") pickFound(found[foundAt]);
  else if (step && found.length) {
    foundAt = foundAt < 0 && step < 0 ? found.length - 1 : (foundAt + step + found.length) % found.length;
    fitResults(true);
    selectFound();
  } else return;
  event.preventDefault();
  event.stopPropagation();
});
finder.addEventListener("focusout", (event) => {
  if (!findBox.hidden && document.hasFocus() && !finder.contains(event.relatedTarget)) openFinder(false);
});
findResults.addEventListener("pointerdown", (event) => event.preventDefault());
findResults.addEventListener("mousedown", (event) => event.preventDefault());
findResults.addEventListener("click", (event) => {
  const option = event.target.closest("li[id]");
  if (option) pickFound(found[Number(option.id.slice(5))]);
});

function focusPage() {
  const heading = document.querySelector(`[data-page="${openPage}"] h2`);
  if (!heading) return;
  heading.focus({ preventScroll: true });
  heading.scrollIntoView({ block: "nearest" });
}

addEventListener("hashchange", showPage);
sidebar.addEventListener("click", (event) => {
  const link = event.target.closest("a");
  if (!link || event.ctrlKey || event.metaKey || event.shiftKey) return;
  if (!narrow) {
    if (link.hash === `#/${openPage}`) scrollTo(0, 0);
    return;
  }
  event.preventDefault();
  openMenu(false);
  location.hash = link.hash;
  showPage();
  scrollTo(0, 0);
  focusPage();
});

function say(el, text) {
  el.textContent = text;
  clearTimeout(el.timer);
  el.timer = setTimeout(() => { el.textContent = ""; }, 3000);
}

async function saveSlotName(id, character, input, savedEl) {
  if (characterIn(id)?.id !== character.id) return;
  if (!canEdit()) {
    input.dataset.unsaved = "true";
    return;
  }
  delete input.dataset.unsaved;
  const submitted = input.value;
  const { ok, body } = await save(`the name for ${slotNumber(id)}`, "/api/slot-names", { slot: id, character: character.id, name: submitted });
  const now = characterIn(id);
  if (now?.id !== character.id) return;
  if (ok) now.name = body.name;
  if (input.value === submitted) input.value = now.name;
  renderAll();
  if (ok) say(savedEl, "Saved");
}

async function bringBack(id, { id: character, previous }, button) {
  button.setAttribute("aria-disabled", "true");
  const ok = await answerQuestion(id, character, "undo", `the change to ${slotNumber(id)}`);
  button.removeAttribute("aria-disabled");
  if (ok) say(document.getElementById("brought-back"), `Brought back ${keptText(previous)} for ${slotNumber(id)}`);
}

function newNameRow(id, character) {
  const li = document.createElement("li");
  li.id = controlId("name-row", id, character);
  const inputId = controlId("name", id, character);
  li.innerHTML = `<label for="${esc(inputId)}">${slotNumber(id)}<span class="ng"></span></label>` +
                 `<input id="${esc(inputId)}" type="text" maxlength="32" autocomplete="off" placeholder="${slotNumber(id)}">` +
                 `<span class="saved" aria-live="polite"></span>` +
                 `<button id="${esc(controlId("undo", id, character))}" type="button" class="button plain" hidden></button>`;
  const input = li.querySelector("input");
  const button = li.querySelector("button");
  input.addEventListener("keydown", (event) => { if (event.key === "Enter") input.blur(); });
  input.addEventListener("change", () => saveSlotName(id, character, input, li.querySelector(".saved")));
  button.addEventListener("click", () => {
    if (!button.hasAttribute("aria-disabled")) bringBack(id, characterIn(id), button);
  });
  return li;
}

function renderNameRow(li, id, entry) {
  const character = characterIn(id);
  const { name = "", previous } = character ?? {};
  const input = li.querySelector("input");
  const button = li.querySelector("button");
  const focused = document.activeElement === input;
  const typing = (focused || input.dataset.unsaved) && input.value !== input.dataset.name;
  if (!typing && input.value !== name) input.value = name;
  input.dataset.name = name;
  input.disabled = !character || Boolean(character.ask) || (!canEdit() && !typing);
  if (input.dataset.unsaved && canEdit() && !focused) input.dispatchEvent(new Event("change"));
  li.querySelector(".ng").textContent = ngLabel(entry);
  button.hidden = !previous;
  button.disabled = !canEdit();
  button.textContent = previous ? `Bring back ${keptText(previous)}` : "";
}

function renderSettings(slots) {
  const ids = Object.keys(slots);
  const list = document.getElementById("slot-names");
  const rowIds = ids.map((id) => controlId("name-row", id, characterIn(id)));
  for (const row of [...list.children]) if (!rowIds.includes(row.id)) row.remove();
  ids.forEach((id, index) => {
    if (list.children[index]?.id !== rowIds[index]) list.insertBefore(newNameRow(id, characterIn(id)), list.children[index] ?? null);
    renderNameRow(list.children[index], id, slots[id]);
  });
  if (!ids.length) list.innerHTML = `<li class="settings-empty">No characters yet.</li>`;
}

function renderAll() {
  const before = document.activeElement;
  const top = scrollY;
  keepOpenAndFocused(document.querySelector(".page"), () => {
    renderView();
    markHere();
  });
  renderFinder();
  highlightTarget();
  placeVideo();
  const movedToHeading = document.activeElement !== before && document.activeElement.matches("h2");
  if (!movedToHeading && scrollY !== top) scrollTo(0, top);
}

function clearCharacter() {
  for (const id of ["beads-regions", "gourds-list", "tools-list", "tools-count", "skills-list", "skills-note",
                    "texts-list", "quantities-list", "ninjutsu-list", "ninjutsu-count"]) {
    document.getElementById(id).innerHTML = "";
  }
  for (const id of ["beads", "gourds", "tools", "skills"]) showTotal(id, "–", "0", "0%");
}

function renderView() {
  if (!(selectedSlot in (lastData?.slots ?? {}))) selectedSlot = Object.keys(lastData?.slots ?? {})[0] ?? selectedSlot;
  readSpoilers();
  coverPageTips();
  renderFarming();
  if (!lastData) {
    if (endings.length) renderEndings();
    renderAccountOnly(document.getElementById("quantities-list"));
    return;
  }
  const slots = lastData.slots || {};
  const ids = Object.keys(slots);
  if (!pickups.isFor(pickupKey())) resetPickups();
  renderSaveProblem();
  renderTabs(slots);
  renderQuestion(slots);
  renderCopiedNotice();
  for (const button of document.querySelectorAll("#question button, #copied-notice button")) button.disabled = !canEdit();

  setText("slot-names-note", ids.length && lastData.characters_error ? `${lastData.characters_error}.` : ids.length ? readOnlyNote() : "");
  if (openPage === "settings") renderSettings(slots);
  slotHistory = ids.length ? (historyBySlot[characterIn(selectedSlot)?.id ?? selectedSlot] ??= newHistory()) : newHistory();
  if (endings.length) renderEndings();

  renderRun(slots[selectedSlot]);
  renderAreas(slots[selectedSlot]?.report?.areas);
  renderBosses(lastData.bosses || {});
  if (ids.length === 0) {
    renderAchievements(lastData.achievements);
    clearCharacter();
    renderAccountOnly(document.getElementById("quantities-list"), lastData.account_materials);
    return;
  }

  const report = slots[selectedSlot].report;

  renderRegions(document.getElementById("beads-regions"), report.prayer_beads);
  renderTotal("beads", report.prayer_beads);

  const gourdRows = report.gourd_seeds;
  renderChecklist(document.getElementById("gourds-list"), gourdRows, { tag: "region", videos: true, kind: "seed" });
  renderTotal("gourds", gourdRows);

  const toolVideos = report.prosthetic_tools.videos || {};
  const toolUpgrades = report.prosthetic_tools.upgrades || {};
  const toolRows = Object.entries(report.prosthetic_tools.owned)
    .map(([name, collected]) => ({ name, collected, video: toolVideos[name], upgrades: toolUpgrades[name] }));
  renderChecklist(document.getElementById("tools-list"), toolRows, { videos: true });
  const toolsReadable = toolRows.some((r) => r.collected !== null);
  const upgradeTotals = Object.values(toolUpgrades);
  const upgradesDone = upgradeTotals.reduce((sum, u) => sum + u.have, 0);
  const upgradesMax = upgradeTotals.reduce((sum, u) => sum + u.total, 0);
  document.getElementById("tools-count").textContent =
    upgradesMax && toolsReadable ? `${upgradesDone} / ${upgradesMax} upgrades` : "";
  renderTotal("tools", toolRows);

  renderSkills(report.skills, slots[selectedSlot].stats?.skill_points);

  renderQuantities(document.getElementById("texts-list"), document.getElementById("quantities-list"),
                   document.getElementById("ninjutsu-list"), report.quantity_targets, lastData.account_materials || {}, slots[selectedSlot].stats?.ng_plus);

  renderAchievements(lastData.achievements, {
    prayer_beads: piecesText(report.prayer_beads, "beads found"),
    gourd_seeds: piecesText(gourdRows, "seeds found"),
    prosthetic_tools: piecesText(toolRows, "tools fitted"),
  });
}

function agoText(seconds) {
  if (seconds < 60) return `${Math.max(0, Math.round(seconds))}s ago`;
  if (seconds < 3600) return `${Math.round(seconds / 60)}m ago`;
  return `${Math.round(seconds / 3600)}h ago`;
}

let connected = false;

const saveProblemBox = document.getElementById("save-problem");

function saveProblemText() {
  const old = lastData.waiting === undefined ? "Your progress here may be out of date. " : "";
  if (lastData.save_problem === "unreadable") {
    return {
      status: "Can't read your save",
      title: "The tracker can't read your save right now.",
      detail: `${old}If this message stays, restart the tracker or choose another save.`,
    };
  }
  return old
    ? { status: "Save file missing", title: "Your save file is missing.", detail: `${old}If you moved it, choose it again.` }
    : { status: "No save found", title: "No Sekiro save was found.", detail: "Rest at an idol in the game to make one, or choose the save you already have." };
}

function renderSaveProblem() {
  const problem = lastData.save_problem ? saveProblemText() : null;
  const text = problem ? `<strong>${problem.title}</strong> ${problem.detail}` : "";
  const line = saveProblemBox.querySelector("p");
  if (line.innerHTML === text) return;
  const hadFocus = saveProblemBox.contains(document.activeElement);
  saveProblemBox.hidden = !problem;
  line.innerHTML = text;
  saveProblemBox.querySelector(".save-message").textContent = "";
  if (!problem && hadFocus) focusPage();
}

saveProblemBox.querySelector("button").addEventListener("click", async () => {
  if (canPickSave === null) await loadSaveInfo();
  if (canPickSave) {
    chooseSave();
    return;
  }
  location.hash = "#/settings";
  showPage();
  pathInput.scrollIntoView({ block: "center" });
  pathInput.focus({ preventScroll: true });
});

function renderConnected() {
  if (!connected || !lastData) return;
  const updated = lastData.updated ? ` · updated ${agoText(Date.now() / 1000 - lastData.updated)}` : "";
  if (lastData.save_problem) {
    setStatus(saveProblemText().status, "error", updated);
    return;
  }
  if (lastData.waiting) {
    setStatus("Save found. Reading it now…");
    return;
  }
  if (!Object.keys(lastData.slots || {}).length) {
    setStatus("No characters in this save yet");
    return;
  }
  setStatus(`Watching ${lastData.save_file || "your save"}`, "ok", updated);
}

const PICKUP_MESSAGE_MS = 6000;
const pickupEl = document.getElementById("pickup");
const pickupNews = document.getElementById("pickup-news");
const pickups = createPickups();
let pickupsShown = 0;

function clearPickup() {
  clearTimeout(pickupEl.timer);
  pickupEl.textContent = pickupNews.textContent = "";
  pickupsShown = 0;
}

function resetPickups() {
  pickups.reset();
  clearPickup();
}

function pickupKey() {
  const character = characterIn(selectedSlot);
  const slot = lastData?.slots?.[selectedSlot];
  const readable = slot?.report && character && !character.ask && canEdit() && !lastData.save_problem && !choosingSave;
  return readable ? `${character.id}:${slot.stats?.ng_plus}` : null;
}

function notePickups() {
  const key = pickupKey();
  if (!key) return;
  const now = progressOf(lastData.slots[selectedSlot].report);
  const finds = pickups.read(key, now);
  if (!finds.length) return;
  if (setting("pickupSound", "off") === "on") playPickupSound();
  if (setting("pickupMessage", "on") === "off") return;
  clearTimeout(pickupEl.timer);
  pickupEl.textContent = pickupText(finds, now, pickupsShown);
  pickupNews.textContent = pickupText(finds, now);
  pickupsShown += finds.length;
  pickupEl.timer = setTimeout(clearPickup, PICKUP_MESSAGE_MS);
}

async function playPickupSound() {
  let audio = null;
  const close = async () => {
    try {
      await audio?.close();
    } catch {}
  };
  try {
    audio = new AudioContext();
    await Promise.race([audio.resume(), new Promise((done) => setTimeout(done, 500))]);
    if (audio.state !== "running") {
      await close();
      return;
    }
    const volume = audio.createGain();
    volume.connect(audio.destination);
    volume.gain.setValueAtTime(0, audio.currentTime);
    volume.gain.linearRampToValueAtTime(0.12, audio.currentTime + 0.02);
    volume.gain.exponentialRampToValueAtTime(0.001, audio.currentTime + 0.9);
    const tone = audio.createOscillator();
    tone.frequency.setValueAtTime(587, audio.currentTime);
    tone.frequency.setValueAtTime(880, audio.currentTime + 0.12);
    tone.connect(volume);
    tone.onended = close;
    tone.start();
    tone.stop(audio.currentTime + 0.9);
  } catch {
    await close();
  }
}

document.getElementById("pickup-sound").addEventListener("change", (event) => {
  if (event.target.checked) playPickupSound();
});

async function readState() {
  try {
    const res = await fetch("/api/state", { signal: AbortSignal.timeout(REQUEST_TIMEOUT_MS) });
    const body = await (res.ok ? res.json() : res.json().catch(() => ({})));
    if (res.ok && body.recovery !== recovery) reloadWith(`${body.outcome}.`);
    else if (body.notice) showNoticeText(`${body.notice}.`);
    return { ok: res.ok, status: res.status, body };
  } catch (err) {
    return null;
  }
}

function applyState(result) {
  connected = Boolean(result?.ok);
  if (!connected) resetPickups();
  if (result && syncAfterPoll) syncSaved();
  if (!result) setStatus("The tracker stopped responding. Close it and open it again.", "error");
  else if (connected) {
    lastData = result.body;
    renderConnected();
    renderAll();
    notePickups();
  } else {
    setStatus(result.body.error ? `${result.body.error}.` : "The tracker had a problem. Close it and open it again.", "error");
  }
  stateChecked = true;
  showPage();
  loadEndings();
  loadFarming();
}

const poller = createPoller({
  read: readState,
  apply: applyState,
  edits: () => postsStarted,
  idle: async () => {
    let post;
    do await (post = lastPost); while (post !== lastPost);
  },
  delay: () => Number(setting("refresh", "3")) * 1000,
});

function syncSaved() {
  const started = postsStarted;
  fetch("/api/settings", { signal: AbortSignal.timeout(REQUEST_TIMEOUT_MS) })
    .then((res) => (res.ok ? res.json() : Promise.reject(res.status)))
    .then((info) => {
      if (postsStarted !== started) return;
      showSaveInfo(info);
      for (const [key, apply] of Object.entries(applySetting)) apply(savedSettings[key] = info.settings[key]);
      renderAll();
    })
    .catch(() => {});
}

function setTick(character, id, checked) {
  character.endings = character.endings.filter((ticked) => ticked !== id).concat(checked ? id : []);
}

const isLocked = (ending) => Boolean(lastData?.endings_completed?.includes(ending.id));

const stepLabel = (ending, req) => `“${req.text.trim()}” for the ${ending.name}`;

async function toggleRequirement(ending, req, checked) {
  const slot = selectedSlot;
  const character = characterIn(slot);
  const edit = latestEdit[req.id] = {};
  setTick(character, req.id, checked);
  renderEndings();
  const { ok, body } = await save(stepLabel(ending, req), "/api/endings", { slot, character: character.id, id: req.id, checked });
  if (body.completed && !isLocked(ending)) (lastData.endings_completed ??= []).push(body.completed);
  if (!ok && latestEdit[req.id] === edit) setTick(character, req.id, !checked);
  if (ok) return;
  renderEndings();
}

let endings = [];
let endingsKey = null;
let loadingEndings = false;
const endingsError = document.getElementById("endings-error");

async function loadEndings() {
  if (endings.length || loadingEndings) return;
  loadingEndings = true;
  let loaded = null;
  let reason = "The tracker isn't responding.";
  try {
    const res = await fetch("/api/endings", { signal: AbortSignal.timeout(REQUEST_TIMEOUT_MS) });
    const body = await res.json().catch(() => ({}));
    if (res.ok && body.endings) loaded = body.endings;
    else reason = body.error ? `${body.error}.` : "The tracker had a problem.";
  } catch (e) {}
  loadingEndings = false;
  if (endings.length) return;
  if (loaded) {
    endings = loaded;
    renderEndings();
    return;
  }
  const text = `Couldn't load the endings. ${reason} Trying again…`;
  if (endingsError.textContent !== text) endingsError.textContent = text;
}

function endingsNote(character) {
  if (endings.length && endings.every(isLocked)) return "";
  if (character?.ask) return "Answer the question at the top to use this checklist. Your ticks are kept.";
  if (lastData?.characters_error) return `${lastData.characters_error}.`;
  return character ? "" : "You can tick these once the tracker reads a character.";
}

function setText(id, text) {
  const el = document.getElementById(id);
  if (el.textContent !== (text || "")) el.textContent = text || "";
}

function renderEndings() {
  const container = document.getElementById("endings");
  const character = characterIn(selectedSlot);
  setText("endings-note", endingsNote(character) || (character && !endings.every(isLocked) ? readOnlyNote() : ""));
  if (endings.some((ending) => isLocked(ending) && ending.requirements.some((req) => stepLabel(ending, req) === noticeLabel))) clearNotice();
  readSpoilers();
  const key = JSON.stringify([character?.id, character?.endings, character?.ask, lastData?.endings_completed, canEdit(), spoilers.version()]);
  if (key === endingsKey) return;
  endingsKey = key;
  keepOpenAndFocused(container, () => drawEndings(container));
}

function drawEndings(container) {
  container.innerHTML = "";
  endingsError.textContent = "";

  const character = characterIn(selectedSlot);
  const usable = character && !character.ask;
  const ticked = new Set(character?.endings);
  const results = [];
  for (const ending of endings) {
    const locked = isLocked(ending);
    const doneCount = ending.requirements.filter((r) => ticked.has(r.id)).length;
    const complete = locked || ending.requirements.length > 0 && doneCount === ending.requirements.length;
    results.push({ collected: locked || (usable ? complete : null) });

    const block = document.createElement("div");
    block.className = "ending" + (complete ? " complete" : "") + (locked ? " locked" : "");
    const progress = complete
      ? `<span class="count done">Complete</span>`
      : `<span class="count">${usable ? doneCount : "–"} / ${ending.requirements.length}</span>`;
    const guide = ending.video && ending.video.startsWith("https://")
      ? `<a class="guide" href="${esc(ending.video)}" target="_blank" rel="noopener" id="${esc(`video-guide:${ending.id}`)}" data-video-key="${esc(`guide:${ending.id}`)}">${PLAY_ICON}Watch the guide</a>`
      : "";
    const key = `ending:${ending.id}`;
    if (isHidden(key)) {
      block.innerHTML = `<h3><span>${cover(key, `Ending ${endings.indexOf(ending) + 1}`, "", SHOW_ENDING)}</span>${progress}</h3>`;
      container.appendChild(block);
      continue;
    }
    block.innerHTML = `<h3><span>${cover(key, "", esc(ending.name))}</span>${progress}</h3><div class="ending-links">${guide}${picturesLink(`ending:${ending.id}`, ending.name)}</div>` +
                      (locked ? `<p class="locked-note" id="${esc(`locked-${ending.id}`)}">${LOCK_ICON}Completed on this Steam account</p>` : "") +
                      warningDetails(`ending-${ending.id}`, ending.name, ending.warning);

    const ul = document.createElement("ul");
    for (const req of ending.requirements) {
      const li = document.createElement("li");
      const checkboxId = controlId(`req-${req.id}`, selectedSlot, character);
      const state = locked ? `checked aria-disabled="true" aria-describedby="${esc(`locked-${ending.id}`)}"`
        : `${ticked.has(req.id) ? "checked" : ""} ${usable && canEdit() ? "" : "disabled"}`;
      li.innerHTML = `<input type="checkbox" id="${esc(checkboxId)}" ${state}>` +
                      `<label for="${esc(checkboxId)}">${esc(req.text)}</label>${guideLinks(`step:${req.id}`, req.text)}`;
      ul.appendChild(li);

      const input = li.querySelector("input");
      if (locked) input.addEventListener("click", (event) => event.preventDefault());
      else input.addEventListener("change", () => toggleRequirement(ending, req, input.checked));
    }
    block.appendChild(ul);
    container.appendChild(block);
  }
  renderTotal("endings", results);
  placeVideo();
}

const farmItems = document.getElementById("farm-items");
const farmOpen = document.getElementById("farm-open");
const farmRoutes = document.getElementById("farm-routes");
const farmSelect = document.getElementById("farm-route");
let farming = null;
let farmItem = "skill-xp";
const chosenRoutes = {};
let farmKey = null;
let shownRoutes = "";

const itemPicture = (key) => key === "skill-xp"
  ? `<span class="item-picture" aria-hidden="true">XP</span>`
  : `<img class="item-picture" src="materials/${esc(key)}.png" alt="">`;
const allRoutes = (key) => farming.routes.filter((route) => route.goals.includes(key));
const canFarm = ({ kind }) => kind === "farm" || kind === "reward";
const routeCount = (key) => { const n = allRoutes(key).length; return `${n} route${n === 1 ? "" : "s"}`; };
const shortStage = ({ name }) => name.replace(" game", "");
const routePlace = ({ idol, area }) => idol.includes(area) ? idol : `${idol}, ${area}`;
const routeKey = ({ name, idol, area }) => isHidden(areaKey(area)) ? areaKey(area) : `text:${name} ${idol}`;

function openFarmPicker(open) {
  farmOpen.setAttribute("aria-expanded", open);
}

function routeOptions(key) {
  return farming.stages.map((stage) => {
    const options = allRoutes(key).filter((route) => route.stage === stage.id).map((route) =>
      `<option value="${esc(route.id)}">${esc(`${shortStage(stage)} · ${isHidden(routeKey(route)) ? "Hidden route" : routePlace(route)}`)}</option>`).join("");
    return options && `<optgroup label="${esc(isHidden(`text:${stage.when}`) ? stage.name : `${stage.name}: ${stage.when}`)}">${options}</optgroup>`;
  }).join("");
}

function routeVideo({ id, name }) {
  const key = `farm:${id}`;
  const { video } = linksFor(key);
  if (!video) return picturesLink(key, name);
  const inPage = setting("videos", "inline") === "inline" && embedUrl(video);
  const link = `href="${esc(video)}" target="_blank" rel="noopener"`;
  return inPage
    ? `<div class="farm-video" data-src="${esc(embedUrl(video, false))}" data-name="${esc(name)}"></div>` +
      `<div class="farm-video-links"><a ${link}>Open on YouTube</a>${picturesLink(key, name)}</div>`
    : `<a class="button farm-watch" ${link}>${PLAY_ICON}Watch on YouTube</a><div class="farm-video-links">${picturesLink(key, name)}</div>`;
}

function showFarmVideo() {
  const box = farmRoutes.querySelector(".farm-video");
  const open = openPage === "farming";
  if (!box || open === Boolean(box.firstChild)) return;
  box.innerHTML = open
    ? `<iframe src="${esc(box.dataset.src)}" title="${esc(`Video: ${box.dataset.name}`)}" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe>`
    : "";
}

function routeCard(route, stage) {
  if (isHidden(routeKey(route))) return `<p>${cover(routeKey(route), "Hidden route")}</p>`;
  const shown = [areaKey(route.area), `text:${route.name} ${route.idol}`].find(spoilers.wasShown);
  const drops = [...route.drops].sort((a, b) => (b.key === farmItem) - (a.key === farmItem) || b.farm - a.farm);
  const numbers = [["Skill XP", route.xp], ["Sen", route.sen], ["Time", route.time]].filter(([, value]) => value);
  return `<article class="route" aria-labelledby="route-name">` +
    routeVideo(route) +
    warningDetails(`farm-stage:${stage.id}`, stage.name, stage.warning) +
    `<h4 id="route-name"${shown ? ` tabindex="-1"${shownMark(shown)}` : ""}>${esc(route.name)}</h4>` +
    `<p class="route-summary">${coverText(route.summary)}</p>` +
    `<dl><div><dt>Start at</dt><dd><strong>${esc(route.idol)}</strong><small>${esc(route.area)}</small></dd></div>` +
    (route.first ? `<div><dt>Needs first</dt><dd>${coverText(route.first)}</dd></div>` : "") + `</dl>` +
    (numbers.length ? `<p class="route-numbers">${numbers.map(([name, value]) => `<span><b>${name}</b> ${esc(value)}</span>`).join("")}</p>` : "") +
    (route.note ? `<p class="route-note">${coverText(route.note)}</p>` : "") +
    (drops.length ? `<h5>Possible drops</h5><ul class="drops">${drops.map(({ key: drop }) =>
      `<li${drop === farmItem ? ` class="wanted"` : ""}>${itemPicture(drop)}<span>${esc(farming.items[drop])}</span></li>`).join("")}</ul>` : "") +
    warningDetails(`farm:${route.id}`, route.name, route.ends && { summary: "May change later in the game", detail: route.ends }) +
    `</article>`;
}

function farmNotes({ note, gaps }) {
  return [...new Set(Object.values(gaps))].map((why) => {
    const stages = farming.stages.filter(({ id }) => gaps[id] === why).map((stage) => shortStage(stage).toLowerCase());
    return `<p class="route-note"><b>No ${esc(stages.join(" or "))} route:</b> ${coverText(why)}</p>`;
  }).join("") +
    (note ? `<p class="route-note">${coverText(note)}</p>` : "");
}

function farmNeed({ key, need }) {
  return key === "skill-xp" ? `${need} skill points for all skills` : `${need.toLocaleString("en-US")} for all upgrades`;
}

function renderFarming() {
  if (!farming) return;
  const routes = allRoutes(farmItem);
  const route = routes.find(({ id }) => id === chosenRoutes[farmItem]) || routes[0];
  const key = JSON.stringify([farmItem, route.id, setting("videos", "inline"), spoilers.version()]);
  if (key === farmKey) { showFarmVideo(); return; }
  farmKey = key;
  for (const button of farmItems.querySelectorAll("button")) button.setAttribute("aria-pressed", button.value === farmItem);
  const material = farming.materials.find((item) => item.key === farmItem);
  const name = farming.items[farmItem];
  const stage = farming.stages.find(({ id }) => id === route.stage);
  farmOpen.innerHTML = `${itemPicture(farmItem)}<span>${esc(name)}</span><small>Change</small>`;
  document.getElementById("farm-title").textContent = name;
  document.getElementById("farm-summary").textContent = `${routeCount(farmItem)} · ${farmNeed(material)}`;
  const options = routeOptions(farmItem);
  if (shownRoutes !== options) farmSelect.innerHTML = shownRoutes = options;
  farmSelect.value = route.id;
  farmSelect.parentElement.hidden = routes.length < 2;
  document.getElementById("farm-when").innerHTML = `<b>${esc(stage.name)}:</b> ${coverText(stage.when)}`;
  document.querySelector("#farm-boosts ul").innerHTML = farming.boosts.map((tip) => `<li>${coverText(tip)}</li>`).join("");
  document.getElementById("once-list").innerHTML = farming.materials.filter(({ kind }) => kind === "once").map(({ key, note }) =>
    `<li><div class="held-head">${itemPicture(key)}<div><h3 id="material-${esc(key)}" tabindex="-1">${esc(farming.items[key])}</h3><p>${coverText(note)}</p></div></div></li>`).join("");
  farmRoutes.innerHTML = routeCard(route, stage) + `<div class="farm-notes">${farmNotes(material)}</div>`;
  showFarmVideo();
}

function setUpFarming(data) {
  farming = data;
  document.querySelector(".farm").hidden = false;
  const option = ({ key }) =>
    `<li><button type="button" id="${esc(`farm-${key}`)}" value="${esc(key)}">${itemPicture(key)}<span>${esc(farming.items[key])}<small>${routeCount(key)}</small></span></button></li>`;
  const link = ({ key }) =>
    `<li><a class="farm-link" id="${esc(`farm-${key}`)}" href="#/materials/${esc(key)}">${itemPicture(key)}<span>${esc(farming.items[key])}<small>Where to find it</small></span><span class="arrow" aria-hidden="true">→</span></a></li>`;
  const rewardsFirst = farming.materials.filter(canFarm).sort((a, b) => (b.key === "skill-xp") - (a.key === "skill-xp") || (b.kind === "reward") - (a.kind === "reward"));
  farmItems.innerHTML = `<ul aria-labelledby="farm-pick-title">${rewardsFirst.map(option).join("")}</ul>` +
    `<h4 id="farm-fixed-title">Can't be farmed<small>Opens Materials &amp; Texts</small></h4><ul aria-labelledby="farm-fixed-title">${farming.materials.filter((item) => !canFarm(item)).map(link).join("")}</ul>`;
  renderAll();
  showPage();
}

let loadingFarming = false;

async function loadFarming() {
  if (farming || loadingFarming) return;
  loadingFarming = true;
  try {
    const res = await fetch("/api/farming", { signal: AbortSignal.timeout(REQUEST_TIMEOUT_MS) });
    if (!res.ok) throw new Error(res.status);
    setUpFarming(await res.json());
    setText("farm-error", "");
  } catch (e) {
    setText("farm-error", "Couldn't load the farming routes. Trying again…");
  }
  loadingFarming = false;
}

farmItems.addEventListener("click", (event) => {
  const button = event.target.closest("button");
  if (!button) return;
  farmItem = button.value;
  const narrow = farmOpen.checkVisibility();
  openFarmPicker(false);
  renderFarming();
  if (narrow) {
    farmOpen.focus({ preventScroll: true });
    document.querySelector(".farm-head").scrollIntoView();
  }
  farmRoutes.querySelector(".farm-video, .farm-watch")?.scrollIntoView({ block: "nearest" });
});
farmOpen.addEventListener("click", () => openFarmPicker(farmOpen.getAttribute("aria-expanded") !== "true"));
farmSelect.addEventListener("change", () => {
  chosenRoutes[farmItem] = farmSelect.value;
  renderFarming();
});
openFarmPicker(false);
loadFarming();

for (const [page, name] of [["beads", "prayer beads"], ["gourds", "gourd seeds"]]) {
  document.querySelector(`[data-page="${page}"] .panel-note`).insertAdjacentHTML("beforeend", ` ${picturesLink(`page:${page}`, name)}`);
}

const UPDATE_CHECK_MS = 4 * 60 * 60 * 1000;
const updateBox = document.getElementById("update");
const updateText = updateBox.querySelector(".update-text");
const updateLink = updateBox.querySelector("a");
const updateButton = updateBox.querySelector("[data-update=install]");
const laterButton = updateBox.querySelector("[data-update=later]");
const checkButton = document.getElementById("check-updates");
let offered = null;
let checking = false;
let answerPlayer = false;
let updating = false;

document.getElementById("version-text").textContent = `Version ${root.dataset.version}`;

function showUpdateBox(shown) {
  updateBox.hidden = !shown;
  positionPlayer();
}

function offerUpdate({ current, latest, page }) {
  if (latest !== offered) {
    offered = latest;
    updateText.innerHTML = `<strong>You're on an old version!</strong> You have v${esc(current)}, and ${esc(latest)} is out. Updating keeps your progress.`;
    updateLink.href = page;
    updateButton.textContent = "Update now";
  }
  if (answerPlayer || sessionStorage.getItem("laterVersion") !== latest) showUpdateBox(true);
}

function showUpdateFix({ page, fix }) {
  if (updateButton.hidden) return;
  const focused = [updateButton, laterButton].includes(document.activeElement);
  updateButton.hidden = laterButton.hidden = true;
  updateLink.href = page;
  updateLink.textContent = "Download it again";
  showUpdateBox(true);
  updateText.innerHTML = `<strong>The update didn't work, and the old version couldn't be put back.</strong> Your progress is safe. Write these steps down first, because closing the app hides them:
    <ol>
      <li>Close every open Sekiro Tracker.</li>
      <li>Open this folder: <strong>${esc(fix.folder).replaceAll("\\", "\\<wbr>")}</strong><p>If you can't see .exe or .old, turn on “File name extensions” in the View menu.</p></li>
      <li>Make sure <strong>${esc(fix.backup)}</strong> is there. If it isn't, download the app again instead.</li>
      <li>If there's a <strong>${esc(fix.app)}</strong>, move it to another folder.</li>
      <li>Rename <strong>${esc(fix.backup)}</strong> to <strong>${esc(fix.app)}</strong> and open it.</li>
    </ol>
    Or download the latest version again.`;
  positionPlayer();
  if (focused) updateLink.focus();
}

const CHECK_RESULTS = {
  current: () => "You're up to date!",
  available: ({ latest }) => `${latest} is out. You can update at the top of the page.`,
  failed: () => "Couldn't check for updates. Make sure you're online and try again.",
  source: () => "Updates only work in the downloaded app.",
  stuck: () => "The last update failed. The steps to fix it are at the top of the page.",
};

async function checkForUpdate(asked) {
  answerPlayer ||= asked;
  if (asked) setText("check-result", updating ? "The update is being installed." : "Checking…");
  if (checking || updating) return;
  checking = true;
  let info = { status: "failed" };
  try {
    const res = await fetch("/api/update", { signal: AbortSignal.timeout(REQUEST_TIMEOUT_MS) });
    if (res.ok) info = await res.json();
  } catch (e) {}
  checking = false;
  if (updating) return;
  if (info.status === "available") offerUpdate(info);
  if (info.status === "current") showUpdateBox(false);
  if (info.status === "stuck") showUpdateFix(info);
  if (answerPlayer || (info.status === "available" && !updateBox.hidden)) setText("check-result", CHECK_RESULTS[info.status](info));
  answerPlayer = false;
}

checkButton.addEventListener("click", () => checkForUpdate(true));

laterButton.addEventListener("click", () => {
  if (updating) return;
  sessionStorage.setItem("laterVersion", offered);
  setText("check-result", `Press “Check for updates” to see it again.`);
  showUpdateBox(false);
  focusPage();
});

updateButton.addEventListener("click", async () => {
  if (updating) return;
  updating = true;
  updateButton.textContent = "Updating…";
  for (const button of [updateButton, laterButton]) button.setAttribute("aria-disabled", "true");
  const res = await fetch("/api/update", {
    method: "POST",
    headers: POST_HEADERS,
    body: JSON.stringify({ version: offered }),
  }).catch(() => null);
  if (res?.ok) {
    updateText.textContent = "Updated! Restarting…";
    return;
  }
  const body = res ? await res.json().catch(() => ({})) : {};
  if (body.status === "stuck") {
    updating = false;
    showUpdateFix(body);
    return;
  }
  updateText.textContent = body.error || "The update didn't work. Check your connection and try again.";
  updateButton.textContent = "Try again";
  for (const button of [updateButton, laterButton]) button.removeAttribute("aria-disabled");
  updating = false;
  positionPlayer();
  if (res?.status === 409) checkForUpdate(false);
});

checkForUpdate(false);
setInterval(() => checkForUpdate(false), UPDATE_CHECK_MS);

syncSidebar();
showPage();
poller.refresh();
loadEndings();
