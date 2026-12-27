"""Shared helpers. Standard library only, so nothing needs installing."""
import csv, io, json, re, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBS, STATE = ROOT / "data/publications.json", ROOT / "data/state.json"
MEMBERS, DECISIONS = ROOT / "data/members.csv", ROOT / "data/decisions.csv"
DECISION_FIELDS = ["doi", "decision", "title", "year", "members", "reason"]


def load_json(path, default):
    return json.loads(path.read_text("utf-8")) if path.exists() else default


def save_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", "utf-8")


def config():
    return load_json(ROOT / "config.json", {})


def read_csv(path):
    # copes with the ways Excel saves a CSV file: byte mark, old encoding, semicolons
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("cp1252", "replace")
    head = text.split("\n", 1)[0]
    rows = csv.DictReader(io.StringIO(text, newline=""), delimiter=";" if head.count(";") > head.count(",") else ",")
    return [{(k or "").strip(): (v or "").strip() for k, v in r.items() if k and not isinstance(v, list)} for r in rows]


def write_decisions(rows):
    with open(DECISIONS, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, DECISION_FIELDS, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def clean_doi(s):
    return re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", (s or "").strip(), flags=re.I).lower()


def fold(s):
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]|_", " ", s)).strip()


def plain(title):
    return re.sub(r"</?i>", "", title or "")
