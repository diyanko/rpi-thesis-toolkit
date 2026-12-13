#!/usr/bin/env python3
"""Synthetic bibliography and browser-control checks; no TeX compilation.

Uses the existing Chrome helper, without adding a JS runtime dependency.
Run: python3 scripts/tests/test_bibcheck.py
"""
import json
import re
import shutil
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_site
from chrome import Chrome, LocalServer
from common import ROOT, find_chrome


BOOK = '@book{key, author={Alice Smith}, title={An example}, date={2024}, publisher={Example Press}}'
ARTICLE = '@article{key, author={Alice Smith}, title={An example}, date={2024}, journaltitle={Example Journal}, volume={1}, pages={1--9}}'
NUMERIC = r'\usepackage[style=numeric]{biblatex}'
FIXTURE_DIR = Path(__file__).resolve().parent / 'bibcheck_fixtures'
ACM_PAPER, ACM_ARTICLE = '10.5555/3313831.3376000', '10.5555/3450000'
# Expected (finding id, key) pairs for each synthetic export, with no preamble
# and no chapters (bibcheck_fixtures/README.txt says what each imitates).
FIXTURES = {
    'zotero': {('language', 'smith_example_2021'), ('exportNote', 'smith_example_2021'), ('ignored', 'smith_example_2021'),
               ('language', 'garcia_methods_2018'), ('urldate', 'noauthor_example_nodate'), ('language', 'noauthor_example_nodate'),
               ('exportNote', 'noauthor_example_nodate'), ('recommended', 'noauthor_example_nodate')},
    'betterbibtex': {('access', 'exampleMaterialsDatabase'), ('ignored', 'smithExampleThinfilmGrowth2021'),
                     ('urldateAlone', 'smithExampleThinfilmGrowth2021')},
    'scholar': {('nameTwice', 'patel2020preprint'), ('urlText', 'example2020data'), ('noIdentifier', 'smith2021example'),
                ('noIdentifier', 'lee2019sample'), ('noIdentifier', 'patel2020preprint'), ('recommended', 'patel2020preprint')},
    'ieee': {('month', '9123456'), ('doi', '8765432'), ('ignored', '9123456'), ('ignored', '8765432')},
    'acm': {('access', ACM_PAPER), ('access', ACM_ARTICLE), ('doiUrl', ACM_PAPER), ('doiUrl', ACM_ARTICLE),
            ('ignored', ACM_PAPER), ('ignored', ACM_ARTICLE), ('articleNumber', ACM_ARTICLE), ('recommended', ACM_ARTICLE)},
}
IEEE = r'\usepackage[backend=biber,style=ieee]{biblatex}'
# What style=ieee adds to each fixture (the IEEE Reference Guide checks), and
# the general points that ieeeUrl replaces there.
IEEE_REPLACED = {('doiUrl', ACM_PAPER), ('doiUrl', ACM_ARTICLE), ('access', ACM_PAPER), ('access', ACM_ARTICLE)}
IEEE_FIXTURES = {
    'zotero': {('ieeeJournal', 'smith_example_2021'), ('ieeeUrl', 'smith_example_2021'), ('ieeeUsa', 'garcia_methods_2018')},
    'betterbibtex': {('ieeeJournal', 'smithExampleThinfilmGrowth2021'), ('capitals', 'smithExampleThinfilmGrowth2021')},
    'scholar': {('ieeeConference', 'lee2019sample'), ('ieeePublisher', 'lee2019sample'), ('ieeeJournal', 'smith2021example'),
                ('ieeeMonth', 'smith2021example'), ('ieeePreprint', 'patel2020preprint')},
    'ieee': {('ieeeJournal', '9123456'), ('ieeeConference', '8765432'), ('capitals', '9123456'), ('capitals', '8765432')},
    'acm': {('ieeeConference', ACM_PAPER), ('ieeePublisher', ACM_PAPER), ('ieeeSeries', ACM_PAPER), ('ieeeUrl', ACM_PAPER),
            ('ieeeUrl', ACM_ARTICLE), ('capitals', ACM_PAPER), ('capitals', ACM_ARTICLE)},
}
BCF = '''<?xml version="1.0" encoding="UTF-8"?>
<bcf:controlfile version="3.10" bltxversion="3.19" xmlns:bcf="https://sourceforge.net/projects/biblatex">
  <bcf:section number="0">
    <bcf:citekey order="1" intorder="1">key</bcf:citekey>
    <bcf:citekey order="2" intorder="1">a&amp;b</bcf:citekey>
  </bcf:section>
</bcf:controlfile>
'''

@unittest.skipUnless(find_chrome(), 'no Chrome or Chromium')
class BibCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        def dynamic(path, query):
            if path == '/test.html':
                return (b'<script type="module">import * as api from "/bibcheck/core.js"; import * as list from "/bibcheck/list.js"; window.list = list; window.api = api;</script>', 'text/html')
        cls.server = LocalServer(ROOT / 'site', dynamic)
        cls.browser = Chrome(find_chrome())
        cls.browser.open(cls.server.url + '/test.html')
        cls.browser.evaluate("new Promise((resolve, reject) => { let n = 0; const poll = () => window.api ? resolve(true) : ++n > 100 ? reject(Error('module did not load')) : setTimeout(poll, 20); poll(); })")

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.server.close()

    def check(self, bib=BOOK, **options):
        return self.browser.evaluate('api.checkReferences(' + json.dumps({'bib': bib, **options}) + ')')

    def ids(self, bib=BOOK, **options):
        return {f['id'] for f in self.check(bib, **options)['findings']}

    def test_starter_is_clean_with_and_without_preamble(self):
        bib = (ROOT / 'references.bib').read_text()
        preamble = (ROOT / 'preamble.tex').read_text()
        metadata = (ROOT / 'metadata.tex').read_text()
        chapters = [{'name': str(p.relative_to(ROOT)), 'text': p.read_text()}
                    for folder in ('chapters', 'appendices') for p in (ROOT / folder).glob('*.tex')]
        self.assertEqual(self.check(bib)['findings'], [])
        self.assertEqual(self.check(bib, preamble=preamble, metadata=metadata, tex=chapters)['findings'], [])

    def test_parser_preserves_nested_protection_quotes_and_escaped_braces(self):
        bib = r'''% @book{ignored, title={Ignore}}
@string{press = "Example" # " Press"}
@comment{A comment with @online{nested}}
@book(key, author="Alice Smith", title={{NASA} and \{a\}}, date=2024, publisher=press)
'''
        self.assertEqual(self.ids(bib), set())
        data = self.browser.evaluate('api.parseBib(' + json.dumps(bib) + ')')
        self.assertEqual(data['entries'][0]['fields']['publisher'], 'Example Press')

    def test_broken_syntax_and_unknown_macros_are_not_silent(self):
        fixtures = [r'@book{broken, title={A title}', r'@book{key, title={Title} author={Alice}}',
                    r'@book{key, title={Title}, title={Again}}', r'@book{key, a field}']
        for bib in fixtures:
            with self.subTest(bib=bib):
                self.assertIn('syntax', self.ids(bib))
        self.assertIn('unsupported', self.ids('@book{k, title=unknownmacro}'))
        self.assertIn('empty', self.ids('% nothing here'))

    def test_value_components_need_delimiters_or_concatenation(self):
        for value in ('{An} {example}', '"An" "example"', '{An}junk', 'bare words', '{An} #'):
            with self.subTest(value=value):
                self.assertIn('syntax', self.ids(BOOK.replace('{An example}', value)))
        self.assertNotIn('syntax', self.ids(BOOK.replace('{An example}', '{An} # " example"')))

    def test_reference_key_fields_keep_unescaped_underscores(self):
        for field in ('crossref', 'xref', 'xdata', 'related', 'entryset', 'ids'):
            with self.subTest(field=field):
                self.assertNotIn('special', self.ids(BOOK[:-1] + ', ' + field + '={parent_2024}}'))

    def test_keys_duplicate_case_and_spaces(self):
        self.assertIn('duplicate', self.ids(BOOK + '\n' + BOOK))
        self.assertIn('keyCase', self.ids(BOOK + '\n' + BOOK.replace('key,', 'KEY,')))
        self.assertIn('key', self.ids(BOOK.replace('key,', 'bad/key!,')))

    def test_key_biber_cannot_read_may_stop_citations(self):
        for key in ('bad url', 'tab\tkey', 'brace{x'):
            with self.subTest(key=key):
                found = [f for f in self.check(BOOK.replace('key,', key + ','))['findings'] if f['id'] == 'keyBreak']
                self.assertEqual([f['severity'] for f in found], ['break'])
        self.assertNotIn('keyBreak', self.ids(BOOK.replace('key,', 'smith:2020-a,')))

    def test_urls_outside_url_and_unreadable_access_dates(self):
        for field in ('howpublished={\\url{https://example.org}}', 'note={Online at https://example.org/x}'):
            with self.subTest(field=field):
                found = [f for f in self.check(BOOK[:-1] + ', ' + field + '}')['findings'] if f['id'] == 'urlText']
                self.assertEqual(len(found), 1)
                self.assertIn('urldate', found[0]['fix'])
                self.assertIn('§3.4 p. 34', found[0]['fix'])
        self.assertNotIn('urlText', self.ids(BOOK[:-1] + ', url={https://a.org}, urldate={2024-01-01}, note={See https://b.org}}'))
        online = '@online{k, title={T}, url={https://a.org}, urldate={2023-02-30}}'
        self.assertIn('urldate', self.ids(online))
        self.assertNotIn('date', self.ids(online))
        self.assertIn('no access date prints', next(f['fix'] for f in self.check(online)['findings'] if f['id'] == 'urldate'))
        self.assertEqual(self.ids(online.replace('2023-02-30', '2024')) & {'date', 'urldate'}, {'date'})

    def test_export_leftovers_and_their_safe_fixes(self):
        for value, fixed in (('en', 'english'), ('EN', 'english'), ('en-GB', 'british'), ('de', 'german')):
            with self.subTest(value=value):
                self.assertIn('language = {' + fixed + '}', [f['edit']['after'] for f in self.check(BOOK[:-1] + ', language={' + value + '}}')['findings'] if f.get('edit')])
        for value in ('english', 'German'):
            self.assertNotIn('language', self.ids(BOOK[:-1] + ', language={' + value + '}}'))
        self.assertEqual(self.fixed(BOOK[:-1] + ', language={xx}}')[0], [])
        fixes, text = self.fixed(BOOK.replace(', publisher={Example Press}', '')[:-1] + ', note={Publisher: IEEE}}')
        self.assertIn('publisher={IEEE}', text)
        self.assertNotIn('exportNote', self.ids(text))
        online = '@online{k, title={T}, url={https://a.org}, note={Accessed: 2024-05-01}}'
        self.assertIn('urldate={2024-05-01}', self.fixed(online)[1])
        # No fix when the field exists already or the value is unclear.
        for bib in (BOOK[:-1] + ', note={Publisher: Other Press}}', BOOK[:-1] + ', note={Accessed: 2024-05-01}}',
                    online.replace('2024-05-01', 'May 2024')):
            with self.subTest(bib=bib):
                self.assertIn('exportNote', self.ids(bib))
                self.assertEqual([f for f in self.check(bib)['findings'] if f['id'] == 'exportNote' and f.get('edit')], [])
        self.assertNotIn('exportNote', self.ids(BOOK[:-1] + ', note={Published in two parts}}'))

    def test_only_cited_entries_get_field_checks_by_default(self):
        library = BOOK + '\n' + BOOK.replace('key,', 'other,').replace('An example', 'A & B') + '\n@book{bad key, title={T}}'
        tex = [{'name': 'ch.tex', 'text': r'\cite{key}'}]
        report = self.check(library, tex=tex)
        self.assertEqual((report['checked'], report['skipped']), (1, 2))
        self.assertIn('1 cited entry', report['coverage'])
        # Keys are checked everywhere: one bad key stops Biber for every citation.
        self.assertEqual({f['id'] for f in report['findings']}, {'keyBreak'})
        self.assertIn('special', self.ids(library, tex=tex, allEntries=True))
        self.assertIn('special', self.ids(library))
        self.assertIn('special', self.ids(library, tex=[{'text': r'\nocite{*}'}]))

    def test_repeated_points_group_into_one(self):
        library = '\n'.join(BOOK.replace('key,', 'k' + str(n) + ',').replace('An example', 'T' + str(n))[:-1] + ', language={en}}' for n in range(4))
        findings = self.check(library)['findings']
        groups = self.browser.evaluate('api.groupFindings(' + json.dumps(findings) + ')')
        self.assertEqual([len(g) for g in groups], [4])
        self.assertEqual([g['key'] for g in groups[0]], ['k0', 'k1', 'k2', 'k3'])

    def test_bcf_lists_cited_keys(self):
        bcf = {'name': 'main.bcf', 'text': BCF}
        report = self.check(BOOK, tex=[bcf], unused=True)
        missing = [f for f in report['findings'] if f['id'] == 'missing']
        self.assertEqual([(f['key'], f['file'], f['line']) for f in missing], [('a&b', 'main.bcf', 5)])
        self.assertIn('the chapter that cites it', missing[0]['fix'])
        self.assertNotIn('unused', {f['id'] for f in report['findings']})
        nocite = BCF.replace('>key<', ' nocite="1">*<')
        self.assertIn('unused', self.ids(BOOK, tex=[{'name': 'main.bcf', 'text': BCF.replace('>key<', '>other<')}], unused=True))
        self.assertNotIn('unused', self.ids(BOOK, tex=[{'name': 'main.bcf', 'text': nocite}], unused=True))

    def test_macro_parameters_and_capitals_in_citations(self):
        self.assertNotIn('missing', self.ids(tex=[{'text': r'\newcommand{\mycite}[1]{\cite{#1}} \cite{key}'}]))
        report = self.check(tex=[{'name': 'ch.tex', 'text': r'\cite{KEY}'}])
        case = [f for f in report['findings'] if f['id'] in ('missing', 'citeCase')]
        self.assertEqual([(f['id'], f['severity']) for f in case], [('citeCase', 'break')])
        self.assertIn('key', case[0]['fix'])
        self.assertEqual(case[0]['related']['line'], 1)

    def test_citations_comments_multicites_optional_arguments_and_nocite(self):
        tex = r'''% \cite{commented}
\parencite[see][2]{key, absent} {grouped prose}
\textcites[4]{other}[5]{another}
\nocite{*}
\begin{verbatim}\cite{example}\end{verbatim}
'''
        report = self.check(tex=[{'name': 'chapter.tex', 'text': tex}], unused=True)
        missing = [f for f in report['findings'] if f['id'] == 'missing']
        self.assertEqual({f['key'] for f in missing}, {'absent', 'other', 'another'})
        self.assertTrue(all('chapter.tex' in f['fix'] for f in missing))
        self.assertNotIn('unused', {f['id'] for f in report['findings']})
        self.assertIn('unused', self.ids(tex=[{'text': r'\cite{absent}'}], unused=True))
        self.assertNotIn('unused', self.ids(unused=True))

    def test_capitalized_and_volume_citation_signatures(self):
        for command in ('Cite', 'Citeauthor', 'Textcite', 'Autocite'):
            with self.subTest(command=command):
                self.assertIn('missing', self.ids(tex=[{'text': '\\' + command + '{absent}'}]))
        for citation in (r'\volcite{3}{key}', r'\pvolcite[see]{3}[12]{key}',
                         r'\Volcite{3}{key}', r'\volcites{3}{key}{4}[12]{key}'):
            with self.subTest(citation=citation):
                self.assertEqual(self.ids(tex=[{'text': citation}], unused=True), set())

    def test_field_profiles_and_style_detection(self):
        for style in ('numeric', 'authoryear', 'ieee', 'apa', 'mla', 'chem-acs'):
            with self.subTest(style=style):
                preamble = r'% \usepackage[style=wrong]{biblatex}' + '\n' + r'\usepackage[backend=biber, style = ' + style + ']{biblatex}'
                self.assertEqual(self.check(preamble=preamble)['style'], style)
        self.assertEqual(self.check(preamble=r'\usepackage[authordate]{biblatex-chicago}')['style'], 'chicago')
        self.assertIn('style', self.ids(preamble=r'\usepackage[style=custom]{biblatex}'))
        self.assertNotIn('required', self.ids(ARTICLE))
        self.assertIn('required', self.ids(ARTICLE.replace('journaltitle', 'notjournal')))
        self.assertIn('recommended', self.ids(BOOK, preamble=r'\usepackage[style=apa]{biblatex}'))
        # An article without DOI or URL: one point about identifiers, not APA's field advice too.
        self.assertEqual(self.ids(ARTICLE, preamble=r'\usepackage[style=apa]{biblatex}'), {'noIdentifier'})
        self.assertNotIn('recommended', self.ids(ARTICLE, preamble=NUMERIC))
        self.assertIn('recommended', self.ids(BOOK, preamble=r'\usepackage[style=chicago-authordate]{biblatex}'))
        # BibTeX aliases imply a thesis type; the student need not repeat it.
        self.assertNotIn('required', self.ids('@phdthesis{k, author={Alice Smith}, title={Work}, year=2024, school={Example University}}'))

    def test_access_dates_apply_to_every_url(self):
        for entry_type in ('book', 'article', 'online'):
            with self.subTest(entry_type=entry_type):
                self.assertIn('access', self.ids('@' + entry_type + '{k, title={Work}, url={https://example.org}}'))
        self.assertNotIn('access', self.ids(BOOK[:-1] + ', doi={10.1234/example}}'))

    def test_dates_years_months_and_calendar(self):
        for date in ('2024-02-30', '2023-02-29', '2024-13', 'May 2024', '2024-00-01'):
            with self.subTest(date=date):
                self.assertIn('date', self.ids(BOOK.replace('2024', date)))
        for date in ('2024-02-29', '2024-01', '2020/2024', '2020/'):
            with self.subTest(date=date):
                self.assertNotIn('date', self.ids(BOOK.replace('2024', date)))
        self.assertIn('date', self.ids(BOOK[:-1] + ', urldate={2024}}'))
        self.assertIn('year', self.ids(BOOK.replace('date={2024}', 'year={twenty}')))
        self.assertIn('month', self.ids(BOOK[:-1] + ', month={January}}'))
        self.assertNotIn('month', self.ids(BOOK[:-1] + ', month=jan}'))
        self.assertIn('dateOverrides', self.ids(BOOK[:-1] + ', year=2023}'))

    def test_identifiers_and_links(self):
        for doi in ('https://doi.org/10.1234/example', 'doi:10.1234/example', '1234/no', '10.12/no', '10.1234/a b'):
            with self.subTest(doi=doi):
                self.assertIn('doi', self.ids(BOOK[:-1] + ', doi={' + doi + '}}'))
        self.assertNotIn('doi', self.ids(BOOK[:-1] + ', doi={10.1234/example_1}}'))
        for isbn in ('9780201529838', '0-201-52983-1'):
            self.assertNotIn('isbn', self.ids(BOOK[:-1] + ', isbn={' + isbn + '}}'))
        self.assertIn('isbn', self.ids(BOOK[:-1] + ', isbn={9780201529839}}'))
        self.assertIn('doiUrl', self.ids(BOOK[:-1] + ', doi={10.1234/a}, url={https://doi.org/10.1234/a}}'))
        self.assertIn('http', self.ids(BOOK[:-1] + ', url={http://example.org}}'))
        self.assertIn('url', self.ids(BOOK[:-1] + ', url={example.org}}'))

    def test_names_organizations_separators_particles_suffixes(self):
        for word in ('Laboratory', 'Center', 'Centre', 'Office', 'Bureau', 'Administration', 'Ministry', 'Commission', 'Consortium'):
            with self.subTest(word=word):
                self.assertIn('organization', self.ids(BOOK.replace('Alice Smith', 'Example ' + word)))
        self.assertIn('nameTwice', self.ids(BOOK.replace('Alice Smith', 'Alice Smith and Bob Jones and Alice Smith')))
        self.assertIn('nameTwice', self.ids(BOOK.replace('Alice Smith', 'Smith, A. and Smith, A')))
        self.assertNotIn('nameTwice', self.ids(BOOK.replace('Alice Smith', 'Smith, A. and Smith, B.')))
        for name, expected in [('Example Research Institute', 'organization'), ('Alice Smith; Bob Jones', 'separators'),
                               ('Alice Smith & Bob Jones', 'separators'), ('Alice Smith, Bob Jones', 'commas'),
                               ('Ludwig van Beethoven', 'particle'),
                               ('John Smith Jr.', 'suffix'), ('Smith, John, Jr., More', 'commas')]:
            with self.subTest(name=name):
                self.assertIn(expected, self.ids(BOOK.replace('Alice Smith', name)))
        for name in ('{Example Research Institute}', '{Research and Science Foundation}', 'Smith, Alice', 'Smith, Jr., John'):
            with self.subTest(name=name):
                self.assertNotIn('organization', self.ids(BOOK.replace('Alice Smith', name)))
                self.assertNotIn('suffix', self.ids(BOOK.replace('Alice Smith', name)))
        second = BOOK.replace('key,', 'second,').replace('Alice Smith', 'Smith, A.').replace('An example', 'Another title')
        self.assertIn('nameForms', self.ids(BOOK + second))
        self.assertNotIn('nameForms', self.ids(BOOK + second.replace('Smith, A.', 'Smith, Alice')))
        self.assertIn('nameForms', self.ids(BOOK.replace('Alice Smith', 'Alice Smith and\n Bob Jones') + second))

    def test_sentence_case_only_for_appropriate_styles_and_protection(self):
        title = BOOK.replace('An example', 'Work with NASA and Python')
        apa = r'\usepackage[style=apa]{biblatex}'
        self.assertIn('capitals', self.ids(title, preamble=apa))
        self.assertNotIn('capitals', self.ids(title, preamble=NUMERIC))
        protected = title.replace('NASA and Python', '{NASA} and {Python}')
        self.assertNotIn('capitals', self.ids(protected, preamble=apa))
        self.assertIn('capitals', self.ids(BOOK.replace('An example', 'NASA research'), preamble=apa))
        ieee = r'\usepackage[style=ieee]{biblatex}'
        self.assertIn('capitals', self.ids(ARTICLE.replace('An example', 'Work with NASA'), preamble=ieee))
        self.assertNotIn('capitals', self.ids(title, preamble=ieee))

    def test_special_characters_and_valid_unicode(self):
        for text in ('A & B', 'A % B', 'A_B', 'A # B', 'A \ufffd B', 'A Ã© B'):
            with self.subTest(text=text):
                self.assertTrue(self.ids(BOOK.replace('An example', text)) & {'special', 'encoding'})
        for text in (r'A \& B', r'A \% B', r'A\_B', r'A \# B', 'Études sur les océans', 'Ângela and JOÃO'):
            with self.subTest(text=text):
                self.assertFalse(self.ids(BOOK.replace('An example', text)) & {'special', 'encoding'})
        self.assertNotIn('special', self.ids(BOOK[:-1] + ', url={https://example.org/a_b%20c#d}}'))

    def test_ignored_fields_style_options_types_and_duplicate_records(self):
        self.assertIn('ignored', self.ids(BOOK[:-1] + ', abstract={Library only}}'))
        self.assertIn('disabled', self.ids(BOOK[:-1] + ', doi={10.1234/x}}', preamble=r'\usepackage[style=apa,doi=false]{biblatex}'))
        self.assertIn('miscArticle', self.ids(ARTICLE.replace('@article', '@misc')))
        self.assertIn('type', self.ids(BOOK.replace('@book', '@custom')))
        self.assertIn('duplicateEntry', self.ids(BOOK + BOOK.replace('key,', 'different,')))
        self.assertIn('duplicateEntry', self.ids(BOOK[:-1] + ',doi={10.1234/x}}' + BOOK.replace('key,', 'other,').replace('An example', 'Different title')[:-1] + ',doi={10.1234/x}}'))
        for doi in ('https://doi.org/10.1234/X ', 'doi:10.1234/x', 'DOI: 10.1234/X', 'http://dx.doi.org/10.1234/x'):
            with self.subTest(doi=doi):
                other = BOOK.replace('key,', 'other,').replace('An example', 'Different title')[:-1] + ',doi={' + doi + '}}'
                self.assertIn('duplicateEntry', self.ids(BOOK[:-1] + ',doi={10.1234/x}}' + other))
        self.assertNotIn('type', self.ids('@electronic{k, title={T}, url={https://a.org}, urldate={2024-01-01}}'))

    def test_articles_without_an_identifier_get_one_advice(self):
        found = [f for f in self.check(ARTICLE)['findings'] if f['id'] == 'noIdentifier']
        self.assertEqual([f['severity'] for f in found], ['advice'])
        self.assertIn('AI chat', found[0]['fix'])
        inproceedings = '@inproceedings{k, author={A B}, title={T}, booktitle={P}, date={2020}, pages={1--2}}'
        self.assertEqual(self.ids(inproceedings), {'noIdentifier'})
        for field in ('doi={10.1234/x}', 'url={https://a.org}, urldate={2024-01-01}', 'isbn={9780201529838}', 'eprint={2001.00001}'):
            with self.subTest(field=field):
                self.assertNotIn('noIdentifier', self.ids(ARTICLE[:-1] + ', ' + field + '}'))
        self.assertNotIn('noIdentifier', self.ids(BOOK))

    def test_consistency_summary(self):
        articles = '\n'.join(ARTICLE.replace('key,', 'a' + str(n) + ',').replace('An example', title).replace('Example Journal', journal)[:-1] + extra + '}'
                             for n, (title, journal, extra) in enumerate([('AN EXAMPLE TITLE', 'Phys. Rev. Lett.', ', doi={10.1234/a}'),
                                                                          ('{NASA} at work', 'journal of examples', ''),
                                                                          ('Another one', 'Journal of Examples', ', doi={10.1234/b}')]))
        summary = self.check(articles)['consistency']
        self.assertEqual({k: summary[k] for k in ('capsTitles', 'lowercaseJournals', 'abbreviatedJournals', 'fullJournals', 'articles', 'articlesWithDoi')},
                         {'capsTitles': 1, 'lowercaseJournals': 1, 'abbreviatedJournals': 1, 'fullJournals': 2, 'articles': 3, 'articlesWithDoi': 2})

    def test_golden_export_fixtures(self):
        for name, expected in FIXTURES.items():
            with self.subTest(fixture=name):
                report = self.check((FIXTURE_DIR / (name + '.bib')).read_text(encoding='utf-8'))
                self.assertEqual({(f['id'], f['key']) for f in report['findings']}, expected)

    def test_golden_export_fixtures_with_ieee(self):
        for name, added in IEEE_FIXTURES.items():
            with self.subTest(fixture=name):
                report = self.check((FIXTURE_DIR / (name + '.bib')).read_text(encoding='utf-8'), preamble=IEEE)
                # Under IEEE, the URL-next-to-DOI point (ieeeUrl) replaces doiUrl and access.
                expected = {f for f in FIXTURES[name] if f not in IEEE_REPLACED} | added
                self.assertEqual({(f['id'], f['key']) for f in report['findings']}, expected)

    def ieee(self, bib, **options):
        return {f['id'] for f in self.check(bib, preamble=IEEE, **options)['findings']}

    def ieee_edit(self, bib, check):
        """The one fix the check offers for bib with style=ieee, as (edit, text after it)."""
        found = [f for f in self.check(bib, preamble=IEEE)['findings'] if f['id'] == check]
        self.assertEqual(len(found), 1, found)
        edit = found[0].get('edit')
        if not edit:
            return None, bib
        return edit, self.browser.evaluate('api.applyFixes(' + json.dumps(bib) + ', ' + json.dumps([edit]) + ').text')

    def test_ieee_style_comes_from_preamble_or_metadata(self):
        for metadata in ('citation-style = ieee,', 'citation-style = {ieee}', '\\thesissetup{\n  citation-style=IEEE, % or apa\n}'):
            with self.subTest(metadata=metadata):
                report = self.check(ARTICLE, metadata=metadata)
                self.assertEqual((report['style'], report['styleSource']), ('ieee', 'metadata'))
                self.assertIn('ieeeMonth', {f['id'] for f in report['findings']})
        self.assertEqual(self.check(ARTICLE, metadata='% citation-style = ieee')['style'], 'numeric')
        self.assertEqual(self.check(ARTICLE, preamble='citation-style = ieee')['style'], 'ieee')
        # A biblatex style in preamble.tex comes first.
        report = self.check(ARTICLE, preamble=NUMERIC, metadata='citation-style = ieee')
        self.assertEqual((report['style'], report['styleSource']), ('numeric', 'preamble'))
        self.assertEqual(self.check(ARTICLE)['styleSource'], 'default')
        self.assertEqual(self.check(ARTICLE, preamble=IEEE)['ieee']['version'], 'V 3.28.2025')
        self.assertIsNone(self.check(ARTICLE, preamble=NUMERIC)['ieee'])

    def test_ieee_abbreviates_journal_and_conference_names(self):
        cases = [
            ('IEEE Transactions on Antennas and Propagation', 'IEEE Trans. Antennas Propag.'),
            ('Journal of Applied Physics', 'J. Appl. Phys.'),
            ('Proceedings of the IEEE', 'Proc. IEEE'),
            ('The Journal of Chemical Physics', 'J. Chem. Phys.'),
            ('{IEEE} Journal of Selected Topics in Signal Processing', '{IEEE} J. Sel. Topics Signal Process.'),
            ('International Journal of Heat \\& Mass Transfer', 'Int. J. Heat Mass Transfer'),
        ]
        for full, short in cases:
            with self.subTest(journal=full):
                bib = ARTICLE.replace('Example Journal', full)[:-1] + ', month={3}, doi={10.1234/x}}'
                edit, text = self.ieee_edit(bib, 'ieeeJournal')
                self.assertIn('journaltitle={' + short + '}', text)
                self.assertNotIn('ieeeJournal', self.ieee(text))
                self.assertEqual(next(f for f in self.check(bib, preamble=IEEE)['findings'] if f['id'] == 'ieeeJournal')['severity'], 'wrong')
        for name in ('Nature', 'IEEE Trans. Antennas Propag.', 'J. Appl. Phys.', 'Physical Rev. B'):
            with self.subTest(journal=name):
                self.assertNotIn('ieeeJournal', self.ieee(ARTICLE.replace('Example Journal', name)))
        self.assertNotIn('ieeeJournal', self.ids(ARTICLE.replace('Example Journal', 'Journal of Applied Physics'), preamble=NUMERIC))
        paper = '@inproceedings{k, author={A B}, title={T}, booktitle={Proceedings of the 2019 IEEE International Conference on Robotics and Automation (ICRA)}, date={2019}, pages={1--2}, doi={10.1234/x}}'
        edit, text = self.ieee_edit(paper, 'ieeeConference')
        self.assertIn('booktitle={Proc. 2019 IEEE Int. Conf. Robot. Automat. (ICRA)}', text)
        self.assertEqual(self.ieee(text), set())
        self.assertIn('ieeeConference', self.ieee(BOOK[:-1] + ', eventtitle={Annual Symposium on Example Methods}}'))

    def test_ieee_month_and_article_numbers(self):
        self.assertIn('ieeeMonth', self.ieee(ARTICLE))
        for field in ('month={6}', 'month=jun', 'date={2024-06}'):
            with self.subTest(field=field):
                bib = ARTICLE.replace('date={2024}', field if field.startswith('date') else 'date={2024}, ' + field)
                self.assertNotIn('ieeeMonth', self.ieee(bib))
        self.assertNotIn('ieeeMonth', self.ieee(BOOK))
        self.assertNotIn('ieeeMonth', self.ids(ARTICLE, preamble=NUMERIC))
        # An unreadable month keeps its own point and fix.
        edit, text = self.ieee_edit(ARTICLE[:-1] + ', month={June}}', 'month')
        self.assertIn('month={6}', text)
        number = ARTICLE.replace(', pages={1--9}', ', number={104123}')[:-1] + ', month={6}}'
        edit, text = self.ieee_edit(number, 'ieeeArticleNumber')
        self.assertIn('eid={104123}', text)
        self.assertNotIn('number=', text)
        self.assertNotIn('ieeeArticleNumber', self.ieee(ARTICLE[:-1] + ', number={3}}'))
        edit, text = self.ieee_edit(ARTICLE.replace('1--9', '104123'), 'ieeePages')
        self.assertIn('eid={104123}', text)
        self.assertEqual(next(f for f in self.check(ARTICLE.replace('1--9', '104123'), preamble=IEEE)['findings'] if f['id'] == 'ieeePages')['severity'], 'advice')
        # Exported article-number fields never print, in any style.
        for field in ('articleno', 'article-number'):
            with self.subTest(field=field):
                bib = ARTICLE.replace(', pages={1--9}', ', ' + field + '={14}')
                found = [f for f in self.check(bib)['findings'] if f['id'] == 'articleNumber']
                self.assertEqual(len(found), 1)
                self.assertIn('eid={14}', self.browser.evaluate('api.applyFixes(' + json.dumps(bib) + ', ' + json.dumps([found[0]['edit']]) + ').text'))

    def test_ieee_conference_papers_have_no_publisher_or_name_series(self):
        paper = """@inproceedings{k,
  author = {A B},
  title = {T},
  booktitle = {Proc. IEEE Int. Conf. Commun.},
  series = {ICC '20},
  publisher = {IEEE},
  organization = {Example Society},
  pages = {1--2},
  date = {2020},
  doi = {10.1234/x}
}"""
        self.assertEqual(self.ieee(paper), {'ieeePublisher', 'ieeeSeries'})
        fixes, text = self.fixed(paper, preamble=IEEE)
        self.assertEqual(len(fixes), 3)
        self.assertEqual(text, paper.replace("  series = {ICC '20},\n  publisher = {IEEE},\n  organization = {Example Society},\n", ''))
        for series in ("CHI '20", 'MobiCom ’19', 'ICSE 2021'):
            with self.subTest(series=series):
                self.assertIn('ieeeSeries', self.ieee(paper.replace("ICC '20", series)))
        lncs = paper.replace("ICC '20", 'Lecture Notes in Computer Science')
        self.assertIn('ieeeSeriesTitle', self.ieee(lncs))
        self.assertIsNone(self.ieee_edit(lncs, 'ieeeSeriesTitle')[0])
        # A book series is part of IEEE's book format.
        self.assertFalse({'ieeeSeries', 'ieeeSeriesTitle'} & self.ieee(BOOK[:-1] + ', location={Troy, NY, USA}, series={Applied Mathematics Series}}'))

    def test_ieee_url_next_to_a_doi_and_access_dates_alone(self):
        article = ARTICLE.replace('2024', '2024-06').replace('Example Journal', 'J. Example')[:-1] + ',\n  doi={10.1234/x},\n  url={https://example.org/a},\n  urldate={2024-01-02}\n}'
        edit, text = self.ieee_edit(article, 'ieeeUrl')
        self.assertEqual(edit['after'], '(removed)')
        self.assertTrue(text.endswith('doi={10.1234/x}\n}'), text)
        self.assertEqual(self.ieee(text), set())
        self.assertNotIn('ieeeUrl', self.ieee('@online{k, title={T}, url={https://a.org}, urldate={2024-01-02}, doi={10.1234/x}}'))
        self.assertNotIn('ieeeUrl', self.ids(article, preamble=NUMERIC))
        # An access date with no url prints alone, in any style.
        alone = BOOK[:-1] + ', doi={10.1234/x}, urldate={2024-01-02}}'
        found = [f for f in self.check(alone)['findings'] if f['id'] == 'urldateAlone']
        self.assertEqual([f['severity'] for f in found], ['wrong'])
        fixes, text = self.fixed(alone)
        self.assertEqual(text, BOOK[:-1] + ', doi={10.1234/x}}')
        self.assertNotIn('urldateAlone', self.ids(BOOK[:-1] + ', note={https://a.org}, urldate={2024-01-02}}'))

    def test_ieee_books_give_a_city_with_usa(self):
        self.assertIn('ieeeLocation', self.ieee(BOOK))
        self.assertNotIn('ieeeLocation', self.ids(BOOK, preamble=NUMERIC))
        for place in ('London, U.K.', 'Troy, NY, USA', 'Berlin, Germany'):
            with self.subTest(place=place):
                self.assertFalse({'ieeeLocation', 'ieeeUsa'} & self.ieee(BOOK[:-1] + ', location={' + place + '}}'))
        edit, text = self.ieee_edit(BOOK[:-1] + ', address={Hoboken, NJ}}', 'ieeeUsa')
        self.assertIn('address={Hoboken, NJ, USA}', text)
        self.assertEqual(self.ieee(text), set())

    def test_ieee_preprints_and_published_versions(self):
        scholar = '@article{k, title={A preprint}, author={A B}, journal={arXiv preprint arXiv:2001.00001}, year={2020}}'
        edit, text = self.ieee_edit(scholar, 'ieeePreprint')
        self.assertEqual(text, '@unpublished{k, title={A preprint}, author={A B}, eprint={2001.00001}, eprinttype={arxiv}, year={2020}}')
        self.assertFalse(self.ieee(text) & {'ieeePreprint', 'ieeeMonth', 'ieeeJournal', 'recommended'})
        dblp = '@article{k, title={A preprint}, author={A B}, journal={CoRR}, volume={abs/2001.00001}, year={2020}, eprint={2001.00001}, eprinttype={arXiv}}'
        edit, text = self.ieee_edit(dblp, 'ieeePreprint')
        self.assertEqual(text, '@unpublished{k, title={A preprint}, author={A B}, year={2020}, eprint={2001.00001}, eprinttype={arXiv}}')
        for bib in ('@misc{k, title={A preprint}, author={A B}, year={2020}, eprint={2001.00001}, archivePrefix={arXiv}}',
                    '@online{k, title={A preprint}, author={A B}, year={2020}, doi={10.48550/arXiv.2001.00001}}'):
            with self.subTest(bib=bib):
                edit, text = self.ieee_edit(bib, 'ieeePreprint')
                self.assertTrue(text.startswith('@unpublished{k,'))
                self.assertEqual(text[text.index(','):], bib[bib.index(','):])
        self.assertNotIn('ieeePreprint', self.ieee('@unpublished{k, title={A preprint}, author={A B}, year={2020}, eprint={2001.00001}, eprinttype={arxiv}}'))
        published = ARTICLE[:-1] + ', month={6}, doi={10.1234/x}, note={First published as arXiv:2001.00001}}'
        edit, text = self.ieee_edit(published, 'ieeeArxivNote')
        self.assertEqual(text, ARTICLE[:-1] + ', month={6}, doi={10.1234/x}}')
        self.assertNotIn('ieeeArxivNote', self.ieee(ARTICLE[:-1] + ', note={In Spanish}}'))
        eprint = ARTICLE[:-1] + ', month={6}, eprint={2001.00001}, eprinttype={arxiv}, eprintclass={cs.LG}}'
        edit, text = self.ieee_edit(eprint, 'ieeeArxivEprint')
        self.assertEqual(text, ARTICLE[:-1] + ', month={6}}')

    def test_ieee_title_case_kept_by_braces(self):
        for title in ('{An Example of Thin-Film Growth on Glass}', 'An {Example} of {Thin-Film} {Growth} on {Glass}'):
            with self.subTest(title=title):
                found = [f for f in self.check(ARTICLE.replace('{An example}', '{' + title + '}'), preamble=IEEE)['findings'] if f['id'] == 'ieeeTitleCase']
                self.assertEqual([f['severity'] for f in found], ['advice'])
                self.assertIn('Growth', found[0]['fix'])
                self.assertNotIn('edit', found[0])
        for title in ('An Example of Thin-Film Growth', '{Monte Carlo} methods in {Python}', '{NASA} and the {ESA} {GPS}', '\\emph{Some Words In Here} again'):
            with self.subTest(title=title):
                self.assertNotIn('ieeeTitleCase', self.ieee(ARTICLE.replace('{An example}', '{' + title + '}')))
        self.assertNotIn('ieeeTitleCase', self.ids(ARTICLE.replace('{An example}', '{{An Example Of Growth}}'), preamble=NUMERIC))

    def test_author_lists_follow_the_style_count(self):
        names = lambda n: ' and '.join('Person{} Example'.format(chr(65 + i)) for i in range(n))
        article = lambda authors: ARTICLE.replace('Alice Smith', authors)[:-1] + ', month={6}}'
        self.assertIn('others', self.ieee(article('Alice Smith and Bob Jones and others')))
        self.assertIn('others', self.ieee(article(names(6) + ' and others')))
        self.assertNotIn('others', self.ieee(article('Alice Smith and others')))
        self.assertNotIn('others', self.ids(article('Alice Smith and Bob Jones and others'), preamble=NUMERIC))
        self.assertFalse({'others', 'nameCount'} & self.ieee(article(names(7))))
        found = [f for f in self.check(article(names(7)), preamble=r'\usepackage[style=ieee,maxbibnames=99]{biblatex}')['findings'] if f['id'] == 'nameCount']
        self.assertEqual(len(found), 1)
        self.assertIn('six', found[0]['fix'])
        self.assertIn('nameCount', self.ids(article(names(3)), preamble=IEEE + r'\ExecuteBibliographyOptions{maxnames=2}'))
        acs = r'\usepackage[style=chem-acs]{biblatex}'
        self.assertIn('nameCount', self.ids(article(names(16)), preamble=acs))
        self.assertNotIn('nameCount', self.ids(article(names(12)), preamble=acs))
        self.assertNotIn('nameCount', self.ids(article(names(16)), preamble=r'\usepackage[style=chem-acs,maxbibnames=10,minbibnames=10]{biblatex}'))
        self.assertIn('maxbibnames=10', next(f['fix'] for f in self.check(article(names(16)), preamble=acs)['findings'] if f['id'] == 'nameCount'))
        # citation-style = acs in metadata.tex loads chem-acs with ten names (rpi-thesis.cls).
        self.assertNotIn('nameCount', self.ids(article(names(16)), metadata='citation-style = acs,'))
        self.assertNotIn('style', self.ids(article(names(3)), metadata='citation-style = acs,'))
        apa = r'\usepackage[style=apa]{biblatex}'
        self.assertNotIn('nameCount', self.ids(article(names(21)), preamble=apa))
        self.assertIn('nameCount', self.ids(article(names(21)), preamble=r'\usepackage[style=apa,maxbibnames=99]{biblatex}'))
        self.assertNotIn('nameCount', self.ids(article(names(30)), preamble=NUMERIC))

    def test_ieee_fixes_never_change_authors_titles_or_keys(self):
        library = '\n'.join((FIXTURE_DIR / (name + '.bib')).read_text(encoding='utf-8') for name in IEEE_FIXTURES)
        text = library
        for _ in range(5):
            report = self.check(text, preamble=IEEE)
            result = self.browser.evaluate('api.applyFixes(' + json.dumps(text) + ', ' + json.dumps([f['edit'] for f in report['findings'] if f.get('edit')]) + ')')
            if not result['applied']:
                break
            self.assertEqual(len(result['done']), result['applied'])
            text = result['text']
        before = self.browser.evaluate('api.parseBib(' + json.dumps(library) + ')')
        after = self.browser.evaluate('api.parseBib(' + json.dumps(text) + ')')
        self.assertEqual(after['errors'], [])
        self.assertEqual([e['key'] for e in after['entries']], [e['key'] for e in before['entries']])
        for old, new in zip(before['entries'], after['entries']):
            for field in ('author', 'title', 'editor'):
                self.assertEqual(old['fields'].get(field), new['fields'].get(field))
        left = {f['id'] for f in self.check(text, preamble=IEEE)['findings']}
        self.assertFalse(left & {'ieeeJournal', 'ieeeConference', 'ieeePublisher', 'ieeeSeries', 'ieeeUrl', 'ieeeUsa',
                                 'ieeePreprint', 'articleNumber', 'urldateAlone', 'month', 'doi', 'language'}, left)

    def test_later_visibility_options_win(self):
        bib = BOOK[:-1] + ', doi={10.1234/x}}'
        preamble = r'\usepackage[style=numeric,doi=false]{biblatex}'
        self.assertIn('disabled', self.ids(bib, preamble=preamble))
        self.assertNotIn('disabled', self.ids(bib, preamble=preamble + r'\ExecuteBibliographyOptions{doi=true}'))
        self.assertIn('disabled', self.ids(bib, preamble=preamble + r'\ExecuteBibliographyOptions{doi=true,doi={false}}'))

    def test_math_keeps_its_own_special_characters(self):
        for title in (r'The $L_p$ space', r'The \(L_p\) space', r'The $$L_p$$ space', r'The \[L_p\] space'):
            with self.subTest(title=title):
                self.assertNotIn('special', self.ids(BOOK.replace('An example', title)))
        self.assertIn('special', self.ids(BOOK.replace('An example', r'The $L_p$ space & more')))
        self.assertIn('special', self.ids(BOOK.replace('An example', r'A \$5 price & more')))

    def test_inheritance_is_explicitly_partial(self):
        report = self.check('@inbook{child, crossref={parent}}')
        self.assertIn('unsupported', {f['id'] for f in report['findings']})
        self.assertNotIn('required', {f['id'] for f in report['findings']})
        self.assertIn('unsupported', self.ids('@xdata{parent, publisher={Example Press}}'))

    def test_each_finding_has_a_fix_severity_field_key_and_citations_link(self):
        report = self.check('@online{bad key, title={NASA & me}, url={http://example.org}}', preamble=r'\usepackage[style=apa]{biblatex}')
        order = ['break', 'wrong', 'advice', 'tidy']
        self.assertEqual([order.index(f['severity']) for f in report['findings']], sorted(order.index(f['severity']) for f in report['findings']))
        for finding in report['findings']:
            self.assertTrue(all(finding[field] for field in ('key', 'field', 'fix', 'severity', 'guide')))
            self.assertRegex(finding['href'], r'^(citations|check-references)\.html#')

    def test_guide_links_point_at_existing_sections(self):
        guides = self.browser.evaluate('api.RULES.guides')
        for name, (href, text) in guides.items():
            with self.subTest(guide=name):
                page, anchor = href.split('#')
                source = (ROOT / 'docs' / page.replace('.html', '.md')).read_text()
                self.assertTrue('id="' + anchor + '"' in source or self.heading_id(source, anchor), href)
                self.assertTrue(text)

    @staticmethod
    def heading_id(source, anchor):
        for line in source.splitlines():
            if line.startswith('#'):
                slug = re.sub(r'[^a-z0-9 -]', '', line.lstrip('#').strip().lower()).replace(' ', '-')
                if slug == anchor:
                    return True
        return False

    def test_findings_name_their_line_and_the_other_entry(self):
        bib = BOOK + '\n\n' + BOOK.replace('Alice Smith', 'Bob Jones').replace('An example', 'Other')
        duplicate = next(f for f in self.check(bib)['findings'] if f['id'] == 'duplicate')
        self.assertEqual(duplicate['line'], 3)
        self.assertEqual(duplicate['related']['line'], 1)
        self.assertEqual(bib[duplicate['start']:duplicate['start'] + 5], '@book')
        self.assertEqual(bib[duplicate['related']['start']:duplicate['related']['end']], BOOK)
        # A field finding points at the field itself.
        special = next(f for f in self.check(BOOK.replace('An example', 'A & B'))['findings'] if f['id'] == 'special')
        self.assertTrue(BOOK.replace('An example', 'A & B')[special['start']:special['end']].startswith('title='))
        self.assertEqual(special['entry']['line'], 1)

    def test_one_unclosed_entry_does_not_hide_the_next(self):
        bib = '@book{first, title={Open, date={2020}, publisher={P}\n\n@book{second, author={A B}, date={2021}}\n'
        report = self.check(bib)
        syntax = [f for f in report['findings'] if f['id'] == 'syntax']
        self.assertEqual(len(syntax), 1)
        self.assertEqual((syntax[0]['key'], syntax[0]['line']), ('first', 1))
        self.assertIn('line 3', syntax[0]['fix'])
        self.assertEqual(report['entries'], 2)
        # The second entry is still checked on its own: it has no title.
        self.assertIn(('second', 'title'), {(f['key'], f['field']) for f in report['findings'] if f['id'] == 'required'})
        # The broken entry gets no missing-field claims.
        self.assertNotIn('first', {f['key'] for f in report['findings'] if f['id'] == 'required'})
        self.assertIn('extra closing brace', ' '.join(f['fix'] for f in self.check('@book{k, title={T}}, date={2020}}')['findings']))

    def fixed(self, bib, **options):
        """Apply every offered fix once; return (fixes, new text)."""
        report = self.check(bib, **options)
        fixes = [f['edit'] for f in report['findings'] if f.get('edit')]
        result = self.browser.evaluate('api.applyFixes(' + json.dumps(bib) + ', ' + json.dumps(fixes) + ')')
        return fixes, result['text']

    def test_safe_fixes_change_only_what_they_show(self):
        cases = [
            (BOOK.replace('An example', 'Fish & chips, 50% off_now #1'), 'special', 'title={Fish \\& chips, 50\\% off\\_now \\#1}'),
            (BOOK.replace('An example', r'The $L_p$ & more'), 'special', r'title={The $L_p$ \& more}'),
            (BOOK[:-1] + ', doi={https://doi.org/10.1234/a.b}}', 'doi', 'doi={10.1234/a.b}'),
            (BOOK[:-1] + ', doi="doi:10.1234/x"}', 'doi', 'doi="10.1234/x"'),
            (BOOK[:-1] + ', month={January}}', 'month', 'month={1}'),
            (BOOK[:-1] + ', month={Sept.}}', 'month', 'month={9}'),
            (BOOK.replace('date={2024}', 'year={2024-05-01}'), 'year', 'date={2024-05-01}'),
            (BOOK.replace(', date=', ' date='), 'syntax', 'title={An example}, date={2024}'),
        ]
        for bib, kind, expected in cases:
            with self.subTest(bib=bib):
                fixes, text = self.fixed(bib)
                self.assertEqual(len(fixes), 1)
                self.assertIn(expected, text)
                self.assertNotIn(kind, self.ids(text))
                self.assertTrue(fixes[0]['before'] and fixes[0]['after'] and fixes[0]['label'])
                self.assertTrue(text.startswith('@book{key,'))

    def test_uncertain_points_stay_advice(self):
        for bib in (BOOK.replace('Alice Smith', 'Alice Smith & Bob Jones'),             # a separator or a company
                    BOOK[:-1] + ', note={See \\url{https://x.org/?a=1&b=2}}}',         # a link keeps its characters
                    BOOK[:-1] + ', url={http://example.org}}',                           # https is not always available
                    BOOK[:-1] + ', doi={https://doi.org/10.1234%2Fx}}',                  # an encoded DOI
                    BOOK[:-1] + ', month={Spring}}',
                    BOOK.replace('date={2024}', 'year={2024-05-01}, date={2024}'),       # date already set
                    BOOK.replace('{An example}', '{A & B} # " more"'),                      # a joined value
                    BOOK.replace('key,', 'bad key,'),                                    # keys never change
                    BOOK.replace('Alice Smith', 'Example Research Institute'),
                    BOOK[:-1] + ', note={See \\ref{sec:method_v2}}}'):                 # a command's argument keeps its _
            with self.subTest(bib=bib):
                self.assertEqual(self.fixed(bib)[0], [])

    def test_apply_fixes_skips_overlaps_and_stale_text(self):
        bib = BOOK.replace('An example', 'A & B')
        fix = next(f['edit'] for f in self.check(bib)['findings'] if f.get('edit'))
        result = self.browser.evaluate('api.applyFixes(' + json.dumps(bib) + ', ' + json.dumps([fix, fix]) + ')')
        self.assertEqual(result['applied'], 1)
        self.assertEqual(self.browser.evaluate('api.applyFixes("changed", ' + json.dumps([fix]) + ').applied'), 0)

    def test_several_files_keep_their_names_and_lines(self):
        files = [{'name': 'a.bib', 'text': BOOK + '\n'}, {'name': 'b.bib', 'text': '\r\n' + BOOK.replace('An example', 'A & B')}]
        joined = self.browser.evaluate('api.joinSources(' + json.dumps(files) + ')')
        special = next(f for f in self.check(joined)['findings'] if f['id'] == 'special')
        self.assertEqual(self.browser.evaluate('api.sourceLine(' + json.dumps(joined) + ', ' + str(special['line']) + ')'), {'name': 'b.bib', 'line': 2})
        parts = self.browser.evaluate('api.splitSources(' + json.dumps(joined) + ')')
        self.assertEqual([p['name'] for p in parts], ['a.bib', 'b.bib'])
        self.assertEqual(parts[1]['text'], '\n' + BOOK.replace('An example', 'A & B') + '\n')
        self.assertEqual(self.browser.evaluate('api.joinSources([{name: "x.bib", text: "abc"}])'), 'abc')

    def test_inline_code_is_not_a_citation_and_lines_are_kept(self):
        tex = 'Text \\verb|\\cite{ghost}| and \\verb*+50% \\cite{ghost2}+ then \\cite{key}.\n\\lstinline!\\cite{ghost3}!\n\\begin{verbatim}\n\\cite{ghost4}\n\\end{verbatim}\n\\cite{absent}'
        missing = [f for f in self.check(tex=[{'name': 'ch.tex', 'text': tex}])['findings'] if f['id'] == 'missing']
        self.assertEqual([(f['key'], f['file'], f['line']) for f in missing], [('absent', 'ch.tex', 6)])
        self.assertIn('ghost', {f['key'] for f in self.check(tex=[{'text': '\\cite{ghost} \\verb|x|'}])['findings']})


# A pasted reference list (site/bibcheck/list.js): (entry label, finding id)
# for bibcheck_fixtures/ieee-list-mistakes.txt with the IEEE checks.
LIST_MISTAKES = {
    ('[1]', 'listEtAl'), ('[1]', 'listMonth'), ('[1]', 'listJournal'),
    ('[2]', 'listDoiUrl'), ('[2]', 'listEtAlDot'), ('[2]', 'listEtAlNames'), ('[2]', 'listJournal'), ('[2]', 'listNoMonth'),
    ('[3]', 'listTitleCase'), ('[3]', 'listConference'), ('[3]', 'listSponsor'),
    ('[4]', 'listAccess'), ('[5]', 'listPreprint'), ('[6]', 'listArticleNumber'), ('[7]', 'listLocation'),
    ('[9]', 'listGap'), ('[9]', 'listPublisher'), ('[9]', 'listSeries'), ('[9]', 'listUsa'),
    ('[9]', 'listRepeatNumber'), ('[9]', 'listUrlDoi'),
    ('[10]', 'listNumericDate'), ('[11]', 'listDoiCase'), ('[11]', 'listMonth'),
    ('[12]', 'listRepeat'), ('[12]', 'listEtAlDot'), ('[12]', 'listEtAlNames'), ('[12]', 'listJournal'), ('[12]', 'listNoMonth'),
    ('[13]', 'listAccessWord'), ('[14]', 'listArxivNote'), ('[15]', 'listConference'), ('[16]', 'listConference'),
}
# One clean IEEE journal article, as biblatex-ieee prints it.
CLEAN = '[{n}] W. Chen and A. Patel, “Thin-film growth number {n} at low temperature,” IEEE Trans. Antennas Propag., vol. 69, no. 3, pp. 1201–1215, Mar. 2021. doi: 10.5555/tap.2021.{n}.'


@unittest.skipUnless(find_chrome(), 'no Chrome or Chromium')
class PastedList(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        def dynamic(path, query):
            if path == '/test.html':
                return (b'<script type="module">import * as list from "/bibcheck/list.js"; window.list = list;</script>', 'text/html')
        cls.server = LocalServer(ROOT / 'site', dynamic)
        cls.browser = Chrome(find_chrome())
        cls.browser.open(cls.server.url + '/test.html')
        cls.browser.evaluate("new Promise((resolve, reject) => { let n = 0; const poll = () => window.list ? resolve(true) : ++n > 100 ? reject(Error('module did not load')) : setTimeout(poll, 20); poll(); })")

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.server.close()

    def report(self, text, style='ieee'):
        return self.browser.evaluate('list.checkList(' + json.dumps(text) + ', {style: ' + json.dumps(style) + '})')

    def found(self, text, style='ieee'):
        report = self.report(text, style)
        return {(e['label'], f['id']) for e in report['entries'] for f in e['findings']} | \
               {('list', f['id']) for f in report['findings'] if f['entry'] is None}

    def ids(self, text, style='ieee'):
        return {pair[1] for pair in self.found(text, style)}

    def split(self, text):
        return self.browser.evaluate('list.splitList(' + json.dumps(text) + ')')

    def test_the_toolkits_own_ieee_list_has_no_findings(self):
        for name in ('ieee-list-pdftotext.txt', 'ieee-list-layout.txt'):
            with self.subTest(name=name):
                text = (FIXTURE_DIR / name).read_text()
                report = self.report(text)
                self.assertEqual(report['findings'], [])
                self.assertEqual([e['label'] for e in report['entries']], ['[' + str(n) + ']' for n in range(1, 15)])
                self.assertEqual([e['type'] for e in report['entries']],
                                 ['book', 'website', 'journal', 'journal', 'conference', 'book', 'website', 'preprint',
                                  'other', 'unknown', 'chapter', 'journal', 'conference', 'journal'])
                # Page numbers and the heading are left out; wrapped lines join.
                self.assertTrue(report['entries'][11]['text'].endswith('Dec. 2020. doi: 10.5555/jap.2020.124301.'))
                self.assertIn('Available: https://example.org/earth-observatory/data-and-images/long-path-to-wrap', report['entries'][6]['text'])
                self.assertEqual(self.report(text, 'other')['findings'], [])

    def test_each_ieee_mistake_is_found_under_its_entry(self):
        text = (FIXTURE_DIR / 'ieee-list-mistakes.txt').read_text()
        self.assertEqual(self.found(text), LIST_MISTAKES)
        # Every list check is covered here or in the numbering test.
        rules = self.browser.evaluate('import("/bibcheck/core.js").then(m => Object.keys(m.RULES.checks).filter(id => id.startsWith("list")))')
        covered = {pair[1] for pair in LIST_MISTAKES} | {'listOrder', 'listNumberForm', 'listUnnumbered'}
        self.assertEqual(set(rules), covered)
        # Only the checks for every style with another style.
        self.assertEqual({pair[1] for pair in self.found(text, 'other')}, {'listAccess', 'listGap', 'listRepeatNumber', 'listRepeat'})

    def test_safe_suggestions(self):
        report = self.report((FIXTURE_DIR / 'ieee-list-mistakes.txt').read_text())
        suggested = {(e['label'], f['id']): (f.get('before'), f.get('after')) for e in report['entries'] for f in e['findings']}
        self.assertEqual(suggested[('[1]', 'listJournal')], ('IEEE Transactions on Geoscience and Remote Sensing', 'IEEE Trans. Geosci. Remote Sens.'))
        self.assertEqual(suggested[('[1]', 'listMonth')], ('April', 'Apr.'))
        self.assertEqual(suggested[('[1]', 'listEtAl')][1], 'A. Kumar et al.')
        self.assertEqual(suggested[('[2]', 'listDoiUrl')], ('doi: https://doi.org/10.5555/jap.2021.012', 'doi: 10.5555/jap.2021.012'))
        self.assertEqual(suggested[('[3]', 'listConference')][1], 'Proc. IEEE Int. Conf. Robot. Automat.')
        self.assertEqual(suggested[('[5]', 'listPreprint')], ('arXiv preprint arXiv:2001.01234, 2020', '2020, arXiv:2001.01234'))
        self.assertEqual(suggested[('[6]', 'listArticleNumber')][1], 'Art. no. 112233')
        self.assertEqual(suggested[('[9]', 'listUsa')], ('New York, NY', 'New York, NY, USA'))
        self.assertEqual(suggested[('[10]', 'listNumericDate')], ('2024-05-01', 'May 1, 2024'))
        self.assertEqual(suggested[('[11]', 'listMonth')], ('Dec', 'Dec.'))
        self.assertEqual(suggested[('[13]', 'listAccessWord')], ('accessed:', 'Accessed:'))
        for f in report['findings']:
            self.assertTrue(f['title'] and f['fix'] and f['many'])
            self.assertRegex(f['href'], r'^check-references\.html#checklist-pasted-list$')

    def test_summary_counts_and_checklist(self):
        report = self.report((FIXTURE_DIR / 'ieee-list-mistakes.txt').read_text())
        self.assertEqual((report['flagged'], len(report['entries'])), (16, 16))
        self.assertEqual(report['common'][0], {'many': 'journal names not abbreviated', 'count': 3})
        text = self.browser.evaluate('list.checklist(list.checkList(' + json.dumps((FIXTURE_DIR / 'ieee-list-mistakes.txt').read_text()) + '))')
        lines = text.splitlines()
        self.assertEqual(len(lines), len(report['findings']))
        self.assertIn('[1] Abbreviate the journal name: IEEE Trans. Geosci. Remote Sens.', lines)
        self.assertIn('[7] Add the publisher’s city', lines)
        self.assertIn('Whole list: Number the references [1], [2], [3]', self.browser.evaluate(
            'list.checklist(list.checkList("1. A. B, “A title,” X, 2020.\\n2. C. D, “Other,” Y, 2021."))'))

    def test_wrapped_lines_hyphens_and_page_numbers(self):
        text = ('References\n[1] A. B, “A study of infor­\nmation,” Example, 2020.\n\f12\n'
                '[2] C. D, “Other,” IEEE Trans-\nactions on Communi-\ncations, vol. 1, pp. 1–\n9, Jan. 2020.\nREFERENCES\n'
                '[3] E. F, “A state-\nof-the-art review,” in Proc. Int. Conf. Mach. Learn., 2020, pp. 3–4.\n'
                '[4] G. H. “Data.” Accessed: Jan. 5, 2024. [Online]. Available: https://example.org/a/\nlong-path?x=1\n'
                '[5]\nI. J, “Label on its own line,” Example, 2021.\r\n[6] K. L, “The ﬁrst eﬀect,” Example, 2021.')
        entries = [e['text'] for e in self.split(text)['entries']]
        self.assertEqual(entries[0], 'A. B, “A study of information,” Example, 2020.')
        self.assertEqual(entries[1], 'C. D, “Other,” IEEE Transactions on Communications, vol. 1, pp. 1–9, Jan. 2020.')
        self.assertEqual(entries[2], 'E. F, “A state-of-the-art review,” in Proc. Int. Conf. Mach. Learn., 2020, pp. 3–4.')
        self.assertTrue(entries[3].endswith('Available: https://example.org/a/long-path?x=1'))
        self.assertEqual(entries[4], 'I. J, “Label on its own line,” Example, 2021.')
        self.assertEqual(entries[5], 'K. L, “The first effect,” Example, 2021.')
        self.assertEqual(self.split('[1] A. B, “Infor\u00ad  \nmation,” X, 2020.\nxii\n[2] C. D, “Civil works,” Y,\ncivil\n2021.')['entries'][1]['text'],
                         'C. D, “Civil works,” Y, civil 2021.')
        self.assertEqual(self.split('[1] A. B, “Infor\u00ad  \nmation,” X, 2020.')['entries'][0]['text'], 'A. B, “Information,” X, 2020.')
        # Part of a list: the first number may be any number.
        self.assertEqual([e['label'] for e in self.split('7. A. B, “T,” X, 2020.\n8. C. D, “U,” Y, 2021.')['entries']], ['7.', '8.'])
        self.assertEqual(self.split('Chapter 7 text\n[1] A. B, “T,” X, 2020.\n[2] C. D, “U,” Y, 2021.')['skipped'], ['Chapter 7 text'])
        # The start of each entry, for the jump in the box.
        split = self.split(text)
        self.assertTrue(text[split['entries'][1]['start']:].startswith('[2] C. D'))

    def test_other_number_forms_and_unnumbered_lists(self):
        dots = ('1. A. B, “First title,” Example, 2020.\n2. C. D, “Second title,” Example, vol. 3, Dec.\n2019. [Online]. Available: x\n'
                '3) not a label\n3. E. F, “Third title,” Example, 2021.')
        split = self.split(dots)
        self.assertEqual((split['form'], [e['label'] for e in split['entries']]), ('dot', ['1.', '2.', '3.']))
        self.assertIn('2019. [Online]', split['entries'][1]['text'])
        parens = self.split('1) A. B, “First,” X, 2020.\n2) C. D, “Second,” Y, 2021.')
        self.assertEqual((parens['form'], len(parens['entries'])), ('paren', 2))
        word = self.split('[1]\tA. B, “First,” X, 2020.\n[2]\tC. D, “Second,” Y, 2021.')
        self.assertEqual(word['entries'][0]['text'], 'A. B, “First,” X, 2020.')
        lines = self.split('Smith, J. (2020). A title. Journal, 1, 1-2.\nJones, K. (2021). Web page. https://example.org/a\n')
        self.assertEqual((lines['form'], lines['paragraphs'], len(lines['entries'])), (None, False, 2))
        paragraphs = self.split('Smith, J. (2020). A long title\nthat wraps. Journal, 1, 1-2.\n\nJones, K. (2021). Web page.\nhttps://example.org/a\n')
        self.assertEqual((paragraphs['paragraphs'], len(paragraphs['entries'])), (True, 2))
        self.assertEqual(self.found('Jones, K. (2021). Web page. https://example.org/a\nLee, P. (2020). Other.', 'other'), {('#1', 'listAccess')})
        self.assertIn(('list', 'listUnnumbered'), self.found('Jones, K. (2021). Web page.\nLee, P. (2020). Other.'))
        self.assertIn(('list', 'listNumberForm'), self.found(dots))
        self.assertNotIn(('list', 'listNumberForm'), self.found(dots, 'other'))

    def test_numbering_gaps_repeats_and_order(self):
        clean = '\n'.join(CLEAN.format(n=n) for n in (1, 2, 4, 4, 3))
        self.assertEqual(self.found(clean), {('[4]', 'listGap'), ('[4]', 'listRepeatNumber'), ('[4]', 'listRepeat'), ('[3]', 'listOrder')})
        gap = next(f for f in self.report(clean)['findings'] if f['id'] == 'listGap')
        self.assertEqual(gap['title'], 'Check the numbering: [3] is missing before this entry')
        self.assertEqual(self.found('\n'.join(CLEAN.format(n=n) for n in (5, 6, 7))), set())   # part of a list

    def test_june_july_sept_follow_the_reference_guide(self):
        for text, before, after in (
                ('J. K. Author, “Paper in June,” IEEE Trans. Commun., vol. 1, no. 2, pp. 3–9, June 2020.', 'June', 'Jun.'),
                ('J. K. Author, “Name of paper,” IEEE Trans. Commun., vol. 1, no. 2, pp. 3–9, July 2020.', 'July', 'Jul.'),
                ('J. K. Author, “Name of paper,” IEEE Access, vol. 8, Sept. 2020, Art. no. 123456.', 'Sept.', 'Sep.')):
            month = [f for f in self.report('[1] ' + text)['findings'] if f['id'] == 'listMonth']
            self.assertEqual(len(month), 1, text)
            self.assertEqual((month[0].get('before'), month[0].get('after')), (before, after))

    def test_no_false_positives_on_correct_ieee_forms(self):
        ok = [
            'J. K. Author, “Name of paper,” IEEE Trans. Commun., vol. 1, no. 2, pp. 3–9, May 2020.',
            'J. K. Author, “A survey of Bayesian methods for Gaussian processes in New York City,” Nature, vol. 1, pp. 1–9, Jan. 2020.',
            'J. K. Author, “Name of paper,” in Proc. IEEE Conf. Comput. Vis. Pattern Recognit. (CVPR), Las Vegas, NV, USA, Jun. 2016, pp. 770–778.',
            'J. K. Author, “Name of paper,” J. Appl. Phys., vol. 127, no. 12, pp. 124 301–124 312, Dec. 2020.',
            'J. K. Author et al., “Name of paper,” J. Appl. Phys., vol. 1, no. 2, pp. 3–9, Mar. 2020, doi: 10.5555/x.1.',
            'A. One, B. Two, C. Three, D. Four, E. Five, and F. Six, “Six authors,” Nature, vol. 1, pp. 1–2, Feb. 2021.',
            'J. K. Author, “The March of progress in 2020,” Nature, vol. 1, pp. 1–2, Feb. 2021.',
            'J. K. Author, “LoRa and IoT for LaTeX users with GPU clusters,” Nature, vol. 1, pp. 1–2, Feb. 2021.',
            'J. K. Author, Title of His Published Book, xth ed. City of Publisher, ST, USA: Abbrev. of Publisher, year.',
            'J. K. Author, Title of Book. London, U.K.: Example Press, 2020, ser. Lecture Notes in Example Science.',
            'J. K. Author, “Title of chapter in the book,” in Title of His Published Book, X. Editor, Ed. City of Publisher, Country: Abbrev. of Publisher, 2020, ch. 2, pp. 1–9.',
            'J. K. Author, “Name of paper,” presented at the Annu. Meeting Example Soc., Troy, NY, USA, Oct. 2019.',
            'J. K. Author. “Name of page.” Example Site. Accessed: Jan. 1, 2024. [Online]. Available: https://example.org/page',
            'J. K. Author, “Name of paper,” 2020, arXiv:2001.01234.',
            'J. K. Author, “Preprint servers and first published results,” Nature, vol. 1, pp. 1–2, Feb. 2021.',
            'J. K. Author, “Name of paper,” Nature, vol. 1, pp. 1–2, Feb. 2021. [Online]. Available: https://doi.org/10.5555/abc',
        ]
        text = '\n'.join('[' + str(n) + '] ' + line for n, line in enumerate(ok, 1))
        found = self.found(text)
        # The doi.org link is the one IEEE point here; no access date is asked for a DOI.
        self.assertEqual(found, {('[16]', 'listDoiUrl')})

    def test_unclear_entries_get_only_generic_checks(self):
        found = self.ids('[1] Something without a clear form, Example Society Proceedings of Things and Stuff, 2020.\n'
                         '[2] Another one, https://example.org/x, 2020.')
        self.assertEqual(found, {'listAccess'})
        self.assertEqual(self.report('')['entries'], [])


@unittest.skipUnless(find_chrome(), 'no Chrome or Chromium')
class PageControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = (ROOT / 'docs/check-references.md').read_text()
        widget = re.search(r'<div class="[^"]*\bbibcheck"[\s\S]*?<div [^>]*data-results></div>\s*</div>', source).group()
        fallback = re.search(r'<p [^>]*data-bibcheck-nojs>[\s\S]*?</p>', source).group()
        def dynamic(path, query):
            if path == '/test.html':
                # Same classic deferred script as the real guide template.
                html = '<!doctype html><meta charset="utf-8">' + widget + fallback + '<script src="/tools-highlight.js" defer></script><script src="/bibcheck/ui.js" defer></script>'
                return html.encode(), 'text/html'
        cls.server = LocalServer(ROOT / 'site', dynamic)
        cls.browser = Chrome(find_chrome())

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.server.close()

    def js(self, expression):
        return self.browser.evaluate(expression)

    def setUp(self):
        self.browser.open(self.server.url + '/test.html')
        self.wait("!document.querySelector('[data-bibcheck]').hidden")

    def wait(self, predicate):
        self.js("new Promise((resolve, reject) => { let n = 0; const poll = () => (" + predicate + ") ? resolve(true) : ++n > 200 ? reject(Error('page did not settle')) : setTimeout(poll, 10); poll(); })")

    def choose(self, files, drop=False):
        script = 'const dt = new DataTransfer();'
        for name, text in files:
            script += 'dt.items.add(new File([' + json.dumps(text) + '], ' + json.dumps(name) + '));'
        if drop:
            script += "document.querySelector('[data-drop]').dispatchEvent(new DragEvent('drop', {dataTransfer:dt,bubbles:true,cancelable:true}));"
        else:
            script += "const file = document.querySelector('input[type=file]'); file.files = dt.files; file.dispatchEvent(new Event('change'));"
        self.js('(() => {' + script + 'return true;})()')
        self.wait("!/Reading files/.test(document.querySelector('[role=status]').textContent)")

    def run_check(self):
        self.js("document.querySelector('[data-run]').click(); true")
        # A check shows the working state first, then its results.
        self.wait("document.querySelector('[role=status]').getAttribute('data-state') !== 'working'")

    def text(self):
        return self.js("document.querySelector('[data-results]').textContent")

    def test_example_shows_the_usual_mistakes(self):
        self.js("document.querySelector('[data-example]').click(); true")
        self.wait("document.querySelector('[role=status]').getAttribute('data-state') === 'done'")
        text = self.text()
        for expected in ('chen2021', 'garcia2019', 'unique key', 'language', 'Apply all'):
            self.assertIn(expected, text)
        self.assertIn('Example', self.js("document.querySelector('[data-file-names]').textContent"))

    def test_paste_results_focus_clear_and_safe_text(self):
        bib = BOOK.replace('key,', '<img/src=x/onerror=alert(1)>,')
        self.js("document.querySelector('[data-bib]').value = " + json.dumps(bib) + '; true')
        self.run_check()
        self.assertIn('<img/src=x/onerror=alert(1)>', self.text())
        self.assertFalse(self.js("Boolean(document.querySelector('[data-results] img'))"))
        self.assertTrue(self.js("document.activeElement === document.querySelector('[data-results] h2')"))
        self.js("document.querySelector('[data-clear]').click(); true")
        self.assertEqual(self.text(), '')
        self.assertEqual(self.js("document.querySelector('[data-bib]').value"), '')
        self.assertTrue(self.js("document.activeElement === document.querySelector('[data-bib]')"))

    def test_choose_and_drop_style_and_coverage(self):
        self.choose([('references.bib', BOOK), ('preamble.tex', r'\usepackage[style=apa]{biblatex}'),
                     ('chapter.tex', r'\cite{absent}')])
        self.run_check()
        self.assertIn('style: apa', self.text())
        self.assertIn('absent', self.text())
        self.assertIn('chapter.tex', self.text())
        self.choose([('replacement.tex', r'\cite{key}')], drop=True)
        self.run_check()
        self.assertNotIn('absent', self.text())
        self.assertIn('style: apa', self.text())
        self.js("document.querySelector('[data-clear]').click(); true")
        self.choose([('references.bib', BOOK)], drop=True)
        self.run_check()
        self.assertIn('style: numeric', self.text())
        self.assertIn('coverage was not checked', self.text())
        self.assertIn('Looks fine', self.text())

    def test_new_input_removes_stale_results(self):
        self.choose([('references.bib', BOOK)])
        self.run_check()
        self.js("document.querySelector('[data-bib]').dispatchEvent(new Event('input')); true")
        self.assertEqual(self.text(), '')
        self.assertIn('Input changed', self.js("document.querySelector('[role=status]').textContent"))

    def test_wrong_file_type_and_empty_input(self):
        self.choose([('draft.pdf', 'not a bib file')])
        self.assertIn('Choose .bib, .tex, or .bcf files', self.js("document.querySelector('[role=status]').textContent"))
        self.run_check()
        self.assertIn('Paste references.bib', self.js("document.querySelector('[role=status]').textContent"))

    def paste(self, bib):
        self.js("document.querySelector('[data-bib]').value = " + json.dumps(bib) + '; true')

    def status(self):
        return self.js("document.querySelector('[role=status]').textContent")

    def test_line_control_selects_the_entry_in_the_box(self):
        filler = '\n'.join('% filler line ' + str(n) for n in range(80))
        bib = BOOK + '\n' + filler + '\n' + BOOK.replace('Alice Smith', 'Bob Jones').replace('An example', 'Other')
        self.paste(bib)
        self.run_check()
        self.assertIn('line 82', self.text())
        self.js("document.querySelector('[data-results] .bibcheck-line').click(); true")
        self.assertTrue(self.js("document.activeElement === document.querySelector('[data-bib]')"))
        start = self.js("document.querySelector('[data-bib]').selectionStart")
        end = self.js("document.querySelector('[data-bib]').selectionEnd")
        self.assertEqual(bib[start:end], BOOK.replace('Alice Smith', 'Bob Jones').replace('An example', 'Other'))
        self.assertGreater(self.js("document.querySelector('[data-bib]').scrollTop"), 0)
        # The control is a real button with a name that includes its text.
        self.assertEqual(self.js("document.querySelector('.bibcheck-line').tagName"), 'BUTTON')
        self.assertIn('line 82', self.js("document.querySelector('.bibcheck-line').getAttribute('aria-label')"))

    def test_fix_one_fix_all_download_and_undo(self):
        bib = BOOK.replace('An example', 'A & B')[:-1] + ', month={March}, doi={doi:10.1234/x}}'
        self.paste(bib)
        self.run_check()
        self.assertIn('title = {A \\& B}', self.text())
        self.assertEqual(self.js("document.querySelectorAll('[data-fix]').length"), 3)
        self.js("document.querySelector('[data-fix]').click(); true")
        self.assertEqual(self.js("document.querySelectorAll('[data-fix]').length"), 2)
        self.assertTrue(self.js("document.activeElement.hasAttribute('data-fix')"))
        self.assertIn('Fixed in key', self.status())
        self.js("document.querySelector('[data-fix-all]').click(); true")
        box = self.js("document.querySelector('[data-bib]').value")
        self.assertIn('month={3}', box)
        self.assertIn('doi={10.1234/x}', box)
        self.assertIn(r'title={A \& B}', box)
        self.assertEqual(self.js("document.querySelectorAll('[data-fix]').length"), 0)
        self.assertTrue(self.js("document.activeElement.hasAttribute('data-download')"))
        self.assertIn('Download references.bib', self.text())
        saved = self.js("""new Promise(resolve => {
            const make = URL.createObjectURL;
            URL.createObjectURL = blob => { blob.text().then(resolve); return make(blob); };
            HTMLAnchorElement.prototype.click = function () { window.savedName = this.download; };
            document.querySelector('[data-download]').click();
        })""")
        self.assertEqual(saved, box)
        self.assertEqual(self.js('window.savedName'), 'references.bib')
        self.js("document.querySelector('[data-undo]').click(); true")
        self.assertEqual(self.js("document.querySelector('[data-bib]').value"), bib)
        self.assertEqual(self.js("document.querySelectorAll('[data-fix]').length"), 3)

    def test_several_files_name_the_file_and_download_each(self):
        self.choose([('a.bib', BOOK + '\n'), ('b.bib', BOOK.replace('key,', 'other,').replace('An example', 'C & D'))])
        self.assertIn('% From the file b.bib', self.js("document.querySelector('[data-bib]').value"))
        self.run_check()
        self.assertIn('b.bib, line 1', self.text())
        self.js("document.querySelector('[data-fix-all]').click(); true")
        self.assertEqual(self.js("[...document.querySelectorAll('[data-download]')].map(b => b.textContent)"), ['Download b.bib'])

    def test_by_entry_view_groups_points_under_each_entry(self):
        self.paste(BOOK.replace('An example', 'A & B')[:-1] + ', month={Spring}}\n' + BOOK.replace('key,', 'second,').replace('date={2024}', 'date={May 2024}'))
        self.run_check()
        self.js("document.querySelector('input[value=entry]').click(); true")
        headings = self.js("[...document.querySelectorAll('[data-groups] h3')].map(h => h.textContent)")
        self.assertEqual(headings, ['key (line 1)', 'second (line 2)'])
        self.assertIn('May print wrong', self.text())
        self.js("document.querySelector('input[value=severity]').click(); true")
        self.assertIn('May print wrong (', self.js("document.querySelector('[data-groups] h3').textContent"))

    def test_repeated_points_show_once_with_their_entries_and_one_fix(self):
        library = '\n'.join(BOOK.replace('key,', 'k' + str(n) + ',').replace('An example', 'T' + str(n))[:-1] + ', language={en}}' for n in range(3))
        self.paste(library)
        self.run_check()
        items = self.js("[...document.querySelectorAll('[data-groups] li')].map(li => li.querySelector('strong').textContent)")
        self.assertEqual(items, ['3 entries — language'])
        self.assertEqual(self.js("document.querySelector('.bibcheck-keys summary').textContent"), 'Show the 3 entries')
        self.assertEqual(self.js("document.querySelectorAll('.bibcheck-keys .bibcheck-line').length"), 3)
        self.assertEqual(self.js("document.querySelector('[data-fix]').textContent"), 'Apply these 3 fixes')
        self.js("document.querySelector('[data-fix]').click(); true")
        self.assertEqual(self.js("document.querySelector('[data-bib]').value").count('language={english}'), 3)
        self.assertIn('Fixed in 3 entries', self.status())

    def test_bcf_file_every_entry_toggle_and_consistency(self):
        other = BOOK.replace('key,', 'other,').replace('An example', 'A & B')
        self.choose([('references.bib', BOOK + '\n' + ARTICLE.replace('key,', 'art,').replace('An example', 'LOUD TITLE HERE')), ('main.bcf', BCF.replace('>key<', '>art<'))])
        self.paste(BOOK + '\n' + other + '\n' + ARTICLE.replace('key,', 'art,').replace('An example', 'LOUD TITLE HERE'))
        self.run_check()
        self.assertIn('a&b', self.text())
        self.assertIn('main.bcf, line 5', self.text())
        self.assertNotIn('A & B', self.text())
        self.assertIn('1 title is in all capitals', self.text())
        self.assertIn('0 of 1 article has a DOI', self.text())
        self.js("const box = document.querySelector('[data-every]'); box.checked = true; box.dispatchEvent(new Event('input')); true")
        self.run_check()
        self.assertIn('Escape', self.text())

    def test_ieee_from_metadata_review_changes_and_copy(self):
        bib = ARTICLE.replace('Example Journal', 'Journal of Applied Physics')[:-1] + ', month={June}}'
        self.choose([('references.bib', bib), ('metadata.tex', '\\thesissetup{\n  citation-style = ieee,\n}'), ('chapter.tex', r'\cite{key}')])
        self.run_check()
        self.assertIn('style: ieee', self.text())
        self.assertIn('citation-style setting in metadata.tex', self.text())
        self.assertIn('IEEE Reference Guide', self.text())
        self.assertTrue(self.js("document.querySelector('[data-results] a[href*=\"ieeeauthorcenter\"]') !== null"))
        # metadata.tex is a setting, not a chapter: the citation in chapter.tex still counts.
        self.assertNotIn('metadata.tex, line', self.text())
        self.js("document.querySelector('[data-fix-all]').click(); true")
        box = self.js("document.querySelector('[data-bib]').value")
        self.assertIn('journaltitle={J. Appl. Phys.}', box)
        self.assertIn('month={6}', box)
        changes = self.js("[...document.querySelectorAll('[data-changes] li')].map(li => li.textContent)")
        self.assertEqual(len(changes), 2)
        self.assertTrue(all(c.startswith('key: ') for c in changes))
        self.assertIn('journaltitle = {Journal of Applied Physics} became journaltitle = {J. Appl. Phys.}', ' '.join(changes))
        self.assertIn('Review the 2 changes', self.text())
        copied = self.js("""new Promise(resolve => {
            Object.defineProperty(navigator, 'clipboard', {value: {writeText: text => { resolve(text); return Promise.resolve(); }}, configurable: true});
            document.querySelector('[data-copy]').click();
        })""")
        self.assertEqual(copied, box)
        self.wait("/Copied the corrected text/.test(document.querySelector('[role=status]').textContent)")
        self.js("document.querySelector('[data-undo]').click(); true")
        self.assertFalse(self.js("Boolean(document.querySelector('[data-changes]'))"))
        self.js("document.querySelector('[data-clear]').click(); true")
        self.paste(bib)
        self.run_check()
        self.assertIn('style: numeric', self.text())

    def test_copy_without_clipboard_selects_the_text(self):
        self.paste(BOOK.replace('An example', 'A & B'))
        self.run_check()
        self.js("document.querySelector('[data-fix-all]').click(); true")
        self.js("Object.defineProperty(navigator, 'clipboard', {value: undefined, configurable: true}); document.querySelector('[data-copy]').click(); true")
        self.wait("/is selected/.test(document.querySelector('[role=status]').textContent)")
        self.assertTrue(self.js("document.activeElement === document.querySelector('[data-bib]')"))
        self.assertEqual(self.js("(b => b.selectionEnd - b.selectionStart)(document.querySelector('[data-bib]'))"),
                         len(self.js("document.querySelector('[data-bib]').value")))

    def list_mode(self):
        self.js("(r => { r.checked = true; r.dispatchEvent(new Event('change')); })(document.querySelector('input[name=bibcheck-mode][value=list]')); true")

    def run_list(self, text):
        self.js("document.querySelector('[data-list]').value = " + json.dumps(text) + "; document.querySelector('[data-list-run]').click(); true")
        self.wait("document.querySelector('[role=status]').getAttribute('data-state') !== 'working'")

    def test_paste_mode_lists_points_by_entry_and_copies_a_checklist(self):
        self.paste(BOOK.replace('An example', 'A & B'))
        self.run_check()
        self.list_mode()
        self.assertTrue(self.js("document.querySelector('[data-bib-input]').hidden"))
        self.assertFalse(self.js("document.querySelector('[data-list-input]').hidden"))
        self.assertEqual(self.text(), '')
        text = ('REFERENCES\n[1] A. Kumar, “Deep learning for sensing,” IEEE Transactions on Geoscience and Remote\nSensing, vol. 58, no. 4, pp. 1–9, April 2020.\n'
                '45\n[2] W. Chen, “Thin-film growth,” IEEE Trans. Commun., vol. 1, no. 2, pp. 3–9, Mar. 2021.\n'
                '[3] J. Lee, “Ocean data,” IEEE Trans. Geoscience and Remote Sensing, vol. 3, no. 1, pp. 5–8, Jan. 2019.')
        self.run_list(text)
        self.assertEqual(self.js("document.querySelector('[role=status]').getAttribute('data-state')"), 'done')
        self.assertIn('2 of 3 references need a look; most common: journal names not abbreviated (2).', self.status())
        self.assertTrue(self.js("document.activeElement === document.querySelector('[data-results] h2')"))
        headings = self.js("[...document.querySelectorAll('[data-results] h3')].map(h => h.textContent)")
        self.assertEqual(len(headings), 2)
        self.assertTrue(headings[0].startswith('[1] A. Kumar, “Deep learning for sensing,”'))
        self.assertTrue(headings[1].startswith('[3] J. Lee'))
        self.assertIn('IEEE Trans. Geosci. Remote Sens.', self.text())
        self.assertIn('Not checked:', self.text())
        self.assertTrue(self.js("document.querySelector('[data-results] a[href*=\"ieeeauthorcenter\"]') !== null"))
        # The entry number selects the entry in the box.
        self.js("document.querySelector('[data-results] h3 .bibcheck-line').click(); true")
        start, end = self.js("(b => [b.selectionStart, b.selectionEnd])(document.querySelector('[data-list]'))")
        self.assertTrue(text[start:end].startswith('[1] A. Kumar'))
        self.assertTrue(text[start:end].endswith('April 2020.'))
        copied = self.js("""new Promise(resolve => {
            Object.defineProperty(navigator, 'clipboard', {value: {writeText: text => { resolve(text); return Promise.resolve(); }}, configurable: true});
            document.querySelector('[data-list-copy]').click();
        })""")
        self.assertEqual(copied.splitlines(), ['[1] Abbreviate the journal name: IEEE Trans. Geosci. Remote Sens.', '[1] Abbreviate the month: Apr.',
                                               '[3] Abbreviate the journal name: IEEE Trans. Geosci. Remote Sens.'])
        self.wait("/Copied a checklist of 3 points/.test(document.querySelector('[role=status]').textContent)")
        # New text or style makes the results stale; Clear empties the box.
        self.js("document.querySelector('[data-list]').dispatchEvent(new Event('input')); true")
        self.assertEqual(self.text(), '')
        self.assertIn('Check the list again', self.status())
        self.js("document.querySelector('[data-list-clear]').click(); true")
        self.assertEqual(self.js("document.querySelector('[data-list]').value"), '')
        self.assertTrue(self.js("document.activeElement === document.querySelector('[data-list]')"))

    def test_paste_mode_other_style_clean_empty_and_fallback_copy(self):
        self.list_mode()
        self.js("document.querySelector('[data-list-run]').click(); true")
        self.assertIn('Paste your reference list', self.status())
        self.run_list('REFERENCES\n12\n')
        self.assertIn('No references found', self.status())
        self.run_list(CLEAN.format(n=1) + '\n' + CLEAN.format(n=2))
        self.assertIn('Looks fine', self.text())
        self.assertIn('No problems found in 2 references', self.status())
        self.js("document.querySelector('input[name=bibcheck-list-style][value=other]').click(); true")
        self.run_list('Smith, J. (2020). A title. Journal, 1, 1-2.\nJones, K. (2021). Web page. https://example.org/a')
        self.assertIn('each line counts as one reference', self.text())
        self.assertIn('Only the checks for every style ran', self.text())
        self.assertIn('#2 Jones, K.', self.text())
        self.js("Object.defineProperty(navigator, 'clipboard', {value: undefined, configurable: true}); document.querySelector('[data-list-copy]').click(); true")
        self.wait("/is selected below/.test(document.querySelector('[role=status]').textContent)")
        self.assertEqual(self.js("getSelection().toString()").strip(), '#2 Add the date you accessed this URL')
        self.js("(r => { r.checked = true; r.dispatchEvent(new Event('change')); })(document.querySelector('input[name=bibcheck-mode][value=bib]')); true")
        self.assertEqual(self.text(), '')
        self.assertFalse(self.js("document.querySelector('[data-bib-input]').hidden"))

    def test_paste_example_and_link_to_the_paste_mode(self):
        self.browser.open(self.server.url + '/test.html?from=toolbox#paste')
        self.wait("!document.querySelector('[data-bibcheck]').hidden")
        self.assertFalse(self.js("document.querySelector('[data-list-input]').hidden"))
        self.js("document.querySelector('[data-list-example]').click(); true")
        self.wait("document.querySelector('[role=status]').getAttribute('data-state') === 'done'")
        for expected in ('List only the first author', 'Write the DOI without the link', 'Add the date you accessed this URL',
                         'Write the preprint as year, arXiv:number', 'Add the publisher’s city', 'Add USA after the state'):
            self.assertIn(expected, self.text())

    def test_javascript_disabled_leaves_checklist_route(self):
        self.browser.call('Emulation.setScriptExecutionDisabled', value=True)
        try:
            self.browser.open(self.server.url + '/test.html')
            self.assertTrue(self.js("document.querySelector('[data-bibcheck]').hidden"))
            self.assertFalse(self.js("document.querySelector('[data-bibcheck-nojs]').hidden"))
            self.assertIn('checklist', self.js("document.querySelector('[data-bibcheck-nojs]').textContent"))
        finally:
            self.browser.call('Emulation.setScriptExecutionDisabled', value=False)


class OfflineGuide(unittest.TestCase):
    @unittest.skipUnless(build_site.pandoc_ready(), 'no Pandoc 3.11 or newer')
    def test_offline_render_replaces_controls_with_online_route_and_checklist(self):
        site = build_site.Site(offline=True)
        html = site.render('docs/check-references.md')
        self.assertEqual(site.errors, [])
        self.assertIn(site.site_url + '/guide/check-references.html', html)
        self.assertNotIn('data-bibcheck hidden', html)
        self.assertNotIn('bibcheck/ui.js', html)
        self.assertNotIn('bibcheck-interactive-start', html)
        self.assertIn('checklist below', html)
        self.assertIn('the same checks by hand', html)
        self.assertIn('<details id="checklist-without-javascript" open>', html)


if __name__ == '__main__':
    unittest.main()
