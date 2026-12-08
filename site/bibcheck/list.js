/* A pasted reference list: text copied from a PDF or a Word document, split
 * into numbered entries and checked with text heuristics. No DOM, storage,
 * network, or file access. Messages and word lists live in RULES (core.js:
 * RULES.list, the list* rows of RULES.checks, and RULES.ieee.words for
 * abbreviations). A check runs only when its pattern is clear; anything
 * unsure is phrased "Check:" (severity advice), and an entry whose kind is
 * unclear gets only the checks that do not depend on its kind.
 */
import {RULES, abbreviateName} from './core.js';

const LIGATURES = {'\uFB00': 'ff', '\uFB01': 'fi', '\uFB02': 'fl', '\uFB03': 'ffi', '\uFB04': 'ffl', '\uFB05': 'st', '\uFB06': 'st'};
const URL = /\bhttps?:\/\/[^\s<>]+|\bwww\.[^\s<>]+/gi;
const DOI_LINK = /https?:\/\/(?:dx\.)?doi\.org\/(10\.\d{4,9}\/[^\s<>]+?)(?=[.,;]?(?:\s|$))/i;
const MONTH = '(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\\.?';
const LABELS = {
  bracket: /^\[(\d{1,4})\](?:\s+|$|(?=\S))/,
  dot: /^(\d{1,4})\.(?:\s+|$)/,
  paren: /^\(?(\d{1,4})\)(?:\s+|$)/
};
const LABEL_TEXT = {bracket: n => '[' + n + ']', dot: n => n + '.', paren: n => n + ')'};

// One line of the paste, cleaned: ligatures, odd spaces, zero-width marks.
// Soft hyphens inside a line go; one at the end marks a split word.
function clean(text) {
  return text.replace(/[\uFB00-\uFB06]/g, c => LIGATURES[c])
    .replace(/[\u200B-\u200D\u2060\uFEFF]/g, '')
    .replace(/[\t\u00A0\u2000-\u200A\u202F\u205F\u3000]/g, ' ')
    .replace(/ {2,}/g, ' ').trim()
    .replace(/\u00AD(?=.)/g, '');
}

// Lines with their place in the original text, so an entry can be selected.
function lines(text) {
  const out = [], pattern = /\r\n|[\n\r\f\v\u2028\u2029]/g;
  let start = 0, m;
  while ((m = pattern.exec(text))) {
    out.push({text: clean(text.slice(start, m.index)), start, end: m.index});
    start = m.index + m[0].length;
  }
  out.push({text: clean(text.slice(start)), start, end: text.length});
  return out;
}

const skipLine = (text, rules) => new RegExp(rules.list.pageNumber).test(text) || new RegExp(rules.list.heads, 'i').test(text);
const lastToken = text => text.split(' ').at(-1) || '';
const urlLike = token => /^(?:https?:\/\/|www\.|10\.\d{4,9}\/)\S*$/i.test(token);

// Join the lines of one entry as one paragraph: a soft hyphen or a hyphen
// splitting a known word joins without it; a hyphen elsewhere stays (it may
// belong to a compound such as thin-film); a broken URL or page range
// joins without a space.
function joinLines(parts, rules) {
  let text = '';
  for (const part of parts) {
    if (!text) { text = part; continue; }
    const first = part.split(' ')[0];
    if (text.endsWith('\u00AD')) { text = text.slice(0, -1) + part; continue; }
    if (urlLike(lastToken(text)) && !/[)\]]$/.test(lastToken(text)) && /[\/.\-_=?&%#\d]/.test(first) &&
        /^[\w\-.~%\/?#=&+:;@!$*,]+$/.test(first) && !/^(?:Accessed|Retrieved|visited|accessed|Available)\b/.test(first)) {
      text += part;
      continue;
    }
    const split = /(\p{L}+)-$/u.exec(text);
    if (split && /^\p{Ll}/u.test(part)) {
      const word = (split[1] + /^\p{L}+/u.exec(part)[0]).toLowerCase();
      text = known(word, rules) ? text.slice(0, -1) + part : text + part;
      continue;
    }
    if (/\d[–—-]$/.test(text) && /^\d/.test(part)) { text += part; continue; }
    text += ' ' + part;
  }
  return text.replace(/\u00AD$/, '');
}
const COMMON = new Set(['information', 'international', 'conference', 'proceedings', 'transactions', 'communications', 'engineering',
  'electronics', 'processing', 'networks', 'systems', 'learning', 'available', 'accessed', 'computing', 'intelligence', 'technology',
  'applications', 'measurement', 'materials', 'symposium', 'university', 'automation', 'robotics', 'dissertation']);
const known = (word, rules) => COMMON.has(word) || Boolean(rules.ieee.words[word]) || rules.monthNames.includes(word);

// Entries: numbered by [1], 1., or 1) at the start of a line; without
// numbers, one per paragraph when blank lines part them, else one per line.
export function splitList(text, rules = RULES) {
  const all = lines(String(text || ''));
  const counts = {};
  for (const [form, pattern] of Object.entries(LABELS)) counts[form] = all.filter(l => pattern.test(l.text)).length;
  const form = Object.keys(LABELS).filter(f => counts[f] >= 2).sort((a, b) => counts[b] - counts[a])[0] || (counts.bracket ? 'bracket' : null);
  const paragraphs = !form && all.some((l, i) => !l.text && all.slice(0, i).some(k => k.text) && all.slice(i).some(k => k.text));
  const entries = [], skipped = [];
  let current = null, last = 0;
  const close = () => { if (current && current.parts.length) entries.push(current); current = null; };
  for (const line of all) {
    if (!line.text) { if (paragraphs) close(); continue; }
    const m = form && LABELS[form].exec(line.text);
    const n = m && Number(m[1]);
    // 1. and 1) also start sentences and years: accept them only near the
    // expected next number, before a name or a quotation mark.
    const label = m && (form === 'bracket' || (n >= 1 && (last ? n <= last + 3 : n < 1000) && /^(?:[\p{L}“"‘'(]|$)/u.test(line.text.slice(m[0].length))));
    if (label) {
      close();
      current = {number: n, label: LABEL_TEXT[form](n), parts: [], start: line.start, end: line.end};
      const rest = line.text.slice(m[0].length).trim();
      if (rest) current.parts.push(rest);
      last = n;
      continue;
    }
    if (skipLine(line.text, rules)) continue;
    if (form && !current) { skipped.push(line.text); continue; }
    if (!current) current = {number: null, label: '', parts: [], start: line.start, end: line.end};
    current.parts.push(line.text);
    current.end = line.end;
    if (!form && !paragraphs) close();
  }
  close();
  entries.forEach((e, i) => {
    e.index = i;
    e.text = joinLines(e.parts, rules);
    if (!e.label) e.label = '#' + (i + 1);
    delete e.parts;
  });
  return {entries, form, skipped, paragraphs};
}

// The quoted title of an article or paper, its place, and what follows it.
function quoted(text) {
  const m = /[“"]([^”"]{3,}?)[”"]/.exec(text);
  if (!m) return null;
  const title = m[1].replace(/[,.]\s*$/, '').trim();
  return {title, start: m.index, end: m.index + m[0].length, before: text.slice(0, m.index), after: text.slice(m.index + m[0].length).replace(/^[\s,.]+/, '')};
}

const stripLinks = text => text.replace(URL, ' ').replace(/\bdoi:?\s*10\.\d{4,9}\/\S+/gi, ' ');

// What kind of reference this looks like; unknown when unclear.
function classify(text, q, rules) {
  const L = rules.list;
  const bare = stripLinks(q ? q.before + ' ' + q.after : text);
  if (new RegExp(L.otherTypes, 'i').test(bare)) return 'other';
  if (q) {
    const after = q.after;
    if (/^in\s/i.test(after) || /^presented at\b/i.test(after)) {
      return new RegExp(L.conferenceWords, 'i').test(after.split(/,\s*(?:\d{4}\b|pp?\.)/)[0]) || /^presented at\b/i.test(after) ? 'conference' : 'chapter';
    }
    if (/\barxiv\b|\bCoRR\b/i.test(after) && !/\bvol\.\s*\d+\s*,\s*no\./i.test(after)) return 'preprint';
    if (/^[\p{Lu}]/u.test(after) && /\b(?:vol\.\s*\d|no\.\s*\d|pp?\.\s*\d|Art\.\s*no\.)/i.test(after)) return 'journal';
    if (text.match(URL)?.some(u => !DOI_LINK.test(u)) || /\[Online\]|\bAccessed\b/i.test(text)) return 'website';
    return 'unknown';
  }
  if (/\barxiv\b/i.test(text)) return 'preprint';
  if (/\b\d+(?:st|nd|rd|th)\s+ed\.|\bEds?\.,?\s/.test(bare) || new RegExp(L.bookPublisher).test(bare)) return 'book';
  if (text.match(URL)?.some(u => !DOI_LINK.test(u))) return 'website';
  return 'unknown';
}

// Authors before the quoted title, when they look like IEEE names (initials
// first, or an organization). null when the form is unclear.
function authors(before) {
  const text = before.replace(/[,.\s]+$/, '').trim();
  if (!text) return null;
  const etAl = /\bet\.?\s*al\b\.?/i.exec(text);
  const names = (etAl ? text.slice(0, etAl.index) : text).split(/\s*,\s*(?:and\s+)?|\s+and\s+|\s*&\s*/).map(s => s.trim()).filter(Boolean);
  const initialsFirst = names.filter(n => /^(?:\p{Lu}[\p{Ll}]?\.\s?-?\s?)+\s*\p{Lu}/u.test(n)).length;
  return {names, etAl: Boolean(etAl), ieee: names.length > 0 && initialsFirst / names.length >= 0.8};
}

// The journal name after the title: up to vol., no., pp., a month, or a year.
function journalName(after) {
  const m = new RegExp('^(.+?),\\s*(?:vol\\.|no\\.|pp?\\.|Art\\.\\s*no|' + MONTH + '\\s|\\d{4}\\b|doi\\b|early access|to be published|in press)', 'i').exec(after);
  const name = m ? m[1].trim() : '';
  return name && name.split(/\s+/).length <= 15 && !/[“”"]/.test(name) ? name : '';
}

// The conference name after "in": to its acronym in parentheses, else to
// the first comma.
function conferenceName(after) {
  const text = after.replace(/^in\s+/i, '');
  const name = (/^[^,]*?\([^()]{2,30}\)/.exec(text) || /^[^,]*/.exec(text))[0];
  return {name: name.trim(), rest: text.slice(name.length)};
}

function monthShort(index, rules) { return rules.list.ieeeMonths[index]; }

// Most words of a quoted title start with a capital: Title Case. Acronyms,
// words with inner capitals, short words, the first word, and the word
// after a colon do not count.
function titleCase(title) {
  let counted = 0, capitals = 0, after = true;
  for (const raw of title.split(/\s+/)) {
    const word = raw.replace(/^[^\p{L}]+|[^\p{L}]+$/gu, '').split('-')[0];
    const first = after;
    after = /[:?!.]$/.test(raw);
    if (first || word.length < 4) continue;
    if (/^\p{Lu}[\p{Lu}\d]+$/u.test(word) || /.\p{Lu}/u.test(word)) continue;
    counted++;
    if (/^\p{Lu}/u.test(word)) capitals++;
  }
  return counted >= 4 && capitals / counted >= 0.8;
}

export function checkList(text, {style = 'ieee'} = {}, rules = RULES) {
  const split = splitList(text, rules), ieee = style === 'ieee', L = rules.list;
  const findings = [], titles = new Map();
  const make = (id, entry, detail = '', suggest = null) => {
    const rule = rules.checks[id], [href, guide] = rules.guides[rule.guide];
    const f = {id, severity: rule.severity, title: rule.title.replaceAll('{detail}', detail), many: rule.many,
      fix: rule.fix.replaceAll('{detail}', detail), href, guide, entry: entry ? entry.index : null};
    if (suggest) Object.assign(f, suggest);
    findings.push(f);
    if (entry) entry.findings.push(f);
    return f;
  };
  const {entries, form} = split;
  if (form && form !== 'bracket' && ieee) make('listNumberForm', null);
  if (!form && ieee && entries.length >= 2) make('listUnnumbered', null);
  let previous = null;
  for (const entry of entries) {
    entry.findings = [];
    const t = entry.text, q = quoted(t), type = classify(t, q, rules);
    entry.type = type;
    // Numbering, in every style.
    if (form && previous) {
      // In messages: [3] in brackets, else number 3.
      const label = form === 'bracket' ? LABEL_TEXT.bracket : n => 'number ' + n;
      if (entry.number === previous.number) make('listRepeatNumber', entry, label(entry.number));
      else if (entry.number < previous.number) make('listOrder', entry, label(entry.number) + ' comes after ' + label(previous.number));
      else if (entry.number > previous.number + 1) {
        const gap = entry.number - previous.number - 1;
        make('listGap', entry, gap === 1 ? label(previous.number + 1) : label(previous.number + 1) + ' to ' + label(entry.number - 1));
      }
    }
    if (form) previous = entry;
    // The same title twice, in every style.
    const key = (q ? q.title : t).normalize('NFKD').replace(/[^\p{L}\p{N}]/gu, '').toLowerCase();
    if (key.length >= 20) {
      if (titles.has(key)) make('listRepeat', entry, titles.get(key).label);
      else titles.set(key, entry);
    }
    // Links and DOIs.
    const urls = (t.match(URL) || []).map(u => u.replace(/[.,;]+$/, ''));
    const doiLink = DOI_LINK.exec(t);
    const hasDoi = Boolean(doiLink) || /\bdoi:?\s*10\.\d{4,9}\//i.test(t);
    const webUrls = urls.filter(u => !DOI_LINK.test(u + ' '));
    const urlNextToDoi = ieee && hasDoi && webUrls.length && ['journal', 'conference'].includes(type);
    if (urlNextToDoi) make('listUrlDoi', entry, '', {before: webUrls[0]});
    // Access dates: every URL needs one (manual §3.4 p. 34), whatever the style.
    if (webUrls.length && !urlNextToDoi) {
      const word = new RegExp(L.accessWords, 'i').exec(t);
      if (!word) make('listAccess', entry, ieee ? ' IEEE writes it as Accessed: Jan. 5, 2024. [Online]. Available: and the URL (IEEE Reference Guide: Websites).' : '');
      else if (ieee && !/\bAccessed\b/.test(t)) {
        const before = /\b(?:accessed|visited on|retrieved|viewed|consulted)\b:?/i.exec(t)[0];
        make('listAccessWord', entry, '', /^accessed:?$/i.test(before) ? {before, after: 'Accessed:'} : {before});
      }
    }
    if (!ieee) continue;
    if (doiLink) {
      const online = new RegExp('(?:\\[Online\\]\\.?\\s*)?(?:Available:?\\s*)?(?:doi:?\\s*)?' + doiLink[0].replace(/[.*+?^${}()|[\]\\\/]/g, '\\$&'), 'i').exec(t);
      make('listDoiUrl', entry, '', {before: online[0], after: 'doi: ' + doiLink[1]});
    }
    const doiCaps = /\bDOI:\s*(10\.\d{4,9}\/\S+?)(?=[.,;]?(?:\s|$))/.exec(t);
    if (doiCaps) make('listDoiCase', entry, '', {before: doiCaps[0], after: 'doi: ' + doiCaps[1]});
    // Authors and et al.
    const etAlForm = /\bet\.\s*al\b\.?|\bet\s+al\b(?!\.)|\bet\s+al\.\./.exec(q ? q.before : t.slice(0, 200));
    if (etAlForm) make('listEtAlDot', entry, '', {before: etAlForm[0], after: 'et al.'});
    const people = q && authors(q.before);
    if (people && people.ieee) {
      if (people.etAl && people.names.length > 1) make('listEtAlNames', entry, '', {before: q.before.replace(/[,\s]+$/, ''), after: people.names[0] + ' et al.'});
      else if (!people.etAl && people.names.length > 6) make('listEtAl', entry, String(people.names.length), {after: people.names[0] + ' et al.'});
    }
    // Dates, outside the title, links, and DOIs.
    const outside = stripLinks(q ? t.slice(0, q.start) + ' ' + t.slice(q.end) : t);
    const spelled = new RegExp('\\b(' + L.spelledOut.join('|') + ')\\b(?=\\.?\\s+(?:\\d{1,2}(?:\\s*[–-]\\s*\\d{1,2})?,\\s*)?\\d{4}\\b|\\s+\\d{1,2},)', 'i').exec(outside);
    if (spelled) {
      const index = rules.monthNames.indexOf(spelled[1].toLowerCase());
      make('listMonth', entry, '', {before: spelled[1], after: monthShort(index, rules)});
    } else {
      const bare = /\b(Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\b(?!\.)(?=\s+(?:\d{1,2},\s*)?\d{4}\b)/.exec(outside);
      const sept = /\bSept\.?(?=\s+(?:\d{1,2},\s*)?\d{4}\b)/.exec(outside);
      if (bare) make('listMonth', entry, '', {before: bare[1], after: bare[1] + '.'});
      else if (sept) make('listMonth', entry, '', {before: sept[0], after: 'Sep.'});
    }
    const iso = /\b(\d{4})-(\d{2})-(\d{2})\b/.exec(outside);
    const slash = /\b(\d{1,2})\/(\d{1,2})\/(\d{4})\b/.exec(outside);
    if (iso && Number(iso[2]) >= 1 && Number(iso[2]) <= 12 && Number(iso[3]) >= 1 && Number(iso[3]) <= 31) {
      make('listNumericDate', entry, '', {before: iso[0], after: monthShort(Number(iso[2]) - 1, rules) + ' ' + Number(iso[3]) + ', ' + iso[1]});
    } else if (slash) make('listNumericDate', entry, '', {before: slash[0]});
    const hasMonth = new RegExp('\\b' + MONTH + '\\s+(?:\\d{1,2}(?:\\s*[–-]\\s*\\d{1,2})?,\\s*)?\\d{4}\\b|\\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\\.?[/–-](?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)', 'i').test(outside) || iso || slash;
    // Titles: sentence case.
    if (q && type !== 'chapter' && titleCase(q.title)) make('listTitleCase', entry, '', {before: q.title});
    // Journal articles.
    if (type === 'journal') {
      const name = journalName(q.after);
      const short = name && abbreviateName(name, rules);
      if (short && short.changed.length && short.text !== name) make('listJournal', entry, '', {before: name, after: short.text});
      if (!hasMonth) make('listNoMonth', entry);
    }
    // Conference papers.
    if (type === 'conference') {
      const {name, rest} = conferenceName(q.after);
      const short = !/^presented at\b/i.test(q.after) && abbreviateName(name, rules);
      if (short && short.changed.length && short.text !== name) make('listConference', entry, '', {before: name, after: short.text});
      const tail = stripLinks(rest);
      const known = L.publishers.slice().sort((a, b) => b.length - a.length);
      const colon = new RegExp(':\\s*(' + known.concat(L.sponsors).map(p => p.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|') + ')(?=[,.]|\\s|$)').exec(tail);
      const segments = tail.split(/,\s*/).map(s => s.trim().replace(/\.$/, ''));
      const named = colon ? colon[1] : segments.find(s => known.includes(s));
      if (named) make('listPublisher', entry, named, {before: named});
      else {
        const sponsor = segments.find(s => L.sponsors.includes(s));
        if (sponsor) make('listSponsor', entry, sponsor, {before: sponsor});
      }
      const series = /\bser\.\s+[A-Za-z][\w&-]*(?:\s+[A-Za-z][\w&-]*)?\s*['’]\s?\d{2}\b/.exec(t);
      if (series) make('listSeries', entry, '', {before: series[0]});
    }
    // Books (and chapters in books): the publisher's city.
    if (type === 'book' || type === 'chapter') {
      const body = stripLinks(t).replace(/\bAccessed:?[^.]*\.?/i, '');
      const colon = body.lastIndexOf(': ');
      const place = colon > 0 && /(?:^|[.,]\s|\bed\.\s|Eds?\.,?\s)(\p{Lu}[\p{L}.'’-]*(?:\s+\p{Lu}[\p{L}.'’-]*){0,2})(?:,\s*\p{Lu}[\p{L}.'’-]*(?:\s+\p{Lu}[\p{L}.'’-]*){0,2}){0,2}$/u.test(body.slice(0, colon));
      if (!place && (type === 'book' || new RegExp(L.bookPublisher).test(q ? q.after : t))) make('listLocation', entry);
    }
    // A U.S. state without USA, in a book's or a conference's place.
    if (['book', 'chapter', 'conference', 'other'].includes(type)) {
      const states = rules.ieee.usStates.split(' ');
      const pattern = new RegExp('(\\p{Lu}[\\p{L}.\'’-]*(?:\\s+\\p{Lu}[\\p{L}.\'’-]*){0,2}),\\s*([A-Z]{2})(?=\\s*:|,\\s*(?:\\d{4}\\b|' + MONTH + '\\s))', 'gu');
      for (const m of stripLinks(t).matchAll(pattern)) {
        if (states.includes(m[2])) { make('listUsa', entry, '', {before: m[0], after: m[0] + ', USA'}); break; }
      }
    }
    // Preprints.
    const scholar = /\barXiv\s+preprint\s+arXiv:\s*(\d{4}\.\d{4,5}(?:v\d+)?|[a-z-]+\/\d{7})/i.exec(t) ||
      /\b(?:CoRR|arXiv),\s*vol\.\s*abs\/(\d{4}\.\d{4,5}(?:v\d+)?)/i.exec(t) ||
      /\barXiv e-prints,\s*(?:p\.\s*)?arXiv:\s*(\d{4}\.\d{4,5}(?:v\d+)?)/i.exec(t);
    if (scholar && type !== 'journal' && type !== 'conference') {
      const year = /\b(19|20)\d{2}\b/.exec(t.slice(scholar.index + scholar[0].length)) || /\b(19|20)\d{2}\b/.exec(t.slice(q ? q.end : 0));
      const before = year && t.slice(scholar.index, scholar.index + scholar[0].length) + (/^,\s*/.test(t.slice(scholar.index + scholar[0].length)) && t.slice(scholar.index + scholar[0].length).replace(/^,\s*/, '').startsWith(year[0]) ? ', ' + year[0] : '');
      make('listPreprint', entry, '', year && before.endsWith(year[0]) ? {before, after: year[0] + ', arXiv:' + scholar[1]} : {before: scholar[0]});
    }
    if (['journal', 'conference'].includes(type)) {
      const note = /\[Online\]\.?\s*Available:?\s*(?:https?:\/\/)?(?:www\.)?arxiv\.org\S*|\barXiv:\s*\d{4}\.\d{4,5}(?:v\d+)?|\bfirst published\b[^.]*|\barXiv preprint\b|\bpreprint\b/i.exec(q ? t.slice(0, q.start) + ' ' + t.slice(q.end) : t);
      if (note) make('listArxivNote', entry, '', {before: note[0]});
      // A single long number after pp.: an article number.
      const pages = /\bpp?\.\s*(\d{5,7}|\d{1,3}(?:[ \u2009]\d{3})+)(?!\s*[–—-]\s*\d)(?=[,.;\s]|$)/.exec(t);
      if (pages && !/\bArt\.\s*no\./i.test(t)) make('listArticleNumber', entry, '', {before: pages[0], after: 'Art. no. ' + pages[1].replace(/\s/g, '')});
    }
  }
  // Points in reading order: numbering first, then by where they are.
  const NUMBERING = ['listGap', 'listRepeatNumber', 'listOrder'];
  for (const entry of entries) {
    const at = f => NUMBERING.includes(f.id) ? -1 : f.id === 'listEtAl' ? 0 : f.before && entry.text.indexOf(f.before) >= 0 ? entry.text.indexOf(f.before) : entry.text.length;
    entry.findings.sort((a, b) => at(a) - at(b));
  }
  findings.splice(0, findings.length, ...findings.filter(f => f.entry === null), ...entries.flatMap(e => e.findings));
  const flagged = entries.filter(e => e.findings.length).length;
  return {style, form, entries, findings, skipped: split.skipped, paragraphs: split.paragraphs, flagged, ieee: ieee ? {url: rules.ieee.url, version: rules.ieee.version} : null,
    common: commonPoints(findings), notChecked: L.notChecked};
}

// The points that come up most, by how many entries have them.
function commonPoints(findings) {
  const counts = new Map();
  for (const f of findings) {
    if (!counts.has(f.many)) counts.set(f.many, new Set());
    counts.get(f.many).add(f.entry === null ? 'list' : f.entry);
  }
  return [...counts.entries()].map(([many, set]) => ({many, count: set.size})).sort((a, b) => b.count - a.count);
}

// The plain-text checklist: one line per point, under its entry number.
export function checklist(report) {
  const out = [];
  for (const f of report.findings.filter(f => f.entry === null)) out.push('Whole list: ' + f.title);
  for (const e of report.entries) {
    for (const f of e.findings) out.push(e.label + ' ' + f.title + (f.after ? ': ' + f.after : ''));
  }
  return out.join('\n') + (out.length ? '\n' : '');
}
