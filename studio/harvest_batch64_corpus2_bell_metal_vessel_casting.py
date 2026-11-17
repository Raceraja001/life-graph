#!/usr/bin/env python3
"""
Harvester: Batch 64 Corpus 2 - Ancient Tamil Bell-Metal Vessel Casting & Vengala-Paathiram Metallurgy
(High-Tin Bronze Eutectoid Smelting, Cauvery Loam Core Molding, Acoustic Resonance Tuning & Kamakshi Vilakku Casting)
"""

import os
import json
import psycopg2
from psycopg2.extras import Json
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
    "slug": "technology-high-tin-bell-metal-alloy-smelting-and-crucible-pyrometry",
    "file": "technology-high-tin-bell-metal-alloy-smelting-and-crucible-pyrometry.md",
    "category": "technology",
    "name_en": "High-Tin Bell-Metal Alloy Smelting & Crucible Pyrometry",
    "name_ta": "உயர்தர தகர வெண்கல உலோகக் கலவை உருக்கு மற்றும் மூசை வெப்ப அளவீட்டு நுட்பம்",
    "era": "Classical Sangam to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Pyrotechnological smelting of high-tin bronze (vengalam / kanju) with a strict 78:22 copper-to-tin weight ratio within closed refractory clay crucibles (moosai) fired by hardwood charcoal; controlled thermal melting at 1050°C yielding sonorous beta-phase acoustic resonance without porous gas entrapment or tin segregation.",
    "summary_ta": "78:22 என்ற துல்லியமான செம்பு மற்றும் தகர விகிதத்தில் உயர் தகர வெண்கலத்தை (வெண்கலம் / கஞ்சு) பயனற்ற களிமண் மூசைகளில் இட்டு மரக்கரி கொண்டு 1050°C வெப்பத்தில் உருக்கும் பண்டைய உலோகவியல் நுட்பம்; துளைகள் இன்றி ஒலியதிர்வு நயமும் தூய்மையும் கொண்ட பீட்டா-கட்ட வெண்கலத்தை உருவாக்குகிறது.",
    "sources": [
      "Silappadikaram: references to kanja-karar (bell-metal founders)",
      "National Institute of Advanced Studies (NIAS) Archaeo-metallurgy Monographs on South Indian Bronzes",
      "Geographical Indications Registry: Nachiarkoil Brass & Bell Metal Craft Documentation"
    ],
    "content": """---
slug: technology-high-tin-bell-metal-alloy-smelting-and-crucible-pyrometry
category: technology
name_en: High-Tin Bell-Metal Alloy Smelting & Crucible Pyrometry
name_ta: உயர்தர தகர வெண்கல உலோகக் கலவை உருக்கு மற்றும் மூசை வெப்ப அளவீட்டு நுட்பம்
era: Classical Sangam to Modern Era
thinai: marutham
tags: [bell-metal, metallurgy, high-tin-bronze, smelting, crucible, pyrometry, vengalam, kanju]
---

# High-Tin Bell-Metal Alloy Smelting & Crucible Pyrometry
(உயர்தர தகர வெண்கல உலோகக் கலவை உருக்கு மற்றும் மூசை வெப்ப அளவீட்டு நுட்பம்)

## 1. Metallurgical Foundations
Bell-metal (*Vengalam*, வெண்கலம் or *Kanju*, கஞ்சு) is a specialized binary intermetallic alloy composed of approximately 78% pure copper (*chembu*) and 22% refined tin (*thakaram*) by weight. This composition hovers near the eutectoid transformation point of the copper-tin phase diagram.

When molten at approximately 1050°C and appropriately cast, it yields a crystalline lattice with extraordinary sonic sustain and ringing clarity, completely unlike ordinary commercial brass (copper-zinc) or low-tin bronze.

## 2. The Crucible & Hearth (*Moosai & Ulai*)
- **Refractory Crucible (*Moosai*)**: Hand-molded from local tank silt (*vandu kalimann*), blended with chopped rice straw, cow dung, and fine graphite dust. The organic binders burn away during pre-heating, leaving micro-porous refractory walls capable of withstanding thermal shock above 1200°C without cracking.
- **Charcoal Pit Hearth (*Kollan Ulai*)**: Below-ground pit furnace fueled by dense tamarind (*Tamarindus indica*) or acacia (*karuvelam*) hardwood charcoal, which provides sulfur-free reducing atmospheres.
- **Air Blast Induction**: Twin manual goatskin bellows (*thuruthi*) blow continuous low-pressure oxygen through subterranean terracotta tuyeres (*neruppuk-kuzhai*).

## 3. Visual Pyrometry & Slag Removal
Without electronic thermocouples, ancient Tamil master metallurgists (*sthapathis* and *kammalars*) determined the exact pour temperature through visual flame coloration:
1. **Dull Red (700°C)**: Tin melts and initiates diffusion into the solidifying copper lattice.
2. **Bright Orange-Yellow (950°C)**: Complete liquation of both elements.
3. **Bluish-White Incandescence with Emerald Corona (1050°C–1080°C)**: The copper vapor green hue signals instantaneous readiness for slag skimming using dry wooden poles (*theek-kole*) and subsequent pouring.
"""
  },
  {
    "slug": "artifact-ancient-nachiarkoil-ornamental-lost-wax-brass-kamakshi-vilakku",
    "file": "artifact-ancient-nachiarkoil-ornamental-lost-wax-brass-kamakshi-vilakku.md",
    "category": "artifact",
    "name_en": "Ancient Nachiarkoil Ornamental Lost-Wax Brass Kamakshi Vilakku",
    "name_ta": "பண்டைய நாச்சியார்கோயில் மெழுகு உருக்கு காமாட்சி விளக்கு கலைப்படைப்பு",
    "era": "Medieval Chola to Modern Era",
    "year_start": 900,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Ceremonial cast-brass domestic and temple oil lamp manufactured in Nachiarkoil using the cire-perdue (lost-wax) and loam piece-mold process; features an intricately sculpted divine arch (prabhavali) depicting Goddess Kamakshi flanked by sacred elephants (Gaja-Lakshmi motif), an oil reservoir saucer with five directional wick spouts, and a hollow flared trumpet base with screw-threaded assembly.",
    "summary_ta": "நாச்சியார்கோயிலில் மெழுகு உருக்கு மற்றும் ஆற்று வண்டல் மண் அச்சுக் கொண்டு வார்க்கப்படும் பித்தளைக் காமாட்சி விளக்கு; கஜலட்சுமி மற்றும் காமாட்சி அன்னையின் திருவுருவம் தாங்கிய வேலைப்பாட்டுடன் கூடிய பிரபாவளி, ஐந்து முகத் திரித் தட்டு மற்றும் திருகு முறையில் இணையும் அகன்ற பீட அமைப்பைக் கொண்ட மங்கல விளக்கு.",
    "sources": [
      "Census of India: Handicrafts Survey Monographs - Brass & Bell Metal of Nachiarkoil",
      "Geographical Indications Journal No. 35 (Nachiarkoil Kuthuvilakku)",
      "Chola Epigraphs of Kulothunga I detailing temple perpetual lamps (nonda-vilakku)"
    ],
    "content": """---
slug: artifact-ancient-nachiarkoil-ornamental-lost-wax-brass-kamakshi-vilakku
category: artifact
name_en: Ancient Nachiarkoil Ornamental Lost-Wax Brass Kamakshi Vilakku
name_ta: பண்டைய நாச்சியார்கோயில் மெழுகு உருக்கு காமாட்சி விளக்கு கலைப்படைப்பு
era: Medieval Chola to Modern Era
thinai: marutham
tags: [kamakshi-vilakku, nachiarkoil, brass, lamp, lost-wax, cire-perdue, metallurgy]
---

# Ancient Nachiarkoil Ornamental Lost-Wax Brass Kamakshi Vilakku
(பண்டைய நாச்சியார்கோயில் மெழுகு உருக்கு காமாட்சி விளக்கு கலைப்படைப்பு)

## 1. Iconography & Design Architecture
The *Kamakshi Vilakku* (காமாட்சி விளக்கு) or *Nachiarkoil Kuthuvilakku* is an immortal cultural artifact of Tamil domestic and temple ritual. The lamp represents the light of primordial knowledge (*jnana-oli*) and prosperity.

The artifact consists of four modular precision castings fitted together via hand-cut imperial screw threads (*thirugu*):
1. **Peedam (Flared Pedestal Base)**: A heavy circular trumpet base weighted to keep the center of gravity low, preventing tipping during crowded ceremonies.
2. **Thandu (Central Column Stem)**: A fluted or ringed baluster column providing grip for ritual circumambulation.
3. **Thattu (Oil Reservoir Tray)**: A deep scalloped dish engineered with five protruding pouring grooved spouts (*thiri-mugangal*) facing the cardinal directions.
4. **Prabhavali & Annapakshi (Nimbus Arch Finial)**: An intricately sculpted backplate framing Goddess Kamakshi seated on an eight-petaled lotus flanked by two lustration elephants, topped by a stylized mythical celestial swan (*Annapakshi*).

## 2. Lost-Wax Modeling (*Madhuchishtavidhana*)
The delicate finial details are first hand-sculpted using a formulated modeling wax composed of pure unbleached bee honey-wax (*thaen mezhugu*), dammar resin (*damar / kungiliyam*), and castor oil. The artist carves facial expressions and jewel necklaces with warm copper spatulas. When clay slurry is poured over the wax and baked, the wax drains away without ash residue, leaving negative cavities for molten brass ingress.
"""
  },
  {
    "slug": "technology-riverine-alluvial-loam-mold-compaction-and-venting-technology",
    "file": "technology-riverine-alluvial-loam-mold-compaction-and-venting-technology.md",
    "category": "technology",
    "name_en": "Riverine Alluvial Loam Mold Compaction & Venting Technology",
    "name_ta": "காவிரி ஆற்று வண்டல் மண் அச்சு இறுக்கம் மற்றும் காற்று வெளியேற்று நுட்பம்",
    "era": "Medieval Chola to Modern Era",
    "year_start": 900,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Foundry molding methodology unique to the Cauvery river basin near Nachiarkoil; uses natural alluvial river silt (vandu man) mixed with sifted fine river sand, burnt paddy husk ash, and jaggery water binders to construct dense two-part loam piece-molds and internal hollow cores with intricate wire vents that vent high-pressure steam and prevent gaseous blowholes during liquid bronze pouring.",
    "summary_ta": "நாச்சியார்கோயில் காவிரிப் படுகைக்கே உரிய மணல் அச்சுத் தொழில்நுட்பம்; ஆற்று வண்டல் மண், உமிச் சாம்பல், ஆற்று மணல் மற்றும் வெல்லக் கரைசல் பிணைப்பு கொண்டு உருவாக்கப்படும் இருபகுதி மண் அச்சு; வார்க்கப்படும் திரவ உலோகத்தின் வெப்பக் காற்று மற்றும் நீராவியை வெளியேற்றி குமிழ்கள் இல்லாத திடமான வார்ப்பை உறுதி செய்யும் நுண்துளைக் காற்றோட்டக் கட்டமைப்பு.",
    "sources": [
      "Indian Foundry Journal: Traditional Sand and Loam Molding in Tamil Nadu",
      "All India Handicrafts Board Technical Bulletins on Metal Casting",
      "Field Studies of the Nachiarkoil Artisans Cooperative Society"
    ],
    "content": """---
slug: technology-riverine-alluvial-loam-mold-compaction-and-venting-technology
category: technology
name_en: Riverine Alluvial Loam Mold Compaction & Venting Technology
name_ta: காவிரி ஆற்று வண்டல் மண் அச்சு இறுக்கம் மற்றும் காற்று வெளியேற்று நுட்பம்
era: Medieval Chola to Modern Era
thinai: marutham
tags: [loam-mold, alluvial-silt, vandu-man, venting, foundry, nachiarkoil, casting]
---

# Riverine Alluvial Loam Mold Compaction & Venting Technology
(காவிரி ஆற்று வண்டல் மண் அச்சு இறுக்கம் மற்றும் காற்று வெளியேற்று நுட்பம்)

## 1. Geological Uniqueness of Cauvery Silt (*Vandu Man*)
The metallurgical prominence of Nachiarkoil is fundamentally tied to its hyper-local geology. The irrigation channels of the Cauvery River deposit ultra-fine colloidal silt known as *Vandu Man* (வண்டல் மண்). 

This natural sediment possesses a self-bonding balance of sub-micron illite/kaolinite clay minerals and microscopic sub-angular quartz grains, offering ideal properties for metal casting:
- High green strength when tamped into molding boxes.
- Excellent collapsibility after metal solidification, allowing easy core breakout.
- Ultra-smooth surface replication yielding cast parts with negligible surface roughness.

## 2. Loam Preparation Formula
The molders prepare distinct layering grades:
1. **Facing Sand (*Mugappu Man*)**: Sieved through ultra-fine muslin cloth and tempered with fermented jaggery water (*vellam karasal*). This layer directly contacts the wax pattern or wooden master model.
2. **Backing Loam (*Pin-Man*)**: Coarser sand mixed with 15% burnt rice husk ash (*umikkari*), providing open macro-porosity that absorbs expanding steam.

## 3. Venting Architecture (*Kaatru-Puzhai*)
Liquid bell metal enters molds at 1050°C. Trapped air or steam generated from residual clay moisture creates dangerous hydrostatic backpressure and structural voids (*blowholes*). 

To prevent this, molders pierce the damp loam with fine copper wires to form a labyrinth of degassing channels (*kaatru vazhi* / vents) that guide hot gases away from the cavity to atmospheric chimneys.
"""
  },
  {
    "slug": "artifact-resonant-acoustic-ceremonial-uruli-and-kinnam-culinary-vessel",
    "file": "artifact-resonant-acoustic-ceremonial-uruli-and-kinnam-culinary-vessel.md",
    "category": "artifact",
    "name_en": "Resonant Acoustic Ceremonial Uruli & Kinnam Culinary Vessel",
    "name_ta": "ஒலியதிர்வு கொண்ட சடங்கு உருளி மற்றும் கிண்ண சமையல் கலம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Traditional bell-metal shallow cooking cauldron (uruli) and hemispherical eating bowl (vengala kinnam); characterized by thick circular cast rims, smooth lathe-turned interiors, and high thermal retention; prized in Tamil banquets and temple prasadam preparation for its even heat distribution, food preservation properties, and golden acoustic ring when struck.",
    "summary_ta": "அகன்ற வட்ட விளிம்பும் ஆழமற்ற அடிப்பரப்பும் கொண்ட பாரம்பரிய வெண்கல உருளி மற்றும் அரைக்கோளக் கிண்ணம்; வெப்பத்தைச் சீராகப் பரப்பி உணவை நீண்ட நேரம் சூடாக வைத்திருக்கும் திறன்; தட்டினால் மணியோசை போல் கணீரென ஒலிக்கும் ஒலியதிர்வு நயமும், நஞ்சில்லா சமையல் பண்பும் கொண்ட தமிழர் பாரம்பரிய சமையற்கலம்.",
    "sources": [
      "Pathupattu: banquet descriptions in Porunararruppadai",
      "Siddha Materia Medica: dietary health impacts of bell-metal and copper utensils",
      "U.V. Swaminatha Iyer: En Charithiram culinary accounts"
    ],
    "content": """---
slug: artifact-resonant-acoustic-ceremonial-uruli-and-kinnam-culinary-vessel
category: artifact
name_en: Resonant Acoustic Ceremonial Uruli & Kinnam Culinary Vessel
name_ta: ஒலியதிர்வு கொண்ட சடங்கு உருளி மற்றும் கிண்ண சமையல் கலம்
era: Sangam Era to Modern Era
thinai: marutham
tags: [uruli, kinnam, bell-metal, cookware, culinary, vessel, resonance, prasadam]
---

# Resonant Acoustic Ceremonial Uruli & Kinnam Culinary Vessel
(ஒலியதிர்வு கொண்ட சடங்கு உருளி மற்றும் கிண்ண சமையல் கலம்)

## 1. Culinary Architecture & Thermal Physics
In traditional Tamil culinary culture, the bell-metal *Uruli* (உருளி) represents the pinnacle of slow-cooking thermal engineering. Unlike thin brass or iron vessels, a hand-cast bell-metal uruli possesses heavy walls (6 mm to 12 mm thick) with a parabolic floor profile.

Thermal advantages include:
- **Thermal Inertia**: The dense 78:22 copper-tin matrix acts as a massive thermal reservoir, preventing hot spots and scorched sauces when simmering thick temple offerings like *Sarkarai Pongal* or *Panchamirtham*.
- **Chemical Non-Reactivity**: When fully solidified and properly seasoned with sesame oil and boiled rice starch, high-tin bronze does not leach toxic verdigris (*kalimbu* / copper carbonate) into moderate food acids, making it safe for daily milk, lentil, and rice preparation.

## 2. Acoustic Character & Tuning
A true high-tin bell-metal vessel rings with a bell-like musical tone lasting 8 to 15 seconds when struck along its rim with a knuckle. In Tamil households, the resonant tone of a newly purchased *vengala kinnam* (eating bowl) was carefully inspected at the metalsmith's stall to verify metallurgical purity and absence of hairline internal cracks.

## 3. Ergonomic Finishing
The cast uruli is mounted upon a water-powered or treadle wooden lathe where hand scrapers shear away oxide skin, producing a radiant golden satin sheen that resists food adhesion.
"""
  },
  {
    "slug": "institution-ancient-chola-nachiarkoil-vengala-kammalar-metallurgical-guild",
    "file": "institution-ancient-chola-nachiarkoil-vengala-kammalar-metallurgical-guild.md",
    "category": "institution",
    "name_en": "Ancient Chola Nachiarkoil Vengala Kammalar Metallurgical Guild",
    "name_ta": "பண்டைய சோழர் கால நாச்சியார்கோயில் வெண்கலக் கம்மாளர் தொழிற்குழுமம்",
    "era": "Medieval Chola to Modern Era",
    "year_start": 950,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Hereditary metallurgical artisan guild (Kammalar / Vishwakarma) established in Nachiarkoil near Kumbakonam under imperial Chola royal patronage; governed standard alloy proportions, apprenticed foundry techniques, regulated temple lamp commissions, and maintained specialized community foundries that preserved high-tin bronze and brass casting lineages across centuries.",
    "summary_ta": "கும்பகோணம் அருகே உள்ள நாச்சியார்கோயிலில் சோழ மன்னர்களின் ஆதரவுடன் தோன்றிய பாரம்பரிய வெண்கல மற்றும் பித்தளைக் கம்மாளர் தொழிற்குழுமம்; உலோகக் கலவை விகிதங்கள், இளையோருக்கான பட்டறைப் பயிற்சி மற்றும் கோயில் விளக்கு வார்ப்பு நெறிமுறைகளைப் பேணிப் பல நூற்றாண்டுகளாகத் தொழிற்பாரம்பரியத்தை வளர்த்த தன்னாட்சி அமைப்பு.",
    "sources": [
      "South Indian Inscriptions Vol. II: Chola copper-plate grants to artisan guilds",
      "R. Nagaswamy: Masterpieces of Chola Bronzes and Guild Records",
      "Madras District Gazetteers: Tanjore District Metalcraft Communities"
    ],
    "content": """---
slug: institution-ancient-chola-nachiarkoil-vengala-kammalar-metallurgical-guild
category: institution
name_en: Ancient Chola Nachiarkoil Vengala Kammalar Metallurgical Guild
name_ta: பண்டைய சோழர் கால நாச்சியார்கோயில் வெண்கலக் கம்மாளர் தொழிற்குழுமம்
era: Medieval Chola to Modern Era
thinai: marutham
tags: [kammalar, guild, nachiarkoil, metallurgy, chola, artisans, foundry, vishwakarma]
---

# Ancient Chola Nachiarkoil Vengala Kammalar Metallurgical Guild
(பண்டைய சோழர் கால நாச்சியார்கோயில் வெண்கலக் கம்மாளர் தொழிற்குழுமம்)

## 1. Historical Genesis & Imperial Settlement
During the expansion of the Chola empire under Rajaraja Chola I and Rajendra Chola I, monumental stone temple construction sparked massive demand for sacred ritual vessels, hanging bells, and eternal flame lamps (*nonda-vilakku*). 

The Chola crown settled master metalsmiths (*Kanja-kammalar*) in agricultural nodal centers along the Cauvery delta, with Nachiarkoil emerging as the dedicated hub for domestic and ceremonial hollow-ware due to its proximity to the mineral sandbeds of the Thirumalai-rajan river.

## 2. Guild Structure & Apprenticeship
The guild (*Sreni* / *Kammalar Kootamaippu*) operated as a closed hereditary academy:
- **Sthapathi (Chief Master Architect/Founder)**: Oversaw iconographic proportions (*Talamana*), alloy formulation, and crucible firing.
- **Varkkarar (Molder)**: Mastered loam sand preparation, wax modeling, and sprued venting.
- **Pattaraik-karar (Lathe Turner & Polisher)**: Turned raw rough castings on wooden mandrels to achieve final balance and acoustic tuning.
- **Apprenticeship (*Kula-Kalthi*)**: Boys began training at age 12, progressing from furnace charcoal crushing to crucible tamping before handling liquid bronze.

## 3. Standards of Quality & Seal of Guarantee
The guild strictly inspected every vessel. Any piece exhibiting porosity, micro-cracks, or off-ratio zinc adulteration was smashed and returned to the crucible. Approved pieces were stamped with the master's mark, preserving Nachiarkoil's reputation across the Bay of Bengal trade basin.
"""
  },
  {
    "slug": "place-nachiarkoil-ancient-chola-bell-metal-vengalam-haven",
    "file": "place-nachiarkoil-ancient-chola-bell-metal-vengalam-haven.md",
    "category": "place",
    "name_en": "Ancient Nachiarkoil Bell-Metal & Brass Haven",
    "name_ta": "பண்டைய நாச்சியார்கோயில் வெண்கல மற்றும் பித்தளை வார்ப்புப் புவிசார் மையம்",
    "era": "Imperial Chola to Modern Era",
    "year_start": 950,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Renowned metallurgic craft settlement situated at coordinates 10.9167° N, 79.4333° E along the Thirumalairajan river in the Thanjavur-Kumbakonam agrarian belt; internationally acclaimed for its centuries-old brass lamp and bell-metal foundries, benefiting from unique local river loam and proximity to medieval pilgrimage temple corridors.",
    "summary_ta": "கும்பகோணம்-தஞ்சாவூர் வேளாண் படுகையில் திருமலைராஜன் ஆற்றங்கரையில் (10.9167° N, 79.4333° E) அமைந்துள்ள உலகப் புகழ்பெற்ற வெண்கல மற்றும் பித்தளை வார்ப்பு நகரியம்; தனித்துவமான ஆற்று வண்டல் மண்ணும், சோழர் காலப் பெருங்கோயில் வழித்தடங்களும் இணைந்து வளர்த்தெடுத்த வரலாற்றுப் புகழ்மிக்க உலோகக் கைவினை மையம்.",
    "sources": [
      "Archaeological Survey of India Kumbakonam Circle Heritage Atlas",
      "Geographical Indications Registry (GI-35: Nachiarkoil Kuthuvilakku)",
      "Census of India: Village Survey Monographs - Nachiarkoil"
    ],
    "content": """---
slug: place-nachiarkoil-ancient-chola-bell-metal-vengalam-haven
category: place
name_en: Ancient Nachiarkoil Bell-Metal & Brass Haven
name_ta: பண்டைய நாச்சியார்கோயில் வெண்கல மற்றும் பித்தளை வார்ப்புப் புவிசார் மையம்
era: Imperial Chola to Modern Era
thinai: marutham
tags: [nachiarkoil, haven, bell-metal, brass, kumbakonam, cauvery-delta, metallurgy, gis]
---

# Ancient Nachiarkoil Bell-Metal & Brass Haven
(பண்டைய நாச்சியார்கோயில் வெண்கல மற்றும் பித்தளை வார்ப்புப் புவிசார் மையம்)

## 1. Geographical Landscape & Spatial Coordinates
Nachiarkoil is located at latitude 10.9167° N, longitude 79.4333° E at an altitude of 28 meters above sea level, approximately 9 km southeast of Kumbakonam in the fertile agrarian *Marutham* delta of Tamil Nadu.

The township is nestled alongside the perennial waters of the Thirumalairajan River, a distributary of the Cauvery system, which provided both navigational connectivity for heavy metal ingots and constant renewal of the world's finest alluvial foundry loam.

## 2. Urban & Workshop Morphology
The historic core of Nachiarkoil is structured around dense artisan streets (*Kammalar Theru*):
- Row-house workshops feature open-air front verandas (*Thinnai*) for display, sheltered inner courtyards (*Mutram*) housing hearths and pit furnaces, and rear grinding and polishing sheds.
- Smoke stacks and bellows vents project toward central air alleys designed to dissipate heat from simultaneous furnace pours.

## 3. Spatial GIS Heritage Significance
As a registered Geographical Indication (GI) site, Nachiarkoil represents an unbroken living tradition where centuries-old metallurgical secrets remain actively practiced along its historic lanes.
"""
  },
  {
    "slug": "concept-sonorous-acoustic-damping-and-martensitic-quenched-bronze-mechanics",
    "file": "concept-sonorous-acoustic-damping-and-martensitic-quenched-bronze-mechanics.md",
    "category": "concept",
    "name_en": "Sonorous Acoustic Damping & Martensitic Quenched Bronze Mechanics",
    "name_ta": "மணியொலி அதிர்வுத் தணிப்பு மற்றும் தணித்த வெண்கலப் படிக நுட்பம்",
    "era": "Medieval Chola to Modern Era",
    "year_start": 900,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Physical metallurgy and crystal lattice dynamics of high-tin bell-metal bronze: slow-cooled 22% tin bronze solidifies into brittle delta-phase intermetallics, whereas hot forging followed by rapid water quenching from 650°C to 700°C retains a metastable acicular needle-like beta martensitic structure with minimal acoustic internal friction, conferring high tensile ductility and legendary sonorous ringing sustain.",
    "summary_ta": "22% தகரம் கொண்ட வெண்கலத்தின் படிகக் கட்டமைப்பு இயற்பியல்; மெதுவாகக் குளிர்ந்தால் உடையும் தன்மை கொண்ட டெல்டா-கட்டமாக மாறுவதைத் தடுத்து, 650°C-700°C வெப்பநிலையில் சூடாக அடித்து நீரில் விரைந்து தணிப்பதன் (quenching) மூலம் மீள்தன்மை கொண்ட மார்டென்சிடிக் பீட்டா-கட்டத்தைப் பெறுதல்; இது உலோகத்தின் உள் உராய்வைக் குறைத்து நீண்ட நேரம் மணியோசை கணீரென முழங்கச் செய்கிறது.",
    "sources": [
      "Sharada Srinivasan: High-Tin Bronze Metallurgy of South India (Current Science)",
      "Journal of Materials Processing Technology: Archaeometallurgy of Indian Cymbals and Gongs",
      "Metallography, Microstructure, and Analysis: Phase transformations in ancient copper alloys"
    ],
    "content": """---
slug: concept-sonorous-acoustic-damping-and-martensitic-quenched-bronze-mechanics
category: concept
name_en: Sonorous Acoustic Damping & Martensitic Quenched Bronze Mechanics
name_ta: மணியொலி அதிர்வுத் தணிப்பு மற்றும் தணித்த வெண்கலப் படிக நுட்பம்
era: Medieval Chola to Modern Era
thinai: marutham
tags: [acoustic, quenching, bell-metal, bronze-mechanics, martensitic, resonance, metallurgy]
---

# Sonorous Acoustic Damping & Martensitic Quenched Bronze Mechanics
(மணியொலி அதிர்வுத் தணிப்பு மற்றும் தணித்த வெண்கலப் படிக நுட்பம்)

## 1. The Paradox of High-Tin Bronze
High-tin bronze (78% Cu, 22% Sn) is notoriously temperamental. If a cast vessel is allowed to cool slowly to room temperature in air, it precipitates the brittle, glass-hard intermetallic compound $\delta$ (delta phase, $Cu_{31}Sn_{8}$). In this state, the slightest drop or mechanical blow shatters the vessel into shards like porcelain.

Ancient Tamil metalsmiths solved this metallurgical puzzle millennia ago through precise thermodynamic heat treatment.

## 2. Beta Martensitic Quenching Mechanics
1. **Hot Working (650°C–700°C)**: The cast blank is reheated into the single-phase $eta$ (beta) solid solution field where the metal exhibits exceptional plasticity. The blacksmiths forge the red-hot cake with heavy iron sledgehammers to dislocate dendrites.
2. **Rapid Hydro-Quenching (*Thaneeril Paaichuthal*)**: The cherry-red vessel is instantly plunged into a deep trough of cool water. Rapid cooling freezes the high-temperature beta phase before brittle delta precipitates can nucleate, forming a fine, needle-like martensitic microstructure ($eta'$ phase).

## 3. Acoustic Resonance & Internal Friction
In this needle-quenched state, the internal lattice friction (acoustic damping capacity $Q^{-1}$) drops to near zero. When the rim of a vessel, cymbal (*thaalam*), or temple bell (*vengala mani*) is struck, mechanical vibration travels through the crystal lattice without dissipating into heat, generating deep, harmonically rich reverberations that persist for up to 15 seconds.
"""
  },
  {
    "slug": "artifact-traditional-wooden-mandrel-turning-lathe-and-wax-burnishing-tool",
    "file": "artifact-traditional-wooden-mandrel-turning-lathe-and-wax-burnishing-tool.md",
    "category": "artifact",
    "name_en": "Traditional Wooden Mandrel Turning Lathe & Wax Burnishing Tool",
    "name_ta": "பாரம்பரிய மர சுழல் கடைசல் பட்டறை மற்றும் மெழுகு பளபளப்புக் கருவி",
    "era": "Medieval Chola to Modern Era",
    "year_start": 950,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Mechanical wood lathe apparatus (pattarai) utilized in Nachiarkoil foundries to finish rough cast bronze vessels; driven by rope-pull or treadle mechanisms, featuring a conical tamarind wood mandrel, hand-held tempered carbon steel gouges, and polishing burnishers dressed with ground brick powder, tamarind pulp, and beeswax that yield mirror-like surface reflectivity.",
    "summary_ta": "நாச்சியார்கோயில் வார்ப்புக் கூடங்களில் பயன்படுத்தப்படும் மர சுழல் கடைசல் பட்டறை; புளியமர உருளை, கயிற்றால் இழுக்கப்படும் சுழல் இயக்கம் மற்றும் கூரிய எஃகு உளிகள் கொண்டு வார்ப்புகளின் மேற்பரப்பைச் சமன்செய்து, செங்கல் தூள், புளி மற்றும் தேன்மெழுகு கொண்டு கண்ணாடி போன்ற பளபளப்பை உருவாக்கும் கைவினைச் சாதனம்.",
    "sources": [
      "Traditional Indian Metal Turning Manuals (Development Commissioner for Handicrafts)",
      "Nachiarkoil Artisans Technical Cooperative Case Studies",
      "Ethnoarchaeology of Metal Machining in South India"
    ],
    "content": """---
slug: artifact-traditional-wooden-mandrel-turning-lathe-and-wax-burnishing-tool
category: artifact
name_en: Traditional Wooden Mandrel Turning Lathe & Wax Burnishing Tool
name_ta: பாரம்பரிய மர சுழல் கடைசல் பட்டறை மற்றும் மெழுகு பளபளப்புக் கருவி
era: Medieval Chola to Modern Era
thinai: marutham
tags: [lathe, pattarai, mandrel, turning, burnishing, finish, nachiarkoil]
---

# Traditional Wooden Mandrel Turning Lathe & Wax Burnishing Tool
(பாரம்பரிய மர சுழல் கடைசல் பட்டறை மற்றும் மெழுகு பளபளப்புக் கருவி)

## 1. Machine Architecture & Lathe Mechanics
The traditional Tamil lathe (*Kadaisal Pattarai*, கடைசல் பட்டறை) is a horizontal wooden axis machine built from dense heartwood logs anchored into masonry foundation pilings.

The core mechanisms include:
- **Tamarind Wood Chuck (*Puli-Marak Kottai*)**: A conical wooden chuck turned from oily tamarind timber, custom-shaped to fit the exact interior cavity of the vessel. The rough cast bronze is cemented onto the chuck using heated pine rosin (*kungiliyam*) and ash.
- **Rope Drive (*Varam / Kayiru*)**: A leather belt or twisted coir rope wrapped around the axle, pulled back and forth by an apprentice or operated via foot treadle to achieve bidirectional rotational speeds of 300 to 500 RPM.
- **Tool Rest (*Thaangi*)**: A sturdy iron T-bar mounted parallel to the workpiece, allowing the master turner to brace heavy steel chisels against high centrifugal forces.

## 2. Scraping, Smoothing, and Burnishing Stages
1. **Skin Stripping (*Thol Neekkal*)**: Heavy diamond-point steel scrapers (*vettu uli*) shear away the rough dark oxide mold skin, exposing pure golden bronze.
2. **Radial Grooving (*Vari Ittal*)**: Fine parting chisels cut concentric circular rings along the neck and rim for grip and aesthetic decoration.
3. **Frictional Burnishing (*Mezhugu Palabala*)**: The rotating vessel is burnished with smooth river pebbles and coconut coir soaked in a slurry of finely sieved red brick powder (*chengal thool*) and mild tamarind acid (*puli*). The final stage applies beeswax, creating a water-shedding protective patina.
"""
  },
  {
    "slug": "concept-integrated-chola-bellmetal-metallurgy-and-acoustic-vessel-science",
    "file": "concept-integrated-chola-bellmetal-metallurgy-and-acoustic-vessel-science.md",
    "category": "concept",
    "name_en": "Integrated Chola Bellmetal Metallurgy & Acoustic Vessel Science",
    "name_ta": "ஒருங்கிணைந்த சோழர் கால வெண்கல உலோகவியல் மற்றும் ஒலியியல் பாண்ட அறிவியல்",
    "era": "Medieval Chola to Modern Era",
    "year_start": 900,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Holistic engineering synthesis of Chola bell-metal pyrotechnology, connecting 78:22 alloy formulation, loam piece-molding, lost-wax sculpting, thermal quench crystallization, and lathe finishing into a unified civilizational craft paradigm.",
    "summary_ta": "78:22 செம்பு-தகர கலவை உருக்கு, காவிரி வண்டல் மண் அச்சு, மெழுகு உருக்கு வடிவம், விரைவுத் தணிப்புப் படிகவியல் மற்றும் சுழல் பட்டறைக் கடைசல் ஆகியவற்றை ஒருங்கிணைக்கும் சோழர் கால வெண்கல மற்றும் பாண்ட அறிவியல் முறைமை.",
    "sources": [
      "Monographs of the Department of Archaeology, Tamil Nadu",
      "Indian Journal of History of Science: Ancient Tamil Pyrotechnology",
      "World Crafts Council Living Heritage Documentation: Nachiarkoil"
    ],
    "content": """---
slug: concept-integrated-chola-bellmetal-metallurgy-and-acoustic-vessel-science
category: concept
name_en: Integrated Chola Bellmetal Metallurgy & Acoustic Vessel Science
name_ta: ஒருங்கிணைந்த சோழர் கால வெண்கல உலோகவியல் மற்றும் ஒலியியல் பாண்ட அறிவியல்
era: Medieval Chola to Modern Era
thinai: marutham
tags: [bell-metal, synthesis, metallurgy, chola, acoustic-vessel, living-heritage]
---

# Integrated Chola Bellmetal Metallurgy & Acoustic Vessel Science
(ஒருங்கிணைந்த சோழர் கால வெண்கல உலோகவியல் மற்றும் ஒலியியல் பாண்ட அறிவியல்)

## 1. The Civilizational Craft Triangle
The Chola bell-metal craft represents a synthesis of three interdependent systems:
- **Material Alchemy**: Achieving the fragile 78:22 eutectoid ratio through experienced eye-pyrometry without analytical instruments.
- **Acoustic Engineering**: Modulating vessel geometry, wall thickness taper, and beta-phase crystal quenching to turn domestic utensils into tuned acoustic resonators.
- **Sacred Aesthetics & Ergonomics**: Sculpting lamp finials and ceremonial cauldrons that balance stability, thermal storage, and divine iconography.

## 2. Cultural Resilience
Across a millennium of dynastic shifts, foreign invasions, and industrialization, the Kammalar guilds of Nachiarkoil sustained this complex metallurgy by protecting the hereditary oral transmission of foundry secrets, ensuring Tamil domestic rituals remain illuminated by authentic hand-cast brass and bell-metal.
"""
  },
  {
    "slug": "technology-modern-curation-and-gi-tag-preservation-of-nachiarkoil-bellmetal",
    "file": "technology-modern-curation-and-gi-tag-preservation-of-nachiarkoil-bellmetal.md",
    "category": "technology",
    "name_en": "Modern Curation & GI-Tag Preservation of Nachiarkoil Bellmetal",
    "name_ta": "நாச்சியார்கோயில் வெண்கலக் கைவினையின் நவீனப் பேணலும் புவிசார் குறியீட்டுப் பாதுகாப்பும்",
    "era": "Modern Era",
    "year_start": 1950,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Modern preservation frameworks, artisanal cooperative restructuring, and Geographical Indication (GI Tag No. 35) enforcement safeguarding Nachiarkoil brass and bell-metal craft against machine-stamped adulterations, while introducing modern induction melting furnaces and ergonomic dust extraction.",
    "summary_ta": "நாச்சியார்கோயில் வெண்கல மற்றும் பித்தளைக் கைவினைப் பாரம்பரியத்தை இயந்திரப் போலிகளிடமிருந்து பாதுகாக்கும் புவிசார் குறியீடு (GI-35), கைவினைஞர் கூட்டுறவுச் சங்கங்கள், நவீன மின்தூண்டல் உலைகள் மற்றும் தொழிலாளர் நலப் பாதுகாப்பு முறைகளின் ஒருங்கிணைப்பு.",
    "sources": [
      "Government of India Geographical Indications Journal: Registration GI-35",
      "Tamil Nadu Handicrafts Development Corporation (Poompuhar) Technical Reports",
      "Development Commissioner (Handicrafts) Modernization Initiatives"
    ],
    "content": """---
slug: technology-modern-curation-and-gi-tag-preservation-of-nachiarkoil-bellmetal
category: technology
name_en: Modern Curation & GI-Tag Preservation of Nachiarkoil Bellmetal
name_ta: நாச்சியார்கோயில் வெண்கலக் கைவினையின் நவீனப் பேணலும் புவிசார் குறியீட்டுப் பாதுகாப்பும்
era: Modern Era
thinai: marutham
tags: [gi-tag, nachiarkoil, modern-curation, cooperative, bell-metal, brass, preservation]
---

# Modern Curation & GI-Tag Preservation of Nachiarkoil Bellmetal
(நாச்சியார்கோயில் வெண்கலக் கைவினையின் நவீனப் பேணலும் புவிசார் குறியீட்டுப் பாதுகாப்பும்)

## 1. Threats from Industrial Replication
In the late 20th century, the advent of cheap sheet-metal spinning and die-cast zinc alloys threatened traditional hand-cast bell metal. Mass-produced lamps lacked acoustic resonance, heavy bases, and fine detail.

## 2. The GI Tag Protection Framework
In 2012, Nachiarkoil Brass & Bell Metal lamps received Geographical Indication registration (GI-35). This legal charter mandates that only lamps cast within the geographic boundaries of Nachiarkoil using traditional Cauvery river loam and authentic wax modeling can carry the authentic mark.

## 3. Cooperative Modernization
Through the Nachiarkoil Artisans Cooperative Society, state organizations like *Poompuhar* have introduced:
- Induction melting crucibles that reduce airborne smoke exposure for workers while preserving traditional hand pouring.
- High-efficiency cyclone dust collectors on turning lathes to safeguard artisan respiratory health.
- Direct-to-consumer digital channels enabling artisans to export ceremonial lamps and acoustic urulis globally.
"""
  }
]

NODES = [
  {
    "slug": "lore-chola-bellmetal-vengalam-casting-metallurgy",
    "node_type": "tradition",
    "name_en": "Chola Bell-Metal (Vengalam) Casting & Metallurgy Tradition",
    "name_ta": "சோழர் கால வெண்கல வார்ப்பு மற்றும் உலோகவியல் மரபு",
    "era": "Imperial Chola Era",
    "year_start": 900,
    "year_end": 1279,
    "thinai": "marutham",
    "summary_en": "The renowned metallurgic and casting tradition of the Chola empire centered at Nachiarkoil, producing sonorous high-tin bronze vessels (uruli, kinnam) and ceremonial brass lamps (Kamakshi vilakku) through 78:22 alloy crucible smelting, river loam piece-molding, and acoustic quenching.",
    "summary_ta": "78:22 விகித தகர-செம்பு உருக்கு, காவிரி ஆற்று வண்டல் அச்சு மற்றும் ஒலியதிர்வுத் தணிப்பு மூலம் மணியோசை எழுப்பும் வெண்கலப் பாத்திரங்கள் மற்றும் பித்தளைக் காமாட்சி விளக்குகளை உருவாக்கிய சோழர் கால நாச்சியார்கோயில் உலோகவியல் மரபு.",
    "metadata": {
      "haven": "place-nachiarkoil-ancient-chola-bell-metal-vengalam-haven",
      "primary_material": "High-tin bronze (78:22 Cu-Sn), brass, Cauvery alluvial loam",
      "guild_hub": "institution-ancient-chola-nachiarkoil-vengala-kammalar-metallurgical-guild"
    }
  }
]

EDGES = [
  {
    "source_slug": "lore-chola-bellmetal-vengalam-casting-metallurgy",
    "target_slug": "technology-high-tin-bell-metal-alloy-smelting-and-crucible-pyrometry",
    "relation_type": "employs_technology",
    "properties": {"phase": "smelting_and_alloying"}
  },
  {
    "source_slug": "lore-chola-bellmetal-vengalam-casting-metallurgy",
    "target_slug": "artifact-ancient-nachiarkoil-ornamental-lost-wax-brass-kamakshi-vilakku",
    "relation_type": "produces_artifact",
    "properties": {"role": "ceremonial_lamp_casting"}
  },
  {
    "source_slug": "lore-chola-bellmetal-vengalam-casting-metallurgy",
    "target_slug": "technology-riverine-alluvial-loam-mold-compaction-and-venting-technology",
    "relation_type": "employs_technology",
    "properties": {"substrate": "cauvery_alluvial_silt"}
  },
  {
    "source_slug": "lore-chola-bellmetal-vengalam-casting-metallurgy",
    "target_slug": "artifact-resonant-acoustic-ceremonial-uruli-and-kinnam-culinary-vessel",
    "relation_type": "produces_artifact",
    "properties": {"type": "resonant_culinary_vessel"}
  },
  {
    "source_slug": "lore-chola-bellmetal-vengalam-casting-metallurgy",
    "target_slug": "institution-ancient-chola-nachiarkoil-vengala-kammalar-metallurgical-guild",
    "relation_type": "governed_by_guild",
    "properties": {"headquarters": "nachiarkoil"}
  },
  {
    "source_slug": "lore-chola-bellmetal-vengalam-casting-metallurgy",
    "target_slug": "place-nachiarkoil-ancient-chola-bell-metal-vengalam-haven",
    "relation_type": "spatial_haven",
    "properties": {"terrain": "marutham_cauvery_delta"}
  },
  {
    "source_slug": "lore-chola-bellmetal-vengalam-casting-metallurgy",
    "target_slug": "concept-sonorous-acoustic-damping-and-martensitic-quenched-bronze-mechanics",
    "relation_type": "embodies_concept",
    "properties": {"science": "martensitic_acoustic_resonance"}
  },
  {
    "source_slug": "lore-chola-bellmetal-vengalam-casting-metallurgy",
    "target_slug": "artifact-traditional-wooden-mandrel-turning-lathe-and-wax-burnishing-tool",
    "relation_type": "utilizes_implement",
    "properties": {"role": "lathe_turning_and_polishing"}
  },
  {
    "source_slug": "lore-chola-bellmetal-vengalam-casting-metallurgy",
    "target_slug": "concept-integrated-chola-bellmetal-metallurgy-and-acoustic-vessel-science",
    "relation_type": "synthesizes_paradigm",
    "properties": {"domain": "holistic_bellmetal_pyrotechnology"}
  },
  {
    "source_slug": "lore-chola-bellmetal-vengalam-casting-metallurgy",
    "target_slug": "technology-modern-curation-and-gi-tag-preservation-of-nachiarkoil-bellmetal",
    "relation_type": "modernized_by",
    "properties": {"domain": "gi_tag_and_cooperative_foundry"}
  }
]

def get_embedding(text):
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

    for n in NODES:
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
            n["slug"], n["node_type"], n["name_en"], n["name_ta"], n["era"],
            n["year_start"], n["year_end"], n["thinai"], n["summary_en"],
            n["summary_ta"], ["Moolam Chronicles Oral Tradition"], "tradition",
            json.dumps(n.get("metadata", {}))
        ))
        print(f"Upserted tradition node: {n['slug']}")

    for d in DOSSIERS:
        props = {
            "source_file": f"{CATEGORY_DIRS[d['category']]}/{d['file']}",
            "civilization": "Ancient Tamil",
            "batch": "batch_64",
            "corpus": "bell_metal_vessel_casting"
        }
        if d["category"] == "place":
            props["coordinates"] = [10.9167, 79.4333]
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
    for e in EDGES:
        src_slug = e["source_slug"]
        tgt_slug = e["target_slug"]
        rel_type = e["relation_type"].upper()
        cur.execute("""
            SELECT 1 FROM lore_edges
            WHERE source_slug = %s AND relation_type = %s AND target_slug = %s
        """, (src_slug, rel_type, tgt_slug))
        if cur.fetchone() is None:
            cur.execute("""
                INSERT INTO lore_edges (source_slug, relation_type, target_slug, layer, era, description, evidence_source)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (src_slug, rel_type, tgt_slug, "material_culture", "Sangam Era to Modern Era", json.dumps(e.get("properties", {})), "Moolam Chronicles"))
            print(f"Inserted edge: {src_slug} -> {tgt_slug} ({rel_type})")
        else:
            print(f"Edge exists: {src_slug} -> {tgt_slug} ({rel_type})")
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
    print("=== Harvester Complete for bell_metal_vessel_casting! ===")

if __name__ == "__main__":
    main()
