#!/usr/bin/env python3
"""
Harvester: Batch 70 Corpus 2 - Palm Fiber Panai Naar Rope-Twisting, Cording & Fish Trap Craft
Generated automatically.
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



DOSSIERS = [
    {
        "slug": "technology-palmyra-stalk-vascular-fiber-extraction-beating-and-hackling",
        "file": "technology-palmyra-stalk-vascular-fiber-extraction-beating-and-hackling.md",
        "category": "technology",
        "name_en": "Palmyra Stalk Vascular Fiber Extraction, Beating & Hackling Technology",
        "name_ta": "பனை மட்டை நார்க் கற்றை பிரித்தெடுத்தல், அடித்தல் மற்றும் சீவுதல் தொழில்நுட்பம்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "neithal",
        "summary_en": "Mechanical extraction of the tough lignified vascular bundles from the petiole and leaf-stalk base (mattai) of the palmyra palm Borassus flabellifer: water-soaking the green frond bases in brackish pits and tanks to swell and loosen the soft parenchyma, beating the sodden mattai with heavy wooden mallets (thappu-kattai) on flat stone anvils until the pith pulp breaks away from the fiber strands, then pulling the beaten hanks repeatedly through iron spike combs (hackles, seppu) to card and separate the coarse dark-brown bristle fiber used for industrial brushes from the long pliable inner cording fiber reserved for twisting panai naar rope.",
        "summary_ta": "பனை மரத்தின் (Borassus flabellifer) மட்டை மற்றும் இலைக்காம்பின் அடிப்பகுதியிலிருந்து கெட்டியான லிக்னின் நிரம்பிய நார்க் கற்றைகளை இயந்திரவியல் முறையில் பிரித்தெடுத்தல்: பசுமையான மட்டையின் அடிப்பகுதியை உவர் நீர்க் குழிகளிலும் குளங்களிலும் ஊறவைத்து மென்மையான சோற்றுத் திசுவை இளக்கி, ஊறிய மட்டையைக் கனமான மரச் சுத்தியல்களால் (தப்புக்கட்டை) தட்டையான கல் பாறைமீது அடித்துச் சோற்றுக் கூழை நாரிலிருந்து பிரித்து, அடித்த நார்க் கற்றைகளை இரும்பு ஆணிச் சீப்புகளில் (செப்பு) திரும்பத் திரும்ப இழுத்துச் சீவி, தூரிகைகளுக்கான கரும்பழுப்பு முரட்டு நாரையும், பனை நார்க் கயிறு முறுக்குவதற்கான நீண்ட நெகிழ்வான உள் நாரையும் தரம் பிரித்தல்.",
        "sources": [
            "Tinnevelly District Gazetteer (Pate, 1917)",
            "All India Coordinated Research Project on Palms, Palmyra Fibre Processing Bulletin",
            "Oral Testimony of Kulasekharapatnam Panai Naar Beaters"
        ],
        "content": "# Palmyra Stalk Vascular Fiber Extraction, Beating & Hackling Technology\n\nPanai naar (பனை நார்) is not a bark fiber and not a husk fiber: it is cut from the **mattai** (மட்டை), the thick leaf-stalk and petiole base of *Borassus flabellifer*.\n\n### 1. Soaking the Mattai (*ஊறவைத்தல்*)\n- Green frond bases chopped from the crown are **steeped in brackish pits, tanks and backwater channels** for days to weeks. Water swells the stalk and loosens the soft **parenchyma pith** that locks the vascular bundles in place.\n\n### 2. Beating on the Stone Anvil (*அடித்தல்*)\n- The sodden mattai is laid on a flat **stone anvil** and pounded along its length with a heavy wooden mallet, the **thappu-kattai** (தப்புக்கட்டை). Blow by blow the pulp shatters and sloughs off, leaving ribbons of raw fiber.\n\n### 3. Hackling and Grading (*சீவுதல்*)\n- Beaten hanks are dragged through an **iron spike comb** (*hackle*, *seppu*) bedded in a log. Combing straightens the strands and splits the yield in two: short, stiff, **dark-brown bristle fiber** for brushes and brooms, and long **pliable inner cording fiber** for rope.\n- Graded fiber is sun-dried on the dunes until it rattles, then bundled for the twisters.\n"
    },
    {
        "slug": "technology-manual-two-strand-panai-naar-cord-twisting-and-fish-trap-weaving",
        "file": "technology-manual-two-strand-panai-naar-cord-twisting-and-fish-trap-weaving.md",
        "category": "technology",
        "name_en": "Manual Two-Strand Panai Naar Cord-Twisting & Fish Trap Weaving Technology",
        "name_ta": "கைமுறை இரட்டைப் புரி பனை நார்க் கயிறு முறுக்குதல் மற்றும் மீன் கூடை நெசவுத் தொழில்நுட்பம்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "neithal",
        "summary_en": "Artisanal hand spinning and twining of palmyra fiber without any wheel or machine: the cord-maker rolls two teased slivers of panai naar between the open palms and against the bare thigh so that each sliver takes an S-twist and the pair locks into a high-twist, water-shedding double-ply yarn, the naattu naar kayiru, splicing in fresh fiber to run the cord on endlessly; the finished cords are then twined in open hexagonal mesh around hoop frames to weave conical and box-shaped fish traps (koodu) with inward non-return funnel mouths, built to sit submerged in estuarine channels and coral reef flats.",
        "summary_ta": "எந்திரமோ ராட்டையோ இல்லாமல் கையாலேயே பனை நாரை நூற்று முறுக்கும் கைவினை: கயிறு திரிப்பவர் இரு நார்ப் பிரிகளை உள்ளங்கைகளுக்கு இடையேயும் வெற்றுத் தொடை மீதும் உருட்டி ஒவ்வொரு பிரிக்கும் முறுக்கேற்றி, இரண்டையும் ஒன்றாகப் பிணைத்து நீரை உள்வாங்காத இறுக்கமான இரட்டைப் புரி நூலாகிய நாட்டு நார்க் கயிறாக்கி, புதிய நாரைச் சேர்த்து இணைத்துக் கயிற்றை முடிவில்லாமல் நீட்டுதல்; பின் அக் கயிறுகளை வட்டச் சட்டங்களைச் சுற்றி அறுகோண வலைப் பின்னலாகப் பிணைத்து, உள்நோக்கிய திரும்பவரமுடியாத புனல் வாய் கொண்ட கூம்பு மற்றும் பெட்டி வடிவ மீன் கூடுகளை நெய்தல்.",
        "sources": [
            "Central Institute of Fisheries Technology, Traditional Trap Fishing Gear Survey",
            "Tinnevelly District Gazetteer (Pate, 1917)",
            "Oral Testimony of Gulf of Mannar Koodu Trap Weavers"
        ],
        "content": "# Manual Two-Strand Panai Naar Cord-Twisting & Fish Trap Weaving Technology\n\nThe palmyra cord of the Tamil coast is spun with **no wheel and no machine** — only palms, thigh and knee.\n\n### 1. Thigh-Rolling the Two Plies (*துழாவில் முறுக்குதல்*)\n- The twister teases the hackled fiber into two thin **slivers**, wets them, and **rolls them down the bare thigh with the open palm**. Each sliver takes twist; released together they **counter-twist and lock** into a two-strand ply.\n- Fresh fiber is **spliced in** mid-roll, so a single sitting yields fathoms of continuous **naattu naar kayiru** (நாட்டு நார் கயிறு). The high twist sheds water and keeps the cord stiff when wet.\n\n### 2. Open Hexagonal Twining (*அறுகோண பின்னல்*)\n- Cords are twined around **bent hoop frames** in a wide **hexagonal mesh** that lets current and silt pass but holds fish.\n\n### 3. The Non-Return Funnel (*கூடு வாய்*)\n- Each **koodu** (கூடு) — conical or box-shaped — is given an **inward-tapering funnel mouth** of converging spikes. Fish and crabs push in; the springy fiber spikes close behind them and they cannot back out.\n"
    },
    {
        "slug": "artifact-woven-submerged-panai-naar-fish-traps-crayfish-pots-and-creels",
        "file": "artifact-woven-submerged-panai-naar-fish-traps-crayfish-pots-and-creels.md",
        "category": "artifact",
        "name_en": "Woven Submerged Panai Naar Fish-Traps, Crayfish Pots & Creels",
        "name_ta": "நீரில் மூழ்கும் பனை நார் மீன் கூடைகள், இறால் பொறிகள் மற்றும் மீன்பிடிப் பெட்டிகள்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "neithal",
        "summary_en": "The submerged fishing gear fabricated from stiff hackled palmyra fiber: non-return funnel traps (koodu, kuruthu) whose converging throat of springy fiber spikes lets fish and mud crabs push in but never back out, buoyant floating creels and keep-baskets that hold the catch alive alongside the canoe, and weighted benthic crayfish and lobster pots sunk with granite stones onto reef and estuary floors, each trap baited, marked with a palm-stalk float and lifted at slack tide.",
        "summary_ta": "சீவிய கெட்டியான பனை நாரால் செய்யப்பட்ட நீர்மூழ்கி மீன்பிடிக் கருவிகள்: நெகிழும் நார் முள்கள் குவிந்த தொண்டை வழியாக மீன்களும் சேற்று நண்டுகளும் உள்ளே நுழைய முடியும் ஆனால் வெளியேற முடியாத கூடு, குருத்து எனப்படும் பொறிகள்; பிடித்த மீனை உயிருடன் படகோடு வைத்திருக்கும் மிதக்கும் மீன்பிடிப் பெட்டிகள்; பாறைகளாலும் கல்லாலும் எடைகட்டி பவளப்பாறை, கழிமுக அடித்தளத்தில் மூழ்கவிடப்படும் இறால், சிங்கி இறால் பொறிகள் — ஒவ்வொன்றும் இரை வைத்து, பனை மட்டை மிதவையால் அடையாளமிடப்பட்டு, நீரோட்டம் தணியும் வேளையில் தூக்கப்படுகின்றன.",
        "sources": [
            "Central Institute of Fisheries Technology, Traditional Trap Fishing Gear Survey",
            "Madras Fisheries Bureau Bulletin on Indigenous Fishing Appliances",
            "Oral Testimony of Gulf of Mannar Koodu Trap Weavers"
        ],
        "content": "# Woven Submerged Panai Naar Fish-Traps, Crayfish Pots & Creels\n\nPalmyra fiber is **stiff**, and stiffness is exactly what a trap that must hold its shape underwater needs.\n\n### 1. Non-Return Funnel Traps (*கூடு, குருது*)\n- The **koodu** is a conical or barrel-shaped basket with an **inward funnel throat** of converging fiber spikes. Fish, eels and **mud crabs** follow the bait inward through the narrowing gullet; the spikes spring shut behind them and the catch is held alive inside.\n\n### 2. Buoyant Creels (*மிதக் கூடை*)\n- Loose-woven **creels and keep-baskets** are tethered to the catamaran and float half-submerged, keeping the catch fresh in seawater on the pull home.\n\n### 3. Weighted Benthic Pots (*அடித்தள பொறி*)\n- **Crayfish and lobster cages** are weighted with **granite stones** and sunk flat on reef and estuary beds, each tied to a **palm-stalk float** that marks it. They are baited at dusk and **lifted at slack tide**.\n"
    },
    {
        "slug": "artifact-heavy-maritime-palm-fiber-mooring-hawsers-and-cattle-lead-ropes",
        "file": "artifact-heavy-maritime-palm-fiber-mooring-hawsers-and-cattle-lead-ropes.md",
        "category": "artifact",
        "name_en": "Heavy Maritime Palm-Fiber Mooring Hawsers & Cattle Lead-Ropes",
        "name_ta": "கனரக கடல்சார் பனை நார்க் கப்பல் வடங்கள் மற்றும் மாட்டுக் கயிறுகள்",
        "era": "Medieval to Modern Era",
        "year_start": 1000,
        "year_end": 2026,
        "thinai": "neithal",
        "summary_en": "The heavy cordage laid up from palmyra petiole fiber: thick multi-strand mooring hawsers (vadam) laid in three and four strands to tether lashed-log catamarans and coasting dhows to shore stakes and anchor stones against breaking high surf, long-wearing well-sweep water-drawing ropes (kavalai kayiru) that run day after day over the wooden pulley of the picottah lift without chafing through, and resilient agrarian cattle halter-leads and nose-ropes (mookkanangayiru) plaited for bullocks and buffalo.",
        "summary_ta": "பனை மட்டை நாரால் திரித்து அமைக்கப்பட்ட கனரகக் கயிறுகள்: மூன்று, நான்கு புரிகளாகத் திரித்து, உயர் அலைகளை எதிர்த்துக் கட்டுமரங்களையும் கரையோரப் படகுகளையும் கரைக் கம்பங்களிலும் நங்கூரக் கற்களிலும் கட்டிப் பிணைக்கும் தடிமனான வடம்; ஏற்றக் கிணற்றின் மரக் கப்பியில் நாளும் உரசியும் அறுந்துவிடாத நீர் இறைக்கும் கவலைக் கயிறு; மாடுகளுக்கும் எருமைகளுக்கும் பின்னப்படும் உறுதியான மூக்கணாங்கயிறு மற்றும் கழுத்துக் கயிறுகள்.",
        "sources": [
            "Tinnevelly District Gazetteer (Pate, 1917)",
            "Madras Fisheries Bureau Bulletin on Indigenous Fishing Appliances",
            "Oral Testimony of Kulasekharapatnam Panai Naar Beaters"
        ],
        "content": "# Heavy Maritime Palm-Fiber Mooring Hawsers & Cattle Lead-Ropes\n\nOnce thigh-twisted two-ply yarn exists, it is laid up again — three and four strands together — into **heavy working rope**.\n\n### 1. Mooring Hawsers (*வடம்*)\n- The **vadam** (வடம்) is a thick multi-strand hawser used to **tether lashed-log catamarans and coasting dhows** to beach stakes and anchor stones. On an open surf beach the rope must take the shock of **breaking high surf** twice a minute without parting; palmyra's stiff, high-lignin strands hold their lay even soaked.\n\n### 2. Well-Sweep Ropes (*கவலைக் கயிறு*)\n- The **kavalai kayiru** hauls the leather bucket of the **picottah well-lift**, running over a wooden pulley hundreds of times a day. Palmyra fiber resists this constant **chafe and abrasion** far longer than softer fibers.\n\n### 3. Cattle Leads (*மூக்கணாங்கயிறு*)\n- Plaited **nose-ropes and halter-leads** for bullocks and buffalo are cut from the same stock: stiff enough to signal the pull, tough enough to outlast a season of field work.\n"
    },
    {
        "slug": "concept-lignocellulosic-tensile-strength-and-saltwater-biodegradation-resistance",
        "file": "concept-lignocellulosic-tensile-strength-and-saltwater-biodegradation-resistance.md",
        "category": "concept",
        "name_en": "Lignocellulosic Tensile Strength & Saltwater Biodegradation Resistance",
        "name_ta": "லிக்னோசெல்லுலோசிக் இழுவிசை வலிமை மற்றும் கடல்நீர் அழுகல் எதிர்ப்பு இயற்பியல்",
        "era": "Ancient to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "science",
        "summary_en": "Polymer physics and material science of the palmyra petiole fiber of Borassus flabellifer: an unusually high lignin fraction of 40 to 45 percent encrusting the cellulose microfibrils, plus thick multi-layered secondary cell walls, give the strand superior wet tensile strength and stiffness that is retained rather than lost on soaking; the lignin sheath blocks marine boring worms such as the shipworm Teredo and starves microbial cellulolytic enzymes of accessible cellulose, so palmyra cordage and submerged traps outlast untreated cotton, jute and sunn hemp gear by multiple fishing seasons.",
        "summary_ta": "பனை (Borassus flabellifer) மட்டை நாரின் பாலிமர் இயற்பியலும் பொருள் அறிவியலும்: செல்லுலோஸ் நுண்நார்களைச் சுற்றி 40 முதல் 45 விழுக்காடு வரை அசாதாரணமாக உயர்ந்த லிக்னின் விகிதமும், பல அடுக்குத் தடித்த இரண்டாம் நிலைச் செல் சுவர்களும் இருப்பதால், நாரின் ஈரநிலை இழுவிசை வலிமையும் விறைப்பும் நீரில் ஊறியபோதும் குறையாமல் நிலைத்திருக்கின்றன; லிக்னின் உறை கப்பல் புழு (Teredo) போன்ற கடல் துளைப்பான்களைத் தடுத்து, நுண்ணுயிர் செல்லுலோஸ் சிதைவு நொதிகளுக்குச் செல்லுலோஸ் கிடைக்காமல் செய்வதால், பனை நார்க் கயிறுகளும் மூழ்கிய கூடுகளும் பருத்தி, சணல், சணப்பை நாரைவிடப் பல மீன்பிடிப் பருவங்கள் அதிகம் தாங்குகின்றன.",
        "sources": [
            "All India Coordinated Research Project on Palms, Palmyra Fibre Processing Bulletin",
            "Journal of Natural Fibers, Characterisation of Borassus flabellifer Petiole Fibre",
            "Central Institute of Fisheries Technology, Traditional Trap Fishing Gear Survey"
        ],
        "content": "# Lignocellulosic Tensile Strength & Saltwater Biodegradation Resistance\n\nWhy does a palmyra trap survive a monsoon on the sea floor when a cotton one rots in weeks? The answer is **lignin**.\n\n### 1. A 40-45% Lignin Fraction (*லிக்னின்*)\n- Borassus **petiole fiber** carries an exceptionally high **lignin content of 40-45%**, encrusting the cellulose microfibrils inside **thick, multi-layered secondary cell walls**. Lignin is hydrophobic: water cannot plasticise the strand, so it keeps its **wet tensile strength and stiffness** instead of going limp.\n\n### 2. Resisting the Borers (*கடல் துளைப்பான்கள்*)\n- The same sheath is a poor meal. **Marine boring worms** such as the shipworm ***Teredo*** and gribbles make little progress in it, and **microbial cellulolytic enzymes** cannot reach the cellulose they digest.\n\n### 3. Service Life (*ஆயுட்காலம்*)\n- The practical result: palmyra cordage and submerged gear **outlast untreated cotton, jute and sunn hemp by multiple seasons**, which is why coastal fishers accepted its roughness.\n"
    },
    {
        "slug": "concept-teri-dune-littoral-ecosystems-and-windbreak-palmyra-hedgerows",
        "file": "concept-teri-dune-littoral-ecosystems-and-windbreak-palmyra-hedgerows.md",
        "category": "concept",
        "name_en": "Teri Dune Littoral Ecosystems & Windbreak Palmyra Hedgerows",
        "name_ta": "தேரி மணல்வெளிக் கடற்கரைச் சூழலியல் மற்றும் பனைமர காற்றுத்தடுப்பு அரண்கள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "neithal",
        "summary_en": "Coastal geomorphology of the southern Tamil Nadu red sand dune country, the Teri Kaadu, around Kulasekharapatnam and Tiruchendur: dense natural stands and deliberately planted palmyra shelterbelts and hedgerows set in rows across the prevailing south-west wind, whose crowns and fibrous stalk litter break the wind at ground level, arrest coastal sand drift and blowing sand sheets, anchor shifting barchan dune faces with their root mats, and survive relentless high atmospheric salt spray that kills almost every other plantation tree on the littoral fringe.",
        "summary_ta": "குலசேகரப்பட்டினம், திருச்செந்தூரைச் சுற்றியுள்ள தென் தமிழக செம்மணல் தேரிக் காடுகளின் கடற்கரைப் புவியமைப்பியல்: வீசும் தென்மேற்குக் காற்றை வெட்டும் வகையில் வரிசையாக இயற்கையாகவும் திட்டமிட்டும் வளர்க்கப்பட்ட அடர்ந்த பனைமரக் காற்றுத்தடுப்பு அரண்கள்; அவற்றின் ஓலைக் கிரீடமும் நார்த் தழைக் குப்பையும் தரைமட்டத்தில் காற்றின் வேகத்தைத் தடுத்து, கடற்கரை மணல் நகர்வையும் பறக்கும் மணல் திட்டுகளையும் நிறுத்தி, நகரும் மணல் குன்றுகளின் முகப்புகளை வேர்ப் பிடிப்பால் நிலைப்படுத்தி, கரையோரத்தில் பிற மரங்களைக் கொல்லும் கடும் உப்புக் காற்றையும் தாங்கி வாழ்கின்றன.",
        "sources": [
            "Geological Survey of India, Teri Red Sand Formations of Tamil Nadu",
            "Tamil Nadu Forest Department, Coastal Shelterbelt Plantation Reports",
            "Thoothukudi District Statistical Handbook"
        ],
        "content": "# Teri Dune Littoral Ecosystems & Windbreak Palmyra Hedgerows\n\nBetween **Kulasekharapatnam** and **Tiruchendur** the coast is **Teri Kaadu** (தேரிக் காடு) — rolling **red sand dunes** running down to the Gulf of Mannar.\n\n### 1. The Red Dune Country (*செம்மணல் தேரி*)\n- The Teri sands are iron-stained aeolian sheets, loose at the surface and endlessly **mobile under the south-west wind**. Bare dune faces walk inland and bury field and road.\n\n### 2. Palmyra Shelterbelts (*காற்றுத்தடுப்பு அரண்*)\n- Palmyra grows here in dense natural stands and in **planted rows set across the prevailing wind**. Crowns and fallen **fibrous stalk litter** cut wind speed at ground level, **arresting sand drift**, while root mats **anchor the shifting dune faces**.\n\n### 3. Salt Spray Tolerance (*உப்புக் காற்று*)\n- The littoral fringe carries **high atmospheric salt spray** that scorches most plantation trees. Palmyra tolerates it, so the hedgerow survives where nothing else will — and every stalk it drops is fiber.\n"
    },
    {
        "slug": "concept-traditional-artisanal-neithal-coastal-fishery-and-subsistence-cording",
        "file": "concept-traditional-artisanal-neithal-coastal-fishery-and-subsistence-cording.md",
        "category": "concept",
        "name_en": "Traditional Artisanal Neithal Coastal Fishery & Subsistence Cording",
        "name_ta": "பாரம்பரிய நெய்தல் கடற்கரை மீன்பிடி மற்றும் வாழ்வாதார நார்க் கயிறு மரபு",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "neithal",
        "summary_en": "The socio-ecological symbiosis by which neithal shore communities lived off a single tree, using every part of the palmyra in a closed loop: petiole fiber twisted into the cordage, traps and nets of their fishing implements, plaited fronds raised as catamaran mat-sails, roof thatch and wall screens, trunk timber cut for rafters and canoe outriggers, and sweet inflorescence sap and fruit taken as household nourishment, so that the household's gear, shelter and food all came from the palms of the dune behind the beach, with nothing bought and nothing wasted.",
        "summary_ta": "நெய்தல் நிலக் கரையோரச் சமூகங்கள் ஒரே மரத்தை நம்பி வாழ்ந்த சமூக-சூழலியல் கூட்டுவாழ்வு; பனையின் ஒவ்வொரு பகுதியையும் சுழற்சி முறையில் பயன்படுத்துதல்: மட்டை நாரை மீன்பிடிக் கயிறுகளாகவும் கூடுகளாகவும் வலைகளாகவும் முறுக்கி, ஓலையைப் பின்னிக் கட்டுமரப் பாய்மரமாகவும் கூரையாகவும் தட்டிகளாகவும் அமைத்து, அடிமரத்தைக் கழுக்கோலாகவும் படகுப் பலகையாகவும் வெட்டி, பாளை நீரையும் நுங்கையும் உணவாகக் கொண்டு — கருவி, குடிசை, உணவு அனைத்தையும் கடற்கரைக்குப் பின்னுள்ள மணல்வெளிப் பனைகளிலிருந்தே பெற்று, எதையும் விலைக்கு வாங்காமல், எதையும் வீணாக்காமல் வாழ்ந்த மரபு.",
        "sources": [
            "Tinnevelly District Gazetteer (Pate, 1917)",
            "Madras Fisheries Bureau Bulletin on Indigenous Fishing Appliances",
            "Oral Testimony of Gulf of Mannar Koodu Trap Weavers"
        ],
        "content": "# Traditional Artisanal Neithal Coastal Fishery & Subsistence Cording\n\nIn **neithal** (நெய்தல்) country the palmyra is called the tree that asks for nothing and gives everything, and the fishing household proves it.\n\n### 1. Fiber for the Gear (*நார்*)\n- **Petiole fiber** becomes the household's **cordage, traps, creels and net lines** — the whole kit of fishing implements, twisted at home in the off-season by the family itself.\n\n### 2. Frond for Sail and Shelter (*ஓலை*)\n- Plaited fronds are raised as **catamaran mat-sails**, laid as **roof thatch**, and lashed into **wall screens**; trunk timber is cut for **rafters and outriggers**.\n\n### 3. Sap for the Pot (*பாளை நீர்*)\n- The same tree yields **sweet inflorescence sap and nungu fruit** as food and drink.\n\n### 4. A Closed Loop (*முழு சுழற்சி*)\n- Gear, shelter and food come from the dune palms behind the beach: **total closed-loop resource utilisation**, nothing bought, nothing wasted, worn-out cord returned to the fire or the field.\n"
    },
    {
        "slug": "institution-kulasekharapatnam-panai-naar-cording-artisans-guilds",
        "file": "institution-kulasekharapatnam-panai-naar-cording-artisans-guilds.md",
        "category": "institution",
        "name_en": "Kulasekharapatnam Panai Naar Cording Artisans Guilds",
        "name_ta": "குலசேகரப்பட்டினம் பனை நார்க் கயிறு கைவினைஞர் கூட்டமைப்புகள் மற்றும் கூட்டுறவுகள்",
        "era": "Colonial to Modern Era",
        "year_start": 1850,
        "year_end": 2026,
        "thinai": "neithal",
        "summary_en": "The organised trade bodies of the palmyra fiber craft at Kulasekharapatnam: hereditary fiber processing workshops with their soaking pits, beating floors and hackling sheds; the colonial-era export cottage industries clustered around Kulasekharapatnam harbour that baled cleaned raw palmyra bristle fiber for European markets where it was mounted into industrial scrubbing brushes and brooms; and the contemporary women's artisanal handloom and cording cooperatives that buy fiber collectively, fix piece rates for twisters and market mats, brushes and rope under craft board schemes.",
        "summary_ta": "குலசேகரப்பட்டினத்தின் பனை நார்க் கைவினைத் தொழில் அமைப்புகள்: ஊறுகுழிகள், அடிக்கும் தளங்கள், சீவும் கொட்டகைகள் கொண்ட பரம்பரை நார்ப் பதப்படுத்தும் பட்டறைகள்; தூய்மைப்படுத்திய முரட்டுப் பனை நாரை மூட்டைகளாகக் கட்டி, தொழிற்சாலைத் தூரிகைகளுக்கும் துடைப்பங்களுக்கும் ஐரோப்பிய சந்தைகளுக்கு ஏற்றுமதி செய்த காலனிய காலத் துறைமுக குடிசைத் தொழில்கள்; நாரைக் கூட்டாக வாங்கி, திரிப்பவர்களுக்குக் கூலி நிர்ணயித்து, பாய், தூரிகை, கயிறுகளைக் கைவினை வாரிய திட்டங்களின் கீழ் விற்பனை செய்யும் இன்றைய பெண்கள் கைவினைக் கூட்டுறவுச் சங்கங்கள்.",
        "sources": [
            "Tinnevelly District Gazetteer (Pate, 1917)",
            "Madras Presidency Reports on Cottage Industries and Fibre Exports",
            "Tamil Nadu Handicrafts Development Corporation, Palm Craft Cooperative Records"
        ],
        "content": "# Kulasekharapatnam Panai Naar Cording Artisans Guilds\n\nThe fiber trade at **Kulasekharapatnam** was never a lone craft — it was organised, first by lineage, then by export agent, now by cooperative.\n\n### 1. Processing Workshops (*நார்ப் பட்டறைகள்*)\n- Hereditary workshops held the **soaking pits, beating floors and hackling sheds**, and with them the right to a stretch of dune palms and a share of the beaten fiber.\n\n### 2. Colonial Fiber Export (*நார் ஏற்றுமதி*)\n- From the mid-19th century, **cottage industries around the harbour** graded, baled and shipped **cleaned raw palmyra bristle fiber to European markets**, where it was mounted into **industrial scrubbing brushes and brooms**. Fiber, not rope, became the export.\n\n### 3. Women's Cooperatives (*மகளிர் கூட்டுறவுகள்*)\n- Today **women's artisanal handloom and cording cooperatives** buy fiber in bulk, **fix piece rates** for twisters and weavers, and market mats, brushes and rope through craft board and GI-linked schemes.\n"
    },
    {
        "slug": "place-kulasekharapatnam-ancient-pandya-palm-fiber-haven",
        "file": "place-kulasekharapatnam-ancient-pandya-palm-fiber-haven.md",
        "category": "place",
        "name_en": "Kulasekharapatnam: Ancient Pandya Palm Fiber & Maritime Littoral Haven",
        "name_ta": "குலசேகரப்பட்டினம் - பண்டைய பாண்டியர் காலப் பனை நார் மற்றும் கடல்சார் தளம்",
        "era": "Medieval to Modern Era",
        "year_start": 1000,
        "year_end": 2026,
        "thinai": "neithal",
        "summary_en": "Kulasekharapatnam (lat 8.4000, lng 78.0500), a historic coastal port and pilgrimage town in Thoothukudi district on the Gulf of Mannar in southern Tamil Nadu, named for the Pandya king Kulasekhara and famed for its Mutharamman temple Dasara festival, set amid dense palmyra forests and rolling red Teri sand dunes, long a landing place of Pandya and later maritime trade, and the hereditary home of palm-fiber beating, hackling and cording craft on the Tamil littoral.",
        "summary_ta": "குலசேகரப்பட்டினம் (அட்சரேகை 8.4000, தீர்க்கரேகை 78.0500), தென் தமிழகத் தூத்துக்குடி மாவட்டத்தில் மன்னார் வளைகுடாக் கரையில் அமைந்த வரலாற்றுச் சிறப்புமிக்க கடற்கரைத் துறைமுகமும் திருத்தலமும்; பாண்டிய மன்னன் குலசேகரன் பெயரால் அமைந்து, முத்தாரம்மன் கோவில் தசரா விழாவால் புகழ்பெற்றது; அடர்ந்த பனைக் காடுகளும் செம்மணல் தேரிக் குன்றுகளும் சூழ்ந்த இத்தளம் பாண்டியர் காலக் கடல் வணிகத் துறையாகவும், பனை நார் அடித்தல், சீவுதல், கயிறு திரித்தல் பரம்பரைக் கைவினையின் தாயகமாகவும் விளங்குகிறது.",
        "sources": [
            "Tinnevelly District Gazetteer (Pate, 1917)",
            "Thoothukudi District Statistical Handbook",
            "Geological Survey of India, Teri Red Sand Formations of Tamil Nadu"
        ],
        "content": "# Kulasekharapatnam: Ancient Pandya Palm Fiber & Maritime Littoral Haven\n\n**Kulasekharapatnam** (குலசேகரப்பட்டினம், `lat 8.4000, lng 78.0500`) stands on the **Gulf of Mannar** in **Thoothukudi district**, a little north of Tiruchendur.\n\n### 1. A Pandya Port Town\n- The town carries the name of the **Pandya king Kulasekhara** and was a **landing place of Pandya and later coastal maritime trade**, its open beach worked by catamaran fleets rather than wharves.\n\n### 2. Palms and Red Dunes\n- Behind the shore lie **dense palmyra forests** and the rolling **red Teri sand dunes**, the raw material and the terrain of the fiber craft together.\n\n### 3. Fiber Craft and Festival\n- Kulasekharapatnam is the hereditary home of **palm-fiber beating, hackling and cording**, and is known across the south for the **Mutharamman temple Dasara festival** that fills its streets each autumn.\n"
    },
    {
        "slug": "text-classical-tamil-ethnographic-canons-and-sangam-records-on-panai-naar",
        "file": "text-classical-tamil-ethnographic-canons-and-sangam-records-on-panai-naar.md",
        "category": "text",
        "name_en": "Classical Tamil Ethnographic Canons & Sangam Records on Panai Naar",
        "name_ta": "செவ்வியல் தமிழ் இனவரைவியல் மற்றும் சங்க இலக்கியங்களில் பனை நார் பதிவுகள்",
        "era": "Sangam Era to Medieval Era",
        "year_start": -300,
        "year_end": 1600,
        "thinai": "texts",
        "summary_en": "Classical poetic and ethnographic attestations of palmyra fiber in Tamil: Ahananooru and Natrinai verses that name tough panai naar as the cord binding the lashed logs of the fisherman's catamaran, describe fish corrals and stake weirs built in the lagoon with palm-fiber lashings, and picture hunting snares and bird nooses corded from palm fiber in the coastal thorn forest, together with medieval commentaries and later ethnographic manuals recording the beating of mattai and the twisting of naar as a shore livelihood.",
        "summary_ta": "தமிழில் பனை நார் குறித்த செவ்வியல் இலக்கிய மற்றும் இனவரைவியல் சான்றுகள்: மீனவரின் கட்டுமரக் கட்டைகளைப் பிணைக்கும் வலிமையான பனை நாரைக் குறிப்பிடும் அகநானூறு, நற்றிணைப் பாடல்கள்; கழிமுகத்தில் பனை நார்க் கட்டுகளால் அமைக்கப்பட்ட மீன் கொடுக்குகளும் தடுப்பு வேலிகளும்; கரையோர முள்காடுகளில் பனை நாரால் திரித்த வேட்டைக் கண்ணிகளும் பறவைப் பொறிகளும்; மட்டை அடித்தல், நார் திரித்தல் ஆகியவற்றைக் கரையோர வாழ்வாதாரமாகப் பதிவுசெய்யும் இடைக்கால உரைகளும் பின்னாளைய இனவரைவியல் கையேடுகளும்.",
        "sources": [
            "Ahananooru (Sangam Anthology)",
            "Natrinai (Sangam Anthology)",
            "Castes and Tribes of Southern India (Thurston, 1909)"
        ],
        "content": "# Classical Tamil Ethnographic Canons & Sangam Records on Panai Naar\n\nPalm fiber is humble, but it is written down: the **Sangam anthologies** of the shore keep it in view.\n\n### 1. Binding the Catamaran (*கட்டுமரம்*)\n- **Ahananooru** and **Natrinai** name tough **panai naar** as the cord that **binds the lashed logs of the fisherman's catamaran**, the rope that holds the raft together in the surf.\n\n### 2. Lagoon Fish Corrals (*மீன் கொடுக்கு*)\n- Verses describe **fish corrals and stake weirs** set in the backwater and lagoon, their stakes **lashed with palm fiber** and their traps hung in the tidal gaps.\n\n### 3. Snares of the Thorn Forest (*கண்ணி*)\n- In the **coastal thorn forest** the same fiber is corded into **hunting snares and bird nooses**, a poor man's gear in the poetry of the drylands.\n\n### 4. Later Record (*உரைகள்*)\n- Medieval commentaries and colonial **ethnographic manuals** such as Thurston's survey record the **beating of mattai and the twisting of naar** as a standing shore livelihood.\n"
    }
]

EDGES = [
    [
        "technology-palmyra-stalk-vascular-fiber-extraction-beating-and-hackling",
        "supplies",
        "technology-manual-two-strand-panai-naar-cord-twisting-and-fish-trap-weaving",
        "material_culture",
        "Classical to Modern Era",
        "Beaten and hackled inner cording fiber is the raw sliver stock the thigh-twisters roll into yarn",
        "Field Survey"
    ],
    [
        "technology-manual-two-strand-panai-naar-cord-twisting-and-fish-trap-weaving",
        "produces",
        "artifact-woven-submerged-panai-naar-fish-traps-crayfish-pots-and-creels",
        "material_culture",
        "Classical to Modern Era",
        "Hexagonal twining of twisted cords around hoop frames yields the koodu funnel traps and creels",
        "Fisheries Gear Survey"
    ],
    [
        "technology-manual-two-strand-panai-naar-cord-twisting-and-fish-trap-weaving",
        "produces",
        "artifact-heavy-maritime-palm-fiber-mooring-hawsers-and-cattle-lead-ropes",
        "material_culture",
        "Medieval to Modern Era",
        "Two-ply thigh-rolled yarn is laid up again into multi-strand vadam hawsers and cattle leads",
        "Field Survey"
    ],
    [
        "technology-palmyra-stalk-vascular-fiber-extraction-beating-and-hackling",
        "applies_concept",
        "concept-lignocellulosic-tensile-strength-and-saltwater-biodegradation-resistance",
        "material_culture",
        "Ancient to Modern Era",
        "Soaking and beating strip the soft parenchyma to expose the high-lignin vascular strands",
        "Fibre Characterisation Study"
    ],
    [
        "artifact-woven-submerged-panai-naar-fish-traps-crayfish-pots-and-creels",
        "applies_concept",
        "concept-lignocellulosic-tensile-strength-and-saltwater-biodegradation-resistance",
        "material_culture",
        "Ancient to Modern Era",
        "Submerged traps rely on lignin-borne wet stiffness and shipworm resistance to survive seasons",
        "Fibre Characterisation Study"
    ],
    [
        "concept-teri-dune-littoral-ecosystems-and-windbreak-palmyra-hedgerows",
        "supplies",
        "technology-palmyra-stalk-vascular-fiber-extraction-beating-and-hackling",
        "material_culture",
        "Sangam Era to Modern Era",
        "Teri dune shelterbelt palms shed the mattai stalks that feed the soaking pits and beating floors",
        "Forest Department Records"
    ],
    [
        "concept-traditional-artisanal-neithal-coastal-fishery-and-subsistence-cording",
        "uses_tool",
        "artifact-woven-submerged-panai-naar-fish-traps-crayfish-pots-and-creels",
        "material_culture",
        "Sangam Era to Modern Era",
        "Shore households work the inshore fishery with home-twined traps, creels and pots",
        "Ethnographic Record"
    ],
    [
        "institution-kulasekharapatnam-panai-naar-cording-artisans-guilds",
        "located_in",
        "place-kulasekharapatnam-ancient-pandya-palm-fiber-haven",
        "material_culture",
        "Colonial to Modern Era",
        "Fiber workshops, export cottage industries and women's cooperatives sit at Kulasekharapatnam",
        "Cottage Industry Reports"
    ],
    [
        "concept-teri-dune-littoral-ecosystems-and-windbreak-palmyra-hedgerows",
        "located_in",
        "place-kulasekharapatnam-ancient-pandya-palm-fiber-haven",
        "material_culture",
        "Sangam Era to Modern Era",
        "The red Teri dune shelterbelts run along the coast at and around Kulasekharapatnam",
        "Geological Survey"
    ],
    [
        "text-classical-tamil-ethnographic-canons-and-sangam-records-on-panai-naar",
        "documents",
        "concept-traditional-artisanal-neithal-coastal-fishery-and-subsistence-cording",
        "material_culture",
        "Sangam Era to Medieval Era",
        "Ahananooru and Natrinai record panai naar binding catamarans and lagoon corrals of shore life",
        "Literary Analysis"
    ]
]



def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=== Phase 1: Markdown Dossiers ===")
    for d in DOSSIERS:
        cat_dir = os.path.join(DOSSIER_DIR, category_dir(d["category"]))
        os.makedirs(cat_dir, exist_ok=True)
        filepath = os.path.join(cat_dir, d["file"])
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(d["content"].strip() + "\n")
        print(f"Wrote dossier: {filepath}")

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    print("=== Phase 2: Lore Nodes Upsert ===")
    for d in DOSSIERS:
        props = json.dumps({"category": d["category"], "canonical_file": d["file"]})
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
    for edge in EDGES:
        src, rel, tgt, layer, era, desc, ev = edge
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
        title = d["name_en"]
        slug = d["slug"]
        cur.execute("DELETE FROM rag_chunks WHERE node_slug = %s", (slug,))
        text_en = d["summary_en"] + " " + d["content"][:800]
        emb_en = get_embedding(text_en)
        cur.execute("""
            INSERT INTO rag_chunks (node_slug, shelf, language, title, content, source_ref, embedding)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (slug, d["category"], "en", title + " (Overview)", text_en, d["sources"][0] if d["sources"] else "Oral Tradition", emb_en))

        text_ta = d["summary_ta"] + " " + d["name_ta"]
        emb_ta = get_embedding(text_ta)
        cur.execute("""
            INSERT INTO rag_chunks (node_slug, shelf, language, title, content, source_ref, embedding)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (slug, d["category"], "ta", d["name_ta"] + " (கண்ணோட்டம்)", text_ta, d["sources"][0] if d["sources"] else "Oral Tradition", emb_ta))
        print(f"Embedded 2 chunks for: {slug}")
    conn.commit()

    cur.close()
    conn.close()
    print("=== Harvester Complete! ===")

if __name__ == "__main__":
    main()
