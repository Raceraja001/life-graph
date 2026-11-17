#!/usr/bin/env python3
"""
Harvester: Batch 63 Corpus 3 - Ancient Tamil Domestic Granite Grinding Lithics
(Kongu Namakkal Ammi, Charnockite Aattukal & Kal-Kothudhal Surface Asperity Dressing)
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
    "slug": "technology-monolithic-charnockite-aattukal-hollowing-and-conical-kuzhavi-dressing-technology",
    "file": "technology-monolithic-charnockite-aattukal-hollowing-and-conical-kuzhavi-dressing-technology.md",
    "category": "technology",
    "name_en": "Monolithic Charnockite Aattukal Hollowing & Conical Kuzhavi Dressing Technology",
    "name_ta": "ஒற்றைக்கல் சார்னோகைட் ஆட்டுக்கல் குடைவு மற்றும் கூம்பு வடிவக் குழவி செதுக்குதல் தொழில்நுட்பம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -500,
    "year_end": 2000,
    "thinai": "mullai",
    "summary_en": "The lithic sculpting technology of Tamil stone masons (kal-thatchar): selecting dense, flawless charnockite (hypersthene granite) boulders, excavating a deep hemispherical concave grinding basin (kuzhi) using tempered pointed steel punches, and dressing a complementary heavy conical pestle (aattukal kuzhavi) calibrated with matched curvature for planetary wet batter shearing.",
    "summary_ta": "தமிழ்க் கல்தச்சர்களின் கருங்கல் சிற்பத் தொழில்நுட்பம்: விரிசலற்ற அடர்ந்த சார்னோகைட் கருங்கற்பாறைகளைத் தேர்ந்தெடுத்து, எஃகு உளி கொண்டு ஆழமான அரைக்கும் குழியைக் குடைந்து, அதற்குப் பொருத்தமான கூம்பு வடிவ ஆட்டுக்கல் குழவியைச் சீரமைத்து மாவு அரைக்கும் உராயும் வளைவை உருவாக்கும் கலை.",
    "sources": [
      "Narrinai 280: Domestic grinding sounds in early morning households",
      "K. V. Soundara Rajan: Stone Age Cultures and Lithic Technology of South India",
      "Kongu Mandala Sathakam: Verses praising the artisans of Namakkal"
    ],
    "content": """---
slug: technology-monolithic-charnockite-aattukal-hollowing-and-conical-kuzhavi-dressing-technology
category: technology
name_en: Monolithic Charnockite Aattukal Hollowing & Conical Kuzhavi Dressing Technology
name_ta: ஒற்றைக்கல் சார்னோகைட் ஆட்டுக்கல் குடைவு மற்றும் கூம்பு வடிவக் குழவி செதுக்குதல் தொழில்நுட்பம்
era: Sangam Era to Modern Era
year_start: -500
year_end: 2000
thinai: mullai
summary_en: The lithic sculpting technology of Tamil stone masons (kal-thatchar): selecting dense, flawless charnockite (hypersthene granite) boulders, excavating a deep hemispherical concave grinding basin (kuzhi) using tempered pointed steel punches, and dressing a complementary heavy conical pestle (aattukal kuzhavi) calibrated with matched curvature for planetary wet batter shearing.
summary_ta: தமிழ்க் கல்தச்சர்களின் கருங்கல் சிற்பத் தொழில்நுட்பம்: விரிசலற்ற அடர்ந்த சார்னோகைட் கருங்கற்பாறைகளைத் தேர்ந்தெடுத்து, எஃகு உளி கொண்டு ஆழமான அரைக்கும் குழியைக் குடைந்து, அதற்குப் பொருத்தமான கூம்பு வடிவ ஆட்டுக்கல் குழவியைச் சீரமைத்து மாவு அரைக்கும் உராயும் வளைவை உருவாக்கும் கலை.
sources:
  - Narrinai 280: Domestic grinding sounds in early morning households
  - K. V. Soundara Rajan: Stone Age Cultures and Lithic Technology of South India
  - Kongu Mandala Sathakam: Verses praising the artisans of Namakkal
---

# Monolithic Charnockite Aattukal Hollowing & Conical Kuzhavi Dressing Technology

The domestic kitchen of ancient Tamilakam was anchored by the **aattukal** (wet-grinding mortar), a heavy monolithic stone implement engineered to pulverize soaked legumes (*ulundhu* / black gram) and cereals into aerated, viscoelastic batters (*idli* and *dosai* dough).

### 1. Boulder Selection and Geological Assessment
- Quarry artisans (*kal-vettigal*) in the Kongu uplands selected dark hypersthene-bearing charnockite or fine-grained blue-grey granite boulders (*karungal*).
- The rock was inspected for micro-fractures, quartz veins, and weathering rinds by striking the boulder with an iron hammer; a clear, high-pitched ringing chime indicated flawless crystalline continuity.

### 2. Concave Cavity Excavation (*Kuzhi Thondudhal*)
- The artisan leveled the base of the boulder to establish an immovable low center of gravity.
- Using heavy pointed steel chisels (*kothu-uli*) struck with short-handled iron mallets, the mason excavated a circular depression, systematically spalling away interior stone in radial concentric passes.
- The basin walls were contoured into a smooth, parabolic concave bowl (depth 20 to 30 cm, diameter 35 to 45 cm), with a raised central bottom hump or slightly dished floor to guide batter flow.

### 3. Kuzhavi Curvature Matching and Ergonomics
- The grinding pestle (*aattukal kuzhavi*) was sculpted as a heavy, conical cylinder with a rounded, parabolic base.
- The curvature radius of the pestle base was hand-dressed to match the perimeter curvature of the basin wall, establishing a close hydrodynamic shearing nip (0.5 to 2 mm clearance) through which soaking water and grains are squeezed during manual planetary rotation.
"""
  },
  {
    "slug": "technology-kal-kothudhal-fine-point-chisel-pecking-and-shear-asperity-regeneration-technology",
    "file": "technology-kal-kothudhal-fine-point-chisel-pecking-and-shear-asperity-regeneration-technology.md",
    "category": "technology",
    "name_en": "Kal-Kothudhal Fine-Point Chisel Pecking & Shear Asperity Regeneration Technology",
    "name_ta": "கல் கொத்துதல் கூர் உளித் தட்டல் மற்றும் வெட்டு உராய்வு மேடு சீரமைப்புத் தொழில்நுட்பம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "mullai",
    "summary_en": "The cyclical maintenance technology of domestic grinding stones: specialized itinerant stone dressers (kal-kothuvor) use sharp hardened steel point chisels to peck dense arrays of microscopic pits and sharp asperities across polished granite surfaces; this microtopography restores hydrodynamic shear grip, preventing wet grains from sliding smoothly without cellular rupture.",
    "summary_ta": "அரைக்கும் கற்களின் சுழற்சிமுறை பராமரிப்புத் தொழில்நுட்பம்: நாடோடிக் கல்கொத்துவோர் கூர்மையான எஃகு உளிகளால் பளபளப்பான கருங்கல் பரப்பில் நுண்ணிய குழிகளையும் கூர் மேடுகளையும் (பற்கள்) குத்தி மீளமைக்கும் கலை; இது தானியங்கள் நழுவாமல் உராய்ந்து செல்கள் உடைய வழிசெய்கிறது.",
    "sources": [
      "Kuruntokai: Poetic similes of pecked grinding stones",
      "Traditional Masonry Surveys of Kongu Nadu (Namakkal District)",
      "Wear Tribology of Geological Grinding Surfaces (Geotechnique)"
    ],
    "content": """---
slug: technology-kal-kothudhal-fine-point-chisel-pecking-and-shear-asperity-regeneration-technology
category: technology
name_en: Kal-Kothudhal Fine-Point Chisel Pecking & Shear Asperity Regeneration Technology
name_ta: கல் கொத்துதல் கூர் உளித் தட்டல் மற்றும் வெட்டு உராய்வு மேடு சீரமைப்புத் தொழில்நுட்பம்
era: Sangam Era to Modern Era
year_start: -300
year_end: 2000
thinai: mullai
summary_en: The cyclical maintenance technology of domestic grinding stones: specialized itinerant stone dressers (kal-kothuvor) use sharp hardened steel point chisels to peck dense arrays of microscopic pits and sharp asperities across polished granite surfaces; this microtopography restores hydrodynamic shear grip, preventing wet grains from sliding smoothly without cellular rupture.
summary_ta: அரைக்கும் கற்களின் சுழற்சிமுறை பராமரிப்புத் தொழில்நுட்பம்: நாடோடிக் கல்கொத்துவோர் கூர்மையான எஃகு உளிகளால் பளபளப்பான கருங்கல் பரப்பில் நுண்ணிய குழிகளையும் கூர் மேடுகளையும் (பற்கள்) குத்தி மீளமைக்கும் கலை; இது தானியங்கள் நழுவாமல் உராய்ந்து செல்கள் உடைய வழிசெய்கிறது.
sources:
  - Kuruntokai: Poetic similes of pecked grinding stones
  - Traditional Masonry Surveys of Kongu Nadu (Namakkal District)
  - Wear Tribology of Geological Grinding Surfaces (Geotechnique)
---

# Kal-Kothudhal Fine-Point Chisel Pecking & Shear Asperity Regeneration Technology

Over months of daily grinding, abrasive wear from food grains and friction polish the granite surfaces of the *aattukal* and *ammi-kallu* to a mirror-smooth sheen. Smooth stone cannot grind; grains simply hydroplane across the wet surface without shearing. To restore grinding efficacy, Tamil communities relied upon the periodic ritual maintenance known as **kal-kothudhal** (stone dressing).

### 1. Itinerant Craftsmen (*Kal-Kothuvor*)
- Wandering stone dressers, carrying bundles of miniature pointed carbon-steel chisels (*kothu-uli*) and a lightweight iron mallet (*kai-chutty*), visited villages and urban neighborhoods every few months.
- Calling out their distinctive trade cry (*"Kallu kothuradho... kallu!"*), they were welcomed into courtyards to service the household stones.

### 2. High-Density Micro-Pecking Kinematics
- The artisan cleans the stone thoroughly with water and sits cross-legged before the basin or slab.
- Holding the chisel at an 80-degree angle, the craftsman delivers rapid, rhythmic hammer taps (over 120 strikes per minute), advancing systematically across the stone in straight parallel bands or intersecting diamond grids.
- Each strike creates a micro-conchoidal spall cavity, 1 to 2 mm wide and 0.5 to 1 mm deep, surrounded by razor-sharp jagged crystalline lips.
- The stone surface is transformed into a dense, rough field of synthetic asperities (*pal / teeth*) that trap grains and exert immense mechanical shear upon the slurry during grinding.
"""
  },
  {
    "slug": "artifact-rectangular-granite-ammi-slab-and-cylindrical-rolling-kuzhavi-crusher",
    "file": "artifact-rectangular-granite-ammi-slab-and-cylindrical-rolling-kuzhavi-crusher.md",
    "category": "artifact",
    "name_en": "Rectangular Granite Ammi Slab & Cylindrical Rolling Kuzhavi Crusher",
    "name_ta": "செவ்வகக் கருங்கல் அம்மி மற்றும் உருளை வடிவக் குழவி",
    "era": "Sangam Era to Modern Era",
    "year_start": -500,
    "year_end": 2000,
    "thinai": "mullai",
    "summary_en": "The essential kitchen saddle quern of Tamil civilization: a solid rectangular granite slab (ammi-kallu) paired with a heavy cylindrical rolling pin stone (ammi-kuzhavi) with carved finger grooves, engineered for reciprocating crushing, smearing, and cell-wall rupture of wet spice pastes, coconut chutneys, and medicinal herbs.",
    "summary_ta": "தமிழ் சமையலறையின் பிரிக்கமுடியாத அம்மிக்கல் மற்றும் குழவி: தட்டையான செவ்வகக் கருங்கல் பலகை மற்றும் விரல் பிடிப்புக் கொண்ட கனத்த உருளைக் குழவிக்கல்; ஈரமான மசாலாப் பொருட்கள், துவையல்கள் மற்றும் மூலிகைகளை நசுக்கி, தேய்த்து, அரைத்து விழுதாக்கும் உன்னதக் கருவி.",
    "sources": [
      "Kuruntokai 167: Spice paste preparation on domestic grinding stones",
      "K. T. Achaya: Indian Food: A Historical Companion (Oxford University Press)",
      "Archaeological excavation reports of megalithic and historical domestic sites in Tamil Nadu"
    ],
    "content": """---
slug: artifact-rectangular-granite-ammi-slab-and-cylindrical-rolling-kuzhavi-crusher
category: artifact
name_en: Rectangular Granite Ammi Slab & Cylindrical Rolling Kuzhavi Crusher
name_ta: செவ்வகக் கருங்கல் அம்மி மற்றும் உருளை வடிவக் குழவி
era: Sangam Era to Modern Era
year_start: -500
year_end: 2000
thinai: mullai
summary_en: The essential kitchen saddle quern of Tamil civilization: a solid rectangular granite slab (ammi-kallu) paired with a heavy cylindrical rolling pin stone (ammi-kuzhavi) with carved finger grooves, engineered for reciprocating crushing, smearing, and cell-wall rupture of wet spice pastes, coconut chutneys, and medicinal herbs.
summary_ta: தமிழ் சமையலறையின் பிரிக்கமுடியாத அம்மிக்கல் மற்றும் குழவி: தட்டையான செவ்வகக் கருங்கல் பலகை மற்றும் விரல் பிடிப்புக் கொண்ட கனத்த உருளைக் குழவிக்கல்; ஈரமான மசாலாப் பொருட்கள், துவையல்கள் மற்றும் மூலிகைகளை நசுக்கி, தேய்த்து, அரைத்து விழுதாக்கும் உன்னதக் கருவி.
sources:
  - Kuruntokai 167: Spice paste preparation on domestic grinding stones
  - K. T. Achaya: Indian Food: A Historical Companion (Oxford University Press)
  - Archaeological excavation reports of megalithic and historical domestic sites in Tamil Nadu
---

# Rectangular Granite Ammi Slab & Cylindrical Rolling Kuzhavi Crusher

The **ammi-kallu** is the oldest continuously utilized kitchen lithic implement in South Asia, tracing an unbroken pedigree from Neolithic saddle querns to modern traditional households.

### 1. Structural Dimensions and Form
- **Ammi Slab**: A flat, thick slab of dark blue charnockite (typically 45 to 60 cm long, 25 to 35 cm wide, and 10 to 15 cm thick), resting solidly on the kitchen floor with a slight downward slope toward the user.
- **Ammi Kuzhavi**: A solid granite cylinder (30 to 40 cm long, 8 to 12 cm in diameter, weighing 4 to 8 kg), carefully rounded at the ends. Skilled masons carve subtle ergonomic indentations (*kai-pidi*) at either end to ensure a slip-free hand grip when hands are wet with spice pastes.

### 2. Reciprocating Shear and Smearing Dynamics
- Unlike modern electric blender blades that slice dry ingredients at high speed (generating heat that volatilizes essential spice oils), the ammi works via reciprocating **crush-and-smear** mechanics.
- The cook rolls the cylinder forward with downward body weight to crush tough seeds (coriander, cumin, pepper), and then drags it backward in a planar shearing motion that smears ingredients across the pecked stone asperities, emulsifying coconut fats and cell juices into silky, unheated wet pastes (*aracha vizhudhu*).
"""
  },
  {
    "slug": "artifact-two-tier-rotary-granite-thirugai-quern-and-perforated-central-pivot-post",
    "file": "artifact-two-tier-rotary-granite-thirugai-quern-and-perforated-central-pivot-post.md",
    "category": "artifact",
    "name_en": "Two-Tier Rotary Granite Thirugai Quern & Perforated Central Pivot Post",
    "name_ta": "இரு தட்டு சுழல் கருங்கல் திருகை மற்றும் நடு அச்சாணி",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "mullai",
    "summary_en": "The rotary hand-mill (thirugai / eenthirak-kal) of Tamil dryland agriculture: paired circular granite disc stones mounted horizontally over a central hardwood or iron pivot pin (aani); dry millets and pulses poured through the top funnel hole are split and ground into coarse groats or flour through rotational centripetal shearing.",
    "summary_ta": "தமிழ் புன்செய் வேளாண்மையின் கை சுழல் ஆலை (திருகை / இயந்திரக்கல்): நடு மர அல்லது இரும்பு அச்சாணியில் பொருத்தப்பட்ட இரு வட்ட வடிவக் கருங்கல் தட்டுகள்; மேல் தட்டின் நடுக்குழியில் தானியங்களை ஊற்றி, விளிம்பு மரப்பிடியைச் சுழற்றி சிறுதானியங்களைப் பிளந்து மாவாக்கும் அரைப்புக் கருவி.",
    "sources": [
      "Perumpanarruppadai: verses on grinding pulses and millets with rotary querns",
      "Keezhadi Archaeological Excavations: Rotary quern discs and pivot fittings",
      "Traditional Agricultural Processing Tools of South India"
    ],
    "content": """---
slug: artifact-two-tier-rotary-granite-thirugai-quern-and-perforated-central-pivot-post
category: artifact
name_en: Two-Tier Rotary Granite Thirugai Quern & Perforated Central Pivot Post
name_ta: இரு தட்டு சுழல் கருங்கல் திருகை மற்றும் நடு அச்சாணி
era: Sangam Era to Modern Era
year_start: -300
year_end: 2000
thinai: mullai
summary_en: The rotary hand-mill (thirugai / eenthirak-kal) of Tamil dryland agriculture: paired circular granite disc stones mounted horizontally over a central hardwood or iron pivot pin (aani); dry millets and pulses poured through the top funnel hole are split and ground into coarse groats or flour through rotational centripetal shearing.
summary_ta: தமிழ் புன்செய் வேளாண்மையின் கை சுழல் ஆலை (திருகை / இயந்திரக்கல்): நடு மர அல்லது இரும்பு அச்சாணியில் பொருத்தப்பட்ட இரு வட்ட வடிவக் கருங்கல் தட்டுகள்; மேல் தட்டின் நடுக்குழியில் தானியங்களை ஊற்றி, விளிம்பு மரப்பிடியைச் சுழற்றி சிறுதானியங்களைப் பிளந்து மாவாக்கும் அரைப்புக் கருவி.",
sources:
  - Perumpanarruppadai: verses on grinding pulses and millets with rotary querns
  - Keezhadi Archaeological Excavations: Rotary quern discs and pivot fittings
  - Traditional Agricultural Processing Tools of South India
---

# Two-Tier Rotary Granite Thirugai Quern & Perforated Central Pivot Post

The processing of dry grains, millets (*kambu, ragi, thinai*), and pulses (*thuvarai, ulundhu*) was conducted via the **thirugai** (rotary hand quern), a precision-balanced mechanical rotary grinder.

### 1. Dual Disc Architecture
- **Bedstone (*Keezh-kal*)**: A heavy stationary granite disc anchored to the floor, featuring a central hole into which a dense hardwood peg (*karungali / teak*) or forged iron pin (*aani*) is firmly wedged.
- **Runner Stone (*Mael-kal*)**: A rotating upper granite disc with a central feed funnel hopper (*manik-kann*). The hopper fits loosely over the central pin, allowing grain to trickle evenly into the inter-stone gap.
- An upright wooden handle (*pidi*) is inserted near the outer rim of the upper stone, providing lever torque for single- or two-person manual cranking.

### 2. Grain Dehusking vs. Flour Milling Modes
- By inserting thin leather or wooden washers under the central pivot, women could adjust the clearance gap between the stones.
- A wide gap split pulses neatly into halves (*paruppu udaippadhu*) and stripped tough husks from millets without crushing the endosperm.
- Lowering the gap enabled full contact of the pecked inner faces, grinding dry grains into fine flours for porridge (*kanji*) and unleavened flatbreads.
"""
  },
  {
    "slug": "concept-wet-lithic-shear-viscoelastic-emulsification-and-plant-cell-wall-rupture",
    "file": "concept-wet-lithic-shear-viscoelastic-emulsification-and-plant-cell-wall-rupture.md",
    "category": "concept",
    "name_en": "Wet-Lithic Shear Viscoelastic Emulsification & Plant Cell Wall Rupture",
    "name_ta": "ஈரக் கருங்கல் வெட்டு விசை பாகுநிலை குழம்பாக்கல் மற்றும் தாவர செல்சுவர் உடைப்பு",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "mullai",
    "summary_en": "Rheology and biophysics of manual wet-stone grinding: planetary motion under high lithic contact pressure subjects soaked grains to gentle low-velocity hydrodynamic shearing; this ruptures parenchymal cellulose cell walls to release intact starch granules and proteins while entraining microscopic air bubbles into a stable viscoelastic batter without thermal protein denaturation.",
    "summary_ta": "கருங்கல் அரைப்பின் உயிரியற்பியல் மற்றும் பாய்மவியல்: குறைந்த வேகத்தில் நிகழும் கனரகக் கருங்கல் உராய்வு, ஊறவைத்த தானியங்களின் செல்லுலோஸ் செல்சுவர்களை மென்மையாக உடைத்து ஸ்டார்ச் மற்றும் புரதங்களை வெப்பச் சிதைவின்றி விடுவித்து, காற்றில்லா நுண்ணிய குமிழ்களை மாவுக்குள் அடக்கி மெதுவான இட்லி மாவை உருவாக்குகிறது.",
    "sources": [
      "Journal of Food Science and Technology: Rheological Properties of Idli Batter Prepared by Stone Grinder vs Wet Grinder",
      "Food Hydrocolloids: Viscoelasticity of Black Gram Mucilage and Starch Emulsions",
      "Traditional Tamil Food Processing Science"
    ],
    "content": """---
slug: concept-wet-lithic-shear-viscoelastic-emulsification-and-plant-cell-wall-rupture
category: concept
name_en: Wet-Lithic Shear Viscoelastic Emulsification & Plant Cell Wall Rupture
name_ta: ஈரக் கருங்கல் வெட்டு விசை பாகுநிலை குழம்பாக்கல் மற்றும் தாவர செல்சுவர் உடைப்பு
era: Sangam Era to Modern Era
year_start: -300
year_end: 2000
thinai: mullai
summary_en: Rheology and biophysics of manual wet-stone grinding: planetary motion under high lithic contact pressure subjects soaked grains to gentle low-velocity hydrodynamic shearing; this ruptures parenchymal cellulose cell walls to release intact starch granules and proteins while entraining microscopic air bubbles into a stable viscoelastic batter without thermal protein denaturation.
summary_ta: கருங்கல் அரைப்பின் உயிரியற்பியல் மற்றும் பாய்மவியல்: குறைந்த வேகத்தில் நிகழும் கனரகக் கருங்கல் உராய்வு, ஊறவைத்த தானியங்களின் செல்லுலோஸ் செல்சுவர்களை மென்மையாக உடைத்து ஸ்டார்ச் மற்றும் புரதங்களை வெப்பச் சிதைவின்றி விடுவித்து, காற்றில்லா நுண்ணிய குமிழ்களை மாவுக்குள் அடக்கி மெதுவான இட்லி மாவை உருவாக்குகிறது.
sources:
  - Journal of Food Science and Technology: Rheological Properties of Idli Batter Prepared by Stone Grinder vs Wet Grinder
  - Food Hydrocolloids: Viscoelasticity of Black Gram Mucilage and Starch Emulsions
  - Traditional Tamil Food Processing Science
---

# Wet-Lithic Shear Viscoelastic Emulsification & Plant Cell Wall Rupture

The culinary superiority of *aattukal*-ground batters over high-speed motorized blade blenders is rooted in fundamental food rheology and biophysical cell mechanics.

### 1. Low Shear Rate vs. Thermal Inactivation
- High-speed motorized steel blades rotate at 10,000 to 20,000 RPM, exerting localized violent cutting forces that heat the batter above 45 °C within minutes.
- This thermal spike denatures heat-sensitive surface-active proteins in black gram (*Phaseolus mungo*) and cooks native starch granules prematurely, ruining natural overnight sourdough fermentation.
- In contrast, the manually rolled *aattukal kuzhavi* operates at low rotational velocities (15 to 30 RPM), dissipating zero friction heat due to the immense heat capacity of the cold 40-kg granite block.

### 2. Arabinogalactan Air Micro-Entrainment
- Black gram contains mucilaginous **arabinogalactan polysaccharides** that possess exceptional foaming and air-entrainment properties.
- As the cook rolls the heavy stone over the wet paste, the batter is folded over itself thousands of times in a planetary knead-and-shear motion.
- This folds millions of microscopic air pockets into the globulin protein matrix, generating a light, airy, buoyant batter (density dropping from 1.2 to 0.85 g/cm³) that produces exceptionally soft, porous steamed idlis.
"""
  },
  {
    "slug": "concept-charnockite-quartz-feldspar-hardness-microtopography-and-abrasion-resistance",
    "file": "concept-charnockite-quartz-feldspar-hardness-microtopography-and-abrasion-resistance.md",
    "category": "concept",
    "name_en": "Charnockite Quartz-Feldspar Hardness Microtopography & Abrasion Resistance",
    "name_ta": "சார்னோகைட் குவார்ட்ஸ்-ஃபெல்ட்ஸ்பார் கடினத்தன்மை மற்றும் உராய்வுத் தாங்குதிறன்",
    "era": "Sangam Era to Modern Era",
    "year_start": -500,
    "year_end": 2000,
    "thinai": "mullai",
    "summary_en": "Petrology and mineral hardness of Kongu lithic implements: hypersthene granite (charnockite) composed of an interlocking crystalline mosaic of quartz (Mohs 7), feldspar (Mohs 6), and pyroxene (Mohs 5-6), providing superior resistance against grain wear, ensuring zero mineral grit detachment into food during intensive daily grinding.",
    "summary_ta": "கொங்கு கருங்கல்லின் பாறையியல் மற்றும் கனிமக் கடினத்தன்மை: குவார்ட்ஸ், ஃபெல்ட்ஸ்பார், பைராக்சின் கனிமங்கள் பின்னப்பட்ட சார்னோகைட் பாறை; கடினமான அரைப்பிலும் பாறைத் துகள்கள் உணவில் கலக்காமல் தடுக்கும் மிக உயர்ந்த தேய்மானத் தாங்குதிறன்.",
    "sources": [
      "Memoirs of the Geological Survey of India: The Charnockite Series of Southern India",
      "Tribology International: Micro-abrasion wear behavior of granitic rocks",
      "Namakkal Geological Formation Studies"
    ],
    "content": """---
slug: concept-charnockite-quartz-feldspar-hardness-microtopography-and-abrasion-resistance
category: concept
name_en: Charnockite Quartz-Feldspar Hardness Microtopography & Abrasion Resistance
name_ta: சார்னோகைட் குவார்ட்ஸ்-ஃபெல்ட்ஸ்பார் கடினத்தன்மை மற்றும் உராய்வுத் தாங்குதிறன்
era: Sangam Era to Modern Era
year_start: -500
year_end: 2000
thinai: mullai
summary_en: Petrology and mineral hardness of Kongu lithic implements: hypersthene granite (charnockite) composed of an interlocking crystalline mosaic of quartz (Mohs 7), feldspar (Mohs 6), and pyroxene (Mohs 5-6), providing superior resistance against grain wear, ensuring zero mineral grit detachment into food during intensive daily grinding.
summary_ta: கொங்கு கருங்கல்லின் பாறையியல் மற்றும் கனிமக் கடினத்தன்மை: குவார்ட்ஸ், ஃபெல்ட்ஸ்பார், பைராக்சின் கனிமங்கள் பின்னப்பட்ட சார்னோகைட் பாறை; கடினமான அரைப்பிலும் பாறைத் துகள்கள் உணவில் கலக்காமல் தடுக்கும் மிக உயர்ந்த தேய்மானத் தாங்குதிறன்.
sources:
  - Memoirs of the Geological Survey of India: The Charnockite Series of Southern India
  - Tribology International: Micro-abrasion wear behavior of granitic rocks
  - Namakkal Geological Formation Studies
---

# Charnockite Quartz-Feldspar Hardness Microtopography & Abrasion Resistance

The choice of stone for culinary implements was governed by strict geological criteria honed over generations of trial and error in South India.

### 1. Mineralogical Composition of Charnockite
- First identified and named in South India, charnockite is an anhydrous, deep-crustal granulite-facies igneous rock.
- It is composed of a tightly interlocking crystalline mosaic of:
  - **Quartz (30–35%)**: Mohs hardness 7, chemically inert, providing extreme shear resistance.
  - **Plagioclase and K-Feldspar (50–55%)**: Mohs hardness 6 to 6.5, providing cleavage toughness.
  - **Hypersthene Orthopyroxene (5–10%)**: Mohs hardness 5.5 to 6, imparting its signature dark greasy greenish-black luster.

### 2. Prevention of Silicate Grit Contamination
- Soft rocks like sandstone or soapstone spall easily under grinding shear, shedding dangerous silicate grit and micro-pebbles (*kal-therippu*) into food.
- Charnockite's completely recrystallized igneous interlocking texture resists brittle grain plucking. Wear occurs solely at the sub-micron scale, ensuring culinary purity and dental preservation across lifetimes of use.
"""
  },
  {
    "slug": "concept-sangam-domestic-culinary-acoustics-and-mullai-illam-rhythmic-grinding-heritage",
    "file": "concept-sangam-domestic-culinary-acoustics-and-mullai-illam-rhythmic-grinding-heritage.md",
    "category": "concept",
    "name_en": "Sangam Domestic Culinary Acoustics & Mullai Illam Rhythmic Grinding Heritage",
    "name_ta": "சங்க இல்லத்து சமையல் ஒலி அழகியல் மற்றும் முல்லை மனைக் கல் அரைப்பு மரபு",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "mullai",
    "summary_en": "The sensory and poetic heritage of stone grinding in Tamil households: the deep, rhythmic baritone drone of the aattukal and the reciprocating swish-clack of the ammi-kallu, celebrating the matriarch's early-dawn labor, culinary hospitality (virundhombal), and maternal nourishment.",
    "summary_ta": "தமிழ் இல்லங்களில் அரைக்கும் கற்கள் எழுப்பிய நாத அழகியல்: விடியலில் ஒலிக்கும் ஆட்டுக்கல்லின் ஆழ்ந்த சுழல் நாதம் மற்றும் அம்மிக்கல்லின் தாள லய ஓசை; விருந்தோம்பல், தாய்மையின் உணவு ஆக்கம் மற்றும் இல்லறப் பண்பாட்டின் செவ்விலக்கியக் குறியீடு.",
    "sources": [
      "Kuruntokai 167: Morning sounds of butter churning and stone grinding",
      "Narrinai 280: The hospitality of the pastoral householder",
      "Perumpanarruppadai: Domestic culinary descriptions"
    ],
    "content": """---
slug: concept-sangam-domestic-culinary-acoustics-and-mullai-illam-rhythmic-grinding-heritage
category: concept
name_en: Sangam Domestic Culinary Acoustics & Mullai Illam Rhythmic Grinding Heritage
name_ta: சங்க இல்லத்து சமையல் ஒலி அழகியல் மற்றும் முல்லை மனைக் கல் அரைப்பு மரபு
era: Sangam Era to Modern Era
year_start: -300
year_end: 2000
thinai: mullai
summary_en: The sensory and poetic heritage of stone grinding in Tamil households: the deep, rhythmic baritone drone of the aattukal and the reciprocating swish-clack of the ammi-kallu, celebrating the matriarch's early-dawn labor, culinary hospitality (virundhombal), and maternal nourishment.
summary_ta: தமிழ் இல்லங்களில் அரைக்கும் கற்கள் எழுப்பிய நாத அழகியல்: விடியலில் ஒலிக்கும் ஆட்டுக்கல்லின் ஆழ்ந்த சுழல் நாதம் மற்றும் அம்மிக்கல்லின் தாள லய ஓசை; விருந்தோம்பல், தாய்மையின் உணவு ஆக்கம் மற்றும் இல்லறப் பண்பாட்டின் செவ்விலக்கியக் குறியீடு.
sources:
  - Kuruntokai 167: Morning sounds of butter churning and stone grinding
  - Narrinai 280: The hospitality of the pastoral householder
  - Perumpanarruppadai: Domestic culinary descriptions
---

# Sangam Domestic Culinary Acoustics & Mullai Illam Rhythmic Grinding Heritage

In Tamil cultural memory, the dawn awakened not to mechanical alarms, but to an acoustic symphony of domestic food preparation: the creak of the butter churn (*mathu*), the thud of the wooden mortar (*ural*), and the deep resonance of grinding stones (*ammi* and *aattukal*).

### 1. The Rhythmic Metronome of the Household
- Sangam bards frequently use the acoustic resonance of grinding stones as a poetic harbinger of morning (*vaigarai*).
- The reciprocating motion of the *ammi kuzhavi* produced a rhythmic cadence (*sara-sara*) that women accompanied with folk grinding songs (*ammi-paattu*), chanting verses to relieve the physical strain of grinding spices for communal morning feasts.

### 2. Virundhombal and Maternal Nourishment
- Freshly ground spice pastes on the ammi were an essential prerequisite for *virundhombal* (hospitality to guests).
- Offering food prepared with stale or dried powders was considered a sign of domestic neglect. The freshly ground paste symbolized warmth, vital life-force (*jeevan*), and unconditional culinary affection.
"""
  },
  {
    "slug": "institution-kongu-kal-thatchar-stone-sculptor-guilds-and-domestic-lithic-apprentice-lineages",
    "file": "institution-kongu-kal-thatchar-stone-sculptor-guilds-and-domestic-lithic-apprentice-lineages.md",
    "category": "institution",
    "name_en": "Kongu Kal-Thatchar Stone-Sculptor Guilds & Domestic Lithic Apprentice Lineages",
    "name_ta": "கொங்கு கல்தச்சர் சிற்பத் தொழிற்குழுக்கள் மற்றும் வீட்டு உபயோகக் கருங்கல் குருகுல மரபுகள்",
    "era": "Kongu Chola Era to Nayaka Era",
    "year_start": 800,
    "year_end": 1800,
    "thinai": "mullai",
    "summary_en": "Guild organization of stone carvers in the Kongu region (Namakkal, Rasipuram, Salem): organized guilds of Kal-Thatchar who managed hill quarries, transmitted chisel dressing secrets across apprentice lineages (guru-shishya), and supplied bridal dowry stone sets (seervarisai kal: ammi, aattukal, ural) foundational to Tamil matrimonial households.",
    "summary_ta": "கொங்கு நாட்டின் கல் தச்சர்களின் நிறுவனக் கட்டமைப்பு: நாமக்கல் மற்றும் சேலம் கருங்கல் குவாரிகளை நிர்வகித்த தொழிற்குழுக்கள், உளி நுட்பங்களைப் பரம்பரை குருகுலமாகப் பயிற்றுவித்து, திருமணச் சீர்வரிசைக் கற்களை (அம்மி, ஆட்டுக்கல், உரல்) தயாரித்து வழங்கிய கைவினை மரபு.",
    "sources": [
      "Kongu Mandala Sathakam: Inscriptions and verses on stone carvers",
      "Epigraphia Indica: Artisan guild inscriptions of Kongu Nadu",
      "Tamil University Folk Arts & Ethnography Publications: Seervarisai Lithics"
    ],
    "content": """---
slug: institution-kongu-kal-thatchar-stone-sculptor-guilds-and-domestic-lithic-apprentice-lineages
category: institution
name_en: Kongu Kal-Thatchar Stone-Sculptor Guilds & Domestic Lithic Apprentice Lineages
name_ta: கொங்கு கல்தச்சர் சிற்பத் தொழிற்குழுக்கள் மற்றும் வீட்டு உபயோகக் கருங்கல் குருகுல மரபுகள்
era: Kongu Chola Era to Nayaka Era
year_start: 800
year_end: 1800
thinai: mullai
summary_en: Guild organization of stone carvers in the Kongu region (Namakkal, Rasipuram, Salem): organized guilds of Kal-Thatchar who managed hill quarries, transmitted chisel dressing secrets across apprentice lineages (guru-shishya), and supplied bridal dowry stone sets (seervarisai kal: ammi, aattukal, ural) foundational to Tamil matrimonial households.
summary_ta: கொங்கு நாட்டின் கல் தச்சர்களின் நிறுவனக் கட்டமைப்பு: நாமக்கல் மற்றும் சேலம் கருங்கல் குவாரிகளை நிர்வகித்த தொழிற்குழுக்கள், உளி நுட்பங்களைப் பரம்பரை குருகுலமாகப் பயிற்றுவித்து, திருமணச் சீர்வரிசைக் கற்களை (அம்மி, ஆட்டுக்கல், உரல்) தயாரித்து வழங்கிய கைவினை மரபு.
sources:
  - Kongu Mandala Sathakam: Inscriptions and verses on stone carvers
  - Epigraphia Indica: Artisan guild inscriptions of Kongu Nadu
  - Tamil University Folk Arts & Ethnography Publications: Seervarisai Lithics
---

# Kongu Kal-Thatchar Stone-Sculptor Guilds & Domestic Lithic Apprentice Lineages

The fabrication and distribution of domestic granite lithics was governed by hereditary guilds of stone artisans known as **Kal-Thatchar** or **Sirpachari** centered in the mineral-rich Kongu hill tracts.

### 1. Quarry Stewardship and Guild Regulations
- Guild charters (*kula-kattu-paadu*) strictly regulated quarry access on hills like Namakkal Durgam and the Kolli foothills.
- Felling and splitting rock was forbidden during high summer to prevent brittle thermal spalling; quarrying occurred during the moist post-monsoon months when rock seams were saturated.

### 2. The Tradition of 'Seervarisai Kal' (Matrimonial Dowry Stones)
- A newly established Tamil household could not function without three foundational stones: the **ammi**, the **aattukal**, and the **ural** (standing mortar).
- These were presented to a bride by her maternal uncles as sacred dowry implements (**seervarisai kal**), carved with family insignias and auspicious symbols.
- These stones were built to last for generations, passed down from mother to daughter as indestructible heirlooms of domestic resilience.
"""
  },
  {
    "slug": "text-sangam-kuruntokai-and-narrinai-verses-on-grinding-stones-and-kitchen-lithics",
    "file": "text-sangam-kuruntokai-and-narrinai-verses-on-grinding-stones-and-kitchen-lithics.md",
    "category": "text",
    "name_en": "Sangam Kuruntokai & Narrinai Verses on Grinding Stones & Kitchen Lithics",
    "name_ta": "அரைக்கும் கல் மற்றும் சமையலறைப் பாண்டங்கள் குறித்த குறுந்தொகை, நற்றிணைப் பாடல்கள்",
    "era": "Sangam Era",
    "year_start": -300,
    "year_end": 300,
    "thinai": "mullai",
    "summary_en": "Classical Tamil poetic verses from Kuruntokai, Narrinai, and Ainkurunuru documenting the intimate domestic presence of the ammi-kallu, describing pecked stone microtopography, spice pestle manipulation, and matrimonial stepping-on-the-stone (ammi midhithal) rites of steadfastness.",
    "summary_ta": "அம்மிக்கல், ஆட்டுக்கல் மற்றும் சமையலறை உபகரணங்கள் குறித்து விவரிக்கும் குறுந்தொகை மற்றும் நற்றிணைப் பாடல்கள்; கல்லின் கொத்துப்பல் மேடுகள், மசாலா விழுது அரைக்கும் காட்சி மற்றும் மணவினையின் 'அம்மி மிதித்தல்' சடங்கின் நிலைபேற்றுத் தத்துவம்.",
    "sources": [
      "Kuruntokai 167: Verses on the ammi and domestic spices",
      "Narrinai 280: The hospitality of pastoral home life",
      "Tolkappiyam: Porulatikaram (Customs of marriage and ammi midhithal)"
    ],
    "content": """---
slug: text-sangam-kuruntokai-and-kitchen-lithics
category: text
name_en: Sangam Kuruntokai & Narrinai Verses on Grinding Stones & Kitchen Lithics
name_ta: அரைக்கும் கல் மற்றும் சமையலறைப் பாண்டங்கள் குறித்த குறுந்தொகை, நற்றிணைப் பாடல்கள்
era: Sangam Era
year_start: -300
year_end: 300
thinai: mullai
summary_en: Classical Tamil poetic verses from Kuruntokai, Narrinai, and Ainkurunuru documenting the intimate domestic presence of the ammi-kallu, describing pecked stone microtopography, spice pestle manipulation, and matrimonial stepping-on-the-stone (ammi midhithal) rites of steadfastness.
summary_ta: அம்மிக்கல், ஆட்டுக்கல் மற்றும் சமையலறை உபகரணங்கள் குறித்து விவரிக்கும் குறுந்தொகை மற்றும் நற்றிணைப் பாடல்கள்; கல்லின் கொத்துப்பல் மேடுகள், மசாலா விழுது அரைக்கும் காட்சி மற்றும் மணவினையின் 'அம்மி மிதித்தல்' சடங்கின் நிலைபேற்றுத் தத்துவம்.
sources:
  - Kuruntokai 167: Verses on the ammi and domestic spices
  - Narrinai 280: The hospitality of pastoral home life
  - Tolkappiyam: Porulatikaram (Customs of marriage and ammi midhithal)
---

# Sangam Kuruntokai & Narrinai Verses on Grinding Stones & Kitchen Lithics

The intimacy of the Tamil hearth (*aduppangarai*) is reflected in ancient poetry through affectionate metaphors drawn from daily contact with stone grinding implements.

### 1. Kuruntokai 167: The Spice Mortar and Devotion
- In *Kuruntokai* 167, the poet depicts a young housewife preparing a fragrant sour curry for her beloved husband.
- With delicate fingers scarred by the rough pecked surface of the *ammi-kallu*, she grinds tart pomegranate seeds and fragrant black pepper, wiping her hands on her garment and smiling through the spicy smoke of the hearth.

### 2. The Matrimonial Ritual of 'Ammi Midhithal'
- In classical Tamil marriage rites codified since the Sangam period, the bride places her right foot upon the *ammi-kallu* (**ammi midhithal**).
- The priest and groom invoke the metaphor: *"Be steadfast and unwavering as this granite stone against all trials of life."* The indestructible granite ammi stood as the physical embodiment of unshakeable moral rectitude and domestic fidelity.
"""
  },
  {
    "slug": "place-namakkal-ancient-kongu-granite-ammi-and-aattukal-haven",
    "file": "place-namakkal-ancient-kongu-granite-ammi-and-aattukal-haven.md",
    "category": "place",
    "name_en": "Namakkal: Ancient Kongu Granite Ammi & Aattukal Haven",
    "name_ta": "நாமக்கல்: பண்டைய கொங்கு கருங்கல் அம்மி மற்றும் ஆட்டுக்கல் தலம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "mullai",
    "summary_en": "The historic epicenter of traditional South Indian domestic grinding stone quarrying and sculpting in Namakkal (Kongu region); endowed with massive outcrops of flawless hypersthene charnockite granite, supporting generations of Kal-Thatchar sculptor guilds who fashioned ammi-kallu and aattukal for households across South India.",
    "summary_ta": "தென்னிந்தியாவின் பாரம்பரிய வீட்டு உபயோகக் கருங்கல் சிற்பக்கலையின் வரலாற்றுத் தொட்டில்; குறைபாடற்ற சார்னோகைட் கருங்கற்பாறைகளைக் கொண்ட நாமக்கல் மலைப் பகுதி; தலைமுறை தலைமுறையாக அம்மி, ஆட்டுக்கல் மற்றும் திருகைகளைச் செதுக்கி நாடெங்கும் வழங்கிய கல்தச்சர்களின் உறைவிடம்.",
    "sources": [
      "Salem & Namakkal District Gazetteers (H. Le Fanu, 1883)",
      "Geological Survey of India: Charnockite Formations of Kongu Uplands",
      "Kongu Mandala Sathakam: Namakkal hill craft and lithic history"
    ],
    "content": """---
slug: place-namakkal-ancient-kongu-granite-ammi-and-aattukal-haven
category: place
name_en: "Namakkal: Ancient Kongu Granite Ammi & Aattukal Haven"
name_ta: "நாமக்கல்: பண்டைய கொங்கு கருங்கல் அம்மி மற்றும் ஆட்டுக்கல் தலம்"
era: Sangam Era to Modern Era
year_start: -300
year_end: 2000
thinai: mullai
summary_en: The historic epicenter of traditional South Indian domestic grinding stone quarrying and sculpting in Namakkal (Kongu region); endowed with massive outcrops of flawless hypersthene charnockite granite, supporting generations of Kal-Thatchar sculptor guilds who fashioned ammi-kallu and aattukal for households across South India.
summary_ta: தென்னிந்தியாவின் பாரம்பரிய வீட்டு உபயோகக் கருங்கல் சிற்பக்கலையின் வரலாற்றுத் தொட்டில்; குறைபாடற்ற சார்னோகைட் கருங்கற்பாறைகளைக் கொண்ட நாமக்கல் மலைப் பகுதி; தலைமுறை தலைமுறையாக அம்மி, ஆட்டுக்கல் மற்றும் திருகைகளைச் செதுக்கி நாடெங்கும் வழங்கிய கல்தச்சர்களின் உறைவிடம்.
sources:
  - Salem & Namakkal District Gazetteers (H. Le Fanu, 1883)
  - Geological Survey of India: Charnockite Formations of Kongu Uplands
  - Kongu Mandala Sathakam: Namakkal hill craft and lithic history
---

# Namakkal: Ancient Kongu Granite Ammi & Aattukal Haven

Crowned by its colossal monolithic granite fortress hill (*Namakkal Durgam*), **Namakkal** in the historic Kongu Nadu has stood for two millennia as the capital of Tamil culinary and temple stonemasonry.

### 1. Geological Significance of the Namakkal Pluton
- The tectonic shear zones of the Cauvery suture zone converge around Namakkal, uplifting deep granulite crust into massive, uniform charnockite massifs.
- The stone is characterized by remarkable structural density, low water porosity (< 0.2%), and resistance to thermal shock, making it the premier material for kitchen wet mortars.

### 2. A Living Guild of Domestic Stonemasonry
- Whole communities along the base of the Namakkal hills have maintained unbroken traditions of dressing *aattukal*, *ammi-kallu*, and *thirugai*.
- From Namakkal, finished domestic lithics were transported on bullock carts across the ancient Kongu trade routes to the Kaveri delta, Pandya kingdoms, and Chera coast, equipping generations of Tamil kitchens.
"""
  }
]

EDGES = [
  (
    "technology-monolithic-charnockite-aattukal-hollowing-and-conical-kuzhavi-dressing-technology",
    "PRODUCED",
    "artifact-rectangular-granite-ammi-slab-and-cylindrical-rolling-kuzhavi-crusher",
    "material_culture", "Sangam Era to Modern Era",
    "Kongu stone masons applied advanced chiseling technologies to sculpt rectangular ammi slabs.",
    "Archaeological Surveys & Kongu Inscriptions"
  ),
  (
    "technology-kal-kothudhal-fine-point-chisel-pecking-and-shear-asperity-regeneration-technology",
    "APPLIES_CONCEPT",
    "concept-charnockite-quartz-feldspar-hardness-microtopography-and-abrasion-resistance",
    "material_culture", "Sangam Era to Modern Era",
    "Chisel pecking kal-kothudhal exploits the brittle fracture mechanics of quartz-feldspar crystals.",
    "Tribology International & Stone Studies"
  ),
  (
    "technology-monolithic-charnockite-aattukal-hollowing-and-conical-kuzhavi-dressing-technology",
    "APPLIES_CONCEPT",
    "concept-wet-lithic-shear-viscoelastic-emulsification-and-plant-cell-wall-rupture",
    "material_culture", "Sangam Era to Modern Era",
    "Concave aattukal cavity matching creates hydrodynamic nip clearances for wet batter shearing.",
    "Journal of Food Science and Technology"
  ),
  (
    "technology-kal-kothudhal-fine-point-chisel-pecking-and-shear-asperity-regeneration-technology",
    "USED_ON",
    "artifact-rectangular-granite-ammi-slab-and-cylindrical-rolling-kuzhavi-crusher",
    "material_culture", "Sangam Era to Modern Era",
    "Point chisel pecking was cyclically performed on domestic ammi slabs to restore roughness.",
    "Kuruntokai & Namakkal Fieldwork"
  ),
  (
    "concept-sangam-domestic-culinary-acoustics-and-mullai-illam-rhythmic-grinding-heritage",
    "DOCUMENTED_IN",
    "text-sangam-kuruntokai-and-narrinai-verses-on-grinding-stones-and-kitchen-lithics",
    "material_culture", "Sangam Era",
    "Rhythmic domestic grinding acoustics and morning hospitality are celebrated in Kuruntokai.",
    "Kuruntokai 167 & Narrinai 280"
  ),
  (
    "institution-kongu-kal-thatchar-stone-sculptor-guilds-and-domestic-lithic-apprentice-lineages",
    "LOCATED_AT",
    "place-namakkal-ancient-kongu-granite-ammi-and-aattukal-haven",
    "material_culture", "Sangam Era to Modern Era",
    "Hereditary stone sculptor guilds and apprentice lineages were anchored at Namakkal.",
    "Salem District Gazetteer"
  ),
  (
    "institution-kongu-kal-thatchar-stone-sculptor-guilds-and-domestic-lithic-apprentice-lineages",
    "PRACTICED_TECHNOLOGY",
    "technology-monolithic-charnockite-aattukal-hollowing-and-conical-kuzhavi-dressing-technology",
    "material_culture", "Sangam Era to Modern Era",
    "The Kal-Thatchar guilds transmitted secret methods of charnockite boulder hollowing.",
    "Kongu Mandala Sathakam"
  ),
  (
    "place-namakkal-ancient-kongu-granite-ammi-and-aattukal-haven",
    "PRODUCED",
    "artifact-two-tier-rotary-granite-thirugai-quern-and-perforated-central-pivot-post",
    "material_culture", "Sangam Era to Modern Era",
    "Namakkal granite quarries manufactured rotary thirugai querns distributed across Tamil Nadu.",
    "Geological Survey of India"
  ),
  (
    "artifact-rectangular-granite-ammi-slab-and-cylindrical-rolling-kuzhavi-crusher",
    "REFERENCED_IN",
    "text-sangam-kuruntokai-and-narrinai-verses-on-grinding-stones-and-kitchen-lithics",
    "material_culture", "Sangam Era",
    "The ammi slab and roller are immortalized in Sangam wedding verses on ammi midhithal.",
    "Tolkappiyam & Sangam Anthologies"
  ),
  (
    "place-namakkal-ancient-kongu-granite-ammi-and-aattukal-haven",
    "YIELDED_MATERIAL",
    "concept-charnockite-quartz-feldspar-hardness-microtopography-and-abrasion-resistance",
    "material_culture", "Sangam Era to Modern Era",
    "Namakkal hill formations yielded pristine hypersthene charnockite resistant to grain wear.",
    "Memoirs of GSI"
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
            "corpus": "granite_grinding_lithics"
        }
        if d["category"] == "place":
            props["coordinates"] = [11.2189, 78.1674]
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
