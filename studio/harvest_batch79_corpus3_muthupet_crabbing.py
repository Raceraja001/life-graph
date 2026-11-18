#!/usr/bin/env python3
"""
Harvester: Batch 79 Corpus 3 - Ancient Tamil Muthupet Mangrove Estuarine Mud Crab (Nandu)
Bamboo Wicker Trap (Nandu Koodu) Weaving, Staking & Tidal Creek Ecology

The Markdown dossiers in moolam-chronicles/knowledge are canonical; this script reads them
(it does not rewrite them), upserts lore nodes, connects edges and embeds dual EN/TA RAG chunks.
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
    "archaeology": "archaeology",
    "history": "history",
    "science": "science",
}


def category_dir(category: str) -> str:
    return CATEGORY_DIRS.get(category, category + "s")


LAT, LNG = 10.4000, 79.5100
LOCATION = "place-muthupet-ancient-cholanadu-mangrove-haven"
BATCH = "batch79-corpus3"

ORAL = "Oral Testimony of Muthupet Lagoon Mud-Crab Catchers and Bamboo Pot Weavers"
FOREST = "Tamil Nadu Forest Department and MSSRF Literature on Muthupet Mangrove Restoration (fishbone canals, Joint Mangrove Management)"
GAZETTEER = "Tanjore District Manual and Gazetteer (T. Venkasami Rao 1883; F. R. Hemingway 1906)"
CMFRI = "CMFRI, MPEDA and RGCA Technical Literature on Scylla Mud Crab Fishery, Fattening and Live Export"
SCIENCE = "Crustacean Chemical Ecology and Trap-Fishery Science Literature (aesthetasc olfaction, plume tracking, pot entrance geometry)"
SANGAM = "Sangam Anthologies: Kurunthokai, Ainkurunuru, Natrinai and Pattinappalai (U. V. Swaminatha Iyer editions and commentaries)"

DOSSIERS = [
    {
        "slug": "technology-split-bamboo-slat-steeping-and-inverted-funnel-crab-pot-weaving",
        "category": "technology",
        "name_en": "Split-Bamboo Slat Steeping & Inverted-Funnel Crab Pot Weaving (Muthupet Nandu Koodu)",
        "name_ta": "முத்துப்பேட்டை நண்டுக் கூடு: பிளந்த மூங்கில் சட்டங்களை ஊறவைத்து உள்நோக்கிய புனல் வாய் கொண்ட நண்டுக் கூடு பின்னுதல்",
        "era": "Medieval Era to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "Neithal",
        "summary_en": "Making the Muthupet nandu koodu bamboo crab trap: two- to three-year Bambusa bambos culms felled in the dry season, cut with a billhook, split into slats (sattam) keeping the silica-rich outer skin and thin weavers (pinnal izhai), steeped two to six weeks in pond or creek water to leach starch against powder-post beetles and smoked over the hearth; ribs set in a woven base and paired-twined into a cylindrical urulai koodu or flat thattai koodu with 2-3 cm mesh and bamboo hoops; one or two inward-pointing non-return funnels (vaai) tapering to a 6-9 cm throat (thondai) of free sharpened slat tips raised above the floor; a palmyra-strip bait pocket for fermented trash fish, ballast stones, hinged lid and tie cord.",
        "summary_ta": "முத்துப்பேட்டை நண்டுக் கூடு செய்தல்: வறண்ட பருவத்தில் வெட்டிய இரண்டு மூன்று ஆண்டு மூங்கிலை அரிவாளால் பிளந்து, வெளித்தோல் கொண்ட சட்டங்களும் மெல்லிய பின்னல் இழைகளும் எடுத்து, குளத்து அல்லது ஓடை நீரில் இரண்டு முதல் ஆறு வாரம் ஊறவைத்துப் புகையிட்டு, உருளைக் கூடு அல்லது தட்டைக் கூடாக இரட்டைப் பின்னலில் பின்னுதல்; உள்நோக்கிக் குறுகும் புனல் வாய், கூர்மையான சட்ட முனைகளுடன் தொண்டை, பனையோலை இரைப் பை, எடைக் கல், மூடி, கயிறு.",
        "sources": [ORAL, SCIENCE, CMFRI],
    },
    {
        "slug": "technology-intertidal-mudflat-staking-nocturnal-ebb-tide-hauling-and-claw-binding",
        "category": "technology",
        "name_en": "Intertidal Mudflat Staking, Nocturnal Ebb-Tide Hauling & Claw Binding (Muthupet Mud Crab)",
        "name_ta": "முத்துப்பேட்டை சேத்து நண்டு: சேற்றுத் திடலில் கூடு நட்டு, இரவு வற்றுப் பெருக்கில் கூடு இழுத்து, நண்டுக் கால் கட்டுதல்",
        "era": "Medieval Era to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "Neithal",
        "summary_en": "Working the pots through a tide cycle at Muthupet: reading the small semi-diurnal Palk Strait tide, dark amavasai nights and post-monsoon season; setting baited pots on soft creek margins below Avicennia pneumatophores with funnels across the current, each tied to a 1.2-2 m stake driven into the mud or to a mangrove root; wading out on the night ebb by palm-leaf torch or head torch to haul, empty into creels and re-bait; probing burrows (valai) with an iron hook rod; binding the chelipeds of live Scylla serrata and S. olivacea with palmyra leaf strip or coir, keeping them moist and shaded for live export, and grading meat crabs, soft water crabs and egg-bearing females.",
        "summary_ta": "முத்துப்பேட்டையில் ஒரு ஓத சுழற்சியில் நண்டுக் கூடு வேலை: பாக் நீரிணையின் சிறிய ஓதம், அமாவாசை இருள் இரவுகள், மழைக்குப் பிந்தைய பருவம் அறிதல்; வெண்கண்டல் சுவாச வேர்களுக்குக் கீழே ஓடைக் கரைச் சேற்றில் இரை வைத்த கூடுகளை நீரோட்டத்துக்குக் குறுக்கே வைத்துக் குச்சியில் அல்லது வேரில் கட்டுதல்; இரவு வற்றில் தீப்பந்தம் அல்லது தலை விளக்குடன் இறங்கிக் கூடு இழுத்தல்; இரும்புக் கொக்கியால் வளை நண்டு பிடித்தல்; பனையோலைக் கீற்றால் சேத்து நண்டின் கொடுக்குகளைக் கட்டி உயிருடன் ஏற்றுமதிக்கு அனுப்புதல்.",
        "sources": [ORAL, CMFRI, FOREST],
    },
    {
        "slug": "artifact-woven-bamboo-nandu-koodu-crab-pots-and-palm-leaf-tie-cords",
        "category": "artifact",
        "name_en": "Woven Bamboo Nandu Koodu Crab Pots & Palm-Leaf Tie Cords (Muthupet)",
        "name_ta": "முத்துப்பேட்டை மூங்கில் நண்டுக் கூடுகள் மற்றும் பனையோலைக் கட்டுக் கயிறுகள்",
        "era": "Medieval Era to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "Neithal",
        "summary_en": "The finished Muthupet crab pot as an object: forms urulai koodu barrel pot, thattai koodu flat box pot with two opposed funnels, kumbal koodu top-entry cone and lidded nandu koodai holding basket; parts ribs, weavers, hoops, funnel and throat, bait pocket, ballast, toggle lid, tie cord and owner's marker; cords of palmyra leaf strip (panai olai), twisted palmyra stalk fibre (panai naar) and coconut coir, now nylon; a two-to-four-season life with verandah repairs; signs of a well-made pot; and comparison with Pulicat, Pichavaram, Kerala njandu koodu and Sundarbans bamboo crab traps.",
        "summary_ta": "முத்துப்பேட்டை நண்டுக் கூடு ஒரு பொருளாக: உருளைக் கூடு, இரு புனல் வாய் கொண்ட தட்டைக் கூடு, கும்பல் கூடு, மூடியுடன் நண்டுக் கூடை; சட்டங்கள், பின்னல் இழைகள், வளையங்கள், புனல், தொண்டை, இரைப் பை, எடைக் கல், மூடி, கயிறு, அடையாளக் குறி; பனையோலைக் கீற்று, பனை நார், தென்னை நார்க் கயிறு, இன்று நைலான்; இரண்டு முதல் நான்கு பருவ ஆயுள், திண்ணையில் பழுது பார்த்தல்.",
        "sources": [ORAL, CMFRI],
    },
    {
        "slug": "artifact-mangrove-stilt-root-stakes-iron-probing-rods-and-woven-creels",
        "category": "artifact",
        "name_en": "Mangrove Stilt-Root Stakes, Iron Probing Rods & Woven Creels (Muthupet Crabber's Kit)",
        "name_ta": "முத்துப்பேட்டை நண்டு பிடிப்பவரின் கருவிகள்: அலையாத்தி முட்டு வேர்க் குச்சிகள், இரும்புக் கொக்கிக் கம்பிகள், பின்னிய கூடைகள்",
        "era": "Medieval Era to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "Neithal",
        "summary_en": "The Muthupet crabber's kit: 1.2-2 m pointed anchoring stakes (kuchchi) once cut from Rhizophora prop roots and Avicennia or Excoecaria poles, now casuarina, bamboo or iron since mangrove cutting is banned in the reserve forest (Avicennia has pneumatophores, not stilt roots); the blacksmith-forged iron hook probing rod (nandu kambi, irumbu kokki) for drawing crabs from burrows; narrow-mouthed bamboo and palmyra creels (koodai) and staked holding cages; earthen bait pots fermenting trash fish one to three days and palmyra or net bait bags; the poled flat-bottomed vallam canoe, knife, binding strips and torches.",
        "summary_ta": "முத்துப்பேட்டை நண்டு பிடிப்பவரின் கருவிகள்: முன்பு சுரபுன்னை முட்டு வேர், கண்டல், தில்லைக் கம்புகளிலிருந்து, இன்று சவுக்கு, மூங்கில், இரும்பிலிருந்து செய்த கூர் நுனிக் குச்சிகள்; கொல்லர் அடித்த இரும்புக் கொக்கி நண்டுக் கம்பி; குறுகிய வாய் மூங்கில், பனையோலைக் கூடைகள், நண்டு சேமிக்கும் கூண்டுகள்; கழிவு மீனைப் புளிக்கவைக்கும் மண் இரைப் பானை, இரைப் பை; வள்ளம், கத்தி, கட்டு கீற்றுகள், விளக்கு.",
        "sources": [ORAL, FOREST, CMFRI],
    },
    {
        "slug": "concept-crustacean-chemosensory-foraging-and-non-return-funnel-geometry-hydrodynamics",
        "category": "concept",
        "name_en": "Crustacean Chemosensory Foraging & Non-Return Funnel Geometry Hydrodynamics",
        "name_ta": "நண்டின் வேதி உணர்வு இரை தேடல் மற்றும் திரும்பா புனல் வாய் வடிவியல், நீரியக்கவியல்",
        "era": "Medieval Era to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "Neithal",
        "summary_en": "Science of why the bamboo crab pot works: nocturnal scavenging Scylla mud crabs smell with aesthetasc hairs on flicking antennules and taste with chemoreceptors on leg dactyls; attractants are free amino acids (glycine, taurine, glutamate), betaine and nucleotides such as AMP, released faster by one- or two-day fermented bait than fresh fish while putrid bait repels; crabs track patchy turbulent odour plumes by chemotaxis plus upstream rheotaxis; the non-return funnel works by asymmetry, a sloping outer ramp, a narrow throat raised above the floor and springy inward slat tips acting as a one-way valve, with throat size trading entry against escape; open mesh lowers drag, wake concentrates odour, ballast resists rolling, and gear saturation limits soak time.",
        "summary_ta": "மூங்கில் நண்டுக் கூடு ஏன் வேலை செய்கிறது: இரவில் இரை தேடும் சேத்து நண்டு உணர்கொம்பு முடிகளால் மணம் அறிந்து கால் நுனிகளால் சுவை அறிகிறது; அமினோ அமிலங்கள், பீட்டெயின், நியூக்ளியோடைடுகள் ஈர்க்கின்றன; புளித்த இரை வேகமாக மணம் வெளியிடுகிறது; நீரோட்டத்துக்கு எதிராக மணச் சுவட்டைப் பின்தொடர்கிறது; சாய்வான வெளிப்புனல், தரைக்கு மேல் உயர்த்திய குறுகிய தொண்டை, உள்நோக்கிய கூர் முனைகள் ஒருவழி வால்வாக; திறந்த கண்ணி, எடைக் கல், நீர் இழுவை.",
        "sources": [SCIENCE, CMFRI, ORAL],
    },
    {
        "slug": "concept-muthupet-lagoon-rhizophora-mangrove-maze-and-hypersaline-mudflat-terroir",
        "category": "concept",
        "name_en": "Muthupet Lagoon Rhizophora Mangrove Maze & Hypersaline Mudflat Terroir",
        "name_ta": "முத்துப்பேட்டை காயல் அலையாத்திக் காட்டுப் புதிர்வழி ஓடைகள் மற்றும் மிகு உப்புச் சேற்றுத் திடல் சூழல்",
        "era": "Holocene to Modern Era",
        "year_start": -5000,
        "year_end": 2026,
        "thinai": "Neithal",
        "summary_en": "Ecology behind the Muthupet crab fishery: a shallow lagoon at the Kaveri delta tail fed by the Paminiyar, Koraiyar, Kilaithangiyar, Marakkakoraiyar and Valavanar and opening to the Palk Strait, about 6,800 ha of wetland in the Great Vedaranyam Swamp Ramsar complex; over 90 per cent Avicennia marina with pneumatophores, scarce and replanted Rhizophora mucronata with stilt roots, Excoecaria and Suaeda; a maze of tidal creeks; summer hypersalinity above seawater killing Avicennia and pushing crabs to deeper creeks, monsoon freshening; anoxic sulphidic creek mud and detritus food web; MSSRF fishbone canal restoration and Joint Mangrove Management; tsunami 2004 and Cyclone Gaja 2018.",
        "summary_ta": "முத்துப்பேட்டை நண்டுப் பிடிப்பின் சூழலியல்: பாமணியாறு, கோரையாறு, கிளைதாங்கியாறு உள்ளிட்ட காவிரிக் கிளைகள் வந்து சேரும், பாக் நீரிணைக்குத் திறக்கும் ஆழமற்ற காயல்; பெரும்பாலும் வெண்கண்டல் சுவாச வேர்களுடன், குறைவான சுரபுன்னை முட்டு வேர்களுடன்; நூற்றுக்கணக்கான ஓத ஓடைகள்; கோடையில் கடல் நீரை விட அதிக உப்பு, மழைக்காலத்தில் நன்னீர்; மீன்முள் வடிவக் கால்வாய் மீட்பு, கூட்டு அலையாத்தி மேலாண்மை; சுனாமி, கஜா புயல்.",
        "sources": [FOREST, GAZETTEER, ORAL],
    },
    {
        "slug": "concept-sangam-neithal-alaveri-estuarine-crabbing-lore-and-pattinaappalai-fishing-life",
        "category": "concept",
        "name_en": "Sangam Neithal Estuarine Crab Lore & Pattinappalai Fishing Life",
        "name_ta": "சங்க நெய்தல் கழிமுக அலவன், நண்டு மரபு மற்றும் பட்டினப்பாலை பரதவர் வாழ்வு",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Neithal",
        "summary_en": "Crab lore of the Neithal thinai of irangal lament: words alavan (shore crab, perhaps ghost or fiddler crab), kalavan (Marutham field crab) and nandu; motifs of the crab darting into its burrow, crab tracks on wet sand, crabs among punnai and thazhai roots as witnesses of the tryst, heron stalking crab, reddish legs on white sand; Pattinappalai's paratavar fishing quarter at Puhar with nets, boats and drying fish; the caution that no classical text describes crab traps or names Muthupet; and living folk belief that crabs fear the moon and walk on dark-night tides.",
        "summary_ta": "இரங்கல் உரிப்பொருள் கொண்ட நெய்தல் திணையின் நண்டு மரபு: அலவன், களவன், நண்டு சொற்கள்; வளைக்குள் ஓடும் நண்டு, ஈர மணலில் நண்டுச் சுவடு, புன்னை தாழை வேர்களிடையே களவுக்குச் சான்றாகும் நண்டு, நண்டைப் பார்க்கும் குருகு; பட்டினப்பாலையில் புகார் பரதவர் வலைகள், படகுகள், உலரும் மீன்; சங்க நூல்கள் நண்டுக் கூடுகளையோ முத்துப்பேட்டையையோ குறிப்பிடவில்லை; நிலவுக்கு அஞ்சி இருள் இரவில் நடக்கும் நண்டு என்ற நாட்டுப்புற நம்பிக்கை.",
        "sources": [SANGAM, ORAL],
    },
    {
        "slug": "institution-muthupet-traditional-estuarine-crab-catchers-guilds-and-lagoon-seafood-mandis",
        "category": "institution",
        "name_en": "Muthupet Traditional Estuarine Crab-Catchers' Guilds & Lagoon Seafood Mandis",
        "name_ta": "முத்துப்பேட்டை பாரம்பரிய கழிமுக நண்டு பிடிப்போர் குழுக்கள் மற்றும் காயல் கடலுணவுச் சந்தைகள்",
        "era": "Medieval Era to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "Neithal",
        "summary_en": "Organisation of Muthupet mud crabbing: Pattinavar, Sembadavar, Muslim fishing families, landless households and women crab gatherers; customary family creek rights and village panchayat dispute settlement; commission agents advancing tied credit and grading crabs at landing points; Muthupet, Adirampattinam, Thambikottai, Kodiakkarai and Vedaranyam landing centres and inland markets; live-crab export to Singapore, Malaysia and Hong Kong via Chennai and Tiruchirappalli airports under MPEDA norms, crab fattening, the RGCA mud crab hatchery at Thoduvai; Forest and Fisheries Departments, MSSRF and Joint Mangrove Management committees.",
        "summary_ta": "முத்துப்பேட்டை நண்டுப் பிடிப்பின் அமைப்பு: பட்டினவர், செம்படவர், இஸ்லாமிய மீனவக் குடும்பங்கள், நிலமற்றோர், நண்டு சேகரிக்கும் பெண்கள்; ஓடைப் பகுதிகளில் குடும்ப மரபு உரிமை, ஊர்ப் பஞ்சாயத்து; முன்பணம் தரும் கமிஷன் வியாபாரிகள், தரம் பிரித்தல்; முத்துப்பேட்டை, அதிராம்பட்டினம், கோடியக்கரை, வேதாரண்யம் இறங்குதளங்கள்; சென்னை, திருச்சி வழியாக உயிர் நண்டு ஏற்றுமதி; நண்டு கொழுக்கவைத்தல், தொடுவாய் நண்டுக் குஞ்சுப் பொரிப்பகம்; கூட்டு அலையாத்தி மேலாண்மைக் குழுக்கள்.",
        "sources": [ORAL, CMFRI, FOREST],
    },
    {
        "slug": "place-muthupet-ancient-cholanadu-mangrove-haven",
        "category": "place",
        "name_en": "Muthupet: Ancient Cholanadu Mangrove Haven of the Pamaniyar Estuary",
        "name_ta": "முத்துப்பேட்டை: பாமணியாற்றுக் கழிமுகத்தின் பண்டைய சோழநாட்டு அலையாத்திக் காடு",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Neithal",
        "summary_en": "Muthupet town (lat 10.4000, lng 79.5100), Thiruvarur district, at the southern tail of the Kaveri delta where the Paminiyar (Pamaniyar), Koraiyar and other distributaries enter the Muthupet lagoon and mangroves of the Great Vedaranyam Swamp opening to the Palk Strait, between Thiruthuraipoondi, Adirampattinam and Vedaranyam; Chola heartland, Marakkayar and Labbai seafaring traders, the Sheikh Dawood dargah, lime and salt; Muthupet Reserve Forest and the Point Calimere Ramsar site; mud crabbing, prawn, clam and salt livelihoods; the 2004 tsunami, Cyclone Gaja in 2018 and fishbone canal restoration.",
        "summary_ta": "முத்துப்பேட்டை (அட்சரேகை 10.4000, தீர்க்கரேகை 79.5100), திருவாரூர் மாவட்டம்: காவிரிப் படுகையின் தென் முனையில் பாமணியாறு, கோரையாறு கிளைகள் முத்துப்பேட்டை காயலிலும் பெரிய வேதாரண்யச் சதுப்பு நில அலையாத்திக் காட்டிலும் கலந்து பாக் நீரிணைக்குத் திறக்கும் இடம்; சோழ நாட்டு மையம், மரைக்காயர் வணிகர்கள், தர்கா, சுண்ணாம்பு, உப்பு; முத்துப்பேட்டை காப்புக்காடு; நண்டு, இறால், மட்டி பிடித்தல்; சுனாமி, கஜா புயல், மீட்பு.",
        "sources": [GAZETTEER, FOREST, ORAL],
    },
    {
        "slug": "text-sangam-kurunthokai-and-ainkurunuru-verses-on-estuarine-red-crabs-and-mangrove-creeks",
        "category": "text",
        "name_en": "Sangam Kurunthokai & Ainkurunuru Verses on Estuarine Crabs and Mangrove Creeks",
        "name_ta": "நண்டுகள், கழிமுக ஓடைகள் குறித்த சங்கக் குறுந்தொகை மற்றும் ஐங்குறுநூறு பாடல்கள்",
        "era": "Sangam Era",
        "year_start": -300,
        "year_end": 300,
        "thinai": "Neithal",
        "summary_en": "Source survey of crabs in classical Tamil: Kurunthokai's 401 short akam poems whose Neithal verses set shore crabs, herons, kazhi backwaters and kanal groves behind the heroine's waiting, with the witness motif of Kurunthokai 25; Ainkurunuru's Marutham hundred by Orampokiyar with the Kalavan pattu (poems 21-30) on the field crab and Ammuvanar's Neithal hundred; Natrinai, Akananuru and Pattinappalai shore images; red crabs as colour imagery of shore crabs, not mud crabs; and the limits: no crab pots, no Muthupet, no systematic mangrove names, paraphrase not quotation.",
        "summary_ta": "சங்க இலக்கியத்தில் நண்டு குறித்த ஆவண ஆய்வு: குறுந்தொகையின் 401 அகப்பாடல்களில் நெய்தல் பாடல்கள் அலவன், குருகு, கழி, கானல் பின்னணியில் தலைவியின் காத்திருப்பு; குறுந்தொகை 25 சான்று மரபு; ஐங்குறுநூற்றில் ஓரம்போகியாரின் மருதம் பகுதியில் களவன் பத்து, அம்மூவனாரின் நெய்தல் பகுதி; நற்றிணை, அகநானூறு, பட்டினப்பாலை; சங்க நூல்களில் நண்டுக் கூடோ முத்துப்பேட்டையோ இல்லை.",
        "sources": [SANGAM, "Kurunthokai (Ettuthokai anthology)", "Ainkurunuru (Ettuthokai anthology)", "Pattinappalai of Kadiyalur Uruthirangannanar (Pattuppattu)"],
    },
]

T_POT = "technology-split-bamboo-slat-steeping-and-inverted-funnel-crab-pot-weaving"
T_HAUL = "technology-intertidal-mudflat-staking-nocturnal-ebb-tide-hauling-and-claw-binding"
A_POT = "artifact-woven-bamboo-nandu-koodu-crab-pots-and-palm-leaf-tie-cords"
A_KIT = "artifact-mangrove-stilt-root-stakes-iron-probing-rods-and-woven-creels"
C_SCI = "concept-crustacean-chemosensory-foraging-and-non-return-funnel-geometry-hydrodynamics"
C_TERROIR = "concept-muthupet-lagoon-rhizophora-mangrove-maze-and-hypersaline-mudflat-terroir"
C_LORE = "concept-sangam-neithal-alaveri-estuarine-crabbing-lore-and-pattinaappalai-fishing-life"
I_GUILD = "institution-muthupet-traditional-estuarine-crab-catchers-guilds-and-lagoon-seafood-mandis"
P_MTP = "place-muthupet-ancient-cholanadu-mangrove-haven"
X_TXT = "text-sangam-kurunthokai-and-ainkurunuru-verses-on-estuarine-red-crabs-and-mangrove-creeks"
P_LIME = "place-muthupet-ancient-lagoon-seashell-calcination-and-chunnambu-kiln-haven"

EDGES = [
    [T_POT, "precedes", T_HAUL, "Steeped, woven and baited pots are carried out to be staked in the creeks"],
    [T_POT, "produces", A_POT, "Split-bamboo twining and inverted funnels make the nandu koodu"],
    [T_HAUL, "uses", A_POT, "Baited pots are staked on creek margins and hauled on the night ebb"],
    [T_HAUL, "uses", A_KIT, "Stakes, iron hook rods, creels, bait pots and binding strips equip the crabber"],
    [C_SCI, "explains", T_POT, "Funnel asymmetry, throat size and bamboo flexibility explain the pot's design"],
    [C_SCI, "explains", T_HAUL, "Chemosensory plume tracking explains fermented bait, tide timing and pot orientation"],
    [C_TERROIR, "shapes", T_HAUL, "Salinity seasons, creek mud and tides decide where and when pots are set"],
    [C_TERROIR, "shapes", A_KIT, "Mangrove roots and the reserve-forest cutting ban shape stake materials"],
    [C_TERROIR, "located_in", P_MTP, "The lagoon, creeks and hypersaline flats surround Muthupet"],
    [C_LORE, "contextualizes", I_GUILD, "Neithal fisher life frames the delta's crab-catching communities"],
    [C_LORE, "contextualizes", P_MTP, "The Neithal landscape of the poems is the landscape of the Muthupet coast"],
    [I_GUILD, "practices", T_HAUL, "Crabbing households hold creek rights and work the pots and burrows"],
    [I_GUILD, "practices", T_POT, "Older crabbers and basket makers weave and repair bamboo pots"],
    [I_GUILD, "trades", A_POT, "Agents, mandis and exporters buy the catch of the pots"],
    [I_GUILD, "located_in", P_MTP, "Landing points, agents and Joint Mangrove Management committees work around Muthupet"],
    [A_POT, "located_in", P_MTP, "Bamboo nandu koodu pots are set in Muthupet lagoon creeks"],
    [X_TXT, "informs", C_LORE, "Kurunthokai, Ainkurunuru and Pattinappalai supply the crab and fisher imagery"],
    [X_TXT, "mentions", C_TERROIR, "Kazhi backwaters and kanal groves are the poets' terms for estuarine creek country"],
    [P_MTP, "associated_with", P_LIME, "The same Muthupet lagoon supports shell-lime burning and mud crabbing"],
]

EDGE_LAYER = "material_culture"
EDGE_ERA = "Medieval Era to Modern Era"
EDGE_EVIDENCE = "Ethnographic and Literary Analysis"


def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    emb = resp.json()["embedding"]
    if len(emb) != 1024:
        raise ValueError(f"Expected 1024-dim embedding, got {len(emb)}")
    return emb


def load_dossier(d: dict) -> str:
    d["file"] = d["slug"] + ".md"
    path = os.path.join(DOSSIER_DIR, category_dir(d["category"]), d["file"])
    with open(path, encoding="utf-8") as f:
        return f.read()


def main():
    print("=== Phase 1: Load Canonical Markdown Dossiers ===")
    for d in DOSSIERS:
        d["content"] = load_dossier(d)
        print(f"Loaded dossier: {d['file']} ({len(d['content'])} chars)")

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    print("=== Phase 2: Lore Nodes Upsert ===")
    for d in DOSSIERS:
        props = json.dumps({"category": d["category"], "canonical_file": d["file"],
                            "lat": LAT, "lng": LNG,
                            "location": LOCATION,
                            "batch": BATCH})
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
            d["summary_ta"], d["sources"], "material_culture", props
        ))
        print(f"Upserted node: {d['slug']}")
    conn.commit()

    print("=== Phase 3: Lore Edges Insert ===")
    for src, rel, tgt, desc in EDGES:
        cur.execute("""
            SELECT 1 FROM lore_edges
            WHERE source_slug = %s AND relation_type = %s AND target_slug = %s
        """, (src, rel, tgt))
        if cur.fetchone() is None:
            cur.execute("""
                INSERT INTO lore_edges (source_slug, relation_type, target_slug, layer, era, description, evidence_source)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (src, rel, tgt, EDGE_LAYER, EDGE_ERA, desc, EDGE_EVIDENCE))
            print(f"Inserted edge: {src} -> {tgt} ({rel})")
        else:
            print(f"Edge exists: {src} -> {tgt} ({rel})")
    conn.commit()

    print("=== Phase 4: RAG Chunks Embedding ===")
    for d in DOSSIERS:
        slug = d["slug"]
        source_ref = d["sources"][0] if d["sources"] else "Oral Tradition"
        cur.execute("DELETE FROM rag_chunks WHERE node_slug = %s", (slug,))

        text_en = d["summary_en"] + " " + d["content"].strip()[:800]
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
    print(f"=== Harvester Complete! {len(DOSSIERS)} nodes, {len(EDGES)} edges, {2 * len(DOSSIERS)} chunks ===")


if __name__ == "__main__":
    main()
