// "Check your thesis": the thesis files behind the PDF. Two things the PDF
// can't show: where in a .tex file a problem is, and why the last compile
// stopped. No page code, so scripts/tests/test_source_check.py can compare it
// with scripts/build.py, which gives the same hints in a terminal.
//
//   checkTex(files) -> points for ui.js. files: [{name, text}], names as
//       paths in the chosen folder. Only main.tex and what it \input or
//       \include is read, so an unused draft gives no advice; without a
//       main.tex, every file.
//   checkLog(explained, name) -> one point, or null when the log has no error.
//
// A point's paste list is [{lead, text}]: what to do with the text, such as
// "In chapters/one.tex, replace line 12 with:".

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

export function checkLog(explained, name) {
  const {error, problem, fix} = explained;
  const lead = fix && "In " + fix.file + ", " + (fix.kind === "add" ? "add:" : fix.kind === "uncomment" ? "remove the % in front of:"
    : fix.line ? "replace line " + fix.line + " with:" : "change the line that sets this to:");
  if (!error) return null;
  const at = error.file ? error.file + (error.line ? ", line " + error.line : "") : error.line ? "line " + error.line : "";
  return {id: "log", state: "check", title: "LaTeX stopped at an error", shows: [], rules: [], from: name,
          summary: (problem ? problem.means + " " + problem.fix : "Fix this first, then compile again: " + error.message) + " Until then the PDF may be missing or out of date.",
          pages: [(at ? at + ": " : "") + error.message],
          paste: fix ? [{lead, text: fix.text}] : []};
}
