"""Make the finished website in _site/."""
import datetime as dt, html, json, shutil
from email.utils import format_datetime
from common import *
import extras
import tags

OUT = ROOT / "_site"


PAGES = [("index.html", "./", "Publications"), ("highlights.html", "highlights.html", "Highlights"),
         ("members.html", "members.html", "Find a member")]


def embed(obj):
    return json.dumps(obj, ensure_ascii=False).replace("<", "\\u003c").replace("\u2028", "").replace("\u2029", "")


def write_page(name, data, cfg, save_as=None):
    nav = "<nav aria-label=\"Site\">" + "".join(
        f'<a href="{href}"{" aria-current=page" if f == (save_as or name) else ""}>{label}</a>' for f, href, label in PAGES) + "</nav>"
    page = (ROOT / "site" / name).read_text("utf-8")
    for key, value in (("css", (ROOT / "site/base.css").read_text("utf-8")), ("nav", nav),
                       ("site_title", html.escape(cfg["site_title"])), ("group_name", html.escape(cfg["group_name"])),
                       ("robots", '<meta name="robots" content="noindex">' if save_as else ""), ("data", data)):
        page = page.replace("{{" + key + "}}", value)
    (OUT / (save_as or name)).write_text(page, "utf-8")


def main():
    cfg, state = config(), load_json(STATE, {})
    pubs = load_json(PUBS, [])
    searched = list(pubs)                   # the news feed carries only these
    years = {clean_doi(d["doi"]): d["year"] for d in read_csv(DECISIONS) if d["decision"].lower() in ("yes", "y")}
    for p in pubs:                          # a year typed in decisions.csv fills a missing one
        if not p["year"] and years.get(p["doi"], "").isdigit():
            p["year"], p["date"] = int(years[p["doi"]]), years[p["doi"]]
    pubs = sorted(pubs + extras.load(pubs), key=lambda p: (p["date"] or "", p["doi"]), reverse=True)
    for p in pubs:
        p.setdefault("url", "https://doi.org/" + p["doi"])
    shown = [{k: p[k] for k in ("url", "doi", "title", "year", "type", "journal", "volume", "issue", "pages",
                                "authors", "members", "groups", "oa_url", "added", "abstract_only")} for p in pubs]
    names = [r["name"] for r in read_csv(MEMBERS) if r.get("name")]
    data = embed({"pubs": shown, "members": names, "checked": state.get("last_checked", ""), "start": cfg.get("start_year", 0)})
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    write_page("index.html", data, cfg)

    lite = [{k: p.get(k, []) for k in ("url", "title", "year", "members", "species", "subjects", "places", "keywords")} for p in pubs]
    people = [{"name": r["name"], "orcid": r.get("orcid", "")} for r in read_csv(MEMBERS) if r.get("name")]
    write_page("members.html", embed({"pubs": lite, "people": people, "common": tags.COMMON}), cfg)

    by_doi = {p["doi"]: p for p in pubs}
    cards = []
    for h in load_json(ROOT / "data/highlights.json", []):
        p = by_doi.get(h["doi"])
        if p:                               # a paper taken off the list takes its highlight with it
            cards.append({**h, **{k: p[k] for k in ("title", "year", "journal", "authors", "members")}})
        else:
            print(f"::warning::Highlight skipped, paper not listed: {h['doi']}")
    # drafts go only on the unlisted review page, never on the public one
    ready = [c for c in cards if c["status"] == "confirmed"]
    common = {"repo": cfg.get("repository", ""), "email": cfg.get("confirm_email", ""), "waiting": len(cards) - len(ready)}
    write_page("highlights.html", embed({**common, "cards": ready, "review": False}), cfg)
    write_page("highlights.html", embed({**common, "cards": [c for c in cards if c not in ready], "review": True}), cfg, "review.html")

    if (ROOT / "site/art").exists():
        shutil.copytree(ROOT / "site/art", OUT / "art")

    items = ""
    for p in sorted(searched, key=lambda p: (p["added"], p["date"]), reverse=True)[:50]:
        when = dt.datetime.fromisoformat(p["added"]).replace(tzinfo=dt.timezone.utc)
        link = html.escape("https://doi.org/" + p["doi"])
        about = html.escape(f"{', '.join(p['authors'][:8])}{' et al.' if len(p['authors']) > 8 else ''}. {p['journal']} ({p['year'] or 'no date'})")
        items += (f"<item><title>{html.escape(plain(p['title']))}</title><link>{link}</link><guid>{link}</guid>"
                  f"<pubDate>{format_datetime(when)}</pubDate><description>{about}</description></item>\n")
    (OUT / "feed.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{html.escape(cfg["site_title"])}</title>'
        f'<link>{html.escape(cfg["site_url"])}</link><description>{html.escape(cfg["group_name"])}</description>\n{items}</channel></rss>\n', "utf-8")
    print(f"Built {len(pubs)} publications.")


if __name__ == "__main__":
    main()
