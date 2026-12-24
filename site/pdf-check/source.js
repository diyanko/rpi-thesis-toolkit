// "Check your thesis": everything but the PDF, as points for ui.js. No page
// code, so scripts/tests/test_source_check.py can run it, and compare the .tex
// checks with scripts/build.py, which gives the same hints in a terminal.
//
//   checkTex(files)          the .tex files. files: [{name, text}], names as
//       paths in the chosen folder. Only main.tex and what it \input or
//       \include is read, so an unused draft gives no advice; without a
//       main.tex, every file.
//   checkLog(found, name, all)  what site/explain/core.js found in a log or a
//       pasted message. all: the rest of the log too, not only the first error.
//   checkBib(files, style)   the .bib files (../bibcheck/core.js), with the
//       style in metadata.tex or preamble.tex, or else the one asked for.
//   checkPasted(text, style) a reference list copied from a PDF (../bibcheck/list.js).
//
// A point's paste list is [{lead, text}]: what to do with the text, such as
// "In chapters/one.tex, replace line 12 with:". Its files are {name, text} to
// save: the .bib files with every safe fix made.

import {RULES, applyFixes, checkReferences, groupFindings, joinSources, sourceLine, splitSources} from "../bibcheck/core.js";
import {checkList, splitList} from "../bibcheck/list.js";

const VERBATIM = "verbatim\\*?|Verbatim\\*?|lstlisting|minted|comment|filecontents\\*?|alltt|tcblisting|BVerbatim|LVerbatim|VerbatimOut";
const blank = text => text.replace(/[^\n]/g, " ");

// As clean_tex() in build.py: what TeX does not run is blanked, line breaks kept.
export function cleanTex(text) {
  return text.split("\n").map(line => line
    .replace(/\\(?:verb\*?|lstinline)\s*([^a-zA-Z\s*])(.*?)\1/g, blank)
    .replace(/^((?:\\.|[^\\%])*)%.*/, "$1")).join("\n")
    .replace(new RegExp("\\\\begin\\{(" + VERBATIM + ")\\}[\\s\\S]*?\\\\end\\{\\1\\}", "g"), blank)
    .replace(/\\iffalse\b[\s\S]*?\\fi\b/g, blank);
}
const lineAt = (text, offset) => text.slice(0, offset).split("\n").length;

// A % right after a digit (40%) hides the rest of the line.
export function percentLines(raw) {
  return raw.split("\n").flatMap((line, k) => {
    const hidden = /^(?:[^%\\]|\\.)*?\d%[ \t]*(\S.*)/.exec(line);
    return hidden ? [{line: k + 1, hidden: hidden[1], text: line.replace(/^((?:[^%\\]|\\.)*?\d)%/, "$1\\%")}] : [];
  });
}
// A typed " that opens a quotation prints a closing mark.
export function quoteLines(clean, raw = clean) {
  const written = raw.split("\n");
  return clean.split("\n").flatMap((line, k) => {
    if (!/(?:^|[\s(\[~])"[^\s"]/.test(line)) return [];
    // A line to paste only when every quotation on it opens and closes there.
    const pairs = written[k].replace(/"([^\s"](?:[^"]*[^\s"])?)"/g, "``$1''");
    return [{line: k + 1, text: pairs.includes('"') ? "" : pairs}];
  });
}
// \caption[short]{long}: the list then differs from the caption.
export function shortCaptionLines(clean, raw = clean) {
  const written = raw.split("\n");
  return clean.split("\n").flatMap((line, k) => /\\caption\s*\[/.test(line)
    ? [{line: k + 1, text: /\\caption\s*\[[^\[\]{}]*\]\s*\{/.test(written[k]) ? written[k].replace(/(\\caption)\s*\[[^\[\]{}]*\]\s*\{/, "$1{") : ""}] : []);
}
// Tables whose text may print under 10 pt.
export function shrunkTableLines(clean) {
  return [...clean.matchAll(/\\begin\{(table\*?|sidewaystable\*?)\}([\s\S]*?)\\end\{\1\}/g)].flatMap(found => {
    const body = found[2];
    if (!/\\begin\{(?:tabular|tabularx|tabular\*|array|longtable)(?![\w])/.test(body)) return [];
    const shrink = /\\(resizebox|scalebox|adjustbox)\b|\\begin\{(adjustbox)\}/.exec(body);
    const small = /\\(tiny|scriptsize)\b/.exec(body);
    return shrink || small ? [{line: lineAt(clean, found.index), what: "\\" + (shrink ? shrink[1] || shrink[2] : small[1])}] : [];
  });
}
// Unnumbered displays outside a proof, theorem, lemma, or algorithm.
const THEOREM = /(?:proof|algorithm|algorithmic|theorem|lemma|corollary|proposition|definition|claim|conjecture|remark|example|assumption|hypothesis|fact|observation|property|axiom)\*?$/;
export const theoremNames = clean =>
  [...clean.matchAll(/\\(?:newtheorem|declaretheorem)\*?\s*(?:\[[^\]]*\])?\s*\{([^{}]+)\}/g)].map(found => found[1]);
export function unnumberedLines(clean, theorems = []) {
  const allowed = new Set([...theorems, ...theoremNames(clean)]);
  const events = [...clean.matchAll(/\\(begin|end)\{([^{}]+)\}/g)];
  const lines = [];
  let depth = 0, place = 0, dollars = 0;
  for (const found of clean.matchAll(/\\\[|\$\$|\\begin\{(?:equation|align|gather|multline|flalign|alignat)\*\}|\\begin\{displaymath\}/g)) {
    if (found[0] === "$$" && ++dollars % 2 === 0) continue;
    for (; place < events.length && events[place].index < found.index; place++) {
      const [, step, name] = events[place];
      if (THEOREM.test(name) || allowed.has(name)) depth = Math.max(0, depth + (step === "begin" ? 1 : -1));
    }
    if (!depth) lines.push({line: lineAt(clean, found.index), what: found[0]});
  }
  return lines;
}

// main.tex and the files it reads, in a chosen folder.
function used(files) {
  const main = files.filter(f => /(^|\/)main\.tex$/i.test(f.name)).sort((a, b) => a.name.length - b.name.length)[0];
  if (!main) return files;
  const root = main.name.replace(/[^/]*$/, ""), byName = new Map(files.map(f => [f.name, f])), out = new Set(), next = [main];
  while (next.length) {
    const file = next.pop();
    if (!file || out.has(file)) continue;
    out.add(file);
    for (const [, target] of file.clean.matchAll(/\\(?:input|include)\s*\{([^}]+)\}/g)) {
      const path = root + target.trim().replace(/^\.\//, "");
      next.push(byName.get(path) || byName.get(path + ".tex"));
    }
  }
  // Files chosen one by one have no folders in their names, so none is found: read them all.
  return out.size > 1 ? files.filter(f => out.has(f)) : files;
}

const KINDS = [
  {id: "tex-percent", one: "Text is hidden after a % sign", rules: [], find: f => percentLines(f.text), where: hit => "leaves out \u201c" + hit.hidden.slice(0, 40) + "\u201d",
   summary: "A % right after a number, as in 40%, starts a comment, so the PDF leaves out the rest of that line. Write \\% for a percent sign."},
  {id: "tex-caption", one: "The list of tables or figures won\u2019t match a caption", rules: ["lists"], find: f => shortCaptionLines(f.clean, f.text),
   summary: "\\caption[...] puts a different, short caption in the list. The list must match the caption word for word, so delete [...]."},
  {id: "tex-equation", one: "An equation has no number", rules: ["equations", "unnumbered-displays"], find: (f, names) => unnumberedLines(f.clean, names), where: hit => hit.what,
   summary: "Every equation set on its own line gets a number, except inside a proof, theorem, lemma, or algorithm. Use the equation environment, with split inside for several lines."},
  {id: "tex-table", one: "A table is shrunk to fit", rules: ["font"], find: f => shrunkTableLines(f.clean), where: hit => "shrunk with " + hit.what,
   summary: "Its text may print smaller than 10 pt. Keep the text size: wrap text in p{...} columns, shorten the headings, split the table, or turn the page with sidewaystable."},
  {id: "tex-quotes", one: "A quotation opens with the wrong mark", rules: [], find: f => quoteLines(f.clean, f.text),
   summary: "A typed \" prints a closing mark at the start of a quotation too. Write ``like this'': two backticks, then two apostrophes."},
];

export function checkTex(sources) {
  const files = used(sources.map(f => ({name: f.name, text: f.text.replace(/\r\n?/g, "\n")})).map(f => ({...f, clean: cleanTex(f.text)})));
  const names = files.flatMap(f => theoremNames(f.clean));
  return KINDS.flatMap(kind => {
    const hits = files.flatMap(f => kind.find(f, names).map(hit => ({...hit, file: f.name})));
    if (!hits.length) return [];
    return [{id: kind.id, state: "check", title: kind.one + (hits.length > 1 ? " (" + hits.length + " places)" : ""), summary: kind.summary,
             pages: hits.map(hit => hit.file + ", line " + hit.line + (kind.where ? ": " + kind.where(hit) : "")),
             paste: hits.filter(hit => hit.text).map(hit => ({lead: "In " + hit.file + ", replace line " + hit.line + " with:", text: hit.text.trim()})),
             shows: [], rules: kind.rules, from: "your .tex files"}];
  });
}

const plural = (n, one, many) => n + " " + (n === 1 ? one : many);
const capital = text => text.replace(/^./, first => first.toUpperCase());
const point = (id, state, title, summary, more) => ({id, state, title, summary, pages: [], shows: [], rules: [], paste: [], ...more});

// ---------- A log, or a pasted message -------------------------------------
const place = at => [at.file, at.line && (/\D/.test(at.line) ? "lines " : "line ") + at.line].filter(Boolean).join(", ");
const guideOf = problem => problem && {href: problem.guide[0] + ".html#" + problem.guide[1], text: "More in the guide"};
// What the page can say in its own words, then where that differs by editor.
const advice = problem => [problem.means, problem.fix, problem.editor && "On your computer: " + problem.editor,
                           problem.overleaf && "On Overleaf: " + problem.overleaf].filter(Boolean).join(" ");

export function checkLog({error, problem, fix, notes = []}, name, all) {
  const out = [], from = {from: name, guide: guideOf(problem)};
  if (error) {
    // The l. line ends where TeX stopped: its last command is the unknown one.
    const stop = problem && problem.id === "undefined-command" && error.read.match(/\\[A-Za-z@]+\*?/g);
    out.push(point("log", "check", "LaTeX stopped at an error",
      (problem ? advice(problem) : "Fix this one first, then compile again: the errors after it are often side effects.") +
      (stop ? " Here that is probably " + stop[stop.length - 1] + "." : "") + (all ? "" : " Until then the PDF may be missing or out of date."), {...from,
      guide: from.guide || {href: "help.html#read-an-error-message", text: "Read an error message"},
      pages: [(place(error) ? place(error) + ": " : "") + error.message],
      code: all && error.block.includes("\n") ? error.block : "",
      paste: fix ? [{text: fix.text, lead: "In " + fix.file + ", " + (fix.kind === "add" ? "add:" : fix.kind === "uncomment" ? "remove the % in front of:"
        : fix.line ? "replace line " + fix.line + " with:" : "change the line that sets this to:")}] : []}));
  } else if (all && problem) out.push(point("log", "check", "A message with a known fix", advice(problem), from));
  if (!all) return out;
  // With an error, the rest is often its side effects: folded, for later.
  for (const note of notes) {
    out.push(point("log-" + note.kind, error || !note.problem || note.kind === "underfull" ? "info" : "check", capital(note.title), note.what, {
      from: name, guide: guideOf(note.problem),
      pages: note.items.map(item => [note.kind === "error" || /full$/.test(note.kind) ? place(item) : item.text,
                                     note.kind === "error" || /full$/.test(note.kind) ? item.text : place(item)].filter(Boolean).join(": "))
        .concat(note.count > note.items.length ? ["and " + (note.count - note.items.length) + " more"] : [])}));
  }
  return out;
}

// ---------- References -----------------------------------------------------
// Which problems are points to look at; the rest is folded style advice.
const severe = f => ["break", "wrong"].includes(f.severity);
const from = f => ({guide: {href: f.href, text: capital(f.guide.replace(/^Checklist: /, ""))}, from: "the reference checks"});
const IEEE = version => "The IEEE points follow the IEEE Reference Guide (" + version + "). ";

// The safe fixes, made. Two in one field wait for the next pass.
function fixed(input) {
  const changes = [];
  let bib = input.bib;
  for (let pass = 0; pass < 5; pass++) {
    const found = checkReferences({...input, bib}).findings.filter(f => f.edit);
    const made = applyFixes(bib, found.map(f => f.edit));
    if (!made.applied) break;
    bib = made.text;
    for (const edit of made.done) {
      const {key} = found.find(f => f.edit === edit);
      changes.push(key + ": " + edit.before + (edit.after === "(removed)" ? " is removed" : " becomes " + edit.after));
    }
  }
  return {bib, changes};
}

export function checkBib(files, style = "ieee") {
  const base = f => f.name.split("/").pop().toLowerCase();
  const bibs = files.filter(f => /\.bib$/.test(base(f))), one = name => files.find(f => base(f) === name);
  const input = {bib: joinSources(bibs), preamble: one("preamble.tex")?.text || "", metadata: one("metadata.tex")?.text || "",
                 tex: files.filter(f => !bibs.includes(f) && f !== one("metadata.tex") && f !== one("preamble.tex"))};
  let report = checkReferences(input);
  const asked = report.styleSource === "default";   // no file says which style: the page asks
  if (asked && style === "ieee") {
    input.metadata = "citation-style = ieee";
    report = checkReferences(input);
  }
  if (!report.entries && report.findings.every(f => f.id === "empty")) return {asked, points: [point("references", "unknown", "References",
    "No entries were found: each starts with @, such as @book{key, ...}.", {guide: {href: "citations.html#if-you-cant-use-zotero-paste-an-entry-by-hand", text: "How an entry looks"}, from: "the reference checks"})]};
  const at = f => {
    const where = f.file ? {name: f.file, line: f.line} : sourceLine(input.bib, f.line);
    return f.key + ": " + (where.name || bibs[0].name) + ", line " + where.line;
  };
  const {bib, changes} = fixed(input), points = [];
  if (changes.length) {
    const texts = joinSources(bibs) === bibs[0].text ? [{name: bibs[0].name, text: bib}] : splitSources(bib).filter(part => part.name);
    points.push(point("ref-fixes", "check", plural(changes.length, "reference fix is", "reference fixes are") + " ready to use",
      "Use the corrected file in place of yours. It has only the changes listed here; keys and authors stay as they are. If Zotero makes this file, correct the records there too, or the next export undoes them.",
      {pages: changes, files: texts.filter(part => part.text !== bibs.find(b => b.name === part.name).text.replace(/\r\n?/g, "\n").replace(/\n*$/, "\n")),
       guide: {href: "check-your-thesis.html#safe-fixes", text: "What can be fixed"}, from: "the reference checks"}));
  }
  for (const group of groupFindings(report.findings.filter(f => !f.edit))) {
    const f = group[0], many = group.length > 1;
    points.push(point("ref-" + f.id + "-" + f.field, severe(f) ? "check" : "advice",
      // In words, not field names: "Web sources need an access date (3 entries)".
      from(f).guide.text + (/^Checklist: /.test(f.guide) && !["key", "citation"].includes(f.field) ? ": " + f.field.replaceAll("|", " or ") : "") + (many ? " (" + plural(group.length, ...(f.field === "citation" ? ["citation", "citations"] : ["entry", "entries"])) + ")" : " (" + f.key + ")"),
      RULES.severities[f.severity] + ". " + f.fix, {...from(f), pages: group.map(g => g.line ? at(g) : g.key)}));
  }
  if (!points.length) points.push(point("references", "ok", "References", "The reference checks found no problems. Still compare the reference list in the PDF with your style guide."));
  const c = report.consistency;
  points.push(point("references-about", "info", "References checked", plural(report.entries, "entry", "entries") + " in " + bibs.map(f => f.name).join(", ") + ", " + report.style + " style. " +
    (report.ieee ? IEEE(report.ieee.version) : "") + report.coverage, {pages: [
      c.capsTitles && plural(c.capsTitles, "title is", "titles are") + " in all capitals",
      c.lowercaseJournals && plural(c.lowercaseJournals, "journal name is", "journal names are") + " all lowercase",
      c.abbreviatedJournals && c.fullJournals && "journal names mix abbreviated (" + c.abbreviatedJournals + ") and full (" + c.fullJournals + ") forms",
      c.articles && c.articlesWithDoi + " of " + plural(c.articles, "article has", "articles have") + " a DOI"].filter(Boolean)}));
  return {asked, points};
}

// Is this a reference list? Numbered references, or lines with a year in them.
export function isList(text) {
  const {entries, form} = splitList(text), dated = entries.filter(e => /\b(?:19|20)\d\d\b/.test(e.text));
  return dated.length > 0 && (Boolean(form) || dated.length === entries.length);
}
export function checkPasted(text, style = "ieee") {
  const report = checkList(text, {style}), label = f => f.entry === null ? null : report.entries.find(e => e.index === f.entry);
  const short = t => t.length > 60 ? t.slice(0, 60).replace(/[\s,.]+\S*$/, "") + "\u2026" : t;
  const groups = new Map();
  for (const f of report.findings) groups.set(f.id, [...(groups.get(f.id) || []), f]);
  const points = [...groups.values()].map(group => {
    const f = group[0], entry = label(f);
    return point(f.id, severe(f) ? "check" : "advice", group.length > 1 ? capital(f.many) + " (" + group.length + ")" : f.title + (entry ? " (" + entry.label + ")" : ""),
      f.fix, {...from(f), pages: group.filter(label).map(g => label(g).label + " " + short(label(g).text) +
        (g.before ? ": " + g.before + (g.after ? " becomes " + g.after : "") : g.after ? ": " + g.after : ""))});
  });
  if (!points.length) points.push(point("references", "ok", "References", "The reference checks found no problems. Still compare a few references with your style\u2019s official guide."));
  const ends = [report.entries[0], report.entries.at(-1)].map(e => e.label).join(" to ");
  points.push(point("references-about", "info", "References checked", plural(report.entries.length, "reference", "references") +
    (report.form ? ", " + ends : ", one per " + (report.paragraphs ? "paragraph" : "line")) + ". " + (report.ieee ? IEEE(report.ieee.version) : "") +
    "Only the pasted text was read, so this can miss a problem or flag a reference that is right. " + (report.ieee ? RULES.list.notChecked : RULES.list.notCheckedOther)));
  return {asked: true, points};
}
