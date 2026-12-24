/* Pure reference checks. No DOM, storage, network, or file access.
 * Tune policy here: profiles, field expectations, patterns, severity, and fixes
 * all live in RULES. Algorithms below only parse or evaluate this table.
 * Field expectations: biblatex manual §2.1 (not unconditional Biber errors).
 * Sentence case: biblatex-apa manual and biblatex-ieee title macro. Heuristics always ask for review.
 * Fixes: only deterministic, meaning-preserving text edits (escaping, a bare
 * DOI, a month number, a missing comma, an ISO date moved into date). Nothing
 * invents data or changes keys; anything uncertain stays advice.
 */
export const RULES = {
  severities: {break: 'May stop citations', wrong: 'May print wrong', advice: 'Style advice', tidy: 'Tidy-ups'},
  // Guide sections a finding links to: [address relative to the guide, link text].
  guides: {
    entry: ['citations.html#if-you-cant-use-zotero-paste-an-entry-by-hand', 'How an entry looks'],
    names: ['citations.html#if-you-cant-use-zotero-paste-an-entry-by-hand', 'Names in author fields'],
    access: ['citations.html#web-sources-need-an-access-date', 'Web sources need an access date'],
    output: ['citations.html#check-the-output-yourself', 'Check the output yourself'],
    style: ['citations.html#change-the-citation-style', 'Change the citation style'],
    keys: ['check-your-thesis.html#checklist-keys', 'Checklist: keys'],
    fields: ['check-your-thesis.html#checklist-fields', 'Checklist: usual fields'],
    dates: ['check-your-thesis.html#checklist-dates', 'Checklist: dates'],
    links: ['check-your-thesis.html#checklist-links', 'Checklist: DOIs and links'],
    text: ['check-your-thesis.html#checklist-special-characters', 'Checklist: special characters'],
    capitals: ['check-your-thesis.html#checklist-capitals', 'Checklist: capitals'],
    exists: ['citations.html#if-you-cant-use-zotero-paste-an-entry-by-hand', 'Where entries should come from'],
    exported: ['check-your-thesis.html#checklist-export', 'Checklist: export leftovers'],
    ieee: ['check-your-thesis.html#checklist-ieee', 'Checklist: IEEE references'],
    list: ['check-your-thesis.html#checklist-pasted-list', 'Checklist: a pasted reference list']
  },
  monthNames: ['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december'],
  // A value that holds a link keeps its characters; escaping would break it.
  linkCommands: '\\\\(?:url|href|path|nolinkurl|verb|detokenize)\\b',
  // How several loaded .bib files are marked in the box (a BibTeX comment).
  sourceMarker: '% From the file ',
  // Inline code in .tex files: \\verb|...| (any delimiter) and \\lstinline|...|.
  inlineCode: '\\\\(?:verb\\*?|lstinline)([^A-Za-z\\s{\\[*])[^\\n]*?\\1',
  profiles: [
    {id: 'numeric', match: '^numeric(?:-comp|-verb)?$'},
    {id: 'authoryear', match: '^authoryear(?:-comp|-ibid|-icomp)?$'},
    // ieee: the checks in RULES.ieee run too. names: how long author lists
    // print (see RULES.nameRules), with the style package's own defaults.
    {id: 'ieee', match: '^ieee$', sentenceCase: true, ieee: true,
      languages: ['english', 'american', 'british', 'australian', 'canadian', 'newzealand'],
      sentenceTypes: ['article', 'inbook', 'incollection', 'inproceedings', 'online', 'report', 'thesis', 'misc', 'unpublished'],
      sentenceFields: ['title', 'subtitle'], names: 'ieee'},
    {id: 'apa', match: '^apa$', sentenceCase: true, languages: ['english', 'american', 'british', 'australian', 'canadian', 'newzealand'],
      recommend: {article: ['doi|url'], book: ['doi|url'], online: ['date|year']}, names: 'apa'},
    {id: 'mla', match: '^mla(?:-strict|7)?$', recommend: {article: ['pages'], online: ['date|year', 'organization|publisher']}},
    {id: 'chicago', match: '^chicago(?:-authordate|-notes)?$', recommend: {book: ['location'], online: ['date|year']}},
    {id: 'chem-acs', match: '^chem-acs$', recommend: {article: ['doi', 'pages']}, names: 'chem-acs'}
  ],
  // How many authors print, where OGE's "Common STEM Citation Styles" and
  // "Common Non-STEM Citation Styles" (September 2025) give a number. A list
  // of up to `all` names prints in full; a longer one prints `first` names
  // (exactly, or at least) before et al. max and min: the style package's
  // defaults for maxbibnames and minbibnames (ieee.bbx, chem-acs.bbx,
  // apa.bbx in TeX Live 2026); options in preamble.tex override them.
  nameRules: {
    ieee: {all: 6, first: 1, exact: true, max: 6, min: 1,
      rule: 'IEEE lists every author up to six, and only the first author then et al. when there are more (IEEE Reference Guide; OGE “Common STEM Citation Styles”).',
      setting: 'Remove maxnames, maxbibnames, minnames, and minbibnames from your biblatex options (preamble.tex); the ieee style already follows this rule.'},
    'chem-acs': {all: 10, first: 10, exact: false, max: 15, min: 1,
      rule: 'OGE asks for the first 10 authors in ACS references, then et al. (“Common STEM Citation Styles”).',
      setting: 'Use citation-style = acs in metadata.tex, which already lists 10 names, or add maxbibnames=10, minbibnames=10 to your own biblatex options.'},
    apa: {all: 20, first: 19, exact: true, max: 20, min: 19,
      rule: 'APA lists up to 20 authors; with more, the first 19, an ellipsis, and the last (OGE “Common Non-STEM Citation Styles”).',
      setting: 'Remove maxnames, maxbibnames, minnames, and minbibnames from your biblatex options (preamble.tex); the apa style already follows this rule.'}
  },
  // IEEE checks: IEEE Reference Guide (“IEEE Reference Style Guide for
  // Authors”), IEEE Publication Operations, V 3.28.2025, linked from the IEEE
  // Author Center's Editorial Style Manual page (url). Sections named in the
  // fixes: Periodicals, Books, Conferences and Conference Proceedings,
  // Unpublished (Preprint arXiv), Websites, and Useful Abbreviations.
  ieee: {
    url: 'https://journals.ieeeauthorcenter.ieee.org/your-role-in-article-production/ieee-editorial-style-manual/',
    version: 'V 3.28.2025',
    // Rows of “Common Abbreviations of Words in References” (Useful
    // Abbreviations, IV.A), only those checked one by one against the guide.
    // Words not listed stay written out, as the guide says for conferences.
    words: {
      abstracts: 'Abstr.', academy: 'Acad.', acoustics: 'Acoust.', advanced: 'Adv.', aerospace: 'Aerosp.', affective: 'Affect.',
      american: 'Amer.', analysis: 'Anal.', annals: 'Ann.', annual: 'Annu.', applications: 'Appl.', applied: 'Appl.',
      association: 'Assoc.', automatic: 'Autom.', automation: 'Automat.', biological: 'Biol.', biology: 'Biol.', biomedical: 'Biomed.',
      bulletin: 'Bull.', business: 'Bus.', chemical: 'Chem.', communications: 'Commun.', compatibility: 'Compat.', component: 'Compon.',
      components: 'Compon.', computational: 'Comput.', computer: 'Comput.', computers: 'Comput.', computing: 'Comput.', conference: 'Conf.',
      conversion: 'Convers.', cybernetics: 'Cybern.', delivery: 'Del.', department: 'Dept.', development: 'Develop.', developmental: 'Develop.',
      digest: 'Dig.', distributed: 'Distrib.', dynamics: 'Dyn.', economic: 'Econ.', economics: 'Econ.', education: 'Educ.',
      electrical: 'Elect.', electromagnetic: 'Electromagn.', electronic: 'Electron.', emerging: 'Emerg.', engineering: 'Eng.',
      environment: 'Environ.', european: 'Eur.', evolutionary: 'Evol.', experimental: 'Exp.', express: 'Exp.', geology: 'Geol.',
      geoscience: 'Geosci.', graphics: 'Graph.', imaging: 'Imag.', industrial: 'Ind.', informatics: 'Inform.', information: 'Inf.',
      institute: 'Inst.', instrumentation: 'Instrum.', insulation: 'Insul.', intelligence: 'Intell.', intelligent: 'Intell.',
      international: 'Int.', japan: 'Jpn.', journal: 'J.', laboratories: 'Lab.', laboratory: 'Lab.', language: 'Lang.', learning: 'Learn.',
      letter: 'Lett.', letters: 'Lett.', machine: 'Mach.', magazine: 'Mag.', magnetics: 'Magn.', management: 'Manage.',
      manufacturing: 'Manuf.', material: 'Mater.', mathematical: 'Math.', mathematics: 'Math.', measurement: 'Meas.',
      mechanical: 'Mech.', medical: 'Med.', medicine: 'Med.', microwave: 'Microw.', microwaves: 'Microw.', modeling: 'Model.',
      molecular: 'Mol.', nanotechnology: 'Nanotechnol.', national: 'Nat.', network: 'Netw.', networking: 'Netw.', nuclear: 'Nucl.',
      oceanic: 'Ocean.', optical: 'Opt.', optics: 'Opt.', packaging: 'Packag.', photonics: 'Photon.', physics: 'Phys.',
      physiology: 'Physiol.', proceedings: 'Proc.', processing: 'Process.', progress: 'Prog.', propagation: 'Propag.',
      psychology: 'Psychol.', quarterly: 'Quart.', record: 'Rec.', reliability: 'Rel.', report: 'Rep.', research: 'Res.',
      review: 'Rev.', robotics: 'Robot.', royal: 'Roy.', science: 'Sci.', security: 'Secur.', selected: 'Sel.', semiconductor: 'Semicond.',
      sensing: 'Sens.', series: 'Ser.', society: 'Soc.', software: 'Softw.', spectroscopy: 'Spectrosc.', statistics: 'Statist.',
      studies: 'Stud.', superconductivity: 'Supercond.', sustainable: 'Sustain.', symposium: 'Symp.', systems: 'Syst.',
      technical: 'Tech.', techniques: 'Techn.', technology: 'Technol.', telecommunications: 'Telecommun.', transactions: 'Trans.',
      transportation: 'Transp.', university: 'Univ.', vehicular: 'Veh.', vision: 'Vis.'
    },
    // Left out of abbreviated names: “omit most articles and prepositions
    // like ‘of the’ and ‘on’” (Conferences); IEEE's own journal
    // abbreviations drop these words too.
    connectors: ['of', 'the', 'on', 'in', 'and', 'for', '\\&'],
    // Entry types with a book's place of publication (Books).
    bookTypes: ['book', 'inbook', 'incollection', 'collection'],
    // Types whose IEEE format with a DOI has no URL (Periodicals; Conferences).
    doiTypes: ['article', 'inproceedings'],
    locationFields: ['location', 'address', 'venue'],
    // “For U.S. locations, ‘USA’ must be included after city and state.”
    usStates: 'AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY',
    // A series that is the conference's short name and year, as in ACM
    // exports (series = {CHI '20}), rather than a published series title.
    acronymSeries: "^\\s*[A-Za-z][\\w&-]*(?:\\s+[A-Za-z][\\w&-]*)?\\s*(?:'|’|\\\\textquoteright(?:\\s*{})?)?\\s*\\d{2}(?:\\d{2})?\\s*$",
    arxivJournal: '^\\s*(?:arxiv\\b|corr\\s*$)',
    arxivId: 'arxiv\\s*(?:preprint)?\\s*(?:arxiv)?\\s*:?\\s*((?:\\d{4}\\.\\d{4,5}|[a-z-]+(?:\\.[a-z]{2})?\\/\\d{7})(?:v\\d+)?)',
    arxivNote: '\\barxiv\\b|\\bpreprint\\b|first published',
    eprintFields: ['eprint', 'eprinttype', 'archiveprefix', 'primaryclass', 'eprintclass']
  },
  // Exported article-number fields that biblatex does not know, so they never print.
  articleNumberFields: ['articleno', 'article-number', 'artnum'],
  types: {
    article: {required: ['author', 'title', 'journaltitle|journal', 'date|year'], recommended: ['volume', 'pages|eid']},
    book: {required: ['author|editor', 'title', 'date|year'], recommended: ['publisher']},
    collection: {required: ['editor', 'title', 'date|year'], recommended: ['publisher']},
    inbook: {required: ['author', 'title', 'booktitle', 'date|year'], recommended: ['publisher', 'pages']},
    incollection: {required: ['author', 'title', 'booktitle', 'date|year'], recommended: ['editor', 'publisher', 'pages']},
    inproceedings: {required: ['author', 'title', 'booktitle', 'date|year'], recommended: ['pages', 'doi|url']},
    proceedings: {required: ['title', 'date|year'], recommended: ['editor', 'publisher']},
    online: {required: ['title', 'url'], recommended: ['author|editor|organization']},
    report: {required: ['author', 'title', 'institution', 'date|year'], recommended: ['type', 'number']},
    thesis: {required: ['author', 'title', 'type', 'institution|school', 'date|year'], recommended: []},
    misc: {required: ['title'], recommended: ['author|editor|organization', 'date|year']},
    software: {required: ['title'], recommended: ['author|organization', 'date|year', 'version', 'doi|url']},
    dataset: {required: ['title'], recommended: ['author|organization', 'date|year', 'doi|url']},
    unpublished: {required: ['author', 'title', 'date|year'], recommended: ['note|eprint']}
  },
  aliases: {conference: 'inproceedings', techreport: 'report', phdthesis: 'thesis', mastersthesis: 'thesis', www: 'online', electronic: 'online'},
  months: ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'],
  nameFields: ['author', 'editor', 'translator'],
  citationSignatures: {command: '\\\\([A-Za-z]*cite[A-Za-z]*|nocite)\\*?', multi: 'cites$', volume: 'volcites?$'},
  mathPairs: [['$$', '$$'], ['$', '$'], ['\\(', '\\)'], ['\\[', '\\]']],
  visibilityFields: ['doi', 'url', 'isbn'],
  // Fields where a link prints as plain text, without an access date.
  urlTextFields: ['howpublished', 'note', 'addendum'],
  urlText: '\\\\url\\s*{|https?://',
  // Any of these lets a reader find the source; types that usually have one.
  identifierFields: ['doi', 'url', 'isbn', 'eprint'],
  identifierTypes: ['article', 'inproceedings'],
  // Short language codes from exports print as-is ("en."); biblatex knows
  // these names and leaves out the document's own language.
  languageCodes: {en: 'english', eng: 'english', 'en-us': 'american', 'en-gb': 'british', de: 'german', deu: 'german', ger: 'german',
    fr: 'french', fra: 'french', fre: 'french', es: 'spanish', spa: 'spanish', it: 'italian', ita: 'italian',
    pt: 'portuguese', por: 'portuguese', nl: 'dutch', nld: 'dutch', ru: 'russian', rus: 'russian'},
  // A note that only holds export metadata: [label, field it belongs in].
  exportNotes: {publisher: 'publisher', accessed: 'urldate'},
  titleFields: ['title', 'subtitle', 'booktitle'],
  verbatimFields: ['url', 'doi', 'file', 'eprint', 'crossref', 'xref', 'xdata', 'related', 'entryset', 'ids'],
  ignoredFields: ['abstract', 'keywords', 'file', 'annote'],
  // A pasted reference list (list.js): text copied from a PDF or a Word
  // document, checked with text heuristics. IEEE checks follow RULES.ieee
  // and the IEEE Reference Guide sections named in each fix; the universal
  // checks (access dates, numbering, repeats) run for every style.
  list: {
    // Lines that are not part of a reference: page numbers and running heads.
    pageNumber: '^(?:\\d{1,4}|(?=[ivxlc]+$)c{0,3}(?:xc|xl|l?x{0,3})(?:ix|iv|v?i{0,3}))$',
    heads: '^(?:references|bibliography|works cited|literature cited|reference list|cited references)(?:\\s*\\(continued\\))?$',
    // How a month prints in an IEEE reference: the IEEE Reference Guide
    // (V 3.28.2025) writes only Jun., Jul., and Sep. in its examples, never
    // June, July, or Sept., as biblatex-ieee does.
    ieeeMonths: ['Jan.', 'Feb.', 'Mar.', 'Apr.', 'May', 'Jun.', 'Jul.', 'Aug.', 'Sep.', 'Oct.', 'Nov.', 'Dec.'],
    spelledOut: ['january', 'february', 'march', 'april', 'june', 'july', 'august', 'september', 'october', 'november', 'december'],
    // Words that start an access date in any style (manual §3.4 p. 34).
    accessWords: '\\b(?:accessed|retrieved|visited|viewed|consulted|last checked)\\b',
    // Publishers named after a conference paper. Definite: a publishing
    // house. Unsure: a society that is also part of many conference names.
    publishers: ['IEEE Press', 'ACM Press', 'IEEE Computer Society Press', 'Curran Associates', 'Curran Associates, Inc.', 'Curran Associates Inc.',
      'Springer', 'Springer Nature', 'Springer International Publishing', 'Springer-Verlag', 'Springer Berlin Heidelberg', 'Elsevier',
      'Morgan Kaufmann', 'Omnipress', 'AAAI Press', 'PMLR', 'OpenReview.net', 'Association for Computing Machinery', 'MIT Press'],
    sponsors: ['IEEE', 'ACM', 'SPIE', 'ISCA', 'IFAC', 'USENIX Association'],
    // Words that mark a book's publisher when no city is given.
    bookPublisher: '\\b(?:Press|Publishers?|Publishing|Wiley|Springer|Elsevier|Pearson|McGraw-Hill|Prentice[- ]Hall|Addison-Wesley|CRC|O[\'’]Reilly|Artech House|Cengage|Routledge|Academic)\\b',
    // A conference paper's entry: "in Proc. ..." or a conference word after
    // "in", or the name of a proceedings that has none (NeurIPS, ACL Findings).
    conferenceWords: '\\b(?:Proc\\.|Proceedings|Conf\\.|Conference|Symp\\.|Symposium|Workshop|Congress|Colloquium|Summit|Meeting|Advances in Neural Information Processing Systems|Findings of the Association for Computational Linguistics)',
    // Not a journal, conference paper, book, or web page: generic checks only.
    otherTypes: '\\b(?:Ph\\.\\s?D\\.|M\\.\\s?S\\.|dissertation|thesis|Tech\\.\\s*Rep\\.|technical report|white paper|patent|standard|datasheet)\\b',
    // Shown with every result: what a text check cannot see.
    notChecked: 'Not checked: abbreviations that are not in IEEE’s list of common abbreviations, author name forms (initials, order, spelling), italics, the order of the parts within a reference, and whether the details match the source.',
    notCheckedOther: 'Not checked: anything particular to your style, such as name forms, capitals, italics, abbreviations, or punctuation, and whether the details match the source.'
  },
  checks: {
    syntax: {severity: 'break', guide: 'entry', fix: 'Check commas, quotes, and balanced braces here. Details: {detail}.'},
    empty: {severity: 'break', guide: 'entry', fix: 'Paste at least one complete entry from references.bib.'},
    duplicate: {severity: 'break', guide: 'keys', fix: 'Give each entry a unique key; another entry already uses this one. Update the citations that mean this entry.'},
    keyCase: {severity: 'wrong', guide: 'keys', fix: 'Use clearly distinct keys; this differs only in capitalization from {detail}.'},
    keyBreak: {severity: 'break', guide: 'keys', pattern: '[\\s,{}]', fix: 'Biber cannot read a key with a space, comma, or brace: it stops, and no citation in the document resolves. Use letters, digits, and simple punctuation, such as smith2020; update its citations too.'},
    key: {severity: 'advice', guide: 'keys', pattern: '^[A-Za-z0-9][A-Za-z0-9:._/+~-]*$', fix: 'Use a key with letters, digits, and simple punctuation, without spaces; update its citations too.'},
    missing: {severity: 'break', guide: 'keys', fix: 'Add this cited entry to references.bib, or correct its key in {detail}.'},
    citeCase: {severity: 'break', guide: 'keys', fix: 'Keys are case-sensitive: this citation differs only in capitals from the entry {detail}. Use exactly the same capitals in both.'},
    unused: {severity: 'tidy', guide: 'keys', fix: 'No citation was found in the supplied .tex files. Keep it if another chapter uses it.'},
    required: {severity: 'wrong', guide: 'fields', fix: 'This entry type normally needs {detail}. Check the source and add it if available; missing data can be legitimate.'},
    recommended: {severity: 'advice', guide: 'fields', fix: 'Check the source for {detail}; include it when available for this style.'},
    access: {severity: 'wrong', guide: 'access', fix: 'Add urldate = {YYYY-MM-DD}, the date you read this URL. Check that it prints in the PDF (OGE manual §3.4 p. 34).'},
    urldate: {severity: 'wrong', guide: 'access', fix: 'Biber ignores an access date it cannot read, such as 2023-02-30, so no access date prints. Use the real date you read the URL, as YYYY-MM-DD.'},
    urlText: {severity: 'wrong', guide: 'access', fix: 'This link is in {detail}, where it prints as plain text with no access date. Move the address to url = {...} and add urldate = {YYYY-MM-DD}, the date you read it (OGE manual §3.4 p. 34).'},
    language: {severity: 'wrong', guide: 'exported', pattern: '^\\s*[a-z]{2,3}(?:[-_][a-z]{2})?\\s*$', fix: 'A language code such as en prints as is in the reference list. Write the language name, such as english, which biblatex prints only when it differs from the thesis language.'},
    exportNote: {severity: 'wrong', guide: 'exported', fix: 'This note holds export data that prints in the reference list as “{detail}”. Move the value into its own field, or delete the note.'},
    date: {severity: 'wrong', guide: 'dates', fix: 'Use a real ISO date: YYYY, YYYY-MM, or YYYY-MM-DD; urldate needs YYYY-MM-DD. Publication dates may use an ISO interval, such as 2020/2021.'},
    year: {severity: 'wrong', guide: 'dates', pattern: '^\\d{4}$', fix: 'Use a four-digit year, or move a fuller ISO date into date.'},
    month: {severity: 'wrong', guide: 'dates', pattern: '^(?:0?[1-9]|1[0-2]|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)$', fix: 'Use a month number (1–12), a three-letter month macro, or an ISO date in date.'},
    dateOverrides: {severity: 'advice', guide: 'dates', fix: 'date takes precedence over year/month in biblatex. Check these values agree, then keep one date representation.'},
    doi: {severity: 'wrong', guide: 'links', pattern: '^10\\.\\d{4,9}/[^\\s<>]+$', fix: 'Use the bare DOI, for example 10.1234/example, without doi: or https://doi.org/. Verify it against the source.'},
    isbn: {severity: 'advice', guide: 'links', fix: 'Check the ISBN against the book: its length or check digit does not match an ISBN-10 or ISBN-13.'},
    doiUrl: {severity: 'tidy', guide: 'links', pattern: '^https?://(?:dx\\.)?doi\\.org/', fix: 'The URL repeats the DOI. Usually keep the bare doi field and remove this duplicate URL; retain a separate source URL if needed.'},
    http: {severity: 'tidy', guide: 'links', pattern: '^http://', fix: 'Check whether this source offers an https:// address before replacing http://. The checker does not visit links.'},
    url: {severity: 'advice', guide: 'links', pattern: '^https?://[^\\s/]+(?:/[^\\s]*)?$', fix: 'Check the full URL, including https:// and the host, against the source.'},
    organization: {severity: 'wrong', guide: 'names', pattern: '\\b(?:institute|university|foundation|association|society|department|organization|organisation|corporation|committee|council|agency|laboratory|center|centre|office|bureau|administration|ministry|commission|consortium|inc|ltd)\\b', fix: 'If this is an organization, wrap the whole name in an extra pair of braces: author = {{Example Research Institute}}.'},
    separators: {severity: 'wrong', guide: 'names', pattern: ';| & |\\\\&', fix: 'Separate people with the literal word and, such as Alice Smith and Bob Jones. Brace an organization containing and.'},
    commas: {severity: 'advice', guide: 'names', fix: 'Check name commas: use Family, Given, or Family, Jr., Given. Separate people with and.'},
    particle: {severity: 'advice', guide: 'names', pattern: '\\b(?:van|von|de|del|der|di|da|du)\\b', fix: 'Check the family-name particle in the PDF; Family, Given form can make the intended family name clearer.'},
    suffix: {severity: 'advice', guide: 'names', pattern: '\\b(?:Jr|Sr)\\.?$|\\b(?:II|III|IV)$', fix: 'For a suffix, use Family, Jr., Given so biblatex separates the suffix from the family name.'},
    nameTwice: {severity: 'wrong', guide: 'names', fix: '{detail} appears twice in this field. Check the source and remove the repeat if it is the same person.'},
    nameForms: {severity: 'advice', guide: 'names', fix: 'Possibly the same person as {detail}. Compare with the sources and use a consistent form only if they are the same person.'},
    capitals: {severity: 'advice', guide: 'capitals', firstWordPattern: '[A-Z]{2,}|[A-Z][a-z]+[A-Z]', pattern: '\\b(?:[A-Z]{2,}[A-Za-z0-9]*|[A-Z][a-z]+[A-Z][A-Za-z]*|[A-Z][a-z]+)\\b', fix: 'This style may change English title case. Protect only proper names or acronyms that need capitals, for example {NASA} or {Python}; review: {detail}.'},
    special: {severity: 'wrong', guide: 'text', pattern: '[&%_#]', fix: 'Escape literal special characters in text, for example \\&, \\%, \\_, or \\#. URL and DOI fields are handled separately.'},
    encoding: {severity: 'wrong', guide: 'text', pattern: '\uFFFD|Ã[\u0080-\u00BF]|Â[\u0080-\u00BF]|â€', fix: 'Re-export references.bib as UTF-8, then check accented names against the source. Valid Unicode accents need no replacement.'},
    ignored: {severity: 'advice', guide: 'style', fix: 'This library metadata normally does not print in these styles. Check the style manual before expecting it in the reference list.'},
    disabled: {severity: 'advice', guide: 'style', fix: 'preamble.tex sets {detail}=false, so this field may be hidden. Check the PDF; URL access dates still need to print.'},
    miscArticle: {severity: 'advice', guide: 'fields', fix: 'This looks like a journal article. Check whether @article with journaltitle would describe it better than @misc.'},
    type: {severity: 'advice', guide: 'fields', fix: 'No field profile is available for @{detail}. Check its entry-type support in your style manual.'},
    duplicateEntry: {severity: 'tidy', guide: 'output', fix: 'Possibly the same source as {detail} (matching DOI or normalized title). Compare the records before merging them.'},
    noIdentifier: {severity: 'advice', guide: 'exists', fix: 'No DOI, URL, or ISBN. Check that this reference exists, for example in your library’s search, and take the entry from there or from Zotero. Never copy references from an AI chat.'},
    unsupported: {severity: 'advice', guide: 'output', fix: 'The browser checker does not resolve {detail}. Check inherited fields and citations with Biber and the PDF; this is a partial check.'},
    style: {severity: 'advice', guide: 'style', fix: 'No known style was detected ({detail}). Only general biblatex checks ran. Add metadata.tex (its citation-style line) or the preamble.tex that loads your style, and check the style manual.'},
    articleNumber: {severity: 'wrong', guide: 'fields', fix: 'biblatex does not know the field {detail}, so this article number never prints. Rename the field eid.'},
    urldateAlone: {severity: 'wrong', guide: 'access', fix: 'This access date has no url, so it prints on its own or not at all. Remove it, or add the url you read on that date.'},
    others: {severity: 'wrong', guide: 'names', fix: 'This author list ends with and others, so it prints the names given and then et al. {detail} Add every author from the source; the style shortens long lists itself.'},
    nameCount: {severity: 'wrong', guide: 'names', fix: 'With the name options in preamble.tex, this author list prints differently from the style. {detail}'},
    ieeeMonth: {severity: 'wrong', guide: 'ieee', fix: 'IEEE journal references give the month of the issue: ..., Abbrev. Month, year (IEEE Reference Guide: Periodicals). Add month = {N}, 1 to 12, from the source; the style prints it abbreviated, such as Jun.'},
    ieeeJournal: {severity: 'wrong', guide: 'ieee', fix: 'IEEE abbreviates journal names, using its list of common abbreviations, and leaves out words such as of, the, and on (IEEE Reference Guide: Periodicals; Useful Abbreviations). A one-word name, such as Nature, stays whole. Compare the result with the abbreviation the journal itself gives.'},
    ieeeConference: {severity: 'wrong', guide: 'ieee', fix: 'IEEE abbreviates conference names with its list of common abbreviations, writes out the other words, and leaves out most articles and prepositions, such as of the and on (IEEE Reference Guide: Conferences and Conference Proceedings).'},
    ieeePublisher: {severity: 'wrong', guide: 'ieee', fix: 'IEEE conference references have no publisher or sponsoring organization (IEEE Reference Guide: Conferences and Conference Proceedings). Remove {detail}. If location or address names the publisher’s city rather than where the conference met, remove it too.'},
    ieeeSeries: {severity: 'wrong', guide: 'ieee', fix: 'This series repeats the conference’s short name, and the ieee style prints it as “ser.”. IEEE conference references have a series only for a published series title (IEEE Reference Guide: Conferences and Conference Proceedings). Remove it.'},
    ieeeSeriesTitle: {severity: 'advice', guide: 'ieee', fix: 'Check that this is the title of a published series, such as a book series of proceedings; IEEE prints only that (IEEE Reference Guide: Conferences and Conference Proceedings). Remove a conference name, acronym, or publisher here.'},
    ieeeUrl: {severity: 'wrong', guide: 'ieee', fix: 'IEEE’s formats for a journal article or conference paper with a DOI end with the DOI and have no URL (IEEE Reference Guide: Periodicals; Conferences and Conference Proceedings). Remove url and urldate if the DOI leads to this work; if you keep the URL, give it an urldate (OGE manual §3.4 p. 34).'},
    ieeeArticleNumber: {severity: 'wrong', guide: 'ieee', fix: 'A long number without pages is usually an article number, which IEEE prints after the date as Art. no. (IEEE Reference Guide: Periodicals). Check the source; if it is the article number, move it to eid.'},
    ieeePages: {severity: 'advice', guide: 'ieee', fix: 'A single long page number is usually an article number placed in pages; the guide warns about this (IEEE Reference Guide: Periodicals). Check the source; if it is the article number, move it to eid, which prints as Art. no.'},
    ieeeLocation: {severity: 'wrong', guide: 'ieee', fix: 'IEEE book references give the publisher’s city: City, U.S. state, Country: Publisher, year (IEEE Reference Guide: Books). Add location = {City, ST, USA} or {City, Country} from the book.'},
    ieeeUsa: {severity: 'wrong', guide: 'ieee', fix: 'For a place in the United States, IEEE writes USA after the city and state (IEEE Reference Guide: Books; Conferences and Conference Proceedings).'},
    ieeePreprint: {severity: 'wrong', guide: 'ieee', fix: 'IEEE cites a preprint as: Author, “Title,” year, arXiv number (IEEE Reference Guide: Unpublished). Use @unpublished with eprint = {the arXiv number} and eprinttype = {arxiv}. If the work has since been published, cite the published version instead.'},
    ieeeArxivNote: {severity: 'wrong', guide: 'ieee', fix: 'Once a work is published, IEEE cites the published version, not the arXiv version (IEEE Reference Guide: Periodicals). Remove this note about the preprint.'},
    ieeeArxivEprint: {severity: 'advice', guide: 'ieee', fix: 'This published work also prints its arXiv number. IEEE cites the published version, not the arXiv version (IEEE Reference Guide: Periodicals). Remove the eprint fields unless your advisor wants both.'},
    ieeeTitleCase: {severity: 'advice', guide: 'ieee', fix: 'Braces keep the capitals of {detail}, so this title prints in Title Case. The IEEE Reference Guide’s examples give titles of articles and papers in sentence case, which the ieee style makes from unbraced words. Keep braces only around proper names and acronyms, such as {NASA}.'},
    // A pasted reference list (list.js). title: the one-line action, also the
    // line of the copied checklist; many: the summary's name for the point.
    listEtAl: {severity: 'wrong', guide: 'list', title: 'List only the first author, then et al.', many: 'more than six authors listed', fix: 'IEEE lists every author up to six; with more, the first author and et al. (IEEE Reference Guide; OGE “Common STEM Citation Styles”). This entry lists {detail} authors.'},
    listEtAlNames: {severity: 'wrong', guide: 'list', title: 'Keep only the first author before et al.', many: 'several names before et al.', fix: 'IEEE writes et al. only after the first author; with six or fewer authors it lists them all (IEEE Reference Guide; OGE “Common STEM Citation Styles”). Check the source for the number of authors.'},
    listEtAlDot: {severity: 'wrong', guide: 'list', title: 'Write et al. with one period, after al', many: 'et al. spelled another way', fix: 'IEEE writes et al., with no period after et and one after al.'},
    listMonth: {severity: 'wrong', guide: 'list', title: 'Abbreviate the month', many: 'months not abbreviated', fix: 'IEEE abbreviates months in references, such as Jan., Mar., and Dec.; May stays whole (IEEE Reference Guide: Periodicals; Useful Abbreviations).'},
    listNumericDate: {severity: 'wrong', guide: 'list', title: 'Write the date with the month as a word', many: 'dates written in numbers', fix: 'IEEE writes a date as Abbrev. Month day, year, such as Accessed: Jan. 5, 2024 (IEEE Reference Guide: Websites). For a date with slashes, check which number is the month.'},
    listNoMonth: {severity: 'wrong', guide: 'list', title: 'Add the month of the issue', many: 'journal articles with no month', fix: 'IEEE journal references give the month of the issue: ..., Abbrev. Month, year (IEEE Reference Guide: Periodicals). Take it from the article or the journal’s page; leave it out only if the source gives none.'},
    listDoiUrl: {severity: 'wrong', guide: 'list', title: 'Write the DOI without the link', many: 'DOIs written as links', fix: 'IEEE prints a DOI as doi: 10.xxxx/xxxxx, not as a https://doi.org/ link and without [Online]. Available: (IEEE Reference Guide: Periodicals; Conferences and Conference Proceedings).'},
    listDoiCase: {severity: 'advice', guide: 'list', title: 'Check: write doi: in lower case', many: 'DOI labels in capitals', fix: 'The IEEE Reference Guide’s examples write doi: in lower case, followed by the DOI.'},
    listUrlDoi: {severity: 'wrong', guide: 'list', title: 'Remove the URL and keep the DOI', many: 'URLs next to a DOI', fix: 'IEEE’s formats for a journal article or conference paper with a DOI end with the DOI and have no URL (IEEE Reference Guide: Periodicals; Conferences and Conference Proceedings). If you keep the URL, it needs an access date (OGE manual §3.4 p. 34).'},
    listAccess: {severity: 'wrong', guide: 'list', title: 'Add the date you accessed this URL', many: 'URLs with no access date', fix: 'OGE requires an access date for every URL, though not for a DOI, written the way your citation style writes it (OGE manual §3.4 p. 34).{detail}'},
    listAccessWord: {severity: 'wrong', guide: 'list', title: 'Start the access date with a capital A', many: 'access dates not written Accessed:', fix: 'IEEE writes the access date as Accessed: Abbrev. Month day, year., with a capital A, before [Online]. Available: and the URL (IEEE Reference Guide: Websites).'},
    listJournal: {severity: 'wrong', guide: 'list', title: 'Abbreviate the journal name', many: 'journal names not abbreviated', fix: 'IEEE abbreviates journal names with its list of common abbreviations and leaves out words such as of, the, and on (IEEE Reference Guide: Periodicals; Useful Abbreviations). Words not in the list stay as they are; compare the suggestion with the abbreviation the journal itself gives.'},
    listConference: {severity: 'wrong', guide: 'list', title: 'Abbreviate the conference name', many: 'conference names not abbreviated', fix: 'IEEE writes in Proc. and abbreviates conference names with its list of common abbreviations, writes out the other words, and leaves out most articles and prepositions, such as of the and on (IEEE Reference Guide: Conferences and Conference Proceedings).'},
    listPublisher: {severity: 'wrong', guide: 'list', title: 'Remove the publisher', many: 'conference papers with a publisher', fix: 'IEEE conference references have no publisher or sponsoring organization (IEEE Reference Guide: Conferences and Conference Proceedings). Remove {detail}, and the publisher’s city if it is not where the conference met.'},
    listSponsor: {severity: 'advice', guide: 'list', title: 'Check: remove the publisher or sponsor', many: 'conference papers that may name a publisher', fix: '{detail} after the conference name looks like a publisher or sponsor, which IEEE conference references leave out (IEEE Reference Guide: Conferences and Conference Proceedings). Keep it only if it is part of the conference name.'},
    listLocation: {severity: 'wrong', guide: 'list', title: 'Add the publisher’s city', many: 'books with no city', fix: 'IEEE book references give the publisher’s city: City, ST, USA: Publisher, year, or City, Country: Publisher, year (IEEE Reference Guide: Books). Take it from the book’s title page.'},
    listUsa: {severity: 'wrong', guide: 'list', title: 'Add USA after the state', many: 'U.S. places without USA', fix: 'For a place in the United States, IEEE writes USA after the city and state (IEEE Reference Guide: Books; Conferences and Conference Proceedings).'},
    listSeries: {severity: 'wrong', guide: 'list', title: 'Remove the series', many: 'conference short names as a series', fix: 'This series only repeats the conference’s short name. IEEE conference references have a series only for a published series title (IEEE Reference Guide: Conferences and Conference Proceedings).'},
    listPreprint: {severity: 'wrong', guide: 'list', title: 'Write the preprint as year, arXiv:number', many: 'preprints in another form', fix: 'IEEE cites a preprint as: Author, “Title,” year, arXiv number (IEEE Reference Guide: Unpublished). If the work has since been published, cite the published version instead.'},
    listArxivNote: {severity: 'wrong', guide: 'list', title: 'Remove the arXiv details', many: 'published works with arXiv details', fix: 'Once a work is published, IEEE cites the published version, not the arXiv version, and adds no note about it (IEEE Reference Guide: Periodicals).'},
    listArticleNumber: {severity: 'advice', guide: 'list', title: 'Check: this may be an article number', many: 'possible article numbers after pp.', fix: 'A single long number after pp. is usually an article number, which IEEE writes as Art. no. after the date, without pages (IEEE Reference Guide: Periodicals). Check the source.'},
    listTitleCase: {severity: 'advice', guide: 'list', title: 'Check: write the title in sentence case', many: 'titles that may be in Title Case', fix: 'Most words of this title start with a capital. The IEEE Reference Guide’s examples give titles of articles and papers in sentence case: a capital only for the first word, proper names, and acronyms.'},
    listNumberForm: {severity: 'wrong', guide: 'list', title: 'Number the references [1], [2], [3]', many: 'references not numbered in brackets', fix: 'IEEE numbers references in square brackets, in the order they are first cited (IEEE Reference Guide). In Word, change the list’s number format; in LaTeX, the ieee style does this.'},
    listUnnumbered: {severity: 'wrong', guide: 'list', title: 'Number the references [1], [2], [3]', many: 'references not numbered', fix: 'No numbers were found at the start of the references. IEEE numbers them in square brackets, in the order they are first cited (IEEE Reference Guide). If your list is numbered, paste it with the numbers.'},
    listGap: {severity: 'wrong', guide: 'list', title: 'Check the numbering: {detail} is missing before this entry', many: 'gaps in the numbering', fix: 'Numbered references count up without gaps, in the order they are first cited. If you pasted only part of the list, check that the gap is not just a missing line.'},
    listRepeatNumber: {severity: 'wrong', guide: 'list', title: 'Renumber: {detail} is used twice', many: 'numbers used twice', fix: 'Each reference has its own number. Check the citations in your text after renumbering.'},
    listOrder: {severity: 'wrong', guide: 'list', title: 'Check the numbering: {detail}', many: 'numbers out of order', fix: 'Numbered references count up in order, 1, 2, 3. Check the citations in your text after renumbering.'},
    listRepeat: {severity: 'advice', guide: 'list', title: 'Check: the same reference as {detail}', many: 'references that may be listed twice', fix: 'This entry has the same title as another one. Keep one, cite it in both places, and renumber.'}
  }
};

function escaped(text, i) {
  let n = 0;
  while (i > 0 && text[--i] === '\\') n++;
  return n % 2 === 1;
}

export function stripComments(text) {
  return text.split('\n').map(line => {
    for (let i = 0; i < line.length; i++) {
      if (line[i] === '%' && !escaped(line, i)) return line.slice(0, i);
    }
    return line;
  }).join('\n');
}

// Split only outside braces/quotes, preserving nested name and title protection.
// Each part keeps its offset in text, so findings can point at the source.
function splitSpans(text, delimiter) {
  const parts = [];
  let depth = 0, quote = false, start = 0;
  for (let i = 0; i < text.length; i++) {
    if (escaped(text, i)) continue;
    if (text[i] === '{') depth++;
    if (text[i] === '}') depth--;
    if (text[i] === '"' && depth === 0) quote = !quote;
    const length = delimiter === ' and ' && /\s/.test(text[i])
      ? (/^\s+and\s+/i.exec(text.slice(i))?.[0].length || 0)
      : (text.startsWith(delimiter, i) ? delimiter.length : 0);
    if (!depth && !quote && length) {
      parts.push({text: text.slice(start, i), start});
      start = i + length;
      i += length - 1;
    }
  }
  parts.push({text: text.slice(start), start});
  return parts;
}
const splitTop = (text, delimiter) => splitSpans(text, delimiter).map(part => part.text);

// The end of one braced or quoted value that starts at s[0], or -1.
function valueEnd(s) {
  const braced = s[0] === '{';
  let depth = braced ? 1 : 0;
  for (let j = 1; j < s.length; j++) {
    if (escaped(s, j)) continue;
    if (!braced && s[j] === '"' && depth === 0) return j;
    if (s[j] === '{') depth++;
    if (s[j] === '}') depth--;
    if (braced && depth === 0) return j;
  }
  return -1;
}

// Line numbers (1-based) for offsets in text.
function lineIndex(text) {
  const starts = [0];
  for (let i = text.indexOf('\n'); i >= 0; i = text.indexOf('\n', i + 1)) starts.push(i + 1);
  return offset => {
    let low = 0, high = starts.length - 1;
    while (low < high) {
      const mid = (low + high + 1) >> 1;
      if (starts[mid] <= offset) low = mid; else high = mid - 1;
    }
    return low + 1;
  };
}

export function parseBib(text) {
  const entries = [], errors = [], original = text, lineAt = lineIndex(text);
  const macros = Object.fromEntries(RULES.months.map(m => [m, m]));
  const at = (start, end) => ({start, end, line: lineAt(start)});
  // Percent signs inside values are data (and may themselves be a problem).
  let i = 0;
  const skip = () => {
    while (i < text.length) {
      if (/\s/.test(text[i])) { i++; continue; }
      if (text[i] === '%') { while (i < text.length && text[i] !== '\n') i++; continue; }
      break;
    }
  };
  const value = (raw, key, field, loc, quiet) => splitTop(raw, '#').map(part => {
    const s = part.trim();
    if (s.startsWith('{') || s.startsWith('"')) {
      if (valueEnd(s) === s.length - 1) return s.slice(1, -1);
      if (!quiet) errors.push({id: 'syntax', key, field, ...loc, detail: 'a value component must be one balanced braced or quoted value; join components with #'});
      return s;
    }
    if (/^\d+$/.test(s)) return s;
    if (!/^[^\s{}"#=,()]+$/.test(s)) {
      if (!quiet) errors.push({id: 'syntax', key, field, ...loc, detail: 'expected a braced value, quoted value, number, or string macro'});
      return s;
    }
    if (Object.hasOwn(macros, s.toLowerCase())) return macros[s.toLowerCase()];
    errors.push({id: 'unsupported', key, field, ...loc, detail: 'the string macro ' + s});
    return s;
  }).join('');
  // The next line that starts an entry, for recovery after an unclosed one.
  const nextEntry = from => {
    const found = /\n[ \t]*@[A-Za-z]+[ \t]*[{(]/.exec(original.slice(from));
    return found ? from + found.index + found[0].indexOf('@') : -1;
  };
  while (i < text.length) {
    skip();
    if (i >= text.length) break;
    // BibTeX permits arbitrary text outside entries.
    if (text[i] !== '@') { i++; continue; }
    const entryStart = i, mark = errors.length;
    const match = /^@(\w+)\s*([{(])/.exec(text.slice(i));
    if (!match) { errors.push({id: 'syntax', key: '(file)', field: 'entry', ...at(i, i + 1), detail: 'unreadable @entry'}); i++; continue; }
    const type = match[1].toLowerCase(), close = match[2] === '{' ? '}' : ')';
    i += match[0].length;
    const start = i;
    let depth = 0, quote = false;
    for (; i < text.length; i++) {
      const c = text[i];
      if (escaped(text, i)) continue;
      if (c === '"' && !depth) quote = !quote;
      if (!depth && !quote && c === close) break;
      if (c === '{') depth++;
      if (c === '}') depth--;
      // Comments outside a field value are ignored without damaging raw % in it.
      if (c === '%' && !depth && !quote) {
        const end = text.indexOf('\n', i);
        const stop = end < 0 ? text.length : end;
        text = text.slice(0, i) + ' '.repeat(stop - i) + text.slice(stop);
        i = stop - 1;
      }
    }
    let unclosed = i === text.length, resume = -1;
    if (unclosed) {
      // One missing brace would otherwise swallow every later entry. Stop at
      // the next line that starts an entry, and check the rest on its own.
      resume = nextEntry(start);
      if (resume >= 0) { i = resume; text = text.slice(0, resume) + original.slice(resume); }
    }
    const body = text.slice(start, i);
    const keyText = body.split(',')[0].trim() || '(file)';
    if (unclosed) {
      errors.push({id: 'syntax', key: keyText, field: 'entry', ...at(entryStart, i),
        detail: resume >= 0 ? 'a closing brace or quote is missing in this entry, so it runs into the next entry (line ' + lineAt(resume) + ')' : 'unclosed entry or value'});
    }
    const entryEnd = unclosed ? i : i + 1;
    if (!unclosed) i++;
    // An extra closing brace ends the entry early; the rest looks like a field.
    if (!unclosed) {
      const after = /^[ \t]*(?:\r?\n[ \t]*)?,?\s*[A-Za-z][\w-]*\s*=\s*[{"\w]/.exec(text.slice(i));
      if (after) errors.push({id: 'syntax', key: keyText, field: 'entry', ...at(entryStart, i + after[0].length),
        detail: 'text after the end of this entry looks like a field; check for an extra closing brace'});
    }
    // Every message about this entry knows where the entry is.
    const own = () => { for (const e of errors.slice(mark)) e.entry ||= at(entryStart, entryEnd); };
    if (type === 'comment' || type === 'preamble') { own(); continue; }
    const pieces = splitSpans(body, ',');
    const keyPiece = type === 'string' ? null : pieces.shift();
    const key = keyPiece ? keyPiece.text.trim() : '(string)';
    const fields = Object.create(null), spans = Object.create(null);
    let broken = unclosed;
    for (const piece of pieces) {
      if (!piece.text.trim()) continue;
      const pieceStart = start + piece.start;
      const field = /^(\s*)([\w-]+)(\s*=\s*)([\s\S]*?)\s*$/.exec(piece.text);
      if (!field || !field[4]) {
        const lead = piece.text.length - piece.text.trimStart().length;
        if (!unclosed) errors.push({id: 'syntax', key, field: 'entry', ...at(pieceStart + lead, pieceStart + piece.text.trimEnd().length), detail: 'expected field = {value}'});
        continue;
      }
      const name = field[2].toLowerCase(), raw = field[4];
      const nameStart = pieceStart + field[1].length, rawStart = nameStart + field[2].length + field[3].length;
      const span = {...at(nameStart, rawStart + raw.length), name: field[2], eq: field[3], raw};
      if (Object.hasOwn(fields, name)) errors.push({id: 'syntax', key, field: name, ...span, detail: 'repeated field'});
      // An assignment outside braces in the value usually means a missing comma.
      const comma = splitTop(raw, '=').length > 1 || /^{[\s\S]*}\s+\w+\s*=/.test(raw);
      if (comma && !unclosed) {
        errors.push({id: 'syntax', key, field: name, ...span, detail: 'possible missing comma before another field', edit: commaEdit(span)});
      }
      // One message per problem: the unclosed entry or the missing comma
      // explains the odd values that follow from it.
      broken ||= comma;
      fields[name] = value(raw, key, name, at(nameStart, rawStart + raw.length), unclosed || comma);
      if (!Object.hasOwn(spans, name)) spans[name] = span;
    }
    own();
    if (type === 'string') Object.assign(macros, fields);
    else entries.push({key, type, fields, spans, ...at(entryStart, entryEnd), broken});
  }
  return {entries, errors};
}

// Fixes. Each replaces one field assignment, source.slice(start, end), with
// text; before and after show that field with its spaces collapsed.
function fixField(span, label, raw, name = span.name) {
  const show = (n, r) => (n + ' = ' + r).replace(/\s+/g, ' ');
  return {label, start: span.start, end: span.end, text: name + span.eq + raw,
    source: span.name + span.eq + span.raw, before: show(span.name, span.raw), after: show(name, raw)};
}
// Only a value written as one braced or quoted part is edited.
function single(span) {
  const raw = span.raw;
  return /^["{]/.test(raw) && valueEnd(raw) === raw.length - 1 ? raw.slice(1, -1) : null;
}
const rewrap = (span, inner) => span.raw[0] + inner + span.raw.at(-1);
function commaEdit(span) {
  const raw = span.raw;
  const end = /^["{]/.test(raw) ? valueEnd(raw) : (/^[^\s{}"#=,()]+/.exec(raw)?.[0].length || 0) - 1;
  if (end < 0 || !/^\s+[A-Za-z][\w-]*\s*=/.test(raw.slice(end + 1))) return null;
  return fixField(span, 'Add the missing comma', raw.slice(0, end + 1) + ',' + raw.slice(end + 1));
}

// Apply fixes to text, last first so earlier offsets stay valid. Fixes that
// overlap one already applied, or whose text has changed, are skipped; check
// again to see what remains.
export function applyFixes(text, fixes) {
  let out = text, floor = Infinity, applied = 0;
  const done = [];
  for (const fix of [...fixes].sort((a, b) => b.start - a.start)) {
    // A fix applies only to the text it was made for.
    if (fix.end > floor || text.slice(fix.start, fix.end) !== fix.source) continue;
    out = out.slice(0, fix.start) + fix.text + out.slice(fix.end);
    floor = fix.start;
    applied++;
    done.push(fix);
  }
  return {text: out, applied, done: done.reverse()};
}

// Several .bib files share the box, each after a marker comment. These give a
// line's file and its line in that file, and split the box back into files.
export function joinSources(files) {
  if (files.length < 2) return files.map(file => file.text).join('');
  return files.map(file => RULES.sourceMarker + file.name + '\n' + file.text.replace(/\r\n?/g, '\n').replace(/\n?$/, '\n')).join('');
}
export function splitSources(text) {
  const parts = [];
  for (const line of text.split('\n')) {
    if (line.startsWith(RULES.sourceMarker)) parts.push({name: line.slice(RULES.sourceMarker.length).trim(), lines: []});
    else if (parts.length) parts.at(-1).lines.push(line);
    else parts.push({name: null, lines: [line]});
  }
  // A file from the box ends with one line break, as joinSources wrote it.
  return parts.map(part => ({name: part.name, text: part.name ? part.lines.join('\n').replace(/\n*$/, '\n') : part.lines.join('\n')}));
}
export function sourceLine(text, line) {
  const lines = text.split('\n', line);
  for (let n = lines.length - 1; n >= 0; n--) {
    if (lines[n].startsWith(RULES.sourceMarker)) return {name: lines[n].slice(RULES.sourceMarker.length).trim(), line: line - n - 1};
  }
  return {name: null, line};
}

// citation-style values whose biblatex style has another name, with the options
// rpi-thesis.cls loads it with (\rpi@cite@acs).
const CLASS_STYLES = {acs: ['chem-acs', 'maxbibnames=10,minbibnames=10']};

// The style comes from the biblatex line in preamble.tex, else from
// citation-style = ... in metadata.tex (or pasted with the preamble), else
// general numeric advice when neither is given.
export function detectStyle(preamble = '', metadata = '') {
  const text = stripComments(preamble);
  const setting = /(?:^|[\s,{])citation-style\s*=\s*{?\s*([\w-]+)/i;
  const chosen = (setting.exec(stripComments(metadata)) || setting.exec(text))?.[1].toLowerCase() || '';
  let style = '', options = '';
  const packages = /\\usepackage\s*(?:\[([^\]]*)\])?\s*{([^}]+)}/g;
  for (const m of text.matchAll(packages)) {
    if (m[2].split(',').map(s => s.trim()).includes('biblatex-chicago')) {
      style = 'chicago'; options = m[1] || '';
    } else if (m[2].split(',').map(s => s.trim()).includes('biblatex')) {
      options = m[1] || '';
      style = /(?:^|,)\s*style\s*=\s*{?([\w-]+)/.exec(options)?.[1] || '';
    }
  }
  if (!style && CLASS_STYLES[chosen]) options = CLASS_STYLES[chosen][1] + ',' + options;
  // Later options can change a package-level style or visibility choice.
  for (const m of text.matchAll(/\\ExecuteBibliographyOptions\s*{((?:[^{}]|{[^{}]*})*)}/g)) {
    options += ',' + m[1];
    style = /(?:^|,)\s*style\s*=\s*([\w-]+)/.exec(m[1])?.[1] || style;
  }
  const values = Object.create(null);
  for (const option of splitTop(options, ',')) {
    const setting = /^\s*([\w-]+)\s*=\s*(.*?)\s*$/.exec(option);
    if (setting) {
      const value = setting[2].replace(/^{(.*)}$/, '$1').trim();
      values[setting[1]] = value;
      if (setting[1] === 'style' || setting[1] === 'bibstyle') style = value;
    }
  }
  const source = style ? 'preamble' : chosen ? 'metadata' : preamble.trim() ? 'preamble' : 'default';
  style ||= CLASS_STYLES[chosen]?.[0] || chosen || (preamble.trim() ? '' : 'numeric');
  const profile = RULES.profiles.find(p => new RegExp(p.match).test(style));
  const disabled = RULES.visibilityFields.filter(field => values[field] === 'false');
  // The author-list options in force: preamble.tex, else the style's defaults.
  const rule = profile?.names && RULES.nameRules[profile.names];
  const number = (...keys) => keys.map(key => parseInt(values[key], 10)).find(n => !Number.isNaN(n));
  const names = rule && {...rule, max: number('maxbibnames', 'maxnames') ?? rule.max, min: number('minbibnames', 'minnames') ?? rule.min};
  return {style: style || 'unknown', profile: profile || null, disabled, source, names};
}

function validDate(value, full) {
  const part = s => {
    const m = /^(\d{4})(?:-(\d{2})(?:-(\d{2}))?)?$/.exec(s);
    if (!m || (full && !m[3])) return false;
    const y = Number(m[1]), month = Number(m[2]), day = Number(m[3]);
    if (m[2] && (month < 1 || month > 12)) return false;
    if (m[3]) {
      const leap = y % 4 === 0 && (y % 100 !== 0 || y % 400 === 0);
      const days = [31, leap ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
      if (day < 1 || day > days[month - 1]) return false;
    }
    return true;
  };
  const parts = value.split('/');
  return parts.length <= (full ? 1 : 2) && parts.every(s => !s ? !full && parts.length === 2 : part(s)) && parts.some(Boolean);
}

function validISBN(text) {
  const s = text.replace(/[-\s]/g, '').toUpperCase();
  if (/^\d{9}[\dX]$/.test(s)) return [...s].reduce((sum, c, i) => sum + (c === 'X' ? 10 : +c) * (10 - i), 0) % 11 === 0;
  if (/^97[89]\d{10}$/.test(s)) return [...s].reduce((sum, c, i) => sum + +c * (i % 2 ? 3 : 1), 0) % 10 === 0;
  return false;
}

function unprotected(text) {
  let out = '', depth = 0;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (escaped(text, i)) { out += ' '; continue; }
    if (c === '{') depth++;
    else if (c === '}') depth--;
    else out += depth ? ' ' : c;
  }
  return out;
}

// Hide mathematical expressions before checking literal text. Preserve offsets
// so escape detection still counts the original backslashes correctly.
function literalText(text) {
  let out = '', close = '';
  for (let i = 0; i < text.length; i++) {
    if (!escaped(text, i)) {
      if (close && text.startsWith(close, i)) {
        out += ' '.repeat(close.length); i += close.length - 1; close = ''; continue;
      }
      const pair = !close && RULES.mathPairs.find(([open]) => text.startsWith(open, i));
      if (pair) {
        close = pair[1]; out += ' '.repeat(pair[0].length); i += pair[0].length - 1; continue;
      }
    }
    out += close ? ' ' : text[i];
  }
  return out;
}

// Biber's control file (main.bcf) lists every cited key, from every chapter.
const xmlText = s => s.replace(/&(lt|gt|quot|apos|amp);/g, (m, e) => ({lt: '<', gt: '>', quot: '"', apos: "'", amp: '&'})[e]);
export const isBcf = text => /<bcf:controlfile\b/.test(text);

export function citedKeys(files = []) {
  const found = new Map();
  let all = false;
  // A key with # is a macro parameter, such as \cite{#1} in \newcommand.
  const cite = (key, at) => {
    if (key === '*' && at.nocite) all = true;
    else if (key && !key.includes('#') && !found.has(key)) found.set(key, at);
  };
  for (const file of files) {
    if (isBcf(file.text)) {
      const lineAt = lineIndex(file.text);
      for (const m of file.text.matchAll(/<bcf:citekey\b([^>]*)>([^<]*)<\/bcf:citekey>/g)) {
        cite(xmlText(m[2]).trim(), {name: file.name || 'main.bcf', line: lineAt(m.index), bcf: true, nocite: /\bnocite="1"/.test(m[1])});
      }
      continue;
    }
    // Code examples are not citations: blank them, keeping line breaks so
    // line numbers still match the file. Inline \\verb and \\lstinline go
    // first, because their text may hold a % sign.
    const blank = part => part.replace(/[^\n]/g, ' ');
    const text = stripComments(file.text.replace(/\r\n?/g, '\n').replace(new RegExp(RULES.inlineCode, 'g'), blank))
      .replace(/\\begin{(verbatim\*?|lstlisting|minted|comment)}[\s\S]*?\\end{\1}/g, blank);
    const lineAt = lineIndex(text);
    // Only multicite commands consume another braced group. Ordinary
    // citations can be followed by grouped prose, which is not another key.
    const commands = new RegExp(RULES.citationSignatures.command, 'gi');
    for (const m of text.matchAll(commands)) {
      let rest = text.slice(m.index + m[0].length);
      const multi = new RegExp(RULES.citationSignatures.multi, 'i').test(m[1]);
      const volume = new RegExp(RULES.citationSignatures.volume, 'i').test(m[1]);
      if (multi) rest = rest.replace(/^\s*(?:\([^)]*\)\s*){0,2}/, '');
      do {
        rest = rest.replace(/^\s*(?:\[[^\]]*\]\s*){0,2}/, '');
        if (volume) {
          const number = /^{([^{}]*)}/.exec(rest);
          if (!number) break;
          rest = rest.slice(number[0].length).replace(/^\s*(?:\[[^\]]*\]\s*){0,2}/, '');
        }
        const group = /^{([^{}]*)}/.exec(rest);
        if (!group) break;
        for (const key of group[1].split(',')) {
          cite(key.trim(), {name: file.name || '.tex file', line: lineAt(m.index), nocite: m[1].toLowerCase() === 'nocite'});
        }
        rest = rest.slice(group[0].length);
      } while (multi);
    }
  }
  return {found, all};
}

// The safe fix for a finding, as {edit}, or {} when it needs a person.
function fixFor(id, entry, field = id) {
  const span = entry.spans[field], inner = span && single(span);
  if (inner === null || inner === undefined) return {};
  let fix = null;
  // Only plain text: inside a command's argument (\ref{sec:a_b}, \emph{...}) an escape could change its meaning.
  if (id === 'special' && !RULES.nameFields.includes(field) && !/\\[A-Za-z@]/.test(inner)) {
    // Escape only the characters the check flagged: outside math, not escaped.
    const literal = literalText(inner);
    let out = '';
    for (let i = 0; i < inner.length; i++) {
      if (/[&%_#]/.test(literal[i]) && !escaped(literal, i)) out += '\\';
      out += inner[i];
    }
    if (out !== inner) fix = fixField(span, 'Escape the special characters', rewrap(span, out));
  } else if (id === 'doi') {
    // A DOI written as a link or with doi: in front: keep only the DOI itself.
    const bare = /^\s*(?:https?:\/\/(?:dx\.)?doi\.org\/|doi:\s*)(\S+)\s*$/i.exec(inner)?.[1];
    if (bare && !bare.includes('%') && new RegExp(RULES.checks.doi.pattern, 'i').test(bare)) fix = fixField(span, 'Keep only the DOI', rewrap(span, bare));
  } else if (id === 'month') {
    const word = inner.trim().toLowerCase().replace(/\.$/, '');
    const n = RULES.monthNames.indexOf(word) + 1 || RULES.months.indexOf(word) + 1 || (word === 'sept' ? 9 : 0);
    if (n) fix = fixField(span, 'Use the month number', '{' + n + '}');
  } else if (id === 'year' && !entry.fields.date && /^\d{4}-\d{2}(?:-\d{2})?$/.test(inner.trim()) && validDate(inner.trim())) {
    // A full ISO date belongs in date; the value is unchanged.
    fix = fixField(span, 'Move this date into the date field', span.raw, 'date');
  } else if (id === 'language' && RULES.languageCodes[inner.trim().toLowerCase()]) {
    fix = fixField(span, 'Write the language name', rewrap(span, RULES.languageCodes[inner.trim().toLowerCase()]));
  } else if (id === 'exportNote') {
    // Publisher: X becomes publisher = {X}; Accessed: YYYY-MM-DD becomes the
    // access date of the entry's URL. Only into a field the entry lacks.
    const [, label, rest] = exportNote(inner) || [];
    const target = RULES.exportNotes[label];
    const ok = target === 'publisher' ? !/[{}\\]/.test(rest) : entry.fields.url && validDate(rest, true);
    if (ok && !entry.fields[target]) fix = fixField(span, 'Move it into ' + target, rewrap(span, rest), target);
  }
  return fix ? {edit: fix} : {};
}

const exportNote = text => {
  const m = /^\s*([A-Za-z]+)\s*:\s*([\s\S]*?)\s*$/.exec(text);
  return m && Object.hasOwn(RULES.exportNotes, m[1].toLowerCase()) && m[2] ? [m[0], m[1].toLowerCase(), m[2]] : null;
};
const bareDoi = doi => doi.trim().replace(/^(?:https?:\/\/(?:dx\.)?doi\.org\/|doi:)\s*/i, '').toLowerCase();
// Letters in a title or journal name, without commands and braces.
const plain = text => text.replace(/\\[A-Za-z]+/g, ' ').replace(/[{}]/g, '');

// Fixes that change more than one field value. Each cut is {start, end,
// text} in the source; one fix covers them all and keeps what lies between.
function combine(bib, cuts, label, before, after) {
  cuts = cuts.filter(Boolean).sort((a, b) => a.start - b.start);
  if (!cuts.length) return null;
  const start = cuts[0].start, end = Math.max(...cuts.map(c => c.end));
  let text = '', at = start;
  for (const cut of cuts) {
    if (cut.start >= at) text += bib.slice(at, cut.start) + cut.text;
    at = Math.max(at, cut.end);
  }
  text += bib.slice(at, end);
  return {label, start, end, text, source: bib.slice(start, end), before, after};
}
// Removing a field takes its comma too: the one after it, or before the
// last field. A field alone on its line goes with the line.
function fieldCut(bib, entry, name) {
  const span = entry.spans[name];
  if (!span) return null;
  let start = span.start, end = span.end;
  const comma = /^\s*,/.exec(bib.slice(end));
  if (comma) {
    end += comma[0].length;
    const indent = /[ \t]*$/.exec(bib.slice(0, start))[0].length, rest = /^[ \t]*(?:\r?\n|$)/.exec(bib.slice(end));
    if (rest && (start - indent === 0 || bib[start - indent - 1] === '\n')) { start -= indent; end += rest[0].length; }
    else end += /^[ \t]*/.exec(bib.slice(end))[0].length;
  } else {
    const before = /,\s*$/.exec(bib.slice(entry.start, start));
    if (!before) return null;
    start = entry.start + before.index;
  }
  return {start, end, text: ''};
}
const shown = (bib, entry, names) => names.filter(n => entry.spans[n]).map(n => (entry.spans[n].name + ' = ' + entry.spans[n].raw).replace(/\s+/g, ' ')).join(', ');
function removeFields(bib, entry, names, label) {
  const present = names.filter(n => entry.spans[n]);
  const cuts = present.map(n => /^\s*,/.test(bib.slice(entry.spans[n].end)) ? fieldCut(bib, entry, n) : null);
  // The last field has no comma after it: take the comma before it instead,
  // looking past fields that go too, so no comma is left dangling.
  for (const [n, name] of present.entries()) {
    if (cuts[n]) continue;
    const span = entry.spans[name];
    let at = span.start;
    for (;;) {
      while (at > entry.start && /\s/.test(bib[at - 1])) at--;
      const covered = cuts.find(cut => cut && cut.start < at && cut.end >= at);
      if (!covered) break;
      at = covered.start;
    }
    if (bib[at - 1] !== ',') return null;
    cuts[n] = {start: at - 1, end: span.end, text: ''};
  }
  return cuts.length ? combine(bib, cuts, label, shown(bib, entry, present), '(removed)') : null;
}
// The @type at the start of an entry, as a cut that writes another type.
function typeCut(bib, entry, type) {
  const old = /^@\w+/.exec(bib.slice(entry.start))[0];
  return {start: entry.start, end: entry.start + old.length, text: '@' + type, old};
}

// IEEE's abbreviation of a journal or conference name: listed words
// abbreviated, connecting words left out, everything else kept as written,
// including braced or command text. changed lists the words it touched.
export function abbreviateName(name, rules = RULES) {
  const words = splitTop(name.trim(), ' ').filter(Boolean), out = [], changed = [];
  for (const [n, word] of words.entries()) {
    if (rules.ieee.connectors.includes(word.toLowerCase()) && n > 0 && n < words.length - 1) { changed.push(word); continue; }
    if (n === 0 && /^the$/i.test(word) && words.length > 1) { changed.push(word); continue; }
    const m = /^([(\[]*)([A-Za-z]+)([).,:;\]]*)$/.exec(word);
    const short = m && !/^[A-Z]{2,}$/.test(m[2]) && rules.ieee.words[m[2].toLowerCase()];
    if (short) {
      out.push(m[1] + short + m[3].replace(/^\./, ''));
      changed.push(word);
    } else out.push(word);
  }
  // A one-word name, such as Nature, is not abbreviated.
  if (plain(name).trim().split(/\s+/).length < 2) return {text: name, changed: []};
  return {text: out.join(' '), changed};
}

// Words a pair of braces keeps capitalized in a title: Title-like words
// (Capital then lowercase), not acronyms; command arguments do not count.
function bracedTitleWords(text) {
  const words = [];
  let depth = 0, buffer = '';
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (escaped(text, i)) { if (depth) buffer += c; continue; }
    if (c === '{') {
      const command = depth === 0 && /\\[A-Za-z@]+\s*$/.test(text.slice(0, i));
      depth += command ? 0 : 1;
      if (command) { const end = valueEnd(text.slice(i)); if (end > 0) i += end; }
      continue;
    }
    if (c === '}') { depth = Math.max(0, depth - 1); if (!depth) buffer += ' '; continue; }
    if (depth) buffer += c;
  }
  for (const word of buffer.split(/[\s-]+/)) if (/^\p{Lu}\p{Ll}/u.test(word)) words.push(word.replace(/[^\p{L}]+$/u, ''));
  return words;
}

// Findings that say the same thing (same check, field, and advice) about
// several entries, as one group each, in the order they first appear.
export function groupFindings(findings) {
  const groups = new Map();
  for (const f of findings) {
    const id = [f.id, f.severity, f.field, f.fix].join('\n');
    if (!groups.has(id)) groups.set(id, []);
    groups.get(id).push(f);
  }
  return [...groups.values()];
}

// Style-independent counts: how consistent the library is, whatever the style.
function consistency(entries, rules) {
  const articles = entries.filter(e => (rules.aliases[e.type] || e.type) === 'article');
  const journals = articles.map(e => plain(e.fields.journaltitle || e.fields.journal || '').trim()).filter(Boolean);
  const abbreviated = journals.filter(j => /\b[A-Za-z]{2,}\.(?:\s|$)/.test(j)).length;
  return {
    titles: entries.filter(e => e.fields.title).length,
    capsTitles: entries.filter(e => { const t = plain(e.fields.title || ''); return /\p{Lu}{2,}\s+\p{Lu}{2,}/u.test(t) && !/\p{Ll}/u.test(t); }).length,
    journals: journals.length,
    lowercaseJournals: journals.filter(j => !/\p{Lu}/u.test(j)).length,
    abbreviatedJournals: abbreviated, fullJournals: journals.length - abbreviated,
    articles: articles.length,
    articlesWithDoi: articles.filter(e => e.fields.doi?.trim()).length
  };
}

// Author lists: how many names print with the options in force, against
// the style's rule (RULES.nameRules).
function authorCount(entry, note, names) {
  const list = splitTop(entry.fields.author, ' and ').map(s => s.trim()).filter(Boolean);
  const others = list.at(-1)?.toLowerCase() === 'others';
  const count = list.length - (others ? 1 : 0);
  if (!count) return;
  const printed = count > names.max ? Math.min(names.min, count) : count;
  const enough = names.exact ? printed === names.first : printed >= names.first;
  if (others) { if (!enough) note('others', 'author', names.rule); return; }
  if (count <= names.all ? printed !== count : !enough) note('nameCount', 'author', names.rule + ' ' + names.setting);
}

// Checks against the IEEE Reference Guide (RULES.ieee), with safe fixes.
function ieeeChecks(bib, entry, type, note, safe, rules) {
  const f = entry.fields, ieee = rules.ieee, has = field => Boolean(f[field]?.trim());
  const preprintJournal = ['journal', 'journaltitle'].find(field => new RegExp(ieee.arxivJournal, 'i').test(f[field] || ''));
  const arxivEprint = has('eprint') && /^arxiv$/i.test((f.eprinttype || f.archiveprefix || '').trim());
  const published = !preprintJournal && (has('journal') || has('journaltitle') || has('booktitle'));
  const preprint = !published && (preprintJournal || arxivEprint || /^10\.48550\/arxiv\./i.test(f.doi?.trim() || '') ||
    (['misc', 'online'].includes(type) && /arxiv\.org\/(?:abs|pdf)\//i.test(f.url || '')));
  // Journal and conference names: abbreviate with IEEE's list.
  const nameFields = [];
  if (type === 'article' && !preprintJournal) nameFields.push(['journaltitle', 'ieeeJournal'], ['journal', 'ieeeJournal']);
  if (type === 'inproceedings') nameFields.push(['booktitle', 'ieeeConference']);
  if (has('eventtitle')) nameFields.push(['eventtitle', 'ieeeConference']);
  for (const [field, id] of nameFields) {
    if (!has(field)) continue;
    const short = abbreviateName(f[field], rules);
    if (!short.changed.length) continue;
    const span = entry.spans[field], inner = span && single(span);
    const edit = typeof inner === 'string' && abbreviateName(inner, rules);
    note(id, field, '', safe(edit && edit.text !== inner && fixField(span, 'Abbreviate the name', rewrap(span, edit.text))));
  }
  if (type === 'article' && !preprint && !has('month') && !/^\d{4}-\d{2}/.test(f.date?.trim() || '')) note('ieeeMonth', 'month');
  if (type === 'article' && /^\d{5,}$/.test(f.number?.trim() || '') && !has('pages') && !has('eid')) {
    note('ieeeArticleNumber', 'number', '', safe(fixField(entry.spans.number, 'Move it to eid', entry.spans.number.raw, 'eid')));
  }
  if (type === 'article' && /^\d{5,}$/.test(f.pages?.trim() || '') && !has('eid')) {
    note('ieeePages', 'pages', '', safe(fixField(entry.spans.pages, 'Move it to eid', entry.spans.pages.raw, 'eid')));
  }
  if (type === 'inproceedings') {
    for (const field of ['publisher', 'organization']) {
      if (has(field)) note('ieeePublisher', field, field, safe(removeFields(bib, entry, [field], 'Remove ' + field)));
    }
    if (has('series')) {
      if (new RegExp(ieee.acronymSeries).test(f.series)) note('ieeeSeries', 'series', '', safe(removeFields(bib, entry, ['series'], 'Remove series')));
      else note('ieeeSeriesTitle', 'series');
    }
  }
  if (ieee.doiTypes.includes(type) && has('doi') && has('url')) {
    note('ieeeUrl', 'url', '', safe(removeFields(bib, entry, ['url', 'urldate'], has('urldate') ? 'Remove url and urldate' : 'Remove url')));
  }
  if (ieee.bookTypes.includes(type) && !has('location') && !has('address')) note('ieeeLocation', 'location');
  const states = ieee.usStates.split(' ');
  for (const field of ieee.locationFields) {
    const span = entry.spans[field], inner = span && single(span);
    const state = /,\s*([A-Z]{2})\s*$/.exec(f[field] || '')?.[1];
    if (state && states.includes(state)) {
      note('ieeeUsa', field, '', safe(typeof inner === 'string' && fixField(span, 'Add USA', rewrap(span, inner.replace(/\s*$/, '') + ', USA'))));
    }
  }
  if (preprint && type !== 'unpublished') {
    let edit = null;
    const span = preprintJournal && entry.spans[preprintJournal];
    const id = new RegExp(ieee.arxivId, 'i').exec((f[preprintJournal] || '') + ' ' + (/^abs\//i.test(f.volume || '') ? 'arxiv:' + f.volume.slice(4) : ''))?.[1];
    if (!span) {
      const cut = typeCut(bib, entry, 'unpublished');
      edit = combine(bib, [cut], 'Make it @unpublished', cut.old + '{' + entry.key, '@unpublished{' + entry.key);
    } else if (has('eprint') || id) {
      // The journal line becomes the arXiv number; the type becomes @unpublished.
      const cut = typeCut(bib, entry, 'unpublished');
      const eprint = has('eprint') ? fieldCut(bib, entry, preprintJournal)
        : {start: span.start, end: span.end, text: 'eprint' + span.eq + '{' + id + '},' + (span.eq.includes('\n') ? '\n' : ' ') + 'eprinttype' + span.eq + '{arxiv}'};
      const volume = /^abs\//i.test(f.volume || '') ? fieldCut(bib, entry, 'volume') : null;
      edit = eprint && combine(bib, [cut, eprint, volume], 'Make it an IEEE preprint',
        cut.old + '{' + entry.key + ', ' + shown(bib, entry, [preprintJournal, ...(volume ? ['volume'] : [])]),
        '@unpublished{' + entry.key + ', ' + (has('eprint') ? 'eprint = {' + f.eprint.trim() + '}' : 'eprint = {' + id + '}, eprinttype = {arxiv}'));
    }
    note('ieeePreprint', 'entry type', '', safe(edit));
  }
  if (published) {
    for (const field of ['note', 'addendum']) {
      if (new RegExp(ieee.arxivNote, 'i').test(f[field] || '')) note('ieeeArxivNote', field, '', safe(removeFields(bib, entry, [field], 'Remove the ' + field)));
    }
    if (arxivEprint) note('ieeeArxivEprint', 'eprint', '', safe(removeFields(bib, entry, ieee.eprintFields, 'Remove the eprint fields')));
  }
}

export function checkReferences({bib = '', preamble = '', metadata = '', tex = [], unused = false, allEntries = false} = {}, rules = RULES) {
  const parsed = parseBib(bib), style = detectStyle(preamble, metadata), findings = [];
  // A finding points at the field when the entry has it, else at the entry.
  // Location: line, and start/end offsets in bib (or file and line for .tex).
  const place = (entry, field) => {
    const span = entry?.spans[field] || entry;
    return span ? {line: span.line, start: span.start, end: span.end} : {};
  };
  const add = (id, key, field, detail = '', where = {}, extra = {}) => {
    const rule = rules.checks[id], [href, guide] = rules.guides[rule.guide];
    findings.push({id, severity: rule.severity, key, field,
      fix: rule.fix.replaceAll('{detail}', detail), href, guide, ...where, ...extra});
  };
  const matches = (id, value) => new RegExp(rules.checks[id].pattern, 'i').test(value);
  for (const e of parsed.errors) {
    add(e.id, e.key, e.field, e.detail, e.line ? {line: e.line, start: e.start, end: e.end, entry: e.entry} : {}, e.edit ? {edit: e.edit} : {});
  }
  if (!parsed.entries.length) add('empty', '(file)', 'entry');
  if (!style.profile) add('style', '(preamble.tex)', 'style', style.style);
  const keys = new Map(), folded = new Map(), sources = new Map(), people = new Map();
  const citations = citedKeys(tex), checked = [];
  const citedFolded = new Set([...citations.found.keys()].map(k => k.toLowerCase()));
  const citedOnly = !allEntries && !citations.all && citations.found.size > 0;
  for (const entry of parsed.entries) {
    const {key, fields: f} = entry;
    const type = rules.aliases[entry.type] || entry.type;
    // Shorthands: the finding's place, and add() for this entry.
    const here = field => place(entry, field === 'key' ? null : field);   // a key finding is about the entry, not a key field
    const note = (id, field, detail, extra) => add(id, key, field, detail, {...here(field), entry: place(entry)}, extra);
    const also = other => ({related: place(other)});
    // An edit for this entry, when it has one and the entry parsed cleanly.
    const safe = edit => edit && !entry.broken ? {edit} : {};
    if (keys.has(key)) note('duplicate', 'key', '', also(keys.get(key)));
    else keys.set(key, entry);
    const twin = folded.get(key.toLowerCase());
    if (twin && twin.key !== key) note('keyCase', 'key', twin.key, also(twin));
    if (!twin) folded.set(key.toLowerCase(), entry);
    if (matches('keyBreak', key)) note('keyBreak', 'key');
    else if (!matches('key', key)) note('key', 'key');
    if (unused && tex.length && !citations.all && !citations.found.has(key) && !citedFolded.has(key.toLowerCase())) note('unused', 'key');
    // With citations supplied, only the cited entries get the field checks.
    if (citedOnly && !citedFolded.has(key.toLowerCase())) continue;
    checked.push(entry);
    if (type === 'xdata') { note('unsupported', 'entry', '@xdata inheritance'); continue; }
    const inherited = f.crossref || f.xdata;
    if (inherited) note('unsupported', f.crossref ? 'crossref' : 'xdata', 'inherited fields from ' + inherited);
    const expectations = rules.types[type];
    if (!expectations) note('type', 'entry type', type);
    // An article with no identifier gets one point about it, not one per field.
    const unidentified = !inherited && rules.identifierTypes.includes(type) && !rules.identifierFields.some(field => f[field]?.trim());
    // No missing-field claims when inheritance may supply them, or when a
    // syntax error may have hidden fields.
    if (expectations && !inherited && !entry.broken) {
      for (const [kind, groups] of [['required', expectations.required],
        ['recommended', [...expectations.recommended, ...(style.profile?.recommend?.[type] || [])]]]) {
        for (const group of new Set(groups)) {
          if (unidentified && group.split('|').every(field => rules.identifierFields.includes(field))) continue;
          if (!group.split('|').some(field => f[field]?.trim()) &&
              !(group === 'type' && ['phdthesis', 'mastersthesis'].includes(entry.type))) note(kind, group, group.replaceAll('|', ' or '));
        }
      }
    }
    // Under IEEE, a URL next to a DOI gets one point (ieeeUrl): remove it, or keep it with urldate.
    const doiFirst = style.profile?.ieee && f.doi?.trim() && rules.ieee.doiTypes.includes(type);
    if (f.url && !f.urldate && !doiFirst) note('access', 'urldate');
    const linked = !f.url && rules.urlTextFields.find(field => f[field] && new RegExp(rules.urlText, 'i').test(f[field]));
    if (linked) note('urlText', linked, linked);
    if (f.urldate && !validDate(f.urldate)) note('urldate', 'urldate');
    for (const field of ['date', 'urldate', 'origdate', 'eventdate']) {
      if (f[field] && !validDate(f[field], field === 'urldate') && !(field === 'urldate' && !validDate(f.urldate))) note('date', field);
    }
    if (matches('language', f.language || '')) note('language', 'language', '', fixFor('language', entry));
    const exported = f.note && exportNote(f.note);
    if (exported) note('exportNote', 'note', exported[0].trim().split(':')[0] + ': …', fixFor('exportNote', entry, 'note'));
    if (unidentified) note('noIdentifier', 'doi|url|isbn');
    for (const field of ['year', 'month', 'doi']) {
      if (f[field] && !matches(field, f[field])) note(field, field, '', fixFor(field, entry));
    }
    if (f.date && (f.year || f.month)) note('dateOverrides', 'date');
    if (f.isbn && !validISBN(f.isbn)) note('isbn', 'isbn');
    if (f.url) {
      if (!matches('url', f.url)) note('url', 'url');
      if (matches('http', f.url)) note('http', 'url');
      // Under IEEE, ieeeUrl below covers a URL next to a DOI.
      if (!doiFirst && f.doi && matches('doiUrl', f.url) && f.url.replace(new RegExp(rules.checks.doiUrl.pattern, 'i'), '').toLowerCase() === f.doi.toLowerCase()) note('doiUrl', 'url');
    }
    if (f.urldate && !f.url && !linked) note('urldateAlone', 'urldate', '', safe(removeFields(bib, entry, ['urldate'], 'Remove the access date')));
    for (const field of rules.articleNumberFields) {
      if (f[field]?.trim()) note('articleNumber', field, field, safe(!f.eid && entry.spans[field] && fixField(entry.spans[field], 'Rename it eid', entry.spans[field].raw, 'eid')));
    }
    if (style.names && f.author) authorCount(entry, note, style.names);
    if (style.profile?.ieee) ieeeChecks(bib, entry, type, note, safe, rules);
    for (const field of rules.ignoredFields) if (f[field]) note('ignored', field);
    for (const field of style.disabled) if (f[field]) note('disabled', field, field);
    if (type === 'misc' && (f.journal || f.journaltitle)) note('miscArticle', 'entry type');
    for (const field of rules.nameFields) {
      if (!f[field]) continue;
      const seen = new Set();
      for (const name of splitTop(f[field], ' and ').map(s => s.trim())) {
        const same = name.replace(/[.\s{}]/g, '').toLowerCase();
        if (same && seen.has(same)) note('nameTwice', field, name);
        seen.add(same);
        if (name.startsWith('{') && name.endsWith('}')) continue;
        for (const id of ['organization', 'separators', 'particle']) if (matches(id, name)) note(id, field);
        const parts = splitTop(name, ',').map(s => s.trim());
        if (parts.length > 3 || (parts.length === 2 && parts[0].split(/\s+/).length > 1 && parts[1].split(/\s+/).length > 1)) note('commas', field);
        if (parts.length < 3 && matches('suffix', name)) note('suffix', field);
        const words = name.split(/\s+/), family = (parts.length > 1 ? parts[0] : words.at(-1)).toLowerCase();
        const given = parts.length > 1 ? parts.at(-1) : words.slice(0, -1).join(' ');
        const identity = family + ':' + (given.match(/[A-Za-z]/)?.[0] || '').toLowerCase();
        const form = family + ':' + given.replace(/[.\s{}]/g, '').toLowerCase();
        if (given && people.has(identity) && people.get(identity).form !== form) note('nameForms', field, people.get(identity).name + ' (' + people.get(identity).key + ')');
        else if (given) people.set(identity, {form, name, key});
      }
    }
    if (style.profile?.sentenceCase && (!f.langid || style.profile.languages.includes(f.langid.toLowerCase())) &&
        (!style.profile.sentenceTypes || style.profile.sentenceTypes.includes(type))) {
      for (const field of style.profile.sentenceFields || rules.titleFields) {
        if (!f[field]) continue;
        const raw = unprotected(literalText(f[field]));
        const words = [...raw.matchAll(new RegExp(rules.checks.capitals.pattern, 'g'))]
          .filter(m => raw.slice(0, m.index).trim() || new RegExp(rules.checks.capitals.firstWordPattern).test(m[0])).map(m => m[0]);
        if (words.length) note('capitals', field, [...new Set(words)].join(', '));
        if (style.profile.ieee && field === 'title') {
          // Title Case kept by braces: the whole title in a second pair, or many braced words.
          const first = plain(f.title).trim().split(/\s+/)[0].replace(/[^\p{L}]+$/u, '');
          const kept = bracedTitleWords(f.title).filter((word, n) => n > 0 || word !== first);
          const whole = /^\s*{/.test(f.title) && valueEnd(f.title.trim()) === f.title.trim().length - 1;
          if ((whole && kept.length >= 2) || kept.length >= 4) note('ieeeTitleCase', 'title', [...new Set(kept)].join(', '));
        }
      }
    }
    for (const [field, value] of Object.entries(f)) {
      if (matches('encoding', value)) note('encoding', field);
      if (!rules.verbatimFields.includes(field)) {
        const literal = literalText(value);
        const chars = [...literal.matchAll(new RegExp(rules.checks.special.pattern, 'g'))];
        if (chars.some(m => !escaped(literal, m.index))) note('special', field, '', fixFor('special', entry, field));
      }
    }
    const ids = [f.doi?.trim() && 'doi:' + bareDoi(f.doi), f.title && 'title:' + f.title.normalize('NFKD').replace(/[^\p{L}\p{N}]/gu, '').toLowerCase()].filter(Boolean);
    const duplicate = ids.map(id => sources.get(id)).find(Boolean);
    if (duplicate && duplicate.key !== key) note('duplicateEntry', 'doi/title', duplicate.key, also(duplicate));
    for (const id of ids) sources.set(id, entry);
  }
  for (const [key, cited] of citations.found) {
    if (keys.has(key)) continue;
    const where = {file: cited.name, line: cited.line}, twin = folded.get(key.toLowerCase());
    if (twin) add('citeCase', key, 'citation', twin.key, where, {related: place(twin)});
    else add('missing', key, 'citation', cited.bcf ? 'the chapter that cites it' : cited.name, where);
  }
  const order = Object.keys(rules.severities);
  findings.sort((a, b) => order.indexOf(a.severity) - order.indexOf(b.severity));
  const skipped = parsed.entries.length - checked.length;
  return {style: style.style, styleSource: style.source, ieee: style.profile?.ieee ? {url: rules.ieee.url, version: rules.ieee.version} : null,
    entries: parsed.entries.length, checked: checked.length, skipped, findings,
    consistency: consistency(checked, rules), citedOnly,
    coverage: (tex.length ? 'Only the supplied files were checked for citations.' : 'No chapters or main.bcf supplied; citation coverage was not checked.') +
      (citedOnly && skipped ? ' Fields were checked only in the ' + checked.length + ' cited ' + (checked.length === 1 ? 'entry' : 'entries') + '.' : '')};
}
