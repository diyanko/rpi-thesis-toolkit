// "Share a copy, bring back the edits" (docs/get-feedback.md): the page part.
// An extra only: with JavaScript off the page explains how to do it by hand.
//
// The student opens the thesis once (a folder, or a project ZIP from
// Overleaf), then makes a Word copy (copy.js, worker.js) or opens the file
// someone sent back (core.js). Everything is read in this browser tab;
// nothing is uploaded. Chapters are written only when the student presses the
// button, after a copy of each is kept beside it (.bak), or are downloaded.
(function () {
  "use strict";
  var root = document.querySelector("[data-feedback]");
  var script = document.currentScript;
  if (!root || !script) return;
  var base = script.src.replace(/[^/]*$/, "");
  var status = root.querySelector(".tool-status");
  var result = root.querySelector(".tool-results");
  var steps = root.querySelector("[data-feedback-steps]");
  var part = root.querySelector("select");
  var openButton = root.querySelector("[data-feedback-folder]");
  var again = root.querySelector("[data-feedback-remembered]");
  var openZone = root.querySelector("[data-feedback-open]"), openName = root.querySelector("[data-feedback-name]");
  var copyButton = root.querySelector("[data-feedback-copy]");
  var zipInput = root.querySelector("#feedback-zip"), folderInput = root.querySelector("#feedback-folder");
  var theirs = root.querySelector("#feedback-file");
  var MAX_SIZE = 200e6;
  var State = window.ToolState || { set: function (r, s, state, c) { s.textContent = typeof c === "string" ? c : c ? c.title + ". " + c.text : ""; } };
  var thesis = null;     // {name, dir, files: [{path, text, file}], chapters}

  function say(text, state, button) { State.set(root, status, state || "", text, button); }
  function fail(title, text, href, link) { State.set(root, status, "error", { title: title, text: text, href: href, link: link }); }
  function busy() { return root.hasAttribute("aria-busy"); }
  function el(tag, text, attrs) {
    var node = document.createElement(tag);
    if (text) node.textContent = text;
    Object.keys(attrs || {}).forEach(function (name) { node.setAttribute(name, attrs[name]); });
    return node;
  }
  function count(n, one, many) { return n + " " + (n === 1 ? one : many); }
  function today() {
    var d = new Date();
    return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
  }
  function download(name, data, type) {
    var url = URL.createObjectURL(new Blob(Array.isArray(data) ? data : [data], { type: type || "application/octet-stream" }));
    var a = el("a", "", { href: url, download: name });
    document.body.appendChild(a).click();
    a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 60000);
  }
  function bytesOf(file) { return file.arrayBuffer().then(function (b) { return new Uint8Array(b); }); }
  function load(name) {   // a script beside this one, once
    load.done = load.done || {};
    return load.done[name] = load.done[name] || new Promise(function (resolve, reject) {
      var tag = el("script", "", { src: base + name });
      tag.onload = resolve;
      tag.onerror = function () { delete load.done[name]; reject(new Error(name)); };
      document.head.appendChild(tag);
    });
  }
  function core() { return Promise.all([load("core.js"), load("../convert/core.js")]); }

  // ---------- The thesis ----------
  function shared(name) { return import(base + "../" + name); }   // site/folder.js, site/zip.js
  function close() {
    result.textContent = "";
    steps.hidden = true;
    openZone.hidden = false;
    thesis = null;
  }
  // found: [{path, file}], as site/folder.js gives them
  function open(found, name, dir) {
    close();
    say("Reading " + name + "\u2026", "working");
    return core().then(function () {
      return Promise.all(found.map(function (f) {
        if (!/\.(tex|bib)$/i.test(f.path)) return f;
        return bytesOf(f.file).then(function (data) { f.text = decode(data); return f; });
      }));
    }).then(function (files) {
      var chapters = window.FeedbackCore.chapters(files.filter(function (f) { return /\.tex$/i.test(f.path); }));
      if (!chapters.length) {
        fail("No chapters found", name + " has no .tex files with text in them. Choose the folder that holds main.tex.");
        return;
      }
      thesis = { name: name, dir: dir || null, files: files, chapters: chapters };
      part.textContent = "";
      part.appendChild(el("option", "The whole thesis", { value: "" }));
      chapters.filter(function (c) { return !/(^|\/)main\.tex$/.test(c.name); }).forEach(function (c) {
        part.appendChild(el("option", title(c) , { value: c.name }));
      });
      openName.textContent = name;
      steps.hidden = false;
      openZone.hidden = true;
      say("Ready: " + count(chapters.length, "file with text", "files with text") + ".", "done");
    }).catch(function () { fail("The thesis could not be read", "Choose the folder again, or drop it here."); });
  }
  function decode(data) {
    try { return new TextDecoder("utf-8", { fatal: true }).decode(data); } catch (e) { return new TextDecoder("latin1").decode(data); }
  }
  function title(chapter) {   // "Introduction (chapters/01-introduction.tex)"
    var m = /\\(?:front)?chapter\*?\s*(?:\[[^\]]*\])?\s*\{([^{}]*)\}/.exec(chapter.source);
    return (m ? m[1].replace(/\s+/g, " ").trim() + " (" + chapter.name + ")" : chapter.name);
  }
  // A chosen or dropped folder, or the project ZIP from Overleaf.
  function openFiles(files, entries) {
    var first = files[0], path = first && first.webkitRelativePath;
    var name = path ? path.split("/")[0] : entries && entries[0] ? entries[0].name : first ? first.name : "Your thesis";
    say("Reading " + name + "\u2026", "working");
    shared("folder.js").then(function (api) { return api.opened(files, entries); }).then(function (found) {
      var top = found.length ? found[0].path.split("/")[0] + "/" : "";   // the folder itself is not part of each path
      if (found.every(function (f) { return f.path.indexOf(top) === 0; })) found.forEach(function (f) { f.path = f.path.slice(top.length); });
      return open(found, name);
    }).catch(function () { fail(name + " could not be read", "Choose the folder that holds main.tex, or download the project ZIP from Overleaf again."); });
  }

  // ---------- A Word copy ----------
  function makeCopy() {
    if (busy() || !thesis) return;
    var only = part.value, name = (only ? only.split("/").pop().replace(/\.tex$/, "") : "thesis") + "-" + today() + ".docx";
    say("Making the Word copy\u2026", "working", copyButton);
    load("copy.js").then(function () {
      var ready = window.FeedbackCopy.prepare(thesis.files, only), files = {};
      files["in.tex"] = new TextEncoder().encode(ready.tex);
      files["refs.bib"] = new TextEncoder().encode(ready.bib);
      return ready.images.reduce(function (before, image) {
        var file = thesis.files.filter(function (f) { return f.path === image.path; })[0];
        return before.then(function () { return picture(file); }).then(function (data) { files[image.name] = data; });
      }, Promise.resolve()).then(function () {
        return pandoc({ from: "latex", to: "docx", "input-files": ["in.tex"], "output-file": "out.docx", standalone: true,
                        citeproc: Boolean(ready.bib), bibliography: ready.bib ? ["refs.bib"] : [],
                        metadata: { title: only ? "" : ready.title } }, files);
      });
    }).then(function (output) { return shared("zip.js").then(function (api) {
      return api.unzip(output).then(window.FeedbackCopy.finish).then(api.zip);
    }); }).then(function (data) {
      download(name, data, "application/vnd.openxmlformats-officedocument.wordprocessingml.document");
      say(name + " is in your downloads. Track changes is already on, so just send it.", "done");
    }).catch(function (error) {
      if (/^pandoc \d|fetch|import/i.test(error.message)) fail("The converter could not be loaded", "Check your internet connection and try again. It is needed only the first time.");
      else fail("The Word copy could not be made", "Something in the LaTeX could not be converted. Compile first and fix any errors, or try one chapter at a time.",
                "help.html#ask-for-help", "Ask for help");
    });
  }
  function pandoc(options, files) {
    return import(base + "pandoc.js").then(function (api) {
      return api.pandoc(options, files, function (part) {
        say(part < 1 ? "Getting the converter (17 MB, only the first time)\u2026" : "Making the Word copy\u2026", "working", copyButton);
        if (part < 1) status.style.setProperty("--done", part);
      });
    });
  }
  // Word shows PNG and JPEG; PDF and SVG figures are drawn as PNG.
  function picture(file) {
    return bytesOf(file.file).then(function (data) {
      if (/\.(png|jpe?g|gif)$/i.test(file.path)) return data;
      var canvas = document.createElement("canvas"), drawn;
      if (/\.pdf$/i.test(file.path)) {
        drawn = pdfjs().then(function (lib) { return lib.getDocument({ data: data, isEvalSupported: false }).promise; }).then(function (doc) {
          return doc.getPage(1).then(function (page) {
            var view = page.getViewport({ scale: 1 }), scaled = page.getViewport({ scale: Math.min(4, 1600 / view.width) });
            canvas.width = scaled.width;
            canvas.height = scaled.height;
            return page.render({ canvasContext: canvas.getContext("2d"), viewport: scaled, canvas: canvas }).promise;
          });
        });
      } else drawn = new Promise(function (resolve, reject) {
        var image = new Image();
        image.onload = function () {
          canvas.width = 1600;
          canvas.height = Math.round(1600 * (image.height || 1) / (image.width || 1));
          canvas.getContext("2d").drawImage(image, 0, 0, canvas.width, canvas.height);
          URL.revokeObjectURL(image.src);
          resolve();
        };
        image.onerror = reject;
        image.src = URL.createObjectURL(new Blob([data], { type: "image/svg+xml" }));
      });
      return drawn.catch(function () { canvas.width = 800; canvas.height = 300; }).then(function () {   // unreadable: an empty box keeps its place
        return new Promise(function (resolve) { canvas.toBlob(resolve, "image/png"); });
      }).then(bytesOf);
    });
  }
  function pdfjs() {
    return import(base + "../pdf-check/pdfjs/pdf.min.mjs").then(function (lib) {
      lib.GlobalWorkerOptions.workerSrc = base + "../pdf-check/pdfjs/pdf.worker.min.mjs";
      return lib;
    });
  }

  // ---------- What they sent back ----------
  function bringBack(file) {
    if (busy() || !file || !thesis) return;
    var kind = (/\.(docx|pdf|tex|zip)$/i.exec(file.name) || [])[1];
    result.textContent = "";
    if (!kind) {
      fail("Choose a .docx, .pdf, .tex, or .zip file", /\.(doc|odt|pages|rtf)$/i.test(file.name)
        ? "Open " + file.name + " in its own program and save it as Word (.docx)." : file.name + " is not one of these.");
      return;
    }
    if (file.size > MAX_SIZE) { fail("That file is too large", file.name + " is over 200 MB."); return; }
    say("Reading " + file.name + "\u2026", "working");
    var C = window.FeedbackCore;
    bytesOf(file).then(function (data) {
      kind = kind.toLowerCase();
      if (kind === "docx") return unzip(data).then(function (files) {
        var parts = C.wordParts(files);
        if (!parts["word/document.xml"]) throw new Error("word");
        return C.fromWord(C.readWord(parts), thesis.chapters);
      });
      if (kind === "pdf") return notes(data).then(function (list) { return C.fromPdf(list, thesis.chapters); });
      if (kind === "tex") return C.fromTex({ name: file.name, source: decode(data) }, thesis.chapters);
      return unzip(data).then(function (files) {
        return Object.keys(files).filter(function (n) { return /\.tex$/i.test(n) && !/__MACOSX/.test(n); }).reduce(function (sum, n) {
          sum.edits = sum.edits.concat(C.fromTex({ name: n, source: decode(files[n]) }, thesis.chapters).edits);
          return sum;
        }, { edits: [] });
      });
    }).then(function (found) { show(found, file.name, kind); }).catch(function (error) {
      fail(file.name + " could not be read", error && error.name === "PasswordException" ? "It has a password. Ask for a copy without one."
        : "Open it in its own program, save it again, and choose the new copy.");
    });
  }

  function unzip(data) { return shared("zip.js").then(function (api) { return api.unzip(data); }); }

  // The comments of a PDF, each with the words it marks.
  function notes(data) {
    var out = [];
    return pdfjs().then(function (lib) { return lib.getDocument({ data: data, isEvalSupported: false }).promise; }).then(function (doc) {
      var turn = Promise.resolve();
      for (var n = 1; n <= doc.numPages; n++) turn = turn.then(page.bind(null, doc, n));
      return turn.then(function () { return out; });
    });
    function page(doc, n) {
      return doc.getPage(n).then(function (p) {
        return p.getAnnotations().then(function (list) {
          list = list.filter(function (a) { return !/^(?:Link|Widget|Popup)$/.test(a.subtype || ""); });
          if (!list.length) return;
          return p.getTextContent().then(function (content) {
            var items = content.items.filter(function (i) { return i.str && i.str.trim(); });
            var byId = {};
            list.forEach(function (a) { byId[a.id] = a; });
            var replaced = {};   // "Replace text" is a caret and a crossed-out phrase that name each other
            list.forEach(function (a) {
              var other = a.inReplyTo && byId[a.inReplyTo], pair = other ? [a, other] : [];
              var caret = pair.filter(function (x) { return x.subtype === "Caret"; })[0], strike = pair.filter(function (x) { return x.subtype === "StrikeOut"; })[0];
              if (caret && strike) { replaced[strike.id] = note(caret) || note(strike); replaced[caret.id] = ""; }
            });
            list.sort(function (a, b) { return b.rect[3] - a.rect[3] || a.rect[0] - b.rect[0]; }).forEach(function (a) {
              var said = note(a), marked = words(items, a), put = replaced[a.id];
              var parent = a.inReplyTo && byId[a.inReplyTo];
              if (put === "" || put === undefined && parent && !said) return;
              if (parent && !marked.quote) marked = words(items, parent);
              var kind = { StrikeOut: "Crossed out", Ink: "Drawn or written by hand", Caret: "Insert here", Highlight: "Highlighted",
                           Underline: "Underlined", Squiggly: "Underlined" }[a.subtype] || "Marked";
              out.push({ quote: marked.quote, context: marked.context, page: n, who: a.titleObj && a.titleObj.str || "",
                         text: put ? "Replace with \u201c" + put + "\u201d" : (a.subtype === "Caret" && said ? "Insert here: " : "") + (said || kind + "."),
                         cross: a.subtype === "StrikeOut" && (Boolean(put) || !said), put: put || "" });
            });
          });
        });
      });
    }
    function note(a) { return (a.contentsObj && a.contentsObj.str || "").trim(); }
    function words(items, a) {
      var boxes = [], q = a.quadPoints ? Array.prototype.concat.apply([], Array.prototype.map.call(a.quadPoints, function (v) {
        return typeof v === "number" ? v : Array.prototype.concat.apply([], v.map(function (o) { return [o.x, o.y]; }));
      })) : [];
      for (var k = 0; k + 7 < q.length; k += 8) {
        var xs = [q[k], q[k + 2], q[k + 4], q[k + 6]], ys = [q[k + 1], q[k + 3], q[k + 5], q[k + 7]];
        boxes.push([Math.min.apply(0, xs), Math.min.apply(0, ys), Math.max.apply(0, xs), Math.max.apply(0, ys)]);
      }
      var rect = a.rect || [0, 0, 0, 0], quote = [], near = [];
      var low = boxes.length ? Math.min.apply(0, boxes.map(function (b) { return b[1]; })) : rect[1];
      var high = boxes.length ? Math.max.apply(0, boxes.map(function (b) { return b[3]; })) : rect[3];
      items.forEach(function (i) {
        var x = i.transform[4], y = i.transform[5] + (i.height || 10) * 0.3, w = i.width || 1;
        if (y > low - 30 && y < high + 30) near.push(i.str);
        boxes.forEach(function (b) {
          if (y < b[1] || y > b[3] || x > b[2] || x + w < b[0]) return;
          var from = Math.round((b[0] - x) / w * i.str.length), to = Math.round((b[2] - x) / w * i.str.length);
          quote.push(whole(i.str, Math.max(0, from), Math.min(i.str.length, to)));
        });
      });
      // Letter widths are estimates, so an end inside a word moves to the nearer end of that word.
      function whole(str, from, to) {
        var out = "";
        str.replace(/\S+/g, function (word, at) {
          var inside = Math.min(to, at + word.length) - Math.max(from, at);
          if (inside * 2 > word.length) out += (out ? " " : "") + word;
          return word;
        });
        return out;
      }
      function join(list) { return list.join(" ").replace(/(\p{Ll})- (?=\p{Ll})/gu, "$1").replace(/\s+/g, " ").trim(); }
      return { quote: join(quote), context: join(near) };
    }
  }

  // ---------- The list ----------
  function where(item) {
    var parts = [];
    if (item.file) parts.push(item.file + ", line " + item.line);
    if (item.page) parts.push("PDF page " + item.page);
    if (item.who) parts.push(item.who);
    return parts.join(" \u00b7 ");
  }
  var from = "";   // who sent it, when it is one person: then their name is not on every card
  function card(item, body, tick) {
    var li = el("li", "", { "class": "search-list-item" });
    var head = li.appendChild(el("div", "", { "class": "search-list-head" }));
    head.appendChild(el("p", [item.line ? "Line " + item.line : "", item.page ? "PDF page " + item.page : "", from ? "" : item.who].filter(Boolean).join(" \u00b7 ") || "Place not found",
                        { "class": "search-list-where" }));
    var label = head.appendChild(el("label", "", { "class": "tool-done" }));
    item.box = label.appendChild(el("input", "", { type: "checkbox" }));
    label.appendChild(document.createTextNode(tick));
    li.appendChild(body);
    return li;
  }
  function shown(text) { return text.replace(/\ufffc/g, "[\u2026]"); }   // an equation or a number
  function change(item) {
    var p = el("p", "", { "class": "feedback-text" });
    p.appendChild(document.createTextNode(shown(item.before)));
    if (item.removed) p.appendChild(el("del", shown(item.removed)));
    if (/^\n/.test(item.added) && item.before) p.appendChild(el("br"));
    if (item.added) p.appendChild(el("ins", shown(item.added.trim() ? item.added.replace(/^\n+|\n+$/g, "") : item.added)));
    if (/\S\s*\n$/.test(item.added) && item.after) p.appendChild(el("br"));
    p.appendChild(document.createTextNode(shown(item.after)));
    return p;
  }
  function comment(item) {
    var body = el("div");
    if (item.quote) body.appendChild(el("p", "\u201c" + item.quote.slice(0, 200) + (item.quote.length > 200 ? "\u2026" : "") + "\u201d", { "class": "feedback-quote" }));
    body.appendChild(el("p", item.text, { "class": "feedback-said" }));
    return body;
  }
  function order(item) {   // the thesis's own order; what has no place comes last
    var at = thesis.chapters.map(function (c) { return c.name; }).indexOf(item.file);
    return at < 0 ? thesis.chapters.length : at;
  }
  function section(heading, note, items, make) {
    result.appendChild(el("h3", heading));
    if (note) result.appendChild(el("p", note));
    var last, list;
    items.sort(function (a, b) { return order(a) - order(b) || (a.line || 0) - (b.line || 0) || (a.page || 0) - (b.page || 0); }).forEach(function (item) {
      if (!list || item.file !== last) {   // each chapter's name once
        var chapter = thesis.chapters.filter(function (c) { return c.name === item.file; })[0];
        result.appendChild(el("h4", chapter ? title(chapter) : item.file || "Elsewhere"));
        list = result.appendChild(el("ul", "", { "class": "search-list-items", role: "list" }));
        last = item.file;
      }
      list.appendChild(make(item));
    });
  }

  function show(found, name, kind) {
    var ready = found.edits.filter(function (e) { return !e.why; }), hand = found.edits.filter(function (e) { return e.why; });
    var comments = found.comments || [], missing = found.missing || [];
    result.textContent = "";
    var left = [];
    if (found.formatting) left.push(count(found.formatting, "formatting change", "formatting changes") + " (LaTeX does the formatting)");
    if (found.joins) left.push(count(found.joins, "place", "places") + " where two paragraphs were joined");
    if (found.splits) left.push(count(found.splits, "place", "places") + " where a paragraph was split in two");
    if (missing.length) left.push(count(missing.length, "paragraph", "paragraphs") + " of yours that their file does not have (" + missing.slice(0, 5).map(where).join("; ") + (missing.length > 5 ? "; \u2026" : "") + ")");
    if (found.untracked) left.push("changes to the title or the reference list, which show only with track changes on");
    if (!found.edits.length && !comments.length && !left.length) {
      if (found.unknown) fail("That file does not match a chapter", "Its text is too different from the chapters that are open. Check that it is from this thesis.");
      else say("No changes or comments in " + name + ".", "done");
      return;
    }
    var people = found.edits.concat(comments).map(function (e) { return e.who || ""; });
    from = people.every(function (who) { return who === people[0]; }) && people[0] || "";
    say("");
    var parts = [];
    if (ready.length) parts.push(count(ready.length, "change", "changes") + " ready");
    if (hand.length) parts.push(count(hand.length, "change", "changes") + " to make by hand");
    if (comments.length) parts.push(count(comments.length, "comment", "comments"));

    // The answer and its button first; every change and comment under it.
    var top = result.appendChild(el("div", "", { "class": "tool-card" }));
    var head = top.appendChild(el("h2", name + (from ? " from " + from : "") + ": " + (parts.join(", ") || "no changes or comments"), { tabindex: "-1" }));
    if (found.untracked) top.appendChild(el("p", "Track changes was off, so their text was compared with yours. If you have rewritten something since you sent it, untick it below."));
    var row = top.appendChild(el("p", "", { "class": "tool-actions" }));
    var todo = hand.concat(comments);
    if (ready.length) {
      var button = row.appendChild(el("button", "", { type: "button", "class": "button", "data-icon": "check" }));
      var update = function () {
        var n = ready.filter(function (e) { return e.box.checked; }).length;
        button.textContent = "Put " + count(n, "change", "changes") + " in my chapters";
        button.disabled = !n;
      };
      button.addEventListener("click", function () { save(ready, button); });
      section("Changes", "Untick any you do not want. Nothing changes until you press the button.", ready, function (item) {
        var li = card(item, change(item), "Use it");
        item.box.checked = true;
        item.box.addEventListener("change", update);
        return li;
      });
      update();
    }
    if (todo.length) {
      var list = row.appendChild(el("button", "Download the to-do list", { type: "button", "class": "button button-secondary", "data-icon": "download" }));
      list.addEventListener("click", function () { download("feedback-" + today() + ".md", checklist(todo, name), "text/markdown"); });
      section("For you to do", hand.length ? "Comments, and changes that touch a number, an equation, a citation, or text that has changed since." : "", todo, function (item) {
        return card(item, item.why ? change(item) : comment(item), "Done");
      });
    }
    if (!row.childNodes.length) row.remove();
    if (left.length) result.appendChild(el("p", "Not listed: " + left.join(", and ") + ".", { "class": "feedback-fine" }));
    head.focus();
  }
  function checklist(todo, name) {   // plain text that any editor opens
    return "# Feedback from " + name + "\n\n" + todo.map(function (e) {
      return "- [" + (e.box.checked ? "x" : " ") + "] " + (where(e) || "Place not found") + "\n  " +
        (!e.why ? (e.quote ? "\"" + e.quote + "\": " : "") + e.text.replace(/\n/g, "\n  ")
          : e.removed && e.added ? "Change \"" + e.removed + "\" to \"" + e.added.trim() + "\""
          : e.added ? "Add \"" + e.added.trim() + "\"" + (e.before ? " after \"" + e.before + "\"" : e.after ? " before \"" + e.after + "\"" : "") : "Delete \"" + e.removed + "\"") + "\n";
    }).join("\n");
  }

  // Into the folder when the browser may write there; otherwise as downloads.
  function save(ready, button) {
    if (busy()) return;
    var use = ready.filter(function (e) { return e.box.checked; });
    var changed = thesis.chapters.map(function (c) {
      var mine = use.filter(function (e) { return e.file === c.name; });
      if (!mine.length) return null;
      var file = thesis.files.filter(function (f) { return f.path === c.name; })[0];
      var text = window.FeedbackCore.apply(c, mine);
      return { name: c.name, before: file.text, text: /\r\n/.test(file.text) ? text.replace(/\n/g, "\r\n") : text, file: file };
    }).filter(Boolean);
    say("Saving\u2026", "working", button);
    var written = thesis.dir ? shared("folder.js").then(function (api) { return api.saveChapters(thesis.dir, changed); }) : Promise.resolve(false);
    written.then(function (ok) {
      if (ok === "changed") {
        fail("A chapter has changed since it was opened", "Open the thesis folder again, then their file, so nothing you wrote is lost.");
        return;
      }
      if (ok) return done("They are in your chapters (" + changed.map(function (c) { return c.name; }).join(", ") + "). Compile to see them. The earlier version of each file is beside it, ending in .bak.");
      var pack = changed.length === 1 ? Promise.resolve(new TextEncoder().encode(changed[0].text))
        : shared("zip.js").then(function (api) {
          return api.zip(changed.reduce(function (all, c) { all[c.name] = c.text; return all; }, {}));
        });
      return pack.then(function (data) {
        download(changed.length === 1 ? changed[0].name.split("/").pop() : "changed-chapters.zip", data);
        done((changed.length === 1 ? "The changed chapter is" : "The changed chapters are") + " in your downloads. Put " +
             (changed.length === 1 ? "it" : "them") + " in place of the old: in your thesis folder, or on Overleaf with Upload.");
      });
    }).catch(function () { fail("The chapters could not be saved", "Close them in other programs and try again. Nothing was lost: the earlier versions end in .bak."); });
    function done(text) {
      changed.forEach(function (c) { c.file.text = c.text; });
      thesis.chapters = window.FeedbackCore.chapters(thesis.files.filter(function (f) { return /\.tex$/i.test(f.path); }));
      ready.forEach(function (e) { e.box.disabled = true; });
      button.disabled = true;
      say(count(use.length, "change", "changes") + " made. " + text, "done");
    }
  }

  // ---------- A made-up example ----------
  function example() {
    var tex = "\\chapter{Introduction}\nWinter crops are often overlooked. This thesis explains why they matters, and how\n" +
      "small farms can grow them without heating~\\autocite{lee2020}. Results are \\emph{very} promising.\n\n" +
      "\\section{Research question}\nWhich crops grow best below freezing?\n";
    var by = " w:id=\"1\" w:author=\"Prof. Example\"", ns = " xmlns:w=\"http://schemas.openxmlformats.org/wordprocessingml/2006/main\"";
    function t(s) { return "<w:r><w:t>" + s + "</w:t></w:r>"; }
    function del(s) { return "<w:del" + by + "><w:r><w:delText>" + s + "</w:delText></w:r></w:del>"; }
    function ins(s) { return "<w:ins" + by + ">" + t(s) + "</w:ins>"; }
    var parts = { "word/document.xml": "<w:document" + ns + "><w:body><w:p>" + t("Winter crops are often overlooked. This thesis explains why they ") +
      del("matters") + ins("matter") + t(", and how small farms can grow them without heating (Lee 2020). Results are ") + del("very ") + t("promising.") + "</w:p><w:p>" +
      t("Which crops ") + "<w:commentRangeStart w:id=\"5\"/>" + t("grow best") + "<w:commentRangeEnd w:id=\"5\"/><w:r><w:commentReference w:id=\"5\"/></w:r>" + t(" below freezing?") +
      "</w:p></w:body></w:document>", "word/comments.xml": "<w:comments" + ns + "><w:comment w:id=\"5\" w:author=\"Prof. Example\"><w:p>" + t("Best by yield, or by taste? Say which.") + "</w:p></w:comment></w:comments>" };
    var file = { path: "chapters/01-introduction.tex", file: new File([tex], "01-introduction.tex") };
    open([file], "The example").then(function () {
      show(window.FeedbackCore.fromWord(window.FeedbackCore.readWord(parts), thesis.chapters), "example.docx", "docx");
    });
  }

  // ---------- Buttons ----------
  function remember(name) {
    again.hidden = !name;
    again.textContent = name ? "Open \u201c" + name + "\u201d again" : "";
  }
  if (typeof window.showDirectoryPicker === "function") {
    var pick = function (fresh) {
      if (busy()) return;
      shared("folder.js").then(function (api) {
        return api.folder("read", fresh).then(function (dir) {
          if (!dir) return;
          remember(dir.name);
          say("Reading " + dir.name + "\u2026", "working");
          return api.files(dir).then(function (found) { return open(found, dir.name, dir); });
        });
      }).catch(function () { fail("The folder could not be read", "Choose it again, or drop it here."); });
    };
    openButton.addEventListener("click", function () { pick(true); });
    again.addEventListener("click", function () { pick(false); });
    try { remember(localStorage.getItem("rpi-thesis-toolkit:folder") || ""); } catch (e) { /* storage blocked */ }
  } else {
    openButton.addEventListener("click", function () { if (!busy()) folderInput.click(); });
  }
  folderInput.addEventListener("change", function () {
    if (folderInput.files.length) openFiles(Array.from(folderInput.files));
  });
  zipInput.addEventListener("change", function () { if (zipInput.files[0]) openFiles([zipInput.files[0]]); zipInput.value = ""; });
  theirs.addEventListener("change", function () { bringBack(theirs.files[0]); theirs.value = ""; });
  copyButton.addEventListener("click", makeCopy);
  root.querySelector("[data-feedback-example]").addEventListener("click", function () { if (!busy()) example(); });
  function zone(node, act) {
    if (State.dropZone) State.dropZone(node, act);
    else { node.addEventListener("dragover", function (e) { e.preventDefault(); }); node.addEventListener("drop", function (e) { e.preventDefault(); act(e); }); }
  }
  root.querySelector("[data-feedback-close]").addEventListener("click", function () {
    if (busy()) return;
    close();
    say("");
    openButton.focus();
  });
  zone(openZone, function (event) {
    var files = Array.from(event.dataTransfer.files), entries = Array.from(event.dataTransfer.items || [], function (item) { return item.webkitGetAsEntry ? item.webkitGetAsEntry() : null; });
    if (!files.length) return;
    if (/\.zip$/i.test(files[0].name) || entries[0] && entries[0].isDirectory) openFiles(files, entries);
    else fail("Drop your thesis folder here", "Drop the whole folder that holds main.tex, or the project ZIP from Overleaf.");
  });
  zone(theirs.previousElementSibling, function (event) { bringBack(event.dataTransfer.files[0]); });
  root.hidden = false;
  var note = document.querySelector("[data-feedback-nojs]");
  if (note) note.hidden = true;
  if (location.hash === "#example") example();
})();
