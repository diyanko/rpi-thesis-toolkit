// "Make a copy to share" (docs/share-drafts.md): a Word copy of the thesis or
// of one chapter for people who comment in Word, with track changes already on.
// Pandoc does the conversion in the browser (worker.js); this file does what
// Pandoc cannot know: it joins the thesis's files, works out the chapter,
// figure, table and equation numbers, and swaps PDF figures for pictures.
//
//   prepare(files, only) -> {tex, bib, images, title}
//       files: [{path, text}] for .tex and .bib, [{path}] for the rest; only:
//       the path of one chapter, or "" for all. images: [{path, name}], the
//       pictures the text uses and the names it uses for them.
//   finish(docx bytes) -> the same file with track changes on and plain,
//       double-spaced type.
//
// It is a copy for reading and commenting. The thesis stays in the .tex files.
(function (root) {
  "use strict";
  var IMAGE = /\.(?:pdf|png|jpe?g|gif|svg|eps)$/i;
  var FLOAT = { figure: "Figure", table: "Table", longtable: "Table", algorithm: "Algorithm", sidewaysfigure: "Figure", sidewaystable: "Table" };
  var LEVEL = { chapter: 0, section: 1, subsection: 2, subsubsection: 3 };

  function uncomment(text) {   // % comments, with the line break they swallow; \% stays
    return text.replace(/(\\verb\*?([^A-Za-z\s*]).*?\2|\\begin\{(verbatim|lstlisting|minted)\}[\s\S]*?\\end\{\3\})|(^|[^\\])((?:\\\\)*)(?:%[^\n]*(?:\n[ \t]*|$))+/g,
      function (all, code, a, b, before, slashes) { return code || before + slashes; });
  }
  function closing(text, open) {   // the place after the } that closes text[open]
    for (var i = open, depth = 0; i < text.length; i++) {
      var c = text.charAt(i);
      if (c === "\\") i++;
      else if (c === "{") depth++;
      else if (c === "}" && --depth === 0) return i + 1;
    }
    return text.length;
  }
  function letter(n) { return String.fromCharCode(64 + n); }

  function prepare(files, only) {
    var byPath = {}, bib = [], images = [];
    files.forEach(function (f) { byPath[f.path] = f; if (/\.bib$/i.test(f.path)) bib.push(f); });
    var main = files.filter(function (f) { return /\.tex$/i.test(f.path) && /\\begin\{document\}/.test(f.text); })
      .sort(function (a, b) { return a.path.split("/").length - b.path.split("/").length; })[0];
    var base = main ? main.path.replace(/[^/]*$/, "") : "";
    function get(name) {
      name = base + name.trim().replace(/^\.\//, "");
      return byPath[name + ".tex"] || byPath[name] || null;
    }
    // One text, with \u0001path\u0002 where each file starts and \u0003 where it ends.
    function join(file, depth) {
      return "\u0001" + file.path + "\u0002" + uncomment(file.text).replace(/\\(?:input|include|subfile)\s*\{([^}]*)\}/g, function (all, name) {
        var next = depth < 5 && get(name);
        return next && next.text !== undefined ? join(next, depth + 1) : "";
      }) + "\u0003";
    }
    var whole = main ? join(main, 0) : files.filter(function (f) { return /\.tex$/i.test(f.path); }).map(function (f) { return join(f, 0); }).join("\n\n");
    var begin = whole.indexOf("\\begin{document}"), end = whole.indexOf("\\end{document}");
    var preamble = begin < 0 ? "" : whole.slice(0, begin), body = whole.slice(begin < 0 ? 0 : begin + 16, end < 0 ? whole.length : end);
    var title = /\btitle\s*=\s*\{/.exec(preamble) || /\\title\s*\{/.exec(preamble);
    title = title ? preamble.slice(title.index + title[0].length, closing(preamble, title.index + title[0].length - 1) - 1) : "";
    // \newtheorem{name}[counted with]{Title}[within], from the preamble.
    var theorems = {}, theorem = /\\newtheorem(\*?)\s*\{([^}]*)\}\s*(?:\[([^\]]*)\])?\s*\{([^}]*)\}\s*(?:\[([^\]]*)\])?/g, t;
    while ((t = theorem.exec(preamble))) theorems[t[2]] = { title: t[4], star: t[1], shares: t[3], within: t[5], count: 0, inside: "" };
    // The class's own settings mean nothing to Pandoc; the student's \newcommand lines do.
    preamble = preamble.replace(/[\u0001\u0002\u0003]/g, " ").split("\n").filter(function (line) {
      return /^\s*\\(?:(?:re|provide)?newcommand|DeclareMathOperator|def|let|NewDocumentCommand)\b/.test(line);
    }).join("\n");

    // Numbers, in reading order.
    var labels = {}, count = [0, 0, 0, 0], appendix = false, floats = {}, equation = 0, here = "", stack = [];
    function chapter() { return appendix ? letter(count[0]) : String(count[0]); }
    function within(n) { return (count[0] ? chapter() + "." : "") + n; }
    var out = "", at = 0, next = /\\(?:(chapter|section|subsection|subsubsection|frontchapter)(\*?)\s*(?:\[[^\]]*\])?\s*\{|appendix\b|(begin|end)\s*\{([A-Za-z]+)(\*?)\}|caption\s*(?:\[[^\]]*\])?\s*\{|label\s*\{([^}]*)\}|chapterattribution\s*\{)/g, m;
    function copy(to) { out += body.slice(at, to); at = to; }
    while ((m = next.exec(body))) {
      if (m.index < at) continue;
      copy(m.index);
      var env = stack[stack.length - 1];
      if (m[1] === "frontchapter") { out += "\\chapter{"; at = next.lastIndex; }
      else if (m[1]) {
        var level = LEVEL[m[1]], number = "";
        if (!m[2]) {
          count[level]++;
          for (var k = level + 1; k < 4; k++) count[k] = 0;
          if (!level) { floats = {}; equation = 0; }
          here = [chapter()].concat(count.slice(1, level + 1)).join(".");
          number = !level && appendix ? "Appendix " + here + ". " : level ? here + " " : here + ". ";
        }
        out += "\\" + m[1] + "{" + number;
        at = next.lastIndex;
      }
      else if (/^\\appendix/.test(m[0])) { appendix = true; count = [0, 0, 0, 0]; at = next.lastIndex; }
      else if (m[3] === "begin") {
        var name = m[4], close = "\\end{" + name + m[5] + "}";
        if (/^(?:equation|align|gather|multline|eqnarray|displaymath)$/.test(name)) {
          var stop = body.indexOf(close, m.index);
          stop = stop < 0 ? body.length : stop;
          out += math(name, m[5], body.slice(next.lastIndex, stop));
          at = Math.min(body.length, stop + close.length);
          next.lastIndex = at;
          continue;
        }
        stack.push({ name: name, before: here });
        if (theorems[name] || name === "proof") {   // its heading as words, so a reference to it says the same number
          at = next.lastIndex;
          var note = /^\s*\[([^\]]*)\]/.exec(body.slice(at)), named = theorems[name];
          if (note) next.lastIndex = at += note[0].length;
          if (named && !named.star) here = numbered(named);
          out += "\n\n\\textbf{" + (named ? named.title + (named.star ? "" : " " + here) + (note ? " (" + note[1] + ")" : "") : note ? note[1] : "Proof") + ".} ";
          continue;
        }
        copy(next.lastIndex);
        if (/^(?:tabular[xy]?|longtable|tabulary)$/.test(name)) columns(/^tabular[xy]$|tabulary/.test(name) || m[5]);
      }
      else if (m[3] === "end") {
        if (env && env.name === m[4]) { here = env.before; stack.pop(); }
        if (theorems[m[4]] || m[4] === "proof") { out += "\n\n"; at = next.lastIndex; }
        copy(next.lastIndex);
      }
      else if (/^\\caption/.test(m[0])) {
        var kind = "Figure";
        for (k = stack.length - 1; k >= 0; k--) if (FLOAT[stack[k].name]) { kind = FLOAT[stack[k].name]; break; }
        floats[kind] = (floats[kind] || 0) + 1;
        here = within(floats[kind]);
        out += "\\caption{" + kind + " " + here + ". ";
        at = next.lastIndex;
      }
      else if (m[6] !== undefined) { labels[m[6]] = here; at = next.lastIndex; }
      else { out += "{"; at = next.lastIndex; }   // \chapterattribution: its text, as a paragraph
    }
    copy(body.length);

    // Pandoc reads l, c, r and p{...}; the columns packages add (S, X, m{...}, >{...}) become those.
    function columns(wide) {
      function group() { var to = closing(body, at + /^\s*/.exec(body.slice(at))[0].length), inside = body.slice(at, to); at = to; return inside; }
      if (wide) group();
      var place = /^\s*(?:\[[^\]]*\])?/.exec(body.slice(at))[0], spec;
      at += place.length;
      spec = group().trim().slice(1, -1).replace(/\[[^\]]*\]/g, "").replace(/\*\{(\d+)\}\{((?:[^{}]|\{[^{}]*\})*)\}/g, function (_, n, what) { return what.repeat(Math.min(+n, 50)); });
      for (var old = ""; old !== spec;) { old = spec; spec = spec.replace(/[@!><]?\{[^{}]*\}/g, ""); }
      out += "{" + spec.replace(/[^A-Za-z]/g, "").replace(/[^lcr]/g, "l") + "}";
      next.lastIndex = Math.max(next.lastIndex, at);
    }
    function numbered(named) {
      var counter = theorems[named.shares] || named, level = LEVEL[counter.within];
      var inside = level === undefined ? "" : [chapter()].concat(count.slice(1, level + 1)).join(".");
      if (counter.inside !== inside) { counter.inside = inside; counter.count = 0; }
      return (inside ? inside + "." : "") + (++counter.count);
    }

    // Displayed equations: rows Word can show and edit, each with its number.
    function math(name, star, text) {
      var rows = name === "align" || name === "gather" || name === "eqnarray" ? split(text) : [text];
      rows = rows.map(function (row) {
        var plain = row.replace(/\\label\s*\{([^}]*)\}/g, "").replace(/\\(?:notag|nonumber)\b/g, "").replace(/\\tag\*?\s*\{[^}]*\}/g, "");
        if (!plain.trim()) return "";
        var number = "";
        if (!star && name !== "displaymath" && !/\\(?:notag|nonumber)\b/.test(row)) number = within(++equation);
        row.replace(/\\label\s*\{([^}]*)\}/g, function (_, label) { labels[label] = number; });
        return plain.replace(/\\begin\{split\}/g, "\\begin{aligned}").replace(/\\end\{split\}/g, "\\end{aligned}")
          .replace(/\\intertext\s*\{[^}]*\}/g, "").trim() + (number ? " \\qquad (" + number + ")" : "");
      }).filter(Boolean);
      if (name === "multline") rows = [rows[0].replace(/\\\\/g, "\\\\ ")];
      if (rows.length === 1 && !/(^|[^\\])&|\\\\/.test(rows[0].replace(/\\begin\{(\w+)\}[\s\S]*?\\end\{\1\}/g, ""))) return "\\[" + rows[0] + "\\]";
      return "\\[\\begin{aligned}" + rows.join(" \\\\ ") + "\\end{aligned}\\]";
    }
    function split(text) {   // at the \\ that end rows, not those inside a matrix
      var rows = [""], depth = 0;
      text.split(/(\\begin\{[^}]*\}|\\end\{[^}]*\}|\\\\(?:\[[^\]]*\])?)/).forEach(function (piece) {
        if (/^\\begin/.test(piece)) depth++;
        if (/^\\end/.test(piece)) depth--;
        if (!depth && /^\\\\/.test(piece)) rows.push(""); else rows[rows.length - 1] += piece;
      });
      return rows;
    }

    if (only) {
      var from = out.indexOf("\u0001" + only + "\u0002");
      if (from >= 0) out = out.slice(from, out.indexOf("\u0003", from));
    }
    out = out.replace(/\u0001[^\u0002]*\u0002|\u0003/g, "")
      .replace(/\\(?:thesissetup|committeemember)\b/g, "")
      .replace(/\\(?:centering|raggedright|raggedleft)\b/g, " ")   // Pandoc takes what follows as its argument
      .replace(/\\(?:fbox|frame|framebox|centerline|makebox)\s*(?:\[[^\]]*\]\s*)*\{/g, "{")   // Pandoc drops these with their text
      .replace(/\\(begin|end)\{tabular[xy*]\*?\}|\\(begin|end)\{tabulary\}/g, function (_, a, b) { return "\\" + (a || b) + "{tabular}"; })
      .replace(/\\eqref\s*\{([^}]*)\}/g, function (_, l) { return "(" + (labels[l] || "??") + ")"; })
      .replace(/\\(?:ref|cref|Cref|autoref|vref)\*?\s*\{([^}]*)\}/g, function (_, l) {
        return l.split(",").map(function (x) { return labels[x.trim()] || "??"; }).join(", ");
      })
      .replace(/\\pageref\s*\{[^}]*\}/g, "\u2026")   // a copy has no such pages
      .replace(/\\(?:full|foot)?cite(?:title|author|year)?\b/g, "\\autocite")
      .replace(/\\(?:maketitle|thesisfrontmatter|thesismainmatter|tableofcontents|listoffigures|listoftables|thesisreferences|printbibliography)\b(?:\[[^\]]*\])?/g, "")
      .replace(/\\includegraphics(\s*\[[^\]]*\])?\s*\{([^}]*)\}/g, function (_, options, name) {
        var file = picture(name.trim());
        if (!file) return "{}[Picture: " + name.replace(/[\\_#%&$]/g, " ") + "]";
        var had = images.filter(function (i) { return i.path === file.path; })[0];
        if (!had) images.push(had = { path: file.path, name: "picture-" + (images.length + 1) + (/\.(png|jpe?g|gif)$/i.exec(file.path) || [".png"])[0].toLowerCase() });
        return "\\includegraphics" + (options || "") + "{" + had.name + "}";
      });
    function picture(name) {
      var wanted = (base + name.replace(/^\.\//, "")).toLowerCase(), end = "/" + name.replace(/^\.\//, "").toLowerCase();
      var list = files.filter(function (f) { return IMAGE.test(f.path); }).filter(function (f) {
        var path = f.path.toLowerCase(), bare = path.replace(IMAGE, "");
        return path === wanted || bare === wanted || ("/" + path).endsWith(end) || ("/" + bare).endsWith(end);
      });
      return list.filter(function (f) { return !/\.eps$/i.test(f.path); })[0] || null;
    }
    var cites = /\\(?:[A-Za-z]*cite[A-Za-z]*)\s*(?:\[[^\]]*\]\s*)*\{/.test(out);
    return { tex: preamble + "\n\\begin{document}\n" + out + (cites && bib.length ? "\n\n\\chapter*{References}\n" : "") + "\n\\end{document}\n",
             bib: cites ? bib.map(function (f) { return f.text; }).join("\n\n") : "", images: images, title: title.replace(/\s+/g, " ").trim() };
  }

  // ---------- The .docx, after Pandoc ----------------------------------------
  function crc(bytes) {
    var c, n, table = crc.table || (crc.table = Array.from({ length: 256 }, function (_, k) {
      for (c = k, n = 0; n < 8; n++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
      return c >>> 0;
    }));
    for (c = 0xffffffff, n = 0; n < bytes.length; n++) c = table[(c ^ bytes[n]) & 255] ^ (c >>> 8);
    return (c ^ 0xffffffff) >>> 0;
  }
  function zip(files) {   // [{name, data}] -> bytes, packed when the browser can
    var parts = [], list = [], at = 0;
    return Promise.all(files.map(function (f) {
      return new Response(new Blob([f.data]).stream().pipeThrough(new CompressionStream("deflate-raw"))).arrayBuffer();
    })).then(function (packed) {
      files.forEach(function (f, k) {
        var name = new TextEncoder().encode(f.name), data = new Uint8Array(packed[k]), sum = crc(f.data);
        function header(size, signature) {
          var view = new DataView(new ArrayBuffer(size)), o = size === 46 ? 2 : 0;
          view.setUint32(0, signature, true);
          if (o) view.setUint16(4, 20, true);
          [20, 0x0800, 8, 0, 0x21].forEach(function (v, n) { view.setUint16(4 + o + 2 * n, v, true); });
          [sum, data.length, f.data.length].forEach(function (v, n) { view.setUint32(14 + o + 4 * n, v, true); });
          view.setUint16(26 + o, name.length, true);
          if (o) view.setUint32(42, at, true);
          return new Uint8Array(view.buffer);
        }
        list.push(header(46, 0x02014b50), name);
        var local = header(30, 0x04034b50);
        parts.push(local, name, data);
        at += local.length + name.length + data.length;
      });
      var size = list.reduce(function (n, p) { return n + p.length; }, 0), tail = new DataView(new ArrayBuffer(22));
      tail.setUint32(0, 0x06054b50, true);
      tail.setUint16(8, files.length, true);
      tail.setUint16(10, files.length, true);
      tail.setUint32(12, size, true);
      tail.setUint32(16, at, true);
      return new Blob(parts.concat(list, [new Uint8Array(tail.buffer)])).arrayBuffer();
    }).then(function (buffer) { return new Uint8Array(buffer); });
  }
  function finish(bytes) {
    var files = root.FeedbackCore.unzip(bytes), names = Object.keys(files);
    return Promise.all(names.map(function (name) { return files[name](); })).then(function (data) {
      return zip(names.map(function (name, k) {
        var text;
        if (name === "word/settings.xml") {
          text = new TextDecoder().decode(data[k]);
          if (!/<w:trackRevisions/.test(text)) {   // its place in the schema: right after these, before the rest
            text = text.replace(/(<w:settings[^>]*>(?:\s*<w:(?:writeProtection|view|zoom|removePersonalInformation|removeDateAndTime|doNotDisplayPageBoundaries|displayBackgroundShape|printPostScriptOverText|printFractionalCharacterWidth|printFormsData|embedTrueTypeFonts|embedSystemFonts|saveSubsetFonts|saveFormsData|mirrorMargins|alignBordersAndEdges|bordersDoNotSurroundHeader|bordersDoNotSurroundFooter|gutterAtTop|hideSpellingErrors|hideGrammaticalErrors|activeWritingStyle|proofState|formsDesign|attachedTemplate|linkStyles|stylePaneFormatFilter|stylePaneSortMethod|documentType|mailMerge|revisionView)\b[^>]*\/>)*)/, "$1<w:trackRevisions/>");
          }
        } else if (name === "word/styles.xml") {
          text = new TextDecoder().decode(data[k])
            .replace(/<w:rFonts [^>]*\/>/g, "<w:rFonts w:ascii=\"Times New Roman\" w:hAnsi=\"Times New Roman\" w:eastAsia=\"Times New Roman\" w:cs=\"Times New Roman\"/>")
            .replace(/<w:color w:val="[0-9A-Fa-f]{6}"[^>]*\/>/g, "<w:color w:val=\"000000\"/>")
            .replace(/(<w:style [^>]*w:styleId="BodyText"[\s\S]*?<w:pPr>)([\s\S]*?)(<\/w:pPr>)/, function (_, open, inside, close) {
              return open + inside.replace(/<w:spacing[^>]*\/>/, "") + "<w:spacing w:before=\"0\" w:after=\"160\" w:line=\"400\" w:lineRule=\"auto\"/>" + close;
            });
        }
        return { name: name, data: text === undefined ? data[k] : new TextEncoder().encode(text) };
      }));
    });
  }

  root.FeedbackCopy = { prepare: prepare, finish: finish, zip: zip };
})(typeof window !== "undefined" ? window : this);
