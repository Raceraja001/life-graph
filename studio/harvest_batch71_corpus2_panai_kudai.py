#!/usr/bin/env python3
"""
Harvester: Batch 71 Corpus 2 - Ancient Tamil Palm Leaf Umbrella Panai Kudai & Basketry Craft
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
        "slug": "technology-tender-palmyra-leaflet-steaming-sun-bleaching-and-strip-slicing",
        "file": "technology-tender-palmyra-leaflet-steaming-sun-bleaching-and-strip-slicing.md",
        "category": "technology",
        "name_en": "Tender Palmyra Leaflet Herb-Steaming, Open-Air Sun-Bleaching & Calibrated Strip Slicing",
        "name_ta": "குருத்தோலை மூலிகை அவிப்பு, வெயிலில் வெளுத்தல் மற்றும் அளவுமுறை இழை பிளக்கும் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "neithal",
        "summary_en": "Manapad coastal preparation of tender palmyra spear leaflets for panai kudai umbrella and kottan basket plaiting: the unopened ivory crown frond is cut at dawn and stood inside a lidded earthen steaming vat over a simmering herb decoction of neem, tulsi and veppalai bark so that medicated vapour relaxes the folded lamina and sterilises it against silverfish and borer beetle, then the opened leaflets are pegged flat on the white quartz sand of the Manapad bluff through an alternating seven-day dew-and-sun bleaching cycle in which night dew swells the cuticle and noon glare oxidises the chlorophyll until the strip turns bone-ivory, and finally each leaflet is drawn through a calibrated multi-blade iron strip gauge, the pattai cheevu slicing comb, which splits it into ribbon strips of fixed finger-width viral grades: hair-fine twelve-to-the-inch strips for gift kottan, medium strips for betel pouches, and broad palm-width strips for umbrella lining.",
        "summary_ta": "பனைக் குடை மற்றும் கொட்டான் கூடை பின்னுவதற்கு மணப்பாடு கடலோரத்தில் குருத்தோலை பக்குவப்படுத்தும் முறை: விரியாத வெண்மையான குருத்து மட்டையை விடியற்காலையில் அறுத்து, வேம்பு, துளசி மற்றும் வெப்பாலைப் பட்டை கொதிக்கும் மூலிகைக் கஷாயத்தின் மேல் மூடிய மண் அவிப்புக் கலனில் நிறுத்தி, மருத்துவ ஆவி ஓலையின் மடிப்புகளைத் தளர்த்தி வெள்ளிமீன் மற்றும் துளைப்பான் வண்டுகளிடமிருந்து காக்கிறது; பின் விரித்த ஓலைகளை மணப்பாடு மணற்பாறைக் கரையின் வெண்மணலில் ஏழு நாள் பகல் வெயில் - இரவுப் பனி மாறுமுறைச் சுற்றில் ஆணியிட்டுப் பரப்பி, பச்சையம் முழுதும் நீங்கி ஓலை தந்த வெண்ணிறமாகும் வரை வெளுத்து; இறுதியில் ஒவ்வோர் ஓலையையும் அளவுமுறைக் கொண்ட பல கத்தி இரும்புச் சீப்பாகிய பட்டைச் சீவு வழியே இழுத்து, பரிசுக் கொட்டானுக்கு நுண்ணிய இழை, வெற்றிலைப் பெட்டிக்கு இடைத்தர இழை, குடை வேய்தலுக்கு அகன்ற இழை என விரற்கிடை அளவுப்படி பிளத்தல்.",
        "sources": [
            "Tinnevelly District Gazetteer (Pate, 1917)",
            "Tamil Nadu Palm Products Development Board, Leaf Craft Processing Manual",
            "Oral Testimony of Manapad Kuruthu Olai Bleachers and Strip Slicers"
        ],
        "content": "# Tender Palmyra Leaflet Herb-Steaming, Open-Air Sun-Bleaching & Calibrated Strip Slicing\n\nOn the Manapad bluff the plaiting strip is made, not merely gathered: the tender spear frond passes through **herb vapour, sand bleaching and a calibrated slicing comb** before any weaver touches it.\n\n### 1. The Lidded Herb Steaming Vat (*மூலிகை அவிப்பு*)\n- The **unopened ivory crown frond** is cut at dawn, bundled, and stood upright inside a **lidded earthen steaming vat** set over a simmering decoction of **neem, tulsi and veppalai bark**.\n- The medicated vapour **relaxes the folded lamina** so segments open without cracking, and leaves a bitter residue that **sterilises the leaf against silverfish and borer beetle** — a vapour cure, never a turmeric boil.\n\n### 2. Seven-Day Dew-and-Sun Bleaching (*பனி-வெயில் வெளுத்தல்*)\n- Opened leaflets are **pegged flat on the white quartz sand** of the bluff for an **alternating seven-day cycle**: night **dew swells the cuticle**, noon glare **oxidises the chlorophyll**.\n- Cycle by cycle the green drains away until the strip is **bone-ivory** and uniformly supple, the reflected glare off pale sand bleaching both faces at once.\n\n### 3. The Pattai Cheevu Slicing Comb (*பட்டைச் சீவு*)\n- Each leaflet is drawn through a **calibrated multi-blade iron strip gauge**, the **pattai cheevu**, whose fixed blade spacing slices ribbon strips to **finger-width (viral) grades**.\n- Three standard grades leave the comb: **hair-fine strips at twelve to the inch** for gift kottan, **medium strips** for betel pouches, and **broad palm-width strips** for umbrella lining.\n"
    },
    {
        "slug": "technology-conical-panai-kudai-umbrella-ribbing-and-plaiting-architecture",
        "file": "technology-conical-panai-kudai-umbrella-ribbing-and-plaiting-architecture.md",
        "category": "technology",
        "name_en": "Conical Panai Kudai Bamboo Rib Architecture, Leaf Double-Lining & Waterproof Plaiting",
        "name_ta": "கூம்பு வடிவ பனைக் குடை மூங்கில் விலா எலும்புச் சட்டகம், இரு அடுக்கு ஓலை வேய்தல் மற்றும் நீர்ப்புகா பின்னல் நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "neithal",
        "summary_en": "Structural fabrication of the rigid conical panai kudai as a framed shell rather than a braided mat: sixteen to twenty-four split bamboo ribs are socketed into a turned wooden apex hub collar (naduvu valayam) and splayed to a fixed sixty-degree apex half-angle, their tips sprung into a steam-bent bamboo tension hoop so the cone holds its taper under load; the roof is then double-lined with two opposed layers of bleached leaflet laid with reversed grain, the upper course shingled so every midrib overlaps the seam of the course beneath it in the manner of roof tiles, so that any water passing the first lamina is turned by the second; the layers are stitched to the ribs with palmyra naar in a running spiral twill plait, the apex is capped with a wax-and-lime luted crown button, and the rim is whipped with a naar selvedge binding that sheds the drip line clear of the wearer.",
        "summary_ta": "பனைக் குடையை மடிப்புப் பாயாக அன்றி சட்டகம் கொண்ட கூம்புக் கூரையாகக் கட்டும் முறை: பதினாறு முதல் இருபத்துநான்கு பிளந்த மூங்கில் விலாக்கள் திருகிய மரத்தாலான நடுவு வளையத்தில் பொருத்தப்பட்டு, அறுபது பாகைக் கூம்பு அரைக்கோணத்தில் விரிக்கப்பட்டு, அவற்றின் நுனிகள் ஆவியில் வளைத்த மூங்கில் இறுக்க வட்டத்தில் சொருகப்படுகின்றன; பின் வெளுத்த ஓலை இரண்டு எதிர்த் திசை அடுக்குகளாக, ஒவ்வோர் அடுக்கின் நடுநரம்பும் கீழ் அடுக்கின் இணைப்பை ஓட்டுக் கூரை போல மூடுமாறு வேயப்படுகிறது - முதல் அடுக்கைக் கடந்த நீரை இரண்டாம் அடுக்கு திருப்பியடிக்கிறது; அடுக்குகள் பனை நாரால் சுருள் முறுக்குப் பின்னலில் விலாக்களுடன் தைக்கப்பட்டு, உச்சி மெழுகு-சுண்ணாம்புக் குமிழால் மூடப்பட்டு, விளிம்பு நார் ஓரக் கட்டால் சுற்றப்பட்டு நீர்த்துளி அணிபவரை விட்டு விலகி விழுமாறு செய்யப்படுகிறது.",
        "sources": [
            "Tinnevelly District Gazetteer (Pate, 1917)",
            "Census of India, Monograph on Tamil Leaf and Cane Industries",
            "Oral Testimony of Manapad and Tiruchendur Panai Kudai Framers"
        ],
        "content": "# Conical Panai Kudai Bamboo Rib Architecture, Leaf Double-Lining & Waterproof Plaiting\n\nThe field kudai of the Tamil coast is **built like a roof, not folded like a mat**: a rib cage first, a double leaf skin second.\n\n### 1. The Apex Hub Collar and Rib Cage (*நடுவு வளையம்*)\n- **Sixteen to twenty-four split bamboo ribs** are socketed into a turned wooden **apex hub collar** (*naduvu valayam*) and splayed to a fixed **sixty-degree apex half-angle**.\n- Rib tips are sprung into a **steam-bent bamboo tension hoop**; the hoop in compression and the ribs in bending hold the **taper rigid under rain load and gust**.\n\n### 2. Double-Lining with Reversed Grain (*இரு அடுக்கு வேய்தல்*)\n- Two **opposed layers of bleached leaflet** are laid with **reversed grain** — the lower course radial, the upper course crossing it.\n- The upper course is **shingled like roof tiles**, each **midrib overlapping the seam below**, so water that slips the first lamina is **turned aside by the second**.\n\n### 3. Spiral Twill Stitching and Rim Whipping (*சுருள் பின்னல்*)\n- Both layers are stitched down to the ribs with **palmyra naar in a running spiral twill plait** that locks the skin without piercing a drainage channel.\n- The apex takes a **wax-and-lime luted crown button**; the rim is **whipped with a naar selvedge binding** that throws the **drip line clear of the wearer's shoulders**.\n"
    },
    {
        "slug": "artifact-traditional-conical-panai-kudai-umbrellas-and-waterproof-field-hats",
        "file": "artifact-traditional-conical-panai-kudai-umbrellas-and-waterproof-field-hats.md",
        "category": "artifact",
        "name_en": "Traditional Conical Palm Leaf Umbrellas, Ribbed Shepherd Canopies & Agrarian Field Rain-Hats",
        "name_ta": "பாரம்பரிய கூம்பு வடிவ பனைக் குடைகள், இடையர் உறை குடைகள் மற்றும் உழவர் மழைத் தொப்பிகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "neithal",
        "summary_en": "The finished rain gear of the Tamil countryside graded by span and by how it is carried: the hand-held panai kudai of one to two span diameter gripped by a stub bamboo haft; the great four-span idaiyar urai kudai, the shepherd's back-canopy, a long ribbed leaf shell slung over the shoulders and lashed across the chest with a naar breast cord so that it roofs both the standing herdsman and the lamb carried under it while leaving both hands free for crook and sling; and the thalai kudai field rain-hat, a shallow unribbed leaf cone bound to a woven cane head-cradle that sits on the crown of the head like a helmet so a transplanting farmer can stoop all day in drizzle; each piece is a repairable object whose worn leaf skin is stripped and re-shingled over the same bamboo rib cage season after season.",
        "summary_ta": "தமிழ்க் கிராமத்தின் மழைக் கருவிகள் அவற்றின் சாண் அளவு மற்றும் தாங்கும் முறையால் வகைப்படுகின்றன: ஒன்று முதல் இரண்டு சாண் விட்டமுள்ள, குறுகிய மூங்கில் கைப்பிடியால் பிடிக்கப்படும் கைக் குடை; நான்கு சாண் அளவுள்ள பெரிய இடையர் உறை குடை - தோள்மீது சாத்தி, நெஞ்சின்மீது நார்க் கயிற்றால் கட்டப்படும் நீண்ட விலா ஓலை உறை, இது நின்ற இடையனையும் அவன் மடியில் சுமக்கும் ஆட்டுக்குட்டியையும் ஒருங்கே மூடி, கைகள் இரண்டையும் கோல், கவண் ஆகியவற்றுக்கு விடுவிக்கிறது; மேலும் தலைக் குடை என்னும் மழைத் தொப்பி - விலா இல்லாத தட்டையான ஓலைக் கூம்பு, பிரம்புத் தலை வளையத்தில் பொருத்தப்பட்டு தலைமீது தொப்பி போல அமர்வதால், நடவு செய்யும் உழவன் நாள் முழுதும் தூறலில் குனிந்து வேலை செய்ய இயலும்; ஒவ்வொன்றும் பழுதுபார்க்கத்தக்க பொருள் - தேய்ந்த ஓலைத் தோல் களையப்பட்டு, அதே மூங்கில் விலாச் சட்டகத்தின்மீது பருவம் தோறும் மீண்டும் வேயப்படுகிறது.",
        "sources": [
            "Castes and Tribes of Southern India (Thurston, 1909)",
            "Tinnevelly District Gazetteer (Pate, 1917)",
            "Oral Testimony of Tiruchendur Coast Shepherds and Paddy Transplanters"
        ],
        "content": "# Traditional Conical Palm Leaf Umbrellas, Ribbed Shepherd Canopies & Agrarian Field Rain-Hats\n\nThe kudai of the countryside is **graded by span and by how the body carries it** — hand, shoulder, or head.\n\n### 1. The Hand-Held Kudai (*கைக் குடை*)\n- **One to two span** across, gripped by a **stub bamboo haft** socketed into the apex hub: the market and walking umbrella, light enough for a child to carry.\n\n### 2. The Shepherd's Back-Canopy (*இடையர் உறை குடை*)\n- A great **four-span ribbed leaf shell** slung over the shoulders and **lashed across the chest with a naar breast cord**.\n- It roofs the **standing herdsman and the lamb carried under it** at once, and leaves **both hands free** for crook and sling — the shelter a man wears while watching a flock in the rain.\n\n### 3. The Thalai Kudai Field Rain-Hat (*தலைக் குடை*)\n- A **shallow unribbed leaf cone** bound to a **woven cane head-cradle** that seats on the crown like a helmet.\n- The transplanting farmer can **stoop all day in drizzle**, hands in the mud, the hat turning with the head.\n\n### 4. Repairable by Design (*பழுது நீக்கம்*)\n- Every piece is **re-skinnable**: the worn leaf is stripped and **re-shingled over the same bamboo rib cage**, season after season, so the frame long outlives its thatch.\n"
    },
    {
        "slug": "artifact-tightly-plaited-palm-leaf-kottan-baskets-and-grain-storage-petti",
        "file": "artifact-tightly-plaited-palm-leaf-kottan-baskets-and-grain-storage-petti.md",
        "category": "artifact",
        "name_en": "Fine Checkered Kottan Gift Baskets, Betel Pouches & Large Palmyra Leaf Grain Storage Petti",
        "name_ta": "நுண்ணிய கொட்டான் கூடைகள், வெற்றிலைப் பெட்டிகள் மற்றும் பெரிய பனை ஓலை தானியக் களஞ்சியப் பெட்டிகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "neithal",
        "summary_en": "The plaited vessel range of the Manapad coastal weavers, graded from gift ware to granary: the small double-walled kottan gift basket worked at twelve hair-fine strips to the inch in a tight checker so dense it holds dry salt without leaking, carried to betrothals heaped with fruit; the flat hinged vetrilai pettagam betel pouch, a slim lidded sleeve of medium strip that keeps betel leaf, areca and lime moist in a fisherman's waistband at sea; and the large palmyra leaf grain storage petti of three to ten marakkal capacity, a shoulder-high coiled and plaited bin whose double skin is interlined with wood ash and dried neem leaf and whose rim is lime-luted against the salt-laden coastal air, in which paddy, millet and dried fish were held through the north-east monsoon.",
        "summary_ta": "மணப்பாடு கடலோரக் கைவினைஞரின் பின்னல் கலன் வரிசை, பரிசுப் பொருளிலிருந்து களஞ்சியம் வரை: அங்குல அளவில் பன்னிரண்டு நுண்ணிய இழைகள் என இறுக்கமாகப் பின்னப்பட்ட, உப்பையும் சிந்தாமல் தாங்கும் சிறிய இரட்டைச் சுவர்க் கொட்டான் பரிசுக் கூடை - நிச்சயதார்த்தங்களுக்குப் பழங்கள் நிரம்பக் கொண்டுசெல்லப்படுவது; மீனவன் இடுப்புக் கச்சையில் கடலில் வெற்றிலை, பாக்கு, சுண்ணாம்பை ஈரமாகக் காக்கும் மெல்லிய மூடியுடைய வெற்றிலைப் பெட்டகம்; மற்றும் மூன்று முதல் பத்து மரக்கால் கொள்ளளவுள்ள பெரிய பனை ஓலைத் தானியப் பெட்டி - தோள் உயர சுருளிட்டுப் பின்னப்பட்ட இரட்டைச் சுவர் களஞ்சியம், அதன் இடைவெளியில் மரச் சாம்பலும் உலர்ந்த வேப்பிலையும் அடைக்கப்பட்டு, விளிம்பு உவர்க் காற்றுக்கு எதிராகச் சுண்ணாம்பால் பூசப்பட்டு, வடகிழக்குப் பருவமழை முழுதும் நெல், கேழ்வரகு, கருவாடு ஆகியவை பாதுகாக்கப்பட்டன.",
        "sources": [
            "Census of India, Monograph on Tamil Leaf and Cane Industries",
            "Tamil Nadu Palm Products Development Board, Leaf Craft Processing Manual",
            "Oral Testimony of Manapad Coastal Kottan Plaiters"
        ],
        "content": "# Fine Checkered Kottan Gift Baskets, Betel Pouches & Large Palmyra Leaf Grain Storage Petti\n\nFrom a single bleached strip the Manapad weaver makes **gift ware, pocket ware and granary ware** — the grade of the strip decides which.\n\n### 1. The Double-Walled Gift Kottan (*பரிசுக் கொட்டான்*)\n- Worked at **twelve hair-fine strips to the inch** in a **tight checker**, double-walled, so dense it will **hold dry salt without leaking**.\n- Carried to **betrothals and temple offerings** heaped with fruit, the lid telescoping down over the walls.\n\n### 2. The Vetrilai Pettagam Betel Pouch (*வெற்றிலைப் பெட்டகம்*)\n- A **flat hinged sleeve of medium strip** that keeps **betel leaf, areca and lime moist** in a fisherman's waistband at sea, slim enough to sit against the hip under a wet cloth.\n\n### 3. The Grain Storage Petti (*தானியப் பெட்டி*)\n- A **shoulder-high coiled and plaited bin** of **three to ten marakkal** capacity.\n- Its **double skin is interlined with wood ash and dried neem leaf** against weevil, and the **rim is lime-luted** against the **salt-laden coastal air**.\n- Paddy, millet and **dried fish** were held in it through the **north-east monsoon**.\n"
    },
    {
        "slug": "concept-conical-geometry-rain-shedding-hydrodynamics-and-wind-deflection",
        "file": "concept-conical-geometry-rain-shedding-hydrodynamics-and-wind-deflection.md",
        "category": "concept",
        "name_en": "Conical Shedding Geometry, Aerodynamic Wind Deflection & Cuticular Wax Hydrophobicity",
        "name_ta": "கூம்பு வடிவ நீர் வடிதல் பாய்மவியல், காற்று விலகல் காற்றியக்கவியல் மற்றும் ஓலை மெழுகு நீர்விலக்கும் தன்மை",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "neithal",
        "summary_en": "The physics that makes a leaf cone outperform a flat shield: the sixty-degree apex half-angle keeps every point of the roof steeper than the critical sliding angle of a water film, so impact droplets never pool but join a thin radial sheet flow that accelerates down the midrib grooves and is thrown clear at the rim drip line; the epicuticular wax platelets of Borassus flabellifer hold a static contact angle near one hundred and five degrees, so drops bead and roll rather than wet and wick through the plait, and the double-lined shingle lap defeats capillary creep at the seams; and because the cone presents a sloping surface to the wind instead of a bluff plate, the pressure resultant is deflected along the shell and the leeward vortex shedding that would flip a flat parasol is suppressed, while the ribs feel only compressive hoop load in a gust.",
        "summary_ta": "தட்டையான தட்டைவிடக் கூம்பு வடிவக் கூரை சிறப்பாகச் செயல்படுவதன் இயற்பியல்: அறுபது பாகைக் கூம்பு அரைக்கோணம், கூரையின் ஒவ்வொரு புள்ளியையும் நீர்ப் படலம் வழுக்கும் முனைக் கோணத்தைக் காட்டிலும் செங்குத்தாக வைப்பதால், விழும் துளிகள் தேங்காமல் மெல்லிய ஆரப் படல ஓட்டமாக நடுநரம்புப் பள்ளங்களில் விரைந்திறங்கி விளிம்பில் வெளியே வீசப்படுகின்றன; பனை ஓலையின் மேல்தோல் மெழுகுத் தகடுகள் நூற்றைந்து பாகை அளவு நிலைத் தொடுகோணத்தைத் தருவதால் துளிகள் நனைத்து ஊடுருவாமல் உருண்டோடுகின்றன, இரு அடுக்கு ஓட்டு இணைப்பு நுண்குழாய் ஊடுருவலைத் தடுக்கிறது; மேலும் கூம்பு காற்றுக்குச் சரிவான மேற்பரப்பைக் காட்டுவதால், அழுத்த விளைவு ஓட்டின் வழியே விலக்கப்பட்டு, தட்டையான குடையைத் தலைகீழாகப் புரட்டும் பின்புற சுழல் உருவாக்கம் அடக்கப்படுகிறது; விலாக்கள் காற்றடிக்கும்போது அமுக்க வட்ட விசையை மட்டுமே உணர்கின்றன.",
        "sources": [
            "Indian Institute of Science, Studies in Thin Film Sheet Flow on Inclined Surfaces",
            "Journal of Plant Physiology, Epicuticular Wax and Leaf Surface Wettability",
            "Central Building Research Institute, Wind Loads on Conical Roof Forms"
        ],
        "content": "# Conical Shedding Geometry, Aerodynamic Wind Deflection & Cuticular Wax Hydrophobicity\n\nThree effects, acting together, are why the **cone beats the flat shield** in monsoon rain.\n\n### 1. Steeper Than the Sliding Angle (*வடிதல் கோணம்*)\n- The **sixty-degree apex half-angle** keeps **every point of the roof steeper than the critical sliding angle** of a water film.\n- Impact droplets therefore **never pool**: they merge into a **thin radial sheet flow** that accelerates down the **midrib grooves** and is thrown clear at the **rim drip line**.\n\n### 2. Wax Platelets and Capillary Defeat (*மெழுகு நீர்விலக்கம்*)\n- The **epicuticular wax platelets** of *Borassus flabellifer* hold a **static contact angle near 105 degrees** — drops **bead and roll** instead of wetting and wicking through the plait.\n- At the seams the **double-lined shingle lap defeats capillary creep**, the one path water could still take.\n\n### 3. Deflection Instead of Drag (*காற்று விலகல்*)\n- A cone presents a **sloping surface, not a bluff plate**: the **pressure resultant is deflected along the shell**.\n- The **leeward vortex shedding that flips a flat parasol is suppressed**, and in a gust the ribs feel only **compressive hoop load** rather than a lifting moment.\n"
    },
    {
        "slug": "concept-manapad-marine-littoral-sun-drying-and-palmyra-canopy-ecology",
        "file": "concept-manapad-marine-littoral-sun-drying-and-palmyra-canopy-ecology.md",
        "category": "concept",
        "name_en": "Manapad Sandstone Littoral Salt-Breeze Microclimate, Sun-Curing & Palmyrah Canopy Density",
        "name_ta": "மணப்பாடு கடலோர மணற்பாறை உப்புக் காற்று தட்பவெப்பம், வெயில் உலர்த்தல் மற்றும் பனைமரச் சூழலியல்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "neithal",
        "summary_en": "Why the Manapad headland cures leaf better than the interior: the calcareous red sandstone bluff and its teri dune apron radiate stored heat upward while the pale quartz sand reflects glare onto the underside of spread leaflets, so both faces bleach at once under an annual solar flux among the highest on the Tamil coast; the steady salt-laden onshore south-west breeze that crosses the promontory for most of the year holds afternoon relative humidity low and keeps air moving over the drying beds, so leaf dries by convection without the mildew blooms of still inland yards, while the airborne salt film itself discourages fungus; and behind the shore the shallow calcareous water table carries a dense self-seeded palmyrah canopy of well over a hundred mature Borassus stems to the hectare, each tree yielding a usable spear frond at intervals, so the raw strip supply stands within a bullock-cart hour of every weaving cottage.",
        "summary_ta": "உள்நாட்டைக் காட்டிலும் மணப்பாடு முனையில் ஓலை சிறப்பாகப் பக்குவமாவதன் காரணம்: சுண்ணாம்புச் செம்மணற்பாறைக் குன்றும் அதன் தேரி மணல் விரிவும் தேக்கிய வெப்பத்தை மேல்நோக்கிக் கதிர்வீசுகின்றன, வெளிறிய படிகமணல் ஒளியைப் பரப்பிய ஓலையின் அடிப்பக்கத்தில் எதிரொளிப்பதால் இரு பக்கமும் ஒருசேர வெளுக்கிறது - தமிழ்க் கடற்கரையில் மிக உயர்ந்த ஆண்டுச் சூரியக் கதிர்வீச்சுப் பகுதிகளில் இதுவும் ஒன்று; ஆண்டின் பெரும்பகுதி முனையைக் கடக்கும் உப்புக் கலந்த தென்மேற்குக் கடல் காற்று பிற்பகல் ஈரப்பதனைக் குறைவாக வைத்து, உலர்த்தும் பாத்திகள்மீது காற்றை இயங்கவைப்பதால், அசையாத உள்நாட்டு முற்றங்களின் பூஞ்சைத் தொற்று இன்றி ஓலை வெப்பச்சலனத்தால் உலர்கிறது, காற்றில் கலந்த உப்புப் படலமும் பூஞ்சையைத் தடுக்கிறது; கரைக்குப் பின் ஆழமற்ற சுண்ணாம்பு நீர்மட்டம் ஹெக்டேருக்கு நூறுக்கும் மேற்பட்ட முதிர்ந்த பனைகள் என அடர்ந்த தானே முளைத்த பனைமரச் சூழலைத் தாங்குவதால், ஒவ்வொரு பட்டறையிலிருந்தும் ஒரு மாட்டு வண்டி நேரத்திற்குள் மூலப்பொருள் கிடைக்கிறது.",
        "sources": [
            "Geological Survey of India, Teri and Calcareous Sandstone Formations of the Tamil Coast",
            "India Meteorological Department, Coastal Tamil Nadu Solar Radiation and Humidity Normals",
            "All India Coordinated Research Project on Palms, Borassus Stand Density Survey"
        ],
        "content": "# Manapad Sandstone Littoral Salt-Breeze Microclimate, Sun-Curing & Palmyrah Canopy Density\n\nThe bluff is a **drying floor as much as a landform** — geology, breeze and canopy all feed the strip trade.\n\n### 1. Heat From Below, Glare From the Sand (*வெயில் உலர்த்தல்*)\n- The **calcareous red sandstone bluff** and its **teri dune apron radiate stored heat upward**, while the **pale quartz sand reflects glare onto the underside** of spread leaflets.\n- **Both faces bleach at once**, under an **annual solar flux among the highest on the Tamil coast**.\n\n### 2. The Salt-Laden Onshore Breeze (*உப்புக் காற்று*)\n- A **steady south-west onshore breeze** crosses the promontory most of the year, holding **afternoon relative humidity low** and keeping air moving across the drying beds.\n- Leaf dries by **convection without the mildew blooms of still inland yards**; the **airborne salt film itself discourages fungus**.\n\n### 3. Canopy Density and Haulage (*பனைச் சூழலியல்*)\n- A **shallow calcareous water table** behind the shore supports a **dense self-seeded palmyrah canopy — well over a hundred mature Borassus stems to the hectare**.\n- Each tree yields a usable **spear frond at intervals**, so raw strip stands **within a bullock-cart hour of every weaving cottage**.\n"
    },
    {
        "slug": "concept-sangam-shepherds-and-farmers-panai-kudai-weatherproofing-customs",
        "file": "concept-sangam-shepherds-and-farmers-panai-kudai-weatherproofing-customs.md",
        "category": "concept",
        "name_en": "Sangam Mullai Shepherds and Marutham Farmers Pastoral Kudai Customs and Field Lore",
        "name_ta": "சங்ககால முல்லை ஆயர் மற்றும் மருத உழவர் பனைக் குடை மரபுகள் மற்றும் வாழ்வியல் பயன்பாடுகள்",
        "era": "Sangam Era to Medieval Era",
        "year_start": -300,
        "year_end": 1600,
        "thinai": "mullai",
        "summary_en": "The social life of the leaf umbrella in the two thinai that used it hardest: among Mullai aayar and idaiyar herding folk the kudai is personal kit, cut and re-skinned by the herdsman himself before the kar rains, slung on the crook when dry, pitched nose-down as a windbreak over the night fire at the cattle pen, and lent to a stranger on the grazing track as an unrefusable courtesy; among Marutham uzhavar paddy farmers it is household gear, a new kudai plaited for each transplanting season and stacked in the eaves of the threshing shed, carried over the plough shoulder at dawn, held above the seed basket so the grain is kept dry at sowing, and given with the bride's goods as a working gift; and in both the leaf kudai marks the common man exactly as the white parasol marks the king, a distinction Sangam poets use deliberately.",
        "summary_ta": "பனைக் குடையை மிக அதிகமாகப் பயன்படுத்திய இரு திணைகளில் அதன் சமூக வாழ்வு: முல்லைத் திணை ஆயர், இடையர் மரபில் குடை தனிப்பட்ட கருவி - கார் மழைக்கு முன் இடையனே அதை வெட்டி மீண்டும் வேய்வான், வறண்ட நாளில் கோலில் சாத்துவான், இரவில் ஆட்டுத் தொழுவத்து நெருப்புக்கு மேல் தலைகீழாகக் குத்தி காற்றுத் தடுப்பாக்குவான், மேய்ச்சல் வழியில் அயலானுக்கு மறுக்கமுடியாத மரியாதையாக இரவல் தருவான்; மருதத் திணை உழவர் மரபில் அது இல்லத்துப் பொருள் - நடவுப் பருவத்திற்கு ஒரு புதுக் குடை பின்னப்பட்டு, போரடிக்கும் கொட்டகையின் விட்டத்தில் அடுக்கப்படும், விடியலில் ஏர்த் தோளில் சுமக்கப்படும், விதைப்பின்போது விதைக் கூடைக்கு மேல் பிடித்து தானியம் ஈரமாகாமல் காக்கப்படும், மணமகள் சீருடனும் உழைப்புப் பரிசாக அளிக்கப்படும்; இரண்டிலும், வெண்கொற்றக் குடை அரசனைக் குறிப்பதுபோல ஓலைக் குடை சாமானியனைக் குறிக்கிறது - சங்கப் புலவர் வேண்டுமென்றே பயன்படுத்தும் வேறுபாடு.",
        "sources": [
            "Kuruntokai (Sangam Anthology)",
            "Akananuru (Sangam Anthology)",
            "Tamil Lexicon, University of Madras"
        ],
        "content": "# Sangam Mullai Shepherds and Marutham Farmers Pastoral Kudai Customs and Field Lore\n\nThe leaf kudai belongs to **two thinai above all** — the pasture and the paddy field — and each handles it differently.\n\n### 1. Mullai Herding Custom (*முல்லை ஆயர் மரபு*)\n- Among **aayar and idaiyar** the kudai is **personal kit**, cut and **re-skinned by the herdsman himself before the kar rains**.\n- Dry days it is **slung on the crook**; at night it is **pitched nose-down as a windbreak over the fire** at the cattle pen.\n- On the grazing track it is **lent to a stranger as an unrefusable courtesy** — refusing shelter is a shame recorded in verse.\n\n### 2. Marutham Farming Custom (*மருத உழவர் மரபு*)\n- Among **uzhavar paddy farmers** it is **household gear**: a **new kudai plaited each transplanting season** and **stacked in the eaves of the threshing shed**.\n- It rides the **plough shoulder at dawn**, is **held above the seed basket at sowing** to keep grain dry, and goes **with the bride's goods as a working gift**.\n\n### 3. The Leaf Against the White Parasol (*ஓலைக் குடை - வெண்குடை*)\n- In both thinai the **leaf kudai marks the common man** exactly as the **white parasol marks the king** — a contrast **Sangam poets use deliberately**.\n"
    },
    {
        "slug": "institution-manapad-traditional-palmyra-leaf-craft-and-basket-weaving-cottages",
        "file": "institution-manapad-traditional-palmyra-leaf-craft-and-basket-weaving-cottages.md",
        "category": "institution",
        "name_en": "Manapad Coastal Palmyra Leaf Weavers Guilds and Traditional Basketry Cooperative Cottages",
        "name_ta": "மணப்பாடு கடலோர பனை ஓலைக் கைவினைஞர் சங்கங்கள் மற்றும் பாரம்பரிய கூடைக் கூட்டுறவுப் பட்டறைகள்",
        "era": "Medieval to Modern Era",
        "year_start": 1000,
        "year_end": 2026,
        "thinai": "neithal",
        "summary_en": "The craft order of the Manapad coast, organised as household cottages rather than a temple guild: hereditary Parathavar and Nadar leaf-working families hold customary cutting rights over named palmyrah clumps behind the bluff, work in open verandah pattarai where the men frame bamboo rib cages and the women and aachis plait the strip, and train by sitting a child beside the mother to plait practice squares until the twelve-strip checker comes even; a headman settles strip grading disputes and fixes the season rate against the Tiruchendur and Kulasekharapatnam markets; and since the mid twentieth century the same households have been enrolled in registered leaf-craft cooperative societies and Tamil Nadu Palm Products Development Board units that pool bleaching yards, buy spear frond in bulk, and route kudai and kottan to emporium and export sale.",
        "summary_ta": "மணப்பாடு கடலோரக் கைவினை அமைப்பு, கோயில் சங்கமாக அன்றி இல்லப் பட்டறைகளாக ஒழுங்குபடுத்தப்பட்டது: பரம்பரைப் பரதவர் மற்றும் நாடார் ஓலைத் தொழில் குடும்பங்கள் குன்றுக்குப் பின்னுள்ள பெயரிட்ட பனைத் தோப்புகள்மீது வழக்கமான வெட்டும் உரிமை கொண்டிருந்தன; திறந்த திண்ணைப் பட்டறைகளில் ஆண்கள் மூங்கில் விலாச் சட்டகம் அமைக்க, பெண்களும் ஆச்சிகளும் ஓலை இழை பின்னுவர்; பன்னிரண்டு இழைச் சதுரப் பின்னல் சமமாக வரும்வரை தாயின் அருகே அமர்ந்து பிள்ளை பயிற்சித் துண்டுகள் பின்னுவதே கற்பிக்கும் முறை; தலைவர் ஒருவர் இழைத் தரப் பிரிவு தகராறுகளைத் தீர்த்து, திருச்செந்தூர் மற்றும் குலசேகரப்பட்டினம் சந்தைகளுக்கு எதிராகப் பருவ விலையை நிர்ணயிப்பார்; இருபதாம் நூற்றாண்டின் நடுவிலிருந்து இதே குடும்பங்கள் பதிவுசெய்யப்பட்ட ஓலைக் கைவினைக் கூட்டுறவுச் சங்கங்களிலும், வெளுக்கும் களங்களைப் பகிர்ந்து குருத்து மட்டையை மொத்தமாக வாங்கி, குடை மற்றும் கொட்டானை அங்காடி மற்றும் ஏற்றுமதி விற்பனைக்கு அனுப்பும் தமிழ்நாடு பனைப் பொருள் வளர்ச்சி வாரிய அலகுகளிலும் இணைக்கப்பட்டுள்ளன.",
        "sources": [
            "Census of India, Monograph on Tamil Leaf and Cane Industries",
            "Tamil Nadu Palm Products Development Board, Cooperative Societies Register",
            "Oral Testimony of Manapad Leaf Craft Cottage Households"
        ],
        "content": "# Manapad Coastal Palmyra Leaf Weavers Guilds and Traditional Basketry Cooperative Cottages\n\nThe Manapad craft order is **a street of households, not a temple corporation**.\n\n### 1. Customary Cutting Rights (*வெட்டும் உரிமை*)\n- Hereditary **Parathavar and Nadar leaf-working families** hold **customary cutting rights over named palmyrah clumps** behind the bluff — the tree, not the land, is the inherited asset.\n\n### 2. The Verandah Pattarai (*திண்ணைப் பட்டறை*)\n- Work is split in the **open verandah pattarai**: **men frame the bamboo rib cages**, **women and aachis plait the strip**.\n- Teaching is by proximity — a **child sits beside the mother plaiting practice squares** until the **twelve-strip checker comes even**.\n\n### 3. Headman, Grading and Rate (*தலைவர் முறை*)\n- A **headman settles strip grading disputes** and **fixes the season rate** against the **Tiruchendur and Kulasekharapatnam markets**.\n\n### 4. Cooperative Enrolment (*கூட்டுறவுச் சங்கம்*)\n- Since the mid twentieth century the same households sit in **registered leaf-craft cooperative societies** and **Tamil Nadu Palm Products Development Board units** that **pool bleaching yards**, buy **spear frond in bulk**, and route **kudai and kottan to emporium and export sale**.\n"
    },
    {
        "slug": "place-manapad-ancient-neithal-palm-basketry-haven",
        "file": "place-manapad-ancient-neithal-palm-basketry-haven.md",
        "category": "place",
        "name_en": "Manapad: Ancient Neithal Sandstone Bluff Palmyra Leaf Craft & Panai Kudai Haven",
        "name_ta": "மணப்பாடு - பண்டைய நெய்தல் மணற்பாறை பனை ஓலைக் கைவினை மற்றும் பனைக் குடைத் தளம்",
        "era": "Medieval to Modern Era",
        "year_start": 1000,
        "year_end": 2026,
        "thinai": "neithal",
        "summary_en": "Manapad (lat 8.3800, lng 78.0700), the neithal headland village on the calcareous red sandstone bluff that juts into the Gulf of Mannar about eighteen kilometres south of Tiruchendur in Thoothukudi district, taken here not as a surf and catamaran landing but as the hereditary seat of the Tamil coast's palmyra leaf craft: its bare white quartz sand flats are the open-air bleaching yards where spear leaflets are pegged out to cure, the dense self-seeded palmyrah groves on the calcareous shelf behind the bluff supply spear frond and petiole fiber year round, and its verandah cottages are the workshops of the conical panai kudai umbrella and the fine checkered kottan basket, whose output has moved for centuries through the Tiruchendur temple-town and Kulasekharapatnam market fairs.",
        "summary_ta": "மணப்பாடு (அட்சரேகை 8.3800, தீர்க்கரேகை 78.0700), தூத்துக்குடி மாவட்டத்தில் திருச்செந்தூருக்குத் தெற்கே சுமார் பதினெட்டுக் கிலோமீட்டர் தொலைவில் மன்னார் வளைகுடாவில் நீண்டுசெல்லும் சுண்ணாம்புச் செம்மணற்பாறைக் குன்றின்மேல் அமைந்த நெய்தல் முனைக் கிராமம்; இங்கு அது கட்டுமரம் மற்றும் அலைச் செலவுத் துறையாக அன்றி, தமிழ்க் கடற்கரையின் பனை ஓலைக் கைவினையின் பரம்பரைத் தலைமையிடமாகக் கொள்ளப்படுகிறது: அதன் வெண்மையான படிகமணல் பரப்புகள் குருத்து ஓலை ஆணியிட்டுப் பக்குவப்படுத்தப்படும் திறந்தவெளி வெளுக்கும் களங்கள்; குன்றுக்குப் பின்னுள்ள சுண்ணாம்புத் தட்டில் அடர்ந்து தானே முளைத்த பனைத் தோப்புகள் ஆண்டு முழுதும் குருத்து மட்டையையும் நாரையும் தருகின்றன; அதன் திண்ணை வீடுகள் கூம்பு வடிவப் பனைக் குடையும் நுண்ணிய கொட்டான் கூடையும் உருவாகும் பட்டறைகள் - அவற்றின் உற்பத்தி நூற்றாண்டுகளாகத் திருச்செந்தூர் கோயில் நகரம் மற்றும் குலசேகரப்பட்டினம் சந்தைத் திருவிழாக்கள் வழியே சென்றது.",
        "sources": [
            "Tinnevelly District Gazetteer (Pate, 1917)",
            "Thoothukudi District Statistical Handbook",
            "Geological Survey of India, Teri and Calcareous Sandstone Formations of the Tamil Coast"
        ],
        "content": "# Manapad: Ancient Neithal Sandstone Bluff Palmyra Leaf Craft & Panai Kudai Haven\n\n**Manapad** (மணப்பாடு, `lat 8.3800, lng 78.0700`) sits on a **calcareous red sandstone bluff** jutting into the **Gulf of Mannar**, about **eighteen kilometres south of Tiruchendur** in **Thoothukudi district**.\n\n### 1. The Bleaching Yards (*வெளுக்கும் களம்*)\n- The village's **bare white quartz sand flats** are its **open-air bleaching yards**, where **spear leaflets are pegged out to cure** under glare reflected from the sand.\n\n### 2. The Groves Behind the Bluff (*பனைத் தோப்பு*)\n- On the **calcareous shelf** behind the headland stand **dense self-seeded palmyrah groves** that supply **spear frond and petiole fiber year round** within cart reach of the houses.\n\n### 3. Cottages of Kudai and Kottan (*திண்ணைப் பட்டறை*)\n- Its **verandah cottages** are the workshops of the **conical panai kudai umbrella** and the **fine checkered kottan basket**.\n- For centuries that output moved through the **Tiruchendur temple-town** and the **Kulasekharapatnam market fairs** to the inland plain.\n"
    },
    {
        "slug": "text-classical-tamil-sangam-anthology-kuruntokai-and-akanannuru-on-palmyra-kudai",
        "file": "text-classical-tamil-sangam-anthology-kuruntokai-and-akanannuru-on-palmyra-kudai.md",
        "category": "text",
        "name_en": "Classical Sangam Anthologies Kuruntokai & Akananuru on Pastoral Palm Umbrellas and Rain Lore",
        "name_ta": "பனைக் குடை மற்றும் மழை வாழ்வியல் குறித்த சங்க இலக்கியக் குறுந்தொகை மற்றும் அகநானூற்றுப் பாடல்கள்",
        "era": "Sangam Era to Medieval Era",
        "year_start": -300,
        "year_end": 1600,
        "thinai": "texts",
        "summary_en": "The textual trail of the plaited leaf umbrella in classical Tamil: Kuruntokai and Akananuru verses that set the herdsman under his leaf kudai in the kar rains as a figure of waiting and of the lover delayed on the road, that use the sound of rain drumming on a plaited leaf roof as an aural image of separation, and that name the leaf kudai in deliberate contrast with the venkotrakkudai white parasol of kings; read alongside Tolkappiyam Porulatikaram conventions that assign rain-shelter imagery to the Mullai and Marutham thinai, medieval commentaries that gloss kudai, olai and thalai-kudai as household words, and the Tamil Lexicon entries that preserve the craft vocabulary of rib, strip and rim.",
        "summary_ta": "செவ்வியல் தமிழில் ஓலைக் குடையின் இலக்கியச் சுவடு: கார் மழையில் ஓலைக் குடையின் கீழ் நிற்கும் இடையனைக் காத்திருப்பின் உருவகமாகவும், வழியில் தடைப்பட்ட தலைவனின் நிலையாகவும் அமைக்கும் குறுந்தொகை, அகநானூற்றுப் பாடல்கள்; பின்னிய ஓலைக் கூரையில் மழை அறையும் ஒலியைப் பிரிவின் செவிப்புல உருவகமாகக் கொள்ளும் அடிகள்; அரசரின் வெண்கொற்றக் குடைக்கு எதிர்நிலையாக ஓலைக் குடையை வேண்டுமென்றே குறிப்பிடும் இடங்கள்; இவற்றுடன் முல்லை, மருதத் திணைகளுக்கு மழை அடைக்கலப் படிமங்களை ஒதுக்கும் தொல்காப்பியப் பொருளதிகாரக் கோட்பாடுகள், குடை, ஓலை, தலைக்குடை ஆகியவற்றை இல்லச் சொற்களாக உரைக்கும் இடைக்கால உரைகள், விலா, இழை, விளிம்பு எனக் கைவினைச் சொற்களைக் காக்கும் தமிழ்ப் பேரகராதிப் பதிவுகளும் சேர்ந்து படிக்கப்படுகின்றன.",
        "sources": [
            "Kuruntokai (Sangam Anthology)",
            "Akananuru (Sangam Anthology)",
            "Tolkappiyam Porulatikaram"
        ],
        "content": "# Classical Sangam Anthologies Kuruntokai & Akananuru on Pastoral Palm Umbrellas and Rain Lore\n\nThe leaf umbrella is a **poor man's object that the classical anthologies keep in frame**, and they use it precisely.\n\n### 1. The Herdsman Under the Kudai (*காத்திருப்பு*)\n- **Kuruntokai** and **Akananuru** set the **herdsman under his leaf kudai in the kar rains** as a figure of **waiting**, and of the **lover delayed on the road** who cannot cross a flooded ford.\n\n### 2. Rain on a Plaited Roof (*மழை ஓசை*)\n- The **sound of rain drumming on a plaited leaf roof** serves as an **aural image of separation** — the listener inside, the beloved elsewhere.\n\n### 3. Leaf Against White Parasol (*வெண்கொற்றக் குடை*)\n- The **leaf kudai is named in deliberate contrast with the venkotrakkudai**, the white parasol of kings: the same word, two worlds.\n\n### 4. Grammar, Gloss and Lexicon (*உரை மரபு*)\n- **Tolkappiyam Porulatikaram** conventions assign **rain-shelter imagery to the Mullai and Marutham thinai**; medieval commentaries gloss **kudai, olai and thalai-kudai** as household words; the **Tamil Lexicon** preserves the craft vocabulary of **rib, strip and rim**.\n"
    }
]

EDGES = [
    [
        "technology-tender-palmyra-leaflet-steaming-sun-bleaching-and-strip-slicing",
        "supplies",
        "technology-conical-panai-kudai-umbrella-ribbing-and-plaiting-architecture",
        "material_culture",
        "Sangam Era to Modern Era",
        "Broad palm-width strips off the pattai cheevu slicing comb are the lining stock the kudai framers shingle over the rib cage",
        "Field Survey"
    ],
    [
        "technology-tender-palmyra-leaflet-steaming-sun-bleaching-and-strip-slicing",
        "supplies",
        "artifact-tightly-plaited-palm-leaf-kottan-baskets-and-grain-storage-petti",
        "material_culture",
        "Sangam Era to Modern Era",
        "Hair-fine twelve-to-the-inch and medium strip grades are the plaiting stock of gift kottan, betel pouches and grain petti",
        "Field Survey"
    ],
    [
        "technology-conical-panai-kudai-umbrella-ribbing-and-plaiting-architecture",
        "produces",
        "artifact-traditional-conical-panai-kudai-umbrellas-and-waterproof-field-hats",
        "material_culture",
        "Sangam Era to Modern Era",
        "Rib cage framing and double-lined shingle plaiting yield the hand kudai, shepherd back-canopy and thalai kudai rain-hat",
        "Field Survey"
    ],
    [
        "concept-conical-geometry-rain-shedding-hydrodynamics-and-wind-deflection",
        "explains",
        "technology-conical-panai-kudai-umbrella-ribbing-and-plaiting-architecture",
        "material_culture",
        "Classical to Modern Era",
        "Sliding-angle sheet flow, wax contact angle and pressure deflection account for the fixed sixty-degree taper and double lining",
        "Scientific Analysis"
    ],
    [
        "concept-conical-geometry-rain-shedding-hydrodynamics-and-wind-deflection",
        "explains",
        "artifact-traditional-conical-panai-kudai-umbrellas-and-waterproof-field-hats",
        "material_culture",
        "Classical to Modern Era",
        "Cuticular wax hydrophobicity and suppressed vortex shedding explain why the leaf cone outlasts a flat shield in monsoon gusts",
        "Scientific Analysis"
    ],
    [
        "concept-manapad-marine-littoral-sun-drying-and-palmyra-canopy-ecology",
        "enables",
        "technology-tender-palmyra-leaflet-steaming-sun-bleaching-and-strip-slicing",
        "material_culture",
        "Classical to Modern Era",
        "Sandstone heat, reflected sand glare, low-humidity salt breeze and dense canopy make the bluff a natural bleaching floor",
        "Scientific Analysis"
    ],
    [
        "place-manapad-ancient-neithal-palm-basketry-haven",
        "hosts",
        "institution-manapad-traditional-palmyra-leaf-craft-and-basket-weaving-cottages",
        "material_culture",
        "Medieval to Modern Era",
        "The headland village's verandah streets house the hereditary leaf-working households and their cooperative units",
        "Field Survey"
    ],
    [
        "institution-manapad-traditional-palmyra-leaf-craft-and-basket-weaving-cottages",
        "practices",
        "technology-conical-panai-kudai-umbrella-ribbing-and-plaiting-architecture",
        "material_culture",
        "Medieval to Modern Era",
        "Cottage division of labour has men frame bamboo rib cages while women plait the strip skin over them",
        "Field Survey"
    ],
    [
        "concept-sangam-shepherds-and-farmers-panai-kudai-weatherproofing-customs",
        "contextualizes",
        "artifact-traditional-conical-panai-kudai-umbrellas-and-waterproof-field-hats",
        "material_culture",
        "Sangam Era to Medieval Era",
        "Mullai herding kit and Marutham household gear customs fix who carried which span of kudai and how it was used",
        "Literary Evidence"
    ],
    [
        "text-classical-tamil-sangam-anthology-kuruntokai-and-akanannuru-on-palmyra-kudai",
        "documents",
        "concept-sangam-shepherds-and-farmers-panai-kudai-weatherproofing-customs",
        "material_culture",
        "Sangam Era to Medieval Era",
        "Kuruntokai and Akananuru verses are the earliest record of pastoral kudai custom and its contrast with the royal parasol",
        "Literary Evidence"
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
