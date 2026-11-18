#!/usr/bin/env python3
"""
Harvester: Batch 77 Corpus 2 - Ancient Tamil Kayalpattinam Sea-Coral (Pavazham) Reef
Gathering, Bead Grinding, Perforation & Maritime Guild Commerce.

Reads the 10 canonical dossiers already authored under moolam-chronicles/knowledge/,
upserts lore_nodes, inserts lore_edges, and embeds dual English + Tamil RAG chunks
(bge-m3, 1024-dim) into rag_chunks.
"""

import os
import json
import psycopg2
import requests

DB_URL = "postgresql://life_graph:life_graph@localhost:55432/life_graph"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "bge-m3:latest"
DOSSIER_DIR = "/mnt/h/DevTools/Projects/learn-ai/moolam-chronicles/knowledge"

# The knowledge tree uses real English plurals ("technologies", not "technologys").
CATEGORY_DIRS = {
    "technology": "technologies",
}


def category_dir(category: str) -> str:
    return CATEGORY_DIRS.get(category, category + "s")


DOSSIERS = [
    {
        "slug": "technology-shallow-reef-coral-branch-dredging-and-rotary-wheel-abrading",
        "category": "technology",
        "name_en": "Kayalpattinam Shallow-Reef Coral Branch Dredging & Rotary-Wheel Abrading (Pavazha-Paarai)",
        "name_ta": "காயல்பட்டினம் பவழப்பாறை கிளை அகழ்வு மற்றும் சுழல் சக்கரத் தேய்ப்பு முறை",
        "era": "Sangam Era to 2001",
        "year_start": -300,
        "year_end": 2001,
        "thinai": "Neithal",
        "summary_en": "First-stage coral working at Kayalpattinam on the Gulf of Mannar: wading, breath-hold diving and iron-toothed drag-dredging on the shallow 0.5-6 m pavazha-paarai fringing and patch reefs of the Tuticorin island group for white aragonite Acropora and Porites reef coral, sorted on the shore into building rag, sunnambu lime-kiln rubble and bead blanks soaked and sun-bleached; grading of imported scarlet Mediterranean Corallium rubrum branches by colour, trunk thickness and worm borings; wire bow-saw segmenting along the growth axis; and shaping into tube and round blanks on a bow-driven horizontal saanai wheel of emery-charged copper or lac-emery, kept wet so the carotenoid red does not burn white; ended by the 2001 Schedule I ban on reef coral extraction.",
        "summary_ta": "மன்னார் வளைகுடாவில் காயல்பட்டினம் அருகே தூத்துக்குடி தீவுக் குழுமத்தின் ஆழமற்ற பவழப்பாறைகளில் நடந்தும், மூச்சடக்கி மூழ்கியும், இரும்புப் பல் இழுவைச் சட்டத்தாலும் வெண்ணிற அக்ரோபோரா, போரைட்ஸ் பாறைப் பவழம் சேகரித்து, கட்டடக் கல், சுண்ணாம்புச் சூளை, மணித் துண்டுகள் எனக் கரையில் பிரித்தல்; இறக்குமதியான மத்தியதரைக் கடல் செம்பவழக் கிளைகளை நிறம், தடிமன், புழுத்துளை பார்த்துத் தரம் பிரித்தல்; கம்பி வில் அரத்தால் துண்டாக்கி, வில் சுழற்றும் குருந்தக்கல் பூசிய செப்புச் சாணை, அரக்குச் சாணையில் நீர் ஊற்றித் தேய்த்து உருவாக்குதல்.",
        "sources": [
            "Periplus Maris Erythraei, sections 49 and 56",
            "Gulf of Mannar Biosphere Reserve and Zoological Survey of India reef surveys",
            "Wildlife (Protection) Act 1972, Schedule I amendment of 2001"
        ],
        "file": "technology-shallow-reef-coral-branch-dredging-and-rotary-wheel-abrading.md",
    },
    {
        "slug": "technology-gemstone-drill-axial-perforation-and-buff-polishing-on-wood-laps",
        "category": "technology",
        "name_en": "Kayalpattinam Gemstone-Drill Axial Perforation & Buff Polishing on Wood Laps (Pavazha-Thulai)",
        "name_ta": "காயல்பட்டினம் பவழ மணி அச்சுத் துளையிடல் மற்றும் மரச் சாணையில் மெருகேற்றும் முறை",
        "era": "Early Historic to Modern Era",
        "year_start": -200,
        "year_end": 2026,
        "thinai": "Neithal",
        "summary_en": "Axial perforation and polishing of Kayalpattinam coral beads: the blank set in lac on a thulai-kattai block, a starting pit pecked on each end, and a bow drill with a diamond splinter (vaira-munai) or iron point fed with water and fine emery drilled halfway from each end so the two bores meet in the middle without spalling the far face, then reamed with wire so the silk is not cut; diamond drilling attested by Gwinnett and Gorelick at Arikamedu and Sri Lanka; polishing sequence from fine copper-emery wheel to a hardwood tamarind or poovarasu wood lap (mara-saanai) with levigated brick dust and chalk, cloth buffing and bag-tumbling with bran; no acid, never dry; stringing on twisted silk pattu nool with knots.",
        "summary_ta": "காயல்பட்டினம் பவழ மணியை அரக்கில் பொருத்தி, இரு முனைகளிலும் சிறு குழி இட்டு, வைர முனை அல்லது இரும்பு முனை வில் துரப்பணத்தால் நீரும் நுண் குருந்தப் பொடியும் விட்டு இரு பக்கத்திலிருந்தும் பாதி பாதி துளைத்து நடுவில் சந்திக்கச் செய்து, கம்பியால் துளையை மழமழப்பாக்குதல்; பின் புளிய மரம், பூவரசு மரச் சாணையில் செங்கல் பொடி, சுண்ணப் பொடி கொண்டு மெருகேற்றி, துணியால் தேய்த்து, தவிட்டுடன் பையில் உருட்டிப் பளபளப்பாக்கி, பட்டு நூலில் முடிச்சிட்டுக் கோத்தல்.",
        "sources": [
            "Gorelick and Gwinnett, diamond-drilled beads from Arikamedu and Sri Lanka",
            "Ethnography of Khambhat bow-drill bead perforation",
            "Ratnapariksha lapidary tradition"
        ],
        "file": "technology-gemstone-drill-axial-perforation-and-buff-polishing-on-wood-laps.md",
    },
    {
        "slug": "artifact-tubular-cylindrical-scarlet-pavazham-coral-beads-and-temple-necklaces",
        "category": "artifact",
        "name_en": "Kayalpattinam Tubular-Cylindrical Scarlet Pavazham Coral Beads & Temple Necklaces",
        "name_ta": "காயல்பட்டினம் குழல் வடிவ செம்பவழ மணிகள் மற்றும் கோயில் பவழ மாலைகள்",
        "era": "Early Historic to Modern Era",
        "year_start": -200,
        "year_end": 2026,
        "thinai": "Neithal",
        "summary_en": "The finished scarlet coral of the Kayalpattinam workshops: kuzhal pavazham tube beads 4-20 mm long with the bore along the branch axis, muttai barrel beads, urundai round beads, seed-coral chips and unpierced cabochons for the Chevvai (Mars) navaratna ring; ox-blood to scarlet sem-pavazham with visible growth striations; multi-strand pavazha malai temple necklaces with gold spacers and padakkam pendants offered to Murugan and Amman and listed with pearls in Rajaraja I's Thanjavur jewel inscriptions; bridal coral-gold chains, children's coral bracelets, coral-and-pearl wear of the Pearl Fishery Coast, coral tasbih rosaries; strung on twisted silk with knots and gold kuppi caps; care against acid and authentication by acid fizz and hot-needle tests.",
        "summary_ta": "காயல்பட்டினம் பட்டறைகளின் செம்பவழப் பொருட்கள்: கிளையின் அச்சில் துளையுடைய குழல் பவழம், முட்டைப் பவழம், உருண்டைப் பவழம், பவழத் துண்டுகள், செவ்வாய் நவரத்தின மோதிரத்துக்கான பவழக் கல்; முருகன், அம்மன் கோயில்களுக்குத் தங்க இடைமணியும் பதக்கமும் கொண்ட பல வரிசைப் பவழ மாலைகள், இராஜராஜ சோழனின் தஞ்சைக் கல்வெட்டுகளில் முத்துடன் பவழமும்; மணப்பெண் பவழச் சங்கிலி, குழந்தைகளின் பவழக் காப்பு, முத்தும் பவழமும் இணைந்த முத்துக்குளித்துறை அணிகள்; பட்டு நூலில் முடிச்சிட்டுக் கோத்தல்.",
        "sources": [
            "South Indian Inscriptions Vol. II, Thanjavur Rajarajeswaram jewel donations",
            "Pattinappalai line 189",
            "Gemmological literature on Corallium identification"
        ],
        "file": "artifact-tubular-cylindrical-scarlet-pavazham-coral-beads-and-temple-necklaces.md",
    },
    {
        "slug": "artifact-diamond-tipped-bow-drills-and-emery-charged-copper-lapidary-wheels",
        "category": "artifact",
        "name_en": "Kayal Coral Workshop Diamond-Tipped Bow Drills & Emery-Charged Copper Lapidary Wheels",
        "name_ta": "வைர முனை வில் துரப்பணங்கள் மற்றும் குருந்தக்கல் பூசிய செப்புச் சாணைச் சக்கரங்கள்",
        "era": "Early Historic to 20th Century",
        "year_start": -200,
        "year_end": 1950,
        "thinai": "Neithal",
        "summary_en": "The tool kit of the Kayal pavazha-pattarai coral bench: the vil-thurappanam bow drill with bamboo bow, cord, iron shaft and coconut-shell head cup; vaira-munai diamond splinters crimped into split copper tips and double-diamond drills leaving twin concentric striations; the reciprocating bow-driven saan/kurand horizontal-spindle wheel with a soft copper disc charged by pressing emery grit into its face, also used as a slurry-fed slitting saw; cast lac-and-corundum arakku-saanai wheels; levigated kurunthakkal corundum from Sivamalai-Kangeyam and Salem; hardwood laps, wire bow-saws, perforated copper bead gauges, wheel dressing, slurry recovery and Ayudha Puja of tools.",
        "summary_ta": "காயல் பவழப் பட்டறையின் கருவிகள்: மூங்கில் வில், கயிறு, இரும்புத் தண்டு, சிரட்டைத் தலைக்கிண்ணம் கொண்ட வில் துரப்பணம்; பிளந்த செப்பு முனையில் பொருத்திய வைரச் சில்லுகள், இரட்டை வைர முனை; முன்னும் பின்னும் வில்லால் சுழலும் கிடைமட்டச் சாணையில் குருந்தக்கல் பொடி அழுத்திப் பூசிய மென்மையான செப்புச் சக்கரம்; அரக்கும் குருந்தப் பொடியும் உருக்கி வார்த்த அரக்குச் சாணை; சிவன்மலை, காங்கேயம், சேலம் குருந்தக்கல்; மரச் சாணை, கம்பி அரம், செப்பு அளவுத் தகடு, ஆயுத பூஜை.",
        "sources": [
            "Gorelick and Gwinnett, diamond drilling in ancient South Asia",
            "Ethnographic records of the Khambhat bead industry",
            "Arikamedu bead manufacture reports (Wheeler, Begley, Francis)"
        ],
        "file": "artifact-diamond-tipped-bow-drills-and-emery-charged-copper-lapidary-wheels.md",
    },
    {
        "slug": "concept-calcite-aragonite-microcrystalline-hardness-and-polishing-abrasion-physics",
        "category": "concept",
        "name_en": "Calcite-Aragonite Microcrystalline Hardness & Polishing Abrasion Physics of Coral",
        "name_ta": "பவழத்தின் கால்சைட்–அரகோனைட் நுண்படிக கடினத்தன்மை மற்றும் மெருகேற்றத் தேய்மான இயற்பியல்",
        "era": "Modern Scientific Analysis",
        "year_start": 1900,
        "year_end": 2026,
        "thinai": "Neithal",
        "summary_en": "Materials science of coral bead working: precious Corallium rubrum is dense trigonal high-magnesium calcite (8-12 mol% MgCO3, Mohs 3-3.5, density 2.6-2.7) with carotenoid canthaxanthin-type polyene pigment (Raman bands 1130 and 1520 cm-1), while reef Acropora and Porites coral is porous orthorhombic aragonite (Mohs 3.5-4) that converts to calcite near 400 C and burns to lime; low fracture toughness causes brittle chipping and cone cracks; Preston's law and Archard wear equation explain fast removal, two-body abrasion on emery-charged copper versus three-body abrasion on soft wood laps, grit progression, chemo-mechanical Beilby-layer polish; heat fading of pigment and CaCO3 acid dissolution; physical tests separating coral from glass and lac imitations.",
        "summary_ta": "பவழ மணி வேலையின் பொருளியல் அறிவியல்: செம்பவழம் மக்னீசியம் கலந்த அடர்ந்த கால்சைட், மோஸ் கடினம் 3–3.5, கரோட்டினாய்டு சிவப்பு நிறமி; பாறைப் பவழம் துளையுள்ள அரகோனைட், 400 டிகிரியில் கால்சைட்டாக மாறும், சுட்டால் சுண்ணாம்பு; குறைந்த உடைவுத் தாங்குதிறனால் சில்லுதல்; பிரெஸ்டன், ஆர்கார்ட் தேய்மான விதிகள், செப்புச் சக்கர இருபொருள் தேய்ப்பும் மரச் சாணை முப்பொருள் தேய்ப்பும், படிப்படியான பொடி நுண்மை, வேதி-இயந்திர மெருகு; வெப்பத்தால் நிறம் மங்குதல், அமிலத்தில் கரைதல், போலிப் பவழம் கண்டறியும் சோதனைகள்.",
        "sources": [
            "Mineralogical literature on Corallium high-Mg calcite and scleractinian aragonite",
            "Raman spectroscopy studies of coral carotenoid pigments",
            "Tribology literature on Preston and Archard wear laws"
        ],
        "file": "concept-calcite-aragonite-microcrystalline-hardness-and-polishing-abrasion-physics.md",
    },
    {
        "slug": "concept-kayalpattinam-gulf-of-mannar-fringing-coral-reef-and-estuarine-terroir",
        "category": "concept",
        "name_en": "Kayalpattinam Gulf of Mannar Fringing Coral Reef & Tamirabarani Estuarine Terroir",
        "name_ta": "காயல்பட்டினம் மன்னார் வளைகுடா விளிம்புப் பவழப்பாறை மற்றும் தாமிரபரணி கழிமுக நிலவியல் சூழல்",
        "era": "Holocene to Modern Era",
        "year_start": -5000,
        "year_end": 2026,
        "thinai": "Neithal",
        "summary_en": "Reef and estuary terroir of Kayalpattinam: the Gulf of Mannar chain of 21 coral islands from Pamban to Thoothukudi in Mandapam, Keezhakarai, Vembar and Tuticorin groups, with the Tuticorin group of Vaan Tivu, Koswari, Kariyachalli and Vilanguchalli just north of Kayal; over 100 hard coral species on fringing and patch reefs 0.5-6 m deep sharing the shelf with Pinctada pearl-oyster paar beds and Turbinella chank beds; the perennial Tamirabarani (Porunai) entering at Punnakayal with flood silt and turbidity that limit near-shore coral and stranded Korkai inland; kayal lagoons, mangroves, seagrass, salt pans; low rainfall, calm diving seasons, coral bleaching; coral mining damage, the submergence of Vilanguchalli, the 1986 Marine National Park and 1989 Biosphere Reserve; precious red Corallium does not grow here.",
        "summary_ta": "காயல்பட்டினத்தின் பவழப்பாறை, கழிமுகச் சூழல்: பாம்பன் முதல் தூத்துக்குடி வரை மண்டபம், கீழக்கரை, வேம்பார், தூத்துக்குடி குழுமங்களாக 21 பவழத் தீவுகள்; காயலுக்கு வடக்கே வான் தீவு, காசுவாரி, காரைச்சல்லி, விலங்குச்சல்லி; 0.5–6 மீட்டர் ஆழத்தில் நூற்றுக்கும் மேற்பட்ட கடினப் பவழ இனங்கள், முத்துச் சிப்பிப் பார்கள், சங்குப் படுகைகள்; புன்னக்காயலில் கடலில் கலக்கும் தாமிரபரணி வண்டல் கொற்கையை உள்நாடாக்கியது; காயல்கள், அலையாத்திக் காடுகள், உப்பளங்கள்; பவழ அகழ்வால் விலங்குச்சல்லி மூழ்கியது; 1986 கடல் தேசியப் பூங்கா, 1989 உயிர்க்கோளக் காப்பகம்.",
        "sources": [
            "Gulf of Mannar Biosphere Reserve Trust reef surveys",
            "Zoological Survey of India, coral reefs of the Gulf of Mannar",
            "Tinnevelly District Gazetteer (Pate, 1917)"
        ],
        "file": "concept-kayalpattinam-gulf-of-mannar-fringing-coral-reef-and-estuarine-terroir.md",
    },
    {
        "slug": "concept-sangam-porunai-mouth-neithal-trade-and-west-asian-maritime-exchange-lore",
        "category": "concept",
        "name_en": "Sangam Porunai-Mouth Neithal Trade & West Asian Maritime Exchange Lore",
        "name_ta": "சங்ககாலப் பொருநை முகத்துவார நெய்தல் வணிகமும் மேற்காசியக் கடல் வழிப் பரிமாற்ற மரபும்",
        "era": "Sangam Era to 1600 CE",
        "year_start": -300,
        "year_end": 1600,
        "thinai": "Neithal",
        "summary_en": "Maritime exchange history of the Porunai (Tamirabarani) mouth: Sangam Korkai (Kolkhoi of the Periplus and Ptolemy) and the Neithal paradavar economy of pearls, chank and salt with Yavana ships; Pliny's report that Indians prized Mediterranean coral as Romans prized pearls and the Periplus listing korallion as an import at Barygaza and Muziris; the shift of the port from silted Korkai to Palayakayal and Kayal by the 10th-13th centuries; Arab and Persian settlers and the Marakkayar and Labbai Tamil Muslims; Marco Polo's Cail with horse ships from Hormuz, Kish and Aden and Wassaf's Jamal al-Din horse trade into Ma'bar; coral (marjan) in, pearls out; the Kayal and Kilakarai pearl-and-coral gem networks to Colombo, Beruwala, Penang and Singapore; Portuguese, Dutch and British periods.",
        "summary_ta": "பொருநை முகத்துவாரக் கடல் வணிக வரலாறு: சங்ககாலக் கொற்கை, பரதவர் முத்து, சங்கு, உப்பு வணிகமும் யவனக் கப்பல்களும்; ரோமர் முத்தை மதித்தது போல இந்தியர் பவழத்தை மதித்தனர் என்ற பிளினி கூற்று, பெரிப்ளஸ் நூலில் பவழ இறக்குமதி; வண்டலால் கொற்கையிலிருந்து பழைய காயலுக்கும் காயல்பட்டினத்துக்கும் துறைமுகம் நகர்ந்தது; அரபு, பாரசீக வணிகர், மரைக்காயர், லெப்பை தமிழ் முஸ்லிம்கள்; மார்கோ போலோவின் காயில், ஹோர்முஸ், ஏடன் குதிரைக் கப்பல்கள், ஜமாலுத்தீன் குதிரை வணிகம்; பவழம் உள்ளே, முத்து வெளியே; காயல், கீழக்கரை முத்து-பவழ வணிக வலை.",
        "sources": [
            "Pliny, Natural History 32.21-23",
            "Periplus Maris Erythraei",
            "Marco Polo, Description of the World; Wassaf, Tazjiyat al-Amsar"
        ],
        "file": "concept-sangam-porunai-mouth-neithal-trade-and-west-asian-maritime-exchange-lore.md",
    },
    {
        "slug": "institution-kayalpattinam-traditional-coral-bead-makers-guilds-and-maritime-mandis",
        "category": "institution",
        "name_en": "Kayalpattinam Traditional Coral Bead-Makers' Guilds & Maritime Mandis",
        "name_ta": "காயல்பட்டினம் பாரம்பரிய பவழ மணி செய்வோர் குழுமங்களும் கடல்சார் சந்தைகளும்",
        "era": "9th Century CE to Modern Era",
        "year_start": 850,
        "year_end": 2026,
        "thinai": "Neithal",
        "summary_en": "Organisation of the Kayalpattinam coral economy: medieval merchant guilds (Ainnurruvar of Ayyavole, Manigramam, Nanadesi and the West Asian Anjuvannam) as models for Kayal's Arab merchant colony; Marakkayar ship-owning merchant houses importing rough Corallium via Aden, Jeddah and Hormuz, financed by kootu partnerships and hundi credit and arbitrated by the mosque jamaat elders; street- and family-based artisans - pavazha-parkkiravar graders, saanai grinders, thulai drillers, merugaali polishers, women stringers and thattaar goldsmiths - working on yield-based kooli commission; the harbour mandi with courtyard sales, secret finger-sign bargaining under a cloth, manjadi and kalanju weights, royal pre-emption and dues, the March-April pearl-fishery fair; modern continuity with Kilakarai, Colombo and imported Torre del Greco coral.",
        "summary_ta": "காயல்பட்டினப் பவழப் பொருளாதார அமைப்பு: ஐந்நூற்றுவர், மணிக்கிராமம், நானாதேசி, அஞ்சுவண்ணம் வணிகக் குழுமங்கள்; ஏடன், ஜித்தா, ஹோர்முஸ் வழியாகக் கச்சாப் பவழம் இறக்கிய மரைக்காயர் கப்பல் வணிகக் குடும்பங்கள், கூட்டு, உண்டியல் கடன், ஜமாஅத் பெரியோர் தீர்ப்பு; தரம் பிரிப்போர், சாணை தேய்ப்போர், துளையிடுவோர், மெருகேற்றுவோர், கோப்போர், தட்டார் எனத் தெரு-குடும்ப அடிப்படைக் கைவினைஞர், மகசூல் அடிப்படைக் கூலி; துறைமுகச் சந்தையில் துணிக்குள் விரல் சைகையால் விலை பேசுதல், மஞ்சாடி, கழஞ்சு எடைகள், அரச வரி, முத்துக்குளிப்புப் பருவச் சந்தை.",
        "sources": [
            "Epigraphic studies of the Ainnurruvar and Anjuvannam merchant guilds",
            "Community histories of the Kayalpattinam and Kilakarai Marakkayar",
            "Pearl Fishery Coast gem trade ethnography"
        ],
        "file": "institution-kayalpattinam-traditional-coral-bead-makers-guilds-and-maritime-mandis.md",
    },
    {
        "slug": "place-kayalpattinam-ancient-pandya-coral-haven",
        "category": "place",
        "name_en": "Kayalpattinam: Ancient Pandya Coral Haven of the Porunai Coast",
        "name_ta": "காயல்பட்டினம்: பொருநைக் கரையின் பண்டைய பாண்டியப் பவழத் துறை",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Neithal",
        "summary_en": "Kayalpattinam (Kayalpatnam, Marco Polo's Cail), lat 8.57 lng 78.13, Tiruchendur taluk, Thoothukudi District, on the Gulf of Mannar 30 km south of Thoothukudi and 10 km north of the Tiruchendur Murugan temple, heir to the Pandya ports of Korkai and Palayakayal at the Tamirabarani (Porunai) mouth at Punnakayal; dunes, kayal backwaters, salt pans and reefs; chief port of later Pandya Ma'bar, settled by Arab merchants and the Marakkayar and Labbai Tamil Muslims with among the oldest mosques of the Tamil coast; centre of the coral (pavazham) bead craft and pearl-and-coral gem trade; Korkai excavations and Palayakayal Chinese celadon finds; reef protection in the Gulf of Mannar Biosphere Reserve.",
        "summary_ta": "காயல்பட்டினம் (மார்கோ போலோவின் காயில்), அகலாங்கு 8.57, நெட்டாங்கு 78.13, தூத்துக்குடி மாவட்டம் திருச்செந்தூர் வட்டம், மன்னார் வளைகுடாக் கரையில் தூத்துக்குடிக்குத் தெற்கே 30 கி.மீ., திருச்செந்தூருக்கு வடக்கே 10 கி.மீ.; புன்னக்காயலில் தாமிரபரணி முகத்துவாரத்தில் கொற்கை, பழைய காயல் துறைமுகங்களின் வாரிசு; பிற்காலப் பாண்டியரின் முதன்மைத் துறைமுகம், அரபு வணிகரும் மரைக்காயர், லெப்பை முஸ்லிம்களும் குடியேறிய ஊர், தமிழகக் கரையின் தொன்மையான பள்ளிவாசல்கள்; பவழ மணி, முத்து-பவழ வணிக மையம்.",
        "sources": [
            "Marco Polo, Description of the World (Cail)",
            "Tamil Nadu State Department of Archaeology, Korkai excavations",
            "Tinnevelly District Gazetteer (Pate, 1917)"
        ],
        "file": "place-kayalpattinam-ancient-pandya-coral-haven.md",
    },
    {
        "slug": "text-sangam-pattinappalai-and-maduraikkanji-on-coral-divers-and-gemstone-bazaars",
        "category": "text",
        "name_en": "Sangam Pattinappalai & Maduraikkanji on Coral, Divers and Gemstone Bazaars",
        "name_ta": "பட்டினப்பாலையும் மதுரைக்காஞ்சியும்: பவழம், கடல் மூழ்குநர், மணிக்கடைவீதிகள்",
        "era": "Sangam Era",
        "year_start": -100,
        "year_end": 250,
        "thinai": "Neithal",
        "summary_en": "Two Pattuppattu idylls as witnesses to the Tamil coral and gem trade: Kadiyalur Uruthirankannanar's Pattinappalai on Karikal Valavan's Puhar, whose catalogue (lines 185-193) pairs then-kadal muthu and kuna-kadal tukir - pearls of the southern sea and coral of the eastern sea - with horses by sea, pepper by land, northern gems and gold, western sandal and akil, Ganges and Kaveri wealth, food of Eelam and goods of Kalakam, and tiger-seal customs; Mankudi Marudanar's 782-line Maduraikkanchi on Neduncheliyan's Madurai and the Korkai pearl sea, paradavar divers and valampuri chank, and the naalangadi day and allangadi night markets of gem, pearl and gold appraisers; Silappadikaram's Madurai jewellers' street with coral; coral-lip (pavazha vaai) imagery.",
        "summary_ta": "பவழ, மணி வணிகத்துக்குச் சான்றான இரு பத்துப்பாட்டு நூல்கள்: கடியலூர் உருத்திரங்கண்ணனாரின் பட்டினப்பாலையில் கரிகாலனின் புகாரில் 'தென்கடல் முத்தும் குணகடல் துகிரும்' என முத்தும் பவழமும், நீரின் வந்த புரவி, காலின் வந்த கறி, வடமலை மணி, குடமலை ஆரம், ஈழத்து உணவு, காழகத்து ஆக்கம்; மாங்குடி மருதனாரின் மதுரைக்காஞ்சியில் நெடுஞ்செழியனின் மதுரை, கொற்கை முத்துக்கடல், பரதவர் மூழ்குநர், வலம்புரிச் சங்கு, நாளங்காடி, அல்லங்காடி மணி, முத்து, பொன் வணிகர்; சிலப்பதிகார மதுரை மணிக்கடைவீதியில் பவழம்; பவழ வாய் உவமை.",
        "sources": [
            "Pattuppattu, ed. U. V. Swaminatha Iyer, with Naccinarkkiniyar's commentary",
            "J. V. Chelliah, Pattupattu: Ten Tamil Idylls (1946)",
            "Silappadikaram, Madurai Kandam, Oor-kaan kaathai"
        ],
        "file": "text-sangam-pattinappalai-and-maduraikkanji-on-coral-divers-and-gemstone-bazaars.md",
    },
]

T1 = "technology-shallow-reef-coral-branch-dredging-and-rotary-wheel-abrading"
T2 = "technology-gemstone-drill-axial-perforation-and-buff-polishing-on-wood-laps"
A1 = "artifact-tubular-cylindrical-scarlet-pavazham-coral-beads-and-temple-necklaces"
A2 = "artifact-diamond-tipped-bow-drills-and-emery-charged-copper-lapidary-wheels"
C1 = "concept-calcite-aragonite-microcrystalline-hardness-and-polishing-abrasion-physics"
C2 = "concept-kayalpattinam-gulf-of-mannar-fringing-coral-reef-and-estuarine-terroir"
C3 = "concept-sangam-porunai-mouth-neithal-trade-and-west-asian-maritime-exchange-lore"
I1 = "institution-kayalpattinam-traditional-coral-bead-makers-guilds-and-maritime-mandis"
P1 = "place-kayalpattinam-ancient-pandya-coral-haven"
X1 = "text-sangam-pattinappalai-and-maduraikkanji-on-coral-divers-and-gemstone-bazaars"

# (source, relation, target, layer, era, description, evidence)
EDGES = [
    (T1, "precedes", T2, "material_culture", "Early Historic to Modern Era",
     "Wheel-shaped coral blanks pass to bow-drill perforation before final wood-lap polish", "Lapidary Ethnography"),
    (T1, "uses", A2, "material_culture", "Early Historic to Modern Era",
     "Branch segments are sawn and shaped on emery-charged copper and lac-emery wheels", "Lapidary Ethnography"),
    (T2, "uses", A2, "material_culture", "Early Historic to Modern Era",
     "Axial bores are cut with diamond-tipped and emery-fed iron bow drills", "Gorelick and Gwinnett Microscopy"),
    (T2, "produces", A1, "material_culture", "Early Historic to Modern Era",
     "Two-sided drilling, wood-lap polish and silk stringing yield tube beads and pavazha malai", "Field Documentation"),
    (T1, "produces", A1, "material_culture", "Early Historic to Modern Era",
     "Graded scarlet Corallium segments become tube, barrel and round bead blanks", "Field Documentation"),
    (C1, "explains", T1, "knowledge", "Modern Era",
     "Low calcite-aragonite hardness and heat-sensitive pigment demand wet, light grinding", "Mineralogy Literature"),
    (C1, "explains", T2, "knowledge", "Modern Era",
     "Brittle fracture explains two-sided drilling; three-body abrasion explains soft wood laps", "Tribology Literature"),
    (C1, "explains", A1, "knowledge", "Modern Era",
     "Dense high-Mg calcite takes glassy polish; acid sensitivity governs care and testing", "Gemmological Literature"),
    (C2, "shapes", T1, "ecology", "Holocene to Modern Era",
     "Shallow 0.5-6 m Gulf of Mannar fringing and patch reefs set the wading, diving and dredging methods", "Reef Surveys"),
    (C2, "located_in", P1, "geography", "Holocene to Modern Era",
     "The reef and Tamirabarani estuarine terroir is that of the Kayalpattinam-Punnakayal coast", "District Gazetteer"),
    (C3, "distributes", A1, "economy", "Sangam to 1600 CE",
     "West Asian ships brought rough Mediterranean coral east; Kayal beads went to Sri Lanka and Southeast Asia", "Historical Analysis"),
    (C3, "contextualizes", I1, "history", "Sangam to 1600 CE",
     "Arab settlement, Marakkayar origins and the horse-pearl-coral trade frame Kayal's merchant houses", "Historical Analysis"),
    (C3, "associated_with", P1, "history", "Sangam to 1600 CE",
     "The port moved from Korkai to Palayakayal and Kayal, Marco Polo's Cail", "Historical Record"),
    (I1, "located_in", P1, "geography", "9th Century to Modern Era",
     "Marakkayar merchant houses, artisan streets and the harbour mandi operate at Kayalpattinam", "Community Histories"),
    (I1, "organizes", T2, "economy", "9th Century to Modern Era",
     "Merchants commission drillers and polishers on yield-based kooli for weighed rough coral", "Ethnographic Reconstruction"),
    (I1, "trades", A1, "economy", "9th Century to Modern Era",
     "Finished coral strands are sold by finger-sign bargaining in the harbour mandi and exported", "Ethnographic Reconstruction"),
    (T1, "located_in", P1, "geography", "Sangam to 2001",
     "Reef gathering on the Tuticorin island group and coral shaping at the Kayal workshops", "Field Documentation"),
    (X1, "documents", C3, "literary", "Sangam Era",
     "Pattinappalai's 'then-kadal muthu, kuna-kadal tukir' catalogue records the pearl-coral exchange", "Literary Analysis"),
    (X1, "documents", A1, "literary", "Sangam Era",
     "Sangam tukir and pavazham imagery and Madurai gem bazaars attest red coral as a valued gem", "Literary Analysis"),
    (X1, "associated_with", P1, "literary", "Sangam Era",
     "Maduraikkanchi's Korkai pearl sea and paradavar divers belong to the Porunai coast of Kayal", "Literary Analysis"),
    (P1, "associated_with", "place-kayalpatnam-ancient-pandya-pearl-fishery-haven", "geography", "Sangam to Modern Era",
     "Same town: coral-craft node complements the pearl-fishery node", "District Gazetteer"),
    (C2, "associated_with", "place-pamban-ancient-coral-reef-haven-and-marine-gem-center", "ecology", "Holocene to Modern Era",
     "Both lie on the Gulf of Mannar reef island chain from Pamban to Thoothukudi", "Reef Surveys"),
]


def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text}, timeout=120)
    resp.raise_for_status()
    emb = resp.json()["embedding"]
    if len(emb) != 1024:
        raise ValueError(f"Expected 1024-dim embedding, got {len(emb)}")
    return emb


def load_content(d: dict) -> str:
    path = os.path.join(DOSSIER_DIR, category_dir(d["category"]), d["file"])
    with open(path, encoding="utf-8") as f:
        return f.read()


def main():
    print("=== Phase 1: Load Markdown Dossiers ===")
    for d in DOSSIERS:
        d["content"] = load_content(d)
        print(f"Loaded dossier: {d['file']} ({len(d['content'])} chars)")

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    print("=== Phase 2: Lore Nodes Upsert ===")
    for d in DOSSIERS:
        props = {"category": d["category"], "canonical_file": d["file"],
                 "batch": 77, "corpus": 2}
        if d["category"] == "place":
            props.update({"lat": 8.5700, "lng": 78.1300,
                          "region": "Neithal, Gulf of Mannar / Tamirabarani Estuary, Thoothukudi District"})
        cur.execute("""
            INSERT INTO lore_nodes (slug, node_type, name_en, name_ta, era, year_start, year_end, thinai, summary_en, summary_ta, sources, layer, properties)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (slug) DO UPDATE SET
                node_type = EXCLUDED.node_type,
                name_en = EXCLUDED.name_en,
                name_ta = EXCLUDED.name_ta,
                era = EXCLUDED.era,
                year_start = EXCLUDED.year_start,
                year_end = EXCLUDED.year_end,
                thinai = EXCLUDED.thinai,
                summary_en = EXCLUDED.summary_en,
                summary_ta = EXCLUDED.summary_ta,
                sources = EXCLUDED.sources,
                layer = EXCLUDED.layer,
                properties = EXCLUDED.properties;
        """, (
            d["slug"], d["category"], d["name_en"], d["name_ta"], d["era"],
            d["year_start"], d["year_end"], d["thinai"], d["summary_en"],
            d["summary_ta"], d["sources"], "material_culture", json.dumps(props)
        ))
        print(f"Upserted node: {d['slug']}")
    conn.commit()

    print("=== Phase 3: Lore Edges Insert ===")
    for src, rel, tgt, layer, era, desc, ev in EDGES:
        cur.execute("""
            SELECT 1 FROM lore_edges
            WHERE source_slug = %s AND relation_type = %s AND target_slug = %s
        """, (src, rel, tgt))
        if cur.fetchone() is None:
            cur.execute("""
                INSERT INTO lore_edges (source_slug, relation_type, target_slug, layer, era, description, evidence_source)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (src, rel, tgt, layer, era, desc, ev))
            print(f"Inserted edge: {src} -> {tgt} ({rel})")
        else:
            print(f"Edge exists: {src} -> {tgt} ({rel})")
    conn.commit()

    print("=== Phase 4: RAG Chunks Embedding ===")
    for d in DOSSIERS:
        slug = d["slug"]
        source_ref = d["sources"][0] if d["sources"] else "Oral Tradition"
        cur.execute("DELETE FROM rag_chunks WHERE node_slug = %s", (slug,))

        text_en = d["summary_en"] + " " + d["content"][:800]
        cur.execute("""
            INSERT INTO rag_chunks (node_slug, shelf, language, title, content, source_ref, embedding)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (slug, d["category"], "en", d["name_en"] + " (Overview)", text_en, source_ref, get_embedding(text_en)))

        text_ta = d["summary_ta"] + " " + d["name_ta"]
        cur.execute("""
            INSERT INTO rag_chunks (node_slug, shelf, language, title, content, source_ref, embedding)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (slug, d["category"], "ta", d["name_ta"] + " (கண்ணோட்டம்)", text_ta, source_ref, get_embedding(text_ta)))
        print(f"Embedded 2 chunks for: {slug}")
    conn.commit()

    cur.close()
    conn.close()
    print(f"=== Harvester Complete: {len(DOSSIERS)} nodes, {len(EDGES)} edges, {2 * len(DOSSIERS)} chunks ===")


if __name__ == "__main__":
    main()
