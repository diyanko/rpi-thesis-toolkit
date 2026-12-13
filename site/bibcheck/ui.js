// Loaded as a deferred classic script by the guide template.
// Everything stays in this page: no upload, no storage. Fixes change only the
// text in the box; the student downloads the corrected file.
(async function () {
const script = document.currentScript;
if (!script) return;
const [{checkReferences, applyFixes, groupFindings, joinSources, splitSources, sourceLine, RULES}, {checkList, checklist}] =
  await Promise.all([import(new URL('core.js', script.src)), import(new URL('list.js', script.src))]);

const root = document.querySelector('[data-bibcheck]');
if (root) {
  const bib = root.querySelector('[data-bib]');
  const preamble = root.querySelector('[data-preamble]');
  const tex = root.querySelector('[data-tex]');
  const files = root.querySelector('input[type=file]');
  const status = root.querySelector('[role=status]');
  const results = root.querySelector('[data-results]');
  const names = root.querySelector('[data-file-names]');
  const unusedBox = root.querySelector('[data-unused]');
  const everyBox = root.querySelector('[data-every]');
  // loaded: the .bib files read from disk, for download names. checked: the
  // box text the shown results describe. undo: the text before the first fix.
  // settings: metadata.tex, for its citation-style line. changes: the fixes
  // made since the last check from new text, for review.
  let chapters = [], loaded = [], settings = '', revision = 0, report = null, checked = null;
  let undo = null, fixed = false, view = 'severity', changes = [];
  const maxBytes = 5 * 1024 * 1024;
  // "Show an example": made-up entries with the mistakes students meet most.
  const EXAMPLE_BIB = `@article{chen2021,
  author       = {Chen, Wei and Patel, Asha},
  title        = {Thin-film growth at low temperature},
  journaltitle = {Journal of Example Materials},
  date         = {2021},
  volume       = {12},
  pages        = {101--118},
  doi          = {https://doi.org/10.1234/jem.2021.012},
  language     = {en},
}

@online{nasa2023,
  author = {National Aeronautics and Space Administration},
  title  = {Earth observatory data},
  url    = {https://example.org/earth-data},
  date   = {2023},
}

@book{chen2021,
  author    = {Chen, Wei},
  title     = {Materials at Small Scales},
  publisher = {Example Press},
  date      = {2019},
}
`;
  const EXAMPLE_TEX = 'As \\textcite{chen2021} found, the films grow slowly \\autocite{nasa2023, garcia2019}.';
  function node(tag, text, parent, className) {
    const element = document.createElement(tag);
    if (text !== undefined) element.textContent = text;
    if (className) element.className = className;
    if (parent) parent.append(element);
    return element;
  }
  const run_button = root.querySelector('[data-run]');
  // The shared states (ToolState in tools-highlight.js); plain text without it.
  const State = window.ToolState || {set: (r, s, state, c) => {
    s.textContent = typeof c === 'string' ? c : c ? c.title + '. ' + c.text : ''; }};
  const say = (text, state = '') => State.set(root, status, state, text, run_button);
  const fail = (title, text, href, link) => State.set(root, status, 'error', {title, text, href, link});
  const ZOTERO = 'citations.html#step-2-collect-and-cite-sources-with-zotero';
  const BY_HAND = 'citations.html#if-you-cant-use-zotero-paste-an-entry-by-hand';
  const AUTO_EXPORT = 'citations.html#set-it-and-forget-it';
  const plural = (n, one, many) => n + ' ' + (n === 1 ? one : many);
  function clearResults() { results.replaceChildren(); report = null; checked = null; }
  function clear(quiet) {
    revision++;
    bib.value = ''; preamble.value = ''; tex.value = '';
    files.value = ''; chapters = []; loaded = []; settings = ''; undo = null; fixed = false; changes = [];
    if (names) names.textContent = '';
    unusedBox.checked = false; everyBox.checked = false;
    clearResults();
    if (quiet === true) return;
    say('Cleared. Nothing was saved.');
    bib.focus();
  }
  async function read(chosen) {
    const version = ++revision;
    clearResults();
    const list = Array.from(chosen);
    if (!list.length) return;
    if (names) names.textContent = 'Chosen: ' + list.map(file => file.name).join(', ');
    if (list.reduce((sum, file) => sum + file.size, 0) > maxBytes) {
      fail('Too much to check at once', 'These files total more than 5 MB. Choose references.bib on its own, or fewer chapter files.');
      return;
    }
    const other = list.find(file => !/\.(bib|tex|bcf)$/i.test(file.name));
    if (other) {
      fail('Choose .bib, .tex, or .bcf files', other.name + ' cannot be read here; other file types are not checked. Export your references as a .bib file from your reference manager:',
           ZOTERO, 'Collect and cite sources with Zotero');
      return;
    }
    if (list.filter(file => /^metadata\.tex$/i.test(file.name)).length > 1) {
      fail('Two metadata.tex files', 'The citation-style setting is in one metadata.tex. Choose just one, from the thesis you are checking.');
      return;
    }
    if (list.filter(file => /^preamble\.tex$/i.test(file.name)).length > 1) {
      fail('Two preamble.tex files', 'The citation style is set in one preamble.tex. Choose just one, from the thesis you are checking.');
      return;
    }
    say('Reading files on your computer…', 'working');
    try {
      const read = await Promise.all(list.map(async file => ({name: file.name, text: await file.text()})));
      if (version !== revision) return;
      const bibs = read.filter(file => /\.bib$/i.test(file.name));
      const setup = read.find(file => /^preamble\.tex$/i.test(file.name));
      const meta = read.find(file => /^metadata\.tex$/i.test(file.name));
      const sources = read.filter(file => /\.(tex|bcf)$/i.test(file.name) && file !== setup && file !== meta);
      // Several .bib files share the box, each after a "% From the file" line.
      if (bibs.length) { bib.value = joinSources(bibs); loaded = bibs; undo = null; fixed = false; changes = []; }
      if (setup) preamble.value = setup.text;
      if (meta) settings = meta.text;
      if (sources.length) chapters = sources;
      say('Read ' + read.map(file => file.name).join(', ') + '. Choose Check references when ready.');
    } catch {
      if (version === revision) fail('A file could not be read', 'Open it in your editor, copy all of its text, and paste it in the box below.');
    }
  }
  function run() {
    if (State.busy && State.busy(run_button)) return;
    revision++;
    clearResults();
    if (!bib.value.trim()) {
      State.set(root, status, '', 'Paste references.bib in the box or choose your .bib file first.');
      bib.focus();
      return;
    }
    if (bib.value.length + preamble.value.length + tex.value.length > maxBytes) {
      fail('Too much to check at once', 'Paste less than 5 MB of text for one check: references.bib on its own, or fewer chapters.');
      return;
    }
    // A large file can take a moment: show the working state, then check.
    say('Checking references…', 'working');
    const version = revision;
    setTimeout(() => { if (version === revision) check(); }, 30);
  }
  function compute() {
    return checkReferences({bib: bib.value, preamble: preamble.value, metadata: settings,
      tex: [...chapters, ...(tex.value.trim() ? [{name: 'pasted chapter text', text: tex.value}] : [])],
      unused: unusedBox.checked, allEntries: everyBox.checked});
  }
  function summary(prefix = '') {
    const count = report.findings.length;
    return prefix + (count ? plural(count, 'point', 'points') + ' to review' : 'No problems found') +
      ' in ' + plural(report.entries, 'entry.', 'entries.') + ' Nothing was uploaded.';
  }
  // focus: where focus goes after the results are drawn (the heading by default).
  function check(prefix = '', focus) {
    report = compute();
    checked = bib.value;
    // No entries and nothing else to say: explain the format. Syntax or
    // citation findings still show below when there are any.
    if (!report.entries && report.findings.every(f => f.id === 'empty')) {
      report = null;
      fail('No entries found', 'The text has no entries that start with @, such as @book{key, ...}. Paste the whole references.bib file. How an entry looks:',
           BY_HAND, 'Paste an entry by hand');
      bib.focus();
      return;
    }
    draw();
    say(summary(prefix), 'done');
    (focus && focus() || results.querySelector('h2')).focus();
  }

  // Where a finding is, in words: "line 12", or "library.bib, line 3" when
  // several files share the box.
  function where(loc) {
    if (loc.file) return loc.file + ', line ' + loc.line;
    const source = sourceLine(checked, loc.line);
    return (source.name ? source.name + ', line ' : 'line ') + source.line;
  }
  // A control that selects the place in the box, so the student sees it.
  function jumpButton(loc, parent, text) {
    const button = node('button', text || where(loc), parent, 'bibcheck-line');
    button.type = 'button';
    button.setAttribute('aria-label', 'Show ' + where(loc) + ' in the box');
    button.addEventListener('click', () => jump(loc));
    return button;
  }
  function jump(loc) {
    if (bib.value !== checked) { say('The text changed. Choose Check references again to update the results.'); return; }
    select(bib, loc);
  }
  // Put the start of the place near the top of the box, then select it.
  function select(box, loc) {
    box.focus({preventScroll: true});
    box.setSelectionRange(loc.start, loc.start);
    box.scrollTop = Math.max(0, offsetTop(loc.start, box) - box.clientHeight / 4);
    box.setSelectionRange(loc.start, loc.end, 'backward');
    box.scrollIntoView({block: 'nearest'});
  }
  // The height of the text before offset, as the box wraps it: a hidden copy
  // with the same width and font.
  function offsetTop(offset, bib) {
    const style = getComputedStyle(bib), copy = document.createElement('div');
    for (const name of ['font', 'letterSpacing', 'lineHeight', 'tabSize', 'paddingTop', 'paddingRight', 'paddingLeft', 'borderLeftWidth', 'borderRightWidth', 'boxSizing'])
      copy.style[name] = style[name];
    Object.assign(copy.style, {position: 'absolute', visibility: 'hidden', whiteSpace: 'pre-wrap', overflowWrap: 'break-word', width: bib.clientWidth + 'px', borderStyle: 'solid', borderColor: 'transparent'});
    copy.textContent = bib.value.slice(0, offset) + '​';
    document.body.append(copy);
    // The last line is the one the place starts on; "normal" line height has no number.
    const height = copy.scrollHeight - (parseFloat(style.lineHeight) || parseFloat(style.fontSize) * 1.2);
    copy.remove();
    return height;
  }

  // One point: what and where, the fix with its guide section, and, when the
  // checker can make the change safely, the change itself with a button.
  function item(f, list, byEntry) {
    const li = node('li', undefined, list, 'bibcheck-item');
    const head = byEntry ? RULES.severities[f.severity] + ' — ' + f.field.replaceAll('|', ' or ')
                         : f.key + ' — ' + f.field.replaceAll('|', ' or ');   // journaltitle|journal reads as "journaltitle or journal"
    node('strong', head, li);
    if (f.line && !(byEntry && f.line === f.entry?.line && f.start === f.entry?.start)) {
      li.append(' (');
      if (f.file) li.append(where(f)); else jumpButton(f, li);
      li.append(')');
    }
    li.append(': ');
    node('span', f.fix + ' ', li);
    if (f.related) {
      li.append('Other entry: ');
      jumpButton(f.related, li);
      li.append('. ');
    }
    guideLink(f, li);
    if (f.edit) changeBox(f, [f], li);
  }
  function guideLink(f, parent) {
    node('a', f.guide, parent).href = f.href;
    parent.append('.');
  }
  // The field now and after the fix, and a button that makes the change(s).
  function changeBox(f, group, parent) {
    const edits = group.filter(g => g.edit), many = edits.length > 1;
    const change = node('div', undefined, parent, 'bibcheck-change');
    const now = node('p', undefined, change);
    node('span', many ? 'For example' : 'Now', now, 'bibcheck-change-label');
    node('code', f.edit.before, now);
    const after = node('p', undefined, change);
    node('span', 'After the fix', after, 'bibcheck-change-label');
    node('code', f.edit.after, after);
    const label = many ? 'Apply these ' + edits.length + ' fixes' : f.edit.label;
    const button = node('button', label, change, 'button button-secondary button-small');
    button.dataset.icon = 'check';
    button.type = 'button';
    button.setAttribute('data-fix', '');
    button.setAttribute('aria-label', label + ': ' + (many ? f.field : f.key + ', ' + f.field));
    button.addEventListener('click', () => fixOne(edits, (many ? plural(edits.length, 'entry', 'entries') : f.key) + ': ' + f.edit.label.toLowerCase(), button));
  }
  // The same point about several entries: one line with a count, the advice
  // once, and the entries behind a disclosure.
  function groupItem(group, list) {
    const f = group[0], li = node('li', undefined, list, 'bibcheck-item');
    const what = f.field === 'citation' ? ['citation', 'citations'] : ['entry', 'entries'];
    node('strong', plural(group.length, ...what) + ' — ' + f.field.replaceAll('|', ' or '), li);
    li.append(': ');
    node('span', f.fix + ' ', li);
    guideLink(f, li);
    const example = group.find(g => g.edit);
    if (example) changeBox(example, group, li);
    const more = node('details', undefined, li, 'bibcheck-keys');
    node('summary', 'Show the ' + plural(group.length, ...what), more);
    const keys = node('p', undefined, more);
    group.forEach((g, n) => {
      keys.append((n ? ', ' : '') + g.key + ' (');
      if (g.file) keys.append(where(g)); else jumpButton(g, keys);
      keys.append(')');
    });
  }

  function draw() {
    results.replaceChildren();
    const heading = node('h2', 'Reference check results', results);
    heading.tabIndex = -1;
    node('p', plural(report.entries, 'entry', 'entries') + '; style: ' + report.style + '. ' + report.coverage, results);
    consistency();
    if (report.styleSource === 'default') node('p', 'No metadata.tex or preamble.tex supplied, so only general numeric checks ran. The starter’s style is ieee: add metadata.tex for its checks.', results);
    if (report.styleSource === 'metadata') node('p', 'Style from the citation-style setting in metadata.tex.', results);
    if (report.ieee) {
      const p = node('p', 'IEEE checks follow the ', results);
      node('a', 'IEEE Reference Guide', p).href = report.ieee.url;
      p.append(' (' + report.ieee.version + '). OGE checks every reference against the official guide; these checks catch common problems, not all of them.');
    }
    if (!report.findings.length) node('p', 'Looks fine: these checks found no problems. Still compare the references in your PDF with your style guide.', results);
    const fixes = report.findings.filter(f => f.edit);
    if (fixes.length || fixed) {
      const bar = node('div', undefined, results, 'bibcheck-fixbar');
      if (fixes.length) {
        node('p', plural(fixes.length, 'point has a safe fix', 'points have a safe fix') +
          ', shown under the point. A fix changes only the text in the box, never the meaning or a key.', bar);
      }
      if (fixed && changes.length) {
        const list = node('details', undefined, bar, 'bibcheck-keys bibcheck-changes');
        list.setAttribute('data-changes', '');
        list.open = true;
        node('summary', 'Review the ' + plural(changes.length, 'change', 'changes'), list);
        const items = node('ul', undefined, list);
        for (const change of changes) {
          const li = node('li', undefined, items);
          node('strong', change.key, li);
          li.append(': ' + change.label + ': ');
          node('code', change.before, li);
          // A removed field has nothing to show after the change.
          if (change.after !== '(removed)') {
            li.append(' became ');
            node('code', change.after, li);
          }
        }
      }
      if (fixed) {
        const text = node('p', 'Your fixes are in the box. Download the corrected file and use it in place of the old one. If Zotero or another reference manager exports this file, make the same corrections there too, or the next export replaces them: ', bar);
        node('a', 'auto-export cautions', text).href = AUTO_EXPORT;
        text.append('.');
      }
      const actions = node('p', undefined, bar, 'tool-actions');
      if (fixes.length) {
        const all = node('button', fixes.length === 1 ? 'Apply the fix' : 'Apply all ' + fixes.length + ' fixes', actions, 'button button-secondary');
        all.dataset.icon = 'check';
        all.type = 'button';
        all.setAttribute('data-fix-all', '');
        all.addEventListener('click', fixAll);
      }
      if (fixed) {
        for (const file of downloads()) {
          const save = node('button', 'Download ' + file.name, actions, 'button button-secondary');
          save.dataset.icon = 'download';
          save.type = 'button';
          save.setAttribute('data-download', '');
          save.addEventListener('click', () => download(file));
        }
        const copy = node('button', 'Copy the corrected text', actions, 'button button-secondary');
        copy.dataset.icon = 'copy';
        copy.type = 'button';
        copy.setAttribute('data-copy', '');
        copy.addEventListener('click', copyText);
        if (undo !== null) {
          const back = node('button', 'Undo the fixes', actions, 'button button-secondary');
          back.dataset.icon = 'undo';
          back.type = 'button';
          back.setAttribute('data-undo', '');
          back.addEventListener('click', undoFixes);
        }
      }
    }
    if (report.findings.length > 1) {
      // Two ways to read the same points: by how serious, or entry by entry.
      const choice = node('fieldset', undefined, results, 'convert-options bibcheck-view');
      node('legend', 'Group the points', choice);
      for (const [value, text] of [['severity', 'By how serious'], ['entry', 'By entry']]) {
        const label = node('label', undefined, choice);
        const radio = node('input', undefined, label);
        radio.type = 'radio'; radio.name = 'bibcheck-view'; radio.value = value;
        radio.checked = view === value;
        radio.addEventListener('change', () => { view = value; groups(); });
        node('span', text, label);
      }
    }
    node('div', undefined, results).setAttribute('data-groups', '');
    groups();
  }
  function groups() {
    const box = results.querySelector('[data-groups]');
    box.replaceChildren();
    if (view === 'entry' && report.findings.length > 1) {
      const entries = new Map(), loose = [];
      for (const f of report.findings) {
        if (!f.entry) { loose.push(f); continue; }
        if (!entries.has(f.entry.start)) entries.set(f.entry.start, {entry: f.entry, key: f.key, findings: []});
        entries.get(f.entry.start).findings.push(f);
      }
      for (const group of [...entries.values()].sort((a, b) => a.entry.start - b.entry.start)) {
        const h = node('h3', group.key + ' ', box);
        h.append('(');
        jumpButton(group.entry, h);
        h.append(')');
        const list = node('ul', undefined, box);
        for (const f of group.findings) item(f, list, true);
      }
      if (loose.length) {
        node('h3', 'Not tied to one entry', box);
        const list = node('ul', undefined, box);
        for (const f of loose) item(f, list, false);
      }
      return;
    }
    for (const [severity, label] of Object.entries(RULES.severities)) {
      const findings = report.findings.filter(item => item.severity === severity);
      if (!findings.length) continue;
      node('h3', label + ' (' + findings.length + ')', box);
      const list = node('ul', undefined, box);
      for (const group of groupFindings(findings)) {
        if (group.length > 1) groupItem(group, list); else item(group[0], list, false);
      }
    }
  }
  // Counts that matter in any style; shown only when there is something to say.
  function consistency() {
    const c = report.consistency;
    const lines = [
      c.capsTitles && plural(c.capsTitles, 'title is', 'titles are') + ' in all capitals. Retype each with the capitals the source uses.',
      c.lowercaseJournals && plural(c.lowercaseJournals, 'journal name is', 'journal names are') + ' all lowercase. Check the capitals against the journal.',
      c.abbreviatedJournals && c.fullJournals && 'Journal names mix abbreviated (' + c.abbreviatedJournals + ') and full (' + c.fullJournals + ') forms. Use the one form your style asks for.',
      c.articles && c.articlesWithDoi + ' of ' + plural(c.articles, 'article has', 'articles have') + ' a DOI.'
    ].filter(Boolean);
    if (!lines.length) return;
    node('p', 'Consistency, whatever the style:', results, 'bibcheck-summary-title');
    const list = node('ul', undefined, results, 'bibcheck-summary');
    for (const line of lines) node('li', line, list);
  }

  // Fixes: apply to the box, then check again, since every later offset moves.
  function stale() {
    if (bib.value === checked) return false;
    say('The text changed. Choose Check references again before applying fixes.');
    return true;
  }
  function fixOne(edits, what, button) {
    if (stale()) return;
    const index = [...results.querySelectorAll('[data-fix]')].indexOf(button);
    if (undo === null) undo = bib.value;
    const result = applyFixes(bib.value, edits.map(g => g.edit));
    bib.value = result.text;
    record(result.done, edits);
    fixed = true;
    // Keep the student's place: the next fix button, else the fix bar.
    check('Fixed in ' + what + '. ', () => {
      const next = results.querySelectorAll('[data-fix]');
      return next[Math.min(index, next.length - 1)] || results.querySelector('[data-download]');
    });
  }
  function fixAll() {
    if (stale()) return;
    if (undo === null) undo = bib.value;
    let total = 0, current = report;
    // Overlapping fixes in one field wait for the next pass.
    for (let pass = 0; pass < 5; pass++) {
      const found = current.findings.filter(f => f.edit);
      const result = applyFixes(bib.value, found.map(f => f.edit));
      if (!result.applied) break;
      bib.value = result.text;
      record(result.done, found);
      total += result.applied;
      current = compute();
    }
    fixed = true;
    check('Applied ' + plural(total, 'fix', 'fixes') + '. ', () => results.querySelector('[data-download]'));
  }
  // Each change made, by entry, for the review list.
  function record(done, findings) {
    for (const edit of done) {
      const f = findings.find(g => g.edit === edit);
      changes.push({key: f ? f.key : '', label: edit.label, before: edit.before, after: edit.after});
    }
  }
  function undoFixes() {
    if (undo === null) return;
    bib.value = undo;
    undo = null; fixed = false; changes = [];
    check('Restored the text from before the fixes. ');
  }
  // One download per file: the box split at its "% From the file" lines, or
  // the one file read (references.bib when the text was pasted).
  function downloads() {
    const parts = splitSources(bib.value);
    if (parts.some(part => part.name)) {
      const original = name => loaded.find(file => file.name === name)?.text.replace(/\r\n?/g, '\n').replace(/\n*$/, '\n');
      return parts.filter(part => part.name && part.text !== original(part.name)).map(part => ({name: part.name, text: part.text}));
    }
    return [{name: loaded.length === 1 ? loaded[0].name : 'references.bib', text: bib.value}];
  }
  // Copy the box: the clipboard where the browser allows it, else select the
  // text so the student can copy it with the keyboard.
  async function copyText() {
    try {
      await navigator.clipboard.writeText(bib.value);
      say('Copied the corrected text. Paste it over the whole of references.bib in your editor, then compile and check the PDF.', 'done');
    } catch {
      bib.focus();
      bib.select();
      say('The text in the box is selected. Copy it with Ctrl+C (Cmd+C on a Mac) and paste it over references.bib.');
    }
  }
  function download(file) {
    try {
      const url = URL.createObjectURL(new Blob([file.text], {type: 'text/plain;charset=utf-8'}));
      const link = node('a', undefined, document.body);
      link.href = url; link.download = file.name; link.hidden = true;
      link.click();
      link.remove();
      setTimeout(() => URL.revokeObjectURL(url), 10000);
      say('Your browser is saving ' + file.name + ', usually to Downloads. Use it in place of the old file, then compile and check the PDF.', 'done');
    } catch {
      fail('The download did not start', 'Copy all of the text in the box instead and paste it into ' + file.name + ' in your editor.');
    }
  }

  files.addEventListener('change', () => read(files.files));
  const drop = root.querySelector('[data-drop]');
  if (State.dropZone) State.dropZone(drop, event => read(event.dataTransfer.files));
  else drop.addEventListener('drop', event => { event.preventDefault(); read(event.dataTransfer.files); });
  run_button.addEventListener('click', run);
  root.querySelector('[data-clear]').addEventListener('click', clear);
  root.querySelector('[data-example]').addEventListener('click', () => {
    clear(true);
    bib.value = EXAMPLE_BIB; tex.value = EXAMPLE_TEX;
    if (names) names.textContent = 'Example: three made-up entries and one sentence that cites them.';
    run();
  });
  if (location.hash === '#example') root.querySelector('[data-example]').click();   // from the Toolbox page
  // From guide search: #text=... carries a pasted entry in the address's
  // fragment, which the browser never sends. Read it once, then drop it.
  if (/^#text=/.test(location.hash)) {
    try { bib.value = decodeURIComponent(location.hash.slice(6)); } catch { bib.value = ''; }
    history.replaceState(null, '', location.pathname + location.search);
    if (bib.value) run();
  }
  for (const input of [bib, preamble, tex, unusedBox, everyBox]) {
    input.addEventListener('input', () => {
      revision++;
      // Typing makes the undo point stale; the download stays available.
      if (input === bib) undo = null;
      clearResults();
      say('Input changed. Choose Check references again to update the results.');
    });
  }

  // The second input: a reference list copied from a PDF or a Word
  // document, for anyone without a .bib file. Text heuristics (list.js);
  // the results name each entry by its number, with a copyable checklist.
  const bibPanel = root.querySelector('[data-bib-input]'), listPanel = root.querySelector('[data-list-input]');
  const list = root.querySelector('[data-list]'), listRun = root.querySelector('[data-list-run]');
  let listReport = null, listChecked = null;
  const EXAMPLE_LIST = `REFERENCES
[1] A. Kumar, B. Singh, C. Wong, D. Ruiz, E. Okoye, F. Haas, and G. Ivanova, “Deep
learning for example sensing,” IEEE Transactions on Geoscience and Remote Sens-
ing, vol. 58, no. 4, pp. 2101–2115, April 2020.
[2] W. Chen and A. Patel, “Thin-film growth at low temperature,” J. Example Mater.,
vol. 12, no. 2, pp. 101–118, Mar. 2021, doi: https://doi.org/10.5555/jem.2021.012.
[3] M. Garcia and J. Lee, “Learning to Grasp Unknown Objects With a Soft Gripper,” in
Proceedings of the International Conference on Example Robotics, Boston, MA, 2019,
pp. 101–108.
[4] National Aeronautics and Space Administration. “Earth observatory data.” [Online].
Available: https://example.org/earth-observatory/data
12
[5] H. Kim, “Graph methods for sparse sensing,” arXiv preprint arXiv:2001.01234, 2020.
[6] J. Smith, Introduction to Example Systems, 3rd ed. Example Press, 2018.
`;
  const listStyle = () => root.querySelector('input[name=bibcheck-list-style]:checked')?.value || 'ieee';
  function setMode(mode, quiet) {
    bibPanel.hidden = mode !== 'bib';
    listPanel.hidden = mode === 'bib';
    revision++;
    clearResults();
    listReport = null;
    if (!quiet) State.set(root, status, '', '');
  }
  for (const radio of root.querySelectorAll('input[name=bibcheck-mode]')) radio.addEventListener('change', () => setMode(radio.value));
  function runList() {
    if (State.busy && State.busy(listRun)) return;
    revision++;
    clearResults();
    listReport = null;
    if (!list.value.trim()) {
      State.set(root, status, '', 'Paste your reference list in the box first, from the first reference to the last.');
      list.focus();
      return;
    }
    if (list.value.length > maxBytes) {
      fail('Too much to check at once', 'Paste less than 5 MB of text: the reference list on its own.');
      return;
    }
    State.set(root, status, 'working', 'Checking the list…', listRun);
    const version = revision;
    setTimeout(() => { if (version === revision) checkPasted(); }, 30);
  }
  function listSummary() {
    const r = listReport, n = r.entries.length, whole = r.findings.some(f => f.entry === null);
    if (!r.findings.length) return 'No problems found in ' + plural(n, 'reference', 'references') + '.';
    const top = r.common[0];
    return (r.flagged ? r.flagged + ' of ' + plural(n, 'reference needs', 'references need') + ' a look' : 'The list as a whole needs a look') +
      (whole && r.flagged ? ', and so does the list as a whole' : '') + (top.count > 1 ? '; most common: ' + top.many + ' (' + top.count + ').' : '.');
  }
  function checkPasted() {
    listReport = checkList(list.value, {style: listStyle()});
    listChecked = list.value;
    if (!listReport.entries.length) {
      listReport = null;
      fail('No references found', 'Paste the reference list as text, from the first reference to the last. A list numbered [1], [2], ... works best. What the check reads:',
           '#paste-a-reference-list', 'Paste a reference list');
      list.focus();
      return;
    }
    drawList();
    State.set(root, status, 'done', listSummary() + ' Nothing was uploaded.', listRun);
    results.querySelector('h2').focus();
  }
  const preview = text => text.length > 60 ? text.slice(0, 60).replace(/\s+\S*$/, '') + '…' : text;
  function listItem(f, parent) {
    const li = node('li', undefined, parent, 'bibcheck-item');
    node('strong', f.title, li);
    li.append(': ');
    node('span', f.fix, li);
    if (!f.before && !f.after) return;
    const change = node('div', undefined, li, 'bibcheck-change');
    if (f.before) {
      const now = node('p', undefined, change);
      node('span', f.after ? 'Now' : 'In the list', now, 'bibcheck-change-label');
      node('code', f.before, now);
    }
    if (f.after) {
      const after = node('p', undefined, change);
      node('span', 'Suggested', after, 'bibcheck-change-label');
      node('code', f.after, after);
    }
  }
  function drawList() {
    const r = listReport;
    results.replaceChildren();
    const heading = node('h2', 'Reference list results', results);
    heading.tabIndex = -1;
    const first = r.entries[0].label, last = r.entries.at(-1).label;
    node('p', 'Read ' + plural(r.entries.length, 'reference', 'references') + (r.form ? ', ' + first + ' to ' + last : '') + '. ' + listSummary(), results);
    if (!r.form) {
      node('p', 'No numbers such as [1] were found at the start of the references, so each ' + (r.paragraphs ? 'paragraph' : 'line') +
        ' counts as one reference. If that split them wrongly, paste the list with its numbers.', results);
    }
    if (r.skipped.length) node('p', 'Left out, before the first number: “' + preview(r.skipped.join(' ')) + '”', results);
    const note = node('p', undefined, results);
    if (r.ieee) {
      note.append('IEEE checks follow the ');
      node('a', 'IEEE Reference Guide', note).href = r.ieee.url;
      note.append(' (' + r.ieee.version + '). OGE checks every reference against the official guide. This page reads the pasted text only, so it can miss a problem or flag a reference that is right; points that start with Check are the least certain. ');
    } else {
      note.append('Only the checks for every style ran: an access date for each URL (OGE manual §3.4 p. 34), the numbering, and references listed twice. ');
    }
    note.append((r.ieee ? RULES.list.notChecked : RULES.list.notCheckedOther) + ' ');
    node('a', 'What the check reads', note).href = '#paste-a-reference-list';
    note.append('.');
    if (!r.findings.length) {
      node('p', 'Looks fine: these checks found nothing to flag. Still compare a few references with your style’s official guide.', results);
      return;
    }
    const actions = node('p', undefined, results, 'tool-actions');
    const copy = node('button', 'Copy as checklist', actions, 'button button-secondary');
    copy.dataset.icon = 'copy';
    copy.type = 'button';
    copy.setAttribute('data-list-copy', '');
    copy.addEventListener('click', copyChecklist);
    const whole = r.findings.filter(f => f.entry === null);
    if (whole.length) {
      node('h3', 'The whole list', results);
      const ul = node('ul', undefined, results);
      for (const f of whole) listItem(f, ul);
    }
    for (const entry of r.entries.filter(e => e.findings.length)) {
      const h = node('h3', undefined, results);
      const button = node('button', entry.label, h, 'bibcheck-line');
      button.type = 'button';
      button.setAttribute('aria-label', 'Show ' + entry.label + ' in the box');
      button.addEventListener('click', () => {
        if (list.value !== listChecked) { State.set(root, status, '', 'The text changed. Choose Check the list again to update the results.'); return; }
        select(list, entry);
      });
      h.append(' ' + preview(entry.text));
      const ul = node('ul', undefined, results);
      for (const f of entry.findings) listItem(f, ul);
    }
  }
  // The checklist on the clipboard, or shown and selected for the keyboard.
  async function copyChecklist() {
    const text = checklist(listReport), count = listReport.findings.length;
    try {
      await navigator.clipboard.writeText(text);
      State.set(root, status, 'done', 'Copied a checklist of ' + plural(count, 'point', 'points') + '. Paste it into a note and tick off each point as you fix it in your document.');
    } catch {
      let box = results.querySelector('[data-list-checklist]');
      if (!box) {
        box = node('pre', text, undefined, 'tool-output');
        box.tabIndex = 0;
        box.setAttribute('data-list-checklist', '');
        box.setAttribute('aria-label', 'Checklist');
        results.querySelector('[data-list-copy]').parentElement.after(box);
      }
      box.focus();
      const range = document.createRange();
      range.selectNodeContents(box);
      getSelection().removeAllRanges();
      getSelection().addRange(range);
      State.set(root, status, '', 'The checklist is selected below. Copy it with Ctrl+C (Cmd+C on a Mac).');
    }
  }
  listRun.addEventListener('click', runList);
  root.querySelector('[data-list-clear]').addEventListener('click', () => {
    revision++;
    list.value = '';
    clearResults();
    listReport = null;
    State.set(root, status, '', 'Cleared. Nothing was saved.');
    list.focus();
  });
  root.querySelector('[data-list-example]').addEventListener('click', () => {
    list.value = EXAMPLE_LIST;
    root.querySelector('input[name=bibcheck-list-style][value=ieee]').checked = true;
    runList();
  });
  for (const input of [list, ...root.querySelectorAll('input[name=bibcheck-list-style]')]) {
    input.addEventListener(input === list ? 'input' : 'change', () => {
      revision++;
      clearResults();
      listReport = null;
      if (list.value.trim()) State.set(root, status, '', 'Input changed. Choose Check the list again to update the results.');
    });
  }
  // From another page: check-references.html#paste opens the second input.
  if (location.hash === '#paste') {
    root.querySelector('input[name=bibcheck-mode][value=list]').checked = true;
    setMode('list', true);
  }
  root.hidden = false;
  const nojs = document.querySelector('[data-bibcheck-nojs]');
  if (nojs) nojs.hidden = true;
}

})().catch(() => { /* Keep the checklist visible if the optional checker cannot load. */ });
