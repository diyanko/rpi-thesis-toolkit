// "Check your thesis" (docs/check-your-thesis.md): the page part. An extra
// only: with JavaScript off the page explains the checks and links to the
// submission checklist instead.
//
// One input for everything a student has: a thesis folder, a ZIP from
// Overleaf, a PDF, a .bib file, a log, or pasted text. One result: a card per
// point. Everything is read in this browser tab and never sent anywhere.
// core.js reads and checks the PDF with pdf.js (pdfjs/, next to this file);
// source.js checks the rest, with ../explain/ and ../bibcheck/. Each loads
// only when it is needed. The rules and measurements come from the page's
// <script type="application/json" id="oge-rules"> block (scripts/rules.py):
// this file passes them to core.js and shows each rule's citation from them.
//
// Results open with a count per state, then the points to look at. A point
// that names pages has a "Show PDF page" button: one page view, drawn by
// pdf.js from the chosen file, with core.js's measurements drawn over it
// ("Seeing a page" below).
//
// One check runs at a time. Choosing another PDF replaces a running check,
// and Cancel stops it; either way core.js releases the PDF reader and its
// worker, and a stopped check never shows its results.
(function () {
  "use strict";
  var root = document.querySelector("[data-pdf-check]");
  var script = document.currentScript;
  if (!root || !script) return;
  var base = script.src.replace(/[^/]*$/, "");
  var input = root.querySelector("input[type=file]");
  var drop = root.querySelector(".pdf-check-drop");
  var status = root.querySelector(".pdf-check-status");
  var results = root.querySelector(".pdf-check-results");
  var cancel = root.querySelector(".pdf-check-cancel");
  var again = root.querySelector(".pdf-check-again");
  var button = root.querySelector(".tool-file-button");
  var names = root.querySelector("[data-file-names]");
  var paste = root.querySelector("textarea");
  var pasteButton = root.querySelector(".pdf-check-paste");
  var folder = root.querySelector("#pdf-check-folder");
  var folderButton = root.querySelector(".pdf-check-folder");
  var current = root.getAttribute("data-version") || "";
  // Versions whose change notes say they may change the PDF (build_site.py).
  var changes = root.hasAttribute("data-pdf-changes") ? root.getAttribute("data-pdf-changes").split(" ").filter(Boolean) : null;
  // "Show an example": the sample thesis the website build compiled (previews.py), if any.
  var sample = root.getAttribute("data-sample") || "";
  var example = root.querySelector(".pdf-check-example");
  // Links from the page text, so they always match the site.
  function pageLink(part) {
    var link = document.querySelector('.guide-content a[href*="' + part + '"]');
    return link ? link.getAttribute("href").split("#")[0] : "";
  }
  var requirements = pageLink("requirements");
  var updating = pageLink("update-your-thesis");
  if (updating) updating += "#update-the-formatting";

  // Without these the checker stays hidden and the page's explanation stays.
  // pdf.js needs Promise.withResolvers (Safari 17.4, Firefox 121, Chrome 119).
  if (!window.Promise || typeof Promise.withResolvers !== "function" ||
      !("noModule" in HTMLScriptElement.prototype) || !window.DOMMatrix) return;
  var oge;
  try {
    oge = JSON.parse(document.getElementById("oge-rules").textContent);
  } catch (error) {
    return;
  }
  if (!oge || !oge.rules || !oge.measures) return;
  Array.prototype.forEach.call(document.querySelectorAll("[data-pdf-check-nojs]"), function (node) {
    node.hidden = true;
  });
  root.hidden = false;

  // The shared states (ToolState in tools-highlight.js); plain text without it.
  var State = window.ToolState || { set: function (r, s, state, c) {
    s.textContent = typeof c === "string" ? c : c ? c.title + ". " + c.text : ""; } };
  function say(text, state) { State.set(root, status, state || "", text, button); }
  function fail(title, text, href, link) { State.set(root, status, "error", { title: title, text: text, href: href, link: link }); }
  var checklist = pageLink("before-you-submit");

  // ---------- Loading the checks and the PDF reader -----------------------
  // Loaded once; a load that fails or takes longer than LOAD_LIMIT is given
  // up (its script tag removed), and the next PDF tries again.
  var LOAD_LIMIT = 60000;
  var loading = null;
  function load() {
    if (!loading) {
      var tag = null;
      var core = new Promise(function (resolve, reject) {
        if (window.PdfCheckCore) return resolve(window.PdfCheckCore);
        tag = document.createElement("script");
        tag.src = base + "core.js";
        tag.onload = function () { window.PdfCheckCore ? resolve(window.PdfCheckCore) : reject(new Error("reader")); };
        tag.onerror = function () { reject(new Error("reader")); };
        document.head.appendChild(tag);
      });
      var both = core.then(function (checks) {
        return import(base + "pdfjs/pdf.min.mjs").then(function (pdfjs) {
          if (pdfjs.version !== checks.PDFJS_VERSION) throw new Error("reader");
          pdfjs.GlobalWorkerOptions.workerSrc = base + "pdfjs/pdf.worker.min.mjs";
          return { checks: checks, pdfjs: pdfjs };
        });
      });
      loading = new Promise(function (resolve, reject) {
        var timer = setTimeout(function () { reject(new Error("reader")); }, LOAD_LIMIT);
        both.then(function (tools) { clearTimeout(timer); resolve(tools); },
                  function () { clearTimeout(timer); reject(new Error("reader")); });
      });
      loading.catch(function () {
        loading = null;
        if (tag && !window.PdfCheckCore) tag.remove();
      });
    }
    return loading;
  }

  // ---------- Showing results ---------------------------------------------
  var STATES = { ok: "Looks right", differs: "Differs from the manual's wording", check: "Look at this",
                 unknown: "Could not tell", info: "Information", eye: "Check by eye", advice: "Reference style advice" };
  function element(tag, className, text) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (text) node.textContent = text;
    return node;
  }
  // The to-do meter under "2 of 5 done" (site.css: .todo-progress).
  function meter(node, n, total) {
    node.style.setProperty("--done", total ? n / total : 0);
    node.toggleAttribute("data-complete", n > 0 && n === total);
  }
  function counts(found) {
    return tally(found).map(function (t) { return t.text; }).join(", ") + ".";
  }
  var NOT_REVIEW = "These checks cover only what is listed here; they are not an OGE review, and a clean result does not mean OGE will accept the PDF.";
  // "§1.1 p. 1; FC; §2.2 p. 16": each rule's Manual cell, each piece once.
  function citation(ids) {
    var pieces = [];
    ids.forEach(function (id) {
      oge.rules[id].cite.split("; ").forEach(function (piece) {
        // The requirements map's short names, spelled out for students.
        piece = piece.replace(/^FC\b/, "OGE Formatting Checklist").replace(/^LT\b/, "OGE LaTeX Formatting Tips");
        if (pieces.indexOf(piece) < 0) pieces.push(piece);
      });
    });
    return pieces.join("; ");
  }
  function source(f, links) {
    var node = element("p", "pdf-check-source");
    if (f.from) {   // source.js
      node.appendChild(document.createTextNode("From " + f.from + ". " + (f.rules.length ? "Manual " + citation(f.rules) + "." : "")));
      if (links && f.guide) {
        var more = element("a", "", f.guide.text);
        more.href = f.guide.href;
        node.appendChild(more);
      }
    } else if (f.rules && f.rules.length) {
      node.appendChild(document.createTextNode("Manual " + citation(f.rules) + ". "));
      if (links && requirements) {
        var link = element("a", "", "Requirements map");
        link.href = requirements + "#" + oge.rules[f.rules[0]].section;
        node.appendChild(link);
      }
    } else {
      node.appendChild(document.createTextNode("Information only; not a rule from the manual. "));
      if (links && f.update && updating) {
        var update = element("a", "", "Update your thesis");
        update.href = updating;
        node.appendChild(update);
      }
    }
    return node;
  }
  // Points that need a look come first, so the one that matters is not
  // the tenth of thirteen cards: look at this, differs, could not tell; then
  // looks right; then information. Within a state, an out-of-date class
  // first, then unfinished text, then the areas of "What OGE commonly flags"
  // (submission.md): margins and page numbers, headings and contents,
  // citations. A project choice, not a rule.
  var ORDER = ["check", "differs", "unknown", "ok", "advice", "info"];
  var FIRST = ["log", "which-pdf", "no-pdf", "ref-fixes", "version", "starter-text", "margins", "numbering", "position", "distance", "headings",
               "contents", "tex-percent", "tex-caption", "tex-equation", "tex-table", "tex-quotes", "listed", "list-bold", "appendices-line", "citations", "access-date",
               "heading-case", "list-periods", "empty-lists", "spacing", "url-font", "paper", "same-size"];
  function rank(f) { var k = FIRST.indexOf(f.id); return k < 0 ? FIRST.length : k; }
  function ordered(found) {
    return found.slice().sort(function (a, b) {
      return ORDER.indexOf(a.state) - ORDER.indexOf(b.state) || rank(a) - rank(b) || found.indexOf(a) - found.indexOf(b);
    });
  }
  // What OGE often returns and no checker measures: the "Check by eye" list
  // of the page itself, so its words and links live in docs/check-your-thesis.md.
  // Only a result about a thesis has it, not one about a log or a reference list.
  var EYE = Array.prototype.map.call(document.querySelectorAll("[data-pdf-check-eye] li"), function (li, k) {
    var copy = li.cloneNode(true), strong = copy.querySelector("strong");
    var title = strong ? strong.textContent.replace(/\.\s*$/, "") : "";
    if (strong) strong.remove();
    return { id: "eye-" + k, state: "eye", title: title, summary: copy.textContent.replace(/\s+/g, " ").trim(),
             body: copy, pages: [], shows: [], rules: [] };
  }).filter(function (f) { return f.title; });
  var eye = [];   // EYE, or nothing
  // The points to work through, in order: those to look at, then by eye.
  var LOOK = ["check", "differs", "unknown"];
  function todo(found) {
    return ordered(collapse(found)).filter(function (f) { return LOOK.indexOf(f.state) >= 0; }).concat(eye);
  }
  var ticked = {};   // key -> true: ticked as fixed or checked, for this result only
  function key(f) { return f.id || f.title; }
  // "1 to look at", "9 look right", ...: one count per state that occurs.
  var TALLY = { check: ["to look at", "to look at"], differs: ["differs from the manual's wording", "differ from the manual's wording"],
                unknown: ["could not be told", "could not be told"], ok: ["looks right", "look right"],
                advice: ["reference style advice", "reference style advice"], info: ["information", "information"] };
  function tally(found) {
    return ORDER.map(function (state) {
      var n = found.filter(function (f) { return f.state === state; }).length;
      return n ? { state: state, text: n + " " + TALLY[state][n === 1 ? 0 : 1] } : null;
    }).filter(Boolean);
  }
  // One reason, said once: when three or more points could not be told for the
  // same reason (a scanned PDF has no text for any of them), they show as one
  // point listing their titles, in the page, the summary and the printout.
  // The counts still count each point.
  var SAME_REASON = 3;
  function collapse(found) {
    var by = {};
    found.forEach(function (f) { if (f.state === "unknown") (by[f.summary] = by[f.summary] || []).push(f); });
    var done = {};
    return found.reduce(function (out, f) {
      var same = f.state === "unknown" ? by[f.summary] : null;
      if (!same || same.length < SAME_REASON) { out.push(f); return out; }
      if (done[f.summary]) return out;
      done[f.summary] = true;
      out.push({ state: "unknown", merged: true, title: same.length + " points, for one reason", summary: f.summary,
                 pages: same.map(function (g) { return g.title + (g.rules && g.rules.length ? " (Manual " + citation(g.rules) + ")" : ""); }),
                 rules: [], shows: [] });
      return out;
    }, []);
  }
  var PASTES = 10;   // lines to paste shown on one card
  function item(f, progress) {
    var node = element("li", "pdf-check-item is-" + f.state);
    var head = element("div", "pdf-check-head");
    var label = element("p", "pdf-check-label");
    label.appendChild(element("span", "pdf-check-state", STATES[f.state]));
    label.appendChild(element("strong", "", f.title));
    head.appendChild(label);
    // Done: fixed, or checked by eye. The card folds to its title line.
    var tick = element("label", "tool-done");
    var box = element("input");
    box.type = "checkbox";
    box.checked = Boolean(ticked[key(f)]);
    box.setAttribute("aria-label", "Done: " + f.title);
    tick.appendChild(box);
    tick.appendChild(document.createTextNode(" Done"));
    head.appendChild(tick);
    node.appendChild(head);
    var body = element("div", "pdf-check-body");
    node.appendChild(body);
    function fold() {
      node.classList.toggle("is-done", box.checked);
      body.hidden = box.checked;
      if (box.checked && viewer.node && body.contains(viewer.node)) closeViewer(false);
    }
    box.addEventListener("change", function () {
      if (box.checked) ticked[key(f)] = true; else delete ticked[key(f)];
      fold();
      progress();
    });
    fold();
    var text = body.appendChild(element("p", ""));
    if (f.body) {   // a point to check by eye: the page's own words and links
      Array.prototype.slice.call(f.body.cloneNode(true).childNodes).forEach(function (part) { text.appendChild(part); });
      return node;
    }
    text.textContent = f.summary;
    if (f.code) body.appendChild(element("pre", "")).appendChild(element("code", "", f.code));
    if (f.coverage) body.appendChild(element("p", "pdf-check-coverage", f.coverage));
    // The lines to paste, each with its file and line number.
    (f.paste || []).slice(0, PASTES).forEach(function (one) {
      body.appendChild(element("p", "", one.lead));
      var pre = body.appendChild(element("pre", "tex"));
      var code = pre.appendChild(element("code", "", one.text));
      if (window.CopyCode) window.CopyCode(code);
    });
    var shownAll = f.from && f.id !== "log" && f.paste.length === f.pages.length && f.pages.length <= PASTES;   // each place is above, with its line
    if (f.pages.length && !shownAll) {
      var short = f.from && f.pages.length <= PASTES;   // a few places: no need to fold them
      var details = element(short ? "div" : "details");
      if (f.merged) details.open = true;   // the list is the point
      if (!short) details.appendChild(element("summary", "", (f.merged ? "Points (" : "Details (") + f.pages.length + ")"));
      var pagesList = element("ul");
      f.pages.slice(0, 50).forEach(function (text) { pagesList.appendChild(element("li", "", text)); });
      if (f.pages.length > 50) pagesList.appendChild(element("li", "", "and " + (f.pages.length - 50) + " more (all are in the printout)"));
      details.appendChild(pagesList);
      body.appendChild(details);
    }
    if (f.files) {   // the corrected .bib files
      var saves = body.appendChild(element("p", "tool-actions"));
      f.files.forEach(function (file) {
        [["Download the corrected " + file.name.split("/").pop(), "download", function () { save(file.name.split("/").pop(), file.text); }],
         ["Copy it", "copy", function () { copyText(file.text, saves, "Copied. Paste it over the whole of " + file.name + ", then compile."); }]].forEach(function (a) {
          var b = saves.appendChild(element("button", "button button-secondary", a[0]));
          b.type = "button";
          b.setAttribute("data-icon", a[1]);
          b.addEventListener("click", a[2]);
          saves.appendChild(document.createTextNode(" "));
        });
      });
    }
    if (f.shows && f.shows.length) {
      var row = element("p", "pdf-check-show");
      var open = element("button", "button button-secondary", f.shows.length === 1
        ? "Show PDF page " + (f.shows[0].page + 1)
        : "Show the " + f.shows.length + " pages, from PDF page " + (f.shows[0].page + 1));
      open.type = "button";
      open.setAttribute("data-icon", "eye");
      open.setAttribute("aria-expanded", "false");
      open.addEventListener("click", function () {
        if (viewer.button === open) closeViewer(true);
        else openViewer(body, open, f);
      });
      row.appendChild(open);
      body.appendChild(row);
    }
    if (!f.merged) body.appendChild(source(f, true));
    return node;
  }
  // What looks right, and facts about the file: folded, one line each.
  function folded(these, title) {
    var part = element("details", "pdf-check-fine");
    part.appendChild(element("summary", "", title));
    var list = element("ul");
    these.forEach(function (f) {
      var row = element("li");
      row.appendChild(element("strong", "", f.title + "."));
      row.appendChild(document.createTextNode(" " + f.summary + (f.coverage ? " " + f.coverage : "") +
        (f.pages.length ? " " + f.pages.join("; ") + "." : "")));
      if (f.guide) {
        row.appendChild(document.createTextNode(" "));
        var guide = element("a", "", f.guide.text);
        guide.href = f.guide.href;
        row.appendChild(guide);
      }
      if (f.update && updating) {
        row.appendChild(document.createTextNode(" "));
        var link = element("a", "", "Update your thesis");
        link.href = updating;
        row.appendChild(link);
      }
      list.appendChild(row);
    });
    part.appendChild(list);
    return part;
  }
  // about: thesis: true adds the points to check by eye; style: the citation
  // style the references were checked for, when no file says it, and again:
  // what to call with another one.
  function showResults(found, name, about) {
    clearResults();
    ticked = {};
    eye = about.thesis ? EYE : [];
    var heading = element("h2", "", "Results for " + name);
    heading.tabIndex = -1;
    results.appendChild(heading);
    var points = todo(found), look = points.length - eye.length;
    if (about.again) results.appendChild(styleChoice(about));
    var overview = element("div", "pdf-check-overview tool-card");
    var verdict = element("p", "pdf-check-verdict");
    var progress = element("p", "pdf-check-progress todo-progress");
    progress.setAttribute("aria-live", "polite");
    function count() {
      var n = points.filter(function (f) { return ticked[key(f)]; }).length;
      progress.textContent = n === points.length ? "All " + n + " done. Check again after your last changes."
        : n + " of " + points.length + " done.";
      meter(progress, n, points.length);
    }
    verdict.textContent = (look ? look + (look === 1 ? " point" : " points") + " to look at"
      : "Nothing to look at") + (eye.length ? ", then " + eye.length + " to check by eye." : ".");
    overview.appendChild(verdict);
    overview.appendChild(progress);
    var actions = element("p", "tool-actions");
    [["Download the checklist", "download", function () { download(found, name); }],
     ["Print or save as PDF", "print", function () { printReport(found, name); }],
     ["Copy a summary", "copy", function () { copySummary(found, name, actions); }]].forEach(function (a, k) {
      var b = element("button", "button button-secondary pdf-check-" + a[1] + "-button", a[0]);
      b.type = "button";
      b.setAttribute("data-icon", a[1]);
      b.addEventListener("click", a[2]);
      if (k) actions.appendChild(document.createTextNode(" "));
      actions.appendChild(b);
    });
    overview.appendChild(actions);
    if (eye.length) overview.appendChild(element("p", "pdf-check-summary", NOT_REVIEW));
    if (points.length !== 1 || about.thesis) results.appendChild(overview);   // one pasted error says it all
    [["To look at", points.slice(0, look)], ["Check by eye", eye]].forEach(function (group) {
      if (!group[1].length) return;
      results.appendChild(element("h3", "", group[0] + " (" + group[1].length + ")"));
      var list = element("ul", "pdf-check-list");
      list.setAttribute("role", "list");
      group[1].forEach(function (f) { list.appendChild(item(f, count)); });
      results.appendChild(list);
    });
    var fine = found.filter(function (f) { return f.state === "ok"; });
    var info = found.filter(function (f) { return f.state === "info"; });
    var advice = found.filter(function (f) { return f.state === "advice"; });
    if (fine.length) results.appendChild(folded(fine, "Looks right (" + fine.length + ")"));
    if (advice.length) results.appendChild(folded(advice, "Reference style advice (" + advice.length + ")"));
    if (info.length) results.appendChild(folded(info, "Also worth knowing (" + info.length + ")"));
    count();
    heading.focus();
  }
  function styleChoice(about) {
    var set = element("fieldset", "convert-options");
    set.appendChild(element("legend", "", "Citation style"));
    [["ieee", "IEEE"], ["other", "Another style"]].forEach(function (one) {
      var label = set.appendChild(element("label")), radio = label.appendChild(element("input"));
      radio.type = "radio";
      radio.name = "check-style";
      radio.checked = about.style === one[0];
      radio.addEventListener("change", function () { about.again(one[0]); });
      label.appendChild(element("span", "", one[1]));
    });
    return set;
  }
  function clearResults() {
    closeViewer(false);
    results.textContent = "";
  }

  // ---------- Seeing a page ----------------------------------------------------
  // One viewer for the whole result: "Show PDF page N" moves it under that
  // point and draws the page with pdf.js, with the checker's own
  // measurements drawn over it. The PDF is opened again from the chosen file
  // (still only in this tab) when the viewer opens, and released, with its
  // worker, when it closes, when another PDF is chosen, or on Cancel.
  var SVG = "http://www.w3.org/2000/svg";
  var checked = null;   // {file, size} of the PDF the results are for
  var viewer = { node: null, button: null, finding: null, at: 0, task: null, doc: null, drawing: null, run: 0 };
  function inchText(id) {
    var pt = oge.measures[id] && oge.measures[id].pt;
    return String(Number((pt / 72).toFixed(2))) + " in";
  }
  function buildViewer() {
    var node = element("div", "pdf-check-viewer");
    node.id = "pdf-check-viewer";
    node.setAttribute("role", "region");
    node.setAttribute("aria-labelledby", "pdf-check-viewer-title");
    var title = element("p", "pdf-check-viewer-title");
    title.id = "pdf-check-viewer-title";
    title.tabIndex = -1;
    node.appendChild(title);
    var body = element("div", "pdf-check-viewer-body");
    body.appendChild(element("p", "pdf-check-viewer-note"));
    var frame = element("div", "pdf-check-page");
    var canvas = element("canvas");
    canvas.setAttribute("role", "img");
    frame.appendChild(canvas);
    var marks = document.createElementNS(SVG, "svg");
    marks.setAttribute("aria-hidden", "true");
    marks.setAttribute("focusable", "false");
    marks.setAttribute("preserveAspectRatio", "none");
    frame.appendChild(marks);
    body.appendChild(frame);
    var said = element("p", "pdf-check-viewer-status");
    said.setAttribute("role", "status");
    body.appendChild(said);
    body.appendChild(element("ul", "pdf-check-legend"));
    node.appendChild(body);
    var actions = element("p", "tool-actions");
    [["prev", "Previous page"], ["next", "Next page"], ["close", "Close"]].forEach(function (b, k) {
      var button = element("button", "button button-secondary pdf-check-viewer-" + b[0], b[1]);
      button.type = "button";
      button.setAttribute("data-icon", ["prev", "next", "remove"][k]);
      if (k) actions.appendChild(document.createTextNode(" "));
      actions.appendChild(button);
    });
    node.appendChild(actions);
    node.querySelector(".pdf-check-viewer-prev").addEventListener("click", function () { step(-1); });
    node.querySelector(".pdf-check-viewer-next").addEventListener("click", function () { step(1); });
    node.querySelector(".pdf-check-viewer-close").addEventListener("click", function () { closeViewer(true); });
    node.addEventListener("keydown", function (event) {
      if (event.key === "Escape") { event.preventDefault(); closeViewer(true); }
    });
    return node;
  }
  function openViewer(item, button, f) {
    if (!checked) return;
    if (viewer.button) viewer.button.setAttribute("aria-expanded", "false");
    if (!viewer.node) viewer.node = buildViewer();
    viewer.button = button;
    viewer.finding = f;
    viewer.at = 0;
    button.setAttribute("aria-expanded", "true");
    button.setAttribute("aria-controls", viewer.node.id);
    button.parentNode.after(viewer.node);
    draw();
    viewer.node.querySelector(".pdf-check-viewer-title").focus();
  }
  function step(by) {
    var shows = viewer.finding.shows;
    viewer.at = Math.max(0, Math.min(shows.length - 1, viewer.at + by));
    draw();
  }
  // Ends any drawing and releases the PDF reader and its worker; the canvas
  // gives back its memory.
  function release() {
    viewer.run++;
    if (viewer.drawing) { try { viewer.drawing.cancel(); } catch (error) { /* already done */ } }
    if (viewer.task) viewer.task.destroy().catch(function () {});
    viewer.task = viewer.doc = viewer.drawing = null;
    if (viewer.node) {
      var canvas = viewer.node.querySelector("canvas");
      canvas.width = canvas.height = 0;
      viewer.node.querySelector("svg").textContent = "";
    }
  }
  function closeViewer(focus) {
    release();
    var button = viewer.button;
    viewer.button = viewer.finding = null;
    if (viewer.node) {
      viewer.node.removeAttribute("data-drawn");
      viewer.node.remove();
    }
    if (button) {
      button.setAttribute("aria-expanded", "false");
      if (focus && button.isConnected) button.focus();
    }
  }
  function openDocument() {
    if (viewer.doc) return viewer.doc;
    var file = checked.file, size = checked.size;
    viewer.doc = load().then(function (tools) {
      return file.arrayBuffer().then(function (bytes) {
        if (bytes.byteLength !== size) throw new Error("changed");
        viewer.task = tools.pdfjs.getDocument({
          data: new Uint8Array(bytes), isEvalSupported: false, disableFontFace: true, useSystemFonts: false,
          enableXfa: false, stopAtErrors: false, verbosity: 0
        });
        return viewer.task.promise;
      });
    });
    return viewer.doc;
  }
  function draw() {
    var f = viewer.finding, shows = f.shows, at = viewer.at, shown = shows[at], node = viewer.node;
    var mine = ++viewer.run;
    if (viewer.drawing) { try { viewer.drawing.cancel(); } catch (error) { /* already done */ } }
    var title = node.querySelector(".pdf-check-viewer-title");
    title.textContent = "";
    // "PDF page 5 (printed 12): text ..." -> the title, and the rest as the note.
    var parts = /^(PDF page \d+(?: \(printed [^)]*\))?): (.+)$/.exec(shown.note);
    var rest = parts ? parts[2].charAt(0).toUpperCase() + parts[2].slice(1) : shown.note;
    title.appendChild(element("strong", "", parts ? parts[1] : "PDF page " + (shown.page + 1)));
    if (shows.length > 1) title.appendChild(document.createTextNode(" (" + (at + 1) + " of " + shows.length + " for this point)"));
    node.querySelector(".pdf-check-viewer-note").textContent = rest;
    var prev = node.querySelector(".pdf-check-viewer-prev"), next = node.querySelector(".pdf-check-viewer-next");
    prev.hidden = next.hidden = shows.length < 2;
    var focused = document.activeElement;
    prev.disabled = at === 0;
    next.disabled = at === shows.length - 1;
    if (focused === prev && prev.disabled) next.focus();
    if (focused === next && next.disabled) prev.focus();
    // The legend: only the marks this page has, in words.
    var keys = [];
    if (shown.box) keys.push(["box", "Solid box: the " + (shown.what || "text") + " this point is about, as the checker measured it."]);
    if (shown.guides.indexOf("margin") >= 0) keys.push(["margin", "Dashed line: the " + inchText("margin") + " margins."]);
    if (shown.guides.indexOf("number") >= 0) keys.push(["number", "Dotted lines: " + inchText("page-number-edge") +
      " from the top and bottom edges, the page-number distance in the manual. The checker measures to the bottom of the number."]);
    var legend = node.querySelector(".pdf-check-legend");
    legend.textContent = "";
    keys.forEach(function (k) {
      var li = element("li");
      li.appendChild(element("span", "pdf-check-key is-" + k[0]));
      li.lastChild.setAttribute("aria-hidden", "true");
      li.appendChild(document.createTextNode(k[1]));
      legend.appendChild(li);
    });
    legend.hidden = !keys.length;
    var canvas = node.querySelector("canvas"), marks = node.querySelector("svg");
    canvas.setAttribute("aria-label", "Picture of PDF page " + (shown.page + 1) + " of your PDF. " + shown.note +
      (keys.length ? " " + keys.map(function (k) { return k[1]; }).join(" ") : ""));
    marks.textContent = "";
    node.removeAttribute("data-drawn");
    var said = node.querySelector(".pdf-check-viewer-status");
    said.textContent = "Drawing PDF page " + (shown.page + 1) + "…";
    openDocument().then(function (pdf) {
      if (mine !== viewer.run) return null;
      return pdf.getPage(shown.page + 1).then(function (page) {
        if (mine !== viewer.run) return null;
        var base = page.getViewport({ scale: 1 });
        var frame = node.querySelector(".pdf-check-page");
        var wide = Math.max(200, frame.clientWidth || 320);
        var ratio = Math.min(window.devicePixelRatio || 1, 2);
        var scale = Math.min(wide * ratio, 2000) / base.width;
        var viewport = page.getViewport({ scale: scale });
        canvas.width = Math.round(viewport.width);
        canvas.height = Math.round(viewport.height);
        frame.style.aspectRatio = base.width + " / " + base.height;
        viewer.drawing = page.render({ canvas: canvas, viewport: viewport });
        return viewer.drawing.promise.then(function () {
          viewer.drawing = null;
          if (mine !== viewer.run) return;
          overlay(marks, page, base, shown);
          page.cleanup();
          said.textContent = "";
          node.setAttribute("data-drawn", String(shown.page + 1));
        });
      });
    }).catch(function (error) {
      if (mine !== viewer.run || (error && error.name === "RenderingCancelledException")) return;
      said.textContent = error && error.message === "changed"
        ? "The file has changed since it was checked, so this page cannot be drawn. Choose it again to check the new version."
        : "This page could not be drawn. The result above still stands; open the PDF in your PDF viewer to look at it.";
      if (error && error.message === "changed") release();
    });
  }
  // The checker's measurements, in points from the bottom-left corner of the
  // page (core.js), turned into the drawn page's own coordinates; pdf.js does
  // the turning for rotated pages.
  function overlay(svg, page, base, shown) {
    var view = page.view, unit = page.userUnit > 0 ? page.userUnit : 1;
    function at(x, y) { return base.convertToViewportPoint(x / unit + view[0], y / unit + view[1]); }
    var w = (view[2] - view[0]) * unit, h = (view[3] - view[1]) * unit;
    svg.setAttribute("viewBox", "0 0 " + base.width + " " + base.height);
    function add(kind, tag, attrs) {
      ["pdf-check-halo", "pdf-check-mark is-" + kind].forEach(function (cls) {
        var shape = document.createElementNS(SVG, tag);
        shape.setAttribute("class", cls);
        Object.keys(attrs).forEach(function (k) { shape.setAttribute(k, attrs[k]); });
        svg.appendChild(shape);
      });
    }
    function rect(kind, x0, y0, x1, y1) {
      var a = at(x0, y0), b = at(x1, y1);
      add(kind, "rect", { x: Math.min(a[0], b[0]), y: Math.min(a[1], b[1]),
                          width: Math.abs(b[0] - a[0]), height: Math.abs(b[1] - a[1]) });
    }
    function line(kind, x0, y0, x1, y1) {
      var a = at(x0, y0), b = at(x1, y1);
      add(kind, "line", { x1: a[0], y1: a[1], x2: b[0], y2: b[1] });
    }
    if (shown.guides.indexOf("margin") >= 0) {
      var m = oge.measures.margin.pt;
      rect("margin", m, m, w - m, h - m);
    }
    if (shown.guides.indexOf("number") >= 0) {
      var e = oge.measures["page-number-edge"].pt;
      line("number", 0, e, w, e);
      line("number", 0, h - e, w, h - e);
    }
    if (shown.box) {
      var pad = 2, box = shown.box;
      rect("box", box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad);
    }
  }

  // ---------- The printout ----------------------------------------------------
  // A separate block shown only while printing, so the printout carries the
  // result alone: file name, date, versions, every check with its status and
  // source, and every page it names.
  var MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  function printStyle() {
    if (document.getElementById("pdf-check-print-style")) return;
    var style = element("style");
    style.id = "pdf-check-print-style";
    style.textContent =
      "@media screen { .pdf-check-print { display: none; } }\n" +
      "@media print {\n" +
      "  html.pdf-check-printing body > :not(.pdf-check-print) { display: none !important; }\n" +
      "  .pdf-check-print { font: 10.5pt/1.4 Georgia, 'Times New Roman', serif; color: #000; }\n" +
      "  .pdf-check-print h1 { font-size: 15pt; margin: 0 0 6pt; }\n" +
      "  .pdf-check-print p { margin: 0 0 6pt; }\n" +
      "  .pdf-check-print section { break-inside: avoid; border-top: 0.75pt solid #888; padding: 6pt 0 2pt; }\n" +
      "  .pdf-check-print h2 { font-size: 11pt; margin: 0 0 3pt; }\n" +
      "  .pdf-check-print ul, .pdf-check-print ol { margin: 0 0 6pt; padding-left: 16pt; }\n" +
      "  .pdf-check-print .note { border: 1pt solid #000; padding: 6pt 8pt; }\n" +
      "}\n";
    document.head.appendChild(style);
  }
  function removePrintout() {
    var old = document.querySelector(".pdf-check-print");
    if (old) old.remove();
    document.documentElement.classList.remove("pdf-check-printing");
  }
  // ---------- A summary to send, a checklist to keep ----------------------
  // What a reviewer pastes into an email, and what leads the printout: each
  // point to look at with its first places and the manual's section, then one
  // line naming what looks right. Each says which points are ticked Done.
  var PLACES = 3;   // detail lines per point; the printout has them all
  function checkedOn(name) {
    var today = new Date();
    return name + ", checked " + today.getDate() + " " + MONTHS[today.getMonth()] + " " + today.getFullYear() +
      " with the RPI Thesis Toolkit's \"Check your thesis\" page" + (current ? " (toolkit v" + current + ")" : "") +
      ", an unofficial, community-made tool.";
  }
  function summary(found) {
    var points = todo(found).map(function (f) {
      var keep = f.merged ? f.pages.length : PLACES;   // a merged point lists every title
      return { head: STATES[f.state] + ": " + f.title + ". " + f.summary +
                     (f.rules && f.rules.length ? " (Manual " + citation(f.rules) + ")" : "") +
                     (ticked[key(f)] ? " Done." : ""),
               places: f.pages.slice(0, keep).concat(f.pages.length > keep ? ["and " + (f.pages.length - keep) + " more"] : []) };
    });
    var fine = found.filter(function (f) { return f.state === "ok"; }).map(function (f) { return f.title; });
    return { points: points, fine: fine };
  }
  function summaryText(found, name) {
    var s = summary(found), lines = ["Thesis check: " + checkedOn(name), counts(found), ""];
    s.points.forEach(function (p, k) {
      lines.push((k + 1) + ". " + p.head);
      p.places.forEach(function (text) { lines.push("   - " + text); });
    });
    if (s.fine.length) lines.push((s.points.length ? "\n" : "") + "Looks right: " + s.fine.join("; ") + ".");
    lines.push("", NOT_REVIEW);
    return lines.join("\n");
  }
  function copySummary(found, name, where) {
    copyText(summaryText(found, name), where, "Summary copied: paste it into an email or a note.");
  }
  function copyText(text, where, copied) {
    var old = where.parentNode.querySelector(".pdf-check-summary-text");
    if (old) old.remove();
    var done = function () { say(copied, "done"); };
    var fallback = function () {   // no clipboard (file: pages, older browsers): show it, selected
      var box = element("textarea", "pdf-check-summary-text tool-output");
      box.readOnly = true;
      box.rows = Math.min(14, text.split("\n").length + 1);
      box.value = text;
      box.setAttribute("aria-label", "Text to copy");
      where.parentNode.insertBefore(box, where.nextSibling);
      box.focus();
      box.select();
      say("The text is selected below: press Ctrl+C (or Cmd+C on a Mac) to copy it.");
    };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(done, fallback);
    else fallback();
  }
  // A Markdown checklist: a box per point, ticked when Done, so it can be
  // kept next to main.tex and ticked off in any text editor.
  function markdown(found, name) {
    var lines = ["# Thesis check: " + name, "", checkedOn(name), ""];
    function point(f, box) {
      lines.push("- [" + (box ? "x" : " ") + "] **" + f.title + "**" + (f.state === "eye" ? "" : " (" + STATES[f.state] + ")") +
                 ". " + f.summary + (f.coverage ? " " + f.coverage : "") +
                 (f.rules && f.rules.length ? " Manual " + citation(f.rules) + "." : ""));
      f.pages.forEach(function (text) { lines.push("  - " + text); });
      (f.paste || []).forEach(function (one) { lines.push("  - " + one.lead, "", "        " + one.text.replace(/\n/g, "\n        "), ""); });
    }
    var points = todo(found), look = points.length - eye.length;
    [["To look at", points.slice(0, look)], ["Check by eye", eye]].forEach(function (group) {
      if (!group[1].length) return;
      lines.push("## " + group[0] + " (" + group[1].length + ")", "");
      group[1].forEach(function (f) { point(f, ticked[key(f)]); });
      lines.push("");
    });
    [["Looks right", "ok"], ["Reference style advice", "advice"], ["Also worth knowing", "info"]].forEach(function (group) {
      var these = found.filter(function (f) { return f.state === group[1]; });
      if (!these.length) return;
      lines.push("## " + group[0] + " (" + these.length + ")", "");
      these.forEach(function (f) { point(f, group[1] === "ok"); });
      lines.push("");
    });
    lines.push(NOT_REVIEW, "");
    return lines.join("\n");
  }
  function save(name, text) {
    var link = element("a");
    link.href = URL.createObjectURL(new Blob([text], { type: "text/plain;charset=utf-8" }));
    link.download = name;
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(function () { URL.revokeObjectURL(link.href); }, 1000);
    say("Your browser is saving " + name + ", usually to Downloads.", "done");
  }
  function download(found, name) { save(name.replace(/^your /, "").replace(/\.pdf$/i, "").replace(/\s+/g, "-") + "-check.md", markdown(found, name)); }
  function printReport(found, name) {
    printStyle();
    removePrintout();
    var sheet = element("div", "pdf-check-print");
    sheet.appendChild(element("h1", "", "Thesis check: " + name));
    sheet.appendChild(element("p", "", checkedOn(name) + " " + counts(found)));
    sheet.appendChild(element("p", "note", NOT_REVIEW));
    var brief = summary(found);
    if (brief.points.length) {
      var lead = element("section");
      lead.appendChild(element("h2", "", "To look at and check by eye"));
      var points = element("ol");
      brief.points.forEach(function (p) { points.appendChild(element("li", "", p.head)); });
      lead.appendChild(points);
      sheet.appendChild(lead);
    }
    // In full: what to look at, then what looks right or informs, one line each.
    todo(found).forEach(function (f) {
      var part = element("section");
      part.appendChild(element("h2", "", STATES[f.state] + ": " + f.title + (ticked[key(f)] ? " (done)" : "")));
      part.appendChild(element("p", "", f.summary));
      if (f.coverage) part.appendChild(element("p", "", f.coverage));
      if (f.pages.length) {
        var list = element("ul");
        f.pages.forEach(function (text) { list.appendChild(element("li", "", text)); });
        part.appendChild(list);
      }
      if (!f.merged && f.state !== "eye") part.appendChild(source(f, false));
      sheet.appendChild(part);
    });
    ["ok", "advice", "info"].forEach(function (state) {
      var these = found.filter(function (f) { return f.state === state; });
      if (!these.length) return;
      var part = element("section");
      part.appendChild(element("h2", "", STATES[state] + " (" + these.length + ")"));
      var list = element("ul");
      these.forEach(function (f) {
        list.appendChild(element("li", "", f.title + ". " + f.summary + (f.coverage ? " " + f.coverage : "") +
          (f.rules && f.rules.length ? " Manual " + citation(f.rules) + "." : "")));
      });
      part.appendChild(list);
      sheet.appendChild(part);
    });
    if (/^https?:$/.test(location.protocol)) sheet.appendChild(element("p", "", "Page: " + location.href.split("#")[0]));
    document.body.appendChild(sheet);
    document.documentElement.classList.add("pdf-check-printing");
    // Gone after printing, so a later ordinary print of the page has no old result.
    var done = function () {
      if (sheet.parentNode) sheet.remove();
      if (!document.querySelector(".pdf-check-print")) document.documentElement.classList.remove("pdf-check-printing");
      window.removeEventListener("afterprint", done);
    };
    window.addEventListener("afterprint", done);
    window.print();
  }

  // ---------- Reading a file --------------------------------------------------
  // `run` numbers the checks: only the latest one may change the page.
  var run = 0, job = null;
  function stop() {
    if (job && job.cancel) job.cancel().catch(function () {});
    job = null;
    run++;
    cancel.hidden = true;
  }
  function finished() {
    cancel.hidden = true;
    again.hidden = false;
  }
  // ---------- A thesis folder ------------------------------------------------
  // A dropped or chosen folder, a ZIP, or several files (site/folder.js finds
  // them): the PDF to measure, and the .bib, .tex, main.bcf and log for the
  // other checks (source.js).
  var TEXT_LIMIT = 5 * 1024 * 1024;   // bytes of text read at once
  var REF_FILE = /\.(bib|tex|bcf)$/i;
  // The PDF: the one picked, the only one, or main.pdf (the newest when there
  // are several, such as main.pdf and build/main.pdf). Several PDFs and no
  // main.pdf: no guess (figures are PDFs too); the page asks (askWhich). With
  // main.tex, a PDF in another folder, such as figures/, is never the thesis, nor is
  // the cheat sheet that starters before 0.14 had.
  function sortOut(chosen, picked) {
    var pdfs = chosen.filter(function (c) { return /\.pdf$/i.test(c.file.name) || c.file.type === "application/pdf"; });
    var main = chosen.filter(function (c) { return /(^|\/)main\.tex$/i.test(c.path); }).sort(function (a, b) { return a.path.length - b.path.length; })[0];
    if (main) {
      var top = main.path.replace(/[^/]*$/, "");
      pdfs = pdfs.filter(function (c) { return c.file.name !== "rpi-thesis-cheatsheet.pdf" && /^(?:(?:build|out|output)\/)?[^/]*$/.test(c.path.indexOf(top) ? c.path : c.path.slice(top.length)); });
    }
    var mains = pdfs.filter(function (c) { return /^main\.pdf$/i.test(c.file.name); });
    var pool = picked ? [picked] : mains.length ? mains : pdfs.length === 1 ? pdfs : [];
    var pdf = pool.slice().sort(function (a, b) { return (b.file.lastModified || 0) - (a.file.lastModified || 0); })[0] || null;
    var refs = chosen.filter(function (c) { return REF_FILE.test(c.file.name); });
    // The log of the last compile: main.log, or the only one.
    var logs = chosen.filter(function (c) { return /\.log$/i.test(c.file.name); });
    var mainLogs = logs.filter(function (c) { return /^main\.log$/i.test(c.file.name); });
    var log = (mainLogs.length ? mainLogs : logs.length === 1 ? logs : [])
      .slice().sort(function (a, b) { return (b.file.lastModified || 0) - (a.file.lastModified || 0); })[0] || null;
    return { log: log, texs: refs.filter(function (c) { return /\.tex$/i.test(c.file.name); }), pdf: pdf, pdfs: pdfs.length, list: pdfs, refs: refs, bibs: refs.filter(function (c) { return /\.bib$/i.test(c.file.name); }),
             chosen: chosen };
  }
  function plural(n, one, many) { return n + " " + (n === 1 ? one : many); }
  // "Chosen: build/main.pdf, references.bib, metadata.tex, and 4 chapters."
  function chosenLine(set) {
    var parts = [set.pdf ? set.pdf.path + (set.pdfs > 1 ? " (one of " + set.pdfs + " PDFs)" : "") : ""];
    set.refs.forEach(function (c) { if (!/\.tex$/i.test(c.file.name) || /^(metadata|preamble)\.tex$/i.test(c.file.name)) parts.push(c.path); });
    var chapters = set.refs.filter(function (c) { return /\.tex$/i.test(c.file.name) && !/^(metadata|preamble)\.tex$/i.test(c.file.name); }).length;
    if (chapters) parts.push(plural(chapters, "other .tex file", "other .tex files"));
    if (set.log) parts.push(set.log.path);
    parts = parts.filter(Boolean);
    var line = parts.length > 1 ? parts.slice(0, -1).join(", ") + " and " + parts[parts.length - 1] : parts[0] || "";
    return "Checked: " + line + ".";
  }

  // The checks that need no PDF. Loaded once; any failure is a point that says
  // so, never silence.
  var others = null;
  function classic(name) {
    return new Promise(function (resolve, reject) {
      var tag = document.createElement("script");
      tag.src = base + "../explain/" + name;
      tag.onload = resolve;
      tag.onerror = reject;
      document.head.appendChild(tag);
    });
  }
  function loadOthers() {
    if (!others) {
      others = Promise.all([import(base + "source.js"), classic("core.js"),
        classic("problems.js").catch(function () { /* the error alone, without its known fix */ })]).then(function (all) { return all[0]; });
      others.catch(function () { others = null; });
    }
    return others;
  }
  function explained(text) { return window.ExplainCore.explain(text, window.ExplainProblems, current); }
  function unread(why) {
    return { points: [{ id: "files", state: "unknown", title: "Your other files", pages: [], shows: [], rules: [], summary: why }] };
  }
  // -> {points, asked}: asked is true when no file says the citation style.
  function checkRest(set, style) {
    var read = set.refs.concat(set.log || []);
    if (!read.length) return Promise.resolve({ points: [] });
    if (read.reduce(function (sum, c) { return sum + c.file.size; }, 0) > TEXT_LIMIT)
      return Promise.resolve(unread("Your .bib, .tex, and .log files total more than 5 MB, so they were not checked. Choose the folder that holds only your thesis."));
    return Promise.all([loadOthers()].concat(read.map(function (c) {
      return c.file.text().then(function (text) { return { name: c.path, text: text }; });
    }))).then(function (all) {
      var checks = all[0], files = all.slice(1), log = set.log && files.pop();
      var refs = set.bibs.length ? checks.checkBib(files, style) : { points: [] };
      return { asked: refs.asked, points: checks.checkTex(files.filter(function (f) { return /\.tex$/i.test(f.name); }))
        .concat(log ? checks.checkLog(explained(log.text), log.name, !set.pdf && !set.refs.length) : [], refs.points) };
    }).catch(function () { return unread("These checks could not run here. Reload the page and try again."); });
  }

  // Pasted text: BibTeX entries, a LaTeX error or a log, or a reference list.
  function checkText(style) {
    var text = paste.value;
    stop();
    clearResults();
    checked = null;
    if (names) names.textContent = "";
    if (!/\S/.test(text)) {
      say("Paste an error message, a log, or your references in the box first.");
      paste.focus();
      return;
    }
    if (text.length > TEXT_LIMIT) return fail("That is too much text", "Paste less than 5 MB, or choose the file instead.");
    var mine = ++run;
    State.set(root, status, "working", "Reading the text\u2026", pasteButton);
    loadOthers().then(function (checks) {
      if (mine !== run) return;
      var bib = /^\s*@[A-Za-z]+\s*[{(]/m.test(text), log = bib ? null : explained(text), kind, found;
      if (bib) {
        kind = "your references";
        found = checks.checkBib([{ name: "references.bib", text: text }], style);
      } else if (log.error || log.problem || log.notes.length || /^This is \w*TeX/m.test(text)) {
        kind = "your error message";
        found = { points: checks.checkLog(log, "the text you pasted", true) };
        if (!found.points.length) found.points.push({ id: "log", state: "ok", title: "The log", pages: [], shows: [], rules: [],
                                                       summary: "No LaTeX error found, so the PDF was probably made." });
      } else if (checks.isList(text)) {
        kind = "your reference list";
        found = checks.checkPasted(text, style);
      } else {
        fail("Nothing to check in this text", "It has no LaTeX error, no entry that starts with @, and no reference with a year. For an error, paste the line that starts with ! or names a file and a line, or the whole log. More in", "#what-you-can-check", "What you can check");
        return;
      }
      say("Checked " + kind + ".", "done");
      showResults(found.points, kind, { style: style, again: found.asked && checkText });
    }).catch(function () {
      if (mine === run) fail("The check could not start", "Reload the page and try again.");
    });
  }

  // Several PDFs and none named main.pdf: one button per PDF, largest first.
  function askWhich(chosen, set) {
    if (names) names.textContent = "Chosen: " + plural(set.pdfs, "PDF", "PDFs") + (set.refs.length ? " and " + plural(set.refs.length, "other file", "other files") : "") + ".";
    say("");
    var heading = element("h2", "", "Which PDF is your thesis?");
    results.appendChild(heading);
    results.appendChild(element("p", "", "The folder has several PDFs, and figures can be PDFs too."));
    heading.tabIndex = -1;
    var list = element("p", "tool-actions pdf-check-which");
    set.list.slice().sort(function (a, b) { return b.file.size - a.file.size; }).forEach(function (c, k) {
      var pick = element("button", "button button-secondary", c.path + " (" + Math.max(1, Math.round(c.file.size / 1024)) + " kB)");
      pick.type = "button";
      pick.setAttribute("data-icon", "file");
      pick.addEventListener("click", function () { check(chosen, c); });
      if (k) list.appendChild(document.createTextNode(" "));
      list.appendChild(pick);
    });
    if (set.refs.length || set.log) {
      var none = element("button", "button button-secondary", "None: check my other files");
      none.type = "button";
      none.addEventListener("click", function () { check(chosen.filter(function (c) { return set.list.indexOf(c) < 0; })); });
      list.appendChild(document.createTextNode(" "));
      list.appendChild(none);
    }
    results.appendChild(list);
    input.value = "";
    if (folder) folder.value = "";
    finished();
    heading.focus();
  }

  // No PDF: the other files, and for a thesis folder a point saying so.
  function withoutPdf(set, style) {
    if (names) names.textContent = chosenLine(set);
    var mine = ++run, thesis = set.texs.some(function (c) { return !/^(metadata|preamble)\.tex$/i.test(c.file.name); });
    say("Checking your files\u2026", "working");
    checkRest(set, style).then(function (rest) {
      if (mine !== run) return;
      var title = thesis ? "your thesis files" : set.bibs.concat(set.log || []).map(function (c) { return c.file.name; }).join(", ");
      say("Checked " + title + ".", "done");
      showResults((thesis ? [{ id: "no-pdf", state: "unknown", title: "The PDF", pages: [], shows: [], rules: [],
                     summary: "No PDF was chosen, so only your other files were checked. Compile your thesis, then choose the folder again to check the PDF too." }] : []).concat(rest.points), title,
                  { thesis: thesis, style: style, again: rest.asked && function (next) { withoutPdf(set, next); } });
      input.value = "";
      if (folder) folder.value = "";
      finished();
    });
  }

  function check(chosen, picked, style) {
    if (!chosen || !chosen.length) return;
    style = style || "ieee";
    stop();
    removePrintout();
    clearResults();
    checked = null;
    var set = sortOut(chosen, picked);
    var file = set.pdf && set.pdf.file;
    if (!file && set.pdfs > 1) return askWhich(chosen, set);
    if (!file && (set.bibs.length || set.texs.length || set.log)) return withoutPdf(set, style);
    if (!file) {
      if (names) names.textContent = "Chosen: " + chosen.slice(0, 5).map(function (c) { return c.path; }).join(", ") + (chosen.length > 5 ? ", and " + (chosen.length - 5) + " more" : "");
      var word = chosen.length === 1 && /\.docx?$/i.test(chosen[0].file.name);
      fail(word ? "Save it as a PDF first" : "Nothing to check here",
           word ? "In Word, choose File, then Save As or Export, and pick PDF. Then choose that PDF. More in the"
               : (chosen.length > 1 ? "What you chose has no PDF, .tex, .bib, or .log file. " : chosen[0].file.name + " is not a PDF file. ") +
                 "Choose the PDF your editor made, often main.pdf, next to main.tex or under Download PDF on Overleaf. More in the",
           checklist, "Before you submit");
      input.value = "";
      if (folder) folder.value = "";
      finished();
      return;
    }
    if (names) names.textContent = chosen.length > 1 ? chosenLine(set) : "Chosen: " + file.name;
    var mine = ++run, myJob = job = {};
    function latest() {
      if (mine === run) return;
      var error = new Error("cancelled");
      error.name = "AbortError";
      throw error;
    }
    cancel.hidden = false;
    again.hidden = true;
    say("Loading the PDF reader…", "working");
    var name = file.name;
    var tools;
    load().then(function (loaded) {
      latest();
      tools = loaded;
      say("Reading " + name + "…", "working");
      return file.arrayBuffer();
    }).then(function (bytes) {
      latest();
      return tools.checks.read(tools.pdfjs, new Uint8Array(bytes), function (page, total) {
        if (mine !== run) return;
        say("Reading page " + page + " of " + total + "…", "working");
        status.style.setProperty("--done", total ? page / total : 0);
      }, myJob);
    }).then(function (data) {
      latest();
      var found = tools.checks.analyse(data, { current: current, changes: changes, rules: oge });
      checked = { file: file, size: data.fileSize };
      if (chosen.length > 1 && data.pages.length < 3) {   // from a folder: perhaps a figure
        found.unshift({ id: "which-pdf", state: "check", title: "Is this your thesis?", pages: [], shows: [], rules: [],
                        summary: set.pdf.path + " has only " + plural(data.pages.length, "page", "pages") +
                                 ", so it may be a figure or another PDF. If so, choose the thesis PDF itself." });
      }
      if (chosen.length > 1) say("Checking your other files…", "working");
      return checkRest(set, style).then(function (rest) {
        latest();
        var title = name + (set.bibs.length ? " and " + set.bibs.map(function (c) { return c.file.name; }).join(", ") : "");
        say("Checked " + title + ".", "done");
        showResults(found.concat(rest.points), title,
                    { thesis: true, style: style, again: rest.asked && function (next) { check(chosen, picked, next); } });
      });
    }).catch(function (error) {
      if (mine !== run) return;  // replaced or cancelled: the newer state stays
      clearResults();
      checked = null;
      if (error && error.message === "reader") {
        fail("The PDF reader did not start", location.protocol === "file:"
          ? "This browser does not let a page opened from a file start the PDF reader. Open \"Check your thesis\" on the toolkit's website instead; your PDF still stays on your computer. Or check by eye with the"
          : "It could not be loaded, perhaps because the connection dropped. Reload the page and try again, or check by eye with the",
          checklist, "Before you submit");
      } else if (error && error.name === "PasswordException") {
        fail("This PDF has a password", name + " is protected, so the checker cannot open it. Check a copy saved without the password, as your editor makes it. More in the",
             checklist, "Before you submit");
      } else {
        fail("This file could not be read as a PDF", name + " may be damaged or only partly saved. Compile again, then choose the new PDF. If it happens again, see",
             pageLink("help") ? pageLink("help") + "#clean-recompile" : "", "Clean recompile");
      }
    }).then(function () {
      if (mine !== run) return;
      job = null;
      finished();
      input.value = "";
      if (folder) folder.value = "";
    });
  }

  cancel.addEventListener("click", function () {
    stop();
    input.value = "";
    clearResults();
    checked = null;
    say("Check cancelled. Choose a file to start again.");
    input.focus();
  });
  again.addEventListener("click", function () {
    stop();
    removePrintout();
    clearResults();
    checked = null;
    if (names) names.textContent = "";
    paste.value = "";
    say("");
    again.hidden = true;
    input.focus();
    input.click();
  });
  // While a check runs, the button cannot be pressed again; a dropped PDF still replaces it.
  drop.addEventListener("click", function (event) {
    if (button && button.hasAttribute("data-busy")) event.preventDefault();
  });

  if (sample && example) {
    example.hidden = false;
    example.addEventListener("click", function () {
      if (button && button.hasAttribute("data-busy")) return;
      say("Loading the sample thesis…", "working");
      fetch(sample).then(function (response) {
        if (!response.ok) throw new Error("sample");
        return response.blob();
      }).then(function (blob) {
        check([{ file: new File([blob], "sample-thesis.pdf", { type: "application/pdf" }), path: "sample-thesis.pdf" }]);
        if (names) names.textContent = "Example: the starter's sample thesis, as it comes, so it still has sample text.";
      }).catch(function () {
        fail("The example could not be loaded", "The connection may have dropped. Reload the page, or choose your own PDF.");
      });
    });
    if (location.hash === "#example") example.click();   // from the Toolbox page
  }
  // Files, folders, and ZIPs are opened by site/folder.js, loaded with the page:
  // a drop's folders can only be asked for at once.
  function open(found) {
    return found.then(check, function (error) {
      fail("This ZIP could not be read", "It may be damaged or only partly saved. Download it again, or unzip it and choose the folder.");
    });
  }
  input.addEventListener("change", function () {
    var files = Array.prototype.slice.call(input.files);
    open(helper().then(function (api) { return api.opened(files); }));
  });
  pasteButton.addEventListener("click", function () { checkText("ieee"); });
  paste.addEventListener("input", function () {
    if (!results.textContent) return;
    clearResults();
    say("");
  });
  // From guide search: #text=... carries a pasted error or entry in the
  // address's fragment, which the browser never sends. Read it once, then drop it.
  if (/^#text=/.test(location.hash)) {
    try { paste.value = decodeURIComponent(location.hash.slice(6)).slice(0, TEXT_LIMIT); } catch (_) { paste.value = ""; }
    history.replaceState(null, "", location.pathname + location.search);
    if (paste.value) checkText("ieee");
  }
  if (location.hash === "#paste") paste.focus();
  // Chrome and Edge on a computer: the folder is picked and remembered, so the Settings builder can
  // save into it and "Check ... again" reads it without choosing it again.
  var remembered = root.querySelector(".pdf-check-remembered");
  var folders = null;
  function helper() {
    if (!folders) {
      folders = import(base + "../folder.js");
      folders.catch(function () { folders = null; });
    }
    return folders;
  }
  function showRemembered(name) {
    if (!remembered) return;
    remembered.hidden = !name;
    remembered.textContent = name ? "Check \u201c" + name + "\u201d again" : "";
  }
  function checkFolder(fresh) {
    if (button && button.hasAttribute("data-busy")) return;
    helper().then(function (api) {
      return api.folder("read", fresh).then(function (dir) {
        if (!dir) return;
        showRemembered(dir.name);
        say("Reading " + dir.name + "\u2026", "working");
        return api.files(dir).then(function (found) {
          if (found.length) check(found);
          else fail("The folder is empty", dir.name + " has no files. Choose the folder that holds main.tex and main.pdf.");
        });
      });
    }).catch(function () {
      fail("The folder could not be read", "Choose it again, or drop it here.");
    });
  }
  var pickable = typeof window.showDirectoryPicker === "function";
  if (pickable && folderButton) {
    folderButton.hidden = false;
    folderButton.addEventListener("click", function () { checkFolder(true); });
    try { showRemembered(localStorage.getItem("rpi-thesis-toolkit:folder") || ""); } catch (e) { /* storage blocked */ }
    if (remembered) remembered.addEventListener("click", function () { checkFolder(false); });
  } else if (folder && folderButton && "webkitdirectory" in folder && !/Android|iPhone|iPad/.test(navigator.userAgent)) {
    // "Choose a folder": where the browser can pick folders (not on phones).
    folderButton.hidden = false;
    folderButton.addEventListener("click", function () {
      if (button && button.hasAttribute("data-busy")) return;
      folder.click();
    });
    folder.addEventListener("change", function () {
      var files = Array.prototype.slice.call(folder.files);
      open(helper().then(function (api) { return api.opened(files); }));
    });
  }
  helper().catch(function () {});
  var onDrop = function (event) {
    var files = Array.prototype.slice.call(event.dataTransfer.files);
    var entries = Array.prototype.map.call(event.dataTransfer.items || [], function (item) { return item.webkitGetAsEntry ? item.webkitGetAsEntry() : null; });
    open(helper().then(function (api) { return api.opened(files, entries); }));
  };
  if (State.dropZone) State.dropZone(drop, onDrop);
  else drop.addEventListener("drop", function (event) { event.preventDefault(); onDrop(event); });
})();
