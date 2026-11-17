#!/usr/bin/env python3
"""
Harvester: Batch 66 Corpus 1 - Kattumaram Wave-Piercing Catamarans & Surf Navigation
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
        "slug": "technology-lashed-log-kattumaram-fabrication-adzing-and-coir-binding",
        "file": "technology-lashed-log-kattumaram-fabrication-adzing-and-coir-binding.md",
        "category": "technology",
        "name_en": "Lashed-Log Kattumaram Fabrication, Adzing & Coir-Binding Technology",
        "name_ta": "கட்டுமரக் கட்டை இழைப்பு, தச்சு வேலை மற்றும் தென்னை நார் பிணைப்புத் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "neithal",
        "summary_en": "Boat-wright craft of building the kattumaram (tied-log raft-boat) of the Coromandel coast: selecting light, buoyant, low-density timbers such as Ailanthus excelsa (Perumaram), Albizia procera (Vagai) and Melia dubia (Malai-Vembu), seasoning the logs, curved adzing of each trunk into an asymmetrical hydrofoil section with a deeper centre keel-log (Kol-Maram) flanked by tapered side logs (Pakka-Maram), and lashing the bundle together with high-twist, fish-oil-soaked coconut coir ropes passed through notched grooves, with no iron nails, bolts or rigid metal fasteners.",
        "summary_ta": "சோழமண்டலக் கடற்கரையின் கட்டுமரத்தைக் கட்டும் தச்சுக் கலை: பெருமரம் (அய்லாந்தஸ் எக்செல்சா), வாகை (அல்பீசியா புரோசெரா), மலைவேம்பு (மீலியா டூபியா) போன்ற எடை குறைந்த மிதக்கும் மரங்களைத் தேர்ந்து, உலர்த்தி, வாச்சியால் வளைவாக இழைத்து நடுவில் ஆழமான கோல்மரமும் இருபுறமும் பக்கமரங்களும் அமையும் சமச்சீரற்ற நீர்த்தகட்டு வடிவில் செதுக்கி, ஆணியோ இரும்புப் பொருத்தோ இல்லாமல் மீன் எண்ணெயில் ஊறிய முறுக்கிய தென்னை நார்க் கயிற்றால் கட்டும் தொழில்நுட்பம்.",
        "sources": [
            "Hornell, J., The Origins and Ethnological Significance of Indian Boat Designs (1920)",
            "FAO Bay of Bengal Programme, Kattumaram Construction Surveys",
            "Pattinappalai (Kadiyalur Uruthirangannanar)"
        ],
        "content": "# Lashed-Log Kattumaram Fabrication, Adzing & Coir-Binding Technology\n\nThe **kattumaram** (கட்டுமரம், literally \"tied wood\", the source of the English word *catamaran*) is not a hull but a **bundle of shaped logs** bound with rope. Its construction is a hereditary craft of the Parathavar and Pattinavar boat-wrights of the Coromandel and Gulf of Mannar coasts.\n\n### 1. Timber Selection (*மரத் தேர்வு*)\n- The logs must be **light, buoyant and low-density**: **Ailanthus excelsa** (*Perumaram*, the tree of heaven, density about 0.45), **Albizia procera** (*Vagai*, white siris) and **Melia dubia** (*Malai-Vembu*, hill neem). Imported **Albizia** and Kerala-grown *Perumaram* logs travel by bullock-cart and lorry to the coastal ateliers.\n- Trunks are felled, debarked and **seasoned** in shade for weeks, then sun-dried on the sand so the timber floats high and does not crack.\n\n### 2. Curved Adzing into Hydrofoil Logs (*வாச்சி இழைப்பு*)\n- With the **vaachi** (adze) and **uli** (chisel), each trunk is hewn into an **asymmetrical hydrofoil section**: flat on the deck face, rounded and swept on the bottom, the bow end raked upward to ride over the wave.\n- The deepest, longest log, the **Kol-Maram** (கோல்மரம், centre keel-log), sits in the middle and acts as a keel. On either side lie the tapered **Pakka-Maram** (பக்கமரம், flanking logs), shaped so that the bundle forms a shallow V that resists leeway.\n\n### 3. Coir Binding without Metal (*தென்னை நார்க் கட்டு*)\n- Notches and grooves are cut across the logs at bow, mid and stern. **High-twist coconut coir ropes** (*kayiru*), rolled by hand from retted husk fibre and soaked in **fish oil** or shark-liver oil against rot, are passed round the bundle and tightened with wooden levers.\n- **No iron nails, bolts or rigid metal fasteners** are used. The lashings are cut loose after every trip so the logs can be **dismantled and dried on the beach**, then rebound before the next launch.\n"
    },
    {
        "slug": "technology-kattumaram-surf-breaking-navigation-spritsail-rigging-and-steering",
        "file": "technology-kattumaram-surf-breaking-navigation-spritsail-rigging-and-steering.md",
        "category": "technology",
        "name_en": "Kattumaram Surf-Breaking Navigation, Spritsail Rigging & Steering Technology",
        "name_ta": "கட்டுமர அலை உடைப்புப் பாய்மர வழிசெலுத்தல் மற்றும் துடுப்புத் திருப்புத் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "neithal",
        "summary_en": "Seamanship of the kattumaram crew: timing the launch through high-energy coastal surf breakers by counting wave sets and punching through the lull with crouched paddlers and the bow raked into the white water; stepping a bamboo mast and rigging a triangular woven cotton spritsail (Paai-Maram) held out by a diagonal bamboo sprit spar and sheeted by hand; and deploying a heavy wooden steer oar (Thuzhai / Katterumbu) over the quarter, used as rudder and leeboard to hold directional stability and tack against the wind in deep offshore swell.",
        "summary_ta": "கட்டுமர மீனவர்களின் கடலோட்டக் கலை: அலைத் தொகுதிகளை எண்ணி, அமைதியான இடைவெளியில் குனிந்து துடுப்பிட்டு, முனையை வெண்ணுரை அலைக்குள் செலுத்தி கரையலைகளை உடைத்துச் செல்லுதல்; மூங்கில் கம்பத்தை நட்டு, மூலைவிட்ட மூங்கில் கழியால் விரிக்கப்படும் முக்கோணப் பருத்திப் பாய்மரத்தைக் கட்டுதல்; ஆழ்கடல் அலைகளில் திசை நிலைப்புக்காகவும் காற்றுக்கு எதிராகத் திரும்பவும் கனமான மரத் துழை / கட்டெறும்புத் துடுப்பைச் சுக்கானாகப் பயன்படுத்துதல்.",
        "sources": [
            "Hornell, J., Water Transport: Origins and Early Evolution (1946)",
            "FAO Bay of Bengal Programme, Beach Landing Craft Reports",
            "Natrinai (Neithal poems)"
        ],
        "content": "# Kattumaram Surf-Breaking Navigation, Spritsail Rigging & Steering Technology\n\nThe Coromandel coast has **no natural harbours**: open beaches face the Bay of Bengal, where swell breaks in three or four lines of heavy surf. The kattumaram was evolved to be launched and landed straight through that surf.\n\n### 1. Surf-Breaking Launch (*அலை உடைப்பு*)\n- Crews of two to four men drag the craft to the water's edge on log rollers, watch the **wave sets** and count the breakers. When the lull comes, they push off and paddle hard, crouched low, driving the **raked bow** into the face of each white breaker.\n- Water simply washes over and through the open log deck: there is no hull to swamp. If capsized, the craft cannot sink; the crew right it, re-tie loose gear and carry on.\n- Landing is the reverse: riding the back of a wave so it carries the kattumaram up the beach.\n\n### 2. Spritsail Rigging (*பாய்மரம்*)\n- Past the surf line a **bamboo mast** is stepped into a socket on a crossbeam and stayed by coir lines. A **triangular woven cotton spritsail** (*Paai-Maram*, பாய்மரம்) is hoisted, its peak held out by a long diagonal **bamboo sprit spar** whose heel rests against the mast.\n- The sail is sheeted by hand; reefing is done by rolling the foot around the boom. With a fair land breeze at dawn the craft runs out 20 to 40 km to the fishing grounds, returning on the afternoon sea breeze.\n\n### 3. Steer Oar and Leeboard (*துழை / கட்டெறும்பு*)\n- A heavy wooden **steer oar** (*Thuzhai*, also called *Katterumbu*) is held over the lee quarter. It serves as **rudder**, and when thrust down between the logs it acts as a **leeboard / daggerboard** to resist sideways drift so the craft can sail close-hauled and **tack**.\n- In deep swell the helmsman feathers the oar to keep the bow on the wave and preserve **directional stability**.\n"
    },
    {
        "slug": "artifact-traditional-four-log-kattumaram-watercraft-and-bamboo-spritsail-rigs",
        "file": "artifact-traditional-four-log-kattumaram-watercraft-and-bamboo-spritsail-rigs.md",
        "category": "artifact",
        "name_en": "Traditional Four-Log Kattumaram Watercraft & Bamboo Spritsail Rigs",
        "name_ta": "பாரம்பரிய நான்கு மரக் கட்டுமரம் மற்றும் மூங்கில் பாய்மரக் கருவிகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "neithal",
        "summary_en": "The complete offshore sea-craft as a physical object: a four-log kattumaram of adzed timber logs about 6 to 8 m long, with pegged and lashed upturned prow pieces (Aniyath-Thundu) fitted at the bow, paired wooden crossbeams (Irattai-Kombu) spanning the deck to seat the mast and bind the bundle, a stepped bamboo mast with a socket block, and a triangular woven cotton sail on a bamboo sprit and boom, all stowed and dismantled on the beach between voyages.",
        "summary_ta": "ஆழ்கடலுக்குச் செல்லும் முழுமையான கட்டுமரம்: 6 முதல் 8 மீட்டர் நீளமுள்ள நான்கு இழைத்த மரக்கட்டைகள், முனையில் ஆப்பிட்டுக் கட்டிய மேல்நோக்கிய அணியத்துண்டு, மேல்தளத்தின் குறுக்கே கம்பத்தைத் தாங்கிக் கட்டைகளைப் பிணைக்கும் இரட்டைக் கொம்பு குறுக்குச் சட்டங்கள், குழித்தொகுதியில் நடப்பட்ட மூங்கில் பாய்மரக் கம்பம், மூங்கில் கழியில் விரிக்கப்பட்ட முக்கோணப் பருத்திப் பாய் ஆகியவை.",
        "sources": [
            "Hornell, J., The Fishing Methods of the Madras Presidency (1938)",
            "Madras Fisheries Bulletins",
            "Government Museum Chennai, Maritime Gallery"
        ],
        "content": "# Traditional Four-Log Kattumaram Watercraft & Bamboo Spritsail Rigs\n\nThe classic Coromandel sea-going kattumaram is a **four-log** or **five-log** craft (smaller three-log versions fish inshore). Every part is detachable.\n\n### 1. The Log Bundle\n- Four adzed logs of *Perumaram* or *Vagai*, about **6 to 8 m long** and 40 to 60 cm across, lie side by side: the deep central keel-logs and the tapered outer logs. Seen from the stern the bundle forms a shallow V.\n\n### 2. Aniyath-Thundu Prow Pieces (*அணியத்துண்டு*)\n- At the bow, short shaped blocks, the **Aniyath-Thundu**, are fitted on top of the log ends, **pegged with hardwood treenails** and lashed with coir. They sweep the bow upward into a pointed, rising prow that cleaves the surf and sheds water.\n\n### 3. Irattai-Kombu Crossbeams (*இரட்டைக் கொம்பு*)\n- Paired wooden **crossbeams** (*Irattai-Kombu*, \"twin bars\") are laid across the deck at the bow and amidships. The coir lashings pass round the beams and the logs together, locking the bundle; the forward beam carries the **mast-step socket**.\n\n### 4. Bamboo Spritsail Rig\n- A **stepped bamboo mast** 4 to 5 m tall, a long **bamboo sprit** and a bamboo boom carry a **triangular woven cotton sail**, hand-stitched with bolt-ropes of coir and dyed with tamarind or cashew-bark tannin against mildew.\n- After landing, the sail is unbent and rolled, the mast unstepped, the lashings loosened and the logs **spread apart to dry on the sand**, the familiar sight of every Coromandel fishing beach.\n"
    },
    {
        "slug": "artifact-two-bladed-paddling-thuzhai-oars-drift-anchors-and-coir-fish-baskets",
        "file": "artifact-two-bladed-paddling-thuzhai-oars-drift-anchors-and-coir-fish-baskets.md",
        "category": "artifact",
        "name_en": "Two-Bladed Paddling Thuzhai Oars, Drift Anchors & Coir Fish Baskets",
        "name_ta": "இரு முனைத் துடுப்புகள், கல் நங்கூரங்கள் மற்றும் தென்னை நார் மீன் கூடைகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "neithal",
        "summary_en": "The working gear carried aboard a kattumaram: long hardwood steering and paddling oars (Thuzhai) with heart-shaped or two-bladed split-bamboo blades; perforated granite sinker stones lashed to coir hawsers and thrown as sea-anchors (Kal-Nanguram) to hold the craft and its drift lines steady against coastal currents; and porous woven palmyra-leaf and coir fish keeps (Meen-Koodu) tied to the logs that let sea water flow through to keep the catch alive and cool.",
        "summary_ta": "கட்டுமரத்தில் எடுத்துச் செல்லும் வேலைக் கருவிகள்: இதய வடிவ அல்லது இரு முனைப் பிளவு மூங்கில் அலகுகள் கொண்ட நீண்ட வன்மரத் துழை துடுப்புகள்; கடல் நீரோட்டத்தில் கட்டுமரத்தையும் மிதவை வலைக் கயிறுகளையும் நிலைநிறுத்தத் தென்னை நார் வடத்தில் கட்டி வீசும் துளையிட்ட கருங்கல் கல்நங்கூரங்கள்; கடல் நீர் உள்ளே பாய்ந்து மீனை உயிருடனும் குளிர்ச்சியாகவும் வைக்கும் பனையோலை மற்றும் தென்னை நார் மீன்கூடுகள்.",
        "sources": [
            "Hornell, J., The Fishing Methods of the Madras Presidency (1938)",
            "Gulf of Mannar Marine Archaeology Surveys (stone anchors)",
            "Akananuru (Neithal poems)"
        ],
        "content": "# Two-Bladed Paddling Thuzhai Oars, Drift Anchors & Coir Fish Baskets\n\nA kattumaram carries almost nothing fixed. Its gear is a small kit of oars, stones and baskets, each tied to the logs with coir.\n\n### 1. Thuzhai Oars (*துழை*)\n- The **thuzhai** is a long hardwood paddle-oar of 2 to 3 m. The common form has a **heart-shaped blade** of thin teak or jackwood pegged to a bamboo or casuarina loom; another form is **two-bladed**, a split-bamboo blade at each end, paddled kayak-fashion by the crew squatting on the logs.\n- The largest oar doubles as the steering oar and leeboard.\n\n### 2. Kal-Nanguram Stone Anchors (*கல் நங்கூரம்*)\n- **Perforated granite sinker stones**, triangular or rectangular slabs with one or two drilled holes, are lashed to long **coir hawsers** and dropped as **sea-anchors** to hold the craft over a reef or to keep **drift lines and gill nets** taut in the coastal current.\n- Similar pierced stone anchors have been recovered by marine archaeologists off Poompuhar, Tranquebar and the Gulf of Mannar, some dating to the early historic period.\n\n### 3. Meen-Koodu Fish Keeps (*மீன்கூடு*)\n- **Porous baskets** of split palmyra leaf, rattan and coir mesh, lashed to the deck or trailed alongside, hold the catch. Sea water flows freely through the weave, keeping fish **alive and cool** under the tropical sun until the craft returns to the beach auction.\n"
    },
    {
        "slug": "concept-hydrodynamic-log-flexure-and-wave-energy-absorption-mechanics",
        "file": "concept-hydrodynamic-log-flexure-and-wave-energy-absorption-mechanics.md",
        "category": "concept",
        "name_en": "Hydrodynamic Log Flexure & Wave Energy Absorption Mechanics",
        "name_ta": "மர நெகிழ்வு நீர்ம இயக்கவியல் மற்றும் அலை ஆற்றல் உறிஞ்சும் விசை இயற்பியல்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "neithal",
        "summary_en": "Naval-architecture mechanics of a non-rigid, compliant hull: because the kattumaram's logs are bound only by elastic coir lashings, each log flexes, heaves and twists independently against a surging breaking wave, so the impulsive slamming load is spread over time and dissipated as friction and hysteresis in the stretching coir and the timber, rather than concentrated as peak stress; with no enclosed volume to flood and inherent positive buoyancy, the craft cannot be swamped and self-rights, where a rigid monolithic planked hull would crack, broach or capsize.",
        "summary_ta": "நெகிழும் உடல் கொண்ட படகின் கடல் கட்டுமான இயக்கவியல்: கட்டுமரக் கட்டைகள் நெகிழ்வான தென்னை நார்க் கயிற்றால் மட்டுமே கட்டப்பட்டிருப்பதால், உடையும் அலையின் மோதலில் ஒவ்வொரு கட்டையும் தனித்தனியே வளைந்து முறுக்கி, அதிர்ச்சி விசையை நேரத்தில் பரப்பி, கயிற்றின் நீட்சி உராய்விலும் மரத்திலும் இயக்க ஆற்றலைச் சிதறடிக்கிறது; உள்ளே நீர் நிரம்பும் இடமில்லாததால் மூழ்காது, ஆனால் விறைப்பான பலகைப் படகு உடைந்து கவிழும்.",
        "sources": [
            "FAO Bay of Bengal Programme, Beach Landing Craft Reports",
            "Faltinsen, O. M., Hydrodynamics of High-Speed Marine Vehicles (2005)",
            "Hornell, J., Water Transport (1946)"
        ],
        "content": "# Hydrodynamic Log Flexure & Wave Energy Absorption Mechanics\n\nWhy does a bundle of tied logs survive surf that smashes planked boats? The answer lies in **compliance**: the kattumaram is a deliberately **non-rigid hull**.\n\n### 1. Independent Log Flexure (*தனிக் கட்டை நெகிழ்வு*)\n- Each log is a separate floating beam. When a breaking wave strikes, the logs **heave, pitch and twist independently**, the outer logs riding up while the keel-log stays down. The bundle **conforms** to the wave surface instead of spanning it.\n- A rigid hull must resist the whole wave as a single body, so slamming produces sharp peak bending and shear stresses at the keel and frames.\n\n### 2. Coir Lashings as Shock Absorbers (*அதிர்ச்சி உறிஞ்சல்*)\n- Coir rope is **elastic and hysteretic**: it stretches under load and returns less energy than it absorbs. As the logs work against each other, the lashings stretch, slip and rub in their grooves, converting the wave's **impulsive kinetic energy** into heat by friction, much as a damper does.\n- Spreading the slam impulse over a longer time lowers the peak force (impulse = force x time), so neither timber nor lashing reaches breaking stress.\n\n### 3. Unswampable, Self-Righting Buoyancy\n- With **no enclosed volume**, water that breaks over the deck drains straight through the gaps; there is nothing to flood. Solid low-density timber gives **reserve buoyancy** everywhere, so a capsized kattumaram floats and is simply flipped back.\n- The low freeboard and wide, flat log platform give high initial stability, while the V of the logs gives directional grip. The trade-off is a permanently wet deck: the crew are always awash.\n"
    },
    {
        "slug": "concept-neithal-stellar-swell-navigation-and-parathavar-oceanic-sensory-lore",
        "file": "concept-neithal-stellar-swell-navigation-and-parathavar-oceanic-sensory-lore.md",
        "category": "concept",
        "name_en": "Neithal Stellar-Swell Navigation & Parathavar Oceanic Sensory Lore",
        "name_ta": "நெய்தல் விண்மீன்-அலை வழியறிதல் மற்றும் பரதவர் கடல்சார் உணர்வு மரபு",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "neithal",
        "summary_en": "Indigenous Parathavar wayfinding without magnetic compass or chart: holding a heading at night by the Pole Star (Vada-Meen) and rising and setting star points, reading the named seasonal winds (Kachaan westerly land wind, Vaadai northerly, Kondal easterly sea wind) and currents, sensing sea-water temperature and colour by hand and eye, reading bioluminescent phosphorescence (kadal-thee) over fish shoals, and feeling the rhythm and resonance of ocean swell through the logs underfoot to fix position and find the fishing grounds and the home beach.",
        "summary_ta": "காந்த திசைகாட்டியோ வரைபடமோ இல்லாமல் பரதவர் வழியறியும் மரபு: இரவில் வடமீன் மற்றும் விண்மீன் தோற்ற மறைவுப் புள்ளிகளைக் கொண்டு திசை பிடித்தல், கச்சான், வாடை, கொண்டல் ஆகிய பருவக் காற்றுகளையும் நீரோட்டங்களையும் அறிதல், கையால் கடல்நீர் வெப்பத்தையும் கண்ணால் நிறத்தையும் உணர்தல், மீன் கூட்டங்களின் மேல் தோன்றும் கடல்தீ ஒளிர்வைப் படித்தல், கால்கீழ் கட்டைகள் வழியே அலையின் தாளத்தை உணர்ந்து இடம் அறிதல்.",
        "sources": [
            "Arunachalam, B., Traditional Sea and Sky Wisdom of Indian Seamen (1987)",
            "Parathavar Oral Navigational Lore, Thoothukudi Coast Ethnography",
            "Pattinappalai and Natrinai Neithal Poems"
        ],
        "content": "# Neithal Stellar-Swell Navigation & Parathavar Oceanic Sensory Lore\n\nThe Parathavar fisher crossed open sea for centuries **without magnetic compass, chart or clock**. Navigation was a body of inherited **sensory lore** passed from father to son on the logs.\n\n### 1. Stars (*விண்மீன் வழியறிதல்*)\n- North is fixed by **Vada-Meen** (வடமீன், the Pole Star), low over the horizon at 8 to 13 degrees N. Rising and setting points of bright stars (*Velli*, Venus; *Aru-Meen*, the Pleiades; *Thiruvathirai*, Betelgeuse) give a **star compass** of bearings to the fishing banks.\n- The time of night is read from the stars' height, telling the crew when to haul nets and when to turn for home.\n\n### 2. Named Winds (*காற்றுகள்*)\n- **Kachaan** (கச்சான்): the westerly / south-westerly land wind of the south-west monsoon months, carrying craft out to sea at dawn.\n- **Vaadai** (வாடை): the cold northerly / north-easterly wind of the north-east monsoon, bringing rough seas and cyclones.\n- **Kondal** (கொண்டல்): the easterly sea wind, the afternoon breeze that blows the kattumaram home.\n- Wind shifts, cloud forms and halos warn of storms.\n\n### 3. Water and Swell Senses\n- Dipping a hand reveals **water temperature**; a cold patch marks upwelling and fish. **Sea colour** (blue, green, muddy) shows depth and river plumes; the smell of the sea and floating weed reveal currents.\n- At night, **phosphorescence** (*kadal-thee*, sea-fire) flaring in the wake or over a surface shoal betrays fish.\n- Most subtly, the helmsman **feels the swell through the logs**: the long ground swell from a known direction, its period and **resonance pattern**, and its reflection off a distant coast or reef keep his heading even under overcast skies.\n"
    },
    {
        "slug": "concept-sangam-maritime-perum-kadal-voyaging-and-parathavar-harpoon-fishing",
        "file": "concept-sangam-maritime-perum-kadal-voyaging-and-parathavar-harpoon-fishing.md",
        "category": "concept",
        "name_en": "Sangam Maritime Perum-Kadal Voyaging & Parathavar Harpoon Fishing",
        "name_ta": "சங்க காலப் பெருங்கடல் பயணம் மற்றும் பரதவர் ஈட்டி மீன்பிடி மரபு",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "neithal",
        "summary_en": "The deep-sea hunting expedition (Perum-Kadal Vettai) as a heroic institution of Neithal life: Parathavar crews sailing far beyond sight of land in kattumarams and thimil boats to hunt large pelagic sharks, sailfish, marlin and manta rays with barbed iron harpoons (Erithoodu) fastened to long coir lines, playing the wounded fish until exhausted, enduring days at sea, and the Sangam celebration of these seafarers' courage, wounds and homecomings in Akananuru, Natrinai and Kuruntokai.",
        "summary_ta": "நெய்தல் வாழ்வின் வீரச் செயலான பெருங்கடல் வேட்டை: கரை தெரியாத தொலைவுக்குக் கட்டுமரம், திமில் படகுகளில் சென்று, நீண்ட தென்னை நார்க் கயிற்றில் கட்டிய முள்ளுடைய இரும்பு எறிதூண்டு ஈட்டிகளால் சுறா, கொப்பரன் (தளப்பத்து), திருக்கை போன்ற பெருங்கடல் மீன்களை வேட்டையாடி, காயமுற்ற மீனைக் களைப்படையும் வரை இழுத்துப் பிடித்த பரதவர்களின் துணிவை அகநானூறு, நற்றிணை, குறுந்தொகை போற்றுகின்றன.",
        "sources": [
            "Akananuru (Neithal poems on Parathavar shark hunting)",
            "Natrinai (Neithal poems)",
            "Hornell, J., The Fishing Methods of the Madras Presidency (1938)"
        ],
        "content": "# Sangam Maritime Perum-Kadal Voyaging & Parathavar Harpoon Fishing\n\n**Perum-Kadal Vettai** (பெருங்கடல் வேட்டை, the great-sea hunt) was the most dangerous work of the Neithal coast and the source of its heroic poetry.\n\n### 1. Deep-Sea Expeditions\n- Crews of the **Parathavar** sailed in kattumarams and plank **thimil** boats far beyond sight of land, sometimes staying out for days, following the seasonal runs of large **pelagic** fish across the Gulf of Mannar and the Bay of Bengal.\n\n### 2. Erithoodu Harpoons (*எறிதூண்டு*)\n- The quarry, **sharks** (*sura*), **sailfish** and marlin (*kopparan / thalappathu*), and **rays** (*thirukkai*, manta and eagle rays), was struck with the **erithoodu**, a **barbed iron harpoon** head on a detachable wooden shaft, fastened to a long **coir line**.\n- The struck fish ran; the crew paid out line and let it **tow the craft** until exhausted, then hauled it alongside and clubbed it. Shark-liver oil was boiled down to caulk and preserve boats; fins and dried flesh were traded inland.\n\n### 3. Heroism in Sangam Verse\n- Neithal poems in **Akananuru**, **Natrinai** and **Kuruntokai** praise the Parathavar who \"pierce the shark with the harpoon\" and return **scarred by the fish's teeth**, while their women wait on the sandbar watching for the lamp of the returning boat. The sea-hunt is the coastal counterpart of the warrior's raid, a test of courage (*maram*) and endurance.\n"
    },
    {
        "slug": "institution-coromandel-parathavar-maritime-guilds-and-kattumaram-ateliers",
        "file": "institution-coromandel-parathavar-maritime-guilds-and-kattumaram-ateliers.md",
        "category": "institution",
        "name_en": "Coromandel Parathavar Maritime Guilds & Kattumaram Ateliers",
        "name_ta": "சோழ மண்டலப் பரதவர் கடல்சார் கூட்டமைப்புகள் மற்றும் கட்டுமரப் பட்டறைகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "neithal",
        "summary_en": "The self-governing institutions of the Coromandel fishing villages: autonomous village sea councils (Kadal-Panchaayathu / Ur-Panchayat) and headmen (Pattinavar Nattar, Parathavar Jathi Thalaivan, and Chettiyar councils) that allot beach landing sites and fishing grounds, regulate gear and seasons, fix the shared catch-dividend system (Pangu-Murai) dividing the catch between craft owner, net owner and crew, enforce collective marine search-and-rescue duty when a craft fails to return, and sustain hereditary kattumaram boat-building ateliers whose master wrights pass down adzing and lashing knowledge.",
        "summary_ta": "சோழமண்டல மீனவ ஊர்களின் தன்னாட்சி அமைப்புகள்: கடற்கரை இறங்குதளங்களையும் மீன்பிடிப் பகுதிகளையும் பகிர்ந்தளித்து, வலை மற்றும் பருவ விதிகளை நிர்ணயித்து, படகு உரிமையாளர், வலை உரிமையாளர், மீனவர்களிடையே பிடிப்பைப் பகிரும் பங்குமுறையை வகுத்து, திரும்பாத படகைத் தேடும் கூட்டு மீட்புக் கடமையைச் செயல்படுத்தும் கடல் பஞ்சாயத்துகள், ஊர்த் தலைவர்கள், செட்டியார் சபைகள்; தலைமுறை வழி கட்டுமரத் தச்சுப் பட்டறைகள்.",
        "sources": [
            "Bavinck, M., Marine Resource Management: Conflict and Regulation in the Fisheries of the Coromandel Coast (2001)",
            "Thurston, E., Castes and Tribes of Southern India (1909)",
            "Madras Fisheries Bulletins"
        ],
        "content": "# Coromandel Parathavar Maritime Guilds & Kattumaram Ateliers\n\nThe fishing villages (*kuppam*, *pattinam*, *thurai*) of the Coromandel and Gulf of Mannar coasts are governed less by the state than by their own **sea councils**.\n\n### 1. Kadal-Panchaayathu Village Sea Councils (*கடல் பஞ்சாயத்து*)\n- Each village has an assembly of household heads with hereditary officers: the **Nattar** or **Pattinavar** headman, the **Parathavar Jathi Thalaivan** in the south, and **Chettiyar** and **Ur-Panchayat** councils in mixed villages. Elders sit under the beach shed or temple *mandapam* to hear disputes.\n- The council **allots beach landing sites** and inshore fishing grounds, bans destructive gear, fixes **fishing holidays** and festival closures, and settles clashes between villages over grounds and nets. Fines and boycotts enforce its rulings.\n\n### 2. Pangu-Murai Catch-Dividend (*பங்குமுறை*)\n- The catch from each trip is auctioned on the beach and the proceeds divided by **shares**: a share for the craft, a share for the nets, and equal shares for each crewman, with a small levy to the temple and the village fund for festivals and relief.\n\n### 3. Marine Rescue Duty\n- When a kattumaram fails to return by dusk, the council sounds the alarm and **every able crew is bound to search**, combing the sea along the known grounds. Families of men lost at sea receive support from the common fund.\n\n### 4. Hereditary Kattumaram Ateliers\n- Boat-building is a lineage craft. **Master wrights** (*maram-vettu aasaari*) and fisher-carpenters in villages such as Manapad, Uvari, Pulicat and Pazhaverkadu keep the knowledge of log selection, adze profiles and coir-lashing patterns, training sons and nephews through apprenticeship on the beach.\n"
    },
    {
        "slug": "place-manapad-ancient-neithal-kattumaram-and-surf-navigation-haven",
        "file": "place-manapad-ancient-neithal-kattumaram-and-surf-navigation-haven.md",
        "category": "place",
        "name_en": "Manapad: Ancient Neithal Kattumaram & Surf Navigation Haven",
        "name_ta": "மணப்பாடு - பண்டைய நெய்தல் கட்டுமரம் மற்றும் கடல் வழிசெலுத்தல் தளம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "neithal",
        "summary_en": "Manapad (lat 8.3800, lng 78.0560), an ancient Parathavar fishing haven perched on a natural red sandstone and teri-dune promontory that juts into the Gulf of Mannar about 18 km south of Tiruchendur in Thoothukudi district, world-famed among surfers and seafarers for its treacherous offshore reefs, monstrous surf swells that wrap around the headland, and intrepid catamaran navigation lineages, with its clifftop Holy Cross church and lighthouse guiding kattumaram crews home through the breakers.",
        "summary_ta": "தூத்துக்குடி மாவட்டத்தில் திருச்செந்தூருக்குத் தெற்கே சுமார் 18 கிமீ தொலைவில் மன்னார் வளைகுடாவுக்குள் நீண்டிருக்கும் இயற்கைச் செம்மணல் கல் மற்றும் தேரி மணல்மேட்டு முனையில் அமைந்த மணப்பாடு (அட்சரேகை 8.3800, தீர்க்கரேகை 78.0560), அபாயகரமான கடற்பாறைகள், முனையைச் சுற்றி எழும் பேரலைகள், துணிச்சலான கட்டுமர வழிசெலுத்தல் பரம்பரைகளுக்குப் புகழ்பெற்ற பண்டைய பரதவர் மீன்பிடித் தளம்.",
        "sources": [
            "Tinnevelly District Gazetteer (Pate, 1917)",
            "Thoothukudi District Coastal Surveys",
            "Parathavar Oral Histories of the Pearl Fishery Coast"
        ],
        "content": "# Manapad: Ancient Neithal Kattumaram & Surf Navigation Haven\n\n**Manapad** (மணப்பாடு, `lat 8.3800, lng 78.0560`) is a fishing village of the **Pearl Fishery Coast** in Thoothukudi district, about 18 km south of the Murugan shore-temple town of **Tiruchendur**.\n\n### 1. The Sandstone Promontory\n- The village crowns a **natural promontory** of red, iron-rich **sandstone** and fossil *teri* dune that thrusts eastward into the **Gulf of Mannar**, the only significant headland on that low coast. Caves in the cliff and a clifftop **Holy Cross church** (rebuilt in the 16th century, linked to St Francis Xavier's mission to the Parathavar) and lighthouse mark the point for craft at sea.\n\n### 2. Reefs and Surf\n- Off the headland lie **treacherous offshore reefs** and shoals. Swell from the open sea wraps around the point and stands up into **monstrous surf** that breaks in long, powerful lines: today it is India's best-known **surfing** point break, and for centuries it was the proving ground of kattumaram crews.\n\n### 3. Catamaran Navigation Lineages\n- Manapad's Parathavar families are renowned as **intrepid kattumaram navigators**: launching through the breakers before dawn, fishing the reef edges and deep banks with hand-lines, gill nets and harpoons, and returning through the surf in the afternoon. The village keeps hereditary **boat-building ateliers** and a strong sea council, and its men served as pilots and divers in the pearl and chank fisheries.\n"
    },
    {
        "slug": "text-sangam-neithal-corpus-pattinappalai-and-natrinai-on-kattumaram-fishery",
        "file": "text-sangam-neithal-corpus-pattinappalai-and-natrinai-on-kattumaram-fishery.md",
        "category": "text",
        "name_en": "Sangam Neithal Corpus: Pattinappalai & Natrinai on Kattumaram Fishery",
        "name_ta": "சங்க நெய்தல் இலக்கியம் - பட்டினப்பாலை மற்றும் நற்றிணையில் கட்டுமரக் கடல் வேட்டை",
        "era": "Sangam Era",
        "year_start": -300,
        "year_end": 300,
        "thinai": "neithal",
        "summary_en": "Classical Tamil poetic testimony of the tied-log fishery: Pattinappalai's portrait of the Parathavar quarters of Kaveripoompattinam, where fishermen feast on the full-moon holiday, leaving their nets and boats idle; Natrinai, Akananuru and Kuruntokai Neithal poems depicting fishermen launching their craft (thimil, ambi, kattu-maram) at dawn through roaring white breakers, drying long nets on silver sandbars beside punnai and thazhai groves, and returning at dusk laden with ocean harvest under starry skies while the heroine waits by the backwaters.",
        "summary_ta": "கட்டுமர மீன்பிடி பற்றிய செவ்வியல் தமிழ்ப் பாடல் சான்றுகள்: காவிரிப்பூம்பட்டினத்துப் பரதவர் சேரியில் முழுநிலவு விடுமுறையில் வலையும் படகும் ஓய்ந்திருக்க மீனவர் விருந்துண்டதைப் பட்டினப்பாலை விவரிக்கிறது; விடியலில் முழங்கும் வெண்ணுரை அலைகளூடே திமில், அம்பி, கட்டுமரம் செலுத்தி, புன்னை தாழைக் கரையோர வெள்ளி மணல்மேட்டில் வலை உலர்த்தி, மாலையில் விண்மீன் வானின் கீழ் கடல் வளத்துடன் திரும்பும் மீனவரை நற்றிணை, அகநானூறு, குறுந்தொகை நெய்தல் பாடல்கள் போற்றுகின்றன.",
        "sources": [
            "Pattinappalai (Kadiyalur Uruthirangannanar)",
            "Natrinai (Neithal poems)",
            "Akananuru and Kuruntokai (Neithal poems)"
        ],
        "content": "# Sangam Neithal Corpus: Pattinappalai & Natrinai on Kattumaram Fishery\n\nThe **Neithal** (seashore) landscape of Sangam poetics is the world of the fisher folk, its mood the anxious waiting of lovers. Its poems preserve the oldest literary picture of the Tamil fishery.\n\n### 1. Pattinappalai\n- Kadiyalur Uruthirangannanar's **Pattinappalai**, praising Karikal Chola's port **Kaveripoompattinam** (Puhar), describes the **Parathavar** quarter by the shore: fishermen who, on the **full-moon festival day**, leave the sea, lay aside their nets and boats, and feast on fish and toddy, play on the sands and worship with the women of the shore.\n\n### 2. Natrinai, Akananuru and Kuruntokai\n- Neithal poems picture the men **launching their craft** (*thimil*, *ambi*, tied-log **kattu-maram**) **at dawn** through **roaring white breakers**, the waves \"bursting like scattered pearls\".\n- They describe long **nets spread to dry on silver sandbars**, fish laid out on the sand, the shade of **punnai** and **thazhai** (screwpine) groves, and the flocks of herons and crabs of the backwaters.\n- At dusk the craft **return laden with the ocean's harvest** under the **starry sky**, the lamps of the boats seen far out at sea, while the heroine stands on the dune watching the horizon for her man.\n"
    }
]

EDGES = [
    [
        "technology-lashed-log-kattumaram-fabrication-adzing-and-coir-binding",
        "produces",
        "artifact-traditional-four-log-kattumaram-watercraft-and-bamboo-spritsail-rigs",
        "material_culture",
        "Sangam Era to Modern Era",
        "Adzed Perumaram and Vagai logs bound with oiled coir become the four-log kattumaram",
        "Craft Observation"
    ],
    [
        "technology-lashed-log-kattumaram-fabrication-adzing-and-coir-binding",
        "applies_concept",
        "concept-hydrodynamic-log-flexure-and-wave-energy-absorption-mechanics",
        "material_culture",
        "Sangam Era to Modern Era",
        "Metal-free coir lashing lets each log flex independently and absorb wave shock",
        "Naval Architecture Studies"
    ],
    [
        "technology-kattumaram-surf-breaking-navigation-spritsail-rigging-and-steering",
        "utilizes",
        "artifact-two-bladed-paddling-thuzhai-oars-drift-anchors-and-coir-fish-baskets",
        "material_culture",
        "Sangam Era to Modern Era",
        "Surf launches and offshore steering rely on thuzhai paddles, steer oars and stone sea-anchors",
        "Ethnoarchaeology"
    ],
    [
        "technology-kattumaram-surf-breaking-navigation-spritsail-rigging-and-steering",
        "applies_concept",
        "concept-neithal-stellar-swell-navigation-and-parathavar-oceanic-sensory-lore",
        "material_culture",
        "Sangam Era to Modern Era",
        "Sailing by spritsail and steer oar beyond sight of land depends on stars, named winds and swell lore",
        "Maritime Ethnography"
    ],
    [
        "artifact-traditional-four-log-kattumaram-watercraft-and-bamboo-spritsail-rigs",
        "embodies",
        "concept-hydrodynamic-log-flexure-and-wave-energy-absorption-mechanics",
        "material_culture",
        "Sangam Era to Modern Era",
        "The unswampable, self-righting four-log bundle embodies compliant-hull wave absorption",
        "Naval Architecture Studies"
    ],
    [
        "concept-sangam-maritime-perum-kadal-voyaging-and-parathavar-harpoon-fishing",
        "depends_on",
        "concept-neithal-stellar-swell-navigation-and-parathavar-oceanic-sensory-lore",
        "material_culture",
        "Sangam Era to Modern Era",
        "Multi-day deep-sea harpoon hunts beyond sight of land required stellar and swell wayfinding",
        "Literary Analysis"
    ],
    [
        "institution-coromandel-parathavar-maritime-guilds-and-kattumaram-ateliers",
        "operates_in",
        "place-manapad-ancient-neithal-kattumaram-and-surf-navigation-haven",
        "material_culture",
        "Sangam Era to Modern Era",
        "Manapad's sea council and hereditary ateliers sustain its kattumaram lineages",
        "Historical Geography"
    ],
    [
        "institution-coromandel-parathavar-maritime-guilds-and-kattumaram-ateliers",
        "sustains",
        "technology-lashed-log-kattumaram-fabrication-adzing-and-coir-binding",
        "material_culture",
        "Sangam Era to Modern Era",
        "Master wrights of the guild ateliers pass down log selection, adzing and lashing knowledge",
        "Craft Observation"
    ],
    [
        "place-manapad-ancient-neithal-kattumaram-and-surf-navigation-haven",
        "cultivates",
        "technology-kattumaram-surf-breaking-navigation-spritsail-rigging-and-steering",
        "material_culture",
        "Sangam Era to Modern Era",
        "Manapad's reef-wrapped surf swells are the proving ground of surf-breaking kattumaram seamanship",
        "Geographical Survey"
    ],
    [
        "text-sangam-neithal-corpus-pattinappalai-and-natrinai-on-kattumaram-fishery",
        "documents",
        "concept-sangam-maritime-perum-kadal-voyaging-and-parathavar-harpoon-fishing",
        "material_culture",
        "Sangam Era",
        "Natrinai and Akananuru Neithal poems record Parathavar dawn launches and heroic sea-hunts",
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
