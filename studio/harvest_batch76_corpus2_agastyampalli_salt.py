#!/usr/bin/env python3
"""
Harvester: Batch 76 Corpus 2 - Ancient Tamil Agastyampalli / Vedaranyam Marine Saltern
Solar Fractional Crystallization & Hard-Grain Salt Piling (Agastyampalli Alam).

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
        "slug": "technology-tidal-lagoon-intake-condenser-step-evaporation-and-crystallizer-sluicing",
        "category": "technology",
        "name_en": "Agastyampalli Tidal-Lagoon Intake, Condenser Step-Evaporation & Crystallizer Sluicing",
        "name_ta": "அகஸ்தியம்பள்ளி உப்பளக் கழிமுக நீர் உள்வாங்கல், படிநிலை ஆவியாக்கும் பாத்திகள் மற்றும் படிக்கப் பாத்தி மடை திறப்பு முறை",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Neithal",
        "summary_en": "Gravity-and-sun brine hydraulics of the Agastyampalli and Vedaranyam-Kodiakkarai (Point Calimere) salt pans: Palk Strait spring-tide and Great Vedaranyam Swamp lagoon water let in through a wooden madai sluice or lifted by picottah erram and swing basket into a storage reservoir, then moved by gravity through a ladder of clay-bunded condenser beds (aavi paathi, sevvi) from 3 deg Baume to about 25 deg Baume in a brine pit, read by pink colour and the floating-egg test and later the Baume hydrometer, before charging 5-10 cm of ripe brine into tamped crystallizer pans, topping up within 25-28.5 Be and draining kasappu neer bittern near 29 Be, harvested every 7-15 days through the Panguni-Aani dry season.",
        "summary_ta": "அகஸ்தியம்பள்ளி, வேதாரண்யம், கோடியக்கரை உப்பளங்களில் பாக் நீரிணை அமாவாசை-பௌர்ணமி ஓத நீரையும் வேதாரண்யப் பெருஞ்சதுப்புக் கழி நீரையும் மர மடை வழியாகவும் ஏற்றம், இறைவை மூலமும் தேக்கக் குட்டையில் சேர்த்து, களிமண் வரப்புகளால் பிரிந்த ஆவிப் பாத்திகளில் படிப்படியாக 3 முதல் 25 டிகிரி பாமே வரை அடர்த்தியாக்கி, முட்டை மிதக்கும் சோதனையாலும் பாமே மானியாலும் அளந்து, பழுத்த உப்பு நீரை உப்புப் பாத்தியில் விட்டு, 29 டிகிரியில் கசப்பு நீரை வடித்து, ஏழு முதல் பதினைந்து நாட்களுக்கு ஒருமுறை உப்பு அறுவடை செய்யும் முறை.",
        "sources": [
            "Madras District Gazetteers, Tanjore (Hemingway, 1906), Vedaranyam Salt Factories",
            "Salt Commissioner of India, Salt Manual",
            "Oral Testimony of Agastyampalli and Kodiakkarai Salt-Pan Workers"
        ],
        "file": "technology-tidal-lagoon-intake-condenser-step-evaporation-and-crystallizer-sluicing.md",
    },
    {
        "slug": "technology-hard-clay-bed-tamping-and-wooden-marakkal-salt-mound-stacking",
        "category": "technology",
        "name_en": "Agastyampalli Hard Clay-Bed Tamping & Wooden Marakkal Salt-Mound Stacking",
        "name_ta": "அகஸ்தியம்பள்ளி உப்புப் பாத்தி களிமண் தரை அடித்துக் கெட்டிப்படுத்தல் மற்றும் மரக்கால் அளவையுடன் உப்புக் குவியல் அடுக்கும் முறை",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Neithal",
        "summary_en": "Post-monsoon rebuilding of Agastyampalli crystallizer floors and storage of the crop: de-silting, brine-wetting and buffalo puddling of grey-blue marine clay, levelling with a dragged parambu board, rhythmic beating with wooden kottan tampers into a polished impermeable pad, and rolling first-crop adi uppu into a salt pavement; then raking, brine-washing and bund-side draining of the crust, headloading in palm baskets, public measuring by the wooden marakkal, padi and kalam with tally sticks, and building conical uppu kuvial / ambaaram salt mounds on rammed medai platforms at the angle of repose, crusted by dew and thatched with palmyra leaf against the north-east monsoon to age into dry pazhaya uppu.",
        "summary_ta": "அகஸ்தியம்பள்ளி உப்புப் பாத்தித் தரையை மழைக்குப் பின் சீரமைத்தல்: சேறு அகற்றி, உப்பு நீரில் நனைத்து, எருமைகளால் மிதித்துக் குழைத்து, பரம்புப் பலகையால் சமன் செய்து, மரக் கொட்டானால் தாளத்துடன் அடித்துக் கெட்டியான வழவழப்பான தரையாக்குதல்; பின் உப்பை வாரி, உப்பு நீரில் கழுவி, வரப்பில் வடித்து, ஓலைக் கூடையில் சுமந்து, மரக்கால், படி, கலம் அளவைகளால் பொதுவில் அளந்து, மேடையில் கூம்பு வடிவ உப்புக் குவியல் அமைத்து, வடகிழக்குப் பருவமழைக்கு முன் பனை ஓலையால் கூரை வேய்ந்து பழைய உப்பாக முதிரச் செய்தல்.",
        "sources": [
            "Oral Testimony of Agastyampalli Salt-Pan Workers and Alam Owners",
            "Madras Presidency Salt Department Administration Reports",
            "South Indian Inscriptions on Chola Measures (Marakkal, Kalam)"
        ],
        "file": "technology-hard-clay-bed-tamping-and-wooden-marakkal-salt-mound-stacking.md",
    },
    {
        "slug": "artifact-sun-crystallized-translucent-sea-salt-crystals-and-conical-salt-heaps",
        "category": "artifact",
        "name_en": "Agastyampalli Sun-Crystallized Translucent Sea-Salt Crystals & Conical Salt Heaps",
        "name_ta": "அகஸ்தியம்பள்ளி வெயிலில் படிந்த ஒளிபுகும் கடல் உப்புப் படிகங்கள் மற்றும் கூம்பு வடிவ உப்புக் குவியல்கள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Neithal",
        "summary_en": "The finished Vedaranyam-Agastyampalli kal uppu: coarse, hard, glassy translucent cubic halite hopper aggregates of 2-12 mm, about 95-98% sodium chloride, judged by thumbnail hardness, rattle-dry flow and clean non-bitter taste, graded as adi uppu floor salt, nalla / vellai uppu main grain, periya kal uppu large crystal for pickling and karuvaadu fish curing, podi uppu, mound-aged pazhaya uppu and bitter kasappu uppu; and the white conical uppu kuvial salt heaps on raised platforms, dressed to a 35-40 degree slope, crusted, palm-thatched in rows along the Vedaranyam-Kodiakkarai road, serving as store, drying kiln and assessable treasury.",
        "summary_ta": "வேதாரண்யம்-அகஸ்தியம்பள்ளி கல் உப்பு: 2 முதல் 12 மி.மீ. அளவுள்ள கடினமான, கண்ணாடி போல ஒளிபுகும் கனசதுர உப்புப் படிகங்கள், சுமார் 95-98% சோடியம் குளோரைடு; அடி உப்பு, நல்ல வெள்ளை உப்பு, ஊறுகாய் மற்றும் கருவாட்டுக்கான பெரிய கல் உப்பு, பொடி உப்பு, குவியலில் முதிர்ந்த பழைய உப்பு, கசப்பு உப்பு எனத் தரம் பிரித்தல்; மேடையில் கூம்பாக அமைத்து, பனை ஓலைக் கூரை வேய்ந்து வேதாரண்யம்-கோடியக்கரை சாலையோரம் வரிசையாக நிற்கும் வெள்ளை உப்புக் குவியல்கள்.",
        "sources": [
            "Bureau of Indian Standards, Specifications for Common Salt",
            "Oral Testimony of Agastyampalli Salt Merchants",
            "Sangam Neithal Poetry (Natrinai, Akananuru)"
        ],
        "file": "artifact-sun-crystallized-translucent-sea-salt-crystals-and-conical-salt-heaps.md",
    },
    {
        "slug": "artifact-wooden-salt-scraping-boards-and-bamboo-brine-transfer-shovels",
        "category": "artifact",
        "name_en": "Agastyampalli Wooden Salt-Scraping Boards (Parambu) & Bamboo Brine-Transfer Shovels",
        "name_ta": "அகஸ்தியம்பள்ளி மரப் பரம்பு உப்பு வாரும் பலகைகள் மற்றும் மூங்கில் உப்பு நீர் இறைக்கும் சாட்டுகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Neithal",
        "summary_en": "The iron-free hand tool kit of the Agastyampalli saltern: the parambu / uppu thadavai scraping board, a 60-90 cm palmyra, portia poovarasu or neem blade pegged and coir-lashed onto a 2-3 m bamboo or casuarina handle with diagonal struts, pushed and pulled from the bund to windrow salt without rust stains or cutting the tamped floor; the rope-dragged sattam levelling board and kottan tampers; two-person swing basket iraivai / saal, long-handled bamboo thoduppu scoop and picottah erram for lifting brine between beds; split-bamboo shovels; palm-leaf koodai baskets and kaavadi shoulder poles; and the thatched kottagai pan hut.",
        "summary_ta": "அகஸ்தியம்பள்ளி உப்பளத்தின் இரும்பில்லாக் கைக்கருவிகள்: பனை, பூவரசு அல்லது வேப்ப மரப் பலகையை மூங்கில் அல்லது சவுக்குக் கம்பில் மர ஆணியும் கயிறும் கொண்டு பொருத்திய பரம்பு / உப்புத் தடவை; வரப்பில் நின்று தள்ளியும் இழுத்தும் உப்பை வாருதல்; சமன் செய்யும் சட்டம், கொட்டான்; இருவர் ஆட்டும் இறைவை, சால், மூங்கில் தொடுப்பு, ஏற்றம் கொண்டு உப்பு நீர் இறைத்தல்; மூங்கில் சாட்டுகள், ஓலைக் கூடைகள், காவடி, கொட்டகை.",
        "sources": [
            "Field Observation of Agastyampalli and Kodiakkarai Salt-Pan Workers",
            "Ethnographic Studies of Tamil Nadu Salt-Pan Labour",
            "Madras District Gazetteers, Tanjore"
        ],
        "file": "artifact-wooden-salt-scraping-boards-and-bamboo-brine-transfer-shovels.md",
    },
    {
        "slug": "concept-fractional-halite-precipitation-gypsum-separation-and-bitterns-drainage-chemistry",
        "category": "concept",
        "name_en": "Fractional Halite Precipitation, Gypsum Separation & Bitterns-Drainage Chemistry of the Agastyampalli Alam",
        "name_ta": "அகஸ்தியம்பள்ளி உப்பளத்தின் படிநிலை உப்புப் படிகமாதல், ஜிப்சம் பிரிப்பு மற்றும் கசப்பு நீர் வடிகால் வேதியியல்",
        "era": "Modern Scientific Interpretation of Ancient Practice",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Neithal",
        "summary_en": "Physical chemistry behind Agastyampalli solar salt: seawater ion composition, the Baume scale (145 - 145/SG) and the Usiglio deposition sequence in which iron oxides and calcium carbonate settle to about 10 Be, gypsum CaSO4.2H2O drops out between about 12 and 25 Be on the condenser floors, halite NaCl crystallizes as floating hopper cubes in the 25.7-28.5 Be window yielding 95-98% pure grain, and magnesium sulphate, magnesium chloride, kainite and carnallite bitterns above 29 Be make salt bitter and hygroscopic below its 75% critical humidity, so bittern is drained on time; with Dunaliella and Artemia pink brine, saturated-brine washing, and modern gypsum, bromine and potash recovery.",
        "summary_ta": "அகஸ்தியம்பள்ளி சூரிய உப்பின் வேதியியல்: கடல் நீர் அயனிகள், பாமே அளவுகோல், உசிக்லியோ படிவு வரிசை; சுமார் 10 டிகிரி வரை இரும்பு, சுண்ணாம்புக் கார்பனேட் படிதல், 12 முதல் 25 டிகிரி வரை ஆவிப் பாத்தியில் ஜிப்சம் படிதல், 25.7 முதல் 28.5 டிகிரி இடையே மிதக்கும் கனசதுர உப்புப் படிகங்களாக 95-98% தூய சோடியம் குளோரைடு, 29 டிகிரிக்கு மேல் மக்னீசியம் சல்பேட், குளோரைடு கசப்பு நீர் உப்பைக் கசக்கவும் ஈரம் உறிஞ்சவும் செய்வதால் உரிய நேரத்தில் வடித்தல்; இளஞ்சிவப்பு ஆல்கா, ஆர்ட்டீமியா, உப்பு நீர்க் கழுவல்.",
        "sources": [
            "Usiglio (1849), Order of Salt Deposition from Evaporating Seawater",
            "CSMCRI Bhavnagar Publications on Solar Salt and Bittern Utilization",
            "Salt Commissioner of India Technical Guides"
        ],
        "file": "concept-fractional-halite-precipitation-gypsum-separation-and-bitterns-drainage-chemistry.md",
    },
    {
        "slug": "concept-agastyampalli-vedaranyam-coastal-lagoon-wind-regime-and-tidal-swamp-terroir",
        "category": "concept",
        "name_en": "Agastyampalli-Vedaranyam Coastal Lagoon, Wind Regime & Tidal-Swamp Terroir",
        "name_ta": "அகஸ்தியம்பள்ளி–வேதாரண்யம் கடற்கரைக் கழி, காற்றுப் பருவ இயல்பு மற்றும் உப்பங்கழிச் சதுப்புநில மண்வளம்",
        "era": "Holocene to Modern Era",
        "year_start": -5000,
        "year_end": 2026,
        "thinai": "Neithal",
        "summary_en": "Salt terroir of the south-eastern Kaveri delta corner where the Coromandel coast turns west at Point Calimere (Kodiakkarai) into the microtidal Palk Strait: Vedaranyam-Kodiakkarai beach ridges with sweet-water lens and dry evergreen blackbuck forest, the Great Vedaranyam Swamp and Muthupet lagoon mangroves and saltmarsh in the Point Calimere Ramsar site, pre-concentrated 4-8 Be lagoon brine, impermeable grey-blue marine clay, a north-east monsoon rain regime leaving a January-September dry season, 5-8 mm/day evaporation, hot kachaan westerly land winds and afternoon sea breezes, cyclone exposure from Nisha, Thane and Gaja to the 2004 tsunami, and flamingos feeding on Artemia in the condensers.",
        "summary_ta": "காவிரி கழிமுகத்தின் தென்கிழக்கு மூலையில் கோடியக்கரையில் கரை மேற்காகத் திரும்பி பாக் நீரிணையாகும் இடத்தின் உப்பு மண்வளம்: வேதாரண்யம்-கோடியக்கரை மணல் மேடுகள், நன்னீர், வெளிமான் காடு; வேதாரண்யப் பெருஞ்சதுப்பு, முத்துப்பேட்டை அலையாத்திக் காடுகள், ராம்சர் ஈரநிலம்; அடர்ந்த கழி உப்பு நீர், களிமண்; வடகிழக்குப் பருவமழை, ஜனவரி-செப்டம்பர் வறண்ட காலம், கச்சான் மேல் காற்று, கடல் காற்று; நிஷா, தானே, கஜா புயல்கள், 2004 சுனாமி; ஆவிப் பாத்திகளில் பூநாரைகள்.",
        "sources": [
            "Ramsar Information Sheet, Point Calimere Wildlife and Bird Sanctuary (2002)",
            "India Meteorological Department Climatological Normals, Nagapattinam",
            "Bombay Natural History Society Studies of Point Calimere Wetlands"
        ],
        "file": "concept-agastyampalli-vedaranyam-coastal-lagoon-wind-regime-and-tidal-swamp-terroir.md",
    },
    {
        "slug": "concept-sangam-umanar-salt-caravan-routes-and-chola-salt-toll-inscriptions",
        "category": "concept",
        "name_en": "Sangam Umanar Salt-Caravan Routes & Chola Salt-Toll Inscriptions of the Vedaranyam Coast",
        "name_ta": "சங்ககால உமணர் உப்பு வண்டித் தொடர் வழிகள் மற்றும் வேதாரண்யக் கரையின் சோழர் உப்புச் சுங்கக் கல்வெட்டுகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 1947,
        "thinai": "Neithal",
        "summary_en": "Distribution history of Vedaranyam-Agastyampalli salt: Umanar family bullock-cart caravans (umanar saathu) carrying white salt inland for paddy at the measure-for-measure parity of Akananuru 140, along reconstructed corridors north-west to Tiruthuraipoondi, Tiruvarur, Kumbakonam and Thanjavur, west via Muthupet, Pattukkottai and Aranthangi, up the Kaveri via Uraiyur, and by thoni boats from Kodiakkarai; Chola grants and levies on alam salt pans reckoned in kalam and marakkal, uppaayam dues, Vedaranyam Thirumaraikkadu temple endowments, sungam toll posts and Kulottunga I as sungam thavirtha Cholan, Ainnurruvar guilds, the British salt monopoly and Rajaji's 1930 Tiruchirappalli-to-Vedaranyam Salt Satyagraha.",
        "summary_ta": "வேதாரண்யம்-அகஸ்தியம்பள்ளி உப்பின் பரவல் வரலாறு: அகநானூறு 140 கூறும் 'நெல்லின் நேரே வெண்கல் உப்பு' விலைமாற்றுடன் உமணர் குடும்ப வண்டிச் சாத்துகள் திருத்துறைப்பூண்டி, திருவாரூர், கும்பகோணம், தஞ்சாவூர், முத்துப்பேட்டை, பட்டுக்கோட்டை, உறையூர் வழிகளிலும் கோடியக்கரைத் தோணிகளிலும் உப்பைக் கொண்டு சென்றது; கலம், மரக்கால் அளவில் உப்பளங்கள் மீதான சோழர் கொடைகள், வரிகள், திருமறைக்காடு கோயில், சுங்கம் தவிர்த்த சோழன் முதலாம் குலோத்துங்கன், ஐந்நூற்றுவர், ஆங்கில உப்பு ஏகபோகம், 1930 ராஜாஜியின் திருச்சி-வேதாரண்யம் உப்புச் சத்தியாகிரகம்.",
        "sources": [
            "Akananuru 140 and Sangam Neithal and Palai Poems on the Umanar",
            "South Indian Inscriptions and Annual Reports on Epigraphy, Vedaranyam Temple Records",
            "K. A. Nilakanta Sastri, The Colas"
        ],
        "file": "concept-sangam-umanar-salt-caravan-routes-and-chola-salt-toll-inscriptions.md",
    },
    {
        "slug": "institution-agastyampalli-traditional-salt-pan-owners-guilds-and-chola-alam-superintendents",
        "category": "institution",
        "name_en": "Agastyampalli Traditional Salt-Pan Owners' Guilds & Chola Alam Superintendents",
        "name_ta": "அகஸ்தியம்பள்ளி பாரம்பரிய உப்பள உரிமையாளர் சங்கங்கள் மற்றும் சோழர் கால அள மேற்பார்வையாளர்கள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Neithal",
        "summary_en": "Institutions governing the Agastyampalli salt pans: heritable alam udaiyaar pan rights sold and granted like paddy land; owners' collectives sharing the creek madai, reservoir water, channel dredging and bund repair and settling seepage disputes, later registered salt manufacturers' associations and workers' cooperatives; salt-pan worker gangs under headmen paid in marakkal of salt; Chola revenue officials and village sabha and nagaram assemblies measuring salt publicly at the mound with standard measures and recording dues on palm leaf and stone, here termed alam superintendents; Vedaranyeswarar temple endowments; Umanar and uppu vanigar merchants; the Madras Salt Department monopoly and today's Salt Commissioner and Tamil Nadu salt works.",
        "summary_ta": "அகஸ்தியம்பள்ளி உப்பளங்களை ஆண்ட அமைப்புகள்: விற்கவும் கொடையளிக்கவும் கூடிய அளவுடையார் உரிமைகள்; மடை, தேக்க நீர், கால்வாய் தூர்வாருதல், வரப்பு பழுது ஆகியவற்றைப் பகிர்ந்து பிணக்குகளைத் தீர்த்த உரிமையாளர் கூட்டமைப்புகள், பின்னர் உப்பு உற்பத்தியாளர் சங்கங்கள், தொழிலாளர் கூட்டுறவுகள்; மரக்கால் உப்பில் கூலி பெற்ற தொழிலாளர் குழுக்கள்; குவியலில் பொதுவில் உப்பை அளந்து ஓலையிலும் கல்லிலும் பதிவு செய்த சோழர் வரி அலுவலர், ஊர், சபை, நகரம்; வேதாரண்யேஸ்வரர் கோயில் கொடைகள்; உமணர், உப்பு வணிகர்; சென்னை உப்புத் துறை.",
        "sources": [
            "K. A. Nilakanta Sastri, The Colas; N. Karashima, South Indian History and Society",
            "Annual Reports on Epigraphy, Vedaranyam and Delta Temples",
            "Madras Salt Department Records and Salt Commissioner of India Reports"
        ],
        "file": "institution-agastyampalli-traditional-salt-pan-owners-guilds-and-chola-alam-superintendents.md",
    },
    {
        "slug": "place-agastyampalli-ancient-chola-salt-haven",
        "category": "place",
        "name_en": "Agastyampalli: Ancient Chola Salt Haven of the Vedaranyam-Point Calimere Coast",
        "name_ta": "அகஸ்தியம்பள்ளி: வேதாரண்யம்-கோடியக்கரைக் கடற்கரையின் பண்டைய சோழர் உப்புத் துறை",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Neithal",
        "summary_en": "Agastyampalli (Agasthiyampalli), lat 10.36 lng 79.84, a salt-making village in Vedaranyam taluk, Nagapattinam district, between Vedaranyam town and Kodiakkarai (Point Calimere) on the Palk Strait, named after the sage Agastya of the Vedaranyam temple legend of Shiva's wedding vision; one of Tamil Nadu's largest salt pan complexes after Thoothukudi, on the Chola Neithal coast, with a former Vedaranyam-Agastyampalli salt railway, and nationally remembered for the 30 April 1930 Vedaranyam Salt Satyagraha led by Rajaji and Sardar Vedaratnam Pillai; hit by the 2004 tsunami and Cyclone Gaja.",
        "summary_ta": "அகஸ்தியம்பள்ளி (அட்சரேகை 10.36, தீர்க்கரேகை 79.84), நாகப்பட்டினம் மாவட்டம் வேதாரண்யம் வட்டத்தில் வேதாரண்யத்திற்கும் கோடியக்கரைக்கும் இடையே பாக் நீரிணைக் கரையில் உள்ள உப்பளக் கிராமம்; சிவன் திருமணக் காட்சி கண்ட அகத்தியர் பெயர் தாங்கியது; தூத்துக்குடிக்கு அடுத்த பெரிய உப்பளத் தொகுதி; வேதாரண்யம்-அகஸ்தியம்பள்ளி உப்பு ரயில் பாதை; 1930 ஏப்ரல் 30 ராஜாஜி, சர்தார் வேதரத்தினம் பிள்ளை தலைமையிலான வேதாரண்யம் உப்புச் சத்தியாகிரகம்; 2004 சுனாமி, கஜா புயல்.",
        "sources": [
            "Nagapattinam District Gazetteer",
            "Accounts of the 1930 Vedaranyam Salt Satyagraha",
            "Vedaranyam (Thirumaraikkadu) Temple Sthala Purana"
        ],
        "file": "place-agastyampalli-ancient-chola-salt-haven.md",
    },
    {
        "slug": "text-sangam-natrinai-and-pattinaappalai-on-coastal-alams-and-salt-measuring-girls",
        "category": "text",
        "name_en": "Sangam Natrinai & Pattinappalai on Coastal Alams and Salt-Measuring Girls",
        "name_ta": "நற்றிணை மற்றும் பட்டினப்பாலையில் கடற்கரை உப்பளங்களும் உப்பு அளக்கும் உமணர் மகளிரும்",
        "era": "Sangam Era",
        "year_start": -300,
        "year_end": 300,
        "thinai": "Neithal",
        "summary_en": "Text node on classical Tamil poetry of the Chola Neithal coast: Natrinai Neithal love poems of salt pans beside the backwater, girls guarding drying fish and salt, and Umanar carts with spare axles leaving for the interior; the Umanar salt-selling girl of Akananuru 140 crying 'nellin nere venkal uppu' at a measure-for-measure salt-paddy parity; Kadiyalur Uruttirangannanar's Pattinappalai on Karikalan's Kaveripattinam (Puhar), its parathavar, coastal exchange and sungam customs officers stamping the tiger emblem; with Tolkappiyam Neithal karupporul and comparative Perumpanarruppadai and Kuruntokai passages, read against the Agastyampalli salt pans.",
        "summary_ta": "சோழ நெய்தல் கரை பற்றிய சங்க இலக்கியம்: கழியருகே உப்பளங்கள், உலரும் மீனையும் உப்பையும் காக்கும் பெண்கள், அச்சு கட்டிய உமணர் வண்டிகள் கூறும் நற்றிணை நெய்தல் பாடல்கள்; 'நெல்லின் நேரே வெண்கல் உப்பு' என்று தெருவில் கூவும் அகநானூறு 140 உமணர் மகள்; கடியலூர் உருத்திரங்கண்ணனாரின் பட்டினப்பாலையில் கரிகாலனின் காவிரிப்பூம்பட்டினம், பரதவர், புலிச் சின்னம் பொறிக்கும் சுங்க அலுவலர்; தொல்காப்பிய நெய்தல் கருப்பொருள், பெரும்பாணாற்றுப்படை, குறுந்தொகை.",
        "sources": [
            "Natrinai, ed. Pinnathur A. Narayanaswami Iyer",
            "Pattinappalai with Nachinarkkiniyar Commentary, ed. U. V. Swaminatha Iyer",
            "Akananuru 140; Tolkappiyam Porulatikaram"
        ],
        "file": "text-sangam-natrinai-and-pattinaappalai-on-coastal-alams-and-salt-measuring-girls.md",
    },
]

T1 = "technology-tidal-lagoon-intake-condenser-step-evaporation-and-crystallizer-sluicing"
T2 = "technology-hard-clay-bed-tamping-and-wooden-marakkal-salt-mound-stacking"
A1 = "artifact-sun-crystallized-translucent-sea-salt-crystals-and-conical-salt-heaps"
A2 = "artifact-wooden-salt-scraping-boards-and-bamboo-brine-transfer-shovels"
C1 = "concept-fractional-halite-precipitation-gypsum-separation-and-bitterns-drainage-chemistry"
C2 = "concept-agastyampalli-vedaranyam-coastal-lagoon-wind-regime-and-tidal-swamp-terroir"
C3 = "concept-sangam-umanar-salt-caravan-routes-and-chola-salt-toll-inscriptions"
I1 = "institution-agastyampalli-traditional-salt-pan-owners-guilds-and-chola-alam-superintendents"
P1 = "place-agastyampalli-ancient-chola-salt-haven"
X1 = "text-sangam-natrinai-and-pattinaappalai-on-coastal-alams-and-salt-measuring-girls"

# (source, relation, target, layer, era, description, evidence)
EDGES = [
    (T1, "precedes", T2, "material_culture", "Sangam to Modern Era",
     "Ripe 25 Be brine from the condenser ladder is charged onto tamped crystallizer floors, then raked and stacked", "Field Documentation"),
    (T1, "produces", A1, "material_culture", "Sangam to Modern Era",
     "Timed crystallizer charging and bittern release yield hard translucent kal uppu grain", "Field Documentation"),
    (T2, "produces", A1, "material_culture", "Sangam to Modern Era",
     "Polished clay floors give clean grain and marakkal-measured salt is built into thatched conical heaps", "Field Documentation"),
    (T2, "uses", A2, "material_culture", "Sangam to Modern Era",
     "Floor levelling, tamping and crust raking use the parambu board, sattam and kottan tampers", "Ethnographic Survey"),
    (T1, "uses", A2, "material_culture", "Sangam to Modern Era",
     "Brine is lifted between beds with iraivai swing baskets, bamboo thoduppu scoops and the erram picottah", "Ethnographic Survey"),
    (C1, "explains", T1, "knowledge", "Modern Era",
     "The Usiglio sequence explains holding brine in condensers to about 25 Be and draining bittern near 29 Be", "Physical Chemistry Literature"),
    (C1, "explains", A1, "knowledge", "Modern Era",
     "Gypsum separation and the halite window account for the 95-98% NaCl purity and non-bitter dryness of the grain", "Physical Chemistry Literature"),
    (C2, "shapes", T1, "ecology", "Holocene to Modern Era",
     "Microtidal Palk Strait, pre-concentrated lagoon brine and kachaan winds set the intake and evaporation design", "Wetland and Climate Studies"),
    (C2, "shapes", T2, "ecology", "Holocene to Modern Era",
     "Impermeable marine clay enables tamped floors and cyclone exposure demands raised, thatched salt mounds", "Field Documentation"),
    (C2, "shapes", C1, "ecology", "Modern Era",
     "Dry-season evaporation and Artemia-Dunaliella brine biology drive the fractional crystallization sequence", "Wetland Studies"),
    (T1, "located_in", P1, "geography", "Sangam to Modern Era",
     "The condenser-crystallizer salt pans occupy the Agastyampalli flats between Vedaranyam and Kodiakkarai", "District Gazetteer"),
    (C2, "located_in", P1, "geography", "Holocene to Modern Era",
     "The lagoon and tidal-swamp terroir is that of the Vedaranyam-Point Calimere corner of the delta", "Ramsar Information Sheet"),
    (I1, "located_in", P1, "geography", "Sangam to Modern Era",
     "Pan-owner collectives, worker gangs and salt works operate at Agastyampalli", "Oral Testimony"),
    (I1, "organizes", T2, "economy", "Sangam to Modern Era",
     "Owner collectives and alam officials organize bund repair, public marakkal measurement and mound assessment", "Epigraphic and Oral Sources"),
    (I1, "trades", A1, "economy", "Sangam to Modern Era",
     "Salt measured at the mound is sold to Umanar and uppu vanigar merchants and taxed by the state", "Historical Analysis"),
    (C3, "contextualizes", I1, "history", "Sangam to Modern Era",
     "Umanar caravans, Chola alam levies and toll remission frame the pan owners' and officials' roles", "Historical Analysis"),
    (C3, "distributes", A1, "economy", "Sangam to Modern Era",
     "Cart caravans and thoni boats carried Vedaranyam salt inland for paddy at the salt-paddy parity", "Historical Analysis"),
    (C3, "associated_with", P1, "history", "Modern Era",
     "Rajaji's 1930 Salt Satyagraha march ended on the Vedaranyam salt shore", "Historical Record"),
    (X1, "documents", C3, "literary", "Sangam Era",
     "Akananuru 140 and Natrinai Neithal poems record Umanar caravans and the salt-paddy exchange", "Literary Analysis"),
    (X1, "documents", A1, "literary", "Sangam Era",
     "Neithal poems image white salt heaps beside the lagoon and girls guarding drying salt", "Literary Analysis"),
    (X1, "associated_with", P1, "literary", "Sangam Era",
     "The Chola Neithal coast of the poems includes the Vedaranyam-Agastyampalli salt shore", "Literary Analysis"),
    (P1, "associated_with", "place-vedaranyam-ancient-chola-astronomical-haven", "geography", "Sangam to Modern Era",
     "Agastyampalli lies just south of Vedaranyam town and its Thirumaraikkadu temple", "District Gazetteer"),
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
                 "batch": 76, "corpus": 2}
        if d["category"] == "place":
            props.update({"lat": 10.3600, "lng": 79.8400,
                          "region": "Neithal, Point Calimere / Palk Strait, Nagapattinam District"})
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
