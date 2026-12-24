"""Turn a paper's title, abstract and keywords into fish, subjects and places.

Each line is "label = pattern | pattern". Edit freely.
"""
import re
import topics

SPECIES = """
Epinephelus itajara = atlantic goliath grouper
Epinephelus quinquefasciatus = pacific goliath grouper
Epinephelus striatus = nassau grouper
Epinephelus marginatus = dusky grouper
Epinephelus morio = red grouper | mero rojo | mero americano
Epinephelus guttatus = red hind
Epinephelus akaara = hong kong grouper
Epinephelus coioides = orange.spotted grouper
Epinephelus polyphekadion = camouflage grouper
Epinephelus fuscoguttatus = brown.marbled grouper
Epinephelus lanceolatus = giant grouper
Mycteroperca microlepis = gag | gag grouper
Mycteroperca venenosa = yellowfin grouper
Mycteroperca tigris = tiger grouper
Plectropomus areolatus = squaretail coral.?grouper
Plectropomus leopardus = leopard coral.?(?:grouper|trout)
Coral trouts (Plectropomus) = coral.?trouts? | coral.?groupers? | plectropomus
Cheilinus undulatus = (?:humphead|napoleon) wrasse
Bolbometopon muricatum = bumphead parrotfish
Lachnolaimus maximus = hogfish
"""
SUBJECTS = """
Spawning aggregations = spawning aggregation\\w* | aggregation sites? | fish aggregations? | spawning sites?
Reproduction = reproduct\\w* | gonad\\w* | sex.chang\\w* | protogyn\\w* | hermaphrodit\\w* | sexual\\w* | courtship | mating
Age and growth = age and growth | otolith\\w* | growth rate | length.weight | longevity
Genetics and eDNA = edna | environmental dna | genom\\w* | genetic\\w* | microsatellite\\w* | phylo\\w* | metabarcod\\w* | barcod\\w* | mitochondrial
New species and taxonomy = new species | sp\\. nov | redescription | synonym\\w* | taxonom\\w* | holotype | new records?
Fisheries and stock assessment = stock assessment | fishing mortality | spawning potential ratio | landings | catch per unit | fishery | fisheries
Fish trade and CITES = cites | live reef (?:food )?fish | fish trade | international trade | export\\w*
Marine protected areas = marine protected areas? | mpas? | marine reserves? | no.take | protected area\\w* | marine conservation area
Juveniles and nursery habitat = juvenile\\w* | nurser\\w* | recruitment | settlement
Movement and tagging = telemetry | tagg\\w* | home range\\w* | site fidelity | migrat\\w* | movement patterns? | residency
Extinction risk = red list | extinction | critically endangered | conservation status
Feeding and behaviour = diet\\w* | feeding | foraging | behaviou?r\\w* | mimic\\w* | cleaner\\w*
Reef fish communities = fish assemblages? | fish communit\\w* | community structure | checklist | species richness | biomass
Local knowledge and people = local (?:ecological )?knowledge | fishers | stakeholder\\w* | socio.?economic\\w* | livelihood\\w* | wellbeing | tourism
Aquaculture = aquacultur\\w* | maricultur\\w* | hatcher\\w* | captiv\\w* | broodstock | ranching
Climate and coastal change = climate change | warming | bleaching | sediment\\w* | coastal (?:development|construction) | noise
Contaminants and health = mercury | ciguat\\w* | parasit\\w* | deformit\\w* | heavy metals? | blood | plasma
Sound = acoustic\\w* | calls? | sounds?
"""
PLACES = """
Taiwan = taiwan\\w* | penghu | taoyuan
Hong Kong and southern China = hong kong | south china sea | pearl river
Japan = japan\\w* | okinawa
Philippines = philippine\\w* | tubbataha | palawan
Malaysia = malaysia\\w* | sabah
Indonesia = indonesia\\w* | raja ampat | nusa tenggara | komodo
India and Sri Lanka = india | indian waters | bay of bengal | sri lanka
Maldives and Chagos = maldiv\\w* | chagos
East Africa and Seychelles = kenya\\w* | tanzania | zanzibar | seychelles | mozambi\\w* | western indian ocean | madagascar
South Africa = south africa\\w* | kwazulu\\w*
Red Sea and Gulf = red sea | arabian | persian gulf | djibouti
Micronesia = micronesia | pohnpei | palau | guam
Melanesia = solomon islands | papua new guinea | fiji | new ireland | melanesia
Polynesia and Hawaii = hawai\\w* | french polynesia | kiribati | line islands
Australia and New Zealand = australia\\w* | great barrier reef | new zealand | coral sea
Brazil = brazil\\w* | brasil\\w* | abrolhos | st\\.? pa(?:ul|ulo)\\w*
Bahamas = bahamas | bahamian
Caribbean = caribbean | puerto rico | belize | cayman | virgin islands | cuba | jamaica | quintana roo
Gulf of Mexico = gulf of mexico | yucat\\w* | campeche | golfo de m\\w*
Florida and southeast US = florida | southeastern u
Bermuda = bermuda
Eastern Pacific = eastern pacific | panama | galapagos | gulf of california | mexican pacific | colombia\\w*
Azores, Madeira and Cabo Verde = azor\\w* | madeira | terceira | cabo verde | cape verde | ascension
Mediterranean = mediterranean | adriatic | sardinia | tavolara
West Africa = west africa\\w* | senegal | angola
"""


def _table(text):
    out = []
    for line in text.strip().splitlines():
        label, words = line.split(" = ")
        out.append((label, re.compile(r"\b(?:" + "|".join(w.strip().replace(" ", r"[\s-]+") for w in words.split(" | ")) + r")(?!\w)", re.I)))
    return out


_SP, _SU, _PL = _table(SPECIES), _table(SUBJECTS), _table(PLACES)
_GENUS = sorted({w.title() for w in (topics.GROUPER + topics.WRASSE) if w.isalpha() and w[0].isalpha()} -
                {"Jewfish", "Cunner", "Serranidae"} | {"Terelabrus", "Holanthias"} - {"Holanthias"})
_BINOMIAL = re.compile(r"\b(" + "|".join(_GENUS) + r") ([a-z]{4,})\b")
_NOT_EPITHET = {"species", "from", "with", "that", "were", "have", "spawning", "wrasses", "wrasse", "groupers", "grouper", "genus",
                "based", "complex", "which", "this", "these", "their", "between", "populations", "genera", "parrotfish",
                "parrotfishes", "larvae", "juveniles", "coral", "reef", "fishes", "aggregations", "within", "using", "phylogeny",
                "inferred", "comprises", "finifenmaasp", "only", "form", "forms", "julisand", "ascensionisand", "maculates",
                "also", "into", "than", "other", "where", "both", "found", "comprise", "including"}


COMMON = {label: name for label, name in (line.split(" = ") for line in """
Epinephelus itajara = Atlantic goliath grouper
Epinephelus quinquefasciatus = Pacific goliath grouper
Epinephelus striatus = Nassau grouper
Epinephelus marginatus = Dusky grouper
Epinephelus morio = Red grouper
Epinephelus guttatus = Red hind
Epinephelus akaara = Hong Kong grouper
Epinephelus coioides = Orange-spotted grouper
Epinephelus polyphekadion = Camouflage grouper
Epinephelus fuscoguttatus = Brown-marbled grouper
Epinephelus lanceolatus = Giant grouper
Mycteroperca microlepis = Gag
Mycteroperca bonaci = Black grouper
Mycteroperca venenosa = Yellowfin grouper
Mycteroperca tigris = Tiger grouper
Plectropomus areolatus = Squaretail coralgrouper
Plectropomus leopardus = Leopard coralgrouper
Plectropomus maculatus = Spotted coralgrouper
Cheilinus undulatus = Humphead wrasse
Bolbometopon muricatum = Bumphead parrotfish
Lachnolaimus maximus = Hogfish
Cephalopholis argus = Peacock hind
""".strip().splitlines())}


def tag(title, abstract, keywords=()):
    text = topics._split(f"{title}. {abstract}. {'; '.join(keywords)}")
    text = re.sub(r"\s+", " ", re.sub(r"</?i>", "", text))
    species = [f"{g} {s}" for g, s in _BINOMIAL.findall(text) if s not in _NOT_EPITHET]
    species += [label for label, rx in _SP if rx.search(text)]
    return {"species": list(dict.fromkeys(species))[:8],
            "subjects": [label for label, rx in _SU if rx.search(text)],
            "places": [label for label, rx in _PL if rx.search(text)]}
