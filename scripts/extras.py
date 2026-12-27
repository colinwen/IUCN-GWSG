"""Papers added by hand in data/extra_papers.csv, for work without a DOI.

They are joined in when the site is built, so they never appear in the members'
email. A row is skipped if the search has already found the same paper.
"""
import re
from common import *
import tags, topics, update

FILE = ROOT / "data/extra_papers.csv"
FIELDS = ["title", "authors", "year", "journal", "volume", "issue", "pages", "link", "fish", "members", "notes"]


def load(pubs):
    if not FILE.exists():
        return []
    members, out = update.load_members(), []
    known = {fold(plain(p["title"])) for p in pubs}
    dois = {p["doi"] for p in pubs}
    for n, r in enumerate(read_csv(FILE), start=2):
        title = r.get("title", "")
        if not title:
            continue
        year = re.search(r"\b(1[89]|20)\d\d\b", r.get("year", ""))
        authors = [a.strip() for a in r.get("authors", "").split(";") if a.strip()]
        if not year or not authors:
            print(f"::warning::extra_papers.csv row {n} skipped: it needs authors and a year")
            continue
        link = r.get("link", "")
        doi = clean_doi(link) if re.match(r"(https?://(dx\.)?doi\.org/|doi:|10\.)", link, re.I) else ""
        if fold(title) in known or doi and doi in dois:
            print(f"extra_papers.csv row {n} skipped: already listed")
            continue
        known.add(fold(title))
        people = [{"name": a, "given": "", "family": "", "orcid": "", "oa": ""} for a in authors]
        # a person typed these, so initials are enough unless the name is common
        who = [m["name"] for m in members
               if any(update.name_match(a, m) in (("sure",) if m["common"] else ("sure", "maybe")) for a in people)]
        wanted = [x.strip() for x in r.get("members", "").split(";") if x.strip()]
        for w in wanted:                    # names typed in the members column
            hit = [m["name"] for m in members if fold(w) in {fold(x) for x in m["names"]}]
            if not hit:
                print(f"::warning::extra_papers.csv row {n}: no member called {w}")
            who += hit
        fish = r.get("fish", "").lower()
        groups = [g for g, rx in (("grouper", "group|both"), ("wrasse", "wrass|parrot|both")) if re.search(rx, fish)]
        groups = groups or topics.groups(title)
        if not groups:
            print(f"::warning::extra_papers.csv row {n}: fill in the fish column (grouper, wrasse or both)")
            continue
        out.append({"doi": doi, "url": "https://doi.org/" + doi if doi else link if re.match(r"https?://", link) else "",
                    "title": title.replace("<", "").replace(">", ""), "year": int(year[0]), "date": year[0], "type": "",
                    "journal": r.get("journal", ""), "volume": r.get("volume", ""), "issue": r.get("issue", ""),
                    "pages": r.get("pages", ""), "authors": authors, "members": list(dict.fromkeys(who)),
                    "groups": groups, "oa_url": "", "added": "", "abstract_only": False, "keywords": [],
                    **tags.tag(title, "")})
    return out
