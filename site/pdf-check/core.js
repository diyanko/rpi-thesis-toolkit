// "Check your thesis" (docs/check-your-thesis.md): reading and analysis, without any page
// or window code, so scripts/tests/test_pdf_check.py and scripts/check_pdfs.py can
// run it in a headless browser. site/pdf-check/ui.js shows the results.
//
//   read(pdfjs, bytes, progress, job) -> plain data: page sizes, text pieces
//       with their positions, fonts, whether anything is drawn, the bookmarks.
//       job.cancel() (set by read) stops it; the reader and its worker are
//       always released, whether it succeeds, fails, or is cancelled.
//   analyse(data, {current: "0.7.0", rules: RULES}) -> one result per check.
//       RULES is the page's <script type="application/json" id="oge-rules">
//       block (scripts/rules.py), parsed: ui.js passes it in.
//       Each result: {id, title, state, summary, pages: the detail lines,
//       shows: the pages it names, with what to draw on them (see show()),
//       coverage: which pages it measured, or "", rules or info}.
//
// Every check measures only what is on the page, whatever program made the
// PDF; only the toolkit-version line reads this class's own wording. A check
// that could not measure something says "unknown" and why; it never passes.
// A check that measured a small difference from the manual's wording, within
// the bounds of the Measurements table (see CONFIRM below), says "differs":
// softer than "check", and never a pass.
// Rule checks name rows of docs/project/requirements.md by id, as
// `rules: ["page-size"]`; ui.js shows each row's citation from RULES. Every
// number they compare with is a row of its Measurements table, read here as
// `measure("margin")`. RULE_IDS and MEASURE_IDS below list every id this file
// uses: build_site.py refuses the page if one is not in the requirements map,
// and analyse() refuses an id that is not in these lists or in RULES, so a
// check cannot quietly use an unknown id. Information checks (fonts, blank
// pages, file size, version) are not manual rules and say so.
//
// Positions are PDF points (72 per inch) from the bottom-left corner of the
// page, as in scripts/check.py.
//
// The PDF reader is Mozilla's pdf.js (Apache-2.0): the legacy build of the
// pdfjs-dist package, which also runs in older browsers, kept unchanged in
// site/pdf-check/pdfjs/ with its LICENSE. To update it, run this in the
// repository folder with the new version (macOS or Linux), then set
// PDFJS_VERSION below to match (build_site.py checks it) and run
// scripts/tests/test_pdf_check.py:
//   cd site/pdf-check/pdfjs && curl -sL https://registry.npmjs.org/pdfjs-dist/-/pdfjs-dist-6.3.289.tgz | tar -xz --strip-components=1 package/LICENSE package/legacy/build/pdf.min.mjs package/legacy/build/pdf.worker.min.mjs && mv legacy/build/* . && rm -r legacy
(function (root) {
  "use strict";
  var PDFJS_VERSION = "6.3.289";
  var INCH = 72;
  // build_site.py reads these two lists as JSON: keep each on one line, in double quotes.
  var RULE_IDS = ["page-size", "front-roman", "body-arabic", "page-number-position", "heading-top", "contents-match", "contents-entries", "double-spacing", "lists", "headings", "captions", "in-text-citations", "access-dates", "url-font"];
  var MEASURE_IDS = ["paper-width", "paper-height", "paper-tolerance", "margin", "margin-tolerance", "margin-band", "page-number-edge", "page-number-tolerance", "page-number-center", "heading-baseline", "heading-tolerance", "heading-limit", "contents-column", "page-number-near", "page-number-far", "margin-overrun", "heading-size-tolerance", "line-pitch", "pitch-tolerance", "single-pitch", "pitch-floor", "template-pitch"];

  // The numbers the checks compare with, from the Measurements table of the
  // requirements map. TODO(verify): the tolerances there (paper size, margin,
  // page-number distance and center, margin band, heading depth and
  // tolerance, contents column, and the bounds of "differs" below) are this
  // project's choices for measuring, not numbers from the manual.
  function limitsOf(rules) {
    var table = (rules && rules.measures) || {};
    function measure(id) {
      if (MEASURE_IDS.indexOf(id) < 0) throw new Error("PdfCheckCore: the measurement " + id + " is not in MEASURE_IDS.");
      var pt = table[id] && table[id].pt;
      if (typeof pt !== "number" || !isFinite(pt) || pt <= 0) {
        throw new Error("PdfCheckCore: the measurement " + id + " is not a positive number in the rules data (docs/project/requirements.md).");
      }
      return pt;
    }
    return {
      width: measure("paper-width"), height: measure("paper-height"), paper: measure("paper-tolerance"),
      margin: measure("margin"), over: measure("margin-tolerance"), band: measure("margin-band"),
      edge: measure("page-number-edge"), edgeTolerance: measure("page-number-tolerance"),
      center: measure("page-number-center"), heading: measure("heading-limit"),
      baseline: measure("heading-baseline"), baselineTolerance: measure("heading-tolerance"),
      column: measure("contents-column"),
      near: measure("page-number-near"), far: measure("page-number-far"),
      overrun: measure("margin-overrun"),
      headingSize: measure("heading-size-tolerance"),
      pitch: measure("line-pitch"), pitchTolerance: measure("pitch-tolerance"),
      single: measure("single-pitch"), pitchFloor: measure("pitch-floor"), templatePitch: measure("template-pitch")
    };
  }

  // ---------- Reading a PDF with pdf.js ------------------------------------
  // The operators that put something on the page (text, pictures, lines and
  // shapes). A page without any of them is blank.
  var PAINT = ["showText", "showSpacedText", "nextLineShowText", "nextLineSetSpacingShowText",
    "paintImageXObject", "paintInlineImageXObject", "paintImageMaskXObject",
    "paintImageMaskXObjectGroup", "paintImageXObjectRepeat", "paintImageMaskXObjectRepeat",
    "paintSolidColorImageMask", "paintInlineImageXObjectGroup", "shadingFill", "constructPath",
    "stroke", "closeStroke", "fill", "eoFill", "fillStroke", "eoFillStroke",
    "closeFillStroke", "closeEOFillStroke"];

  function read(pdfjs, bytes, progress, job) {
    var size = bytes.length;
    var task = pdfjs.getDocument({
      data: bytes, isEvalSupported: false, disableFontFace: true, useSystemFonts: false,
      enableXfa: false, stopAtErrors: false, verbosity: 0
    });
    var stopped = false;
    function going() {
      if (!stopped) return;
      var error = new Error("cancelled");
      error.name = "AbortError";
      throw error;
    }
    if (job) job.cancel = function () { stopped = true; return task.destroy(); };
    var paint = {};
    PAINT.forEach(function (name) { if (name in pdfjs.OPS) paint[pdfjs.OPS[name]] = true; });
    var reading = task.promise.then(function (pdf) {
      var data = { fileSize: size, pages: [], info: {}, outline: null };
      var next = 1;
      function step() {
        going();
        if (next > pdf.numPages) return Promise.resolve();
        if (progress) progress(next, pdf.numPages);
        return readPage(pdf, next++, paint, pdfjs.OPS.setFont).then(function (page) {
          data.pages.push(page);
          return step();
        });
      }
      return step().then(function () {
        return pdf.getMetadata().catch(function () { return null; });
      }).then(function (meta) {
        going();
        var info = (meta && meta.info) || {};
        ["Creator", "Producer"].forEach(function (key) {
          if (typeof info[key] === "string") data.info[key] = info[key];
        });
        return readOutline(pdf).catch(function () { return null; });
      }).then(function (outline) {
        going();
        data.outline = outline;
        return data;
      });
    });
    // Release the reader (and its worker) in every case, then hand on the
    // result or the error; a cancelled read always ends as cancelled.
    function release() { return task.destroy().catch(function () {}); }
    return reading.then(function (data) {
      return release().then(function () { going(); return data; });
    }, function (error) {
      return release().then(function () { going(); throw error; });
    });
  }

  function readPage(pdf, number, paint, setFont) {
    return pdf.getPage(number).then(function (page) {
      // A page's UserUnit (1 unless the PDF says otherwise) is the size of
      // its unit in points: positions and sizes here are physical points.
      var view = page.view, unit = page.userUnit > 0 ? page.userUnit : 1;
      var out = { width: (view[2] - view[0]) * unit, height: (view[3] - view[1]) * unit, rotate: page.rotate || 0,
                  items: [], fonts: null, drawn: null };
      return page.getTextContent().then(function (content) {
        content.items.forEach(function (item) {
          if (typeof item.str !== "string" || !item.transform) return;
          var t = item.transform;
          out.items.push({ str: item.str,
                           transform: [t[0] * unit, t[1] * unit, t[2] * unit, t[3] * unit,
                                       (t[4] - view[0]) * unit, (t[5] - view[1]) * unit],
                           width: item.width * unit, height: (item.height || 0) * unit,
                           font: typeof item.fontName === "string" ? item.fontName : null });
        });
        // The operator list names the fonts and shows whether anything is
        // drawn. If it cannot be read, fonts and drawn stay null (unknown).
        return page.getOperatorList().then(function (list) {
          var ids = {}, drawn = false;
          for (var i = 0; i < list.fnArray.length; i++) {
            var fn = list.fnArray[i];
            if (paint[fn]) drawn = true;
            if (fn === setFont && list.argsArray[i]) ids[list.argsArray[i][0]] = true;
          }
          return Promise.all(Object.keys(ids).map(function (id) {
            return fontOf(page.commonObjs, id);
          })).then(function (fonts) {
            out.fonts = fonts;
            out.drawn = drawn;
          });
        }).catch(function () {});
      }).then(function () {
        page.cleanup();
        return out;
      });
    });
  }

  function fontOf(objects, id) {
    return new Promise(function (resolve) {
      var done = false;
      function finish(font) {
        if (done) return;
        done = true;
        var known = font && typeof font === "object" && "missingFile" in font;
        resolve({
          id: id,
          name: String((known && font.name) || id).replace(/^[A-Z]{6}\+/, ""),
          // Type 3 fonts draw their letters inside the PDF, so they count as embedded.
          embedded: known ? Boolean(font.isType3Font || !font.missingFile) : null
        });
      }
      try {
        if (objects.has(id)) finish(objects.get(id));
        else objects.get(id, finish);
      } catch (error) {
        finish(null);
      }
      setTimeout(function () { finish(null); }, 5000);
    });
  }

  // Top-level bookmarks and the page each opens (0-based), or null.
  function readOutline(pdf) {
    return pdf.getOutline().then(function (items) {
      return Promise.all((items || []).map(function (item) {
        var dest = typeof item.dest === "string" ? pdf.getDestination(item.dest) : Promise.resolve(item.dest);
        return dest.then(function (target) {
          if (!Array.isArray(target) || !target.length) return null;
          return typeof target[0] === "number" ? target[0] : pdf.getPageIndex(target[0]);
        }).catch(function () { return null; }).then(function (page) {
          return { title: String(item.title || ""), page: typeof page === "number" ? page : null };
        });
      }));
    });
  }

  // ---------- Small helpers --------------------------------------------------
  function roman(number) {
    var result = "", table = [[1000, "m"], [900, "cm"], [500, "d"], [400, "cd"], [100, "c"],
      [90, "xc"], [50, "l"], [40, "xl"], [10, "x"], [9, "ix"], [5, "v"], [4, "iv"], [1, "i"]];
    table.forEach(function (pair) {
      while (number >= pair[0]) { result += pair[1]; number -= pair[0]; }
    });
    return result;
  }
  var ROMAN = /^m{0,3}(?:cm|cd|d?c{0,3})(?:xc|xl|l?x{0,3})(?:ix|iv|v?i{0,3})$/i;
  // A printed page number: digits or a Roman numeral, perhaps "Page 3" or "- 3 -".
  function numberIn(text) {
    var token = text.replace(/^[\s\-–—]+|[\s\-–—]+$/g, "").replace(/^page\s*/i, "");
    if (/^[0-9]{1,4}$/.test(token) || (token && token.length < 12 && ROMAN.test(token))) return token;
    return null;
  }
  // A bold or monospaced (typewriter) font, told by its name: Times New
  // Roman Bold, TeXGyreTermesX-Bold, NimbusRomNo9L-Medi, CMBX12, SFBX1200;
  // Courier New, CMTT12, txtt, LMMono10, Inconsolata, Consolas. (pdf.js's
  // own fixed-pitch flag is set on some text and math fonts, so it is not used.)
  var BOLD_FONT = /bold|black|heavy|demi|-medi$|^(?:cm|sf|ec|lmroman[0-9]*-?)bx/i;
  var MONO_FONT = /mono|courier|consol|menlo|monaco|inconsolata|typewriter|sourcecode|firacode|^(?:cm(?:sl|i)?|sf|ec|t1x|tx|lm)tt/i;
  function isBold(font) { return Boolean(font && BOLD_FONT.test(font.name || "")); }
  function isMono(font) { return Boolean(font && MONO_FONT.test(font.name || "")); }
  function squash(text) { return text.normalize("NFKC").replace(/\s+/g, ""); }
  function plain(text) { return squash(text).toLowerCase().replace(/[^0-9a-zÀ-￿]/g, ""); }
  function inches(points) { return (points / INCH).toFixed(2) + " in"; }
  function plural(count, word, many) { return count + " " + (count === 1 ? word : (many || word + "s")); }
  // "All 12 pages are" or "The only page is".
  function every(count, word, one, more, many) {
    return count === 1 ? "The only " + word + " " + one : "All " + plural(count, word, many) + " " + more;
  }
  function size(width, height) {
    var short = function (points) { return String(Number((points / INCH).toFixed(2))); };
    return short(width) + " × " + short(height) + " in";
  }
  // "PDF pages 1-3, 7" from 0-based indexes.
  function pageList(indexes) {
    var parts = [], start = null, end = null;
    indexes.concat([null]).forEach(function (i) {
      if (i !== null && end !== null && i === end + 1) { end = i; return; }
      if (start !== null) parts.push(start === end ? String(start + 1) : (start + 1) + "-" + (end + 1));
      start = end = i;
    });
    return (indexes.length === 1 ? "PDF page " : "PDF pages ") + parts.join(", ");
  }

  // "8.27 × 11.69 in: PDF pages 1-12", one line per page size.
  function groups(list) {
    var by = {}, keys = [];
    list.forEach(function (p) {
      var key = size(p.width, p.height);
      if (!by[key]) { by[key] = []; keys.push(key); }
      by[key].push(p.index);
    });
    return keys.map(function (key) { return key + ": " + pageList(by[key]); });
  }

  // ---------- Pages to show and coverage ----------------------------------------
  // A result that names PDF pages also lists them in `shows`, for ui.js to
  // draw the page: {page: 0-based index, note: that page's detail line,
  // box: [left, bottom, right, top] of the text the point is about, in points
  // as above, or null; what: "page number", "heading" or "text"; guides:
  // "margin" for the 1 in margins, "number" for the lines at the
  // page-number distance from the top and bottom edges}. A box is the text's
  // width by its type size, from a little below the baseline: close to the
  // letters, not their exact outline.
  function textBox(x, right, y, size) { return [x, y - 0.25 * size, right, y + 0.75 * size]; }
  function show(index, note, thing, what, guides) {
    var box = null;
    if (thing && typeof thing.left === "number") box = [thing.left, thing.bottom, thing.right, thing.top];
    else if (thing && typeof thing.x === "number") box = textBox(thing.x, thing.right, thing.y, thing.size || 0);
    return { page: index, note: note, box: box, what: box ? what : "", guides: guides || [] };
  }
  function byPage(list) {
    return list.slice().sort(function (a, b) { return a.page - b.page; });
  }
  // Which pages a check measured: "Measured on 11 of 12 pages after the
  // title page; not measured: PDF page 7 (no page number was found as text)."
  // `after` is "" or " after the title page"; `missing` is [[indexes, reason], ...].
  function coverage(measured, eligible, after, missing) {
    if (!eligible) return "";
    if (measured === eligible) return "Measured on " + (eligible === 1 ? "the only page" : "all " + eligible + " pages") + after + ".";
    var gaps = missing.filter(function (m) { return m[0].length; }).map(function (m) {
      return pageList(m[0]) + " (" + m[1] + ")";
    });
    return "Measured on " + measured + " of " + plural(eligible, "page") + after +
      (gaps.length ? "; not measured: " + gaps.join("; ") : "") + ".";
  }

  // ---------- Preparing pages --------------------------------------------------
  // Each page: text in the top and bottom margins (the page number), the
  // lines of the text block, top first, and the span of any sideways text.
  function prepare(page, index, limits) {
    var margin = [], body = [], sideways = [], text = false, fontById = {};
    (page.fonts || []).forEach(function (font) { if (font && font.id) fontById[font.id] = font; });
    page.items.forEach(function (item) {
      if (!item.str || !item.str.trim()) return;
      text = true;
      var t = item.transform;
      if (Math.abs(t[1]) > 0.01 || Math.abs(t[2]) > 0.01 || t[0] <= 0) {
        // Rotated text (a sideways table): keep how far it spans across the
        // page, from the corners of its box.
        var a = Math.hypot(t[0], t[1]) || 1, b = Math.hypot(t[2], t[3]) || 1;
        var along = item.width / a, up = (item.height || 0) / b;
        var xs = [t[4], t[4] + t[0] * along, t[4] + t[2] * up, t[4] + t[0] * along + t[2] * up];
        var ys = [t[5], t[5] + t[1] * along, t[5] + t[3] * up, t[5] + t[1] * along + t[3] * up];
        sideways.push({ str: item.str, left: Math.min.apply(null, xs), right: Math.max.apply(null, xs),
                        bottom: Math.min.apply(null, ys), top: Math.max.apply(null, ys) });
        return;
      }
      var run = { x: t[4], y: t[5], width: item.width, size: Math.abs(t[3]) || item.height || 0, str: item.str,
                  font: fontById[item.font] || null };
      (run.y < limits.band || run.y > page.height - limits.band ? margin : body).push(run);
    });
    margin = lines(margin);
    body = lines(body);
    // A page number set farther in than the margin band (other programs and
    // classes do this): a lone number as the last or first line, set apart
    // from the text block by more than a line.
    if (!margin.some(function (line) { return numberIn(line.text); }) && body.length) {
      var apart = function (line, other) {
        return !other || Math.abs(other.y - line.y) > 1.5 * Math.max(line.size, other.size);
      };
      var n = body.length;
      if (numberIn(body[n - 1].text) && apart(body[n - 1], body[n - 2])) margin.push(body.pop());
      else if (numberIn(body[0].text) && apart(body[0], body[1])) margin.unshift(body.shift());
    }
    return { index: index, width: page.width, height: page.height, text: text, fonts: page.fonts,
             drawn: page.drawn, margin: margin, lines: body, sideways: sideways };
  }
  function lines(runs) {
    runs.sort(function (a, b) { return b.y - a.y || a.x - b.x; });
    var result = [];
    runs.forEach(function (run) {
      var line = result[result.length - 1];
      var big = line ? Math.max(line.size, run.size) : 0;
      // A superscript or subscript (in math, say) is smaller type, raised or
      // lowered by less than about half the line's type size: it belongs to
      // the line, whose baseline stays that of its largest type.
      var near = line && Math.abs(line.y - run.y) <= 2;
      var script = line && !near && Math.min(line.size, run.size) < 0.9 * big && Math.abs(line.y - run.y) <= 0.6 * big;
      if (!near && !script) {
        line = { y: run.y, size: run.size, runs: [] };
        result.push(line);
      } else if (run.size > line.size) {
        line.y = run.y;
        line.size = run.size;
      }
      line.runs.push(run);
    });
    result.forEach(function (line) {
      line.runs.sort(function (a, b) { return a.x - b.x; });
      var text = "", end = null;
      line.runs.forEach(function (run) {
        if (end !== null && run.x - end > 1) text += " ";
        text += run.str;
        end = run.x + run.width;
      });
      line.text = text.replace(/\s+/g, " ").trim();
      line.x = line.runs[0].x;
      // The widest gap between runs: table columns are set apart by more
      // than a word space, which in a line of prose stays below the type size.
      line.gap = line.runs.reduce(function (widest, run, k) {
        var prev = line.runs[k - 1];
        return prev ? Math.max(widest, run.x - (prev.x + prev.width)) : widest;
      }, 0);
      line.right = Math.max.apply(null, line.runs.map(function (r) { return r.x + r.width; }));
      line.size = Math.max.apply(null, line.runs.map(function (r) { return r.size; }));
      line.y = Math.min.apply(null, line.runs.filter(function (r) { return r.size >= 0.9 * line.size; })
        .map(function (r) { return r.y; }));
    });
    return result;
  }

  // The page number: a margin line that is a number, or the number at either
  // end of a running header or footer. Sideways numbers (a landscape page)
  // count too, with no position.
  function pageNumber(page, limits) {
    for (var k = 0; k < page.margin.length; k++) {
      var line = page.margin[k], runs = line.runs, found = null;
      var text = numberIn(line.text);
      if (text) found = { text: text, x: line.x, right: line.right, y: line.y, size: line.size, runs: runs };
      else {
        [runs[runs.length - 1], runs[0]].some(function (run) {
          var t = numberIn(run.str);
          if (t) found = { text: t, x: run.x, right: run.x + run.width, y: run.y, size: run.size, runs: [run] };
          return Boolean(t);
        });
      }
      if (found) return place(found, page, limits);
    }
    // Only a sideways number wholly outside a side margin is a page number;
    // other sideways numbers (a cell of a sideways table) are ordinary text.
    for (k = 0; k < page.sideways.length; k++) {
      var side = page.sideways[k], number = numberIn(side.str);
      if (number && (side.right < limits.margin || side.left > page.width - limits.margin)) {
        return { text: number, place: "sideways", side: side, runs: [] };
      }
    }
    return page.margin.length ? { text: null, margin: page.margin.map(function (l) { return l.text; }).join(" / ") } : null;
  }
  function place(found, page, limits) {
    var center = (found.x + found.right) / 2, w = page.width, h = page.height;
    var vertical = found.y < h / 2 ? "bottom" : "top";
    var horizontal = Math.abs(center - w / 2) < limits.center ? "center"
      : center < w / 3 ? "left" : center > 2 * w / 3 ? "right" : "off center";
    // Measured to the baseline, as the page-number-edge measurement says.
    var distance = vertical === "bottom" ? found.y : h - found.y;
    found.place = found.x < 0 || found.right > w || found.y < 0 || found.y > h ? "outside the page"
      : vertical + " " + horizontal;
    found.distance = distance;
    found.edgeOk = Math.abs(distance - limits.edge) <= limits.edgeTolerance;
    return found;
  }

  // ---------- Headings and the contents ---------------------------------------
  var LEADERS = /(?:\s*\.){3,}/;
  // A contents line ending in its page number: Arabic, or a front-matter
  // roman numeral (i to l) that stands alone, after a space or dot leaders,
  // so "page and" in a paragraph is not read as page "d".
  var ENTRY = /^(.*?)(?:(?:\s*\.)*\s*([0-9]+)|(?:(?:\s*\.)+\s*|\s+)([ivxl]+))$/;
  function entry(text) {
    var match = ENTRY.exec(text);
    return match && { title: match[1], label: match[2] || match[3] };
  }
  // A level-1 heading in capitals, such as "1. INTRODUCTION", "A. DATA", or
  // "REFERENCES": no dot leaders, and not a
  // numbered lower level such as "1.1 METHODS" or "A.2 DATA".
  // A title may end in a number, such as a year: the page number is in the
  // margin, not on the heading's line.
  function isHeading(text) {
    if (!text || LEADERS.test(text)) return false;
    if (/^(?:[0-9]+|[A-Z])\.[0-9]/.test(text)) return false;
    return (/^(?:[0-9]+|[A-Z])\.\s?[A-Z]/.test(text) || /[A-Z]{4,}/.test(text)) && !/[a-z]/.test(text);
  }
  function top(page) { return page.lines.length ? page.lines[0].text : ""; }
  function entryLike(text) {
    return Boolean(entry(text) && (LEADERS.test(text) || /[0-9]$/.test(text)));
  }
  // The right end of a contents page's page-number column: the farthest
  // right of its lines that end in a number.
  function numberColumn(page) {
    var ends = page.lines.filter(function (l) { return ENTRY.test(l.text); }).map(function (l) { return l.right; });
    return ends.length ? Math.max.apply(null, ends) : null;
  }
  // A heading's text for comparing a contents entry with a page: no spaces
  // and no hyphens (so a title may wrap, or be hyphenated, at different
  // places in each), no "Chapter" or
  // "Appendix" label before its number or letter, and no period or colon
  // right after that number or letter. Many classes, RPI's official template
  // among them, print "CHAPTER 1" over "INTRODUCTION" on the page and
  // "1. INTRODUCTION" in the contents: both give "1INTRODUCTION".
  function key(text) {
    return squash(text).replace(/[-\u2010\u00ad]/g, "").replace(/^(?:chapter|appendix)(?=[0-9A-Z])/i, "")
      .replace(/^([0-9]+|[A-Z])[.:](?=[^0-9])/, "$1");
  }
  // `want` is the whole text of 1 to 5 lines in a row, starting at the first
  // line only if `first` is set: a heading, not a phrase in a paragraph.
  function sameLines(want, texts, first) {
    want = key(want);
    return texts.some(function (_, start) {
      return (!first || start === 0) && [1, 2, 3, 4, 5].some(function (k) {
        return start + k <= texts.length && key(texts.slice(start, start + k).join(" ")) === want;
      });
    });
  }

  // A small measured difference from the manual's wording on a point listed
  // under "Needs OGE confirmation" in docs/project/requirements.md is
  // reported as "differs", not "check"; the summary names both values.
  var CONFIRM = "If you are unsure whether this is acceptable, confirm it with OGE.";

  // Sample text of the starter (metadata.tex, frontmatter/) and the class's
  // seal placeholder (rpi-thesis.cls §11), compared without case or spaces.
  // test_pdf_check.py checks that each is still in those files: keep it on one line.
  var STARTER_TEXT = ["RPI seal: add", "Your thesis title", "Your full name", "Your committee chair", "Your co-chair", "Committee member two", "Committee member three", "Committee member four", "Your Full Department Name", "Replace this paragraph with"];
  // Signs of a reference LaTeX could not resolve: "??" for \ref, "[?]" for a
  // missing citation, and a citation key in brackets, as biblatex prints a
  // key it cannot find ("[lamport1994]": letters, then a year or number).
  var UNRESOLVED = /\?\?|\[\?\]|\[[A-Za-z][A-Za-z_:.\-]{2,}[0-9]{2,}[A-Za-z0-9_:.\-]*\]/;
  // A heading number printed twice, as when a heading typed with its own
  // number is numbered again: "3.1 2.1 Data collection", "3. CHAPTER 2: METHODS".
  var DOUBLED = /^[0-9]+(?:\.[0-9]+)*\.?\s+(?:(?:chapter|appendix|section)\s+(?:[0-9]+|[A-Z])|[0-9]+(?:\.[0-9]+)+|[0-9]+\.)[.:]?\s+[A-Za-z]{2}/i;
  // The opening of a list of tables or figures.
  var LIST_PAGE = /^LIST OF (TABLES|FIGURES)$/i;

  // ---------- The checks ---------------------------------------------------------
  function analyse(data, options) {
    options = options || {};
    var limits = limitsOf(options.rules);
    var pages = data.pages.map(function (page, index) { return prepare(page, index, limits); });
    var count = pages.length;
    var found = [];
    // The body text size: the type size of most lines. A level-1 heading is
    // never smaller (manual §2.3), so capitals in smaller type at the top of
    // a page, such as the labels inside a figure, open nothing.
    var typeCount = {}, bodySize = 0;
    pages.forEach(function (p) {
      p.lines.forEach(function (l) {
        var k = l.size.toFixed(1);
        typeCount[k] = (typeCount[k] || 0) + 1;
        if (!bodySize || typeCount[k] > typeCount[bodySize.toFixed(1)]) bodySize = Number(k);
      });
    });
    function opens(p) {
      return p.lines.length > 0 && isHeading(top(p)) && p.lines[0].size >= bodySize - limits.headingSize;
    }
    var anyText = pages.some(function (p) { return p.text; });
    var NO_TEXT = "No text could be read from any page. The PDF may be a scan, or its text may have been turned into shapes; check this point by eye.";

    // Paper size: US letter, upright or sideways.
    var letter = function (p) {
      var a = Math.min(p.width, p.height), b = Math.max(p.width, p.height);
      return Math.abs(a - limits.width) <= limits.paper && Math.abs(b - limits.height) <= limits.paper;
    };
    var wrong = pages.filter(function (p) { return !letter(p); });
    var LETTER = size(limits.width, limits.height);
    found.push({
      id: "paper", title: "Paper size: US letter", rules: ["page-size"],
      state: !count ? "unknown" : wrong.length ? "check" : "ok",
      summary: !count ? "The PDF has no pages."
        : wrong.length ? wrong.length + " of " + plural(count, "page") + " are not " + LETTER + "."
        : every(count, "page", "is", "are") + " " + LETTER + ".",
      pages: groups(wrong),
      shows: wrong.map(function (p) { return show(p.index, "PDF page " + (p.index + 1) + ": " + size(p.width, p.height) + "."); })
    });

    // The same page size throughout (upright and sideways pages count alike).
    var sizes = {}, order = [];
    pages.forEach(function (p) {
      var key = size(Math.min(p.width, p.height), Math.max(p.width, p.height));
      if (!sizes[key]) { sizes[key] = []; order.push(key); }
      sizes[key].push(p.index);
    });
    order.sort(function (a, b) { return sizes[b].length - sizes[a].length; });
    found.push({
      id: "same-size", title: "The same page size on every page", rules: ["page-size"],
      state: !count ? "unknown" : order.length > 1 ? "check" : "ok",
      summary: !count ? "The PDF has no pages."
        : order.length > 1 ? "The pages come in " + order.length + " sizes; most are " + order[0] + "."
        : every(count, "page", "is", "are") + " " + order[0] + ".",
      pages: order.length > 1 ? order.slice(1).map(function (key) {
        return key + ": " + pageList(sizes[key]);
      }) : [],
      shows: byPage([].concat.apply([], order.slice(1).map(function (key) {
        return sizes[key].map(function (index) { return show(index, "PDF page " + (index + 1) + ": " + key + "; most pages are " + order[0] + "."); });
      })))
    });

    var numbers = pages.map(function (page) { return pageNumber(page, limits); });
    // The class writes its name and version into the PDF properties.
    var creator = (data.info && data.info.Creator) || "";
    var version = /rpi-thesis (\d{4}\/\d\d\/\d\d) v(\d+\.\d+\.\d+)/.exec(creator);
    // The contents page: the first of the first 40 pages that starts with
    // CONTENTS or TABLE OF CONTENTS.
    var tocStart = -1, tocEnd = -1, i;
    for (i = 0; i < Math.min(count, 40); i++) {
      if (/^(TABLE OF )?CONTENTS$/i.test(top(pages[i]))) { tocStart = i; break; }
    }
    var numbered = numbers.filter(function (n) { return n && n.text; }).length;

    // Where the body starts: the page that opens Chapter 1, or else the
    // first page numbered 1.
    var body = -1;
    for (i = 1; i < count && body < 0; i++) {
      var first = top(pages[i]);
      if (/^(1\.\s?[A-Z]|CHAPTER 1\b)/.test(first) && opens(pages[i])) body = i;
    }
    for (i = 1; i < count && body < 0; i++) {
      if (numbers[i] && numbers[i].text === "1") body = i;
    }
    var label = function (i) {
      if (i === 0) return "i";
      if (body < 0 || i < body) return roman(i + 1);
      return String(i - body + 1);
    };
    var where = function (i) {
      return "PDF page " + (i + 1) + (i > 0 && numbers[i] && numbers[i].text ? " (printed " + numbers[i].text + ")" : "");
    };

    // Numbering: title page unnumbered, then ii, iii, ... and 1, 2, ...
    var numbering = [], notes = [], numberShows = [];
    var NUMBER = ["number"];
    if (numbers[0] && numbers[0].text) {
      numbering.push("PDF page 1 (title page) shows \"" + numbers[0].text + "\" in the margin; the title page counts as i but shows no number.");
      numberShows.push(show(0, numbering[0], numbers[0].side || numbers[0], "page number", NUMBER));
    }
    if (body < 0) numbering.push("No page is numbered 1, so the start of Chapter 1 was not found.");
    if (body >= 0 && body <= tocStart) numbering.push(where(body) + " is numbered 1, but the contents starts on or after it; the front matter, contents included, is numbered ii, iii, ...");
    for (i = 1; i < count; i++) {
      var n = numbers[i];
      if (!n || !n.text) {
        var absent = "PDF page " + (i + 1) + ": no page number found (expected " + label(i) + ")" +
          (n && n.margin ? "; the margin has \"" + n.margin.slice(0, 60) + "\"." : ".");
        // Libraries and ProQuest add an unnumbered notice page to the end of
        // the copies they distribute: a last page alone without a number is a
        // note, not a point to look at.
        if (i === count - 1 && i > 1 && numbers[i - 1] && numbers[i - 1].text) {
          notes.push(absent + " It is the last page; a notice page that a library or ProQuest adds has no number, but a page of your thesis needs one.");
          numberShows.push(show(i, notes[notes.length - 1], null, "", NUMBER));
        } else {
          numbering.push(absent);
          numberShows.push(show(i, absent, null, "", NUMBER));
        }
      }
      else if (n.text !== label(i)) {
        numbering.push("PDF page " + (i + 1) + ": shows \"" + n.text + "\", expected " + label(i) + ".");
        numberShows.push(show(i, numbering[numbering.length - 1], n.side || n, "page number", NUMBER));
      }
    }
    found.push({
      id: "numbering", title: "Page numbering: roman front matter, then 1 at Chapter 1",
      rules: ["front-roman", "body-arabic"],
      state: !anyText ? "unknown" : numbering.length ? "check" : "ok",
      summary: !anyText ? NO_TEXT
        : !numbered ? "No page numbers were found as text on any page. If your PDF shows them, they may be pictures; check them by eye."
        : numbering.length ? plural(numbering.length, "point") + " to look at."
        : "Title page unnumbered; front matter " + (body > 1 ? "ii to " + roman(body) : "none") + "; Chapter 1 starts on PDF page " + (body + 1) + " as page 1." +
          (notes.length ? " The last page has no number: see the details." : ""),
      pages: anyText ? numbering.concat(notes) : [],
      shows: anyText ? byPage(numberShows) : []
    });

    // Level-1 openings, from three sources: a heading in capitals at the top
    // of the page, a top-level bookmark whose title starts the page, and the
    // contents entries (below).
    var opening = {}, own = {};
    pages.forEach(function (p, i) { if (i > 0 && opens(p)) opening[i] = own[i] = top(p); });
    (data.outline || []).forEach(function (mark) {
      if (mark.page === null || mark.page <= 0 || mark.page >= count) return;
      var p = pages[mark.page], want = plain(mark.title);
      var start = plain(p.lines.slice(0, 3).map(function (l) { return l.text; }).join(" "));
      if (want && start.indexOf(want) >= 0) opening[mark.page] = own[mark.page] = own[mark.page] || mark.title;
    });

    // Contents: entries and the pages they point to. Entries name printed
    // page numbers; when a number is printed twice, an Arabic one means the
    // body page.
    var byLabel = {};
    numbers.forEach(function (n, i) {
      if (n && n.text && (!(n.text in byLabel) || (/^[0-9]+$/.test(n.text) && i >= body && byLabel[n.text] < body))) byLabel[n.text] = i;
    });
    pages.forEach(function (p, i) { if (!(numbers[i] && numbers[i].text) && !(label(i) in byLabel)) byLabel[label(i)] = i; });
    var entries = [], bareAppendices = [];
    if (tocStart >= 0) {
      var pending = "", column = numberColumn(pages[tocStart]);
      // Where the first contents page's entries start, and their type size:
      // a later page may begin with the first line of an entry that wraps,
      // which has no page number and may look like a heading.
      var entryLines = pages[tocStart].lines.slice(1).filter(function (l) { return entryLike(l.text); });
      var left = entryLines.length ? Math.min.apply(null, entryLines.map(function (l) { return l.x; })) : null;
      var entrySize = entryLines.length ? Math.max.apply(null, entryLines.map(function (l) { return l.size; })) : 0;
      var wrapped = function (line) {
        return left !== null && Math.abs(line.x - left) <= 2 && line.size <= entrySize + limits.headingSize;
      };
      for (i = tocStart; i < count; i++) {
        var p = pages[i];
        // The number ending a line is a page number only after dot leaders
        // or in the page-number column (that of the first contents page);
        // otherwise the title goes on (it may end in a year) on the next line.
        var atColumn = function (line) { return column !== null && column - line.right <= limits.column; };
        var first = p.lines[0];
        // A later page continues the contents only if most of its lines are
        // entries and it is not a list of tables or figures, whatever its capitals.
        if (i > tocStart && (LIST_PAGE.test(top(p)) || (opens(p) && !(ENTRY.test(first.text) && atColumn(first)) && !wrapped(first)) ||
            p.lines.filter(function (l) { return entryLike(l.text); }).length * 2 < p.lines.length)) break;
        tocEnd = i;
        p.lines.forEach(function (line, k) {
          if (i === tocStart && k === 0) return;
          if (/^page$/i.test(line.text)) return;
          var match = entry(line.text);
          if (match && (LEADERS.test(line.text) || atColumn(line))) {
            var title = (pending + match.title).trim();
            // A lone number names no heading.
            if (title) entries.push({ title: title, label: match.label, page: i, line: line });
            pending = "";
          } else if (!pending && /^[0-9]+$/.test(line.text)) {
            // A number alone (a stray superscript, say) starts no entry.
          } else if (!pending && /^APPENDI(?:CES|X)$/i.test(line.text)) {
            // An APPENDICES line with no page number (checked below): it
            // is not the start of the next entry's title.
            bareAppendices.push(show(i, where(i) + ": the contents line \"" + line.text + "\" has no page number.", line, "text", []));
          } else {
            pending += line.text + " ";
          }
        });
      }
      entries.forEach(function (entry) {
        entry.level1 = isHeading(entry.title);
        entry.target = byLabel[entry.label];
        if (entry.level1 && entry.target !== undefined && entry.target > 0) opening[entry.target] = opening[entry.target] || entry.title;
      });
    }
    var openings = Object.keys(opening).map(Number).sort(function (a, b) { return a - b; });

    // Page-number position: bottom center on front matter and level-1
    // openings, top right elsewhere.
    var placed = [], positioned = 0, away = {}, awayOrder = [], farOff = [];
    var placedShows = [], distanceShows = [], unnumbered = [], turned = [], offPage = [];
    for (i = 1; i < count; i++) {
      n = numbers[i];
      if (!n || !n.text) { unnumbered.push(i); continue; }
      positioned++;
      if (n.place === "sideways") {
        placed.push(where(i) + ": the number is turned sideways (a landscape page); check its position by eye.");
        placedShows.push(show(i, placed[placed.length - 1], n.side, "page number", NUMBER));
        turned.push(i);
        continue;
      }
      var want = (body < 0 || i < body || opening[i]) ? "bottom center" : "top right";
      var why = opening[i] ? "a level-1 heading starts here" : i < body || body < 0 ? "front matter" : "body page";
      if (n.place !== want) {
        placed.push(where(i) + ": expected " + want + " (" + why + "), found " + n.place +
          (n.place === "outside the page" ? "." : ", " + inches(n.distance) + " from the " + n.place.split(" ")[0] + " edge."));
        placedShows.push(show(i, placed[placed.length - 1], n, "page number", NUMBER));
      }
      // The distance from the nearer edge, measured wherever the number is.
      if (n.place === "outside the page") { offPage.push(i); continue; }
      if (n.edgeOk) continue;
      var edge = n.place.split(" ")[0];
      var distanceNote = where(i) + ": " + inches(n.distance) + " from the " + edge + " edge; the manual asks for " + inches(limits.edge) + ".";
      distanceShows.push(show(i, distanceNote, n, "page number", NUMBER));
      if (n.distance < limits.near || n.distance > limits.far) {
        farOff.push(distanceNote);
      } else {
        var at = inches(n.distance) + " from the " + edge + " edge";
        if (!away[at]) { away[at] = []; awayOrder.push(at); }
        away[at].push(i);
      }
    }
    var NO_NUMBER = "no page number was found as text";
    found.push({
      id: "position", title: "Page-number position", rules: ["page-number-position"],
      state: !anyText || !positioned ? "unknown" : placed.length ? "check" : "ok",
      summary: !anyText ? NO_TEXT
        : !positioned ? "No page numbers were found as text after the title page, so their position could not be measured."
        : placed.length ? plural(placed.length, "page") + " with the number somewhere else."
        : "Bottom center on front matter and level-1 openings, top right on other pages.",
      pages: placed,
      shows: placedShows,
      coverage: anyText && positioned ? coverage(positioned, count - 1, " after the title page", [[unnumbered, NO_NUMBER]]) : ""
    });
    var awayPages = awayOrder.map(function (at) { return at + ": " + pageList(away[at]) + "."; });
    found.push({
      id: "distance", title: "Page-number distance from the edge", rules: ["page-number-position"],
      state: !anyText || !positioned ? "unknown" : farOff.length ? "check" : awayOrder.length ? "differs" : "ok",
      summary: !anyText ? NO_TEXT
        : !positioned ? "No page numbers were found as text after the title page, so their distance from the edge could not be measured."
        : farOff.length ? plural(farOff.length, "page") + " with the number far from the " + inches(limits.edge) + " the manual asks for."
        : awayOrder.length ? "The manual asks for " + inches(limits.edge) + " from the edge; this PDF has " +
          awayOrder.join(", ") + ". " + CONFIRM
        : every(positioned, "page number", "is", "are") + " " + inches(limits.edge) + " from the edge.",
      pages: farOff.concat(awayPages),
      shows: distanceShows,
      coverage: anyText && positioned ? coverage(positioned - turned.length - offPage.length, count - 1, " after the title page",
        [[unnumbered, NO_NUMBER], [turned, "the number is turned sideways"], [offPage, "the number is outside the page"]]) : ""
    });

    // Level-1 headings start at the top margin. On a PDF this class made,
    // at the class's own baseline; on any other PDF (other fonts and
    // settings), no lower than heading-limit. A heading lower than that is a
    // point to look at, not a small difference: OGE has asked for headings
    // below the top margin to be moved up. TODO(verify): heading-limit and
    // heading-tolerance are this project's choices, not numbers from the manual.
    var low = [], measured = 0, headingShows = [];
    openings.forEach(function (index) {
      var p = pages[index];
      if (!p.lines.length) return;
      measured++;
      var depth = p.height - p.lines[0].y;
      var start = where(index) + ": \"" + p.lines[0].text.slice(0, 60) + "\" starts " + inches(depth) + " from the top edge";
      if (version && Math.abs(depth - limits.baseline) > limits.baselineTolerance) {
        low.push(start + "; this class puts it " + inches(limits.baseline) + " from the top edge.");
      } else if (!version && depth > limits.heading) {
        low.push(start + "; a heading at the top margin starts about " + inches(limits.heading) + " from the top edge or higher.");
      } else return;
      headingShows.push(show(index, low[low.length - 1], p.lines[0], "heading", ["margin"]));
    });
    found.push({
      id: "headings", title: "Level-1 headings at the top margin", rules: ["heading-top"],
      state: !anyText ? "unknown" : !measured ? "unknown" : low.length ? "check" : "ok",
      summary: !anyText ? NO_TEXT
        : !measured ? "No level-1 headings were recognized: the checker looks for headings in capitals, PDF bookmarks, and contents entries in capitals."
        : low.length ? low.length + " of " + plural(measured, "heading page") + (version ? " do not start at the class's heading position."
          : " start lower than the top margin. Move each heading up so it starts at the " +
            String(Number((limits.margin / INCH).toFixed(2))) + " in top margin, with no extra space above it.")
        : every(measured, "page", "that starts", "that start") + " with a level-1 heading " + (measured === 1 ? "starts" : "start") + " it at the top margin" +
          (version ? ", where this class puts it." : "."),
      pages: low,
      shows: headingShows
    });

    // Text inside the side margins. Pictures and drawings are not measured.
    // Running headers and footers count too; only the page number is left out.
    var outside = [], slight = [], widest = 0, marginShows = [], textless = [];
    pages.forEach(function (p) {
      var worst = 0, worstRun = null, number = numbers[p.index] || {};
      if (!p.text) textless.push(p.index);
      p.lines.concat(p.margin).forEach(function (line) {
        line.runs.forEach(function (run) {
          if ((number.runs || []).indexOf(run) >= 0) return;
          var over = Math.max(limits.margin - run.x, run.x + run.width - (p.width - limits.margin));
          if (over > worst) { worst = over; worstRun = { x: run.x, right: run.x + run.width, y: run.y, size: run.size }; }
        });
      });
      p.sideways.forEach(function (run) {
        if (run === number.side) return; // the page number of a landscape page
        var over = Math.max(limits.margin - run.left, run.right - (p.width - limits.margin));
        if (over > worst) { worst = over; worstRun = run; }
      });
      if (worst <= limits.over) return;
      var point = where(p.index) + ": text reaches " + inches(worst) + " into the side margin.";
      if (worst > limits.overrun) outside.push(point);
      else { slight.push(point); widest = Math.max(widest, worst); }
      marginShows.push(show(p.index, point, worstRun, "text", ["margin"]));
    });
    // Nearly every page (four in five, and at least three) over the margin.
    var marginsChanged = outside.length > 0 && outside.length + slight.length >= Math.max(3, 0.8 * (count - textless.length));
    found.push({
      id: "margins", title: "Text inside the " + String(Number((limits.margin / INCH).toFixed(2))) + " in side margins",
      rules: ["page-size"],
      state: !anyText ? "unknown" : outside.length ? "check" : slight.length ? "differs" : "ok",
      summary: !anyText ? NO_TEXT
        : marginsChanged ? "Text reaches into a side margin on " + (outside.length + slight.length) + " of " + plural(count - textless.length, "page") +
          ", so the margins themselves were probably changed, not one long line: look for a \\geometry or margin setting in preamble.tex (or the page setup in another program)."
        : outside.length ? plural(outside.length + slight.length, "page") + " with text in a side margin. Long lines, equations, URLs, and wide tables are the usual cause."
        : slight.length ? "The manual asks for " + String(Number((limits.margin / INCH).toFixed(2))) + " in side margins; on " +
          plural(slight.length, "page") + " text reaches slightly into one, up to " + inches(widest) +
          ", usually a long line, equation, or URL. " + CONFIRM
        : "No text crosses the left or right margin. Figures and pictures were not measured; check them by eye.",
      pages: outside.concat(slight).sort(function (a, b) { return parseInt(a.slice(9), 10) - parseInt(b.slice(9), 10); }),
      shows: marginShows,
      coverage: anyText ? coverage(count - textless.length, count, "", [[textless, "no text on the page: it may be blank, a picture, or a scan"]]) : ""
    });

    // Contents entries identical to the headings they point to.
    var mismatch = [], contentShows = [];
    entries.forEach(function (entry) {
      var p = pages[entry.target];
      if (!p) {
        mismatch.push("\"" + entry.title + "\" points to page " + entry.label + ", which was not found.");
        return;
      }
      var want = squash(entry.title);
      var text = p.lines.map(function (line) { return line.text; });
      // The class lists an APPENDICES line at the first appendix, which has no
      // heading of that name.
      var ok = /^APPENDI(CES|X)$/.test(entry.title) ? isHeading(text[0]) : sameLines(want, text, entry.level1);
      if (!ok) {
        // A level-1 heading lower on its page (a chapter that does not start a
        // new page, common in a word processor) says so.
        var lower = entry.level1 && sameLines(want, text, false);
        mismatch.push("\"" + entry.title + "\" (page " + entry.label + "): " +
          (lower ? "on that page, but not at its top; start each chapter on a new page."
            : entry.level1 ? "that page starts with \"" + (text[0] || "").slice(0, 60) + "\"." : "not found on that page."));
        contentShows.push(show(entry.target, "Contents entry " + mismatch[mismatch.length - 1],
          entry.level1 ? p.lines[0] : null, "heading", ["margin"]));
      }
    });
    var NO_TOC = "No page starting with CONTENTS or TABLE OF CONTENTS was found in the first 40 pages.";
    found.push({
      id: "contents", title: "Contents entries match the headings", rules: ["contents-match"],
      state: tocStart < 0 || !entries.length ? "unknown" : mismatch.length ? "check" : "ok",
      summary: !anyText ? NO_TEXT
        : tocStart < 0 ? NO_TOC
        : !entries.length ? "The contents page was found, but no entries could be read."
        : mismatch.length ? mismatch.length + " of " + plural(entries.length, "entry", "entries") + " differ from the page they point to."
        : every(entries.length, "entry", "matches", "match", "entries") + " the text on the page " + (entries.length === 1 ? "it points" : "they point") + " to.",
      pages: mismatch,
      shows: byPage(contentShows)
    });

    // Every level-1 heading after the contents is listed in it.
    // An entry lists the heading only if it is that heading: the page's
    // first lines, or the bookmark's title, perhaps after its number ("1
    // Introduction" for "Introduction"). Another entry for the same page,
    // such as its first section, does not.
    function lists(entry, index) {
      if (entry.target !== index) return false;
      if (sameLines(squash(entry.title), pages[index].lines.map(function (l) { return l.text; }), true)) return true;
      var head = plain(String(own[index])), title = plain(entry.title);
      return Boolean(head) && (title === head ||
        (title.slice(-head.length) === head && /^(?:[0-9]+|[a-z])$/.test(title.slice(0, -head.length))));
    }
    var after = Object.keys(own).map(Number).filter(function (index) { return index > tocEnd; }).sort(function (a, b) { return a - b; });
    var unlistedPages = after.filter(function (index) {
      return !entries.some(function (entry) { return lists(entry, index); });
    });
    var unlisted = unlistedPages.map(function (index) {
      return where(index) + ": \"" + String(own[index]).slice(0, 60) + "\" has no contents entry pointing to this page.";
    });
    found.push({
      id: "listed", title: "Every level-1 heading is in the contents", rules: ["contents-entries"],
      state: tocStart < 0 || !entries.length || !after.length ? "unknown" : unlisted.length ? "check" : "ok",
      summary: !anyText ? NO_TEXT
        : tocStart < 0 ? NO_TOC
        : !entries.length ? "The contents page was found, but no entries could be read."
        : !after.length ? "No level-1 headings after the contents were recognized (headings in capitals or PDF bookmarks)."
        : unlisted.length ? unlisted.length + " of " + plural(after.length, "level-1 heading") + " are not in the contents."
        : every(after.length, "level-1 heading", "after the contents has", "after the contents have") + " an entry. Lower-level headings were not checked.",
      pages: unlisted,
      shows: unlistedPages.map(function (index, k) { return show(index, unlisted[k], pages[index].lines[0], "heading", ["margin"]); })
    });

    // Body line spacing: the median baseline-to-baseline distance between
    // lines of body-size type on the pages from Chapter 1 on, leaving out
    // single-spaced lines (captions, tables, block quotes, references).
    // Table rows (text set apart in columns) are not body text, so a long
    // single-spaced table does not make the body look single spaced.
    // TODO(verify): single-pitch and pitch-floor are this project's choices.
    var spaced = [], single = 0, spacingPages = {};
    pages.forEach(function (p, index) {
      if (index === 0 || (body >= 0 && index < body)) return;
      p.lines.forEach(function (line, k) {
        var next = p.lines[k + 1];
        if (!next || Math.abs(line.size - bodySize) > limits.headingSize || Math.abs(next.size - bodySize) > limits.headingSize) return;
        if (line.gap >= line.size || next.gap >= next.size) return;
        var gap = line.y - next.y;
        if (gap <= 0) return;
        if (gap < limits.single) { single++; return; }
        spaced.push(gap);
        spacingPages[index] = (spacingPages[index] || []).concat([gap]);
      });
    });
    spaced.sort(function (a, b) { return a - b; });
    var pitch = spaced.length ? spaced[Math.floor(spaced.length / 2)] : 0;
    var PAIRS = 10;  // fewer line pairs than this are too few to tell
    var pt = function (points) { return points.toFixed(1) + " pt"; };
    var singleSpaced = single >= PAIRS && single > spaced.length;
    var pitchOff = !singleSpaced && spaced.length >= PAIRS &&
      (version ? Math.abs(pitch - limits.pitch) > limits.pitchTolerance : pitch < limits.pitchFloor);
    var spacingShows = [];
    if (pitchOff) {
      Object.keys(spacingPages).map(Number).slice(0, 3).forEach(function (index) {
        var gaps = spacingPages[index].sort(function (a, b) { return a - b; });
        spacingShows.push(show(index, where(index) + ": lines " + pt(gaps[Math.floor(gaps.length / 2)]) + " apart.", null, "", ["margin"]));
      });
    }
    found.push({
      id: "spacing", title: "Body text double spaced", rules: ["double-spacing"],
      state: !anyText ? "unknown" : singleSpaced || pitchOff ? "check" : spaced.length < PAIRS ? "unknown" : "ok",
      summary: !anyText ? NO_TEXT
        : singleSpaced ? "Most lines of body text are single spaced (" + single + " of " + (single + spaced.length) + " line pairs). The manual asks for double spacing in the body."
        : spaced.length < PAIRS ? "Too few lines of body text were found to measure the line spacing; check it by eye."
        : pitchOff ? "Body lines are " + pt(pitch) + " apart (the median of " + spaced.length + " line pairs); " +
          (version ? "this class's double spacing puts them " + pt(limits.pitch) + " apart. Look for a line-spacing command in preamble.tex."
            : Math.abs(pitch - limits.templatePitch) <= limits.pitchTolerance
              ? "that is the 1.4 line spacing of RPI's official LaTeX template, less than the double spacing the manual asks for (at least " + pt(limits.pitchFloor) +
                " for 12 pt type). Follow the manual: set double spacing."
            : "that is less than double spacing (at least " + pt(limits.pitchFloor) + " for 12 pt type), as with 1.5 line spacing.")
        : "Body lines are " + pt(pitch) + " apart (the median of " + spaced.length + " line pairs; single-spaced lines such as captions and references are left out).",
      pages: pitchOff ? spacingShows.map(function (s) { return s.note; }) : [],
      shows: spacingShows
    });

    // Lists of tables and figures with no entries.
    var emptyLists = [], listPages = 0;
    pages.forEach(function (p) {
      if (!LIST_PAGE.test(top(p))) return;
      listPages++;
      if (p.lines.slice(1).some(function (l) { return entryLike(l.text); })) return;
      emptyLists.push(show(p.index, where(p.index) + ": " + top(p) + " has no entries.", p.lines[0], "heading", []));
    });
    found.push({
      id: "empty-lists", title: "Lists of tables and figures have entries", rules: ["lists"],
      state: !anyText ? "unknown" : emptyLists.length ? "check" : "ok",
      summary: !anyText ? NO_TEXT
        : emptyLists.length ? plural(emptyLists.length, "list") + " with no entries. A list belongs in the thesis only when it has tables or figures; " +
          "in this toolkit, set list-of-tables or list-of-figures to false in metadata.tex."
        : listPages ? every(listPages, "list of tables or figures", "has", "have", "lists of tables or figures") + " entries."
        : "No LIST OF TABLES or LIST OF FIGURES page was found, so there is no empty list.",
      pages: emptyLists.map(function (s) { return s.note; }),
      shows: emptyLists
    });

    // Lines of text to look at, for the three checks below: test(line)
    // returns what is wrong with the line, or "".
    function search(test) {
      var hits = [];
      pages.forEach(function (p) {
        p.lines.forEach(function (line) {
          var what = test(line);
          if (what) hits.push(show(p.index, where(p.index) + ": \"" + line.text.slice(0, 80) + "\" " + what, line, "text", []));
        });
      });
      return hits;
    }
    function textCheck(id, title, hits, flagged, clean) {
      found.push({
        id: id, title: title, info: true,
        state: !anyText ? "unknown" : hits.length ? "check" : "ok",
        summary: !anyText ? NO_TEXT : hits.length ? flagged(hits.length) : clean,
        pages: hits.slice(0, 30).map(function (s) { return s.note; }).concat(hits.length > 30 ? ["And " + (hits.length - 30) + " more."] : []),
        shows: hits.slice(0, 30)
      });
    }

    // Sample text of the starter left in: each page's text compared without
    // case, spaces, or punctuation, so a phrase may wrap onto the next line;
    // it is shown on the line where it starts.
    var leftover = [];
    pages.forEach(function (p) {
      var ends = [], text = "";
      p.lines.forEach(function (line) { text += plain(line.text); ends.push(text.length); });
      STARTER_TEXT.forEach(function (phrase) {
        var at = text.indexOf(plain(phrase)), k = 0;
        if (at < 0) return;
        while (ends[k] <= at) k++;
        var line = p.lines[k];
        leftover.push(show(p.index, where(p.index) + ": \"" + line.text.slice(0, 80) + "\" is sample text of the starter (\"" + phrase + "\").", line, "text", []));
      });
    });
    leftover = byPage(leftover);
    textCheck("starter-text", "Sample text of the starter replaced", leftover,
      function (n) { return plural(n, "line") + " with sample text of the starter, such as the title, name, committee, or seal placeholder. Replace it in metadata.tex or frontmatter/, and add the seal (assets/README.md)."; },
      "No sample text of the starter was found.");

    // References LaTeX could not resolve.
    var unresolved = search(function (line) {
      var match = UNRESOLVED.exec(line.text);
      return match ? (match[0] === "??" ? "has ?? where a reference goes." : "has " + match[0] + " where a citation goes.") : "";
    });
    textCheck("references", "References and citations resolved", unresolved,
      function (n) { return plural(n, "line") + " with ?? or a citation key in brackets: a label or citation LaTeX could not find. Check its spelling in the text and in references.bib, then compile again, Biber included."; },
      "No ?? or bracketed citation keys were found.");

    // Heading numbers printed twice.
    var doubled = search(function (line) {
      // A heading: short, no closing period, and not a contents entry (its heading is checked).
      return line.text.length <= 100 && DOUBLED.test(line.text) && !LEADERS.test(line.text) && !/\.$/.test(line.text)
        ? "has two numbers before the title." : "";
    });
    textCheck("heading-numbers", "Each heading numbered once", doubled,
      function (n) { return plural(n, "heading") + " with two numbers, as when a title typed with its own number (\"2.1 Data\" or \"Chapter 2: Methods\") is numbered again. Type the title without its number."; },
      "No heading with two numbers was found.");

    // ---------- Contents, lists, citations, and web addresses ---------------
    // Points OGE returns that can be read from the text: each is measured
    // only where it is clear, and says so when there is nothing to measure.
    function fontsUnread(indexes) {
      return indexes.filter(function (index) { return pages[index].fonts === null || pages[index].fonts === undefined; });
    }
    function sample(text, at, length) {
      var from = Math.max(0, at - 25), to = Math.min(text.length, at + length + 25);
      return (from > 0 ? "..." : "") + text.slice(from, to) + (to < text.length ? "..." : "");
    }
    function firstFew(list, k) {
      return list.slice(0, k).map(function (s) { return s.note; }).concat(list.length > k ? ["And " + (list.length - k) + " more."] : []);
    }

    // Level 2-4 headings in the contents in one case (manual §2.3 p. 17;
    // §1.3 p. 4). An entry counts as Title Case when its longer words
    // (four letters or more) are all capitalized, and as Sentence case when
    // they are mostly lowercase. Left out: the first word, words after a
    // colon or dash, acronyms and words such as pH, words with digits,
    // hyphens, or apostrophes, and short and small words (articles,
    // conjunctions, prepositions), which styles of Title Case treat
    // differently. Proper nouns make some Sentence-case entries look like
    // Title Case, so a mix is reported when both kinds are common, or when a
    // few entries are plainly in the other case: Sentence case among Title
    // Case, or Title Case with a capitalized verb or small word ("Is",
    // "That", "With"), which a proper noun does not have.
    var PLAIN_TITLE = /[^:;\u2013\u2014\s]\s+(?:Is|Are|Was|Were|Be|Has|Have|That|This|These|Those|Too|With|From|Into|For|And|The|Of|To|How|What|Why|When|Can|Does|Do)\b/;
    var LOW_TITLE = /[^:;\u2013\u2014\s]\s+(?:is|are|was|were|be|been|it|its|we|our|he|she|his|they|their|has|have|had|does|did|not)\b(?!-)/;
    var SMALL = {};
    ("about above across after against along among around before behind below beneath beside besides between beyond " +
     "down during except from inside into like near onto outside over past since than that through throughout toward " +
     "towards under until unto upon versus whether while with within without").split(" ").forEach(function (w) { SMALL[w] = true; });
    function caseOf(title) {
      var words = title.split(/\s+/), caps = 0, lows = 0;
      for (var k = 1; k < words.length; k++) {
        if (/[:;\u2013\u2014]$/.test(words[k - 1]) || /^[-\u2013\u2014]+$/.test(words[k - 1])) continue;
        if (/^[(\[]/.test(words[k])) continue;
        var w = words[k].replace(/^["'\u201c\u2018]+|["'\u201d\u2019),.;:?!]+$/g, "");
        if (!/^[A-Za-z]{4,}$/.test(w) || SMALL[w.toLowerCase()] || /[A-Z]/.test(w.slice(1))) continue;
        if (/^[A-Z]/.test(w)) caps++; else lows++;
      }
      return lows === 0 && caps >= 2 ? "title" : lows >= 1 && lows >= caps ? "sentence" : null;
    }
    var LOWER_ENTRY = /^(?:[0-9]+|[A-Z])(?:\.[0-9]+){1,3}\.?\s+(\S.*)$/;
    var cased = { title: [], sentence: [] }, lowerEntries = 0;
    entries.forEach(function (entry) {
      var match = LOWER_ENTRY.exec(entry.title);
      if (!match || entry.level1) return;
      lowerEntries++;
      var kind = caseOf(match[1]);
      if (kind) cased[kind].push(entry);
    });
    var classified = cased.title.length + cased.sentence.length;
    var fewer = Math.min(cased.title.length, cased.sentence.length);
    var common = fewer >= 3 && fewer >= 0.15 * classified;
    var plainTitle = cased.title.filter(function (entry) { return PLAIN_TITLE.test(LOWER_ENTRY.exec(entry.title)[1]); });
    var fewTitle = !common && cased.sentence.length >= 3 && plainTitle.length > 0 && plainTitle.length < cased.sentence.length;
    var fewSentence = !common && cased.title.length >= 3 && cased.sentence.length > 0 && cased.sentence.length < cased.title.length;
    if (fewTitle) cased.title = plainTitle;
    var mixedCase = common || fewTitle || fewSentence;
    // Title Case with a short verb or pronoun left lowercase ("What is
    // Trained"): every style of Title Case capitalizes these, so the heading
    // mixes the two cases. Judged only when most entries are Title Case.
    var lowTitle = mixedCase || cased.title.length < 3 || cased.title.length <= cased.sentence.length ? []
      : cased.title.filter(function (entry) { return LOW_TITLE.test(LOWER_ENTRY.exec(entry.title)[1]); });
    var caseShows = [];
    lowTitle.slice(0, 3).forEach(function (entry) {
      caseShows.push(show(entry.page, "\"" + entry.title.slice(0, 70) + "\" (contents, " + where(entry.page) + ").", entry.line, "text", []));
    });
    if (mixedCase) {
      [["title", "Title Case"], ["sentence", "Sentence case"]].forEach(function (kind) {
        cased[kind[0]].slice(0, 3).forEach(function (entry) {
          caseShows.push(show(entry.page, kind[1] + ": \"" + entry.title.slice(0, 70) + "\" (contents, " + where(entry.page) + ").", entry.line, "text", []));
        });
      });
    }
    found.push({
      id: "heading-case", title: "Level 2-4 headings in one case", rules: ["headings"],
      state: !anyText || tocStart < 0 || !entries.length ? "unknown" : mixedCase || lowTitle.length ? "check" : "ok",
      summary: !anyText ? NO_TEXT
        : tocStart < 0 ? NO_TOC
        : !entries.length ? "The contents page was found, but no entries could be read."
        : mixedCase ? "The numbered level 2-4 headings in the contents mix Title Case (" + cased.title.length + ") and Sentence case (" +
          cased.sentence.length + "). Use one case for all of them, in the contents and in the body; the details give examples of each."
        : lowTitle.length ? plural(lowTitle.length, "numbered level 2-4 heading") + " in Title Case " + (lowTitle.length === 1 ? "leaves" : "leave") +
          " a short verb or pronoun such as \"is\" or \"it\" in lower case. In Title Case, capitalize every word except articles, short conjunctions, and short prepositions, in the contents and in the body."
        : classified ? "No mix of Title Case and Sentence case was found in the numbered level 2-4 headings of the contents (" + classified + " judged). " +
          "Small words such as \"of\", \"under\", or \"over\", and proper nouns, were not judged; check those by eye."
        : lowerEntries ? "The level 2-4 headings in the contents are too short to tell their case; check by eye that they all use one case."
        : "No numbered level 2-4 headings (such as 2.1 or 2.1.3) were found in the contents.",
      pages: caseShows.map(function (s) { return s.note; }),
      shows: byPage(caseShows)
    });

    // An APPENDICES line in the contents with no page number (found while
    // reading the contents above). Manual §1.3 p. 4: every page number
    // aligned to the right margin.
    found.push({
      id: "appendices-line", title: "An APPENDICES line in the contents has a page number", rules: ["contents-entries"],
      state: !anyText || tocStart < 0 ? "unknown" : bareAppendices.length ? "check" : "ok",
      summary: !anyText ? NO_TEXT
        : tocStart < 0 ? NO_TOC
        : bareAppendices.length ? "The contents has an APPENDICES line with no page number. Give it dot leaders and the page number of the first appendix, or remove the line."
        : "The contents has no APPENDICES line without a page number.",
      pages: bareAppendices.map(function (s) { return s.note; }),
      shows: bareAppendices
    });

    // Lists of tables and figures: their pages and entries, read as the
    // contents is: an entry ends with dot leaders and a page number, or a
    // number in the page-number column; lines before it are its first lines.
    var listRuns = [];
    pages.forEach(function (p, start) {
      if (!LIST_PAGE.test(top(p))) return;
      var column = numberColumn(p), list = { pages: [], entries: [] }, pendingText = "", pendingLines = [];
      for (var k = start; k < count; k++) {
        var q = pages[k];
        if (k > start && (!q.lines.length || opens(q) || LIST_PAGE.test(top(q)) ||
            q.lines.filter(function (l) { return entryLike(l.text); }).length * 2 < q.lines.length)) break;
        list.pages.push(k);
        q.lines.forEach(function (line, n) {
          if ((k === start && n === 0) || /^page$/i.test(line.text)) return;
          var match = entry(line.text);
          if (match && (LEADERS.test(line.text) || (column !== null && column - line.right <= limits.column))) {
            list.entries.push({ text: (pendingText + line.text).trim(), number: match.label, page: k,
                                line: line, lines: pendingLines.concat([line]) });
            pendingText = "";
            pendingLines = [];
          } else {
            pendingText += line.text + " ";
            pendingLines.push(line);
          }
        });
      }
      listRuns.push(list);
    });
    var listEntries = [].concat.apply([], listRuns.map(function (l) { return l.entries; }));

    // Captions that end with a period and captions that do not, in the
    // lists (manual §2.4 p. 18: Sentence-case captions end with a period,
    // and Title Case captions are consistent across all captions). The end
    // of the caption is read before the dot leaders and the page number; a
    // caption that runs straight into the dots cannot be told.
    function captionEnd(entry) {
      var t = entry.line.text.slice(0, entry.line.text.length - entry.number.length).replace(/\s+$/, "");
      var leaders = /\s(?:\.\s*){2,}$/.exec(t);
      if (leaders) t = t.slice(0, leaders.index);
      else if (/\.{3,}$/.test(t)) return null;
      t = t.replace(/\s+$/, "");
      if (!t || /\.\.$/.test(t)) return null;
      if (/\.$/.test(t)) return "period";
      return /[A-Za-z0-9)\]'"\u2019\u201d%]$/.test(t) ? "none" : null;
    }
    var ends = { period: [], none: [] };
    listEntries.forEach(function (entry) {
      var end = captionEnd(entry);
      if (end) ends[end].push(entry);
    });
    var mixedEnds = ends.period.length > 0 && ends.none.length > 0;
    var oddEnd = ends.period.length < ends.none.length ? "period" : "none";
    var endShows = mixedEnds ? ends[oddEnd].map(function (entry) {
      return show(entry.page, where(entry.page) + ": \"" + entry.text.replace(LEADERS, " ").replace(/\s+[0-9ivxlcdm]+$/i, "").slice(-70) + "\" " +
        (oddEnd === "period" ? "ends with a period." : "has no period at the end."), entry.line, "text", []);
    }) : [];
    found.push({
      id: "list-periods", title: "Captions in the lists end alike", rules: ["captions"],
      state: !anyText ? "unknown" : mixedEnds ? "check" : "ok",
      summary: !anyText ? NO_TEXT
        : mixedEnds ? "In the lists of tables and figures, " + plural(ends.period.length, "caption") + (ends.period.length === 1 ? " ends" : " end") +
          " with a period and " + ends.none.length + (ends.none.length === 1 ? " does" : " do") + " not. Captions in Sentence case each end with a period; captions in Title Case may leave it out, the same way for all. The details name the " +
          (ends[oddEnd].length === 1 ? "one that differs." : "ones that differ from most.")
        : ends.period.length ? "Every caption in the lists whose end could be read ends with a period (" + ends.period.length + " of " + listEntries.length + ")."
        : ends.none.length ? "No caption in the lists ends with a period (" + ends.none.length + " of " + listEntries.length + " read); with Title Case captions this is consistent."
        : listEntries.length ? "The ends of the captions in the lists could not be read; check by eye that they all end alike."
        : listRuns.length ? "No entries could be read in the lists of tables and figures."
        : "No LIST OF TABLES or LIST OF FIGURES page was found.",
      pages: firstFew(endShows, 15),
      shows: endShows.slice(0, 15)
    });

    // The contents and the lists in regular type: nothing but the page
    // title in bold (manual §1.3 p. 4; the lists are formatted like it,
    // §1.5 p. 10). Bold is read from the font's name, such as
    // TimesNewRomanPS-BoldMT or CMBX12.
    var plainScope = [];
    if (tocStart >= 0) for (i = tocStart; i <= tocEnd; i++) plainScope.push(i);
    listRuns.forEach(function (list) { plainScope = plainScope.concat(list.pages); });
    var unreadFonts = fontsUnread(plainScope), boldShows = [];
    plainScope.forEach(function (index) {
      if (unreadFonts.indexOf(index) >= 0) return;
      var p = pages[index], bold = [];
      p.lines.forEach(function (line, n) {
        if ((n === 0 && (index === tocStart || LIST_PAGE.test(line.text))) || /^page$/i.test(line.text)) return;
        if (line.runs.some(function (run) { return /[A-Za-z]/.test(run.str) && isBold(run.font); })) bold.push(line);
      });
      if (!bold.length) return;
      var what = index >= tocStart && index <= tocEnd ? "contents" : "list";
      boldShows.push(show(index, where(index) + ": " + plural(bold.length, "line") + " of the " + what + " in bold, such as \"" +
        bold[0].text.replace(LEADERS, " ").replace(/\s+/g, " ").slice(0, 60) + "\".", bold[0], "text", []));
    });
    found.push({
      id: "list-bold", title: "Contents and lists in regular type", rules: ["contents-entries", "lists"],
      state: !anyText || tocStart < 0 && !listRuns.length ? "unknown" : boldShows.length ? "check" : unreadFonts.length ? "unknown" : "ok",
      summary: !anyText ? NO_TEXT
        : tocStart < 0 && !listRuns.length ? NO_TOC
        : boldShows.length ? plural(boldShows.length, "page") + " of the contents or the lists of tables and figures with entries in bold. " +
          "Apart from the page title, these pages are in regular type, even for captions that are bold in the body."
        : unreadFonts.length ? "The fonts of " + pageList(unreadFonts) + " could not be read, so bold type could not be told; check by eye."
        : "No entries in bold were found in the contents" + (listRuns.length ? " or the lists of tables and figures." : "."),
      pages: boldShows.map(function (s) { return s.note; }),
      shows: boldShows
    });

    // A numbered reference list in square brackets ([1], [2], ...): the
    // labels that start lines, counted from 1 without a gap.
    var labels = {}, refPages = [];
    pages.forEach(function (p, index) {
      if (index === 0 || index <= tocEnd) return;
      var any = false;
      p.lines.forEach(function (line) {
        var m = /^\[([0-9]{1,4})\]\s*\S/.exec(line.text);
        if (m) { labels[Number(m[1])] = true; any = true; }
      });
      if (any) refPages.push(index);
    });
    var refCount = 0;
    while (labels[refCount + 1]) refCount++;
    var numberedList = refCount >= 2;

    // Several references in one pair of brackets in the text: [1, 2],
    // [1-3], [1]-[3] (manual §3.3 p. 34 shows [1], [2]; OGE's "Common STEM
    // Citation Styles" asks for every reference in its own brackets,
    // separated by commas). Only whole numbers from 1 to the length of the
    // reference list count, so [1, p. 23] and an interval such as [0, 1]
    // after = or ∈ do not.
    var GROUP = /\[\s*([0-9]{1,4})((?:\s*(?:,|[-\u2010-\u2014])\s*[0-9]{1,4})+)\s*\]|\[([0-9]{1,4})\]\s?[-\u2010-\u2014]\s?\[([0-9]{1,4})\]/g;
    var citeShows = [];
    if (numberedList) {
      pages.forEach(function (p, index) {
        if (index === 0 || index <= tocEnd || (body >= 0 && index < body)) return;
        if (listRuns.some(function (list) { return list.pages.indexOf(index) >= 0; })) return;
        p.lines.forEach(function (line) {
          var text = line.text, m, hits = [];
          GROUP.lastIndex = 0;
          while ((m = GROUP.exec(text))) {
            // After a space, an opening parenthesis, or a dash; not after a
            // letter (an index such as x[1, 2]), a math sign, or a word
            // that names an interval ("the interval [1, 2]").
            if (m.index && !/[\s(\u2014]/.test(text.charAt(m.index - 1))) continue;
            var before = text.slice(0, m.index);
            if (/[=<>\u2208\u2209\u2282\u2286\u00d7\u222a\u2229\u2264\u2265]\s*$/.test(before) ||
                /\b(?:intervals?|ranges?|domain|segment)\s*$/i.test(before)) continue;
            var numbers = (m[1] ? [m[1]].concat(m[2].split(/[^0-9]+/).filter(Boolean)) : [m[3], m[4]]).map(Number);
            if (numbers.some(function (n) { return n < 1 || n > refCount; })) continue;
            if (!m[1] && numbers[0] >= numbers[1]) continue;
            hits.push(m[0]);
            if (hits.length === 1) {
              citeShows.push(show(index, where(index) + ": \"" + sample(text, m.index, m[0].length) + "\" has " + m[0] + ".", line, "text", []));
            }
          }
        });
      });
    }
    found.push({
      id: "citations", title: "One reference in each pair of brackets", rules: ["in-text-citations"],
      state: !anyText ? "unknown" : citeShows.length ? "check" : "ok",
      summary: !anyText ? NO_TEXT
        : !numberedList ? "No reference list numbered in square brackets ([1], [2], ...) was found, so bracketed citations were not looked for."
        : citeShows.length ? plural(citeShows.length, "line") + " with several references in one pair of brackets, such as [1, 2], [1-3], or [1]-[3]. " +
          "OGE asks for each reference in its own brackets, separated by commas: [1], [2], [3]."
        : "No citation with several references in one pair of brackets, such as [1, 2] or [1-3], was found.",
      pages: firstFew(citeShows, 30),
      shows: citeShows.slice(0, 30)
    });

    // The access date in a reference list numbered in square brackets, as
    // IEEE numbers it: "Accessed: Jan. 1, 2024." with a capital A, not
    // "accessed" or biblatex's default "visited on" (manual §3.4 p. 34: the
    // access date in the style's own format). An entry with a web address
    // (not a DOI link) and no access date in any wording is flagged too.
    var MONTHS = "(?:[Jj]an|[Ff]eb|[Mm]ar|[Aa]pr|[Mm]ay|[Jj]un|[Jj]ul|[Aa]ug|[Ss]ep|[Oo]ct|[Nn]ov|[Dd]ec)";
    var LOWER_ACCESS = new RegExp("\\bvisited on\\b|(?:^|[\\s(,.;])accessed:?\\s+(?:on\\s+)?(?:[0-9]|" + MONTHS + ")");
    var accessShows = [], undatedCount = 0;
    if (numberedList) {
      refPages.forEach(function (index) {
        pages[index].lines.forEach(function (line) {
          var m = LOWER_ACCESS.exec(line.text);
          if (m) accessShows.push(show(index, where(index) + ": \"" + sample(line.text, m.index, m[0].length) + "\".", line, "text", []));
        });
      });
      var ref = null, undated = [];
      var close = function () {
        var text = ref && ref.text.replace(/https?:\/\/(?:dx\.)?doi\.org\/\S*/gi, "");
        if (ref && /https?:\/\/|\bwww\./i.test(text) && !/\b(?:accessed|retrieved|visited on|cited)\b/i.test(ref.text)) undated.push(ref);
      };
      refPages.forEach(function (index) {
        pages[index].lines.forEach(function (line) {
          if (/^\[[0-9]{1,4}\]\s*\S/.test(line.text)) { close(); ref = { index: index, line: line, text: line.text }; }
          else if (ref) ref.text += " " + line.text;
        });
      });
      close();
      undatedCount = undated.length;
      undated.forEach(function (e) {
        accessShows.push(show(e.index, where(e.index) + ": \"" + e.text.slice(0, 60) + "\" has a web address but no access date.", e.line, "text", []));
      });
    }
    found.push({
      id: "access-date", title: "Every web address has an access date, as the style writes it", rules: ["access-dates"],
      state: !anyText ? "unknown" : accessShows.length ? "check" : "ok",
      summary: !anyText ? NO_TEXT
        : !numberedList ? "No reference list numbered in square brackets ([1], [2], ...) was found, so its access dates were not looked at."
        : accessShows.length ? [accessShows.length - undatedCount ? plural(accessShows.length - undatedCount, "access date") + " written \"accessed\" or \"visited on\"" : "",
                                undatedCount ? plural(undatedCount, "web address", "web addresses") + " with no access date" : ""].filter(Boolean).join(" and ") +
          " in the reference list. Every web address (not a DOI link) needs an access date; IEEE writes \"Accessed: Jan. 1, 2024.\" with a capital A. Use the wording of your citation style."
        : "Every web address in the reference list has an access date, and none is written \"accessed\" or \"visited on\".",
      pages: firstFew(accessShows, 20),
      shows: accessShows.slice(0, 20)
    });

    // Web addresses in a monospaced (typewriter) font, such as Courier or
    // LaTeX's \texttt: the text, URLs included, is in one font (manual §2.1
    // p. 16). Not looked for when the text font itself is monospaced.
    var share = {}, mainFont = null;
    pages.forEach(function (p) {
      p.lines.forEach(function (line) {
        line.runs.forEach(function (run) {
          if (!run.font) return;
          share[run.font.name] = (share[run.font.name] || 0) + run.str.length;
          if (!mainFont || share[run.font.name] > share[mainFont.name]) mainFont = run.font;
        });
      });
    });
    var monoText = isMono(mainFont);
    var monoUrls = monoText ? [] : search(function (line) {
      var run = line.runs.filter(function (r) { return isMono(r.font) && /https?:\/\/|\bwww\.|doi\.org\//i.test(r.str); })[0];
      return run ? "has a web address in " + run.font.name + ", a typewriter font." : "";
    });
    var allUnread = fontsUnread(pages.map(function (p) { return p.index; }));
    found.push({
      id: "url-font", title: "Web addresses in the text font", rules: ["url-font"],
      state: !anyText ? "unknown" : monoUrls.length ? "check" : allUnread.length === count ? "unknown" : "ok",
      summary: !anyText ? NO_TEXT
        : monoUrls.length ? plural(monoUrls.length, "line") + " with a web address in a typewriter font. Set web addresses in the text font, " +
          "in footnotes, attributions, and references too; in LaTeX, use \\url{...} with \\urlstyle{same} (this toolkit's class sets it), not \\texttt."
        : allUnread.length === count ? "The fonts could not be read, so the font of web addresses could not be told; check by eye."
        : monoText ? "The text itself is in a monospaced font, so web addresses were not looked at separately."
        : "No web address in a typewriter font was found.",
      pages: firstFew(monoUrls, 30),
      shows: monoUrls.slice(0, 30)
    });

    // Fonts embedded in the PDF. TODO(verify): no row of the requirements
    // map makes embedded fonts an OGE rule, so this is information only.
    var fonts = {}, fontOrder = [], fontsUnread = [];
    pages.forEach(function (p) {
      if (p.fonts === null || p.fonts === undefined) { fontsUnread.push(p.index); return; }
      p.fonts.forEach(function (font) {
        var key = font.name + "\u0000" + font.embedded;
        if (!fonts[key]) { fonts[key] = { name: font.name, embedded: font.embedded, pages: [] }; fontOrder.push(key); }
        if (fonts[key].pages[fonts[key].pages.length - 1] !== p.index) fonts[key].pages.push(p.index);
      });
    });
    var missing = fontOrder.map(function (k) { return fonts[k]; }).filter(function (f) { return f.embedded === false; });
    var unsure = fontOrder.map(function (k) { return fonts[k]; }).filter(function (f) { return f.embedded === null; });
    var fontPages = missing.map(function (f) { return f.name + ": not embedded; used on " + pageList(f.pages) + "."; })
      .concat(unsure.map(function (f) { return f.name + ": could not tell; used on " + pageList(f.pages) + "."; }));
    if (fontsUnread.length) fontPages.push("Fonts could not be read on " + pageList(fontsUnread) + ".");
    found.push({
      id: "fonts", title: "Fonts embedded in the PDF", info: true,
      state: missing.length ? "check" : (fontsUnread.length || unsure.length) ? "unknown" : "ok",
      summary: missing.length ? missing.length + (missing.length === 1 ? " font is" : " fonts are") + " not embedded: " + missing.map(function (f) { return f.name; }).join(", ") + ". The PDF may then look different on another computer."
        : fontsUnread.length || unsure.length ? "Some fonts could not be read, so this could not be told for every page."
        : fontOrder.length ? every(fontOrder.length, "font", "is", "are") + " embedded."
        : "The PDF uses no fonts.",
      pages: fontPages,
      shows: byPage([].concat.apply([], missing.map(function (f) {
        return f.pages.map(function (index) { return show(index, "PDF page " + (index + 1) + " uses " + f.name + ", which is not embedded."); });
      })))
    });

    // Blank pages: no text and nothing drawn.
    var blank = [], blankUnknown = [];
    pages.forEach(function (p) {
      if (p.text) return;
      if (p.drawn === false) blank.push(p.index);
      else if (p.drawn !== true) blankUnknown.push(p.index);
    });
    found.push({
      id: "blank", title: "Blank pages", info: true,
      state: blank.length ? "check" : blankUnknown.length ? "unknown" : "ok",
      summary: blank.length ? pageList(blank) + (blank.length === 1 ? " has" : " have") + " no text and nothing drawn on it. A blank page is often left over from a page break; check that you meant it."
        : blankUnknown.length ? "Whether " + pageList(blankUnknown) + " " + (blankUnknown.length === 1 ? "is" : "are") + " blank could not be told."
        : "No blank pages.",
      pages: [],
      shows: blank.map(function (index) { return show(index, "PDF page " + (index + 1) + ": no text and nothing drawn."); })
    });

    // File size, for information. TODO(verify): the requirements map sets no
    // file-size limit; check OGE's current submission page for any upload limit.
    var bytes = data.fileSize || 0;
    found.push({
      id: "size", title: "File size", info: true, state: "info",
      summary: (bytes >= 1e6 ? (bytes / 1e6).toFixed(1) + " MB" : Math.max(1, Math.round(bytes / 1e3)) + " kB") +
        " (" + String(bytes).replace(/\B(?=(\d{3})+(?!\d))/g, ",") + " bytes), " + plural(count, "page") + ". The requirements map lists no file-size limit.",
      pages: []
    });

    // Toolkit version (version and creator are read above). "2026/03/14" reads "14 Mar 2026".
    function day(text) {
      var p = text.split("/");
      return Number(p[2]) + " " + ("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" ")[Number(p[1]) - 1] || p[1]) + " " + p[0];
    }
    var current = options.current || "";
    var older = version && current && compare(version[2], current) < 0;
    var newer = version && current && compare(version[2], current) > 0;
    // Versions whose change notes say they may change the PDF (CHANGELOG.md,
    // read by build_site.py); null when the page does not list them.
    var since = older && options.changes ? options.changes.filter(function (v) {
      return compare(v, version[2]) > 0 && compare(v, current) <= 0;
    }).sort(compare).reverse() : null;
    found.push({
      id: "version", title: "Toolkit version in the PDF", info: true, update: true,
      state: !version ? "info" : older ? "check" : "ok",
      summary: !version
        ? (creator ? "Made with \"" + creator.slice(0, 80) + "\", not the toolkit class, so there is no version to compare." : "The PDF names no creator, so there is no version to compare.")
        : "Made with rpi-thesis v" + version[2] + " (" + day(version[1]) + ")" +
          (older ? "; this guide offers v" + current + "." + (!since ? " Read its change notes before you submit."
              : since.length ? " The change notes say " + (since.length === 1 ? "v" + since[0] + " changes" : since.length + " of the versions since yours change") +
                " how the PDF can look" + (since.length > 1 ? " (v" + since.join(", v") + ")" : "") + ": read " + (since.length === 1 ? "its" : "their") + " notes before you update, then compare every page."
              : " The change notes say none of the versions since yours changes the PDF.")
            : newer ? "; newer than v" + current + ", the version this guide offers."
            : current ? ", the version this guide offers." : "."),
      pages: []
    });
    var known = (options.rules && options.rules.rules) || {};
    found.forEach(function (f) {
      f.shows = f.shows || [];
      f.coverage = f.coverage || "";
      (f.rules || []).forEach(function (id) {
        if (RULE_IDS.indexOf(id) < 0) throw new Error("PdfCheckCore: the rule " + id + " is not in RULE_IDS.");
        if (!known[id]) throw new Error("PdfCheckCore: the rule " + id + " is not in the rules data (docs/project/requirements.md).");
      });
    });
    return found;
  }
  function compare(a, b) {
    a = a.split(".").map(Number); b = b.split(".").map(Number);
    for (var i = 0; i < 3; i++) if (a[i] !== b[i]) return a[i] - b[i];
    return 0;
  }

  root.PdfCheckCore = { PDFJS_VERSION: PDFJS_VERSION, RULE_IDS: RULE_IDS, MEASURE_IDS: MEASURE_IDS,
                        read: read, analyse: analyse };
})(typeof self !== "undefined" ? self : this);
