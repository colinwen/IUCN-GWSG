import datetime as dt
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import topics, update

W = {"names": ["Colin K. C. Wen", "Colin Kuo-Chang Wen"], "orcid": "", "oa": "", "common": False}
S = {"names": ["Yvonne Sadovy de Mitcheson", "Yvonne Sadovy"], "orcid": "", "oa": "", "common": False}


def m(given, family, who):
    return update.name_match({"name": f"{given} {family}".strip(), "given": given, "family": family}, who)


assert m("C. K.-C.", "Wen", W) == "sure"
assert m("CKC", "Wen", W) == "sure"
assert m("Colin", "Wen", W) == "sure"
assert m("C.", "Wen", W) == "maybe"
assert m("C M", "Wen", W) is None
assert m("Xin", "Wen", W) is None
assert m("Yvonne", "Sadovy de Mitcheson", S) == "sure"
assert m("Yvonne J.", "Sadovy", S) == "sure"
assert m("Y.", "Sadovy", S) == "maybe"
assert update.name_match({"name": "Yvonne J. Sadovy de Mitcheson", "given": "", "family": ""}, S) == "sure"
assert update.name_match({"name": "Zhenwei Wen", "given": "", "family": ""}, W) is None
assert topics.groups("Cleaner wrasse and Plectropomus leopardus") == ["grouper", "wrasse"]
assert topics.groups("Coral-trout in parrotfishes") == ["grouper", "wrasse"]
assert topics.groups("Reef sharks behind the reef") == []
assert topics.groups("A spawning aggregation of Nassau grouperEpinephelus striatus (Pisces: Serranidae)") == ["grouper"]
assert topics.groups("Plectranthias raki (Teleostei, Serranidae)") == []
assert topics.related("Fish spawning aggregations")
assert update.search_from(dt.date(2027, 1, 1), 3) == "2026-01-01"
assert update.search_from(dt.date(2027, 3, 1), 3) == "2026-01-01"
assert update.search_from(dt.date(2027, 4, 1), 3) == "2027-01-01"
assert update.search_from(dt.date(2027, 1, 1), 0) == "2027-01-01"
assert update.name_match({"name": "Sadovy, Y. J.", "given": "", "family": ""}, S) is not None
print("Matching checks passed.")
