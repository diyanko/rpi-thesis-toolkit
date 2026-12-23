/* Optional guide search. No storage, dependencies, or HTML injection. The index
   and the search itself (search-index.js: the data, then site/search-engine.js)
   are one classic script, so they also load from file: URLs; they are fetched
   only when a reader is about to search. */
(function () {
  "use strict";
  var dialog = document.querySelector(".search-dialog");
  var script = document.currentScript;
  // A deep link may land inside an optional example. Reveal its ancestors.
  function revealTarget() {
    var id;
    try { id = decodeURIComponent(location.hash.slice(1)); } catch (_) { return; }
    var target = document.getElementById(id);
    if (target && target.tagName === "DETAILS") target.open = true;
    if (target) for (var parent = target.parentElement; parent; parent = parent.parentElement) {
      if (parent.tagName === "DETAILS") parent.open = true;
    }
    if (target && target.closest("details")) target.scrollIntoView();
  }
  revealTarget();
  window.addEventListener("hashchange", revealTarget);
  if (!dialog) return;
  var booted = false, loading = null, waiting = [], api = null;

  function boot() {
    booted = true;
    api = window.GUIDE_SEARCH_ENGINE(dialog);   // site/search-engine.js, inside search-index.js
  }

  // Load the index once, then run what was waiting for it.
  function load(then) {
    if (booted) { if (then) then(); return; }
    if (then) waiting.push(then);
    if (loading || !script) return;
    loading = document.createElement("script");
    loading.src = script.src.replace(/[^/]*$/, "") + "search-index.js";
    loading.onload = function () {
      if (!Array.isArray(window.GUIDE_SEARCH) || !window.GUIDE_SEARCH_ENGINE) return;
      boot();
      waiting.splice(0).forEach(function (run) { run(); });
    };
    loading.onerror = function () { loading.remove(); loading = null; waiting = []; };
    document.head.appendChild(loading);
  }
  // "If OGE asks for changes" (submission.md): each pasted comment is
  // searched like a query and becomes a line of a to-do list, with the guide
  // sections that help, a Done tick, and a Markdown checklist to download.
  // Nothing is sent or kept; the index loads when the box is first used.
  var MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  var SAMPLE = "Dear student,\n\nPlease make the following corrections:\n" +
    "1. The seal on the title page is outdated. Please use the current seal.\n" +
    "2. Figure 3.2 extends into the right margin.\n3. Remove the bold from the table of contents.\n" +
    "4. Use [1], [2], [3] instead of [1-3] for citations.\n5. Each table should fit on one page if possible.\n\nThank you,";
  // One comment per list item or line; a wrapped line joins the one before.
  function comments(text) {
    var marker = /^\s*(?:[-*\u2022\u2013]|\(?\d{1,2}[.)]|\(?[a-h][.)])\s+/i, items = [], open = false;
    var listed = text.split(/\r?\n/).some(function (line) { return marker.test(line); });
    text.split(/\r?\n/).forEach(function (line) {
      var bare = line.replace(marker, "").trim();
      if (!bare) { open = false; return; }
      var joins = open && (listed ? !marker.test(line) : !/[.!?:]$/.test(items[items.length - 1]) && /^[a-z(]/.test(bare));
      if (joins) items[items.length - 1] += " " + bare;
      else items.push(bare);
      open = true;
    });
    return items.filter(function (item) {
      return item.split(/\s+/).length >= 3 && !/:$/.test(item)
        && !/^(dear|hi|hello|thanks?|thank you|best|regards|sincerely|cheers|kind regards|warm regards)\b/i.test(item);
    }).slice(0, 60);
  }
  Array.prototype.forEach.call(document.querySelectorAll("[data-search-list-nojs]"), function (note) { note.hidden = true; });
  Array.prototype.forEach.call(document.querySelectorAll("[data-search-list]"), function (box) {
    var area = box.querySelector("textarea"), out = box.querySelector(".search-list-results");
    var status = box.querySelector('[role="status"]'), made = null;
    function node(tag, className, text) {
      var made = document.createElement(tag);
      if (className) made.className = className;
      if (text) made.textContent = text;
      return made;
    }
    function make() {
      out.replaceChildren();
      var items = comments(area.value);
      if (!items.length) { status.textContent = "Paste the comments first: one per line, or as a numbered list."; return; }
      if (!api) { status.textContent = "The guide's index did not load. Reload the page and try again."; return; }
      made = items.map(function (text) {
        var found = api.search(text);
        // Only links close to the best one: a to-do list needs few, good ones.
        var best = found.length && found[0].score || 0;
        var good = found.none || !best ? found.slice(0, 2) : found.filter(function (result) { return result.score >= best * 0.45; }).slice(0, 3);
        return {text: text, done: false, none: Boolean(found.none), links: good.map(function (result) {
          return {title: result.entry.title, page: result.entry.page, href: api.href(result.entry)};
        })};
      });
      var progress = node("p", "search-list-progress todo-progress");
      function count() {
        var n = made.filter(function (item) { return item.done; }).length;
        progress.textContent = n + " of " + made.length + " done.";
        progress.style.setProperty("--done", made.length ? n / made.length : 0);
        progress.toggleAttribute("data-complete", n > 0 && n === made.length);
      }
      var card = out.appendChild(node("div", "tool-card"));
      card.appendChild(node("p", "search-list-verdict", made.length + (made.length === 1 ? " comment" : " comments") + ", each with where to look."));
      card.appendChild(progress);
      var actions = card.appendChild(node("p", "tool-actions"));
      var save = actions.appendChild(node("button", "button button-secondary", "Download the checklist"));
      save.type = "button";
      save.setAttribute("data-icon", "download");
      save.addEventListener("click", download);
      var list = out.appendChild(node("ol", "search-list-items"));
      list.setAttribute("role", "list");   // cards without numbers, which phones cut off at the edge
      made.forEach(function (item) {
        var row = list.appendChild(node("li", "search-list-item"));
        var head = row.appendChild(node("div", "search-list-head"));
        head.appendChild(node("p", "search-list-comment", item.text));
        var tick = head.appendChild(node("label", "tool-done"));
        var box = tick.appendChild(node("input"));
        box.type = "checkbox";
        box.setAttribute("aria-label", "Done: " + item.text);
        tick.appendChild(document.createTextNode(" Done"));
        var where = row.appendChild(node("p", "search-list-where", item.none ? "No section matched; start here: " : "Where to look: "));
        item.links.forEach(function (link, k) {
          if (k) where.appendChild(document.createTextNode(item.none || k < item.links.length - 1 ? "; " : "; or "));
          var a = where.appendChild(node("a", "", link.title));
          a.href = link.href;
          if (link.page !== link.title) where.appendChild(document.createTextNode(" (" + link.page + ")"));
        });
        where.appendChild(document.createTextNode("."));
        box.addEventListener("change", function () {
          item.done = box.checked;
          row.classList.toggle("is-done", box.checked);
          count();
        });
      });
      count();
      status.textContent = "Made a to-do list of " + made.length + (made.length === 1 ? " comment." : " comments.");
    }
    function download() {
      var today = new Date();
      var lines = ["# OGE's comments: to-do list", "",
        "Made " + today.getDate() + " " + MONTHS[today.getMonth()] + " " + today.getFullYear() +
        " with the RPI Thesis Toolkit's guide, an unofficial, community-made resource. The links are suggestions; the current manual and OGE decide.", ""];
      made.forEach(function (item) {
        lines.push("- [" + (item.done ? "x" : " ") + "] " + item.text);
        item.links.forEach(function (link) { lines.push("  - " + link.title + (link.page !== link.title ? " (" + link.page + ")" : "") + ": " + link.href); });
      });
      var link = document.createElement("a");
      link.href = URL.createObjectURL(new Blob([lines.join("\n") + "\n"], {type: "text/markdown;charset=utf-8"}));
      link.download = "oge-comments-checklist.md";
      document.body.appendChild(link);
      link.click();
      link.remove();
      setTimeout(function () { URL.revokeObjectURL(link.href); }, 1000);
      status.textContent = "Your browser is saving oge-comments-checklist.md, usually to Downloads.";
    }
    box.hidden = false;
    area.addEventListener("focus", function () { load(); }, {once: true});
    box.querySelector("[data-search-list-run]").addEventListener("click", function () {
      if (!booted) status.textContent = "Loading the guide's index…";
      load(make);
    });
    box.querySelector("[data-search-list-example]").addEventListener("click", function () {
      area.value = SAMPLE;
      if (!booted) status.textContent = "Loading the guide's index…";
      load(make);
    });
  });

  if (Array.isArray(window.GUIDE_SEARCH) && window.GUIDE_SEARCH_ENGINE) { boot(); return; }
  if (typeof dialog.showModal !== "function") return;
  var openers = Array.from(document.querySelectorAll("[data-search-open]"));
  function openFirst() { if (openers.length) openers[0].click(); }
  openers.forEach(function (button) {
    button.hidden = false;
    // Start loading as soon as a reader points at or focuses the button.
    ["pointerenter", "focus", "touchstart"].forEach(function (type) {
      button.addEventListener(type, function () { load(); }, {once: true, passive: true});
    });
    button.addEventListener("click", function () { if (!booted) load(function () { button.click(); }); });
  });
  document.addEventListener("keydown", function (event) {
    if (booted || event.isComposing) return;
    var target = event.target;
    var typing = target && (target.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(target.tagName));
    if (((event.ctrlKey || event.metaKey) && !event.altKey && event.key.toLowerCase() === "k") ||
        (event.key === "/" && !event.ctrlKey && !event.metaKey && !event.altKey && !typing)) {
      event.preventDefault();
      load(openFirst);
    }
  });
  // A link with ?q=... opens search right away.
  if (new URLSearchParams(location.search).get("q")) load();
})();
