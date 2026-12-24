// Your thesis folder, for the Settings builder, Check your PDF and Share drafts, in browsers
// that let a page use a folder you pick (Chrome and Edge on a computer:
// showDirectoryPicker). Elsewhere the tools download and take dropped folders.
//
// Nothing is uploaded. The browser asks before the page may read or change
// the folder, and again after it is closed unless you allow every visit. The
// folder's handle is kept in this browser (IndexedDB) so the other tool can
// use the same folder; its name is kept in localStorage for the button label.
// "Forget this folder" removes both. Each tool loads this file only on a click.

const DB = "rpi-thesis-toolkit", STORE = "folder", KEY = "thesis";
export const NAME_KEY = "rpi-thesis-toolkit:folder";
const WALK_LIMIT = 5000;   // files looked at, as for a dropped folder (pdf-check/ui.js)

export const supported = () => typeof window.showDirectoryPicker === "function";

function open() {
  return new Promise((resolve, reject) => {
    const request = indexedDB.open(DB, 1);
    request.onupgradeneeded = () => request.result.createObjectStore(STORE);
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
}
async function transact(mode, act) {
  const db = await open();
  try {
    return await new Promise((resolve, reject) => {
      const request = act(db.transaction(STORE, mode).objectStore(STORE));
      request.onsuccess = () => resolve(request.result);
      request.onerror = () => reject(request.error);
    });
  } finally { db.close(); }
}

export async function remembered() {
  try { return (await transact("readonly", store => store.get(KEY))) || null; } catch { return null; }
}
async function remember(handle) {
  try {
    await transact("readwrite", store => store.put(handle, KEY));
    localStorage.setItem(NAME_KEY, handle.name);
  } catch { /* storage blocked: the folder works for this visit only */ }
}
export async function forget() {
  try { localStorage.removeItem(NAME_KEY); } catch { /* blocked */ }
  try { await transact("readwrite", store => store.delete(KEY)); } catch { /* blocked */ }
}
export function rememberedName() {
  try { return localStorage.getItem(NAME_KEY) || ""; } catch { return ""; }
}

// The remembered folder (fresh: false) or a newly picked one, with permission
// to read ("read") or also change it ("readwrite"). null: cancelled or refused.
export async function folder(mode, fresh) {
  let handle = fresh ? null : await remembered();
  if (handle) {
    const options = {mode};
    if ((await handle.queryPermission(options)) !== "granted" &&
        (await handle.requestPermission(options)) !== "granted") return null;
    return handle;
  }
  const start = await remembered();
  try {
    handle = await window.showDirectoryPicker({id: "thesis", mode, ...(start ? {startIn: start} : {})});
  } catch (error) {
    if (error && error.name === "AbortError") return null;
    throw error;
  }
  await remember(handle);
  return handle;
}

async function fileIn(dir, name) {
  try { return await (await dir.getFileHandle(name)).getFile(); } catch { return null; }
}
// Is this the folder with main.tex or metadata.tex in it?
export async function looksLikeThesis(dir) {
  return Boolean(await fileIn(dir, "main.tex") || await fileIn(dir, "metadata.tex"));
}

async function write(dir, name, text) {
  const writable = await (await dir.getFileHandle(name, {create: true})).createWritable();
  await writable.write(text);
  await writable.close();
}
// Write metadata.tex; an existing, different one is kept first as metadata.tex.bak.
// "same": already these settings; "new": there was none; "replaced": a backup was made.
export async function saveMetadata(dir, text) {
  const old = await fileIn(dir, "metadata.tex");
  const before = old ? await old.text() : null;
  if (before === text) return "same";
  if (before !== null) await write(dir, "metadata.tex.bak", before);
  await write(dir, "metadata.tex", text);
  return before === null ? "new" : "replaced";
}

// Write changed chapters ({name, before, text}), each earlier version kept
// beside it as name.bak. false: no permission; "changed": a file is no longer
// what the page read, so nothing is written.
export async function saveChapters(dir, chapters) {
  const options = {mode: "readwrite"};
  if ((await dir.queryPermission(options)) !== "granted" && (await dir.requestPermission(options)) !== "granted") return false;
  const places = [];
  for (const chapter of chapters) {
    const path = chapter.name.split("/"), name = path.pop();
    let into = dir;
    for (const step of path) into = await into.getDirectoryHandle(step);
    const now = await fileIn(into, name);
    if (!now || (await now.text()) !== chapter.before) return "changed";
    places.push({into, name, chapter});
  }
  for (const {into, name, chapter} of places) {
    await write(into, name + ".bak", chapter.before);
    await write(into, name, chapter.text);
  }
  return true;
}

// Every file in the folder, with its path in it, as a chosen folder gives them
// (pdf-check/ui.js): hidden folders and files (.git) are skipped.
export async function files(dir) {
  const found = [];
  let seen = 0;
  async function walk(handle, path) {
    for await (const entry of handle.values()) {
      if (++seen > WALK_LIMIT || entry.name.startsWith(".")) continue;
      if (entry.kind === "file") {
        try { found.push({file: await entry.getFile(), path: path + entry.name}); } catch { /* unreadable: skipped */ }
      } else await walk(entry, path + entry.name + "/");
    }
  }
  await walk(dir, "");
  return found;
}
