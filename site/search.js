/* Optional guide search. No storage, dependencies, or HTML injection. The index
   (search-index.js, the largest file on a page) is a classic script, so it also
   loads from file: URLs; it is fetched only when a reader is about to search. */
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

    function normalize(text) {
      return text.normalize("NFKD").replace(/[\u0300-\u036f]/g, "").toLowerCase()
        // [1-3], [1, 2] and [1]-[3] are grouped citations; [1] alone is one.
        .replace(/\[\s*\d+\s*\]\s*[-\u2013]\s*\[\s*\d+\s*\]|\[\s*\d+\s*(?:[-\u2013,]\s*\d+\s*)+\]/g, " grouped citations ")
        .replace(/\[\s*\d+\s*\]/g, " numbered citation ")
        .replace(/[’']/g, "").replace(/\?\?+/g, " question marks ")
        .replace(/\$/g, " dollar ").replace(/&/g, " ampersand ")
        .replace(/\{/g, " openingbrace ").replace(/\}/g, " closingbrace ")
        .replace(/_/g, " underscore ").replace(/%/g, " percent ")
        .replace(/[^a-z0-9]+/g, " ").trim().replace(/\bback up\b/g, "backup")
        .replace(/\bquestionmarks?\b/g, "question marks")
        .replace(/\btoc\b/g, "contents").replace(/\blof\b/g, "list figures").replace(/\blot\b/g, "list tables")
        .replace(/\bvscode\b/g, "vs code").replace(/\btexlive\b/g, "tex live")
        .replace(/\bphd\b/g, "doctoral").replace(/\bdeng\b/g, "engineering doctorate").replace(/\bms\b/g, "masters")
        .replace(/\b(?:does not exist|doesnt exist|cannot be found|cant be found)\b/g, "not found")
        .replace(/\b(?:not working|does not work|doesnt work)\b/g, "broken")
        .replace(/\bcut off\b/g, "clipped")
        .replace(/\b(?:do not|does not|dont|doesnt|not|isnt|arent) (?:show up|showing|show|appear|appearing|display|displaying)\b/g, "missing")
        .replace(/\b(?:do not|does not|will not|dont|doesnt|wont|not) (?:update|updating|refresh|refreshing|change|changing)\b/g, "stale")
        .replace(/\b(?:timing out|time out|timeout|taking too long)\b/g, "timed out")
        .replace(/\bnothing (?:changes|changed|updates|updated|happens)\b/g, "stale")
        .replace(/\b(?:goes|going|go|runs|running|run|sticks|sticking|spills|spilling|extends|extending|hangs|hanging) (?:off|out of|past|beyond|over|into) (?:the )?(?:(?:left|right|top|bottom|side|page) )?(?:page|margins?|edge)\b/g, "overflow")
        .replace(/\b(?:spans?|spanning|across|over|covers?|split over|breaks? across) (?:multiple|several|many|two|more than one) pages\b|\bmulti ?page\b/g, "longer than a page")
        .replace(/\b(?:under review|in review|in press|being reviewed|not yet published|unpublished)\b/g, "submitted not yet published")
        .replace(/\b(?:rejected|sent back|bounced back|kicked back)\b/g, "flagged")
        .replace(/\b(?:accented|special|foreign|non english) (?:letters?|characters?|names?|text)\b/g, "accented characters")
        .replace(/\b(?:chinese|japanese|korean|cjk|arabic|hebrew|cyrillic|russian|hindi|devanagari|vietnamese|thai|bengali|bangla)\b/g, "unicode")
        .replace(/\b(?:times new roman|arial|calibri|helvetica|garamond|typeface)\b/g, "font")
        .replace(/\bpseudo ?code\b/g, "algorithm")
        .replace(/\bcapitali[sz](?:e|ed|ation)\b|\b(?:upper|lower|title|sentence) ?case\b|\ball caps\b/g, "case");
    }
    function words(text) { return normalize(text).split(/\s+/).filter(Boolean); }
    var groups = [
      ["bibliography", "references", "citation", "citations", "cite"],
      ["figure", "figures", "image", "images", "picture", "pictures", "photo", "photos", "photograph", "photographs"],
      ["compile", "compiled", "compiling", "compilation", "compiler", "recompile", "build", "building"],
      ["seal", "logo"], ["error", "errors", "problem", "problems", "troubleshooting", "broken"],
      ["install", "installation", "setup"], ["equation", "equations", "math", "mathematics"],
      ["submit", "submission", "submitting"], ["acknowledgment", "acknowledgments", "acknowledgements"],
      ["add", "insert", "include", "put"], ["change", "changing", "edit", "editing", "replace"],
      ["move", "moving", "jump", "jumps", "float", "floats", "floating", "placement", "position"],
      ["wrong", "different", "elsewhere"], ["empty", "blank", "missing", "absent", "disappeared", "gone", "invisible"],
      ["accent", "accented", "unicode", "characters", "garbled"],
      ["wide", "width", "overflow", "overfull", "oversized", "big", "huge", "large", "tall", "clipped", "cropped", "truncated"],
      ["backup", "backups", "protect", "restore", "recover", "recovery"], ["advisor", "supervisor", "chair"],
      ["parenthetical", "parentheses", "parencite", "autocite", "cite", "citep"],
      ["share", "send", "sharing", "review"], ["code", "listing", "listings"],
      ["symbol", "symbols", "notation"], ["folder", "directory"],
      ["word", "docx"], ["slides", "presentation", "powerpoint"],
      ["download", "starter", "zip"], ["windows", "pc"], ["mac", "macos", "mactex"],
      ["bring", "import", "convert", "conversion", "migrate", "transfer"],
      ["number", "numbers", "numbered", "numeric", "numbering"],
      ["differences", "difference", "diff", "changes", "changed", "compare", "versions"],
      ["placeholder", "box", "boxes", "framed", "rectangles"], ["document", "draft"],
      ["brace", "braces", "curly", "bracket", "brackets", "openingbrace", "closingbrace"],
      ["update", "updated", "updating", "stale", "refresh"], ["source", "sources", "entry", "record"],
      ["abbreviation", "abbreviations", "acronym", "acronyms", "glossary", "glossaries", "nomenclature", "nomencl"],
      ["landscape", "sideways", "rotate", "rotated", "rotating", "sidewaystable", "sidewaysfigure"],
      ["subfigure", "subfigures", "subfig", "subcaption", "panel", "panels"],
      ["hyperlink", "hyperlinks", "hyperref", "hypersetup", "hidelinks"],
      ["appendix", "appendices"], ["flag", "flags", "flagged"],
      ["algorithm", "algorithms", "algorithmic", "algorithmicx", "algpseudocode", "algorithm2e"],
      ["theorem", "theorems", "lemma", "lemmas", "proof", "proofs", "corollary", "amsthm"]
    ];
    var aliases = new Map();
    groups.forEach(function (group) { group.forEach(function (word) { aliases.set(word, group); }); });
    var stop = new Set(words("a an the i im ive my me how why what where when who do does did to for of in on is it its can could would should you your with and or this that these those please want need am are was were be been being have has had will wont dont doesnt didnt cant cannot not no from at as into about trying try use using used get getting got seems seem just really suddenly still already keeps keep says saying showing shows show see up all only thesis dissertation latex rpi instead than too taking"));
    // Words that name a kind of thing, not a topic: they count for little,
    // so "theorem environment" is about theorems.
    var weak = new Set(["environment", "environments", "package", "packages", "command", "commands", "way", "thing", "things", "stuff", "something",
      "look", "looks", "looking", "weird", "strange", "odd"]);

    // Common short searches usually ask for the main task, not an obscure
    // error mentioning the same word. These routes boost existing guide text;
    // they never supply answers or manufacture destinations.
    var routes = [
      [/^((microsoft )?word( users?| equivalents?| phrasebook| styles?)?|(if )?know word|track(ed)? changes?|page breaks?|new page|footnotes?|bullet(ed)?( points?| lists?)?|numbered lists?)$/, ["Word to LaTeX, side by side"]],
      [/^(jargon|terms?|definitions?|define|meaning|vocabulary|latex (terms|words|jargon|vocabulary))$/, ["Words in this guide"]],
      [/^(paste|convert|converter|word to latex|docs to latex|google docs to latex|markdown to latex|excel to latex|table to latex|bring (my|your) work in)$/, ["What it converts", "Put it in your thesis"]],
      [/^(apa|ieee|mla|chicago)( style)?$/, ["Change the citation style", "Print a full reference in the text"]],
      [/^(title page|committee|committee chair|graduation( month| year| date)?|masters( degree)?|doctoral( degree)?|engineering doctorate)$/, ["Put your name on it", "All thesis settings"]],
      [/^copyright( page)?$/, ["All thesis settings", "Put your name on it"]],
      [/^(overleaf (menu|buttons?|layout|interface|toolbar|upload|logs?|history|settings|download( pdf)?)|(upload|logs?|history|download pdf|recompile)( button)? (in )?overleaf)$/, ["Where things are in Overleaf"]],
      [/^((re)?name (the |my )?pdf|pdf (file )?name|file ?name|output (file|name)|main pdf)$/, ["Name your PDF"]],
      // The five tools: short searches for a tool's job open the tool first.
      [/^(settings|settings builder|settings form|metadata( tex)?|title page settings|thesis settings)$/, ["Settings builder", "All thesis settings", "Put your name on it"]],
      [/^(bib|bib file|references bib|(references?|bib|bibliography|citations?) (check|checker)|check (references?|bib|bibliography|citations?))$/, ["Check your references", "Citations and references"]],
      [/^(error|errors|error message|explain|explain error|compile error|latex error|log|log file|main log)$/, ["Explain my error", "Read an error message"]],
      [/^(pdf (check|checker)|check pdf|check final pdf)$/, ["Check your PDF", "Final PDF checklist"]],
      [/^(list )?(abbreviations?|acronyms?|glossary|glossaries|nomenclature|symbols? list)$/, ["Add a list of symbols or abbreviations"]],
      [/^((landscape|sideways|rotate|rotated|rotating)( (page|pages|table|tables|figure|figures))?|(rotate|turn) (table|figure|page)( sideways)?)$/, ["Too wide for the page?"]],
      [/^(page (number|numbers|numbering)( roman| arabic| roman numerals| position| placement)?|pagination|roman( numerals?)?)$/,
        ["Your words and your formatting are separate", "What OGE commonly flags", "Final PDF checklist"]],
      [/^(font size|font sizes|10pt|11pt|12pt|class options?)$/, ["Where customizations belong", "Your words and your formatting are separate"]],
      [/^(hyperlinks?|hyperref|link colou?rs?)$/, ["Where customizations belong"]],
      [/^signatures?( page| pages| form| forms)?$/, ["The path to graduation", "Official resources"]],
      [/^(mendeley|endnote|jabref|reference manager)( export)?$/, ["If you can't use Zotero: paste an entry by hand", "Step 2: Collect and cite sources with Zotero"]],
      [/^(bibliography|references|reference list|bib|refs) (missing|empty)$/, ["The reference list is empty", "Citation `...' undefined, or Reference `...' undefined, or ?? or a bold citation key in the PDF"], "troubleshooting"],
      [/^(abstract|acknowledg[em]+ents?|front matter)$/, ["What each file does", "Leave out optional parts"]],
      [/^appendi(x|ces)$/, ["What each file does", "Leave out optional parts"]],
      [/^(main tex|file structure|files)$/, ["What each file does"]],
      [/^(preamble( tex)?|packages)$/, ["Where customizations belong"]],
      [/^(cls|rpi thesis cls|class file)$/, ["What each file does", "Your words and your formatting are separate"]],
      [/^(refs|bibliography|references)$/, ["Citations and references", "Step 2: Collect and cite sources with Zotero"], "citations"],
      [/^biber$/, ['What "compiling" does', "Bold citation keys and question marks"]],
      [/^biber error$/, ["Citations and references", "Clean recompile"], "troubleshooting"],
      [/^(tex live|mac|windows|linux)( install| setup)?$/, ["Step 3a: On your computer"]],
      [/^overleaf( install| setup)?$/, ["Step 3b: On Overleaf"]],
      [/^vs code( install| setup)?$/, ["Step 3a: On your computer", "Clean recompile"]],
      [/^(symbol|symbols)$/, ["Find a symbol's command", "Add a list of symbols or abbreviations"]],
      [/^(contents|table contents|list figures|list tables)$/, ["All thesis settings", 'What "compiling" does']],
      [/^(margins|font|fonts|double spacing|line spacing)$/, ["Your words and your formatting are separate", "Final PDF checklist"]],
      [/^(update template|update class|upgrade)$/, ["Before you update"]],
      [/^(eps|svg|tiff?|bmp|heic|webp)( file| files| image| images| figure| figures)?$/, ["Export a chart or convert an image", "Add a figure"]],
      [/^(deadline|submission deadline|forms|requirements)$/, ["Official resources", "The path to graduation"]],
      [/^(official|unofficial|endorsed|approved|affiliated|legit|legitimate)$/, ["Official resources", "Help"]],
      [/^(stuck|lost|confused|help|contact|support|questions?|someone|human|person)( me)?$/, ["Ask for help", "Help"]],
      [/^(compile|compiling|compiled|compilation) (mean|means|meaning)$|^compilation$/, ['What "compiling" does']],
      [/^(dedication|epigraph|preface|foreword|vita|biography)( page)?$/, ["Leave out optional parts", "What each file does"]],
      // What OGE looks at, and why a PDF came back.
      [/\boge\b.*\b(flag|flags|flagged|check|checks|checking|look|looks|review|reviews|want|wants)\b|\b(flag|flags|flagged)\b.*\boge\b/, ["What OGE commonly flags", "Final PDF checklist"]],
      // Where to write: moving between Overleaf and a computer, or choosing.
      [/\b(move|moving|switch|switching|migrate|transfer|take)\b.*\boverleaf\b.*\b(computer|laptop|local|locally|desktop|offline|mac|windows)\b/, ["Overleaf to your computer"]],
      [/\b(move|moving|switch|switching|migrate|transfer|upload)\b.*\b(computer|laptop|local|desktop|mac|windows)\b.*\boverleaf\b/, ["Your computer to Overleaf"]],
      [/\boverleaf\b.*\b(local|locally|computer|laptop|desktop|offline)\b|\b(local|locally|computer|laptop|desktop|offline)\b.*\boverleaf\b/, ["Your computer or Overleaf?", "Compare the two, and questions before you install"]],
      [/\boverleaf\b.*\b(slow|slowly|timed out|forever|lag|laggy|stuck)\b|\b(slow|timed out|laggy)\b.*\boverleaf\b/, ["Overleaf says the compile timed out", "Compile selected chapters"]],
      // Everyday formatting someone would do with a button in Word.
      [/^(?!.*\b(contents|list|lists|captions?|headings?|citation|citations)\b).*\b(bold|italics?|italici[sz]e|underline|underlined|line break|new line|newline|superscript|subscript|strikethrough|indent|indentation)\b/, ["Word to LaTeX, side by side", "The 10 commands you'll actually use", "Paragraphs and headings"]],
      [/\b(grouped citations|numbered citation)\b/, ["One reference in each pair of brackets", "Change the citation style"]],
      [/\btables?\b.*\b(one page|single page|fit on|fits on|split|splits|broken across)\b/, ["Tables longer than a page"]],
      [/\blists? (tables|figures)\b.*\b(empty|missing|blank|remove|delete|drop)\b|\b(empty|blank|remove|delete|drop)\b.*\blists? (tables|figures)\b/, ["Lists of tables and figures", "All thesis settings"]],
      // What changed between drafts, before "send it to my advisor".
      [/\b(differences|diff|latexdiff|redline|redlined)\b|\b(changed|changes)\b.*\b(advisor|committee|draft|drafts|version|versions|chair)\b|\b(advisor|committee|draft|drafts|version|versions|chair)\b.*\b(changed|changes)\b/, ["Show what changed between drafts"]],
      // Working with other people: advisors, committees, co-authors.
      [/\b(share|committee|advisor|supervisor|chair)\b.*\b(share|pdf|draft|review|comments?|feedback|read)\b|^(share|review)( (my )?(draft|pdf))?$/, ["Your advisor reads a PDF", "Show what changed between drafts"]],
      [/\b(collaborat\w*|co ?authors?|lab ?mates?|coauthors?|together|same project|invite)\b/, ["Co-authors and lab-mates", "If co-authors use Word"]],
      [/\b(latex|tex|pdf|thesis|chapter)( to| into)? (word|docx)\b|\bword (copy|version)\b|\bexport (to )?(word|docx)\b/, ["Your advisor wants Word"]],
      [/\b(cite|citing|reference|referencing) (a )?(website|web ?page|url|online source|link)\b|\b(urldate|access date|accessed)\b/, ["Web sources need an access date"]],
      [/\b(chatgpt|chat gpt|claude|copilot|gemini|ai|llm|chatbot|assistant)\b/, ["Use AI for technical help", "Prompts to copy"]],
      [/\b(slow|faster|speed( up)?|long time)\b.*\b(compile|build)\b|\b(compile|build)\b.*\b(slow|faster|long time)\b|\bincludeonly\b/, ["Compile selected chapters", "Overleaf says the compile timed out"]]
    ];
    // Pasted compiler warnings whose wording differs from the guide's row
    // names. The third item says the row answers that message directly.
    var logRoutes = [
      [/\bcitation\b.*\bundefined\b|\bundefined citations\b/i, ["Citation `...' undefined, or Reference `...' undefined, or ?? or a bold citation key in the PDF", "Bold citation keys and question marks"], true],
      [/\bempty bibliography\b/i, ["The reference list is empty"], true],
      [/\breference\b.*\bundefined\b|\bundefined references\b|\blabel\(?s\)? may have changed\b|\brerun to get cross-references\b/i,
        ["Citation `...' undefined, or Reference `...' undefined, or ?? or a bold citation key in the PDF", "Cross-references"], true],
      [/\blabel\b.*\bmultiply[- ]defined\b|\bmultiply-defined labels\b/i, ["Cross-references", "Citation `...' undefined, or Reference `...' undefined, or ?? or a bold citation key in the PDF"], false],
      [/\bfile\b.*\.(?:png|jpe?g|pdf|eps|svg|tiff?)\b.*\bnot found\b|\bpdftex\.def error\b.*\bnot found\b|\bcannot determine size of graphic\b/i,
        ["LaTeX Error: File `figures/...' not found", "Add a figure"], true],
      [/\bunknown graphics extension\b/i, ["Export a chart or convert an image", "Add a figure"], true],
      [/\benvironment sideways(?:table|figure) undefined\b/i, ["Too wide for the page?"], true]
    ];

    // Bounded Damerau-Levenshtein tolerates adjacent swapped letters too.
    function distance(a, b, limit) {
      if (Math.abs(a.length - b.length) > limit) return limit + 1;
      var before, previous = Array.from({length: b.length + 1}, function (_, i) { return i; });
      for (var i = 1; i <= a.length; i++) {
        var row = [i];
        for (var j = 1; j <= b.length; j++) {
          row[j] = Math.min(row[j - 1] + 1, previous[j] + 1, previous[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
          if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) row[j] = Math.min(row[j], before[j - 2] + 1);
        }
        if (Math.min.apply(null, row) > limit) return limit + 1;
        before = previous; previous = row;
      }
      return previous[b.length];
    }

    var vocabulary = new Map();
    var entries = window.GUIDE_SEARCH.map(function (entry) {
      var all = new Set();
      var fields = [entry.title, entry.tasks || "", entry.context, entry.page, entry.text].map(function (text) {
        var tokens = new Map();
        words(text).forEach(function (token) { tokens.set(token, (tokens.get(token) || 0) + 1); all.add(token); });
        return tokens;
      });
      all.forEach(function (token) { vocabulary.set(token, (vocabulary.get(token) || 0) + 1); });
      return {source: entry, fields: fields, title: normalize(entry.title), text: normalize(entry.text), tasks: normalize(entry.tasks || ""),
        signatures: (entry.signatures || []).map(normalize),
        // The pattern "Explain my error" uses for this message (KNOWN_PROBLEMS).
        pattern: entry.pattern ? new RegExp(entry.pattern, "i") : null,
        length: fields[4].size};
    });
    // A long section (a whole table of messages) mentions everything once;
    // its body text counts for less, as in BM25, so it does not outrank the
    // section that is about the words. Titles and tasks are not affected.
    var usual = entries.map(function (entry) { return entry.length; }).sort(function (a, b) { return a - b; })[entries.length >> 1] || 1;
    entries.forEach(function (entry) { entry.bodyWeight = 1 / (0.25 + 0.75 * Math.max(1, entry.length / usual)); });

    function firstError(query) {
      // Capture TeX's diagnostic before single-line inputs remove newlines.
      // Also recover a diagnostic from an already flattened compiler log.
      var tex = query.match(/(?:^|[\r\n.):])\s*!\s*([^!\r\n]+?)(?=\r?\n|\bl\.\d+\b|!|$)/);
      var fileLine = /\.(?:tex|sty|cls|ltx|def|aux|bbl|toc):\d+(?::\d+)?:/i;
      var taggedStart = query.search(/\.(?:tex|sty|cls|ltx|def|aux|bbl|toc):\d+(?::\d+)?:|^(?:\[[^\]]+\]\s*)?(?:ERROR|FATAL)\b/im);
      if (tex && (taggedStart < 0 || tex.index < taggedStart)) return "! " + tex[1].trim();
      // TeX's banner "file:line:error style messages enabled." is not an error.
      var lines = query.split(/\r?\n/).filter(function (text) { return !/file:line:error style/i.test(text); });
      var logPattern = /(?:(?:latex|pdftex|package\s+\S+|class\s+\S+|biber)\s+error\b|^(?:\[[^\]]+\]\s*)?(?:error|fatal)\b|:\s*error\b|undefined control sequence|missing\s+\S+\s+inserted|runaway argument|ENOENT|emergency stop|fatal error)/i;
      // A file:line: message is certain; then an error's wording; then a warning.
      var line = lines.find(function (text) { return fileLine.test(text); })
        || lines.find(function (text) { return logPattern.test(text); })
        || lines.find(function (text) { return /(?:latex|package\s+\S+|class\s+\S+|biber)\s+warning\b|overfull|^missing character: there is no/i.test(text); });
      return line ? line.split(/\bl\.\d+\b|!\s*==>/)[0].trim() : "";
    }

    function analyze(query, full) {
      var line = firstError(full || query);
      // A lone context line such as "l.42 \foo" is still a pasted log.
      if (!line && /^\s*l\.\d+\b/.test(query)) line = query.trim();
      var selected = line ? line.replace(/^.*?:\d+(?::\d+)?:\s*/, "")
        // Drop the generic prefix and positions; keep the message itself.
        .replace(/^\s*!?\s*(?:(?:LaTeX|pdfTeX|Package\s+\S+|Class\s+\S+)\s+)?(?:Error|Warning|Info)\s*:\s*/i, "")
        .replace(/\s*\(?\bon (?:input )?line \d+\)?|\bon page \d+\b|^\s*l\.\d+\s*/gi, " ") : query;
      var phrase = normalize(selected);
      var logRouteTitles = [];
      logRoutes.forEach(function (route) {
        if (route[0].test(line || query)) route[1].forEach(function (title) { logRouteTitles.push({title: title, exact: route[2]}); });
      });
      if (line) phrase = phrase.replace(/\b\d+(?:pt|in|cm|mm|px)?\b/g, " ").replace(/\b(?:paragraph|lines?|badness|high|low)\b/g, " ").replace(/\s+/g, " ").trim();
      var failedCompile = /\b(wont|dont|doesnt|cannot|cant|failed|fails|stops?|stopped|will not|does not)\b/.test(phrase)
        && /\b(pdf|compile|compiling|build|building)\b/.test(phrase);
      var tokens = Array.from(new Set(words(phrase).filter(function (word) { return !stop.has(word) && !/^\d+$/.test(word); }))).slice(0, 32);
      if (!tokens.length) tokens = words(phrase).filter(function (word) { return ["latex", "thesis", "dissertation", "rpi"].includes(word); });
      var inserted = selected.match(/\bmissing\s+(\S+)\s+inserted\b/i);
      // Messages whose Explain my error pattern is in the text, most specific first.
      var known = entries.filter(function (entry) { return entry.pattern && entry.pattern.test(full || query); });
      // In a whole log, the rows about its first error come first (its next
      // lines included, for the command that was undefined); then the rest.
      if (line && known.length > 1) {
        var at = (full || query).indexOf(line), near = at < 0 ? "" : (full || query).slice(at, at + 800);
        var place = function (entry) { var found = near.search(entry.pattern); return found < 0 ? Infinity : found; };
        known = known.map(function (entry, order) { return {entry: entry, at: place(entry), order: order}; })
          .sort(function (a, b) { return a.at - b.at || a.order - b.order; }).map(function (item) { return item.entry; });
      }
      // Pasted material that a tool reads better than search does.
      var text = full || query, lines = text.split(/\r?\n/).filter(function (part) { return part.trim(); });
      var bib = !line && /@[a-z]+\s*[{(]\s*[^\s,{}()]+\s*,/i.test(text);
      // A whole log with nothing to explain is still a log, never a draft.
      var logText = /^This is (?:pdf|Xe|Lua|e-?)?TeX|^LaTeX Font Info|^Package \S+ Info:|on input line \d+|^Output written on|^Transcript written on|^Latexmk:/m.test(text);
      var prose = !line && !bib && !logText && !/\\(?:begin|section|chapter|documentclass)\b/.test(text)
        && (lines.length >= 3 || /\t/.test(text) || text.length >= 300);
      return {phrase: phrase, log: Boolean(line), known: known, bib: bib, prose: prose, inserted: inserted && inserted[1], failed: failedCompile, logRoutes: logRouteTitles,
        // Length and size limits are institutional rules the guide does not restate.
        policy: !line && (/\b(oge|rpi|university)\b/.test(phrase) && /\b(allow|allowed|policy|policies|permission|permit|approved)\b/.test(phrase)
          || /\b(word|page|length|size) limits?\b|\bhow long (should|can|must|may|is|are)\b.*\b(abstract|thesis|dissertation|title|chapters?)\b|\b(maximum|max|minimum|min) (length|pages|words|size)\b|\bhow many (pages|words)\b/.test(phrase)),
        pdfLocation: /\bwhere\b/.test(phrase) && /\bpdf\b/.test(phrase),
        draftImages: /\b(figures?|pictures?|photos?|images?)\b/.test(phrase) && /\b(box|boxes|rectangles?|placeholder)\b/.test(phrase),
        citationStyle: /\b(switch|change|instead)\b/.test(phrase) && /\b(apa|ieee|chicago|mla|author year|numbered)\b/.test(phrase),
        explainFiles: /\bwhat\b/.test(phrase) && /\b(file|cls|tex|preamble|metadata)\b/.test(phrase),
        metadata: /\b(change|edit|set|put|add|fix|wrong|incorrect|incorrectly|misspelled|misspelt|typo)\b/.test(phrase) && /\b(name|names|degree|committee|chair|supervisor|graduation|department)\b/.test(phrase)
          && !/\b(citation|source|reference|bib)\b/.test(phrase),
        tokens: tokens};
    }

    function tokenMatches(token, exactOnly) {
      var result = new Map(), alternatives = aliases.get(token) || [token];
      vocabulary.forEach(function (_, word) {
        if (word === token) result.set(word, 1);
        else if (alternatives.indexOf(word) !== -1) result.set(word, 0.9);
        else if (token.length >= 3 && (word === token + "s" || token === word + "s")) result.set(word, 0.95);
        // Pasted logs are exact text: no prefixes or spelling corrections.
        else if (exactOnly) return;
        else if (token.length >= 3 && word.startsWith(token)) result.set(word, 0.72);
        else if (token.length >= 4) {
          var limit = token.length >= 8 ? 2 : 1, edits = distance(token, word, limit);
          if (edits <= limit) result.set(word, (edits === 1 ? 0.64 : 0.42) - 0.12 * Math.abs(token.length - word.length));
        }
      });
      Array.from(result).forEach(function (match) {
        (aliases.get(match[0]) || []).forEach(function (word) { result.set(word, Math.max(result.get(word) || 0, match[1] * 0.85)); });
      });
      // Rare terms distinguish topics; ubiquitous words such as PDF do not.
      var frequency = 0;
      result.forEach(function (quality, word) { if (quality >= 0.8) frequency = Math.max(frequency, vocabulary.get(word) || 0); });
      if (!frequency) result.forEach(function (_, word) { frequency = Math.max(frequency, vocabulary.get(word) || 0); });
      return {matches: result, weight: Math.log(1 + (entries.length + 1) / (frequency + 1))};
    }

    function search(query, full) {
      var request = analyze(query, full);
      if (request.policy) {
        var resources = entries.filter(function (entry) { return entry.source.title === "Official resources"; })
          .map(function (entry) { return {entry: entry.source, score: 0}; });
        resources.policy = true;
        return resources;
      }
      // A pasted entry or draft: its words are not a question, so offer the
      // sections about that tool (the tool link itself comes first).
      var pasted = request.bib ? ["Check your references", "If you can't use Zotero: paste an entry by hand"]
        : request.prose ? ["What it converts", "From Word or Google Docs"] : null;
      if (pasted) {
        var about = pasted.map(function (title) { return entries.find(function (entry) { return entry.source.title === title; }); })
          .filter(Boolean).map(function (entry) { return {entry: entry.source, score: 0}; });
        about.bib = request.bib; about.prose = request.prose;
        return about;
      }
      if (!request.tokens.length && !request.known.length) return [];
      var routeWords = request.tokens.map(function (token) {
        if (vocabulary.has(token)) return token;
        var closest = token, best = 3, tied = false;
        aliases.forEach(function (_, word) {
          var edits = distance(token, word, token.length >= 8 ? 2 : 1);
          if (edits < best) { closest = word; best = edits; tied = false; }
          else if (edits === best && closest !== word) tied = true;
        });
        return !tied && best <= (token.length >= 8 ? 2 : 1) ? closest : token;
      }).join(" ");
      function route(words) {
        var found = [];
        routes.forEach(function (route) {
          if (route[0].test(words)) found = found.concat(route[1].map(function (title) { return {title: title, page: route[2]}; }));
        });
        return found;
      }
      var routed = route(routeWords);
      // No route for the whole query: try its subject, without the verb in
      // front or the complaint after ("add an appendix", "page numbers wrong").
      if (!routed.length) routed = route(routeWords.replace(/^(?:(?:how|add|insert|include|make|create|change|edit|set|write|fix|put|remove|delete|format|setup|style|number) )+/, "")
        .replace(/(?: (?:wrong|broken|missing|issue|issues|problem|problems|weird|messed|incorrect|help|environment|package|command|page))+$/, ""));
      var routeTitles = request.logRoutes.slice().concat(routed);
      var terms = request.tokens.map(function (token) {
        var term = tokenMatches(token, request.log);
        if (weak.has(token)) term.weight *= 0.3;
        return term;
      }), totalWeight = terms.reduce(function (sum, term) { return sum + term.weight; }, 0);
      var fieldWeights = [10, 8, 2, 1.5, 1];
      var results = entries.map(function (entry) {
        var inserted = entry.source.title.match(/\bmissing\s+(\S+)\s+inserted\b/i);
        // These are distinct TeX errors, even when most words are identical.
        if (request.inserted && inserted && request.inserted !== inserted[1]) return null;
        var score = 0, coverage = 0, closeness = 0, matched = 0;
        terms.forEach(function (term) {
          var best = 0, support = 0, closest = 0;
          entry.fields.forEach(function (field, f) {
            var fieldBest = 0;
            term.matches.forEach(function (quality, word) {
              var count = field.get(word);
              if (!count) return;
              closest = Math.max(closest, quality);
              // Repetition saturates; a long section cannot win by sheer size.
              fieldBest = Math.max(fieldBest, quality * fieldWeights[f] * (f === 4 ? entry.bodyWeight : 1) * (1 + 0.15 * count / (count + 1)));
            });
            best = Math.max(best, fieldBest); support += fieldBest;
          });
          if (best) { coverage += term.weight; closeness += term.weight * Math.min(1, closest / 0.6); matched++; score += term.weight * (best + support * 0.12); }
        });
        coverage /= totalWeight; closeness /= totalWeight;
        // A distant spelling only half covers a word, so a lone far-fetched
        // match (dedication ~ education) is not offered as an answer.
        if (closeness < 0.55) coverage = closeness;
        var titlePhrase = entry.title.includes(request.phrase), bodyPhrase = entry.text.includes(request.phrase);
        var exactMessage = entry.source.kind === "message" && (entry.title.length > 8 && request.phrase.includes(entry.title)
          || entry.signatures.some(function (signature) { return request.phrase.includes(signature); }));
        if (titlePhrase || exactMessage) score += 35;
        if (entry.tasks.includes(request.phrase)) score += 25;
        if (bodyPhrase) score += 12;
        if (request.failed && ["When a compile stops", "Read an error message"].includes(entry.source.title)) {
          score += 45; coverage = 1; matched++;
        }
        if (request.pdfLocation && entry.source.title === "Where the PDF ends up") { score += 60; coverage = 1; matched++; }
        if (request.draftImages && entry.source.title === "Overleaf says the compile timed out") { score += 70; coverage = 1; matched++; }
        if (request.citationStyle && entry.source.title === "Change the citation style") { score += 70; coverage = 1; matched++; }
        if (request.explainFiles && entry.source.title === "What each file does") { score += 60; coverage = 1; matched++; }
        if (request.metadata && entry.source.title === "Put your name on it") { score += 60; coverage = 1; matched++; }
        if (exactMessage) { score += 60; coverage = 1; }
        if (request.inserted && /^[{}]$/.test(request.inserted) && /brace error/i.test(entry.source.title)) {
          score += 60; coverage = 1; matched++;
        }
        var routePosition = routeTitles.findIndex(function (route) {
          return route.title === entry.source.title && (!route.page || entry.source.href.split("#")[0].split("/").pop() === route.page + ".html");
        });
        if (routePosition >= 0) { score += 90 - routePosition * 15; coverage = 1; matched++; }
        var knownPosition = request.known.indexOf(entry);
        // Explain my error's own pattern decides, in its order (most specific first).
        if (knownPosition >= 0) { score = 1000 - knownPosition * 10; coverage = 1; matched++; }
        var logAnswer = routePosition >= 0 && routeTitles[routePosition].exact || knownPosition >= 0;
        if (!matched || !(coverage >= 0.55)) return null;
        score *= coverage * coverage;
        // In a pasted log, only a message row or a pattern is an answer, not prose
        // that happens to share the words.
        return {entry: entry.source, score: score, coverage: coverage,
          exact: exactMessage || logAnswer || !request.log && (titlePhrase || bodyPhrase)};
      }).filter(Boolean).sort(function (a, b) {
        // Resolve equal scores the same way in every browser locale.
        return b.score - a.score || (a.entry.href < b.entry.href ? -1 : a.entry.href > b.entry.href ? 1 : 0);
      });
      // A confident, specific result suppresses weak one-word coincidences.
      if (results.length) results = results.filter(function (result) { return result.score >= results[0].score * 0.22; });
      results.related = Boolean(results.length && (results[0].coverage < 0.99 || request.log && !results[0].exact));
      // Unknown logs get clearly labeled reading/help links, never an invented fix.
      if (request.log && (!results.length || !results[0].exact)) {
        results = entries.filter(function (entry) { return ["Read an error message", "When a compile stops", "Ask for help"].includes(entry.source.title); })
          .map(function (entry) { return {entry: entry.source, score: 0}; });
        results.unknownError = true;
      } else if (!results.length) {
        // Nothing matched: offer the task index and the troubleshooting page.
        results = ["Help", "Fixing problems"].map(function (page) {
          return entries.find(function (entry) { return entry.source.title === page && entry.source.page === page; });
        }).filter(Boolean).map(function (entry) { return {entry: entry.source, score: 0}; });
        results.none = true;
      }
      results.log = request.log;
      // Highlight the words that actually matched, including aliases and
      // corrected spellings, not only the letters typed.
      results.highlight = new Set();
      terms.forEach(function (term) {
        term.matches.forEach(function (quality, word) { if (quality >= 0.4) results.highlight.add(word); });
      });
      return results;
    }

    var root = new URL(dialog.dataset.root || "./", document.baseURI);
    api = {search: search, href: function (entry) { return new URL(entry.href, root).href; }};
    function element(tag, className, text) {
      var node = document.createElement(tag);
      node.className = className;
      node.textContent = text;
      return node;
    }
    function matcher(query, matched) {
      var terms = words(query).filter(function (word) { return !stop.has(word); });
      return function (part) {
        var word = normalize(part);
        return word.length > 1 && (matched && matched.has(word)
          || terms.some(function (term) { return term.length > 1 && word.startsWith(term); }));
      };
    }
    function excerpt(text, isMatch) {
      // Start near the passage with the most distinct matched words.
      var hits = [], found, pattern = /[A-Za-z0-9]+/g;
      while ((found = pattern.exec(text))) if (isMatch(found[0])) hits.push({at: found.index, word: normalize(found[0])});
      var position = -1, most = 0;
      hits.forEach(function (hit) {
        var near = new Set(hits.filter(function (other) { return other.at >= hit.at && other.at < hit.at + 120; })
          .map(function (other) { return other.word; }));
        if (near.size > most) { most = near.size; position = hit.at; }
      });
      var start = Math.max(0, position - 65);
      if (start) start = text.indexOf(" ", start) + 1;
      var snippet = text.slice(start, start + 185);
      if (start + 185 < text.length) snippet = snippet.replace(/\s+\S*$/, "") + "…";
      return (start ? "…" : "") + snippet;
    }
    function highlighted(text, isMatch) {
      var fragment = document.createDocumentFragment();
      // Split without altering offsets in the displayed text; punctuation stays.
      text.split(/([a-zA-Z0-9]+)/).forEach(function (part) {
        if (isMatch(part)) fragment.appendChild(element("mark", "", part));
        else fragment.appendChild(document.createTextNode(part));
      });
      return fragment;
    }
    var fields = [];
    document.querySelectorAll("[data-search]").forEach(function (section) {
      var input = section.querySelector("input"), list = section.querySelector("ol"), status = section.querySelector('[role="status"]');
      var timer, pasted = null;   // {full, shown}: the whole paste, while the box still shows its line
      function update() {
        clearTimeout(timer);
        var query = input.value.trim();
        if (pasted && input.value.indexOf(pasted.shown) < 0) pasted = null;
        var full = pasted ? pasted.full : null;
        list.replaceChildren();
        if (!query) { status.textContent = ""; return; }
        if (normalize(query).length < 2) { status.textContent = "Type at least two letters or numbers."; return; }
        var results = search(query, full), shown = results.slice(0, 8);
        status.textContent = results.length ? (results.length > 8 ? "Showing 8 of " + results.length + " results." : results.length + (results.length === 1 ? " result." : " results.")) : "No matching sections. Try fewer words or a different topic. The task links on the Help page can also help.";
        var isMatch = results.none || results.policy ? function () { return false; } : matcher(query, results.highlight);
        if (results.none) status.textContent = "No matching sections. Try fewer or different words, or start from one of these pages.";
        else if (results.unknownError) status.textContent = "This exact error is not covered in the guide. These sections explain how to read it and get help.";
        else if (results.policy) status.textContent = "For institutional policy, check the current official resources.";
        else if (results.bib) status.textContent = "This looks like a reference entry. Check your references reads it for you.";
        else if (results.prose) status.textContent = "This looks like pasted writing. Convert to LaTeX turns it into LaTeX for you.";
        else if (results.related) status.textContent = "Related sections found for part of your question. Try fewer words to narrow the search.";
        // Pasted material: offer the tool that reads all of it first.
        var use = results.log ? ["Explain my error", "Explain this error", "your message"]
          : results.bib ? ["Check your references", "Check this reference", "your entry"]
          : results.prose ? ["Convert to LaTeX", "Convert this to LaTeX", "your text"] : null;
        var page = use && entries.find(function (entry) { return entry.source.title === use[0] && entry.source.page === use[0]; });
        if (page && !location.pathname.endsWith(page.source.href.split("#")[0])) {
          var tool = element("a", "search-result search-result-tool", "");
          tool.href = new URL(page.source.href.split("#")[0], root).href + "#text=" + encodeURIComponent((full || query).slice(0, 8000));
          tool.appendChild(element("span", "search-result-page", "Tool"));
          tool.appendChild(element("span", "search-result-title", use[1]));
          tool.appendChild(element("span", "search-result-text", "Opens " + use[0] + " with " + use[2] + " filled in. Nothing is uploaded."));
          list.appendChild(element("li", "", "")).appendChild(tool);
        }
        shown.forEach(function (result) {
          var entry = result.entry, item = element("li", "", ""), link = element("a", "search-result", "");
          link.href = new URL(entry.href, root).href;
          var title = element("span", "search-result-title", "");
          title.appendChild(highlighted(entry.title, isMatch));
          link.appendChild(element("span", "search-result-page", entry.page + (entry.kind === "message" ? " / Common messages" : entry.kind === "row" ? " / " + entry.context : "")));
          link.appendChild(title);
          var summary = element("span", "search-result-text", "");
          summary.appendChild(highlighted(excerpt(entry.text, isMatch), isMatch));
          link.appendChild(summary);
          item.appendChild(link);
          list.appendChild(item);
        });
        list.scrollTop = 0;
      }
      input.addEventListener("input", function () { clearTimeout(timer); timer = setTimeout(update, 100); });
      input.addEventListener("paste", function (event) {
        if (!event.clipboardData) return;
        var text = event.clipboardData.getData("text/plain");
        if (!/[\r\n]/.test(text)) return;
        event.preventDefault();
        var replacement = (firstError(text) || text.replace(/\s*[\r\n]+\s*/g, " ")).trim();
        var value = input.value.slice(0, input.selectionStart) + replacement + input.value.slice(input.selectionEnd);
        input.value = value.slice(0, input.maxLength > 0 ? input.maxLength : value.length);
        pasted = {full: text, shown: replacement.slice(0, 40)};
        update();
      });
      input.addEventListener("search", update);
      section.addEventListener("keydown", function (event) {
        if (event.isComposing) return;
        if (event.target === input && (event.key === "Enter" || event.key === "ArrowDown")) update();
        var links = Array.from(list.querySelectorAll("a")), index = links.indexOf(document.activeElement);
        if (event.key === "ArrowDown" && links.length) {
          event.preventDefault(); links[Math.min(index + 1, links.length - 1)].focus();
        } else if (event.key === "ArrowUp" && index >= 0) {
          event.preventDefault(); (index ? links[index - 1] : input).focus();
        } else if (event.key === "Enter" && event.target === input && links.length) {
          event.preventDefault(); links[0].click();
        }
      });
      update();
      section.hidden = false;
      fields.push({section: section, input: input, update: update});
    });

    var dialogField = fields.find(function (field) { return dialog.contains(field.section); });
    function openSearch() {
      if (dialog.open) return;
      dialog.showModal();
      dialogField.section.querySelector("ol").scrollTop = 0;
      dialogField.input.focus();
      dialogField.input.select();
    }
    if (typeof dialog.showModal === "function") {
      document.querySelectorAll("[data-search-open]").forEach(function (button) {
        button.addEventListener("click", openSearch);
        button.hidden = false;
      });
      dialog.querySelector(".search-close").addEventListener("click", function () { dialog.close(); });
      dialog.addEventListener("keydown", function (event) {
        // A search input can otherwise consume Escape just to clear its value.
        if (event.key === "Escape" && !event.isComposing) { event.preventDefault(); dialog.close(); }
      });
      dialog.addEventListener("click", function (event) {
        var rect = dialog.getBoundingClientRect();
        if (event.target === dialog && (event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom)) dialog.close();
      });
      // Native dialog closing restores focus before a link navigates. Restoring it
      // again from the later close event would scroll away from a same-page result.
      dialog.addEventListener("click", function (event) {
        // Same-page section links must dismiss the modal as well as navigate.
        if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        if (event.target.closest(".search-result")) dialog.close();
      });
      document.addEventListener("keydown", function (event) {
        if ((event.ctrlKey || event.metaKey) && !event.altKey && event.key.toLowerCase() === "k") {
          event.preventDefault(); openSearch();
        } else if (event.key === "/" && !event.ctrlKey && !event.metaKey && !event.altKey && !event.isComposing && !dialog.open) {
          // "/" also opens search, unless the reader is typing somewhere.
          var target = event.target;
          if (target && (target.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(target.tagName))) return;
          event.preventDefault(); openSearch();
        }
      });
    }
    // A link with ?q=... opens search with that query (handouts, issue replies).
    var shared = new URLSearchParams(location.search).get("q");
    if (shared && dialogField && typeof dialog.showModal === "function") {
      openSearch();
      dialogField.input.value = shared.slice(0, 4000);
      dialogField.update();
    }
  }

  // Load the index once, then run what was waiting for it.
  function load(then) {
    if (booted) { if (then) then(); return; }
    if (then) waiting.push(then);
    if (loading || !script) return;
    loading = document.createElement("script");
    loading.src = script.src.replace(/[^/]*$/, "") + "search-index.js";
    loading.onload = function () {
      if (!Array.isArray(window.GUIDE_SEARCH)) return;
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

  if (Array.isArray(window.GUIDE_SEARCH)) { boot(); return; }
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
