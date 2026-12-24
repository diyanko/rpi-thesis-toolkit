// "Bring back what they sent" (docs/share-drafts.md): reading a marked-up
// Word file, a commented PDF, or an edited chapter, and finding each change's
// place in the student's own .tex files. No page code here, so
// scripts/tests/test_feedback.py can run it in a headless browser.
//
//   readTex(name, source) -> {name, source, paras}   what a reader sees of a
//       chapter, each character with its place in the source.
//   unzip(bytes) -> {name: () => Promise<Uint8Array>}
//   readWord(parts) -> {paras, comments, formatting}   tracked changes and
//       comments of a .docx (its unzipped parts).
//   fromWord(word, chapters) -> {edits, comments, formatting, joins}
//   fromTex(theirs, chapters) -> {edits}               an edited copy of a chapter
//   fromPdf(notes, chapters) -> {comments}             notes: [{quote, text, ...}]
//   apply(chapter, edits) -> source with those edits made
//
// An edit is {file, line, from, to, put, before, removed, added, after, who};
// from and to are places in the source, put is LaTeX. An edit whose place is
// not certain, or that would cut through a command, an equation or a comment,
// has why instead ("place" or "markup") and is left to the student: a wrong
// change in a thesis is worse than one made by hand.
//
// Nothing here loads, runs or sends anything: a Word file's XML is parsed with
// DOMParser into a document of its own and only its text is read.
(function (root) {
  "use strict";
  var OBJECT = "\ufffc";     // an equation, citation, picture: something that is not words
  var CONTEXT = 70;          // characters shown on each side of a change
  var MAX_CELLS = 4000000;   // size of the largest comparison table

  // ---------- LaTeX as a reader sees it --------------------------------------
  // Commands whose arguments are not text on the page. "object": something
  // else is printed there (a citation, a number); "none": nothing is.
  var OBJECTS = /^(?:[A-Za-z]*cite[A-Za-z]*|ref|eqref|autoref|[cC]ref|[cC]refrange|vref|nameref|pageref|url|includegraphics|qty|SI|si|unit|num|ang|ce|verb|gls|Gls|glspl|Glspl|acrshort|acrlong|ac|input|include)$/;
  var HIDDEN = /^(?:label|vspace|hspace|setlength|addtolength|index|glsadd|usepackage|documentclass|thesissetup|committeemember|(?:re|provide)?newcommand|DeclareMathOperator|newenvironment|newtheorem|theoremstyle|setcounter|addtocounter|bibliography|bibliographystyle|addbibresource|nocite|graphicspath|captionsetup|hypersetup|lstset|cmidrule|cline|rowcolor|cellcolor|columncolor|color|pagestyle|thispagestyle|includeonly|phantomsection|addcontentsline|markboth|markright|hyphenation|definecolor|sisetup|usetikzlibrary)$/;
  // Commands that print nothing and take no argument. One not named anywhere
  // here is the student's own shortcut: what it prints is an "object" too.
  var SILENT = /^(?:rm|bf|it|sc|sf|tt|em|(?:rm|bf|md|it|sl|sc|up|sf|tt|normal)(?:family|series|shape|font)|tiny|scriptsize|footnotesize|small|normalsize|[lL]arge|LARGE|[hH]uge|centering|raggedright|raggedleft|arraybackslash|(?:no)?indent|par|(?:small|med|big)skip|[hv]fill|(?:clear(?:double)?|new|no)page|(?:page|no|good|allow|big)break|FloatBarrier|protect|relax|leavevmode|strut|(?:top|mid|bottom|h)(?:rule|line)|end(?:first|last)?(?:head|foot)|appendix|maketitle|tableofcontents|listof[a-z]+|print[a-z]+|thesis[a-z]+|(?:single|double|onehalf)spac(?:e|ing)|sloppy|fussy|left|right|onecolumn|twocolumn|(?:front|main|back)matter|makeat(?:letter|other)|selectfont|xspace|qedhere|ignorespaces)$/;
  // Commands whose argument is a paragraph of its own.
  var OWN = /^(?:part|chapter|section|subsection|subsubsection|paragraph|subparagraph|frontchapter|caption|captionof|subcaption|chapterattribution|title)$/;
  var MATH = /^(?:equation|align|alignat|flalign|gather|multline|eqnarray|displaymath|math|dmath)\*?$/;
  var CODE = /^(?:verbatim|Verbatim|lstlisting|minted|comment|filecontents|alltt|tikzpicture|algorithmic|algorithm)\*?$/;
  var SYMBOL = { "%": "%", "&": "&", "_": "_", "#": "#", "$": "$", "{": "{", "}": "}", " ": " ", ",": " ", ";": " ", ":": " ",
    dots: "\u2026", ldots: "\u2026", textellipsis: "\u2026", textendash: "\u2013", textemdash: "\u2014", textbackslash: "\\",
    textasciitilde: "~", textasciicircum: "^", textquoteright: "\u2019", textquoteleft: "\u2018", ss: "\u00df", ae: "\u00e6",
    AE: "\u00c6", oe: "\u0153", OE: "\u0152", o: "\u00f8", O: "\u00d8", l: "\u0142", L: "\u0141", aa: "\u00e5", AA: "\u00c5",
    i: "\u0131", S: "\u00a7", P: "\u00b6", copyright: "\u00a9", textregistered: "\u00ae", texttrademark: "\u2122",
    textdegree: "\u00b0", textmu: "\u00b5", LaTeX: "LaTeX", TeX: "TeX", quad: " ", qquad: " " };
  var ACCENT = { "'": "\u0301", "`": "\u0300", "^": "\u0302", "\"": "\u0308", "~": "\u0303", "=": "\u0304", ".": "\u0307",
    c: "\u0327", v: "\u030c", u: "\u0306", H: "\u030b", r: "\u030a", k: "\u0328" };

  function readTex(name, source) {
    var paras = [], text = "", from = [], to = [], tail = 0;   // tail: after a footnote or label that ends the paragraph
    var starts = [0];
    for (var n = source.indexOf("\n"); n >= 0; n = source.indexOf("\n", n + 1)) starts.push(n + 1);
    function put(s, a, b) { for (var k = 0; k < s.length; k++) { text += s.charAt(k); from.push(a); to.push(b); } }
    function flush() {
      while (text && text.charAt(text.length - 1) === " ") { text = text.slice(0, -1); from.pop(); to.pop(); }
      if (/[^\s\ufffc]/.test(text)) paras.push({ file: name, text: text, from: from, to: to, end: Math.max(tail, to[to.length - 1]) });
      text = ""; from = []; to = []; tail = 0;
    }
    // The place after the group that opens at i ({...} or [...]); -1 if none opens there.
    function group(i, end, open) {
      if (source.charAt(i) !== open) return -1;
      var close = open === "{" ? "}" : "]", depth = 0;
      for (; i < end; i++) {
        var c = source.charAt(i);
        if (c === "\\") i++;
        else if (c === "%") { i = source.indexOf("\n", i); if (i < 0) return end; }
        else if (c === "{" && open === "[") { i = group(i, end, "{") - 1; if (i < 0) return end; }
        else if (c === open) depth++;
        else if (c === close && --depth === 0) return i + 1;
      }
      return end;
    }
    function blanks(i, end) { while (i < end && /[ \t]/.test(source.charAt(i))) i++; return i; }
    function groups(i, end) {   // after every [..], (..) and {..} that follows
      for (;;) {
        var j = blanks(i, end), k = Math.max(group(j, end, "["), group(j, end, "{"));
        if (k < 0) return i;
        i = k;
      }
    }
    // Reads source[i..end) into the paragraphs; saved text is put aside for an
    // argument that is a paragraph of its own (a heading, a caption, a footnote).
    function own(a, b, breaks) {
      if (breaks) flush();
      var kept = [text, from, to, tail];
      text = ""; from = []; to = [];
      read(a, b);
      flush();
      text = kept[0]; from = kept[1]; to = kept[2]; tail = kept[3];
    }
    function read(i, end) {
      while (i < end) {
        var c = source.charAt(i), j;
        if (c === "%") {
          j = source.indexOf("\n", i);
          i = j < 0 ? end : blanks(j + 1, end);
          if (source.charAt(i) === "\n" && j >= 0) { flush(); i++; }   // an empty line follows the comment
          continue;
        }
        if (/\s/.test(c)) {
          for (j = i; j < end && /\s/.test(source.charAt(j)); j++);
          if (source.slice(i, j).split("\n").length > 2) flush();
          else if (text && text.charAt(text.length - 1) !== " ") put(" ", i, j);
          i = j;
          continue;
        }
        if (c === "$") {
          var mark = source.charAt(i + 1) === "$" ? "$$" : "$";
          j = i + mark.length;
          while (j < end && source.substr(j, mark.length) !== mark) j += source.charAt(j) === "\\" ? 2 : 1;
          j = Math.min(end, j + mark.length);
          put(OBJECT, i, j);
          i = j;
          continue;
        }
        if (c === "{" || c === "}") { i++; continue; }
        if (c === "&") { flush(); i++; continue; }
        if (c === "~") { put(" ", i, i + 1); i++; continue; }
        if (c === "`" || c === "'") {
          var two = source.charAt(i + 1) === c;
          put(c === "`" ? (two ? "\u201c" : "\u2018") : (two ? "\u201d" : "\u2019"), i, i + (two ? 2 : 1));
          i += two ? 2 : 1;
          continue;
        }
        if (c === "-") {
          for (j = i; source.charAt(j) === "-" && j < i + 3; j++);
          put(["-", "\u2013", "\u2014"][j - i - 1], i, j);
          i = j;
          continue;
        }
        if (c !== "\\") { put(c, i, i + 1); i++; continue; }

        var word = /^\\([A-Za-z@]+)\*?/.exec(source.slice(i, i + 60));
        if (!word) {
          var s = source.charAt(i + 1);
          if (s === "\\") { flush(); i = Math.max(i + 2, group(i + 2, end, "[")); }
          else if (s === "[" || s === "(") {
            j = source.indexOf(s === "[" ? "\\]" : "\\)", i);
            j = j < 0 ? end : j + 2;
            put(OBJECT, i, j);
            i = j;
          }
          else if (ACCENT[s]) i = accent(i, i + 2, s, end);
          else { if (SYMBOL[s]) put(SYMBOL[s], i, i + 2); i += 2; }
          continue;
        }
        var command = word[1], after = i + word[0].length;
        if (command === "begin" || command === "end") {
          var close = group(after, end, "{"), env = source.slice(after + 1, close - 1);
          if (command === "begin" && (MATH.test(env) || CODE.test(env))) {
            j = source.indexOf("\\end{" + env + "}", close);
            j = j < 0 ? end : j + env.length + 6;
            if (MATH.test(env)) put(OBJECT, i, j); else flush();
            i = j;
          } else {
            flush();
            if (command === "begin" && source.charAt(close) === "[" && !/tabular|array|minipage|list|figure|table|enumerate|itemize|algorithm|quot|center/.test(env)) {
              j = group(close, end, "[");   // \begin{theorem}[Name]: "Theorem 1 (Name)."
              own(close + 1, j - 1);
              i = j;
            }
            else i = command === "begin" && /tabular|array|minipage|longtable|threeparttable|list|figure|table|enumerate|itemize/.test(env) ? groups(close, end) : close;
          }
        }
        else if (command === "verb") {
          j = source.indexOf(source.charAt(after), after + 1);
          j = j < 0 ? end : j + 1;
          put(OBJECT, i, j);
          i = j;
        }
        else if (command === "footnote" || command === "footnotetext" || command === "thanks") {
          j = Math.max(after, group(after, end, "["));
          var note = group(j, end, "{"), before = paras.length;
          if (note > 0) own(j + 1, note - 1);
          if (paras.length > before) paras[paras.length - 1].note = true;
          i = Math.max(note, after);
          if (text) tail = i;
        }
        else if (OWN.test(command)) {
          j = Math.max(after, group(after, end, "["));
          if (command === "captionof") j = Math.max(j, group(j, end, "{"));
          j = blanks(j, end);
          var inner = group(j, end, "{");
          var count = paras.length;
          if (inner > 0) own(j + 1, inner - 1, true);
          i = Math.max(inner, after);
          if (paras.length > count) paras[paras.length - 1].end = i + /^(?:\s*\\label\s*\{[^{}]*\})*/.exec(source.slice(i, i + 200))[0].length;
        }
        else if (command === "item") {
          flush();
          i = blanks(after, end);
          j = group(i, end, "[");
          if (j > 0) { own(i + 1, j - 1); i = j; }
        }
        else if (command === "par" || command === "newline" || command === "linebreak") { flush(); i = after; }
        else if (command === "parbox" || command === "makebox" || command === "framebox") {   // [..][..][..]{width}{text}; the boxes have no {width}
          for (i = after; (j = group(i, end, "[")) > 0;) i = j;
          if (command === "parbox") i = Math.max(i, group(i, end, "{"));
        }
        else if (command === "href" || command === "textcolor") i = Math.max(after, group(after, end, "{"), group(group(after, end, "["), end, "{"));
        else if (command === "multicolumn" || command === "multirow") i = Math.max(after, group(group(after, end, "{"), end, "{"));
        else if (HIDDEN.test(command)) {
          if (source.charAt(after) === "(") after = source.indexOf(")", after) + 1;   // \cmidrule(lr){1-2}
          i = groups(after, end);
          if (text) tail = i;
        }
        else if (OBJECTS.test(command)) { j = groups(after, end); put(OBJECT, i, j); i = j; }
        else if (ACCENT[command]) i = accent(i, after, command, end);
        else {
          if (SYMBOL[command]) {
            j = source.substr(after, 2) === "{}" ? after + 2 : blanks(after, end);
            put(SYMBOL[command], i, j);
            i = j;
          } else {   // \emph{text}: the text shows
            var bare = source.substr(after, 2) === "{}";
            j = bare ? after + 2 : blanks(after, end);
            if ((bare || !/[{[]/.test(source.charAt(j))) && !SILENT.test(command)) put(OBJECT, i, j);
            i = j;
          }
        }
      }
    }
    function accent(i, j, mark, end) {   // \'e, \'{e}, \c{c}
      j = blanks(j, end);
      var close = group(j, end, "{"), letter = close > 0 ? source.slice(j + 1, close - 1) : source.charAt(j);
      letter = letter.replace(/^\\([ij])$/, "$1");
      if (!/^[A-Za-z]$/.test(letter)) return j;
      var made = (letter + ACCENT[mark]).normalize("NFC"), last = close > 0 ? close : j + 1;
      put(made, i, last);
      return last;
    }
    // Only the document: a preamble holds settings, not words.
    var begin = source.indexOf("\\begin{document}"), finish = source.indexOf("\\end{document}");
    read(begin < 0 ? 0 : begin + 16, finish < 0 ? source.length : finish);
    flush();
    return { name: name, source: source, paras: paras, starts: starts };
  }
  function lineOf(chapter, at) {
    var low = 0, high = chapter.starts.length - 1;
    while (low < high) {
      var mid = (low + high + 1) >> 1;
      if (chapter.starts[mid] <= at) low = mid; else high = mid - 1;
    }
    return low + 1;
  }

  // ---------- Comparing words -------------------------------------------------
  // Typographic variants count as the same character; the length never changes.
  function plain(text) {
    return text.replace(/[\u201c\u201d\u201e\u00ab\u00bb]/g, "\"").replace(/[\u2018\u2019\u201a\u2032`]/g, "'")
      .replace(/[\u2010-\u2015\u2212]/g, "-").replace(/[\s\u00a0\u2000-\u200a\u202f]/g, " ");
  }
  // Words, single marks, and spaces, with their places.
  function tokens(text) {
    var out = [], pattern = /\p{N}+(?:\.\p{N}+)+|[\p{L}\p{N}]+|\s+|[^\p{L}\p{N}\s]/gu, m;
    while ((m = pattern.exec(text))) out.push({ t: /^\s/.test(m[0]) ? " " : m[0], at: m.index, end: m.index + m[0].length });
    return out;
  }
  // The longest common sequence of two lists of strings: [[i, j], ...].
  function common(a, b) {
    var head = 0, tail = 0, pairs = [], i, j;
    while (head < a.length && head < b.length && a[head] === b[head]) { pairs.push([head, head]); head++; }
    while (tail < a.length - head && tail < b.length - head && a[a.length - 1 - tail] === b[b.length - 1 - tail]) tail++;
    var n = a.length - head - tail, m = b.length - head - tail;
    if (n && m && n * m <= MAX_CELLS) {
      var width = m + 1, table = new Uint16Array((n + 1) * width);
      for (i = n - 1; i >= 0; i--) for (j = m - 1; j >= 0; j--) {
        table[i * width + j] = a[head + i] === b[head + j] ? table[(i + 1) * width + j + 1] + 1
          : Math.max(table[(i + 1) * width + j], table[i * width + j + 1]);
      }
      for (i = 0, j = 0; i < n && j < m;) {
        if (a[head + i] === b[head + j]) { pairs.push([head + i, head + j]); i++; j++; }
        else if (table[(i + 1) * width + j] >= table[i * width + j + 1]) i++;
        else j++;
      }
    }
    for (i = tail; i > 0; i--) pairs.push([a.length - i, b.length - i]);
    return pairs;
  }

  // Which paragraph of the chapters is this text? Rare words count most.
  function index(chapters) {
    var paras = [], byWord = new Map();
    chapters.forEach(function (chapter) {
      chapter.paras.forEach(function (para) {
        para.chapter = chapter;
        para.words = bag(para.text);
        para.words.forEach(function (word) {
          if (!byWord.has(word)) byWord.set(word, []);
          byWord.get(word).push(paras.length);
        });
        paras.push(para);
      });
    });
    return { paras: paras, byWord: byWord, last: -1 };
  }
  function bag(text) { return new Set(plain(text).toLowerCase().match(/[\p{L}\p{N}]+/gu) || []); }
  // "Appendix A. ", "3.1 ", "Table 2.1. ", "Theorem 1 (Name). ": the start LaTeX makes.
  var NUMBERED = /^(?:Proof\.\s+|(?:\p{Lu}\p{Ll}+\s+)?(?:\d+(?:\.\d+)*|[A-Z](?:\.\d+)*)\.?\s+(?:\([^)]*\)\.\s+)?)(?=\S)/u;
  function find(places, text) {
    var words = bag(text.replace(NUMBERED, "")), total = 0, scores = new Map();
    words.forEach(function (word) {
      var hits = places.byWord.get(word), weight = 1 / Math.sqrt(1 + (hits ? hits.length : 0));
      if (/^\d+$/.test(word) || word.length === 1) weight /= 10;   // numbers come from LaTeX, not the source
      total += weight;
      (hits || []).forEach(function (k) { scores.set(k, (scores.get(k) || 0) + weight); });
    });
    var best = null;
    scores.forEach(function (score, k) {
      var para = places.paras[k];
      var share = score / total, size = words.size / Math.max(words.size, para.words.size);
      // The words of theirs found here, then how much of this paragraph they
      // are, then (between copies such as two "Methods" headings) the next one on.
      var ahead = k > places.last ? 1 / (1 + (k - places.last) / 50) : 0;
      var value = share + 0.2 * size + 0.02 * ahead;
      if (!best || value > best.value) best = { k: k, value: value, share: share };
    });
    if (!best || best.share < 0.5) return null;
    return best;
  }

  // Each character of their text -> its place in the paragraph, or -1.
  function align(theirs, para) {
    var a = tokens(plain(theirs)), b = tokens(plain(para.text)), map = new Int32Array(theirs.length).fill(-1);
    common(a.map(function (t) { return t.t; }), b.map(function (t) { return t.t; })).forEach(function (pair) {
      var x = a[pair[0]], y = b[pair[1]];
      for (var k = 0; k < Math.min(x.end - x.at, y.end - y.at); k++) map[x.at + k] = y.at + k;
    });
    return map;
  }

  // ---------- Word files --------------------------------------------------------
  function inflate(bytes) {
    var stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream("deflate-raw"));
    return new Response(stream).arrayBuffer().then(function (buffer) { return new Uint8Array(buffer); });
  }
  function unzip(bytes) {
    var view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength), at = bytes.length - 22, files = {};
    while (at >= 0 && view.getUint32(at, true) !== 0x06054b50) at--;
    if (at < 0) throw new Error("not a ZIP file");
    var count = view.getUint16(at + 10, true), decoder = new TextDecoder();
    at = view.getUint32(at + 16, true);
    for (var k = 0; k < count && view.getUint32(at, true) === 0x02014b50; k++) {
      var nameLength = view.getUint16(at + 28, true);
      entry(decoder.decode(bytes.subarray(at + 46, at + 46 + nameLength)), view.getUint16(at + 10, true),
            view.getUint32(at + 20, true), view.getUint32(at + 42, true));
      at += 46 + nameLength + view.getUint16(at + 30, true) + view.getUint16(at + 32, true);
    }
    function entry(name, method, size, local) {
      if (/\/$/.test(name)) return;
      files[name] = function () {
        var start = local + 30 + view.getUint16(local + 26, true) + view.getUint16(local + 28, true);
        var data = bytes.subarray(start, start + size);
        return method === 0 ? Promise.resolve(data) : inflate(data);
      };
    }
    return files;
  }
  var WORD_PARTS = ["word/document.xml", "word/footnotes.xml", "word/endnotes.xml", "word/comments.xml"];
  function wordParts(files) {
    var parts = {};
    return Promise.all(WORD_PARTS.map(function (name) {
      return files[name] ? files[name]().then(function (data) { parts[name] = new TextDecoder().decode(data); }) : null;
    })).then(function () { return parts; });
  }

  function readWord(parts) {
    var out = { paras: [], comments: [], formatting: 0, joins: 0 }, open = {}, said = {};
    function parse(name) {
      return parts[name] ? new DOMParser().parseFromString(parts[name], "application/xml") : null;
    }
    function attribute(node, name) {   // w:author, whatever prefix the file uses
      for (var k = 0; k < node.attributes.length; k++) if (node.attributes[k].localName === name) return node.attributes[k].value;
      return "";
    }
    function children(node, name) {
      return Array.prototype.filter.call(node.children, function (child) { return child.localName === name; });
    }
    function mark(p, name) {   // the paragraph's own end was typed or deleted
      var pPr = children(p, "pPr")[0], rPr = pPr && children(pPr, "rPr")[0];
      return rPr && children(rPr, name)[0];
    }
    function style(p) {
      var pPr = children(p, "pPr")[0], node = pPr && children(pPr, "pStyle")[0];
      return node ? attribute(node, "val") : "";
    }
    function every(doc, name) { return Array.prototype.slice.call(doc.getElementsByTagNameNS("*", name)); }

    var notes = parse("word/comments.xml");
    if (notes) every(notes, "comment").forEach(function (node) {
      var text = every(node, "p").map(function (p) {
        return every(p, "t").map(function (t) { return t.textContent; }).join("");
      }).join("\n").trim();
      said[attribute(node, "id")] = { who: attribute(node, "author"), text: text, quote: "", para: null, at: 0 };
    });

    WORD_PARTS.slice(0, 3).forEach(function (name) {
      var doc = parse(name), para = null;
      if (!doc) return;
      out.formatting += every(doc, "rPrChange").length + every(doc, "pPrChange").length;
      every(doc, "p").forEach(function (p) {
        for (var up = p.parentNode; up; up = up.parentNode) if (up.localName === "Fallback") return;   // a second copy for old versions
        if (!para) { para = { text: "", edits: [], note: name !== WORD_PARTS[0] }; out.paras.push(para); }
        if (/^Bibliography/.test(style(p))) para.reference = true;
        walk(p, "", null, para);
        var typed = mark(p, "ins"), dropped = mark(p, "del");
        if (typed) add(para, "\n\n", "ins", typed);   // Enter pressed here: the next paragraph was part of this one
        else para = null;
        if (dropped && p.textContent.trim() && !allDeleted(out.paras[out.paras.length - 1])) out.joins++;
      });
    });
    function allDeleted(p) { return p.edits.length === 1 && p.edits[0].b - p.edits[0].a === p.text.length; }

    function add(para, text, state, by) {
      var at = para.text.length, last = para.edits[para.edits.length - 1];
      if (!state) { para.text += text; return; }
      if (!last || last.b !== at || (last.closed)) para.edits.push(last = { a: at, b: at, added: "", who: attribute(by, "author") });
      if (state === "del") { para.text += text; last.b = para.text.length; } else last.added += text;
    }
    function walk(node, state, by, para) {
      Array.prototype.forEach.call(node.children, function (child) {
        var kind = child.localName;
        if (kind === "ins" || kind === "moveTo") { if (state !== "del") walk(child, "ins", child, para); else walk(child, "gone", child, para); }
        else if (kind === "del" || kind === "moveFrom") walk(child, state === "ins" ? "gone" : "del", child, para);
        else if (kind === "commentRangeStart") open[attribute(child, "id")] = true;
        else if (kind === "commentRangeEnd") delete open[attribute(child, "id")];
        else if (kind === "t" || kind === "delText") text(child.textContent);
        else if (kind === "tab" && node.localName === "r" || kind === "br" || kind === "cr") text(" ");
        else if (kind === "noBreakHyphen") text("-");
        else if (kind === "oMath" || kind === "oMathPara" || kind === "drawing" || kind === "pict" || kind === "object") {
          text(OBJECT);
          if (kind === "drawing" || kind === "pict") return;
        }
        else if (kind === "commentReference") {
          var note = said[attribute(child, "id")];
          if (note && !note.para) { note.para = para; note.at = para.text.length; }
        }
        else if (!/^(?:pPr|rPr|instrText|delInstrText|p|sectPr|sdtPr)$/.test(kind)) walk(child, state, by, para);
      });
      function text(value) {
        if (state === "gone") return;   // typed and deleted again
        value = value.replace(/\u0131(?=[\u0300-\u036f])/g, "i").normalize("NFC");
        Object.keys(open).forEach(function (id) {
          var note = said[id];
          if (!note) return;
          if (!note.para) { note.para = para; note.at = para.text.length; }
          if (note.para === para && state !== "ins") note.quote += value;
        });
        add(para, value, state, by);
      }
    }
    // Two changes with only a space between them are one to the reader.
    out.paras.forEach(function (para) {
      para.edits = para.edits.reduce(function (list, edit) {
        var last = list[list.length - 1], gap = last && para.text.slice(last.b, edit.a);
        if (last && gap.length <= 1 && !gap.trim() && last.who === edit.who && last.added && edit.added) {
          last.added += gap + edit.added;
          last.b = edit.b;
        } else list.push(edit);
        return list;
      }, []);
    });
    out.comments = Object.keys(said).map(function (id) { return said[id]; }).filter(function (note) { return note.text; });
    return out;
  }

  // ---------- Their changes, in the student's files --------------------------
  function latex(text) {   // typed words -> LaTeX: the converter's escaping, with LaTeX's own quotes
    return text.split("\n\n").map(function (part) {
      return root.ConvertCore.escapeText(part.replace(/\u2018/g, "\u0002").replace(/\u2019/g, "'").replace(/\u201c/g, "\u0003").replace(/\u201d/g, "''")
        .replace(/\u0002/g, "`").replace(/\u0003/g, "``"), null);
    }).join("\n\n");
  }
  function snippet(text, a, b) {
    var before = text.slice(Math.max(0, a - CONTEXT), a), after = text.slice(b, b + CONTEXT);
    if (a > CONTEXT) before = "\u2026 " + before.replace(/^\S*\s/, "");
    if (b + CONTEXT < text.length) after = after.replace(/\s\S*$/, "") + " \u2026";
    return [before, after];
  }
  // Can source[from..to) be taken out in one piece?
  function whole(piece) {
    var depth = 0;
    for (var i = 0; i < piece.length; i++) {
      var c = piece.charAt(i);
      if (c === "\\") { if (/^\\(?:begin|end|item|label)\b/.test(piece.slice(i))) return false; i++; }
      else if (c === "%") return false;
      else if (c === "{") depth++;
      else if (c === "}" && --depth < 0) return false;
    }
    return depth === 0;
  }
  // "very" and its space, of \emph{very} text: the command goes with its words.
  function styled(source, from, to, deleted) {
    var open = /\\(?:emph|text[a-z]{2}|underline|enquote)\{$/.exec(source.slice(Math.max(0, from - 20), from));
    if (open && (deleted && source.charAt(to) === "}" || !whole(source.slice(from, to)))) {
      var start = from - open[0].length, end = whole(source.slice(start, to)) ? to : to + 1;
      if (whole(source.slice(start, end))) return [start, end];
    }
    if (source.charAt(to) === "}" && !whole(source.slice(from, to)) && whole(source.slice(from, to + 1))) return [from, to + 1];
    return [from, to];
  }
  // Do the words around the change sit around the same place in the source?
  function sure(text, map, a, b) {
    var skip = (NUMBERED.exec(text) || [""])[0].length;
    var words = tokens(text).filter(function (t) { return t.at >= skip && /[\p{L}]/u.test(t.t); });   // not numbers: LaTeX makes most of them
    var near = words.filter(function (t) { return t.end <= a; }).slice(-3).concat(words.filter(function (t) { return t.at >= b; }).slice(0, 3));
    return near.filter(function (t) { return map[t.at] >= 0; }).length * 2 >= near.length;
  }
  // Inside a figure or a table, where a new paragraph has no place of its own.
  function boxed(source, at) {
    var depth = 0;
    source.slice(0, at).replace(/\\(begin|end)\{(?:figure|table|longtable|tabular[xy]?|tabulary|sidewaysfigure|sidewaystable|wrapfigure|wraptable)\*?\}/g,
      function (_, which) { depth += which === "begin" ? 1 : -1; });
    return depth > 0;
  }
  function placeEdit(edit, text, map, para) {
    var chapter = para.chapter, source = chapter.source, a = edit.a, b = edit.b, from, to, k;
    if (edit.removed.indexOf(OBJECT) >= 0) return { why: "markup" };
    if (b > a) {
      for (k = a; k < b; k++) if (map[k] < 0 || (k > a && map[k] !== map[k - 1] + 1)) return { why: map[a] < 0 && map[b - 1] < 0 ? "place" : "markup" };
      from = para.from[map[a]];
      to = para.to[map[b - 1]];
      var piece = styled(source, from, to, !edit.added);
      from = piece[0];
      to = piece[1];
      if (!whole(source.slice(from, to))) return { why: "markup" };
    } else if (a > 0 && map[a - 1] >= 0) from = to = para.to[map[a - 1]];
    else if (a < text.length && map[a] >= 0) from = to = para.from[map[a]];
    else return { why: "place" };
    if (!sure(text, map, a, b)) return { why: "place" };
    if (b === a && /^\n\n/.test(edit.added) && map[a - 1] === para.text.length - 1) from = to = para.end;
    if (/\n\n/.test(edit.added) && boxed(source, from)) return { why: "markup" };
    // Typed after a space that LaTeX has as a line break: keep the break.
    if (b === a && a > 0 && /\s/.test(source.charAt(from - 1)) && edit.added) from = to;
    return { from: from, to: to };
  }
  // As LaTeX, with a blank line after a new paragraph where the next one would join it.
  function typed(added, source, at) {
    var next = /^[ \t]*(\n?)[ \t]*(?!\\(?:begin|end|\[)|%)\S/.exec(source.slice(at, at + 400));
    return latex(added) + (/^\n\n/.test(added) && next ? next[1] ? "\n" : "\n\n" : "");
  }
  function fromWord(word, chapters) {
    var places = index(chapters), edits = [], comments = [];
    word.paras = word.paras.filter(function (para, n) {   // what copy.js adds
      return !/^\s*\[Picture: [^\]]*\]\s*$/.test(para.text) && !(/^\s*References\s*$/.test(para.text) && (word.paras[n + 1] || { reference: true }).reference);
    });
    word.paras.forEach(function (para) {
      var mine = null, map = null;
      function locate() {
        if (mine) return;
        var hit = !para.reference && /[\p{L}\p{N}]/u.test(para.text) ? find(places, para.text) : null;
        if (hit) {
          places.last = hit.k;
          mine = places.paras[hit.k];
          para.k = hit.k;
          map = align(para.text, mine);
        }
        para.mine = mine;
        para.map = map;
      }
      locate();
      para.edits.forEach(function (edit) {
        edit.removed = para.text.slice(edit.a, edit.b);
        if (!edit.removed.trim() && !edit.added.trim()) return;       // only spacing
        if (plain(edit.removed) === plain(edit.added)) return;
        var around = snippet(para.text, edit.a, edit.b);
        var item = { file: "", line: 0, before: around[0], removed: edit.removed, added: edit.added, after: around[1], who: edit.who };
        var at = mine ? placeEdit(edit, para.text, map, mine) : { why: "place" };
        if (mine) { item.file = mine.file; item.line = lineOf(mine.chapter, at.why ? near(map, edit.a, mine) : at.from); }
        if (para.reference) item.file = "references.bib";
        if (at.why) item.why = at.why;
        else { item.from = at.from; item.to = at.to; item.put = typed(edit.added, mine.chapter.source, at.to); }
        edits.push(item);
      });
    });
    var untracked = !word.paras.some(function (para) { return para.edits.length; });
    if (untracked) {
      var long = word.paras.filter(function (para) { return !para.reference && (para.text.match(/\p{L}{2,}/gu) || []).length > 7; });
      if (long.length && long.filter(function (para) { return para.mine; }).length * 2 < long.length) return { edits: [], unknown: true };
      var missing = pairUp(word.paras, places);
      edits = compare(word.paras);
    }
    word.comments.forEach(function (note) {
      var item = { file: "", line: 0, quote: note.quote.trim(), text: note.text, who: note.who };
      var para = note.para;
      if (para && para.mine) {
        item.file = para.mine.file;
        item.line = lineOf(para.mine.chapter, near(para.map, note.quote ? Math.max(0, para.text.indexOf(note.quote)) : note.at, para.mine));
      }
      if (!item.quote && para) item.quote = snippet(para.text, note.at, note.at)[0].trim();
      comments.push(item);
    });
    return { edits: edits, comments: comments, formatting: word.formatting, joins: word.joins, untracked: untracked && edits.length + missing.length > 0,
             missing: untracked ? missing.map(function (para) { return { file: para.file, line: lineOf(para.chapter, para.from[0]) }; }) : [] };
  }

  // Track changes was off, and some paragraphs are too different to be found
  // by their words: they are paired with the student's paragraphs that nothing
  // else matched, between the same two neighbors. Returns the student's
  // paragraphs there that are still without a partner.
  function pairUp(paras, places) {
    var words = /\p{L}{2,}/gu, taken = new Set(), missing = [], files = new Set();
    function size(text) { return (text.match(words) || []).length; }
    function alike(a, b) {
      var x = bag(a.replace(NUMBERED, "")), shared = 0;
      x.forEach(function (word) { if (b.words.has(word)) shared++; });
      return 2 * shared / Math.max(1, x.size + b.words.size);
    }
    paras = paras.filter(function (para) { return !para.reference && /[\p{L}\p{N}]/u.test(para.text.replace(/\ufffc|\(\d[\d.]*\)/g, "")); });
    var order = -1;
    paras.forEach(function (para, n) {   // a few words can match anywhere: only in their turn
      if (!para.mine || para.note) return;
      var next = paras.slice(n + 1).filter(function (p) { return p.mine && !p.note && size(p.text) > 4; })[0];
      var stray = size(para.text) < 5 && (para.k < order || next && next.k > order && para.k > next.k);
      if (stray || para.k !== order && para.text.length < para.mine.text.length / 4 && size(para.text) < 3) { para.mine = para.map = null; return; }
      if (size(para.text) > 4) order = para.k;
    });
    paras.forEach(function (para) {
      if (para.mine && !para.note === !!para.mine.note) para.mine = para.map = null;   // a footnote is not a paragraph
      if (para.mine) { taken.add(para.k); files.add(para.mine.file); }
    });
    function edge(para, step) {
      for (var k = para.k; places.paras[k] && places.paras[k].chapter === para.mine.chapter; k += step);
      return k;
    }
    function pair(paras, note) {
      var anchors = [-1];
      paras.forEach(function (para, n) { if (para.mine) anchors.push(n); });
      anchors.forEach(function (before, turn) {
        var after = turn + 1 < anchors.length ? anchors[turn + 1] : paras.length, inside = before >= 0 && after < paras.length;
        // Before the first match and after the last: to the end of that file.
        var first = before >= 0 ? paras[before].k : note ? -1 : edge(paras[after], -1);
        var last = after < paras.length ? paras[after].k : note ? places.paras.length : edge(paras[before], 1);
        if (last < first || last - first > 60 && !note) return;
        var theirs = paras.slice(before + 1, after), own = [];
        for (var k = first + 1; k < last; k++) if (!taken.has(k) && !!places.paras[k].note === note) own.push(k);
        if (!inside && !note || theirs.length !== own.length) {   // the likeliest partner for each, in order
          var from = 0, rest = [];
          theirs = theirs.filter(function (para) {
            var best = -1, score = 0.25;
            for (var o = from; o < own.length; o++) { var s = alike(para.text, places.paras[own[o]]); if (s > score) { score = s; best = o; } }
            if (best < 0) return false;
            rest.push(own[best]);
            from = best + 1;
            return true;
          });
          own.forEach(function (k) { if (rest.indexOf(k) < 0 && size(places.paras[k].text) > 1) missing.push(places.paras[k]); });
          own = rest;
        }
        theirs.forEach(function (para, o) {
          para.k = own[o];
          para.mine = places.paras[para.k];
          para.map = align(para.text, para.mine);
        });
      });
    }
    if (!paras.some(function (para) { return para.mine && !para.note; })) return [];
    pair(paras.filter(function (para) { return !para.note; }), false);
    pair(paras.filter(function (para) { return para.note; }), true);
    return missing.filter(function (para) {   // a theorem's name is in its first line in Word
      return files.has(para.file) && !paras.some(function (p) { return plain(p.text).indexOf(plain(para.text)) >= 0; });
    });
  }

  // Their text against the student's. Numbers and citations, which LaTeX
  // makes, are not differences.
  function compare(paras) {
    var edits = [], last = null, pairs = [];
    paras.forEach(function (para) {
      var mine = para.mine, text = para.text, had = pairs[pairs.length - 1];
      if (mine && had && had.mine === mine) had.text += " " + OBJECT + " " + text;   // an equation splits a paragraph in Word
      else if (mine) pairs.push({ mine: mine, text: text });
      else if (last && !para.reference && /\p{L}{2,}/u.test(text)) {
        // Typed after one of the student's.
        var end = last.end, added = "\n\n" + text.trim();
        var item = { file: last.file, line: lineOf(last.chapter, end), before: snippet(last.text, last.text.length, last.text.length)[0],
                     removed: "", added: added, after: "", who: "" };
        if (para.note) { item.file = item.before = ""; item.added = text.trim(); item.why = "place"; }
        else if (/\ufffc|\[Picture: /.test(text) || (text.match(/\p{L}{2,}/gu) || []).length < 5 || boxed(last.chapter.source, end)) item.why = "markup";
        else { item.from = item.to = end; item.put = typed(added, last.chapter.source, end); }
        edits.push(item);
      }
      if (!para.note) last = mine || last;
    });
    pairs.forEach(function (pair) {
      var mine = pair.mine, text = pair.text, own = tokens(plain(mine.text)), skip = (NUMBERED.exec(text) || [""])[0].length;
      if (own[0] && plain(text.slice(0, skip)).indexOf(own[0].t) >= 0) skip = 0;
      gaps(own, tokens(plain(text.slice(skip)))).forEach(function (gap) {
        var removed = mine.text.slice(gap[0], gap[1]), added = text.slice(skip + gap[2], skip + gap[3]), words = /[\p{L}\p{N}]/u, printed = null;
        if (!words.test(removed) && (removed + added).indexOf(OBJECT) >= 0) {
          var at = mine.text.indexOf(OBJECT, gap[0]), made = at >= 0 && at < gap[1] ? mine.chapter.source.slice(mine.from[at], mine.to[at]) : "";
          if (generated(made, added)) return;
          // Typed right after one: "Table 2.1" that now reads "Table 2.1. A new sentence".
          var rest = removed.slice(1);   // the full stop and space after it, perhaps
          printed = removed.charAt(0) === OBJECT && rest.indexOf(OBJECT) < 0 && made && /^(?:[^()]{0,80}\([^()]*\)|\d+(?:\.\d+)*|[A-Z](?:\.\d+)*)(?=[\s.,;:])/.exec(added);
          if (printed && generated(made, printed[0]) && added.slice(printed[0].length, printed[0].length + rest.length) === rest) {
            removed = "";
            added = added.slice(printed[0].length + rest.length);
            gap = [gap[1], gap[1]];
          }
        }
        if (plain(removed).trim() === plain(added).trim()) return;
        var around = snippet(mine.text, gap[0], gap[1]);
        var from = printed && !removed ? mine.to[gap[0] - 1] : gap[0] < mine.from.length ? mine.from[gap[0]] : mine.to[mine.to.length - 1], to = from;
        if (gap[1] > gap[0]) {
          var piece = styled(mine.chapter.source, from, mine.to[gap[1] - 1], !added);
          from = piece[0];
          to = piece[1];
        }
        var item = { file: mine.file, line: lineOf(mine.chapter, from), before: around[0], removed: removed, added: added, after: around[1], who: "" };
        var numbered = !gap[0] && !gap[1] && /\d/.test(added);   // typed before a number LaTeX makes
        if (numbered || removed.indexOf(OBJECT) >= 0 || added.indexOf(OBJECT) >= 0 || !whole(mine.chapter.source.slice(from, to))) item.why = "markup";
        else { item.from = from; item.to = to; item.put = latex(added); }
        edits.push(item);
      });
    });
    return edits;
  }
  // Is `added` just what LaTeX or the Word copy prints for this citation or reference?
  function generated(made, added) {
    if (/^\\(?:[A-Za-z]*ref)\b/.test(made)) return /\d|\?\?|\u2026|\b[A-Z]\b/.test(added) && !/\p{L}{2,}/u.test(added);
    if (!/^\\[A-Za-z]*cite/.test(made)) return true;
    // Names, a year, and the student's own words, such as "see": nothing else.
    var rest = added.replace(/\p{Lu}[\p{L}.'\u2019-]*/gu, "").replace(/\b(?:n\.d|et al|eds?|and|of|for|the|in|de|del|della|der|den|di|du|la|le|van|von|ten|ter|pp?)\b/g, "");
    var extra = (rest.match(/\p{L}{2,}/gu) || []).filter(function (word) { return made.indexOf(word) < 0; });
    return /\d{4}|n\.d\./.test(added) && !extra.length;
  }
  // The nearest place in the source to a character of theirs.
  function near(map, at, para) {
    for (var d = 0; d <= map.length; d++) {
      if (map[at - d] >= 0) return para.from[map[at - d]];
      if (map[at + d] >= 0) return para.from[map[at + d]];
    }
    return para.from[0];
  }

  // Where two lists of tokens differ: [from, to, begin, end], places in each text.
  function gaps(x, y) {
    var same = common(x.map(function (t) { return t.t; }), y.map(function (t) { return t.t; }));
    // Words that match only here and there are chance: keep runs of three or more.
    var kept = [], run = [], out = [], p = 0, q = 0;
    function place(list, k) { return k < list.length ? list[k].at : list.length ? list[list.length - 1].end : 0; }
    same.concat([[-9, -9]]).forEach(function (pair) {
      var last = run[run.length - 1];
      if (last && (pair[0] !== last[0] + 1 || pair[1] !== last[1] + 1)) {
        if (run.length >= 3 || run[0][0] === 0 || last[0] === x.length - 1) kept = kept.concat(run);
        run = [];
      }
      run.push(pair);
    });
    kept.concat([[x.length, y.length]]).forEach(function (pair) {
      if (pair[0] > p || pair[1] > q) out.push([place(x, p), place(x, pair[0]), place(y, q), place(y, pair[1])]);
      p = pair[0] + 1;
      q = pair[1] + 1;
    });
    return out;
  }

  // An edited copy of a chapter: compared as LaTeX, line by line, then word by word.
  function fromTex(theirs, chapters) {
    var name = theirs.name.split("/").pop(), words = bag(theirs.source), best = null, edits = [];
    chapters.forEach(function (chapter) {
      var own = bag(chapter.source), shared = 0;
      words.forEach(function (word) { if (own.has(word)) shared++; });
      var score = shared / Math.max(1, words.size, own.size) + (chapter.name.split("/").pop() === name ? 0.3 : 0);
      if (!best || score > best.score) best = { chapter: chapter, score: score };
    });
    if (!best || best.score < 0.4) return { edits: [], unknown: true };
    var mine = best.chapter, source = theirs.source.replace(/\r\n?/g, "\n"), own = mine.source;
    function lines(text) { return text.match(/[^\n]*\n|[^\n]+$/g) || []; }
    function trimmed(list) { return list.map(function (line) { return line.replace(/\s+$/, ""); }); }
    var a = lines(own), b = lines(source), pairs = common(trimmed(a), trimmed(b)).concat([[a.length, b.length]]);
    var i = 0, j = 0, at = 0, other = 0;
    pairs.forEach(function (pair) {
      var old = a.slice(i, pair[0]).join(""), fresh = b.slice(j, pair[1]).join("");
      if (old !== fresh && old.trim() + fresh.trim()) hunk(old, fresh, at);
      at += old.length + (a[pair[0]] || "").length;
      i = pair[0] + 1;
      j = pair[1] + 1;
    });
    function hunk(old, fresh, start) {
      gaps(tokens(old), tokens(fresh)).forEach(function (gap) {
        var from = gap[0], to = gap[1], removed = old.slice(from, to), added = fresh.slice(gap[2], gap[3]);
        if (removed.replace(/\s+/g, " ") === added.replace(/\s+/g, " ")) return;
        var around = snippet(own, start + from, start + to);
        edits.push({ file: mine.name, line: lineOf(mine, start + from), from: start + from, to: start + to, put: added,
                     before: around[0], removed: removed, added: added, after: around[1], who: "", tex: true });
      });
    }
    return { edits: edits, file: mine.name };
  }

  // Comments on a PDF: the marked words are looked up in the chapters. Words
  // crossed out, or replaced with others, are changes when all of them are found.
  function fromPdf(notes, chapters) {
    var places = index(chapters), out = { edits: [], comments: [] };
    notes.forEach(function (note) {
      var item = { file: "", line: 0, quote: note.quote, text: note.text, who: note.who, page: note.page };
      var hit = find(places, note.context || note.quote || "");
      if (hit) {
        places.last = hit.k;
        var para = places.paras[hit.k], map = align(note.quote || note.context, para);
        item.file = para.file;
        item.line = lineOf(para.chapter, near(map, 0, para));
        if (note.cross && note.quote) {
          var edit = { a: 0, b: note.quote.length, removed: note.quote, added: note.put || "" }, at = placeEdit(edit, note.quote, map, para);
          var again = para.text.indexOf(note.quote, map[0] + 1) >= 0 || para.text.indexOf(note.quote) < map[0];   // which one is meant?
          if (!at.why && !again) {
            var end = edit.added ? 0 : /^\s/.test(para.text.slice(map[edit.b - 1] + 1)) ? 1 : 0;   // the space goes with a deleted word
            var around = snippet(para.text, map[0], map[edit.b - 1] + 1);
            out.edits.push({ file: item.file, line: item.line, page: note.page, who: note.who, before: around[0], removed: note.quote, added: edit.added,
                             after: around[1], from: at.from, to: end ? para.to[map[edit.b - 1] + 1] : at.to, put: latex(edit.added) });
            return;
          }
        }
      }
      out.comments.push(item);
    });
    return out;
  }

  // The source with these edits made, last first so the earlier places hold.
  function apply(chapter, edits) {
    var source = chapter.source, limit = source.length + 1;
    edits.filter(function (e) { return e.file === chapter.name && !e.why; })
      .sort(function (x, y) { return y.from - x.from || y.to - x.to; }).forEach(function (e) {
        if (e.to > limit) return;   // overlaps one already made
        source = source.slice(0, e.from) + e.put + source.slice(e.to);
        limit = e.from;
      });
    return source;
  }

  // The chapters of a thesis folder or a project ZIP: every .tex file with words
  // in it, in the order main.tex reads them. files: [{path, text}].
  function chapters(files) {
    var tex = files.filter(function (f) { return /\.tex$/i.test(f.path) && !/(^|\/)(?:build|dist|old|_[^/]*)\//.test(f.path); });
    var main = tex.filter(function (f) { return /\\begin\{document\}/.test(f.text); })
      .sort(function (a, b) { return a.path.split("/").length - b.path.split("/").length || /main\.tex$/.test(b.path) - /main\.tex$/.test(a.path); })[0];
    var base = main ? main.path.replace(/[^/]*$/, "") : "", order = [];
    if (main) main.text.replace(/^[^%\n]*?\\(?:input|include|subfile)\{([^}]+)\}/gm, function (_, name) {
      order.push(base + name.replace(/^\.\//, "").replace(/(\.tex)?$/, ".tex"));
    });
    function rank(f) { var k = order.indexOf(f.path); return k < 0 ? order.length : k; }
    return tex.sort(function (a, b) { return rank(a) - rank(b) || (a.path < b.path ? -1 : 1); })
      .map(function (f) { return readTex(f.path, f.text.replace(/\r\n?/g, "\n")); })
      .filter(function (chapter) { return chapter.paras.length; });
  }

  root.FeedbackCore = { readTex: readTex, chapters: chapters, unzip: unzip, wordParts: wordParts, readWord: readWord,
                        fromWord: fromWord, fromTex: fromTex, fromPdf: fromPdf, apply: apply, latex: latex, OBJECT: OBJECT };
})(typeof window !== "undefined" ? window : this);
