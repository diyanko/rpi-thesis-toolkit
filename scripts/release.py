#!/usr/bin/env python3
"""Publish the GitHub release from a push to main (.github/workflows/build.yml).
Stdlib only.

    python3 scripts/release.py notes
        Print the release notes for the version in scripts/build_site.py.

    python3 scripts/release.py publish
        No tag v<version> yet: create it at GITHUB_SHA with a release titled
        "v<version> (beta)" (before 1.0), marked Latest,
        holding dist/'s two ZIPs (built and tested earlier in the same run),
        rpi-thesis.cls, and the starter again as rpi-thesis-starter.zip. Tag at this commit (a re-run): upload only the
        missing files; files already there must match by sha256. Tag at another
        commit: this version is already released, so nothing is done. Needs gh
        and GH_TOKEN (contents: write).

Repository and website addresses come from site/site.json. A new version comes
from scripts/bump.py X.Y.Z in the pull request that changes the starter files.
"""

import argparse
import hashlib
import http.client
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

from build_site import RELEASE_VERSION
from common import ROOT, class_version, site_config


class ReleaseError(Exception):
    """A conflict that a person must look at; the job fails."""


class NetworkError(Exception):
    """A network or service failure that persisted after retries; the job fails."""


class Config:
    def __init__(self, repository_url, site_url):
        self.repo = (repository_url or "").rstrip("/")
        match = re.fullmatch(r"https://github\.com/([\w.-]+)/([\w.-]+)", self.repo)
        if not match:
            raise ReleaseError("site/site.json: set repository_url to https://github.com/OWNER/REPO "
                               f"(found {repository_url!r})")
        self.slug = f"{match[1]}/{match[2]}"
        self.api = f"https://api.github.com/repos/{self.slug}"
        self.site = (site_url or "").rstrip("/") + "/"

    @classmethod
    def load(cls, root=ROOT):
        data = site_config(root)
        return cls(data.get("repository_url"), data.get("site_url"))


# The starter again under a name that never changes, so
# .../releases/latest/download/rpi-thesis-starter.zip is always the newest
# (the AI setup prompt, docs/prompts/set-up.txt, downloads it).
LATEST_STARTER = "rpi-thesis-starter.zip"


def asset_names(tag):
    return [f"rpi-thesis-starter-{tag}.zip", f"rpi-thesis-overleaf-{tag}.zip", "rpi-thesis.cls", LATEST_STARTER]


def asset_path(name, tag, root=ROOT):
    """Where the build left a release file; the stable-name starter is the versioned one."""
    if name == "rpi-thesis.cls":
        return root / name
    return root / "dist" / (f"rpi-thesis-starter-{tag}.zip" if name == LATEST_STARTER else name)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def parse_version(text):
    """'v0.10.2' or '0.10.2' -> (0, 10, 2); anything else -> None."""
    match = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", text or "")
    return tuple(int(part) for part in match.groups()) if match else None


class Net:
    """GitHub API GET with retries. 404 gives None; 408, 429, 5xx, timeouts and
    connection errors are retried, then raise NetworkError."""

    RETRY = {408, 429, 500, 502, 503, 504}

    def __init__(self, token=None, tries=4, delay=5.0, sleep=time.sleep, opener=urllib.request.urlopen):
        self.token, self.tries, self.delay, self.sleep, self.opener = token, tries, delay, sleep, opener

    def json(self, url):
        headers = {"User-Agent": "rpi-thesis-release", "Accept": "application/vnd.github+json",
                   "X-GitHub-Api-Version": "2022-11-28"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        problem = "no attempt"
        for attempt in range(self.tries):
            if attempt:
                self.sleep(self.delay * 2 ** (attempt - 1))
            try:
                with self.opener(urllib.request.Request(url, headers=headers), timeout=30) as response:
                    return json.loads(response.read())
            except urllib.error.HTTPError as error:
                if error.code == 404:
                    return None
                if error.code not in self.RETRY:
                    raise NetworkError(f"{url}: HTTP {error.code}") from None
                problem = f"HTTP {error.code}"
            except (urllib.error.URLError, http.client.HTTPException, OSError) as error:
                problem = f"{type(error).__name__}: {error}"
        raise NetworkError(f"{url}: {problem} (after {self.tries} tries)")


def releases(net, cfg):
    """Every release the token can see (drafts too, with write access)."""
    found, page = [], 1
    while True:
        items = net.json(f"{cfg.api}/releases?per_page=100&page={page}")
        if items is None:
            raise NetworkError(f"{cfg.api}/releases: not found (check repository_url in site/site.json)")
        found += items
        if len(items) < 100:
            return found
        page += 1


def find_release(net, cfg, tag):
    """The release (draft or not) for tag, or None. Two releases for one tag is a conflict."""
    matches = [r for r in releases(net, cfg) if r.get("tag_name") == tag]
    if len(matches) > 1:
        raise ReleaseError(f"{len(matches)} releases use tag {tag}; delete the extra drafts by hand")
    return matches[0] if matches else None


def tag_commit(net, cfg, tag):
    """The commit a tag points at (following annotated tags), or None if no such tag."""
    ref = net.json(f"{cfg.api}/git/ref/tags/{tag}")
    if ref is None:
        return None
    target = ref["object"]
    for _ in range(5):
        if target["type"] == "commit":
            return target["sha"]
        found = net.json(f"{cfg.api}/git/tags/{target['sha']}") if target["type"] == "tag" else None
        if found is None:
            raise ReleaseError(f"tag {tag} does not lead to a commit")
        target = found["object"]
    raise ReleaseError(f"tag {tag}: too many nested tag objects")


def remote_digest(asset):
    """sha256 GitHub records for a release asset (every upload since mid-2025 has one)."""
    digest = asset.get("digest") or ""
    if not digest.startswith("sha256:"):
        raise ReleaseError(f"release asset {asset['name']} has no sha256 digest on GitHub; "
                           "compare it by hand, or release a new version")
    return digest[len("sha256:"):]


def publish(net, cfg, gh, *, tag, sha, files, notes_text, log=print, sleep=time.sleep):
    """Create the release for tag at sha, resume one, or do nothing when tag is
    already released from another commit. files: {name: bytes} built in this run;
    gh(args) runs a gh command. Returns True when the release is from sha."""
    commit = tag_commit(net, cfg, tag)
    if commit is not None and commit != sha:
        log(f"{tag} is already released from {commit[:12]}; nothing to publish")
        return False
    found = releases(net, cfg)
    newer = sorted(r["tag_name"] for r in found if not r.get("draft")
                   and (parse_version(r.get("tag_name")) or ()) > parse_version(tag))
    if newer:
        raise ReleaseError(f"{', '.join(newer)} is newer than {tag}; run scripts/bump.py with a higher version")
    wanted = {name: sha256(data) for name, data in files.items()}
    release = find_release(net, cfg, tag)
    with tempfile.TemporaryDirectory() as folder:
        paths = {}
        for name, data in files.items():
            paths[name] = Path(folder) / name
            paths[name].write_bytes(data)
        notes = Path(folder) / "notes.md"
        notes.write_text(notes_text, encoding="utf-8")
        if release is None:
            log(f"Creating tag and release {tag} at {sha[:12]} with {', '.join(files)}")
            gh(["release", "create", tag, "--repo", cfg.slug, "--target", sha, "--latest",
                "--title", release_title(tag), "--notes-file", str(notes), *[str(p) for p in paths.values()]])
            # GitHub's API can take a few seconds to list a release it just made.
            for wait in (0, 2, 4, 8, 16):
                sleep(wait)
                release = find_release(net, cfg, tag)
                if release is not None:
                    break
            else:
                raise ReleaseError(f"gh release create finished but release {tag} is not visible")
        else:
            log(f"Release {tag} exists (draft: {bool(release.get('draft'))}); checking its files")
        present = set()
        for asset in release.get("assets", []):
            name = asset["name"]
            if name not in wanted:
                log(f"::warning::release {tag} has an extra file {name}; left alone")
                continue
            if asset.get("state", "uploaded") != "uploaded":
                log(f"Removing incomplete upload of {name}")
                gh(["api", "-X", "DELETE", f"repos/{cfg.slug}/releases/assets/{asset['id']}"])
                continue
            if remote_digest(asset) != wanted[name]:
                raise ReleaseError(f"release {tag} already has a different {name}; a release never "
                                   "changes its files. Release a new version instead.")
            present.add(name)
        missing = [name for name in files if name not in present]
        if missing:
            log(f"Uploading {', '.join(missing)}")
            gh(["release", "upload", tag, "--repo", cfg.slug, *[str(paths[n]) for n in missing]])
        if release.get("draft"):
            log(f"Publishing draft {tag}")
            gh(["release", "edit", tag, "--repo", cfg.slug, "--draft=false", "--latest"])
    final = find_release(net, cfg, tag)
    if final is None or final.get("draft"):
        raise ReleaseError(f"release {tag} is still not published")
    if tag_commit(net, cfg, tag) != sha:
        raise ReleaseError(f"tag {tag} does not point at {sha[:12]} after publishing")
    uploaded = {a["name"]: a for a in final.get("assets", []) if a.get("state", "uploaded") == "uploaded"}
    for name, digest in wanted.items():
        if name not in uploaded or remote_digest(uploaded[name]) != digest:
            raise ReleaseError(f"release {tag}: {name} on GitHub is missing or differs from the built file")
    log(f"OK: release {tag} at {sha[:12]} has {', '.join(wanted)} with matching sha256")
    return True


def release_title(tag):
    """'v0.12.11 (beta)' before 1.0, plain 'v1.0.0' after: the name students see on GitHub.
    Releases are never marked pre-release; the newest is GitHub's Latest."""
    return tag + " (beta)" if tag.startswith("v0.") else tag


def notes_text(cfg, version=RELEASE_VERSION, root=ROOT):
    tag = "v" + version
    starter, overleaf, *_ = asset_names(tag)
    text = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    match = re.search(rf"^### {re.escape(version)},.*?\n(.*?)(?=^##|\Z)", text, re.S | re.M)
    if not match:
        raise ReleaseError(f"CHANGELOG.md has no entry for {version}; run scripts/bump.py first.")
    header = (
        "A beta version of the RPI Thesis Toolkit, an unofficial, community-made LaTeX "
        "starter and guide for RPI master's theses and doctoral dissertations.\n\n"
        f"**Guide:** {cfg.site}\n\n"
        f"**Downloads:** `{starter}` (thesis files, offline guide, cheat sheet), `{overleaf}` "
        "(thesis files only, for Overleaf), and `rpi-thesis.cls` (the class alone, to update "
        f"an existing thesis). `{LATEST_STARTER}` is the same starter under a name that stays "
        f"the same, so {cfg.repo}/releases/latest/download/{LATEST_STARTER} is always the newest. "
        "The RPI seal is a separate download from RPI.\n\n")
    return header + match[1].strip()


def run_gh(args):
    subprocess.run(["gh", *args], check=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("command", choices=["notes", "publish"])
    args = parser.parse_args(argv)
    tag = "v" + RELEASE_VERSION
    try:
        cfg = Config.load()
        if args.command == "notes":
            print(notes_text(cfg))
            return
        if class_version(ROOT)[0] != RELEASE_VERSION:
            raise ReleaseError(f"rpi-thesis.cls and RELEASE_VERSION ({RELEASE_VERSION}) in "
                               "scripts/build_site.py disagree; run scripts/bump.py")
        sha = os.environ.get("GITHUB_SHA")
        if not sha:
            raise ReleaseError("GITHUB_SHA is not set (this command runs in GitHub Actions)")
        files = {}
        for name in asset_names(tag):
            path = asset_path(name, tag)
            if not path.is_file():
                raise ReleaseError(f"{path.relative_to(ROOT)} is missing; the build job makes it")
            files[name] = path.read_bytes()
        net = Net(token=os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN"))
        publish(net, cfg, run_gh, tag=tag, sha=sha, files=files, notes_text=notes_text(cfg))
    except (ReleaseError, NetworkError, subprocess.CalledProcessError) as error:
        sys.exit(f"::error::{error}")


if __name__ == "__main__":
    main()
