"""Search Crossref, Europe PMC and OpenAlex for members' grouper and wrasse papers.

Clear matches go to data/publications.json. Doubtful ones go to data/decisions.csv
for a person to mark yes or no.
"""
import datetime as dt, difflib, html, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from common import *
import tags
import topics

TODAY = dt.date.today().isoformat()
MAILTO = os.environ.get("CONTACT_EMAIL", "").strip()
OA_KEY = os.environ.get("OPENALEX_API_KEY", "").strip()
SKIP_TYPES = {"component", "peer-review", "dataset", "journal", "journal-issue", "grant", "paratext",
              "erratum", "supplementary-materials", "other"}
NOTICE = re.compile(r"^\W*(author correction|publisher correction|correction|corrigendum|erratum|"
                    r"retraction|addendum|expression of concern)\b", re.I)
CR_SELECT = "DOI,title,author,issued,type,abstract,container-title,volume,issue,page,article-number"
CR_TERMS = ("grouper Epinephelus Plectropomus coral trout spawning aggregation",
            "wrasse Labridae Cheilinus parrotfish Scarus", "live reef food fish trade")
stats = {"ok": 0, "failed": 0}


class SourceError(Exception):
    pass


def get(url, params):
    params = {k: v for k, v in params.items() if v}
    req = urllib.request.Request(url + "?" + urllib.parse.urlencode(params),
                                 headers={"User-Agent": "GWSG-publications/1.0" + (f" (mailto:{MAILTO})" if MAILTO else "")})
    err = "no answer"
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                data = json.load(r)
            time.sleep(1.2)
            return data
        except urllib.error.HTTPError as e:
            err = f"HTTP {e.code}"          # never print the URL: it can hold the key
            if e.code not in (429, 500, 502, 503, 504):
                break
        except (OSError, ValueError) as e:
            err = type(e).__name__
        time.sleep(4 * 2 ** attempt)
    raise SourceError(err)


# ---------- clean-up ----------
def tidy(t):
    t = html.unescape(html.unescape(t or ""))
    t = re.sub(r"<(/?)(?:i|em|jats:italic)(?:\s[^>]*)?>", r"<\1i>", t, flags=re.I)
    t = re.sub(r"<(?!/?i>)/?[a-z][^>]*>", "", t, flags=re.I)
    t = re.sub(r"\s+", " ", t).strip()
    return t if t.count("<i>") == t.count("</i>") else plain(t)


def from_crossref(w):
    parts = ((w.get("issued") or {}).get("date-parts") or [[None]])[0] or [None]
    return {
        "doi": clean_doi(w.get("DOI")), "title": tidy((w.get("title") or [""])[0]), "year": parts[0],
        "date": "-".join(f"{p:02d}" for p in parts if p), "type": w.get("type") or "",
        "journal": tidy((w.get("container-title") or [""])[0]),
        "volume": w.get("volume") or "", "issue": w.get("issue") or "",
        "pages": w.get("page") or w.get("article-number") or "",
        "authors": [{"name": " ".join(x for x in (a.get("given"), a.get("family")) if x) or a.get("name", ""),
                     "given": a.get("given") or "", "family": a.get("family") or "",
                     "orcid": (a.get("ORCID") or "")[-19:], "oa": ""} for a in w.get("author") or []],
        "abstract": tidy(w.get("abstract")), "oa_url": "", "keywords": []}


def from_openalex(w):
    words = sorted((i, t) for t, pos in (w.get("abstract_inverted_index") or {}).items() for i in pos)
    b, src = w.get("biblio") or {}, (w.get("primary_location") or {}).get("source") or {}
    pages = "-".join(dict.fromkeys(p for p in (b.get("first_page"), b.get("last_page")) if p))
    typ = {"article": "journal-article", "preprint": "posted-content"}.get(w.get("type"), w.get("type") or "")
    authors = []
    for a in w.get("authorships") or []:
        au = a.get("author") or {}
        name = a.get("raw_author_name") or au.get("display_name") or ""
        authors.append({"name": name, "given": "", "family": "", "orcid": (au.get("orcid") or "")[-19:],
                        "oa": (au.get("id") or "").rsplit("/", 1)[-1]})
    return {"doi": clean_doi(w.get("doi")), "title": tidy(w.get("title")), "year": w.get("publication_year"),
            "date": w.get("publication_date") or "", "type": typ, "journal": src.get("display_name") or "",
            "volume": b.get("volume") or "", "issue": b.get("issue") or "", "pages": pages, "authors": authors,
            "abstract": " ".join(t for _, t in words),
            "keywords": [k["display_name"] for k in w.get("keywords") or [] if k.get("display_name")][:8], "oa_url": (w.get("open_access") or {}).get("oa_url") or ""}


def from_europepmc(w):
    j = w.get("journalInfo") or {}
    kinds = {k.lower() for k in (w.get("pubTypeList") or {}).get("pubType") or []}
    authors = []
    for a in (w.get("authorList") or {}).get("author") or []:
        aid = a.get("authorId") or {}
        given, family = a.get("firstName") or a.get("initials") or "", a.get("lastName") or ""
        authors.append({"name": f"{given} {family}".strip() or a.get("collectiveName") or "", "given": given, "family": family,
                        "orcid": (aid.get("value") or "")[-19:] if aid.get("type") == "ORCID" else "", "oa": ""})
    return {"doi": clean_doi(w.get("doi")), "title": tidy(w.get("title")).rstrip("."),
            "year": int(w["pubYear"]) if str(w.get("pubYear", "")).isdigit() else None,
            "date": w.get("firstPublicationDate") or w.get("pubYear") or "",
            "type": "posted-content" if w.get("source") == "PPR" or "preprint" in kinds else "journal-article",
            "journal": (j.get("journal") or {}).get("title") or "", "volume": j.get("volume") or "",
            "issue": j.get("issue") or "", "pages": w.get("pageInfo") or "", "authors": authors,
            "abstract": tidy(w.get("abstractText")),
            "keywords": [tidy(k) for k in (w.get("keywordList") or {}).get("keyword") or []][:12],
            "oa_url": f"https://europepmc.org/article/PMC/{w['pmcid']}" if w.get("isOpenAccess") == "Y" and w.get("pmcid") else ""}


# ---------- searches ----------
def crossref(member, since):
    out, date = [], f"from-pub-date:{since}" if since else ""
    if member["orcid"]:
        f = f"orcid:{member['orcid']}" + ("," + date if date else "")
        cursor = "*"
        while cursor:
            m = get("https://api.crossref.org/works", {"filter": f, "rows": 200, "select": CR_SELECT, "cursor": cursor})["message"]
            out += m["items"]
            cursor = m.get("next-cursor") if len(m["items"]) == 200 else None
    for terms in CR_TERMS:
        m = get("https://api.crossref.org/works", {"query.author": member["names"][0], "query.bibliographic": terms,
                                                   "filter": date, "rows": 100, "select": CR_SELECT})["message"]
        out += m["items"]
    return [from_crossref(w) for w in out]


def europepmc(member, since):
    who = [f'AUTHORID:"{member["orcid"]}"'] if member["orcid"] else []
    for alias in member["names"]:
        words = alias.replace(".", ". ").split()
        for cut in range(1, len(words)):
            letters = [x[0].upper() for x in re.split(r"[\s.\-]+", " ".join(words[:cut])) if x]
            family = " ".join(words[cut:])
            who += [f'AUTH:"{family} {"".join(letters)}"', f'AUTH:"{family} {letters[0]}"']
    # titles are covered by Crossref, and long queries are refused
    fish = "ABSTRACT:(" + " OR ".join(topics.SEARCH) + ")"
    q = f"({' OR '.join(dict.fromkeys(who))}) AND ({fish})" + (f" AND FIRST_PDATE:[{since} TO 2100-01-01]" if since else "")
    out, cursor = [], "*"
    while cursor:
        d = get("https://www.ebi.ac.uk/europepmc/webservices/rest/search",
                {"query": q, "format": "json", "resultType": "core", "pageSize": 100, "cursorMark": cursor})
        page = (d.get("resultList") or {}).get("result") or []
        out += page
        cursor = d.get("nextCursorMark") if len(page) == 100 else None
    return [from_europepmc(w) for w in out]


def openalex(member, since):
    date = f",from_publication_date:{since}" if since else ""
    if member["oa"]:
        filters = [f"author.id:{member['oa']}"]
    elif member["orcid"]:
        filters = [f"author.orcid:{member['orcid']}"]
    else:
        n = re.sub(r'[",|:]', " ", member["names"][0])
        filters = [f'raw_author_name.search:"{n}",title_and_abstract.search:' + "|".join(topics.SEARCH)]
    out = []
    for f in filters:
        cursor = "*"
        while cursor:
            d = get("https://api.openalex.org/works", {
                "filter": f + date, "per_page": 100, "cursor": cursor, "api_key": OA_KEY,
                "select": "doi,title,publication_year,publication_date,type,primary_location,open_access,biblio,authorships,keywords,abstract_inverted_index"})
            out += d["results"]
            cursor = (d.get("meta") or {}).get("next_cursor") if d["results"] else None
    return [from_openalex(w) for w in out if w.get("doi")]


# ---------- is it this member? ----------
def load_members():
    out = []
    for r in read_csv(MEMBERS):
        if not r.get("name"):
            continue
        names = list(dict.fromkeys([r["name"], *(a.strip() for a in r.get("aliases", "").split("|") if a.strip())]))
        out.append({"name": r["name"], "names": names, "orcid": r.get("orcid", "")[-19:].upper(),
                    "oa": r.get("openalex_id", "").rsplit("/", 1)[-1].upper(),
                    "common": r.get("common_name", "").lower() in ("yes", "y", "true", "1")})
    return out


def split_name(name, family=""):
    """Return (given parts, family). Unseparated initials such as 'KL' become k, l."""
    if family:
        given = name[: -len(family)] if name.endswith(family) else name
    elif "," in name:
        family, given = name.split(",", 1)
    else:
        bits = name.split()
        given, family = " ".join(bits[:-1]), bits[-1] if bits else ""
    parts = []
    for raw in re.split(r"[\s.\-\u2010\u2011]+", given):
        f = fold(raw)
        if f:
            parts += list(f) if raw.isupper() and len(f) <= 3 else [f]
    return parts, fold(family)


def name_match(author, member):
    """'sure', 'maybe' or None."""
    best = None
    whole = fold(author["name"])
    for alias in member["names"]:
        if whole == fold(alias):
            return "sure"
        a_given, a_family = split_name(author["name"], author["family"])
        # aliases may have a family name of several words: try each split
        words = alias.split()
        for cut in range(1, len(words)):
            m_given, m_family = split_name(" ".join(words[:cut]) + " \0", "\0")[0], fold(" ".join(words[cut:]))
            if not author["family"] and whole.endswith(" " + m_family):
                a_given, a_family = split_name(author["name"][: -len(" ".join(words[cut:]))] + "\0", "\0")[0], m_family
            if a_family != m_family or not a_given or not m_given:
                continue
            if any(x != y and not (min(len(x), len(y)) == 1 and x[0] == y[0]) for x, y in zip(a_given, m_given)):
                continue
            full = len(a_given[0]) > 1 and a_given[0] == m_given[0]
            two_initials = len(a_given) > 1 and len(m_given) > 1
            if full or two_initials:
                return "sure"
            best = "maybe"
    return best


def match(paper, member):
    best = None
    for a in paper["authors"]:
        if member["orcid"] and a["orcid"].upper() == member["orcid"] or member["oa"] and a["oa"].upper() == member["oa"]:
            return "id"
        if a["orcid"] and member["orcid"] and a["orcid"].upper() != member["orcid"] and not a["oa"]:
            continue                        # the author's own ORCID says it is someone else
        m = name_match(a, member)
        best = "sure" if m == "sure" else best or m
    return "maybe" if best and member["common"] else best


def judge(paper, member):
    """Return (accept, reason) or None when the paper is not relevant."""
    who = match(paper, member)
    if not who:
        return None
    title = plain(paper["title"])
    if topics.groups(title):
        return (True, "") if who != "maybe" else (False, "author name may be someone else")
    if topics.groups(paper["abstract"]):
        return (True, "") if who != "maybe" else (False, "author name may be someone else")
    if topics.related(title) and who != "maybe":
        return False, "related topic, species not named in the title"
    return None


def fingerprint(p):
    return fold(plain(p["title"]))


def find_twin(p, pubs, titles):
    """The listed paper with the same title, or a preprint and its published version."""
    fp = fingerprint(p)
    if fp in titles and titles[fp] in pubs:
        return pubs[titles[fp]]
    for t, doi in titles.items():
        q = pubs.get(doi)
        if q and (p["type"] == "posted-content") != (q["type"] == "posted-content") \
                and difflib.SequenceMatcher(None, fp, t, autojunk=False).ratio() > .88:
            return q
    return None


def record(p, members, trusted=False):
    text = plain(p["title"]) + " " + p["abstract"]
    r = {k: p[k] for k in ("doi", "title", "year", "date", "type", "journal", "volume", "issue", "pages", "oa_url")}
    r["authors"] = [a["name"] for a in p["authors"]]
    r["members"] = [m["name"] for m in members if match(p, m) in (("id", "sure", "maybe") if trusted else ("id", "sure"))]
    in_title = topics.groups(plain(p["title"]))
    r["groups"] = in_title or topics.groups(text)
    r["keywords"] = p["keywords"]
    r.update(tags.tag(plain(p["title"]), p["abstract"], p["keywords"]))
    r["abstract_only"] = bool(r["groups"]) and not in_title
    return r


def search_from(today, last_month):
    """1 January of this year, or of last year in the first months, when
    December papers are still reaching the databases."""
    return f"{today.year - (today.month <= last_month)}-01-01"


def main():
    members = load_members()
    state = load_json(STATE, {"searched": []})
    pubs = {p["doi"]: p for p in load_json(PUBS, [])}
    first_run = not pubs
    decisions = read_csv(DECISIONS)
    for d in decisions:
        d["doi"], d["decision"] = clean_doi(d.get("doi")), d.get("decision", "").lower()
    decisions = [d for d in decisions if d["doi"]]
    by_doi = {d["doi"]: d for d in decisions}
    yes = {k for k, d in by_doi.items() if d["decision"] in ("yes", "y")}
    no = {k for k, d in by_doi.items() if d["decision"] in ("no", "n")}

    window = search_from(dt.date.today(), config().get("include_last_year_until_month", 3))
    print(f"Searching papers published since {window}. New members and new sources get one full search.")
    sources = [("Crossref", crossref), ("Europe PMC", europepmc)] + ([("OpenAlex", openalex)] if OA_KEY else [])
    if not OA_KEY:
        print("OpenAlex skipped: no OPENALEX_API_KEY. Older papers may be missed.")
    found, searched = {}, set(state.get("searched", []))
    if "--decisions-only" not in sys.argv:
        for m in members:
            complete = True
            for label, fn in sources:
                key = f"{m['name']}|{label}"
                try:
                    papers = fn(m, window if key in searched else None)
                    stats["ok"] += 1
                    searched.add(key)
                except SourceError as e:
                    stats["failed"] += 1
                    print(f"::warning::{label} search failed for {m['name']}: {e}")
                    continue
                for p in papers:
                    if not p["doi"] or p["type"] in SKIP_TYPES or NOTICE.match(plain(p["title"])):
                        continue
                    old = found.get(p["doi"])
                    if old:                 # join what the two sources know
                        old["abstract"] = old["abstract"] or p["abstract"]
                        old["oa_url"] = old["oa_url"] or p["oa_url"]
                        old["keywords"] = old["keywords"] or p["keywords"]
                        if len(p["authors"]) == len(old["authors"]):
                            for a, b in zip(old["authors"], p["authors"]):
                                a["orcid"], a["oa"] = a["orcid"] or b["orcid"], a["oa"] or b["oa"]
                    else:
                        found[p["doi"]] = p
        if not stats["ok"]:
            sys.exit("Every search failed, so nothing was changed.")

    # papers a person approved or added by DOI that no search returned
    for doi in yes - set(pubs) - set(found):
        try:
            found[doi] = from_crossref(get("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe=""), {})["message"])
        except SourceError as e:
            print(f"::warning::Could not look up {doi}: {e}")

    for doi in no:
        pubs.pop(doi, None)
    titles = {fingerprint(p): d for d, p in pubs.items()}
    pending_titles = {fold(plain(d.get("title", ""))) for d in decisions}
    # published versions first, so a preprint or a repeat with the same title is dropped
    rank = {"journal-article": 0, "book-chapter": 1, "book": 1, "report": 2, "dissertation": 3}
    added, to_check = [], 0
    for doi, p in sorted(found.items(), key=lambda kv: (rank.get(kv[1]["type"], 4), kv[1]["date"], kv[0])):
        if doi in no:
            continue
        if doi in pubs:                     # refresh details, keep the history
            keep = {k: pubs[doi][k] for k in ("added", "emailed")}
            new = record(p, members)
            new["oa_url"] = new["oa_url"] or pubs[doi].get("oa_url", "")
            new["members"] = list(dict.fromkeys(pubs[doi]["members"] + new["members"]))
            if not new["groups"]:           # the abstract was not available this time
                new["groups"], new["abstract_only"] = pubs[doi]["groups"], pubs[doi].get("abstract_only", False)
            for k in ("keywords", "species", "subjects", "places"):
                new[k] = list(dict.fromkeys(new[k] + pubs[doi].get(k, [])))
            pubs[doi] = {**new, **keep}
            continue
        verdicts = [v for v in (judge(p, m) for m in members) if v]
        accept = doi in yes or any(v[0] for v in verdicts)
        fp = fingerprint(p)
        if not accept and (not verdicts or doi in by_doi or fp in pending_titles or fp in titles):
            continue
        twin = find_twin(p, pubs, titles) if accept and doi not in yes else None
        if twin:
            decisions = [d for d in decisions if d["doi"] != doi or d["decision"]]
            if twin["type"] == "posted-content" and p["type"] != "posted-content":
                pubs.pop(twin["doi"])       # the preprint is now published
            else:
                continue
        if accept:
            sure = members if doi in yes else [m for m in members if (judge(p, m) or (False,))[0]]
            pubs[doi] = {**record(p, sure, doi in yes), "added": TODAY, "emailed": "baseline" if first_run else None}
            titles[fp] = doi
            added.append(doi)
        else:
            r = record(p, members, True)
            decisions.append({"doi": doi, "decision": "", "title": plain(p["title"]), "year": p["year"],
                              "members": "; ".join(r["members"]), "reason": verdicts[0][1]})
            pending_titles.add(fp)
            to_check += 1

    # newly listed members' old papers should not fill the next email
    recent = dt.date.today().year - 1
    for d in added:
        if pubs[d]["emailed"] is None and (pubs[d]["year"] or 0) < recent:
            pubs[d]["emailed"] = "older paper"
    decisions = [d for d in decisions if d["decision"] or d["doi"] not in pubs]   # settled by better data
    decisions.sort(key=lambda d: (bool(d["decision"]), -int(d["year"] or 0) if str(d.get("year") or 0).isdigit() else 0))
    write_decisions(decisions)
    save_json(PUBS, sorted(pubs.values(), key=lambda p: (p["date"] or "", p["doi"]), reverse=True))
    if "--decisions-only" not in sys.argv:
        state.update(last_checked=TODAY, searched=sorted(searched))
        save_json(STATE, state)
    waiting = sum(not d["decision"] for d in decisions)
    msg = f"{len(added)} added, {len(pubs)} listed, {waiting} waiting for a yes or no in data/decisions.csv."
    print(msg)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(f"## Search result\n\n{msg}\n\n" + "".join(f"- {plain(pubs[d]['title'])} ({pubs[d]['year']})\n" for d in added[:100]))


if __name__ == "__main__":
    main()
