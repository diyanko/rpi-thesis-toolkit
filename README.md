# RPI Thesis Toolkit

A free, unofficial, community-made LaTeX starter and plain-language guide for
Rensselaer Polytechnic Institute (RPI) graduate theses and dissertations,
written for people who have never used LaTeX.

You write your chapters; one shared formatting file (`rpi-thesis.cls`) takes
care of margins, page numbers, headings, contents, and references. Work on
your own computer, on Overleaf, or both. No programming, Git, or paid software
needed.

**[Open the website](https://diyanko.github.io/rpi-thesis-toolkit/)** for the
guide and the browser tools (or read the guide [in this repository](docs/get-started.md)).

> [!IMPORTANT]
> The official requirements are on OGE's
> [thesis and dissertation submission page](https://graduate.rpi.edu/academic-progress/submit-your-thesis-dissertation),
> and RPI's official LaTeX template and the RPI seal are on RPI ITS's
> [Thesis Preparation page](https://services.rpi.edu/TDClient/277/Portal/KB/Article/20354/Thesis-Preparation).
> This toolkit works alongside them; always check your document against
> OGE's current requirements.

## Download

**[Download the starter (ZIP)](https://github.com/diyanko/rpi-thesis-toolkit/releases/download/v0.13.0/rpi-thesis-starter-v0.13.0.zip)**: the thesis files, the guide for
offline reading, and the cheat sheet (no account needed). Prefer Overleaf?
**[Open the starter in Overleaf](https://www.overleaf.com/docs?snip_uri=https%3A%2F%2Fgithub.com%2Fdiyanko%2Frpi-thesis-toolkit%2Freleases%2Fdownload%2Fv0.13.0%2Frpi-thesis-overleaf-v0.13.0.zip)**. The
[get-started guide](docs/get-started.md) covers both your computer and Overleaf.

## Where to start

- **New to all this?** [Get started](docs/get-started.md): set up, compile
  your first PDF, and put your name on the title page.
- **Already have a draft** in Word, Google Docs, Markdown, or RPI's own
  template? [Bring your draft](docs/bring-your-draft.md).
- **Nearly done?** [Before you submit](docs/before-you-submit.md) walks
  through the checks, and [the tools](docs/tools.md) check your PDF and
  references in your browser (nothing is uploaded).
- **Stuck?** [Quick answers](docs/help.md) and
  [Fixing problems](docs/troubleshooting.md).
- **Advisor or OGE reviewer?** The [reviewer checklist](docs/reviewer-checklist.md).

Writing an undergraduate thesis, a course paper, or slides? The writing and
citation help works for you too; the title page and layout follow RPI's
graduate rules.

## Feedback and help

Questions, bugs, tips, and ideas are all welcome, whichever way suits you:
the [help and feedback form](docs/troubleshooting.md#ask-for-help) (no
account needed), a GitHub issue, or a pull request, including one built with
an AI assistant. [CONTRIBUTING.md](CONTRIBUTING.md#ways-to-help)
walks through each.

## Privacy

The website uses [Cloudflare Web Analytics](https://developers.cloudflare.com/web-analytics/about/)
for aggregate page views, visits, referrers, and page performance. Cloudflare
describes its [privacy protections](https://www.cloudflare.com/web-analytics/):
no cookies, local storage, or fingerprinting to track visitors. The site adds no Google Analytics, advertising tags, or visitor IDs.
Search Console measures the site's appearance in Google Search; its ownership
verification tag adds no visitor-tracking script.

An optional counter records the first download or Open in Overleaf click in
one browser tab session. It sends only a fixed download type and the toolkit
version of that file (such as 0.12.11) to Cloudflare; the database stores a
daily total for each type and version. A temporary yes/no flag in
your tab prevents repeated clicks from being counted again. No visitor ID,
IP address, referrer, page address, or raw click record is stored by the counter.
Cloudflare still handles network requests under its
[privacy policy](https://www.cloudflare.com/privacypolicy/).
Ticks in the guide's checklists, and your light or dark choice, are kept in
your own browser's storage and never sent anywhere; each checklist has a
Clear link.

These counts estimate download sessions, not people, successful installations,
or actual thesis use. Direct GitHub downloads and automated file checks do
not use this counter. Browser automation and local previews are excluded;
some bots and repeat visits can still affect totals.

<div data-measurement-controls hidden>
<p data-measurement-status role="status"></p>
<p class="tool-actions"><button class="paper-button" type="button" data-measurement-choice="off">Exclude this browser</button> <button class="paper-button" type="button" data-measurement-choice="on">Allow aggregate measurement</button></p>
</div>

The browser choice applies to both page analytics and download counts. It
stays on this device; repeat it in each browser or after clearing browser data.
Reload other open tabs to apply a changed choice to their page analytics.
Global Privacy Control and Do Not Track also turn measurement off. With
JavaScript disabled, neither measurement script runs. Downloads always work
without measurement.

Guide search and the browser tools process your text and files on your device;
they do not send that content to analytics or upload it. The offline guide in
the ZIP includes no analytics. Your appearance preference is saved in your
browser so it works on your next visit.

GitHub hosts the site and release downloads under its
[privacy statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement).
GitHub provides aggregate release download counts; these count requests,
including automated checks and repeat downloads, rather than individual people.
Following a link to another service uses that service's privacy practices.
For a privacy question, use [the help and feedback form](docs/troubleshooting.md#ask-for-help).

## Credit and license

Written for this project by the people on the [credits page](CREDITS.md),
which also names the sources and tools it builds on. Want to help? See
[CONTRIBUTING.md](CONTRIBUTING.md) and the [code of conduct](CODE_OF_CONDUCT.md).
The class, scripts, guides, diagrams, and website were written for this
project and use [the MIT license](LICENSE.md). RPI's requirements, manual, original template,
seal, and name are RPI's, and tools such as LaTeX, Biber, Pandoc, and Zotero
belong to their own projects: see
[what's ours and what isn't](CREDITS.md#whats-ours-and-what-isnt). To cite
the toolkit itself, use `CITATION.cff` or its DOI,
[10.5281/zenodo.25580030](https://doi.org/10.5281/zenodo.25580030), which
covers all versions.
