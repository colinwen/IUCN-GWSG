"""Words that decide whether a paper is about groupers or wrasses. Edit freely."""
import re

GROUPER = """groupers? coral.?trouts? jewfish red.hinds? rock.hinds? speckled.hinds?
epinephelid\\w* epinephelin\\w* epinephelus mycteroperca plectropomus cephalopholis variola
hyporthodus aethaloperca anyperodon cromileptes chromileptes dermatolepis gracila paranthias triso saloptia
alphestes gonioplectrus""".split()
WRASSE = """wrass\\w* labrid\\w* napoleon.?fish hogfish\\w* tuskfish\\w* cunner cheilinus oxycheilinus thalassoma
halichoeres labroides bodianus choerodon cirrhilabrus paracheilinus symphodus labrus ctenolabrus centrolabrus
tautoga tautogolabrus lachnolaimus semicossyphus achoerodus notolabrus pseudolabrus hemigymnus gomphosus
epibulus anampses iniistius xyrichtys stethojulis macropharyngodon novaculichthys pteragogus cheilio
hologymnosus labrichthys labropsis pseudocheilinus wetmorella coris suezichthys decodon pseudojuloides conniella clepticus
parrot.?fish\\w* scarid\\w* scarin\\w* scarus chlorurus sparisoma bolbometopon cetoscarus hipposcarus calotomus
leptoscarus nicholsina cryptotomus""".split()
# Broad words sent to the databases that can search inside abstracts
SEARCH = """grouper groupers wrasse wrasses parrotfish parrotfishes hogfish tuskfish labrid labrids labridae
epinephelid epinephelids epinephelidae epinephelus mycteroperca plectropomus cephalopholis
cheilinus thalassoma halichoeres scarus chlorurus sparisoma bolbometopon""".split() + ['"coral trout"']
# Not enough alone: these send a member's paper to you to check.
RELATED = """serranid\\w* spawning.aggregations? live.reef.(?:food.)?fish\\w* aggregating.(?:reef.)?fish\\w*""".split()


def _rx(words):
    return re.compile(r"\b(?:" + "|".join(w.replace(".?", r"[\s-]?").replace(".", r"[\s-]+") for w in words) + r")\b", re.I)


_G, _W, _R = _rx(GROUPER), _rx(WRASSE), _rx(RELATED)


def _split(text):
    # some records run words together, as in 'grouperEpinephelus'
    return re.sub(r"(?<=[a-z])(?=[A-Z][a-z])", " ", text or "")


def groups(text):
    return [n for n, rx in (("grouper", _G), ("wrasse", _W)) if rx.search(_split(text))]


def related(text):
    return bool(_R.search(_split(text)))
