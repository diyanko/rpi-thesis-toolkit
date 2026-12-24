"""A pretend thesis folder for the browser tests of site/folder.js.

Chrome's folder picker needs a person, so the tests replace showDirectoryPicker
with in-memory folders: window.fakeFolder(name, {file: text, sub: {...}}) makes
one, and the picker returns window.nextFolder. Install it with install(browser)
before opening the page; the page sees it as Chrome or Edge.
"""

FAKE_FOLDER = r"""
(() => {
  function folder(name, files) {
    const dir = {name, kind: "directory", files,
      async queryPermission() { return "granted"; },
      async requestPermission() { return "granted"; },
      async getFileHandle(file, options) {
        if (typeof dir.files[file] !== "string") {
          if (!options || !options.create) throw new DOMException("missing", "NotFoundError");
          dir.files[file] = "";
        }
        return {kind: "file", name: file,
          async getFile() { return new File([dir.files[file]], file); },
          async createWritable() {
            let text = "";
            return {async write(part) { text += part; }, async close() { dir.files[file] = text; }};
          }};
      },
      async getDirectoryHandle(name) {
        if (!dir.files[name] || typeof dir.files[name] === "string") throw new DOMException("missing", "NotFoundError");
        return folder(name, dir.files[name]);
      },
      async *values() {
        for (const [key, value] of Object.entries(dir.files)) {
          yield typeof value === "string" ? await dir.getFileHandle(key) : folder(key, value);
        }
      }};
    return dir;
  }
  window.fakeFolder = folder;
  window.pickerCalls = 0;
  window.showDirectoryPicker = async () => { window.pickerCalls++; return window.nextFolder; };
})();
"""


def install(browser):
    """Every page opened afterwards has the pretend picker; returns the id to remove it."""
    return browser.call("Page.addScriptToEvaluateOnNewDocument", source=FAKE_FOLDER)["identifier"]


def remove(browser, identifier):
    browser.call("Page.removeScriptToEvaluateOnNewDocument", identifier=identifier)
