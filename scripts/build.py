"""Make the finished website in _site/."""
import datetime as dt, html, json, shutil
from email.utils import format_datetime
from common import *

OUT = ROOT / "_site"


def main():
    cfg, state = config(), load_json(STATE, {})
    pubs = load_json(PUBS, [])
    shown = [{k: p[k] for k in ("doi", "title", "year", "type", "journal", "volume", "issue", "pages",
                                "authors", "members", "groups", "oa_url", "added", "abstract_only")} for p in pubs]
    names = [r["name"] for r in read_csv(MEMBERS) if r.get("name")]
    data = json.dumps({"pubs": shown, "members": names, "checked": state.get("last_checked", "")},
                      ensure_ascii=False).replace("<", "\\u003c").replace("\u2028", "").replace("\u2029", "")
    page = (ROOT / "site/index.html").read_text("utf-8")
    for key in ("site_title", "group_name"):
        page = page.replace("{{" + key + "}}", html.escape(cfg[key]))
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    (OUT / "index.html").write_text(page.replace("{{data}}", data), "utf-8")

    items = ""
    for p in sorted(pubs, key=lambda p: (p["added"], p["date"]), reverse=True)[:50]:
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
