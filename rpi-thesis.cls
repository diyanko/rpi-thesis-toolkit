% rpi-thesis.cls: the formatting for an RPI master's thesis or doctoral
% dissertation. You normally never edit this file: your words go in chapters/,
% your details in metadata.tex, and extra packages in preamble.tex.
%
% Unofficial community class; not affiliated with or endorsed by RPI or OGE.
% Copyright (c) 2026 Diyanko Bhowmik and contributors. See LICENSE.md.
%
% For reviewers, including OGE staff: the class is the standard report class
% plus only what RPI's rules require. Each section below names the part of
% the Dissertation and Thesis Manual (2026) it follows; to adjust a rule,
% change only that section. docs/project/requirements.md maps every rule to
% its source and to how it is tested.
%
% What is in this file:
%    1. Identity and options          8. Page numbers
%    2. Fonts                         9. Appendices
%    3. Packages                     10. Your thesis settings (metadata.tex)
%    4. Page layout and spacing      11. Title page and seal
%    5. Headings                     12. Commands for main.tex
%    6. Contents and lists           13. Links and PDF properties
%    7. Captions and floats

% ---------------------------------------------------------------------------
% 1. Identity and options. Rules: page-size, font (12 pt, US letter)
% ---------------------------------------------------------------------------
\NeedsTeXFormat{LaTeX2e}[2022-06-01]
\ProvidesClass{rpi-thesis}[2026/12/30 v0.15.2 RPI community thesis starter]
% Every compile says which version this is and where the newest one lives.
\typeout{rpi-thesis \csname ver@rpi-thesis.cls\endcsname. Newest version:^^J
  https://diyanko.github.io/rpi-thesis-toolkit/downloads/rpi-thesis.cls}
% Settings live in metadata.tex, so the class takes no options.
\DeclareOption*{\ClassError{rpi-thesis}{Unsupported class option: \CurrentOption}
  {Use metadata.tex for settings. This starter uses 12pt, letterpaper, oneside.}}
\ProcessOptions\relax
\LoadClass[12pt,letterpaper,oneside]{report}

% ---------------------------------------------------------------------------
% 2. Fonts: Times-style text and math at 12 pt (manual 2.1, p. 16).
%    pdfLaTeX (the default) or, for Unicode input, LuaLaTeX and XeLaTeX.
%    Rules: font
% ---------------------------------------------------------------------------
\RequirePackage{iftex}
\ifPDFTeX
  \RequirePackage[T1]{fontenc}
  \RequirePackage{newtxtext,newtxmath}
  % newtxmath defines \openbox, which amsthm defines again. Clear it only if
  % amsthm is loaded later, so \usepackage{amsthm} in preamble.tex just works.
  \AddToHook{package/amsthm/before}{\let\openbox\relax}
  % newtxmath provides the AMS commands. Avoid redefinitions if a student
  % pastes \usepackage{amssymb} or \usepackage{amsfonts} into preamble.tex.
  \@namedef{ver@amssymb.sty}{2013/01/14 v3.01 (symbols provided by rpi-thesis)}
  \@namedef{ver@amsfonts.sty}{2013/01/14 v3.01 (symbols provided by rpi-thesis)}
  % The one amssymb command newtxmath lacks.
  \providecommand{\yen}{\mbox{\textyen}}
\else
  % Establish conventional AMS command names before unicode-math replaces
  % their Unicode equivalents; it does not define every traditional alias.
  \RequirePackage{amssymb}
  \RequirePackage{fontspec}
  % Load the files from the TeX distribution; do not depend on OS font discovery.
  \setmainfont{texgyretermes}[
    Extension=.otf,UprightFont=*-regular,BoldFont=*-bold,
    ItalicFont=*-italic,BoldItalicFont=*-bolditalic]
  \RequirePackage{unicode-math}
  \setmathfont{texgyretermes-math.otf}
  % TeX Gyre Termes Math lacks 24 AMS symbols (\bigstar, \Finv, \Game,
  % \digamma, \pitchfork, \precneqq, \subseteqq, ...); take exactly those
  % from STIX Two Math, also Times-style. Without this they print blank.
  % A TeX install without STIX Two still compiles, with a warning to check
  % these symbols and install the missing font before submitting.
  \IfFontExistsTF{STIXTwoMath-Regular.otf}{%
    \setmathfont{STIXTwoMath-Regular.otf}[range={"03DD,"03F6,"2132,"2141,
      "22D4,"25B4,"25B5,"25BE,"25BF,"2605,"27CB,"27CD,"2A1D,"2A5E,
      "2AB5-"2ABA,"2AC5,"2AC6,"2ACB,"2ACC}]}{%
    \ClassWarningNoLine{rpi-thesis}{STIX Two Math font not found. Some math
      symbols may be blank. Update your full TeX Live installation and
      recompile, then check your equations. See Help in the guide}}
\fi

% ---------------------------------------------------------------------------
% 3. Packages every thesis uses. Add your own in preamble.tex.
%    Rules: none here (the sections below use these packages)
% ---------------------------------------------------------------------------
\RequirePackage{etoolbox}    % hooks used below
\RequirePackage{graphicx}    % \includegraphics
\RequirePackage{amsmath}     % equations
\RequirePackage{booktabs}    % \toprule, \midrule, \bottomrule
\RequirePackage{url}         % \url
\RequirePackage{setspace}    % double and single spacing
\RequirePackage[titles]{tocloft}  % section 6
\RequirePackage{caption}     % section 7

% ---------------------------------------------------------------------------
% 4. Page layout and spacing: 1 in margins (manual 2.2, p. 16); double-
%    spaced text, single-spaced quotations, captions, tables, and figures
%    (manual 2.1, p. 16).
%    Rules: page-size, double-spacing, single-spacing, page-number-position,
%    url-font, equations
% ---------------------------------------------------------------------------
% Page numbers sit 0.75 in from the page edge (footer and header baselines).
\RequirePackage[margin=1in,footskip=0.25in,headheight=12pt,headsep=0.25in]
  {geometry}
% Double spacing starts at \begin{document} on purpose: it overrides any
% \singlespacing, \onehalfspacing, or \setstretch in preamble.tex, because the
% manual asks for double-spaced text. Use the singlespace environment for
% the parts the manual lets you single space.
\AtBeginDocument{\doublespacing\pagestyle{plain}}
\setlength{\parindent}{0.4in}  % from RPI's template
\raggedbottom
% A paragraph TeX cannot set within its normal limits gets slightly looser
% lines instead of a line that runs into the right margin (manual 2.2: nothing
% in the margins). Paragraphs that already fit are not changed.
\setlength{\emergencystretch}{3em}
% \par first: without a blank line in the source, \singlespacing would set the
% whole paragraph above the quotation single spaced.
\AtBeginEnvironment{quote}{\par\singlespacing}
\AtBeginEnvironment{quotation}{\par\singlespacing}
% The space around displayed equations grows with the line spacing:
% setspace already does this (\displayskipstretch), so it is not repeated
% here. RPI's template scales it inside its own copy of setspace's code;
% doing both doubled the gap (about 33 pt above an equation instead of 20).
% Footnotes are numbered through the whole document, not per chapter.
\counterwithout{footnote}{chapter}
% URLs in the text font: one font throughout (OGE checklist). This covers
% \url, \href, \nolinkurl, and biblatex's url and doi fields, in the body,
% footnotes, captions, and attributions. Set again when the document starts,
% so a \urlstyle{tt} line in preamble.tex or a package cannot bring back the
% typewriter font. Type a web address with \url{...}, not \texttt{...}.
\urlstyle{same}
\AddToHook{begindocument/end}{\urlstyle{same}}
% Reference lists (biblatex, loaded for citation-style or in preamble.tex):
% one blank line between entries, single-spaced inside them (manual 2.1,
% p. 16), left-aligned, and long URLs wrap inside the margins. Set right
% after biblatex loads, so a student's own setting on a later line still
% wins. When another package loads biblatex (biblatex-chicago does, then sets
% its own spacing), wait until that package has finished.
\def\rpi@bibdefaults{%
  \setlength{\bibitemsep}{\baselineskip}%
  \setcounter{biburlnumpenalty}{9000}%
  \setcounter{biburllcpenalty}{9000}%
  \setcounter{biburlucpenalty}{9000}}
% \rpi@after@loader\cmd runs \cmd after a package finishes; \@currnamestack
% starts with the file that loaded it ({name}{ext}{catcode}): another
% package, or the document itself. If the stack is empty (no file to wait
% for), \cmd runs at once.
\def\rpi@after@loader#1{%
  \ifx\@currnamestack\@empty
    #1%
  \else
    \expandafter\rpi@after@loader@from\@currnamestack\@nil#1%
  \fi}
\def\rpi@after@loader@from#1#2#3#4\@nil#5{%
  \def\@tempa{#2}\def\@tempb{sty}%
  \ifx\@tempa\@tempb
    \AddToHook{package/#1/after}{\rpi@after@loader#5}%
  \else
    #5%
  \fi}
\AddToHook{package/biblatex/after}{\rpi@after@loader\rpi@bibdefaults}
% Without biblatex (BibTeX, with or without natbib, or a thebibliography
% list typed by hand), the same layout: single spaced, one blank line between
% entries, titled \referencesname, and listed in the contents like
% \thesisreferences (manual 1.3, p. 4). natbib's \bibsep is set once natbib
% has loaded, so a student's own \setlength{\bibsep}{...} on a later line
% still wins. tocbibind adds its own contents line.
\AddToHook{package/natbib/after}{\rpi@after@loader\rpi@natbibdefaults}
\def\rpi@natbibdefaults{\setlength{\bibsep}{\baselineskip}}
\def\rpi@thebibliography{%
  \@ifpackageloaded{tocbibind}{}{%
    \clearpage\phantomsection\addcontentsline{toc}{chapter}{\referencesname}}%
  \singlespacing\raggedright
  \appto\@openbib@code{\itemsep\baselineskip\parsep\z@}}% report's own list
\AtEndPreamble{\@ifpackageloaded{biblatex}{\appto\bibsetup{\raggedright}}
  {\AtBeginEnvironment{thebibliography}{\rpi@thebibliography}}}

% Citation style (setting citation-style in metadata.tex, section 10). The
% student chooses the style (manual 3.2, pp. 32-34); the starter presets
% ieee. For each value the class loads biblatex with Biber, then that style's
% settings below, so a student's own \ExecuteBibliographyOptions,
% \DeclareSourcemap, or format in preamble.tex, read later, still wins. With
% custom, or with no citation-style at all, the class loads nothing: a
% biblatex or natbib line in preamble.tex decides.
\ExplSyntaxOn
\tl_new:N \g_rpi_cite_tl                % the setting; empty if never set
\tl_new:N \g_rpi_cite_done_tl           % the value already acted on
\bool_new:N \g_rpi_cite_brackets_bool   % separate-citation-brackets
% Called by \thesissetup after reading its settings.
\cs_new_protected:Npn \rpi_cite_load:
  {
    \tl_if_empty:NF \g_rpi_cite_tl
      {
        \tl_if_empty:NTF \g_rpi_cite_done_tl
          {
            \tl_gset_eq:NN \g_rpi_cite_done_tl \g_rpi_cite_tl
            \str_if_eq:VnF \g_rpi_cite_tl { custom }
              {
                \@ifpackageloaded { biblatex } { \rpi_cite_unused:n { biblatex } }
                  {
                    \@ifpackageloaded { natbib } { \rpi_cite_unused:n { natbib } }
                      { \use:c { rpi@cite@ \g_rpi_cite_tl } }
                  }
              }
          }
          {
            \tl_if_eq:NNF \g_rpi_cite_tl \g_rpi_cite_done_tl
              {
                \ClassError{rpi-thesis}{citation-style~is~set~twice~in~
                    metadata.tex:~\tl_to_str:N \g_rpi_cite_done_tl\c_space_tl
                    and~\tl_to_str:N \g_rpi_cite_tl}
                  {Keep~one~citation-style~line~in~metadata.tex.}
              }
          }
      }
  }
% preamble.tex loads biblatex (or natbib) although citation-style names a style.
\cs_new_protected:Npn \rpi_cite_unused:n #1
  {
    \ClassWarningNoLine{rpi-thesis}{citation-style~=~\tl_to_str:N \g_rpi_cite_tl
      \c_space_tl in~metadata.tex~is~not~used:~preamble.tex~already~loads~#1,~
      and~that~line~decides~the~citation~style.~To~use~the~setting,~delete~
      the~line~that~loads~#1~from~preamble.tex.~To~keep~your~own~line,~
      write~citation-style~=~custom}
  }
\AddToHook{begindocument/before}
  {
    \tl_if_empty:NF \rpi@bibqueue
      {
        \@ifpackageloaded { biblatex } { }
          {
            \ClassError{rpi-thesis}{No~citation~style~loads~biblatex,~so~
                \token_to_str:N \addbibresource\c_space_tl cannot~work}
              {Add~citation-style~=~ieee~(or~your~style)~inside~the~
               thesissetup~braces~of~metadata.tex.~With~citation-style~=~
               custom,~load~biblatex~yourself~in~preamble.tex.}
          }
      }
    \@ifpackageloaded { biblatex }
      {
        \bool_if:NT \g_rpi_cite_brackets_bool
          {
            \clist_if_in:NVT \c_rpi_cite_bracketed_clist \blx@cbxfile
              { \rpi@cite@separate }
          }
      }
      { }
  }
% Styles that print numbers in square brackets: OGE asks for each number in
% its own brackets, [1], [2], [3] (manual 3.3, p. 34; OGE, Common STEM
% Citation Styles, IEEE row). Author-date and superscript styles are left alone.
\clist_const:Nn \c_rpi_cite_bracketed_clist
  { numeric, numeric-comp, numeric-verb, ieee, ieee-comp,
    trad-plain, trad-unsrt, trad-abbrv }
\ExplSyntaxOff
% \addbibresource before biblatex is loaded: remembered and passed on once
% biblatex loads, or a clear error if nothing loads it.
\let\rpi@bibqueue\@empty
\newcommand*{\addbibresource}[2][]{\g@addto@macro\rpi@bibqueue{\addbibresource[#1]{#2}}}
\AddToHook{package/biblatex/before}{\let\addbibresource\@undefined}
\AddToHook{package/biblatex/after}{\rpi@bibqueue\global\let\rpi@bibqueue\@empty}
% One number per pair of brackets: [1], [2, p. 5] rather than [1, 2, p. 5]
% or [1-3]. A note before or after the numbers stays inside the first or last
% brackets. Applies to \cite, \parencite, \autocite, \textcite and their
% multi-source forms (\cites, ...), in captions and tables too. A key that
% is not in the .bib file still prints in brackets, [key], as before. Opt
% out: separate-citation-brackets = false.
\def\rpi@cite@separate{%
  \providebool{bbx:subentry}%
  \renewcommand*{\iffinalcitedelim}{\iflastcitekey}%
  \newbibmacro*{rpi:cite}{%
    \printtext[bibhyperref]{%
      \printfield{labelprefix}%
      \printfield{labelnumber}%
      \ifbool{bbx:subentry}{\printfield{entrysetcount}}{}}}%
  \newbibmacro*{rpi:textcite}{%
    \ifnameundef{labelname}
      {\printfield[citetitle]{labeltitle}}
      {\printnames{labelname}}%
    \printdelim{namelabeldelim}\bibopenbracket
    \ifnumequal{\value{citecount}}{1}{\usebibmacro{prenote}}{}%
    \usebibmacro{rpi:cite}}%
  \DeclareCiteCommand{\cite}[\mkbibbrackets]
    {\usebibmacro{prenote}}
    {\usebibmacro{citeindex}\usebibmacro{rpi:cite}}
    {\bibclosebracket\multicitedelim\bibopenbracket}
    {\usebibmacro{postnote}}%
  \DeclareCiteCommand{\parencite}[\mkbibbrackets]
    {\usebibmacro{prenote}}
    {\usebibmacro{citeindex}\usebibmacro{rpi:cite}}
    {\bibclosebracket\multicitedelim\bibopenbracket}
    {\usebibmacro{postnote}}%
  \DeclareCiteCommand{\textcite}
    {}
    {\usebibmacro{citeindex}%
     \iffirstcitekey
       {\setcounter{textcitetotal}{1}}
       {\stepcounter{textcitetotal}\textcitedelim}%
     \usebibmacro{rpi:textcite}}
    {\bibclosebracket}
    {\usebibmacro{postnote}\bibclosebracket}%
  \DeclareMultiCiteCommand{\cites}[\mkbibbrackets]{\cite}
    {\bibclosebracket\multicitedelim\bibopenbracket}%
  \DeclareMultiCiteCommand{\parencites}[\mkbibbrackets]{\parencite}
    {\bibclosebracket\multicitedelim\bibopenbracket}%
  \DeclareMultiCiteCommand{\textcites}{\textcite}{\multicitedelim}}
% The styles. csquotes sets the quotation marks biblatex uses in titles.
\def\rpi@cite@load#1{\RequirePackage{csquotes}\RequirePackage[backend=biber,#1]{biblatex}}
% A DOI replaces the URL and its access date, except for web pages, so a
% reference prints one link (IEEE Reference Guide; Chicago and ACS prefer
% the DOI too).
\def\rpi@cite@doionly{\DeclareSourcemap{\maps[datatype=bibtex]{%
  \map{\pernottype{online}\pernottype{www}\pernottype{electronic}%
    \step[fieldsource=doi,final]%
    \step[fieldset=url,null]\step[fieldset=urldate,null]}}}}
% ieee: the IEEE Reference Guide as OGE reads it. biblatex-ieee already
% shortens more than six authors to the first and "et al.", abbreviates
% months (Dec.), and prints "Accessed: Jan. 1, 2024." before a URL. Added
% here: a DOI replaces the URL and its access date (not for web pages); no
% series for books and conference papers, and no publisher or sponsoring
% organization for conference papers; an article number (eid) replaces the
% pages and follows the date; "doi:" in plain letters; and arXiv preprints as
% author, "title," year, arXiv:number in italics, with no URL.
\def\rpi@cite@ieee{%
  \rpi@cite@load{style=ieee,isbn=false}%
  % biblatex-ieee before v1.4 (2023 and older TeX Live, such as Linux
  % distributions' packages) prints web pages without "Accessed:".
  % Checked at \begin{document}, once every package has loaded.
  \AtBeginDocument{\@ifundefined{ver@ieee.bbx}{}{%
    \expandafter\@ifl@t@r\csname ver@ieee.bbx\endcsname{2023/01/01}{}{%
      \ClassWarningNoLine{rpi-thesis}{Your TeX Live's IEEE citation style is
        older than 2023, so web pages may print without "Accessed:" as OGE
        expects. Update TeX Live, or compile on Overleaf}}}}%
  \rpi@cite@doionly
  \DeclareSourcemap{\maps[datatype=bibtex]{%   biblatex adds these after the DOI map
    \map{\pertype{book}\pertype{mvbook}\pertype{proceedings}\pertype{mvproceedings}%
      \pertype{inproceedings}\pertype{conference}%
      \step[fieldset=series,null]}%
    \map{\pertype{inproceedings}\pertype{conference}%
      \step[fieldset=publisher,null]\step[fieldset=organization,null]}%
    \map{\step[fieldsource=eid,final]\step[fieldset=pages,null]}%
    \map{\step[fieldsource=eprinttype,matchi=arxiv,final]%
      \step[fieldsource=eprint,final]%
      \step[typesource=online,typetarget=unpublished]%
      \step[typesource=misc,typetarget=unpublished]%
      \step[fieldset=url,null]\step[fieldset=urldate,null]}}}%
  % Older biblatex-ieee (as in TeX Live 2023) has no artno string or format.
  \NewBibliographyString{artno}%
  \DefineBibliographyStrings{english}{artno={Art\adddot\addnbspace no\adddot}}%
  \DeclareFieldFormat[article]{eid}{\bibstring{artno}\addnbspace##1}%
  \DeclareFieldFormat{doi}{doi\addcolon\space
    \ifhyperref{\href{https://doi.org/##1}{\nolinkurl{##1}}}{\nolinkurl{##1}}}%
  \DeclareFieldFormat{eprint:arxiv}{%
    \ifhyperref{\href{https://arxiv.org/abs/##1}{\mkbibemph{arXiv:##1}}}
      {\mkbibemph{arXiv:##1}}}%
  \renewbibmacro*{eprint}{%
    \iffieldequalstr{eprinttype}{arxiv}{\setunit{\addcomma\space}}{}%
    \iffieldundef{eprinttype}
      {\printfield{eprint}}
      {\printfield[eprint:\strfield{eprinttype}]{eprint}}}}
% numeric: numbers in order of first citation, access date "(Accessed Jan.
% 1, 2024)" instead of "(visited on 01/01/2024)".
\def\rpi@cite@numeric{%
  \rpi@cite@load{style=numeric,sorting=none,urldate=long}%
  \rpi@cite@doionly\uspunctuation
  \DefineBibliographyStrings{english}{urlseen={Accessed}}}
% apa: biblatex-apa prints "Retrieved October 14, 2026, from" before a URL.
% It prints a @misc preprint without its arXiv number, so preprints become
% @online.
\def\rpi@cite@apa{%
  \rpi@cite@load{style=apa}%
  \DeclareSourcemap{\maps[datatype=bibtex]{%
    \map{\step[fieldsource=eprinttype,matchi=arxiv,final]%
      \step[typesource=misc,typetarget=online]}}}}
% \fullcite for chapter attributions and captions (manual 2.8, pp. 27-29):
% the whole reference with the author's name first, every time. biblatex-mla
% printed nothing, and Chicago author-date "id." or a bare year, for a source
% cited before.
\def\rpi@cite@fullcite#1{%
  \DeclareCiteCommand{\fullcite}{\usebibmacro{prenote}}
    {#1\usedriver{\DeclareNameAlias{sortname}{default}}{\thefield{entrytype}}#1}
    {\multicitedelim}{\usebibmacro{postnote}}}
% chicago: author-date, with biblatex-chicago ("Accessed October 14, 2026.").
\def\rpi@cite@chicago{%
  \RequirePackage{csquotes}\RequirePackage[authordate,backend=biber]{biblatex-chicago}%
  \rpi@cite@doionly\rpi@cite@fullcite{}}
% mla: biblatex-mla ("Accessed 14 Oct. 2026."). \csgundef stops MLA's
% repeated-author dash in captions and the reference list.
\def\rpi@cite@mla{%
  \rpi@cite@load{style=mla}\uspunctuation
  \rpi@cite@fullcite{\csgundef{bbx@lasthash}}}
% acs: biblatex-chem's chem-acs. Superscript numbers, the most common ACS form
% (OGE, Common STEM Citation Styles), for \parencite and \cite too; the first
% ten authors, then "et al." (same sheet); DOIs and URLs printed, a DOI
% replacing the URL; access date "(accessed 2023-06-21)" as in the manual's
% ACS example (manual 3.4, Figure 3.4, p. 36).
\def\rpi@cite@acs{%
  \rpi@cite@load{style=chem-acs,doi=true,eprint=true,url=true,urldate=iso,
    maxbibnames=10,minbibnames=10}%
  \rpi@cite@doionly
  % chem-acs prints a conference paper without its title, and an
  % organization's name or a web page's title without the period after it.
  \renewbibmacro*{in:}{%
    \ifentrytype{inproceedings}{\printfield{title}\setunit{\addperiod\space}}{}%
    \bibstring{in}\printunit{\intitlepunct}}%
  \renewcommand*{\labelnamepunct}{\addperiod\space}%
  \DeclareFieldFormat[online]{title}{##1\adddot}%
  \let\cite\supercite\let\parencite\supercite
  \let\cites\supercites\let\parencites\supercites}

% A change to the paper, margins, page-number distance, or text size (by
% \geometry, \newgeometry, or a \setlength in preamble.tex or a chapter)
% gets one warning, at \begin{document} or when the first changed page is
% finished. The values: US letter and 1 in margins (manual 2.2, p. 16), page
% numbers 0.75 in from the edge (manual 2.2, p. 17), 12 pt text (manual 2.1,
% p. 16).
\ExplSyntaxOn
\bool_new:N \g_rpi_layout_warned_bool
\seq_new:N \l_rpi_layout_seq
\cs_new:Npn \rpi_inches:n #1
  { \fp_eval:n { round(\dim_to_decimal_in_unit:nn {#1} {1in}, 2) } }
% #1 what, #2 its value now, #3 the class's value.
\cs_new_protected:Npn \rpi_layout_compare:nnn #1#2#3
  {
    \dim_compare:nNnT { \dim_abs:n { (#2) - (#3) } } > { 0.1pt }
      {
        \seq_put_right:Nx \l_rpi_layout_seq
          { #1~\rpi_inches:n {#2}~in~instead~of~\rpi_inches:n {#3}~in }
      }
  }
% #1: more checks, which add to \l_rpi_layout_seq.
\cs_new_protected:Npn \rpi_layout_check:n #1
  {
    \bool_if:NF \g_rpi_layout_warned_bool
      {
        \seq_clear:N \l_rpi_layout_seq
        \rpi_layout_compare:nnn {paper~width} {\paperwidth} {8.5in}
        \rpi_layout_compare:nnn {paper~height} {\paperheight} {11in}
        \rpi_layout_compare:nnn {left~margin} {1in + \hoffset + \oddsidemargin} {1in}
        \rpi_layout_compare:nnn {right~margin}
          {\paperwidth - 1in - \hoffset - \oddsidemargin - \textwidth} {1in}
        \rpi_layout_compare:nnn {top~margin}
          {1in + \voffset + \topmargin + \headheight + \headsep} {1in}
        \rpi_layout_compare:nnn {bottom~margin}
          {\paperheight - 1in - \voffset - \topmargin - \headheight - \headsep
           - \textheight} {1in}
        \rpi_layout_compare:nnn {page~number~from~the~top~edge}
          {1in + \voffset + \topmargin + \headheight} {0.75in}
        \rpi_layout_compare:nnn {page~number~from~the~bottom~edge}
          {\paperheight - 1in - \voffset - \topmargin - \headheight - \headsep
           - \textheight - \footskip} {0.75in}
        #1
        \seq_if_empty:NF \l_rpi_layout_seq
          {
            \bool_gset_true:N \g_rpi_layout_warned_bool
            \ClassWarningNoLine{rpi-thesis}{Page~layout~changed:~
              \seq_use:Nn \l_rpi_layout_seq {;~}.~The~class~sets~US~letter~
              paper~and~1~in~margins~(manual~2.2,~p.~16),~page~numbers~
              0.75~in~from~the~edge~(manual~2.2,~p.~17),~and~12~pt~text~
              (manual~2.1,~p.~16).~Remove~the~line~that~changes~this~
              (such~as~\token_to_str:N \geometry,~
              \token_to_str:N \newgeometry,~or~a~font~size)~from~
              preamble.tex~or~your~chapter,~and~recompile}
          }
      }
  }
\tl_new:N \g_rpi_text_size_tl
\AddToHook{begindocument/end}
  {
    \rpi_layout_check:n
      {
        \group_begin: \normalsize \tl_gset:Nx \g_rpi_text_size_tl {\f@size} \group_end:
        \dim_compare:nNnF {\g_rpi_text_size_tl pt} = {12pt}
          { \seq_put_right:Nx \l_rpi_layout_seq
              { text~size~\g_rpi_text_size_tl\c_space_tl pt~instead~of~12~pt } }
      }
  }
% Pages inside lscape's or pdflscape's landscape environment are skipped:
% it swaps the text height for the width while they are made.
\bool_new:N \l_rpi_landscape_bool
\AtBeginEnvironment{landscape}{\bool_set_true:N \l_rpi_landscape_bool}
\AddToHook{shipout/before}
  { \bool_if:NF \l_rpi_landscape_bool { \rpi_layout_check:n {} } }
\ExplSyntaxOff

% ---------------------------------------------------------------------------
% 5. Headings (manual 2.3, pp. 17-18), following RPI's original thesis.cls:
%    large bold centered chapter titles numbered "1. TITLE", and the same
%    style for CONTENTS, the lists, front-matter sections, and REFERENCES.
%    Rules: headings, heading-top, contents-match
% ---------------------------------------------------------------------------
% Remove the original class's empty first line, a glitch noted in OGE's LaTeX tips sheet.
% The 15pt after chapter titles and the section spacing come from RPI's template.
\renewcommand{\@makechapterhead}[1]{%
  \rpi@chapterhead{%
    \ifnum\c@secnumdepth>\m@ne
      \@hangfrom{\rpi@numberbox{\thechapter.\strut\hspace{0.4em}}}%
    \fi}{#1}}
\renewcommand{\@makeschapterhead}[1]{\rpi@chapterhead{}{#1}}
\newcommand{\rpi@chapterhead}[2]{%
  \vspace*{0pt}%
  {\vskip-\baselinestretch\dimexpr18pt\relax
   \centering\normalfont\large\bfseries\interlinepenalty\@M
   #1#2\strut\par\nobreak}%
  \vspace{15pt}}
% Box the number separately to keep the title's original text positions.
\DeclareRobustCommand{\rpi@numberbox}[1]{\sbox\z@{#1}\usebox\z@}
\renewcommand{\@seccntformat}[1]{\rpi@numberbox{\csname the#1\endcsname\quad}}
% Avoid extra line height so sections start at the top margin too.
\renewcommand{\section}{\@startsection{section}{1}{0pt}%
  {-3.5ex plus -1ex minus -.2ex}{.5ex plus .3ex}{\normalfont\large\bfseries}}
\renewcommand{\subsection}{\@startsection{subsection}{2}{0pt}%
  {-3.25ex plus -1ex minus -.2ex}{.3ex plus .2ex}{\normalfont\normalsize\bfseries}}
% Level 4 is italic, so that every heading level looks different (OGE manual).
\renewcommand{\subsubsection}{\@startsection{subsubsection}{3}{0pt}%
  {-3.25ex plus -1ex minus -.2ex}{.2ex plus .1ex}{\normalfont\normalsize\itshape}}
\setcounter{secnumdepth}{3}
% The titlesec package replaces section commands and lowers headings.
% Restore the commands above if a preamble loads it.
\AddToHook{package/titlesec/before}{%
  \let\rpi@section\section
  \let\rpi@subsection\subsection
  \let\rpi@subsubsection\subsubsection}
\AddToHook{package/titlesec/after}{%
  \let\section\rpi@section
  \let\subsection\rpi@subsection
  \let\subsubsection\rpi@subsubsection}
% The tagged chapter template needs the November 2026 heading keys.
\newif\ifrpi@tagged
\IfDocumentMetadataTF{%
  \IfFormatAtLeastTF{2026-11-01}{\ifdefined\ParseLaTeXeHeading\rpi@taggedtrue\fi}{%
    \ClassError{rpi-thesis}{Tags for screen readers need LaTeX from November 2026 or newer.\MessageBreak
      Put the \@percentchar\space back in main.tex, or update LaTeX.\MessageBreak
      On Overleaf, choose the newest TeX Live version in Settings}{}%
    \@@end}}{}
% Tagged chapters bypass \@makechapterhead. Match its layout after the preamble.
\ifrpi@tagged
  \DeclareInstance{headformat}{rpi-chapter}{hang}{separator-b=\hspace{0.4em}}
  \AtBeginDocument{\EditInstance{heading}{chapter}{
    headformat-instance=rpi-chapter,
    after-penalty-vspace=\dimexpr\topskip-\baselinestretch\dimexpr18pt\relax\relax,
    after-vspace=15pt,
    text=\NoValue, punct=.,
    heading-decls=\centering\normalfont\large\bfseries,
    title-decls={}, title-format=#1\strut\par}}
\fi
% Names printed by LaTeX, in capitals as on RPI's sample pages.
\renewcommand{\contentsname}{CONTENTS}
\renewcommand{\listtablename}{LIST OF TABLES}
\renewcommand{\listfigurename}{LIST OF FIGURES}
\newcommand{\referencesname}{REFERENCES}   % used by \thesisreferences
\renewcommand{\bibname}{\referencesname}   % BibTeX and natbib lists too
\renewcommand{\appendixname}{APPENDIX}
\renewcommand{\abstractname}{ABSTRACT}
\newcommand{\appendicesname}{APPENDICES}

% ---------------------------------------------------------------------------
% 6. Contents and lists of tables and figures (manual 1.3-1.5, pp. 4-10)
%    Rules: contents-entries, contents-match, lists
% ---------------------------------------------------------------------------
\setcounter{tocdepth}{3}
% Entries print in plain weight. Bold that a caption or heading adds itself
% (\textbf, \bfseries, \bf) prints plain in the contents and the lists, and
% stays bold in the body; bold math (\mathbf, \boldsymbol, \bm) stays bold.
\newcommand{\rpi@plainweight}{\normalfont\let\bfseries\mdseries\let\textbf\textmd}
\renewcommand{\cftchapfont}{\rpi@plainweight}
\renewcommand{\cftsecfont}{\rpi@plainweight}
\renewcommand{\cftsubsecfont}{\rpi@plainweight}
\renewcommand{\cftsubsubsecfont}{\rpi@plainweight}
\renewcommand{\cftfigfont}{\rpi@plainweight}
\renewcommand{\cfttabfont}{\rpi@plainweight}
\renewcommand{\cftchappagefont}{\normalfont}
\renewcommand{\cftchapleader}{\cftdotfill{\cftdotsep}}
% Entries read exactly like the body headings: "1." and "A.".
\renewcommand{\cftchapaftersnum}{.}
% Space before each entry (10, 6, 4, 3 pt by level; 10 pt in the lists):
% from RPI's template.
\setlength{\cftbeforechapskip}{10pt}
\setlength{\cftbeforesecskip}{6pt}
\setlength{\cftbeforesubsecskip}{4pt}
\setlength{\cftbeforesubsubsecskip}{3pt}
\setlength{\cftbeforefigskip}{10pt}
\setlength{\cftbeforetabskip}{10pt}
% Page-number column wide enough for roman numbers such as xviii (this
% project's choice; RPI's template used 1.55em).
\cftsetpnumwidth{3em}
% Number columns wide enough for 12.10, 12.10.10, and 12.10.10.10, so entry
% text never runs into the number column (this project's widths; RPI's
% template is narrower). The regressions case contents-stress measures the
% gap.
\cftsetindents{fig}{0em}{2.8em}
\cftsetindents{tab}{0em}{2.8em}
\cftsetindents{chap}{0em}{1.6em}
\cftsetindents{sec}{1.5em}{2.8em}
\cftsetindents{subsec}{4.3em}{4em}
\cftsetindents{subsubsec}{8.3em}{5.3em}
\cftsetrmarg{4em}

% ---------------------------------------------------------------------------
% 7. Captions and floats (manual 2.4-2.5, pp. 18-22): bold captions, tables
%    captioned above and figures below, both single-spaced.
%    Rules: captions, landscape, single-spacing
% ---------------------------------------------------------------------------
\captionsetup{format=hang,font={normalfont,bf},labelfont=bf,labelsep=colon,
  justification=raggedright,singlelinecheck=false}
\captionsetup[table]{position=top}
% Point links at the figure or table that LaTeX tagged.
\ifrpi@tagged
  \AddToHook{cmd/caption@prepareanchor/after}{%
    \ifdefempty{\@current@float@struct}{}{%
      \xdef\@currentHref{\@captype.struct.\@current@float@struct}}}
  % Keep the hanging caption style while LaTeX tags the label and text.
  \newcommand{\rpi@taggedcaption}[2]{%
    \caption@make@above
    \UseTaggingSocket{caption/begin}{\@current@float@struct}%
    {\caption@applyfont\caption@labelseparator
     \UseTaggingSocket{caption/label/begin}%
     \@hangfrom{{\captionlabelfont#1}\caption@labelsep}%
     \UseTaggingSocket{caption/label/end}%
     \UseTaggingSocket{para/begin}%
     \strut#2\@finalstrut\strutbox\par}%
    \UseTaggingSocket{caption/end}%
    \caption@make@below}
  % Code listings have no figure or table type. Let caption handle them.
  \AddToHook{begindocument/end}{%
    \def\@makecaption{\@ifundefined{@captype}{\caption@makecaption}{\rpi@taggedcaption}}}
\fi
% \setstretch, not \singlespacing: that also adds an empty line, which would
% stay in the text where the float was typed. \@floatboxreset runs inside the
% box of every float, also with [H], so the paragraph around it keeps its own
% spacing. rotating's floats do not run it; a longtable is part of the text.
\appto\@floatboxreset{\setstretch{1}}
\AtBeginEnvironment{sidewaysfigure}{\setstretch{1}}
\AtBeginEnvironment{sidewaystable}{\setstretch{1}}
\AtBeginEnvironment{longtable}{\par\singlespacing}
% One caption style for all tables and figures: in sentence case every
% caption ends with a period; in title case all may go without (manual 2.4,
% p. 18). At \begin{document} the class reads the lists the previous compile
% wrote (main.lot, main.lof) and, if some captions end with a period and
% others do not, warns once and names the fewer. A caption ending with a
% period before a closing ), ], $, or quotation mark counts as ending with
% one; a \label inside the caption is ignored.
\ExplSyntaxOn
\ior_new:N \g_rpi_caption_ior
\seq_new:N \l_rpi_caption_period_seq
\seq_new:N \l_rpi_caption_bare_seq
\seq_new:N \l_rpi_caption_match_seq
\tl_new:N \l_rpi_caption_text_tl
\tl_new:N \l_rpi_caption_name_tl
% A line of the list (hyperref adds the anchor):
%   \contentsline {figure}{\numberline {2.1}{text}}{page}{anchor}%
\regex_const:Nn \c_rpi_caption_entry_regex
  { \A \s* \\contentsline \s* \{ (figure|table) \} \s* \{ \\numberline \s*
    \{ ([^{}]*) \} (.*) \} \s* \{ [^{}]* \} \s* \{ [^{}]* \} [^{}]* \Z }
\regex_const:Nn \c_rpi_caption_label_regex { \\label \s* \{ [^{}]* \} }
\regex_const:Nn \c_rpi_caption_period_regex { \. [\s\}\)\]\$'"]* \Z }
\cs_new_protected:Npn \rpi_caption_read:n #1
  {
    \ior_open:NnT \g_rpi_caption_ior { \jobname . #1 }
      {
        \ior_str_map_inline:Nn \g_rpi_caption_ior
          {
            \regex_extract_once:NnNT \c_rpi_caption_entry_regex {##1}
              \l_rpi_caption_match_seq
              {
                \tl_set:Nx \l_rpi_caption_name_tl
                  {
                    \str_if_eq:eeTF { \seq_item:Nn \l_rpi_caption_match_seq { 2 } }
                      { figure } { \figurename } { \tablename }
                    \c_space_tl \seq_item:Nn \l_rpi_caption_match_seq { 3 }
                  }
                \tl_set:Nx \l_rpi_caption_text_tl
                  { \seq_item:Nn \l_rpi_caption_match_seq { 4 } }
                \regex_replace_all:NnN \c_rpi_caption_label_regex { }
                  \l_rpi_caption_text_tl
                \regex_match:NVTF \c_rpi_caption_period_regex \l_rpi_caption_text_tl
                  { \seq_put_right:NV \l_rpi_caption_period_seq \l_rpi_caption_name_tl }
                  { \seq_put_right:NV \l_rpi_caption_bare_seq \l_rpi_caption_name_tl }
              }
          }
        \ior_close:N \g_rpi_caption_ior
      }
  }
% #1 how the named captions end, #2 their names.
\cs_new_protected:Npn \rpi_caption_warn:nN #1#2
  {
    \ClassWarningNoLine{rpi-thesis}{Captions~end~in~two~ways:~some~table~
      and~figure~captions~end~with~a~period~and~some~do~not.~#1:~
      \seq_use:Nn #2 {,~}.~Use~one~style~for~all~captions:~in~sentence~
      case,~every~caption~ends~with~a~period~(manual~2.4,~p.~18)}
  }
\AtBeginDocument
  {
    \rpi_caption_read:n { lot }
    \rpi_caption_read:n { lof }
    \bool_lazy_or:nnF
      { \seq_if_empty_p:N \l_rpi_caption_period_seq }
      { \seq_if_empty_p:N \l_rpi_caption_bare_seq }
      {
        \int_compare:nNnTF
          { \seq_count:N \l_rpi_caption_period_seq }
          < { \seq_count:N \l_rpi_caption_bare_seq }
          { \rpi_caption_warn:nN { With~a~period } \l_rpi_caption_period_seq }
          { \rpi_caption_warn:nN { Without~a~period } \l_rpi_caption_bare_seq }
      }
  }
\ExplSyntaxOff
% Let floats fill more of a page, so fewer drift away from their text
% (this project's choice; LaTeX's defaults are lower).
\setcounter{topnumber}{2}
\setcounter{bottomnumber}{2}
\setcounter{totalnumber}{4}
\renewcommand{\topfraction}{.8}
\renewcommand{\bottomfraction}{.8}
\renewcommand{\textfraction}{.2}
\renewcommand{\floatpagefraction}{.8}

% ---------------------------------------------------------------------------
% 8. Page numbers (manual 2.2, pp. 16-17): roman (i, ii, ...) in the front
%    matter, arabic from chapter 1, 0.75 in from the page edge. Body pages:
%    top right. Front matter and the first page of every chapter, the
%    references, and each appendix: bottom center (plain).
%    Rules: front-roman, body-arabic, page-number-position
% ---------------------------------------------------------------------------
\newcommand{\ps@rpibody}{\let\@mkboth\@gobbletwo
  \renewcommand{\@oddhead}{\hfil\normalfont\thepage}%
  \renewcommand{\@evenhead}{\@oddhead}%
  \renewcommand{\@oddfoot}{}\renewcommand{\@evenfoot}{}}

% ---------------------------------------------------------------------------
% 9. Appendices: lettered like chapters ("A. TITLE"), with one APPENDICES
%    line in the contents, written on the first appendix page so it carries
%    that page number (manual 1.3, p. 4).
%    Rules: appendices
% ---------------------------------------------------------------------------
\newif\ifrpi@appendixline
\appto\appendix{\global\rpi@appendixlinetrue}
\pretocmd{\chapter}{\ifrpi@appendixline
    \global\rpi@appendixlinefalse
    \ifrpi@tagged
      % Link APPENDICES to the first tagged appendix before its own entry.
      \AddToHookNext{cmd/chaptermark/before}{%
        \addcontentsline{toc}{chapter}{\appendicesname}}%
    \else
      \clearpage\phantomsection\addcontentsline{toc}{chapter}{\appendicesname}%
    \fi
  \fi}{}
  {\ClassError{rpi-thesis}{Could not set up appendices: \string\chapter\space
    was changed}{A line above \string\documentclass\space in main.tex, or an
    outdated LaTeX installation, changed \string\chapter. Remove lines added
    above \string\documentclass, or update TeX Live. See Help in the
    guide.}}

% ---------------------------------------------------------------------------
% 10. Your thesis settings: \thesissetup{...} and \committeemember in
%     metadata.tex. Every key is in the guide: Title page builder, "All thesis settings".
%     Rules: title-page, degree-wording, graduation-date
% ---------------------------------------------------------------------------
\ExplSyntaxOn
\tl_new:N \g_rpi_title_tl
\tl_new:N \g_rpi_author_tl
\tl_new:N \g_rpi_degree_tl
\tl_new:N \g_rpi_department_tl
\tl_new:N \g_rpi_month_tl
\tl_new:N \g_rpi_year_tl
\tl_new:N \g_rpi_seal_tl
\bool_new:N \g_rpi_copyright_bool
\tl_new:N \g_rpi_tables_tl    % auto, true, or false
\tl_new:N \g_rpi_figures_tl
\seq_new:N \g_rpi_committee_seq
\int_new:N \g_rpi_chairs_int
\tl_new:N \l_rpi_setup_tl
\tl_new:N \g_rpi_roles_tl   % roles other than Chair and Co-Chair, for errors

\keys_define:nn { rpi/thesis }
  {
    title .tl_gset:N = \g_rpi_title_tl,
    author .tl_gset:N = \g_rpi_author_tl,
    degree .choice:,
    degree / masters .code:n =
      { \tl_gset:Nn \g_rpi_degree_tl {Master~of~Science} },
    degree / doctoral .code:n =
      { \tl_gset:Nn \g_rpi_degree_tl {Doctor~of~Philosophy} },
    degree / engineering-doctorate .code:n =
      { \tl_gset:Nn \g_rpi_degree_tl {Doctor~of~Engineering} },
    degree / unknown .code:n =
      { \ClassError{rpi-thesis}{Unknown~degree~choice~
          "\tl_to_str:N \l_keys_value_tl"~in~metadata.tex:~use~masters,~
          doctoral,~or~engineering-doctorate~(lower~case)}
          {Use~masters,~doctoral,~or~engineering-doctorate,~in~lower~case~
           exactly~as~written~here~(the~values~are~case-sensitive).} },
    degree-name .tl_gset:N = \g_rpi_degree_tl,
    department .tl_gset:N = \g_rpi_department_tl,
    graduation-month .choice:,
    graduation-month / May .code:n = { \tl_gset:Nn \g_rpi_month_tl {May} },
    graduation-month / August .code:n = { \tl_gset:Nn \g_rpi_month_tl {August} },
    graduation-month / December .code:n = { \tl_gset:Nn \g_rpi_month_tl {December} },
    graduation-month / unknown .code:n =
      { \ClassError{rpi-thesis}{Unknown~graduation~month~
          "\tl_to_str:N \l_keys_value_tl"~in~metadata.tex:~use~May,~August,~
          or~December~(capital~first~letter)}
          {Use~May,~August,~or~December,~spelled~out~with~a~capital~first~
           letter~(the~values~are~case-sensitive).} },
    graduation-year .tl_gset:N = \g_rpi_year_tl,
    seal-file .tl_gset:N = \g_rpi_seal_tl,
    copyright-page .bool_gset:N = \g_rpi_copyright_bool,
    % auto: the list prints only if the thesis has an entry for it (section 12).
    list-of-tables .choice:,
    list-of-tables / auto .code:n = { \tl_gset:Nn \g_rpi_tables_tl {auto} },
    list-of-tables / true .code:n = { \tl_gset:Nn \g_rpi_tables_tl {true} },
    list-of-tables / false .code:n = { \tl_gset:Nn \g_rpi_tables_tl {false} },
    list-of-tables / unknown .code:n = { \rpi_list_unknown: },
    list-of-figures .choice:,
    list-of-figures / auto .code:n = { \tl_gset:Nn \g_rpi_figures_tl {auto} },
    list-of-figures / true .code:n = { \tl_gset:Nn \g_rpi_figures_tl {true} },
    list-of-figures / false .code:n = { \tl_gset:Nn \g_rpi_figures_tl {false} },
    list-of-figures / unknown .code:n = { \rpi_list_unknown: },
    % The citation style and its settings: section 4.
    citation-style .choice:,
    citation-style / ieee .code:n = { \tl_gset:Nn \g_rpi_cite_tl {ieee} },
    citation-style / numeric .code:n = { \tl_gset:Nn \g_rpi_cite_tl {numeric} },
    citation-style / apa .code:n = { \tl_gset:Nn \g_rpi_cite_tl {apa} },
    citation-style / chicago .code:n = { \tl_gset:Nn \g_rpi_cite_tl {chicago} },
    citation-style / acs .code:n = { \tl_gset:Nn \g_rpi_cite_tl {acs} },
    citation-style / mla .code:n = { \tl_gset:Nn \g_rpi_cite_tl {mla} },
    citation-style / custom .code:n = { \tl_gset:Nn \g_rpi_cite_tl {custom} },
    citation-style / unknown .code:n =
      { \ClassError{rpi-thesis}{Unknown~citation~style~
          "\tl_to_str:N \l_keys_value_tl"~in~metadata.tex:~use~ieee,~numeric,~
          apa,~chicago,~acs,~mla,~or~custom~(lower~case)}
          {Use~one~of~ieee,~numeric,~apa,~chicago,~acs,~mla,~or~custom,~in~
           lower~case.~custom~means~you~load~biblatex~or~natbib~yourself~in~
           preamble.tex.} },
    separate-citation-brackets .bool_gset:N = \g_rpi_cite_brackets_bool,
    unknown .code:n =
      { \ClassError{rpi-thesis}{Unknown~setting~
          "\l_keys_key_str"~in~metadata.tex.~Check~its~spelling~against~
          the~guide:~Title~page~builder,~"All~thesis~settings"}
          {Check~its~spelling~in~the~thesissetup~braces~of~metadata.tex.~
           Every~setting~is~listed~in~the~guide:~Title~page~builder,~
           "All~thesis~settings".} },
  }
\cs_new_protected:Npn \rpi_list_unknown:
  { \ClassError{rpi-thesis}{Unknown~\l_keys_key_str \c_space_tl choice~
      "\tl_to_str:N \l_keys_value_tl"~in~metadata.tex:~use~auto,~true,~
      or~false~(lower~case)}
      {Use~auto~(the~list~prints~only~if~the~thesis~has~an~entry~for~it),~
       true,~or~false,~in~lower~case.} }
% Defaults
\keys_set:nn { rpi/thesis }
  { seal-file=assets/rpi-seal.jpg,
    copyright-page=false, list-of-tables=auto, list-of-figures=auto,
    separate-citation-brackets=true }

% Blank lines may group the settings, and a comma after the last one is fine.
\NewDocumentCommand \thesissetup { +m }
  {
    \tl_set:Nn \l_rpi_setup_tl {#1}
    \tl_replace_all:Nnn \l_rpi_setup_tl { \par } { }
    \keys_set:nV { rpi/thesis } \l_rpi_setup_tl
    \rpi_cite_load:
  }
% \committeemember[Chair]{Name}, [Co-Chair], or no role for other members.
\NewDocumentCommand \committeemember { O{} m }
  {
    \tl_if_blank:nT {#2}
      { \ClassError{rpi-thesis}{Blank~committee~member~name~in~metadata.tex}
          {Put~the~member's~name~inside~the~braces~of~each~committeemember~line.} }
    \seq_gput_right:Nn \g_rpi_committee_seq
      { #2 \tl_if_blank:nF {#1} {,~#1} \par }
    \str_case:nnF {#1}
      {
        {Chair} { \int_gincr:N \g_rpi_chairs_int }
        {Co-Chair} { \int_gincr:N \g_rpi_chairs_int }
        {} { }
      }
      { \tl_gput_right:Nx \g_rpi_roles_tl { ~[\tl_to_str:n {#1}] } }
  }

% Errors name the setting and the fix, before anything is printed.
\cs_new_protected:Npn \rpi_require:Nn #1#2
  {
    \tl_if_blank:VT #1
      { \ClassError{rpi-thesis}{Missing~#2~in~metadata.tex}
          {Fill~in~#2~inside~the~thesissetup~braces~and~recompile.} }
  }
\cs_new_protected:Npn \rpi_validate:
  {
    \rpi_require:Nn \g_rpi_title_tl {title}
    \rpi_require:Nn \g_rpi_author_tl {author}
    \rpi_require:Nn \g_rpi_degree_tl {degree}
    \rpi_require:Nn \g_rpi_department_tl {department}
    \rpi_require:Nn \g_rpi_month_tl {graduation-month}
    \rpi_require:Nn \g_rpi_year_tl {graduation-year}
    \exp_args:NnV \regex_match:nnF {\A[0-9]{4}\Z} \g_rpi_year_tl
      { \ClassError{rpi-thesis}{Graduation~year~must~have~four~digits}
          {Use~a~year~such~as~2027~in~metadata.tex.} }
    \seq_if_empty:NT \g_rpi_committee_seq
      { \ClassError{rpi-thesis}{No~committee~members~in~metadata.tex}
          {Add~committeemember~commands,~including~the~chair.} }
    \int_compare:nNnT {\g_rpi_chairs_int} = {0}
      {
        \ClassError{rpi-thesis}{Committee~chair~is~missing
            \tl_if_empty:NF \g_rpi_roles_tl
              {:~roles~given~in~metadata.tex~were\g_rpi_roles_tl,~but~
               the~role~must~be~written~[Chair]~or~[Co-Chair]}}
          {Use~committeemember[Chair]~or~committeemember[Co-Chair],~
           spelled~exactly~so~(the~roles~are~case-sensitive).}
      }
  }

% ---------------------------------------------------------------------------
% 11. Title page and seal (manual 1.1, pp. 1-2)
%     Rules: title-page
% ---------------------------------------------------------------------------
% The seal belongs to RPI and is not part of this starter: each student
% downloads it (assets/README.md). If seal-file is missing, the first of
% the names below that exists is used instead (Overleaf and Linux tell
% .JPG from .jpg); failing that, a framed box the size of RPI's current seal
% (605 x 608 pixels) holds its place, so adding the seal later does not move
% anything else on the title page.
\seq_const_from_clist:Nn \c_rpi_seal_names_seq
  { assets/rpi-seal.png, assets/rpi-seal.jpeg, assets/rpi-seal.JPG,
    assets/rpi-seal.JPEG, assets/rpi-seal.PNG }
% Names Windows makes when it hides the extension, and the name to use.
\prop_const_from_keyval:Nn \c_rpi_seal_doubled_prop
  {
    assets/rpi-seal.jpg.jpg = rpi-seal.jpg, assets/rpi-seal.jpg.png = rpi-seal.png,
    assets/rpi-seal.jpg.jpeg = rpi-seal.jpeg, assets/rpi-seal.png.png = rpi-seal.png,
    assets/rpi-seal.png.jpg = rpi-seal.jpg,
  }
\tl_new:N \l_rpi_seal_found_tl
\tl_new:N \l_rpi_seal_hint_tl
\dim_new:N \l_rpi_seal_dim
\cs_new_protected:Npn \rpi_seal_image:n #1
  {
    \includegraphics[width=0.25\linewidth,keepaspectratio,
      alt={Seal~of~Rensselaer~Polytechnic~Institute}]{#1}\par
  }
\cs_new_protected:Npn \rpi_seal_placeholder:
  {
    \tl_clear:N \l_rpi_seal_hint_tl
    \prop_map_inline:Nn \c_rpi_seal_doubled_prop
      {
        \file_if_exist:nT {##1}
          {
            \tl_set:Nn \l_rpi_seal_hint_tl
              { ~Found~##1:~rename~it~to~##2~(Windows~can~hide~the~extension). }
            \prop_map_break:
          }
      }
    \ClassWarning{rpi-thesis}{RPI~seal~not~found.~Download~it~from~RPI's~
      Thesis~Preparation~page~and~save~it~as~\tl_to_str:N \g_rpi_seal_tl\space
      (see~assets/README.md).\tl_to_str:N \l_rpi_seal_hint_tl}
    % latexmk reads these standard log lines and recompiles once any of the
    % files appears: the seal-file setting or a name used in its place.
    \iow_log:x { No~file~\tl_to_str:N \g_rpi_seal_tl . }
    \seq_map_inline:Nn \c_rpi_seal_names_seq
      { \tl_if_eq:NnF \g_rpi_seal_tl {##1} { \iow_log:n { No~file~##1. } } }
    \dim_set:Nn \l_rpi_seal_dim { 0.25\linewidth }
    \group_begin:
      \setlength{\fboxsep}{0pt}
      \fbox
        {
          \parbox[c][\dim_eval:n { \l_rpi_seal_dim * 608 / 605 - 2\fboxrule }][c]
            { \dim_eval:n { \l_rpi_seal_dim - 2\fboxrule } }
            {
              \centering\small
              RPI~seal:\par add\par
              % As plain characters: a path may contain _ or other
              % characters that TeX would otherwise read as commands.
              \mbox{\tl_to_str:N \g_rpi_seal_tl}\par
            }
        }
    \group_end:
    \par
  }
\cs_new_protected:Npn \rpi_seal:
  {
    \exp_args:NV \file_if_exist:nTF \g_rpi_seal_tl
      { \exp_args:NV \rpi_seal_image:n \g_rpi_seal_tl }
      {
        \tl_clear:N \l_rpi_seal_found_tl
        \seq_map_inline:Nn \c_rpi_seal_names_seq
          {
            \file_if_exist:nT {##1}
              { \tl_set:Nn \l_rpi_seal_found_tl {##1} \seq_map_break: }
          }
        \tl_if_empty:NTF \l_rpi_seal_found_tl
          { \rpi_seal_placeholder: }
          {
            % Log the missing seal-file too, so adding it later recompiles.
            \iow_log:x { No~file~\tl_to_str:N \g_rpi_seal_tl . }
            \exp_args:NV \rpi_seal_image:n \l_rpi_seal_found_tl
          }
      }
  }
\RenewDocumentCommand \maketitle { }
  {
    \rpi_validate:
    % Do not use report's titlepage environment: it resets page counters.
    \pagenumbering{roman}
    \thispagestyle{empty}
    % The gaps (20, 20, 10, 40, 20, 12 pt) and the 0.25 linewidth seal are
    % from RPI's template's title page.
    \begin{singlespace}
    \begin{center}
      {\large\bfseries\MakeUppercase{\tl_use:N\g_rpi_title_tl}\par}
      \vspace{20pt}
      {\large\bfseries\tl_use:N\g_rpi_author_tl\par}
      \vspace{20pt}
      Submitted~in~Partial~Fulfillment~of~the~Requirements\par
      for~the~Degree~of\par
      \vspace{10pt}
      {\itshape\MakeUppercase{\tl_use:N\g_rpi_degree_tl}\par}
      \vspace{40pt}
      Approved~by:\par
      \seq_map_inline:Nn \g_rpi_committee_seq {##1}
      \vfill
      \rpi_seal:
      \vspace{20pt}
      {\itshape\tl_use:N\g_rpi_department_tl\par}
      Rensselaer~Polytechnic~Institute\par
      Troy,~New~York\par
      \vspace{12pt}
      [\tl_use:N\g_rpi_month_tl\space\tl_use:N\g_rpi_year_tl]\par
    \end{center}
    \end{singlespace}
    \clearpage
  }

% ---------------------------------------------------------------------------
% 12. Commands for main.tex, in the order they appear there
%     Rules: copyright-page, front-matter-order, lists, single-spacing,
%     attribution, appendices
% ---------------------------------------------------------------------------
% \thesisfrontmatter: copyright page (if set; manual 1.2, p. 3), contents,
% and the lists.
% One even gap between list entries: ignore the extra gap report.cls adds at
% each new chapter, as RPI's original class did.
\cs_new_protected:Npn \rpi_even_list: { \cs_set_eq:NN \addvspace \use_none:n }
% The lists of tables and figures are required only when there are tables or
% figures (manual 1.4-1.5, pp. 7-10). With list-of-tables = auto, the list
% prints when the previous compile wrote an entry to main.lot (main.lof for
% figures), including entries from appendices and from chapters left out by
% \includeonly, or when there is no such file yet (the first compile). The
% file is rewritten on every compile, even when the list is left out, so a
% first table makes its list appear on the next compile. When a list appears
% or disappears, the contents in main.aux change, so latexmk and Overleaf
% compile again until the page numbers settle.
\ior_new:N \g_rpi_list_ior
\bool_new:N \l_rpi_list_bool
\str_const:Nx \c_rpi_contentsline_str { \c_backslash_str contentsline }
\cs_new_protected:Npn \rpi_list_entries:n #1
  {
    \bool_set_true:N \l_rpi_list_bool
    \ior_open:NnT \g_rpi_list_ior { \jobname . #1 }
      {
        \bool_set_false:N \l_rpi_list_bool
        \ior_str_map_inline:Nn \g_rpi_list_ior
          {
            \exp_args:NnV \str_if_in:nnT {##1} \c_rpi_contentsline_str
              { \bool_set_true:N \l_rpi_list_bool \ior_map_break: }
          }
        \ior_close:N \g_rpi_list_ior
      }
  }
% #1 file extension, #2 setting, #3 list command, #4 list name.
\cs_new_protected:Npn \rpi_list:nNNN #1#2#3#4
  {
    \str_case:VnF #2
      {
        {true} { \bool_set_true:N \l_rpi_list_bool }
        {false} { \bool_set_false:N \l_rpi_list_bool }
      }
      { \rpi_list_entries:n {#1} }
    \bool_if:NTF \l_rpi_list_bool
      {
        % Wait for the list heading so the contents link points to its tag.
        \legacy_if:nTF {rpi@tagged}
          { \AddToHookNext{cmd/@starttoc/before}{\addcontentsline{toc}{chapter}{#4}} }
          { \phantomsection\addcontentsline{toc}{chapter}{#4} }
        \begin{singlespace}\rpi_even_list: #3 \end{singlespace}\clearpage
      }
      {
        % Open the file as \@starttoc (latex.ltx) does, without printing it.
        \legacy_if:nT { @filesw }
          {
            \exp_args:Nc \newwrite { tf@ #1 }
            \immediate \openout \cs:w tf@ #1 \cs_end: \jobname . #1 \scan_stop:
          }
      }
  }
\NewDocumentCommand \thesisfrontmatter { }
  {
    \bool_if:NT \g_rpi_copyright_bool
      {
        % Wording from the OGE manual's example; placed at the foot of the
        % page as in RPI's original class.
        \null\vfill
        \begin{center}
          \textcopyright\space\tl_use:N\g_rpi_year_tl\par
          By\par\tl_use:N\g_rpi_author_tl\par All~rights~reserved\par
          \vspace{12pt}
        \end{center}
        \clearpage
      }
    \begin{singlespace}\tableofcontents\end{singlespace}\clearpage
    \rpi_list:nNNN {lot} \g_rpi_tables_tl \listoftables \listtablename
    \rpi_list:nNNN {lof} \g_rpi_figures_tl \listoffigures \listfigurename
  }
% \thesismainmatter: arabic page numbers, top right, from chapter 1.
\NewDocumentCommand \thesismainmatter { }
  { \clearpage\pagenumbering{arabic}\pagestyle{rpibody} }
\ExplSyntaxOff

% \frontchapter{ABSTRACT}: an unnumbered front-matter section, listed in the
% contents. Use the tagged heading's own target when available.
\NewDocumentCommand{\frontchapter}{m}{%
  \ifrpi@tagged
    \chapter*{#1}\addcontentsline{toc}{chapter}{#1}%
  \else
    % Put the target first so bookmarks open with the heading in view.
    \clearpage\phantomsection\addcontentsline{toc}{chapter}{#1}\chapter*{#1}%
  \fi}

% \chapterattribution{...} (manual 2.8, pp. 27-29): a single-spaced note at
% the foot of the current page, like a footnote but with no number or mark.
% Put it directly after \chapter so it lands on the chapter's first page.
% Repeat for several. The code is LaTeX's own \@footnotetext (latex.ltx)
% without the mark, with \baselinestretch reset to 1 as setspace does for
% footnotes.
\NewDocumentCommand{\chapterattribution}{+m}{%
  \insert\footins{%
    \def\baselinestretch{1}\reset@font\footnotesize
    \interlinepenalty\interfootnotelinepenalty
    \splittopskip\footnotesep \splitmaxdepth\dp\strutbox
    \floatingpenalty\@MM \hsize\columnwidth \@parboxrestore
    \color@begingroup\noindent\rule{\z@}{\footnotesep}\ignorespaces
      #1\@finalstrut\strutbox\par\color@endgroup}}

% \thesisreferences: the reference list, single-spaced, titled REFERENCES
% (to change it: \renewcommand{\referencesname}{...} in preamble.tex),
% and listed in the contents. With biblatex (citation-style in metadata.tex,
% or a biblatex line in preamble.tex) it prints the files named by
% \addbibresource. With BibTeX, name the .bib
% files: \thesisreferences[references] is \bibliography{references}, laid
% out by the thebibliography settings in section 4.
\NewDocumentCommand{\thesisreferences}{o}{%
  \@ifundefined{printbibliography}
    {\IfNoValueTF{#1}
      {\ClassError{rpi-thesis}{\string\thesisreferences\space needs biblatex,
        or your .bib file name for BibTeX}
        {Set citation-style in metadata.tex (or load biblatex in preamble.tex).
          With BibTeX, write \string\thesisreferences[references] for
          references.bib.}}
      {\bibliography{#1}}}
    {\IfValueT{#1}{\ClassWarning{rpi-thesis}{\string\thesisreferences[#1]:
        biblatex ignores the file name and reads the files named by
        \string\addbibresource}}%
     \begin{singlespace}\printbibliography[heading=bibintoc,title={\referencesname}]\end{singlespace}}}

% ---------------------------------------------------------------------------
% 13. Links and PDF properties. Links stay black in print and on screen
%     (manual 2.1, p. 16). hyperref loads last among the class's packages.
%     Rules: black-text
% ---------------------------------------------------------------------------
\RequirePackage[hidelinks,unicode]{hyperref}
% Title, author, and language for screen readers and library catalogs, and
% the class version (shown as "Creator"). Math in a title needs
% \texorpdfstring (see "Math in the title" in the guide's Title page builder page).
\ExplSyntaxOn
\AtBeginDocument
  {
    \hypersetup
      {
        pdftitle = \tl_use:N \g_rpi_title_tl ,
        pdfauthor = \tl_use:N \g_rpi_author_tl ,
        pdflang = en-US ,
        pdfdisplaydoctitle = true ,
        pdfcreator = LaTeX~with~rpi-thesis~\use:c { ver@rpi-thesis.cls }
      }
  }
\ExplSyntaxOff
\endinput
