#!/usr/bin/env python3
"""
Harvester: Batch 63 Corpus 2 - Ancient Tamil Blacksmithing & Agricultural Edge-Tool Forging
(Sankarankovil Kollar, Leather Thuruthi Hearth & Differential Patham Edge Quenching)
"""

import os
import json
import psycopg2
import requests

DB_URL = "postgresql://life_graph:life_graph@localhost:55432/life_graph"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "bge-m3:latest"
DOSSIER_DIR = "/mnt/h/DevTools/Projects/learn-ai/moolam-chronicles/knowledge"

CATEGORY_DIRS = {
    "technology": "technologies",
    "artifact": "artifacts",
    "concept": "concepts",
    "institution": "institutions",
    "place": "places",
    "text": "texts"
}

DOSSIERS = [
  {
    "slug": "technology-leather-thuruthi-bellows-forced-blast-charcoal-hearth-smelting-and-forging-technology",
    "file": "technology-leather-thuruthi-bellows-forced-blast-charcoal-hearth-smelting-and-forging-technology.md",
    "category": "technology",
    "name_en": "Leather Thuruthi Bellows Forced-Blast Charcoal Hearth Smelting & Forging Technology",
    "name_ta": "தோல் துருத்தி ஊதுலைக்கள கரிக்கனல் உருக்கு மற்றும் பட்டறை அடிப்புத் தொழில்நுட்பம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -500,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Pyrotechnology of the Tamil rural smithy (kollan pattarai): paired goat-hide leather bellows (thuruthi) pumped by foot or hand to supply continuous forced-air blast through terracotta tuyeres into sunken charcoal hearths, achieving forge-welding temperatures above 1150 C for blooming, shaping, and solid-state welding of wrought iron bloom and high-carbon steel.",
    "summary_ta": "கிராமப்புறக் கொல்லன் பட்டறையின் வெப்ப உலைத் தொழில்நுட்பம்: இரட்டை ஆட்டுத்தோல் துருத்தியால் சுடுமண் குழாய் வழியே கரிக்கனல் உலைக்குள் இடைவிடாத காற்று வீசி 1150 டிகிரிக்கு மேல் வெப்பம் ஏற்றி, தேனிரும்பு மற்றும் எஃகை உருக்கி அடித்து இணைக்கும் பட்டறைத் தொழில்நுட்பம்.",
    "sources": [
      "Perumpanarruppadai (lines 206-210): glowing iron hearth and leather bellows",
      "Purananuru 312: mother sending son to the blacksmith's forge for a spear",
      "Sharada Srinivasan: Ancient Metallurgy of South India (IISc)"
    ],
    "content": """---
slug: technology-leather-thuruthi-bellows-forced-blast-charcoal-hearth-smelting-and-forging-technology
category: technology
name_en: Leather Thuruthi Bellows Forced-Blast Charcoal Hearth Smelting & Forging Technology
name_ta: தோல் துருத்தி ஊதுலைக்கள கரிக்கனல் உருக்கு மற்றும் பட்டறை அடிப்புத் தொழில்நுட்பம்
era: Sangam Era to Modern Era
year_start: -500
year_end: 2000
thinai: marutham
summary_en: Pyrotechnology of the Tamil rural smithy (kollan pattarai): paired goat-hide leather bellows (thuruthi) pumped by foot or hand to supply continuous forced-air blast through terracotta tuyeres into sunken charcoal hearths, achieving forge-welding temperatures above 1150 C for blooming, shaping, and solid-state welding of wrought iron bloom and high-carbon steel.
summary_ta: கிராமப்புறக் கொல்லன் பட்டறையின் வெப்ப உலைத் தொழில்நுட்பம்: இரட்டை ஆட்டுத்தோல் துருத்தியால் சுடுமண் குழாய் வழியே கரிக்கனல் உலைக்குள் இடைவிடாத காற்று வீசி 1150 டிகிரிக்கு மேல் வெப்பம் ஏற்றி, தேனிரும்பு மற்றும் எஃகை உருக்கி அடித்து இணைக்கும் பட்டறைத் தொழில்நுட்பம்.
sources:
  - Perumpanarruppadai (lines 206-210): glowing iron hearth and leather bellows
  - Purananuru 312: mother sending son to the blacksmith's forge for a spear
  - Sharada Srinivasan: Ancient Metallurgy of South India (IISc)
---

# Leather Thuruthi Bellows Forced-Blast Charcoal Hearth Smelting & Forging Technology

The backbone of ancient Tamil agricultural mechanization lay in the village smithy (**kollar pattarai**). The mastery of pyrotechnology centered on the forced-draft bellows-blown charcoal hearth, capable of transforming spongy bloomery iron into resilient tools of tillage.

### 1. Construction of the Sunken Hearth (*Ulai-kalam*)
- The forge hearth (*kollan ulai*) was constructed as a semi-sunken pit lined with refractory clay mixed with rice husks and crushed quartz.
- Fuel was strictly limited to dense hardwood charcoal, particularly from the thorn acacia (**karuvelam**, *Acacia nilotica*) or tamarind, which burns with low sulfur content and high caloric density.
- Refractory clay tuyeres (*kurai-moongil / man-kuzhal*) directed airflow directly into the combustion zone at a 30-degree downward angle.

### 2. The Twin Leather Bellows (*Thuruthi / Thuruthai*)
- Bellows were fabricated from whole-tanned goat or buffalo hides (*thuruthi*), stitched with sinew and lubricated with castor oil to retain suppleness under scorching radiated heat.
- Operated by foot levers or rhythmic hand compression, paired bellows alternated air intake and stroke cycles, ensuring a continuous, non-pulsing oxygen stream into the fuel bed.
- This continuous blast elevated hearth temperatures to 1100–1250 °C, bringing iron billets to cherry-red and dazzling yellow heats required for hammering and forge-welding without melting.

### 3. Forging Kinematics on the Anvil (*Adai-kallu*)
- Glowing iron blooms were gripped with forged iron tongs (*kuradu*) and transferred to a massive monolithic granite or hardened iron anvil (*adai-kallu / kal-pattarai*).
- The master smith (*perum-kollan*) guided light positioning blows with a hand hammer while two apprentices (*chittral-gal*) swung heavy two-handed sledgehammers (*sammatti*), systematically collapsing internal porosity, expelling silicate slag inclusions, and orienting iron grain fibers along the tool axis.
"""
  },
  {
    "slug": "technology-differential-clay-slurry-water-quenching-and-patham-kattudhal-edge-tempering-technology",
    "file": "technology-differential-clay-slurry-water-quenching-and-patham-kattudhal-edge-tempering-technology.md",
    "category": "technology",
    "name_en": "Differential Clay-Slurry Water Quenching & Patham-Kattudhal Edge-Tempering Technology",
    "name_ta": "களிமண் பூச்சு வேறுபாட்டு நீர் தணிப்பு மற்றும் பதம் கட்டுதல் முனைப் பதனாக்கத் தொழில்நுட்பம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Traditional heat-treatment and differential edge quenching (patham kattudhal) of agricultural blades: applying a thick insulating paste of river clay, charcoal powder, and ash along the blade spine while leaving the thin cutting bevel bare, heating to cherry red, and plunging into cold salt-water or oil; creates a glass-hard martensitic cutting edge backed by a tough, ductile pearlite shock-absorbing spine.",
    "summary_ta": "வேளாண் வெட்டுக் கருவிகளின் முனைப் பதனாக்கத் தொழில்நுட்பம் (பதம் கட்டுதல்): கத்தி அல்லது அரிவாளின் முதுகுப் பகுதியில் களிமண், சாம்பல், கரித்தூள் கலந்த தடித்த காப்புப் பூச்சு பூசி, வெட்டும் கூர்முனையை மட்டும் திறந்து வைத்து, செம்பழுப்பு நிறத்திற்குச் சூடாக்கி நீரில் சடுதியாகத் தணித்து, வளைந்து கொடுக்கும் நெகிழ்வு முதுகையும் மிகக்கடினமான மார்ட்டென்சைட் கூர்முனையையும் உருவாக்கும் கலை.",
    "sources": [
      "Sharada Srinivasan & S. Ranganathan: India's Legendary Wootz Steel",
      "Traditional Metallurgy and Blacksmithing of Tirunelveli & Sankarankovil",
      "Purananuru 95: weapons sharpened and smeared with oil on the smith's anvil"
    ],
    "content": """---
slug: technology-differential-clay-slurry-water-quenching-and-patham-kattudhal-edge-tempering-technology
category: technology
name_en: Differential Clay-Slurry Water Quenching & Patham-Kattudhal Edge-Tempering Technology
name_ta: களிமண் பூச்சு வேறுபாட்டு நீர் தணிப்பு மற்றும் பதம் கட்டுதல் முனைப் பதனாக்கத் தொழில்நுட்பம்
era: Sangam Era to Modern Era
year_start: -300
year_end: 2000
thinai: marutham
summary_en: Traditional heat-treatment and differential edge quenching (patham kattudhal) of agricultural blades: applying a thick insulating paste of river clay, charcoal powder, and ash along the blade spine while leaving the thin cutting bevel bare, heating to cherry red, and plunging into cold salt-water or oil; creates a glass-hard martensitic cutting edge backed by a tough, ductile pearlite shock-absorbing spine.
summary_ta: வேளாண் வெட்டுக் கருவிகளின் முனைப் பதனாக்கத் தொழில்நுட்பம் (பதம் கட்டுதல்): கத்தி அல்லது அரிவாளின் முதுகுப் பகுதியில் களிமண், சாம்பல், கரித்தூள் கலந்த தடித்த காப்புப் பூச்சு பூசி, வெட்டும் கூர்முனையை மட்டும் திறந்து வைத்து, செம்பழுப்பு நிறத்திற்குச் சூடாக்கி நீரில் சடுதியாகத் தணித்து, வளைந்து கொடுக்கும் நெகிழ்வு முதுகையும் மிகக்கடினமான மார்ட்டென்சைட் கூர்முனையையும் உருவாக்கும் கலை.
sources:
  - Sharada Srinivasan & S. Ranganathan: India's Legendary Wootz Steel
  - Traditional Metallurgy and Blacksmithing of Tirunelveli & Sankarankovil
  - Purananuru 95: weapons sharpened and smeared with oil on the smith's anvil
---

# Differential Clay-Slurry Water Quenching & Patham-Kattudhal Edge-Tempering Technology

An agricultural blade subject to repeated rock strikes and root impacts cannot be uniformly hard, as uniform hardness causes catastrophic brittle fracture. Tamil smiths developed **patham kattudhal** (differential quenching and tempering), achieving localized phase transformation across the tool profile.

### 1. The Clay Insulation Slurry
- Prior to final quenching, the forged blade (such as a *kadhir-aruval* sickle or *vetru-aruval* billhook) is coated with an engineered thermal barrier slurry composed of alluvial river silt, powdered wood charcoal, and fine cow-dung ash.
- The slurry is applied thickly (3 to 6 mm) over the broad backbone (*muthugu*) and tang (*kaampu*) of the tool, while the tapered cutting edge (*vaai / vetti*) is wiped completely clean and bare.

### 2. Critical Heating and Quenching Dynamics
- The coated blade is returned to the gentle charcoal hearth until it attains a uniform cherry-red glow (approximately 800–850 °C, the austenitizing temperature where iron carbon dissolves into gamma-phase austenite).
- The smith extracts the blade and plunges the cutting edge vertically into a stone trough containing well water laced with rock salt or sour tamarind extract.
- The bare edge cools almost instantaneously (cooling rate > 200 °C/sec), freezing face-centered cubic austenite into body-centered tetragonal **martensite** (yielding hardness exceeding 58–62 HRC).
- Simultaneously, the clay jacket on the spine retards thermal diffusion, allowing the backbone to cool slowly into ductile **ferrite-pearlite** (hardness 25–30 HRC).

### 3. Residual Heat Tempering (*Puro-Patham*)
- The smith pulls the blade from the quench before the interior is cold, rubbing the edge with a piece of sandstone to expose bare shiny steel.
- Residual heat from the thick unquenched spine conducts outward into the cold cutting edge, oxidizing the surface through an iridescent progression of colors: pale straw (220 °C) to peacock bronze (260 °C).
- The moment the target straw-yellow tint appears along the cutting bevel, the entire blade is fully submerged, arresting the temper. This relieves internal thermal stresses while preserving Razor-sharp abrasive durability.
"""
  },
  {
    "slug": "artifact-high-carbon-kadhir-aruval-harvesting-sickle-and-vetru-aruval-billhook",
    "file": "artifact-high-carbon-kadhir-aruval-harvesting-sickle-and-vetru-aruval-billhook.md",
    "category": "artifact",
    "name_en": "High-Carbon Kadhir-Aruval Harvesting Sickle & Vetru-Aruval Billhook",
    "name_ta": "கார்பன் மிகுந்த கதிர் அரிவாள் மற்றும் வெட்டு அரிவாள்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "The definitive cutting implements of Tamil agrarian harvesting and forestry: the curved, serrated kadhir-aruval paddy reaping sickle designed for effortless slicing of abrasive, silica-rich rice stalks, and the heavy, hooked vetru-aruval billhook engineered for felling thick brush and clearing irrigation channels.",
    "summary_ta": "தமிழ் வேளாண் அறுவடை மற்றும் மரவேலைகளின் தலைசிறந்த வெட்டுக் கருவிகள்: சிலிக்கா நிறைந்த நெல்தாள்களை எளிதாக அறுக்கும் நுண்பற்கள் கொண்ட வளைந்த கதிர் அரிவாள், புதர்களை வெட்டி வாய்க்கால்களைச் சீரமைக்கும் எடைகூடிய வளைமுனை வெட்டு அரிவாள்.",
    "sources": [
      "Perumpanarruppadai: harvesting mature paddy ears with sharp sickles",
      "Purananuru: clearing thorny thickets with billhooks",
      "Traditional Tamil Agrarian Tool Typology (Tamil University, Thanjavur)"
    ],
    "content": """---
slug: artifact-high-carbon-kadhir-aruval-harvesting-sickle-and-vetru-aruval-billhook
category: artifact
name_en: High-Carbon Kadhir-Aruval Harvesting Sickle & Vetru-Aruval Billhook
name_ta: கார்பன் மிகுந்த கதிர் அரிவாள் மற்றும் வெட்டு அரிவாள்
era: Sangam Era to Modern Era
year_start: -300
year_end: 2000
thinai: marutham
summary_en: The definitive cutting implements of Tamil agrarian harvesting and forestry: the curved, serrated kadhir-aruval paddy reaping sickle designed for effortless slicing of abrasive, silica-rich rice stalks, and the heavy, hooked vetru-aruval billhook engineered for felling thick brush and clearing irrigation channels.
summary_ta: தமிழ் வேளாண் அறுவடை மற்றும் மரவேலைகளின் தலைசிறந்த வெட்டுக் கருவிகள்: சிலிக்கா நிறைந்த நெல்தாள்களை எளிதாக அறுக்கும் நுண்பற்கள் கொண்ட வளைந்த கதிர் அரிவாள், புதர்களை வெட்டி வாய்க்கால்களைச் சீரமைக்கும் எடைகூடிய வளைமுனை வெட்டு அரிவாள்.
sources:
  - Perumpanarruppadai: harvesting mature paddy ears with sharp sickles
  - Purananuru: clearing thorny thickets with billhooks
  - Traditional Tamil Agrarian Tool Typology (Tamil University, Thanjavur)
---

# High-Carbon Kadhir-Aruval Harvesting Sickle & Vetru-Aruval Billhook

The agrarian prosperity of the Kaveri and Vaigai river deltas rested upon specialized cutting implements hand-forged by village blacksmiths, shaped to match the biomechanics of human harvesting labor.

### 1. Kadhir-Aruval (Paddy Harvesting Sickle)
- Features a semi-circular sweeping crescent blade forged from high-carbon iron (0.6–0.8% C).
- The inner concave cutting bevel is cut with micro-serrations (*aruval pal*) using a hardened cold chisel, creating micro-teeth that grip slippery, waxy paddy stalks.
- Because rice straw accumulates up to 15% amorphous biogenic silica (*phytoliths*) in its epidermal cell walls, smooth unhardened blades dull within minutes. The serrated martensitic teeth saw effortlessly through silica bundles, allowing a harvester to reap hundreds of sheaves a day without sharpening.

### 2. Vetru-Aruval (Heavy Clearing Billhook)
- A robust, forward-weighted chopping blade weighing between 800 to 1500 grams, with a pronounced forward beak or billhook (*vettu-mooku*).
- Designed for clearing thorny acacia thickets, pruning coconut palms, and excavating stubborn tree roots along canal embankments.
- The blade features a thick, reinforced spine (6 to 8 mm) to withstand heavy torsional shock and deliver high kinetic chopping force without bending.
"""
  },
  {
    "slug": "artifact-heavy-wrought-iron-mammutti-spade-and-furrow-penetrating-kozhuk-kallu-plowshare",
    "file": "artifact-heavy-wrought-iron-mammutti-spade-and-furrow-penetrating-kozhuk-kallu-plowshare.md",
    "category": "artifact",
    "name_en": "Heavy Wrought-Iron Mammutti Spade & Furrow-Penetrating Kozhuk-Kallu Plowshare",
    "name_ta": "கனத்த தேனிரும்பு மண்வெட்டி மற்றும் உழுபடை ஆழ்துளைக் கொழு",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Essential heavy soil-engagement implements of Tamil hydraulic agriculture: the wide wrought-iron mammutti spade with a raised socket eye (kann) for canal bunding and earthmoving, and the triangular, wear-resistant forged iron kozhu (plowshare point) affixed to wooden ard plows to shatter compacted subsoil.",
    "summary_ta": "தமிழ் பாசன வேளாண்மையின் கனரக மண்வெட்டு மற்றும் உழவுக் கருவிகள்: வரப்புயர்த்தவும் கால்வாய் தூர்வாரவும் உதவும் கண் பொருத்தப்பட்ட தேனிரும்பு மண்வெட்டி, கடினமான அடிமண்ணைப் பிளந்து ஆழ உழ மரக் கலப்பையின் நுனியில் பொருத்தப்படும் முக்கோண வடிவ இரும்புக் கொழு.",
    "sources": [
      "Narrinai 60: descriptions of deep plowing with iron-tipped plowshares",
      "K. V. Raman: Archaeological excavations of agricultural tools in Tamil Nadu",
      "Keezhadi Archaeological Reports: Iron implements and socketed hoes"
    ],
    "content": """---
slug: artifact-heavy-wrought-iron-mammutti-spade-and-furrow-penetrating-kozhuk-kallu-plowshare
category: artifact
name_en: Heavy Wrought-Iron Mammutti Spade & Furrow-Penetrating Kozhuk-Kallu Plowshare
name_ta: கனத்த தேனிரும்பு மண்வெட்டி மற்றும் உழுபடை ஆழ்துளைக் கொழு
era: Sangam Era to Modern Era
year_start: -300
year_end: 2000
thinai: marutham
summary_en: Essential heavy soil-engagement implements of Tamil hydraulic agriculture: the wide wrought-iron mammutti spade with a raised socket eye (kann) for canal bunding and earthmoving, and the triangular, wear-resistant forged iron kozhu (plowshare point) affixed to wooden ard plows to shatter compacted subsoil.
summary_ta: தமிழ் பாசன வேளாண்மையின் கனரக மண்வெட்டு மற்றும் உழவுக் கருவிகள்: வரப்புயர்த்தவும் கால்வாய் தூர்வாரவும் உதவும் கண் பொருத்தப்பட்ட தேனிரும்பு மண்வெட்டி, கடினமான அடிமண்ணைப் பிளந்து ஆழ உழ மரக் கலப்பையின் நுனியில் பொருத்தப்படும் முக்கோண வடிவ இரும்புக் கொழு.
sources:
  - Narrinai 60: descriptions of deep plowing with iron-tipped plowshares
  - K. V. Raman: Archaeological excavations of agricultural tools in Tamil Nadu
  - Keezhadi Archaeological Reports: Iron implements and socketed hoes
---

# Heavy Wrought-Iron Mammutti Spade & Furrow-Penetrating Kozhuk-Kallu Plowshare

The transformation of semi-arid scrub into hyper-productive wetland rice paddies (*marutham nansei*) required heavy earth-penetrating forged iron implements capable of withstanding severe soil abrasion and bending stresses.

### 1. Mammutti (Wide Earth Spade / Hoe)
- Hand-forged from fibrous, low-carbon bloomery wrought iron, featuring a wide trapezoidal blade (20 to 25 cm across) and an integral forged eye (*kann*) to seat a sturdy teak or neem wood handle.
- The blade is shaped with a subtle concavity to scoop wet alluvial silt when dredging silted canal channels, constructing perimeter irrigation dikes (*varappu*), and puddling paddy fields before transplanting.

### 2. Kozhuk-kallu / Kalappai Kozhu (Iron Plowshare Point)
- A tapered, heavy triangular iron spike (30 to 45 cm in length, weighing 2 to 4 kg) forged to cap the nose of the wooden ard plow (*naanchil / kalappai*).
- Secured via iron rings (*poon*) and wooden wedges, the kozhu bears the entire mechanical shock of cleaving dry, sun-baked clay hardpans.
- Smithies periodically refurbished worn kozhu tips by forge-welding a fresh scrap billet of high-carbon iron to the tip, restoring penetration geometry.
"""
  },
  {
    "slug": "concept-martensite-pearlite-microstructural-gradient-and-cutting-edge-tribology",
    "file": "concept-martensite-pearlite-microstructural-gradient-and-cutting-edge-tribology.md",
    "category": "concept",
    "name_en": "Martensite-Pearlite Microstructural Gradient & Cutting-Edge Tribology",
    "name_ta": "மார்ட்டென்சைட்-பியர்லைட் நுண்கட்டமைப்பு வேறுபாடு மற்றும் வெட்டுமுனை உராய்வியல்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Physical metallurgy and tribological mechanics of ancient Tamil edge tools: rapid water quenching of the exposed carbon-steel edge forms hard, wear-resistant needle-like martensite capable of slicing silica-bearing plants, while retarded cooling along the clay-insulated spine produces ductile lamellar pearlite and ferrite that arrest crack propagation.",
    "summary_ta": "பண்டைத் தமிழ் வெட்டுக் கருவிகளின் உலோகவியல் மற்றும் உராய்வியல் கோட்பாடுகள்: சடுதியான நீர் தணிப்பால் கூர்முனையில் தோன்றும் ஊசி வடிவ மார்ட்டென்சைட் சிலிக்கா நெல்தாளை அறுக்கும் கடினத்தன்மையை அளிக்கிறது; களிமண் காப்பால் மெதுவாகக் குளிர்ந்த முதுகுப் பகுதியின் பியர்லைட்-ஃபெர்ரைட் கட்டமைப்பு விரிசல்களைத் தடுத்துப் பேரதிர்வுகளைத் தாங்குகிறது.",
    "sources": [
      "Materials Science & Engineering: Microstructure of Ancient Indian Edge Implements",
      "Sharada Srinivasan: Crucible Steel and Agricultural Implements in Southern India",
      "ASM Handbook Vol 4: Heat Treating of Carbon Steels"
    ],
    "content": """---
slug: concept-martensite-pearlite-microstructural-gradient-and-cutting-edge-tribology
category: concept
name_en: Martensite-Pearlite Microstructural Gradient & Cutting-Edge Tribology
name_ta: மார்ட்டென்சைட்-பியர்லைட் நுண்கட்டமைப்பு வேறுபாடு மற்றும் வெட்டுமுனை உராய்வியல்
era: Sangam Era to Modern Era
year_start: -300
year_end: 2000
thinai: marutham
summary_en: Physical metallurgy and tribological mechanics of ancient Tamil edge tools: rapid water quenching of the exposed carbon-steel edge forms hard, wear-resistant needle-like martensite capable of slicing silica-bearing plants, while retarded cooling along the clay-insulated spine produces ductile lamellar pearlite and ferrite that arrest crack propagation.
summary_ta: பண்டைத் தமிழ் வெட்டுக் கருவிகளின் உலோகவியல் மற்றும் உராய்வியல் கோட்பாடுகள்: சடுதியான நீர் தணிப்பால் கூர்முனையில் தோன்றும் ஊசி வடிவ மார்ட்டென்சைட் சிலிக்கா நெல்தாளை அறுக்கும் கடினத்தன்மையை அளிக்கிறது; களிமண் காப்பால் மெதுவாகக் குளிர்ந்த முதுகுப் பகுதியின் பியர்லைட்-ஃபெர்ரைட் கட்டமைப்பு விரிசல்களைத் தடுத்துப் பேரதிர்வுகளைத் தாங்குகிறது.
sources:
  - Materials Science & Engineering: Microstructure of Ancient Indian Edge Implements
  - Sharada Srinivasan: Crucible Steel and Agricultural Implements in Southern India
  - ASM Handbook Vol 4: Heat Treating of Carbon Steels
---

# Martensite-Pearlite Microstructural Gradient & Cutting-Edge Tribology

The durability of traditional Tamil blades represents an empirical mastery of phase transformations in iron-carbon alloys, balancing hardness against toughness through deliberate microstructural gradients.

### 1. Martensitic Cutting Bevel
- Water quenching of hypereutectoid carbon steel from above 800 °C suppresses the equilibrium formation of pearlite.
- Carbon atoms remain trapped within the iron lattice, distorting the crystal into a hard, highly strained body-centered tetragonal (BCT) lattice known as **martensite**.
- Martensite provides extreme resistance to abrasive two-body wear caused by rigid biogenic silica phytoliths present in paddy straw and sugarcane rinds.

### 2. Pearlite-Ferrite Toughness Core
- The thick spine insulated by clay cools over a prolonged duration (cooling rate < 5 °C/sec).
- Under these conditions, austenite decomposes into alternating microscopic lamellae of alpha-ferrite (soft and ductile) and iron carbide (cementite, Fe3C).
- This lamellar **pearlite** matrix possesses high fracture toughness (K1c > 50 MPa√m), absorbing heavy shock loads from buried granite rocks and tree stumps without permitting micro-cracks from the hard edge to propagate through the body of the tool.
"""
  },
  {
    "slug": "concept-high-silica-charcoal-carbon-diffusion-and-iron-forge-welding-kinetics",
    "file": "concept-high-silica-charcoal-carbon-diffusion-and-iron-forge-welding-kinetics.md",
    "category": "concept",
    "name_en": "High-Silica Charcoal Carbon Diffusion & Iron Forge-Welding Kinetics",
    "name_ta": "கரிக்கனல் கார்பன் பரவல் மற்றும் இரும்புப் பட்டறை இணைவு இயக்கவியல்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "The solid-state chemical kinetics of forge welding and surface carburization in ancient Tamil hearths: high-carbon gaseous carbon monoxide (CO) generated from burning acacia charcoal diffuses into the austenitic iron lattice, while silicate glass fluxes dissolve iron oxide scales to allow pristine atomic metallic bonding between laminated iron billets.",
    "summary_ta": "பண்டைத் தமிழ் உலைக்களங்களில் இரும்புப் பட்டறை இணைவு மற்றும் கார்பன் பரவல் இயக்கவியல்: கருவேல மரக்கரியிலிருந்து உருவாகும் கார்பன் மோனாக்சைடு வாயு ஆஸ்டெனைட் இரும்பில் ஊடுருவி எஃகாக்குகிறது; சிலிக்கேட் பாய்மக் கசடுகள் துருப்படலத்தைக் கரைத்து தூய உலோக அணுப்பிணைப்பை உண்டாக்குகின்றன.",
    "sources": [
      "Metallurgical and Materials Transactions: Solid-State Carburization in Ancient Bloomery Forges",
      "Sharada Srinivasan: Iron Age Metallurgy in Southern India",
      "Journal of Archaeological Science: Fluxes and Slag Inclusions in Ancient Forge Welding"
    ],
    "content": """---
slug: concept-high-silica-charcoal-carbon-diffusion-and-iron-forge-welding-kinetics
category: concept
name_en: High-Silica Charcoal Carbon Diffusion & Iron Forge-Welding Kinetics
name_ta: கரிக்கனல் கார்பன் பரவல் மற்றும் இரும்புப் பட்டறை இணைவு இயக்கவியல்
era: Sangam Era to Modern Era
year_start: -300
year_end: 2000
thinai: marutham
summary_en: The solid-state chemical kinetics of forge welding and surface carburization in ancient Tamil hearths: high-carbon gaseous carbon monoxide (CO) generated from burning acacia charcoal diffuses into the austenitic iron lattice, while silicate glass fluxes dissolve iron oxide scales to allow pristine atomic metallic bonding between laminated iron billets.
summary_ta: பண்டைத் தமிழ் உலைக்களங்களில் இரும்புப் பட்டறை இணைவு மற்றும் கார்பன் பரவல் இயக்கவியல்: கருவேல மரக்கரியிலிருந்து உருவாகும் கார்பன் மோனாக்சைடு வாயு ஆஸ்டெனைட் இரும்பில் ஊடுருவி எஃகாக்குகிறது; சிலிக்கேட் பாய்மக் கசடுகள் துருப்படலத்தைக் கரைத்து தூய உலோக அணுப்பிணைப்பை உண்டாக்குகின்றன.
sources:
  - Metallurgical and Materials Transactions: Solid-State Carburization in Ancient Bloomery Forges
  - Sharada Srinivasan: Iron Age Metallurgy in Southern India
  - Journal of Archaeological Science: Fluxes and Slag Inclusions in Ancient Forge Welding
---

# High-Silica Charcoal Carbon Diffusion & Iron Forge-Welding Kinetics

The fabrication of laminated tools (sandwiching a high-carbon cutting core between soft wrought-iron cheeks) relied upon precise physical chemistry within the blacksmith's charcoal hearth.

### 1. Solid-State Interstitial Carbon Diffusion
- In a reducing charcoal hearth, carbon monoxide gas (CO) reacts with hot gamma-iron surfaces via the Boudouard equilibrium reaction:
  `2CO -> C (dissolved in Fe) + CO2`
- Carbon atoms diffuse interstitially into the crystal interstices according to Fick's second law of diffusion, enriching low-carbon iron blooms into steel along the blade perimeter.

### 2. Slag Liquation and Flux-Mediated Atomic Bonding
- When two hot iron bars are hammered together to forge-weld, iron scale (wustite, FeO) forms instantly in air, creating an insulating barrier that prevents metallic contact.
- Tamil smiths sprinkled fine silica sand (*vandal manal*) or clay flux over the joint at 1150 °C. The silica reacts instantly with iron oxide to form liquid iron silicate fayalite slag:
  `2FeO + SiO2 -> Fe2SiO4`
- Under explosive hammer blows, this molten fayalite slag squirts out from between the mating surfaces, allowing oxide-free iron atoms to touch and weld spontaneously across the interface via metallic atomic bonding.
"""
  },
  {
    "slug": "concept-sangam-marutham-agricultural-expansion-and-kol-uloc-craft-guild-sovereignty",
    "file": "concept-sangam-marutham-agricultural-expansion-and-kol-uloc-craft-guild-sovereignty.md",
    "category": "concept",
    "name_en": "Sangam Marutham Agricultural Expansion & Kol-Uloc Craft Guild Sovereignty",
    "name_ta": "சங்க மருத வேளாண் விரிவாக்கம் மற்றும் கொல்லர் தொழிற்குழு தன்னுரிமை",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "The socio-economic foundation of Sangam civilization: the indispensable role of the village blacksmith (kollan) in pioneering wetland clearance and irrigation agriculture, earning protected communal status, hereditary grain entitlements (kalam-vari), and fiscal privileges from royal chieftains.",
    "summary_ta": "சங்ககால நாகரிகத்தின் சமூகப் பொருளாதார அடித்தளம்: காடுகளைத் திருத்தி வயலாக்குவதிலும் பாசன வேளாண்மையை வளர்ப்பதிலும் இரும்புக் கொல்லரின் இன்றியமையாத பங்கு; அரசர்களாலும் ஊராராலும் வழங்கப்பட்ட களம்-வரி தானியப் பங்குகள் மற்றும் கிராமச் சமூகத் தன்னுரிமை.",
    "sources": [
      "Purananuru: Verses on kings, blacksmiths, and warriors",
      "K. A. Nilakanta Sastri: The Cholas (Rural economic organization)",
      "Noboru Karashima: South Indian History and Society (Oxford University Press)"
    ],
    "content": """---
slug: concept-sangam-marutham-agricultural-expansion-and-kol-uloc-craft-guild-sovereignty
category: concept
name_en: Sangam Marutham Agricultural Expansion & Kol-Uloc Craft Guild Sovereignty
name_ta: சங்க மருத வேளாண் விரிவாக்கம் மற்றும் கொல்லர் தொழிற்குழு தன்னுரிமை
era: Sangam Era to Modern Era
year_start: -300
year_end: 2000
thinai: marutham
summary_en: The socio-economic foundation of Sangam civilization: the indispensable role of the village blacksmith (kollan) in pioneering wetland clearance and irrigation agriculture, earning protected communal status, hereditary grain entitlements (kalam-vari), and fiscal privileges from royal chieftains.
summary_ta: சங்ககால நாகரிகத்தின் சமூகப் பொருளாதார அடித்தளம்: காடுகளைத் திருத்தி வயலாக்குவதிலும் பாசன வேளாண்மையை வளர்ப்பதிலும் இரும்புக் கொல்லரின் இன்றியமையாத பங்கு; அரசர்களாலும் ஊராராலும் வழங்கப்பட்ட களம்-வரி தானியப் பங்குகள் மற்றும் கிராமச் சமூகத் தன்னுரிமை.
sources:
  - Purananuru: Verses on kings, blacksmiths, and warriors
  - K. A. Nilakanta Sastri: The Cholas (Rural economic organization)
  - Noboru Karashima: South Indian History and Society (Oxford University Press)
---

# Sangam Marutham Agricultural Expansion & Kol-Uloc Craft Guild Sovereignty

In classical Tamil social theory, the artisan who manipulated fire and iron was recognized not as a subordinate laborer, but as the foundational catalyst of state revenue and food security.

### 1. Forest Clearance and Wetland Colonization
- The transition of the Kaveri, Vaigai, and Thamirabarani basins into intensively cultivated *nansei* (wetland) expanses depended directly on the quantity and sharpness of iron tools.
- Blacksmiths supplied the heavy felling axes (*kodali*) to clear thorny riparian jungles, the spades to excavate diversion canals from rivers, and the sickles to harvest multi-cropping cycles of paddy.

### 2. Hereditary Entitlements and Smithy Autonomy
- Early Tamil epigraphs demonstrate that rural communities granted blacksmiths inviolable customary land holdings (**kollach-chaani**) and mandatory grain dues (**kalam-vari / pangu**), collected straight from the harvest threshing floor.
- In exchange, the village smith was contractually obligated to maintain, sharpen, and re-quench all plowshares, weeders, and sickles without charging individual transactional fees, cementing an institutionalized socio-technological covenant.
"""
  },
  {
    "slug": "institution-ur-kollar-village-smithy-guilds-and-ayakkadai-plowshare-repair-endowments",
    "file": "institution-ur-kollar-village-smithy-guilds-and-ayakkadai-plowshare-repair-endowments.md",
    "category": "institution",
    "name_en": "Ur-Kollar Village Smithy Guilds & Ayakkadai Plowshare-Repair Endowments",
    "name_ta": "ஊர்க் கொல்லர் தொழிற்குழுக்கள் மற்றும் ஆயக்கடை உழுபடை பராமரிப்பு அறக்கொடைகள்",
    "era": "Pandya Era to Chola Era",
    "year_start": 500,
    "year_end": 1500,
    "thinai": "marutham",
    "summary_en": "The institutional governance of agrarian blacksmithing across medieval Tamil villages: organized Ur-Kollar smithy guilds operating central community workshops (ayakkadai) regulated by local assemblies (Ur and Sabha) to ensure continuous maintenance, iron recycling, and seasonal re-tipping of agrarian plows and cutting tools.",
    "summary_ta": "தமிழ் கிராமங்களில் வேளாண் கொல்லர் பணியின் நிறுவனக் கட்டமைப்பு: ஊர் மற்றும் சபை அமைப்புகளால் நெறிப்படுத்தப்பட்ட ஊர்க் கொல்லர் தொழிற்குழுக்கள்; உழவுக் காலத்திற்கு முன் கலப்பை மற்றும் அரிவாள்களைப் பழுதுபார்த்துப் புதுப்பிக்கும் ஆயக்கடைப் பட்டறை அமைப்புகள்.",
    "sources": [
      "South Indian Inscriptions, Vol. VIII: Inscriptions of Tirunelveli and Tenkasi Pandyas",
      "Noboru Karashima: Castes and Artisans in Medieval South India",
      "Epigraphia Indica: Village administration and artisan service tenures"
    ],
    "content": """---
slug: institution-ur-kollar-village-smithy-guilds-and-ayakkadai-plowshare-repair-endowments
category: institution
name_en: Ur-Kollar Village Smithy Guilds & Ayakkadai Plowshare-Repair Endowments
name_ta: ஊர்க் கொல்லர் தொழிற்குழுக்கள் மற்றும் ஆயக்கடை உழுபடை பராமரிப்பு அறக்கொடைகள்
era: Pandya Era to Chola Era
year_start: 500
year_end: 1500
thinai: marutham
summary_en: The institutional governance of agrarian blacksmithing across medieval Tamil villages: organized Ur-Kollar smithy guilds operating central community workshops (ayakkadai) regulated by local assemblies (Ur and Sabha) to ensure continuous maintenance, iron recycling, and seasonal re-tipping of agrarian plows and cutting tools.
summary_ta: தமிழ் கிராமங்களில் வேளாண் கொல்லர் பணியின் நிறுவனக் கட்டமைப்பு: ஊர் மற்றும் சபை அமைப்புகளால் நெறிப்படுத்தப்பட்ட ஊர்க் கொல்லர் தொழிற்குழுக்கள்; உழவுக் காலத்திற்கு முன் கலப்பை மற்றும் அரிவாள்களைப் பழுதுபார்த்துப் புதுப்பிக்கும் ஆயக்கடைப் பட்டறை அமைப்புகள்.
sources:
  - South Indian Inscriptions, Vol. VIII: Inscriptions of Tirunelveli and Tenkasi Pandyas
  - Noboru Karashima: Castes and Artisans in Medieval South India
  - Epigraphia Indica: Village administration and artisan service tenures
---

# Ur-Kollar Village Smithy Guilds & Ayakkadai Plowshare-Repair Endowments

The operational continuity of agricultural production in ancient and medieval Tamil Nadu was secured through corporate artisan institutions known in epigraphy as the **Ur-Kollar** (Village Blacksmiths) or **Ayakkadai** guilds.

### 1. Ayakkadai: The Institutional Village Workshop
- The village assembly allocated a centralized plot within the settlement commons for the communal smithy (**ayakkadai / pattarai**), strategically placed near water sources to facilitate rapid edge-quenching.
- The guild maintained collective stockpiles of forge-welding sand fluxes, charcoal reserves, and bloomery iron ingots, preventing individual supply disruptions during wartime or monsoons.

### 2. Pre-Monsoon Tool Servicing Protocols
- Prior to the onset of the Northeast monsoon (*Aadi perukku*), the guild operated under collective mobilization.
- Every farming household brought their blunt plows, bent sickles, and worn axes to the ayakkadai. The smiths worked day and night, re-hammering tips, forge-welding high-carbon edge inserts, and applying fresh differential clay-quenches (*patham kattudhal*).
- Payment was legally enforced through customary grain allocations (*kollan-pangu*) at harvest, guaranteeing food security for artisan families.
"""
  },
  {
    "slug": "text-sangam-purananuru-and-perumpanarruppadai-verses-on-blacksmith-hearths-and-sparking-anvils",
    "file": "text-sangam-purananuru-and-perumpanarruppadai-verses-on-blacksmith-hearths-and-sparking-anvils.md",
    "category": "text",
    "name_en": "Sangam Purananuru & Perumpanarruppadai Verses on Blacksmith Hearths & Sparking Anvils",
    "name_ta": "கொல்லன் உலைக்களம் மற்றும் தீப்பொறி பறக்கும் பட்டறை குறித்த புறநானூறு, பெரும்பாணாற்றுப்படைப் பாடல்கள்",
    "era": "Sangam Era",
    "year_start": -300,
    "year_end": 300,
    "thinai": "marutham",
    "summary_en": "Sangam literary verses capturing the sights, sounds, and technical metaphors of the Tamil blacksmith: the roaring leather bellows resembling an elephant's panting, sparks flying like shooting stars from red-hot iron anvils, and the vital role of the smith in forging tools of both tillage and battle.",
    "summary_ta": "பண்டைத் தமிழ்க் கொல்லனின் தொழிற்கூடத்தை விவரிக்கும் சங்கப் பாடல்கள்: யானையின் மூச்சிரைப்புப் போல ஒலிக்கும் தோல் துருத்தி, கனன்ற இரும்பை அடிக்கையில் விண்மீன்கள் போலத் தெறிக்கும் தீப்பொறிகள், உழவுக்கும் போருக்கும் படைக்கலங்களை வார்த்தளித்த கொல்லனின் பெருமை.",
    "sources": [
      "Purananuru (poems 95, 170, 312)",
      "Perumpanarruppadai (lines 205-212)",
      "Ainkurunuru: Descriptions of village smithies"
    ],
    "content": """---
slug: text-sangam-purananuru-and-blacksmith-verses
category: text
name_en: Sangam Purananuru & Perumpanarruppadai Verses on Blacksmith Hearths & Sparking Anvils
name_ta: கொல்லன் உலைக்களம் மற்றும் தீப்பொறி பறக்கும் பட்டறை குறித்த புறநானூறு, பெரும்பாணாற்றுப்படைப் பாடல்கள்
era: Sangam Era
year_start: -300
year_end: 300
thinai: marutham
summary_en: Sangam literary verses capturing the sights, sounds, and technical metaphors of the Tamil blacksmith: the roaring leather bellows resembling an elephant's panting, sparks flying like shooting stars from red-hot iron anvils, and the vital role of the smith in forging tools of both tillage and battle.
summary_ta: பண்டைத் தமிழ்க் கொல்லனின் தொழிற்கூடத்தை விவரிக்கும் சங்கப் பாடல்கள்: யானையின் மூச்சிரைப்புப் போல ஒலிக்கும் தோல் துருத்தி, கனன்ற இரும்பை அடிக்கையில் விண்மீன்கள் போலத் தெறிக்கும் தீப்பொறிகள், உழவுக்கும் போருக்கும் படைக்கலங்களை வார்த்தளித்த கொல்லனின் பெருமை.
sources:
  - Purananuru (poems 95, 170, 312)
  - Perumpanarruppadai (lines 205-212)
  - Ainkurunuru: Descriptions of village smithies
---

# Sangam Purananuru & Perumpanarruppadai Verses on Blacksmith Hearths & Sparking Anvils

Classical Sangam literature contains vivid firsthand observations of the blacksmith's craft, attesting to the ubiquitous presence and deep cultural veneration of metalworkers.

### 1. Perumpanarruppadai: The Anatomy of the Bellows
- In *Perumpanarruppadai* (lines 205–212), the bard guides wandering travelers past a roadside smithy:
  He compares the rhythmic heaving of the animal-skin bellows (*thuruthi*) to the deep, heavy panting of a weary wild elephant resting in the shade.
- The poet describes how the blast fans black charcoal into roaring white-hot embers, softening iron bars until they bend like wax under the smith's tongs.

### 2. Purananuru: The Sparking Anvil and Civic Duty
- In *Purananuru* 312, a heroic mother enumerates the five sacred duties of life:
  The king's duty is righteousness, the scholar's duty is virtue, the warrior's duty is courage, and the blacksmith's sacred duty is to forge sharp spears and implements (**vel vadithu koduthal kollarkku kadane**).
- In *Purananuru* 95, the poet Avvaiyar compares the King's well-oiled ceremonial weapons with the scarred, work-worn tools of the smithy, illustrating the constant wear, re-forging, and repair occurring upon the anvil (*adai-kallu*).
"""
  },
  {
    "slug": "place-sankarankovil-ancient-pandya-agricultural-bladesmith-haven",
    "file": "place-sankarankovil-ancient-pandya-agricultural-bladesmith-haven.md",
    "category": "place",
    "name_en": "Sankarankovil: Ancient Pandya Agricultural Bladesmith Haven",
    "name_ta": "சங்கரன்கோவில்: பண்டைய பாண்டிய வேளாண் இரும்புக் கொல்லர் தலம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "The renowned historical blacksmithing center of the southern Pandya realm in Sankarankovil (Tirunelveli region); celebrated for generations of master artisan families specializing in hand-forged agricultural sickles (kadhir-aruval), billhooks, and soil-tillage tools using differential clay-quenching.",
    "summary_ta": "தென்பாண்டி மண்டலத்தின் வரலாற்றுப் புகழ்மிக்க இரும்புக் கொல்லர் பட்டறை மையம்; தலைமுறை தலைமுறையாகக் கைதேர்ந்த கொல்லர் குடும்பங்களால் பதம் கட்டப்பட்ட கதிர் அரிவாள்கள், வெட்டு அரிவாள்கள் மற்றும் உழவுக் கருவிகள் வார்க்கப்பட்ட சங்கரன்கோவில் தலம்.",
    "sources": [
      "Tirunelveli District Gazetteer (H. R. Pate, 1917)",
      "South Indian Inscriptions: Pandya grants to blacksmith guilds in Tirunelveli region",
      "Traditional Blacksmithing Survey of Southern Tamil Nadu"
    ],
    "content": """---
slug: place-sankarankovil-ancient-pandya-agricultural-bladesmith-haven
category: place
name_en: "Sankarankovil: Ancient Pandya Agricultural Bladesmith Haven"
name_ta: "சங்கரன்கோவில்: பண்டைய பாண்டிய வேளாண் இரும்புக் கொல்லர் தலம்"
era: Sangam Era to Modern Era
year_start: -300
year_end: 2000
thinai: marutham
summary_en: The renowned historical blacksmithing center of the southern Pandya realm in Sankarankovil (Tirunelveli region); celebrated for generations of master artisan families specializing in hand-forged agricultural sickles (kadhir-aruval), billhooks, and soil-tillage tools using differential clay-quenching.
summary_ta: தென்பாண்டி மண்டலத்தின் வரலாற்றுப் புகழ்மிக்க இரும்புக் கொல்லர் பட்டறை மையம்; தலைமுறை தலைமுறையாகக் கைதேர்ந்த கொல்லர் குடும்பங்களால் பதம் கட்டப்பட்ட கதிர் அரிவாள்கள், வெட்டு அரிவாள்கள் மற்றும் உழவுக் கருவிகள் வார்க்கப்பட்ட சங்கரன்கோவில் தலம்.
sources:
  - Tirunelveli District Gazetteer (H. R. Pate, 1917)
  - South Indian Inscriptions: Pandya grants to blacksmith guilds in Tirunelveli region
  - Traditional Blacksmithing Survey of Southern Tamil Nadu
---

# Sankarankovil: Ancient Pandya Agricultural Bladesmith Haven

Nestled in the agricultural hinterland between the Western Ghats and the fertile plains of the Thamirabarani basin, **Sankarankovil** emerged as South India's pre-eminent sanctuary of agricultural edge-tool metallurgy.

### 1. Metallurgical Terroir and Geographic Advantage
- Sankarankovil's position gave its smiths direct access to rich iron-ore magnetites washed down from the Western Ghats foothills, as well as limitless charcoal from the dense *karuvelam* forests of the semi-arid plains.
- Proximity to both dryland sorghum farming tracts and wetland paddy river basins stimulated the development of an extensive repertoire of cutting implements customized to every soil type.

### 2. Living Heritage of the 'Sankarankovil Aruval'
- The region's sickles and billhooks gained legendary fame across South India under the regional moniker *Sankarankovil Aruval*.
- The hallmark of these blades is their distinctive musical ring when struck (evidence of complete martensitic transformation along the edge) and their uncanny ability to retain a razor edge through entire harvesting seasons without requiring oilstone re-grinding.
"""
  }
]

EDGES = [
  (
    "technology-leather-thuruthi-bellows-forced-blast-charcoal-hearth-smelting-and-forging-technology",
    "PRODUCED",
    "artifact-high-carbon-kadhir-aruval-harvesting-sickle-and-vetru-aruval-billhook",
    "material_culture", "Sangam Era to Modern Era",
    "Charcoal forced-draft hearth forging produced high-carbon sickle and billhook blades.",
    "Perumpanarruppadai & Metallurgy Studies"
  ),
  (
    "technology-differential-clay-slurry-water-quenching-and-patham-kattudhal-edge-tempering-technology",
    "APPLIES_CONCEPT",
    "concept-martensite-pearlite-microstructural-gradient-and-cutting-edge-tribology",
    "material_culture", "Sangam Era to Modern Era",
    "Differential clay-slurry edge quenching exploits martensite-pearlite transformation gradients.",
    "ASM Handbook & Indian Metallurgy"
  ),
  (
    "technology-leather-thuruthi-bellows-forced-blast-charcoal-hearth-smelting-and-forging-technology",
    "APPLIES_CONCEPT",
    "concept-high-silica-charcoal-carbon-diffusion-and-iron-forge-welding-kinetics",
    "material_culture", "Sangam Era to Modern Era",
    "Charcoal hearth heating enables solid-state carbon diffusion and flux-mediated forge welding.",
    "Journal of Archaeological Science"
  ),
  (
    "technology-differential-clay-slurry-water-quenching-and-patham-kattudhal-edge-tempering-technology",
    "USED_ON",
    "artifact-high-carbon-kadhir-aruval-harvesting-sickle-and-vetru-aruval-billhook",
    "material_culture", "Sangam Era to Modern Era",
    "Traditional patham kattudhal heat treatment is systematically applied to finish harvesting sickles.",
    "Traditional Blacksmithing Survey"
  ),
  (
    "technology-leather-thuruthi-bellows-forced-blast-charcoal-hearth-smelting-and-forging-technology",
    "DOCUMENTED_IN",
    "text-sangam-purananuru-and-perumpanarruppadai-verses-on-blacksmith-hearths-and-sparking-anvils",
    "material_culture", "Sangam Era",
    "Bellows-blown charcoal hearths and sparking anvils are vividly described in Perumpanarruppadai.",
    "Sangam Classical Anthologies"
  ),
  (
    "institution-ur-kollar-village-smithy-guilds-and-ayakkadai-plowshare-repair-endowments",
    "MAINTAINED",
    "artifact-heavy-wrought-iron-mammutti-spade-and-furrow-penetrating-kozhuk-kallu-plowshare",
    "material_culture", "Pandya Era to Chola Era",
    "Village smithy guilds maintained and re-tipped heavy iron spades and plowshares under communal tenure.",
    "South Indian Inscriptions Vol. VIII"
  ),
  (
    "institution-ur-kollar-village-smithy-guilds-and-ayakkadai-plowshare-repair-endowments",
    "LOCATED_AT",
    "place-sankarankovil-ancient-pandya-agricultural-bladesmith-haven",
    "material_culture", "Sangam Era to Modern Era",
    "Organized blacksmith workshops and hereditary guilds were concentrated at Sankarankovil.",
    "Tirunelveli District Gazetteer"
  ),
  (
    "concept-sangam-marutham-agricultural-expansion-and-kol-uloc-craft-guild-sovereignty",
    "ENABLED_BY",
    "technology-leather-thuruthi-bellows-forced-blast-charcoal-hearth-smelting-and-forging-technology",
    "material_culture", "Sangam Era to Modern Era",
    "The agrarian expansion of Marutham river valleys was enabled by smithy pyrotechnology.",
    "Noboru Karashima & Purananuru"
  ),
  (
    "place-sankarankovil-ancient-pandya-agricultural-bladesmith-haven",
    "PRODUCED",
    "artifact-high-carbon-kadhir-aruval-harvesting-sickle-and-vetru-aruval-billhook",
    "material_culture", "Sangam Era to Modern Era",
    "Sankarankovil was celebrated across South India for producing premium harvesting sickles.",
    "Tamil Nadu Handicrafts Records"
  ),
  (
    "text-sangam-purananuru-and-perumpanarruppadai-verses-on-blacksmith-hearths-and-sparking-anvils",
    "DESCRIBES_CONCEPT",
    "concept-sangam-marutham-agricultural-expansion-and-kol-uloc-craft-guild-sovereignty",
    "material_culture", "Sangam Era",
    "Sangam poems celebrate the civic obligation and societal prestige of the village blacksmith.",
    "Purananuru 312"
  )
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=== Phase 1: Markdown Dossiers Authoring ===")
    for d in DOSSIERS:
        sub = CATEGORY_DIRS[d["category"]]
        path = os.path.join(DOSSIER_DIR, sub, d["file"])
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(d["content"].strip() + "\n")
        print(f"Wrote dossier: {path}")

    print("=== Phase 2: PostgreSQL Lore Nodes Upsert ===")
    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    for d in DOSSIERS:
        props = {
            "source_file": f"{CATEGORY_DIRS[d['category']]}/{d['file']}",
            "civilization": "Ancient Tamil",
            "batch": "batch_63",
            "corpus": "agricultural_bladesmith_craft"
        }
        if d["category"] == "place":
            props["coordinates"] = [9.1700, 77.5300]
            props["haven_type"] = "monument"

        cur.execute("""
            INSERT INTO lore_nodes (
                slug, node_type, name_en, name_ta, era, year_start, year_end,
                thinai, summary_en, summary_ta, sources, layer, properties
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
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
