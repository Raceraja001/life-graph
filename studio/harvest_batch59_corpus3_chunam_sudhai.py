#!/usr/bin/env python3
"""
Harvester: Batch 59 - Ancient Tamil Chunam Seashell Calcination, Slaked-Lime Chemistry & Sudhai Stucco Iconography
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

CATEGORY_DIRS = {
    "technology": "technologies",
    "artifact": "artifacts",
    "concept": "concepts",
    "institution": "institutions",
    "place": "places",
    "text": "texts",
}

def category_dir(category: str) -> str:
    return CATEGORY_DIRS.get(category, category + "s")

DOSSIERS = [
  {
    "slug": "technology-traditional-chunam-seashell-calcination-and-slaked-lime-putty-technology",
    "file": "technology-traditional-chunam-seashell-calcination-and-slaked-lime-putty-technology.md",
    "category": "technology",
    "name_en": "Traditional Chunam Seashell Calcination & Slaked-Lime Putty Technology",
    "name_ta": "மரபுச் சுண்ணாம்பு: கடற்சிப்பி நீற்றல் மற்றும் நீர்த்த சுண்ணாம்புக் களி தொழில்நுட்பம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "neithal",
    "summary_en": "Chunam lime-burning sequence: washed oyster (Crassostrea) and blood-cockle (Anadara granosa) shells are stacked in alternating layers with charcoal and coconut husk and held near 900 °C for 18 to 30 hours, decomposing CaCO3 to CaO with release of CO2 (endothermic, about +178 kJ/mol, about 44 percent mass loss); the soft-burnt quicklime is slaked with excess water in brick-lined pits (exothermic, about -65 kJ/mol) to a Ca(OH)2 putty that is sieved and aged under a water blanket for three to six months, during which portlandite platelets break down from roughly 10 micrometres to submicron size, raising plasticity and water retention.",
    "summary_ta": "சுண்ணாம்பு நீற்றல் முறை: கழுவிய சிப்பி மற்றும் கிளிஞ்சல் ஓடுகளைக் கரி, தேங்காய் மட்டையுடன் அடுக்கடுக்காக அடுக்கி சுமார் 900 °C வெப்பத்தில் 18 முதல் 30 மணி நேரம் சுட்டு, கால்சியம் கார்பனேட்டை நீற்றுச் சுண்ணாம்பாக (CaO) மாற்றுதல்; செங்கல் குழிகளில் மிகுதியான நீருடன் நீர்த்து Ca(OH)2 களியாக்கி, நீர்ப் போர்வையின் கீழ் மூன்று முதல் ஆறு மாதங்கள் பதப்படுத்துதல்.",
    "sources": [
      "J. Elliott, Lime-burning in the Madras Presidency (Madras Public Works Department notes, 19th century)",
      "C. Rodriguez-Navarro et al., Microstructure and Rheology of Lime Putty, Langmuir 2005",
      "R. Boynton, Chemistry and Technology of Lime and Limestone (1980)"
    ],
    "content": "---\nslug: technology-traditional-chunam-seashell-calcination-and-slaked-lime-putty-technology\ncategory: technology\nname_en: Traditional Chunam Seashell Calcination & Slaked-Lime Putty Technology\nname_ta: மரபுச் சுண்ணாம்பு: கடற்சிப்பி நீற்றல் மற்றும் நீர்த்த சுண்ணாம்புக் களி தொழில்நுட்பம்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: neithal\nsummary_en: Chunam lime-burning sequence: washed oyster (Crassostrea) and blood-cockle (Anadara granosa) shells are stacked in alternating layers with charcoal and coconut husk and held near 900 °C for 18 to 30 hours, decomposing CaCO3 to CaO with release of CO2 (endothermic, about +178 kJ/mol, about 44 percent mass loss); the soft-burnt quicklime is slaked with excess water in brick-lined pits (exothermic, about -65 kJ/mol) to a Ca(OH)2 putty that is sieved and aged under a water blanket for three to six months, during which portlandite platelets break down from roughly 10 micrometres to submicron size, raising plasticity and water retention.\nsummary_ta: சுண்ணாம்பு நீற்றல் முறை: கழுவிய சிப்பி மற்றும் கிளிஞ்சல் ஓடுகளைக் கரி, தேங்காய் மட்டையுடன் அடுக்கடுக்காக அடுக்கி சுமார் 900 °C வெப்பத்தில் 18 முதல் 30 மணி நேரம் சுட்டு, கால்சியம் கார்பனேட்டை நீற்றுச் சுண்ணாம்பாக (CaO) மாற்றுதல்; செங்கல் குழிகளில் மிகுதியான நீருடன் நீர்த்து Ca(OH)2 களியாக்கி, நீர்ப் போர்வையின் கீழ் மூன்று முதல் ஆறு மாதங்கள் பதப்படுத்துதல்.\nsources:\n  - J. Elliott, Lime-burning in the Madras Presidency (Madras Public Works Department notes, 19th century)\n  - C. Rodriguez-Navarro et al., Microstructure and Rheology of Lime Putty, Langmuir 2005\n  - R. Boynton, Chemistry and Technology of Lime and Limestone (1980)\n---\n\n# Traditional Chunam Seashell Calcination & Slaked-Lime Putty Technology\n\n*Chunam* (Tamil *chunnāmbu* / சுண்ணாம்பு) is the Anglo-Indian name for the high-calcium white lime of the Coromandel and Malabar coasts. Because the Tamil coastal plain has little pure limestone, most building lime came from **marine and lagoon shells**: edible oyster (*Crassostrea* spp.), blood cockle (*Anadara granosa*), backwater clam (*Meretrix meretrix*) and subfossil shell beds dredged from lagoons. Shell is about 95 to 98 percent calcium carbonate with a little organic conchiolin, so it burns to an exceptionally pure, fat (high-calcium, non-hydraulic) lime.\n\n### 1. Shell Preparation\n- Shells are heaped and rain-washed or washed in fresh water for several weeks to leach sea salt. Residual chloride would later cause efflorescence and salt-crystallisation decay in plaster.\n- Mud, sand and periostracum are removed by trampling and sieving. Broken shell is preferred to whole valves because it packs densely and calcines evenly.\n\n### 2. Kiln Charging and Burning\n- The kiln (see the artifact dossier on circular shell kilns) is charged with **alternating layers** of shell (15 to 20 cm) and fuel (charcoal, coconut husk, palmyra stalks or cow-dung cakes), with a fuel-to-shell ratio near 1:3 by volume.\n- The thermochemistry is: **CaCO3 -> CaO + CO2**, endothermic by about +178 kJ/mol. At 1 atm the equilibrium CO2 pressure reaches 1 atmosphere at about 898 °C, which is why burners aim at a **dull-red to cherry-red heat near 900 °C**.\n- A burn lasts **18 to 30 hours**, followed by a day of cooling. Complete calcination is recognised by a mass loss of about 44 percent and by the burnt shell becoming light, chalky and porous while keeping its original shape.\n- **Soft-burning** (just above 900 °C) gives a highly porous, reactive CaO with specific surface areas above 10 m2/g. **Hard-burning** (1100 °C and above) sinters the crystallites, producing \"dead-burnt\" lime that slakes slowly and can pop out of plaster months later.\n\n### 3. Slaking (Neerththal)\n- Quicklime is tipped into **brick-lined slaking pits** and flooded with two to three times its weight in water: **CaO + H2O -> Ca(OH)2**, exothermic by about -65 kJ/mol. The pit boils and hisses; workers rake it continuously so no lumps stay dry and overheat.\n- Excess-water slaking (rather than dry hydration to powder) gives a creamy **lime putty**, a colloidal suspension of portlandite (Ca(OH)2) platelets.\n- The milk of lime is run through a cane or cloth sieve into a settling pit to remove unburnt cores and grit.\n\n### 4. Putty Ageing\n- The putty is kept under a **water blanket** for **three to six months** (temple specifications sometimes demand a year).\n- During ageing, the hexagonal portlandite plates, initially about 10 micrometres across, undergo secondary nucleation and break down to submicron crystals. This increases specific surface area, plasticity, workability and water retention, and decreases shrinkage cracking.\n- Aged putty is \"fat\": it holds sand in suspension, spreads like butter and can be modelled for stucco relief.\n\n### 5. Quality Tests Used by Masons\n- A pinch rubbed between the fingers should feel greasy, not gritty.\n- A ball of putty pressed onto a wall should neither slump nor crack on drying.\n- Unslaked particles are detected by spreading putty thinly and looking for blisters after a day.\n"
  },
  {
    "slug": "technology-sudhai-stucco-sculpture-jaggery-kadukkai-fermentation-and-lime-plastering-technology",
    "file": "technology-sudhai-stucco-sculpture-jaggery-kadukkai-fermentation-and-lime-plastering-technology.md",
    "category": "technology",
    "name_en": "Sudhai Stucco Sculpture, Jaggery-Kadukkai Fermentation & Lime Plastering Technology",
    "name_ta": "சுதைச் சிற்பம், வெல்லம்-கடுக்காய் நொதித்தல் மற்றும் சுண்ணாம்புப் பூச்சுத் தொழில்நுட்பம்",
    "era": "Pallava Era to Modern Era",
    "year_start": 600,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Sudhai stucco workflow: a decoction of crushed kadukkai (Terminalia chebula) fruit and dissolved vellam jaggery is fermented in earthen jars for 7 to 21 days and used as gauging water; lime putty is ground with river sand and the liquor in an edge-runner mill, and figures are modelled in three coats over a core of brick, laterite or iron-rod armature bound with coir rope: a coarse 1:3 lime-sand karadu coat keyed with chopped jute and hay, a 1:2 middle coat that sets the anatomy, and a 3 to 5 mm finishing skin of shell-lime, marble dust and egg albumin burnished with stone before mineral pigments.",
    "summary_ta": "சுதை வேலை முறை: நசுக்கிய கடுக்காய், கரைத்த வெல்லம் ஆகியவற்றை மண்பானைகளில் 7 முதல் 21 நாட்கள் நொதிக்கவைத்துக் கலவை நீராகப் பயன்படுத்துதல்; செங்கல், சாம்பல் கல் அல்லது இரும்புக் கம்பி எலும்புக்கூட்டின் மேல் தேங்காய்நார்க் கயிறு சுற்றி, முரட்டுப் பூச்சு, நடுப்பூச்சு, சிப்பிச் சுண்ணாம்பு-முட்டை வெண்கரு மெல்லிய இறுதிப் பூச்சு என மூன்று அடுக்குகளில் உருவம் வடித்தல்.",
    "sources": [
      "Mayamata, chapter on sudha (stucco) images",
      "Indian National Trust for Art and Cultural Heritage (INTACH), Traditional lime plaster documentation, Tamil Nadu",
      "Sthapati practice records, Government College of Architecture and Sculpture, Mamallapuram"
    ],
    "content": "---\nslug: technology-sudhai-stucco-sculpture-jaggery-kadukkai-fermentation-and-lime-plastering-technology\ncategory: technology\nname_en: Sudhai Stucco Sculpture, Jaggery-Kadukkai Fermentation & Lime Plastering Technology\nname_ta: சுதைச் சிற்பம், வெல்லம்-கடுக்காய் நொதித்தல் மற்றும் சுண்ணாம்புப் பூச்சுத் தொழில்நுட்பம்\nera: Pallava Era to Modern Era\nyear_start: 600\nyear_end: 2026\nthinai: marutham\nsummary_en: Sudhai stucco workflow: a decoction of crushed kadukkai (Terminalia chebula) fruit and dissolved vellam jaggery is fermented in earthen jars for 7 to 21 days and used as gauging water; lime putty is ground with river sand and the liquor in an edge-runner mill, and figures are modelled in three coats over a core of brick, laterite or iron-rod armature bound with coir rope: a coarse 1:3 lime-sand karadu coat keyed with chopped jute and hay, a 1:2 middle coat that sets the anatomy, and a 3 to 5 mm finishing skin of shell-lime, marble dust and egg albumin burnished with stone before mineral pigments.\nsummary_ta: சுதை வேலை முறை: நசுக்கிய கடுக்காய், கரைத்த வெல்லம் ஆகியவற்றை மண்பானைகளில் 7 முதல் 21 நாட்கள் நொதிக்கவைத்துக் கலவை நீராகப் பயன்படுத்துதல்; செங்கல், சாம்பல் கல் அல்லது இரும்புக் கம்பி எலும்புக்கூட்டின் மேல் தேங்காய்நார்க் கயிறு சுற்றி, முரட்டுப் பூச்சு, நடுப்பூச்சு, சிப்பிச் சுண்ணாம்பு-முட்டை வெண்கரு மெல்லிய இறுதிப் பூச்சு என மூன்று அடுக்குகளில் உருவம் வடித்தல்.\nsources:\n  - Mayamata, chapter on sudha (stucco) images\n  - Indian National Trust for Art and Cultural Heritage (INTACH), Traditional lime plaster documentation, Tamil Nadu\n  - Sthapati practice records, Government College of Architecture and Sculpture, Mamallapuram\n---\n\n# Sudhai Stucco Sculpture, Jaggery-Kadukkai Fermentation & Lime Plastering Technology\n\n*Sudhai* (சுதை, from Sanskrit *sudhā*, \"nectar, white plaster\") is the Tamil tradition of modelling sculpture and architectural ornament in lime. Every brick superstructure of a Tamil temple, from the Pallava brick vimanas to the towering Nayak-period gopurams, depends on it.\n\n### 1. The Fermented Additive Liquor\n- **Kadukkai** (கடுக்காய், *Terminalia chebula*, black myrobalan) fruits are crushed and soaked; they release hydrolysable tannins (chebulagic acid, chebulinic acid, gallic acid).\n- **Vellam** (வெல்லம், cane or palm jaggery) is dissolved at roughly 1 to 2 kg per 100 litres of water.\n- The mixture ferments in earthen jars for **7 to 21 days**. Yeasts and bacteria partly convert sugars to organic acids and produce a dark, slightly foamy liquor that masons judge by smell and stickiness.\n- Regional recipes add *nellikkai* (Indian gooseberry), *vilvam* (bael) fruit pulp, aloe juice, *kadalai* (gram) flour or fenugreek mucilage.\n\n### 2. Mortar Preparation\n- Aged lime putty and washed river sand are fed into a granite edge-runner mill and ground with the fermented liquor for several hours. Grinding breaks lumps, coats every sand grain with lime and works the organics into the paste.\n- Typical proportions: 1 lime : 3 sand for core work; 1 : 2 for shaping; 1 : 1 or neat lime with shell powder for finishing.\n\n### 3. Core and Armature\n- Large figures (dvarapalas, Nandis, gopuram deities) are built over a **brick core** set out roughly in the pose. Projecting limbs, weapons and crowns use **iron-rod or wooden armatures** wrapped with coir rope to give a key.\n- Small figures and cornice ornaments are modelled directly onto the brick or laterite course.\n\n### 4. Three-Coat Modelling\n- **Karadu (rough) coat:** 1:3 lime-sand with chopped jute, hay or coconut fibre; applied in layers of 2 to 3 cm, each allowed to stiffen before the next.\n- **Middle coat:** 1:2 mortar that sets the anatomy, drapery folds and ornaments, cut back with iron spatulas.\n- **Finishing skin:** 3 to 5 mm of fine shell lime, marble or shell dust and **egg albumin**, polished with smooth river stones or agate (palingu) burnishers while still \"green\" to give a dense, glossy, water-shedding surface.\n\n### 5. Curing and Painting\n- Work is shaded with wet gunny or palm-leaf mats and sprayed for two to three weeks so carbonation proceeds slowly without shrinkage cracks.\n- Painting uses mineral pigments (red and yellow ochre, terre verte, lamp black, lime white) applied either onto the damp skin (true fresco) or onto dry plaster with a binder of glue or gum (secco).\n\n### 6. Maintenance Cycles\n- Stucco is renewed at each **kumbhabhishekam** (consecration renewal, ideally every twelve years), when broken figures are rebuilt and the whole tower is re-limewashed.\n"
  },
  {
    "slug": "concept-carbonation-reaction-kinetics-and-crystal-growth-in-ancient-tamil-lime-mortar",
    "file": "concept-carbonation-reaction-kinetics-and-crystal-growth-in-ancient-tamil-lime-mortar.md",
    "category": "concept",
    "name_en": "Carbonation Reaction Kinetics & Crystal Growth in Ancient Tamil Lime Mortar",
    "name_ta": "பண்டைய தமிழ்ச் சுண்ணாம்புச் சாந்தில் கார்பனேற்ற வினைவேகம் மற்றும் படிக வளர்ச்சி",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Physical chemistry of lime-mortar hardening: atmospheric CO2 diffuses through the pore network, dissolves in pore water as carbonic acid and reacts with dissolved Ca2+ from portlandite to precipitate CaCO3; the carbonation front advances diffusion-limited, with depth proportional to the square root of time (x = k times root t), fastest at 50 to 70 percent relative humidity and stalling when pores are either saturated or dry; precipitation passes through amorphous calcium carbonate and metastable vaterite to calcite by the Ostwald step rule, and the molar volume increase of about 11.8 percent densifies the pores, so a thick wall may still hold uncarbonated lime at its core after centuries.",
    "summary_ta": "சுண்ணாம்புச் சாந்து கடினமாகும் இயற்பியல் வேதியியல்: காற்றிலுள்ள கரியமில வாயு நுண்துளைகள் வழியே பரவி, துளை நீரில் கரைந்து, கால்சியம் அயனிகளுடன் வினைபுரிந்து கால்சியம் கார்பனேட்டாகப் படிதல்; கார்பனேற்ற முனை நேரத்தின் வர்க்கமூலத்துக்கு விகிதமாக முன்னேறுதல்; 50 முதல் 70 சதவீத ஈரப்பதத்தில் வேகம் மிகுதி; உருவமற்ற கால்சியம் கார்பனேட், வாடரைட் வழியாகக் கால்சைட் உருவாதல்.",
    "sources": [
      "K. Van Balen and D. Van Gemert, Modelling lime mortar carbonation, Materials and Structures 1994",
      "M. Lanas and J. I. Alvarez, Masonry repair lime-based mortars, Cement and Concrete Research 2003",
      "IIT Madras structural conservation studies on historic lime mortars of Tamil Nadu temples"
    ],
    "content": "---\nslug: concept-carbonation-reaction-kinetics-and-crystal-growth-in-ancient-tamil-lime-mortar\ncategory: concept\nname_en: Carbonation Reaction Kinetics & Crystal Growth in Ancient Tamil Lime Mortar\nname_ta: பண்டைய தமிழ்ச் சுண்ணாம்புச் சாந்தில் கார்பனேற்ற வினைவேகம் மற்றும் படிக வளர்ச்சி\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: marutham\nsummary_en: Physical chemistry of lime-mortar hardening: atmospheric CO2 diffuses through the pore network, dissolves in pore water as carbonic acid and reacts with dissolved Ca2+ from portlandite to precipitate CaCO3; the carbonation front advances diffusion-limited, with depth proportional to the square root of time (x = k times root t), fastest at 50 to 70 percent relative humidity and stalling when pores are either saturated or dry; precipitation passes through amorphous calcium carbonate and metastable vaterite to calcite by the Ostwald step rule, and the molar volume increase of about 11.8 percent densifies the pores, so a thick wall may still hold uncarbonated lime at its core after centuries.\nsummary_ta: சுண்ணாம்புச் சாந்து கடினமாகும் இயற்பியல் வேதியியல்: காற்றிலுள்ள கரியமில வாயு நுண்துளைகள் வழியே பரவி, துளை நீரில் கரைந்து, கால்சியம் அயனிகளுடன் வினைபுரிந்து கால்சியம் கார்பனேட்டாகப் படிதல்; கார்பனேற்ற முனை நேரத்தின் வர்க்கமூலத்துக்கு விகிதமாக முன்னேறுதல்; 50 முதல் 70 சதவீத ஈரப்பதத்தில் வேகம் மிகுதி; உருவமற்ற கால்சியம் கார்பனேட், வாடரைட் வழியாகக் கால்சைட் உருவாதல்.\nsources:\n  - K. Van Balen and D. Van Gemert, Modelling lime mortar carbonation, Materials and Structures 1994\n  - M. Lanas and J. I. Alvarez, Masonry repair lime-based mortars, Cement and Concrete Research 2003\n  - IIT Madras structural conservation studies on historic lime mortars of Tamil Nadu temples\n---\n\n# Carbonation Reaction Kinetics & Crystal Growth in Ancient Tamil Lime Mortar\n\nA fat (non-hydraulic) lime such as shell chunam does not set by hydration like Portland cement. It hardens almost entirely by **carbonation**: the slow re-conversion of calcium hydroxide back into calcium carbonate, closing the **lime cycle** that began in the kiln.\n\n### 1. The Reaction Sequence\n- **Gas transport:** CO2 (about 0.04 percent of air) diffuses into the mortar through connected pores.\n- **Dissolution:** CO2 dissolves in the pore-water film: CO2 + H2O -> H2CO3 -> H+ + HCO3- -> 2H+ + CO3(2-).\n- **Portlandite dissolution:** Ca(OH)2 -> Ca2+ + 2OH-, buffering pore water at pH about 12.4.\n- **Precipitation:** Ca2+ + CO3(2-) -> CaCO3. Net: **Ca(OH)2 + CO2 -> CaCO3 + H2O**, exothermic by about -113 kJ/mol.\n- Water is released, so carbonating walls \"sweat\" and must not be sealed.\n\n### 2. Diffusion-Limited Kinetics\n- Because CO2 must pass through an already carbonated outer layer, the front advances as **x = k times the square root of t** (Fickian behaviour).\n- Typical lime mortars carbonate a few millimetres in the first weeks but only a few centimetres in years; the coefficient k depends on porosity, binder-to-aggregate ratio and moisture.\n- **Humidity window:** the rate peaks at about **50 to 70 percent relative humidity**. If pores are saturated (monsoon), gas diffusion through water is about 10,000 times slower; if pores are dry (summer), there is no water film for the ionic reaction. This is why Tamil masons spray-cure under shade rather than flooding or sun-drying.\n- Thick temple walls and vimana cores are known from drilled samples to retain **uncarbonated portlandite** deep inside even after many centuries.\n\n### 3. Crystal Pathway and Habit\n- Precipitation passes through **amorphous calcium carbonate (ACC)**, then metastable **vaterite** and sometimes aragonite, and finally stable **calcite**, following Ostwald's step rule.\n- In pure lime, calcite forms rhombohedral crystals a few micrometres in size. Organic additives (see the additive chemistry dossier) shift the habit towards smaller, more interlocked crystals.\n- The molar volume rises from 33.1 cm3/mol (portlandite) to 36.9 cm3/mol (calcite), an increase of about **11.8 percent**, which fills pores, raises density and increases strength.\n\n### 4. Indicators Used in Conservation\n- **Phenolphthalein test:** sprayed on a fresh break, uncarbonated lime turns pink (pH above 9) while carbonated zones stay colourless.\n- **Thermogravimetry:** mass loss at about 450 °C (portlandite) versus 750 to 800 °C (calcite) quantifies the degree of carbonation.\n- **XRD and SEM:** identify calcite, residual portlandite and vaterite and reveal crystal morphology.\n\n### 5. Self-Healing\n- Lime mortars \"heal\" fine cracks: rainwater dissolves Ca(OH)2 or CaCO3 and redeposits calcite in cracks, a property that helps explain the survival of centuries-old Tamil stucco.\n"
  },
  {
    "slug": "concept-organic-viscosity-modifiers-kadukkai-jaggery-and-egg-albumin-additive-chemistry",
    "file": "concept-organic-viscosity-modifiers-kadukkai-jaggery-and-egg-albumin-additive-chemistry.md",
    "category": "concept",
    "name_en": "Organic Viscosity Modifiers: Kadukkai, Jaggery & Egg Albumin Additive Chemistry",
    "name_ta": "கரிமப் பாகுநிலை மாற்றிகள்: கடுக்காய், வெல்லம் மற்றும் முட்டை வெண்கருச் சேர்க்கை வேதியியல்",
    "era": "Pallava Era to Modern Era",
    "year_start": 600,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Colloid and crystal chemistry of organic lime additives: sucrose in jaggery reacts with Ca(OH)2 to form soluble calcium saccharate (calcium sucrate) complexes that raise dissolved calcium and slow, then template, carbonation; galloyl and catechol groups of Terminalia chebula ellagitannins (chebulagic and chebulinic acid) chelate Ca2+ and adsorb on growing calcite faces, inhibiting growth and yielding nanometre to submicron interlocked calcite; egg albumin (ovalbumin) and plant mucilages act as protein and polysaccharide dispersants and air-entraining agents that lower Bingham yield stress, increase water retention, reduce shrinkage cracking and add water repellency.",
    "summary_ta": "சுண்ணாம்புக் கரிமச் சேர்க்கைகளின் கூழ்ம மற்றும் படிக வேதியியல்: வெல்லத்தின் சுக்ரோஸ் கால்சியம் ஹைட்ராக்சைடுடன் கரையும் கால்சியம் சாக்கரேட் கூட்டுப்பொருளை உருவாக்குதல்; கடுக்காய் டானின்களின் கேலாயில் குழுக்கள் கால்சியத்தைப் பிணைத்து கால்சைட் படிக வளர்ச்சியைக் கட்டுப்படுத்தி நுண்படிகங்களை உருவாக்குதல்; முட்டை வெண்கரு புரதம் பாகுநிலையைக் குறைத்து நீர் தக்கவைப்பை உயர்த்துதல்.",
    "sources": [
      "S. Thirumalini et al., Influence of organic additives on lime mortar, Construction and Building Materials (VIT Vellore studies)",
      "F. Yang et al., Sticky rice-lime mortar: amylopectin and calcite nanocrystals, Accounts of Chemical Research 2016",
      "P. Sickels, Organic additives in mortars, Edinburgh Architecture Research 1981"
    ],
    "content": "---\nslug: concept-organic-viscosity-modifiers-kadukkai-jaggery-and-egg-albumin-additive-chemistry\ncategory: concept\nname_en: Organic Viscosity Modifiers: Kadukkai, Jaggery & Egg Albumin Additive Chemistry\nname_ta: கரிமப் பாகுநிலை மாற்றிகள்: கடுக்காய், வெல்லம் மற்றும் முட்டை வெண்கருச் சேர்க்கை வேதியியல்\nera: Pallava Era to Modern Era\nyear_start: 600\nyear_end: 2026\nthinai: marutham\nsummary_en: Colloid and crystal chemistry of organic lime additives: sucrose in jaggery reacts with Ca(OH)2 to form soluble calcium saccharate (calcium sucrate) complexes that raise dissolved calcium and slow, then template, carbonation; galloyl and catechol groups of Terminalia chebula ellagitannins (chebulagic and chebulinic acid) chelate Ca2+ and adsorb on growing calcite faces, inhibiting growth and yielding nanometre to submicron interlocked calcite; egg albumin (ovalbumin) and plant mucilages act as protein and polysaccharide dispersants and air-entraining agents that lower Bingham yield stress, increase water retention, reduce shrinkage cracking and add water repellency.\nsummary_ta: சுண்ணாம்புக் கரிமச் சேர்க்கைகளின் கூழ்ம மற்றும் படிக வேதியியல்: வெல்லத்தின் சுக்ரோஸ் கால்சியம் ஹைட்ராக்சைடுடன் கரையும் கால்சியம் சாக்கரேட் கூட்டுப்பொருளை உருவாக்குதல்; கடுக்காய் டானின்களின் கேலாயில் குழுக்கள் கால்சியத்தைப் பிணைத்து கால்சைட் படிக வளர்ச்சியைக் கட்டுப்படுத்தி நுண்படிகங்களை உருவாக்குதல்; முட்டை வெண்கரு புரதம் பாகுநிலையைக் குறைத்து நீர் தக்கவைப்பை உயர்த்துதல்.\nsources:\n  - S. Thirumalini et al., Influence of organic additives on lime mortar, Construction and Building Materials (VIT Vellore studies)\n  - F. Yang et al., Sticky rice-lime mortar: amylopectin and calcite nanocrystals, Accounts of Chemical Research 2016\n  - P. Sickels, Organic additives in mortars, Edinburgh Architecture Research 1981\n---\n\n# Organic Viscosity Modifiers: Kadukkai, Jaggery & Egg Albumin Additive Chemistry\n\nTamil masons never used \"pure\" lime for fine work. The fermented liquors and pastes added to sudhai and chunam plaster are true **chemical admixtures**, analogous to modern plasticisers, retarders and air-entraining agents. Laboratory studies of Tamil temple mortars (notably at VIT Vellore and IIT Madras) have confirmed their effects.\n\n### 1. Jaggery: Calcium Saccharate Complexation\n- Sucrose (C12H22O11) is a weak acid that reacts with calcium hydroxide to form **calcium saccharate** (mono-, di- and tri-calcium sucrates), which are much more soluble than Ca(OH)2.\n- Effects: (a) raises dissolved Ca2+ and pH buffering in the pore fluid; (b) acts as a **set retarder**, extending working time for modelling; (c) when the complex later decomposes under CO2, it releases calcium at many nucleation sites, encouraging fine, well-distributed calcite.\n- Jaggery's reducing sugars, minerals and polysaccharide residues also raise paste viscosity and stickiness (tack), helping coats bond to each other.\n- Overdosing (above roughly 2 to 3 percent by mass of lime) can prevent proper hardening, which is why recipes are carefully proportioned.\n\n### 2. Kadukkai: Tannin Chelation and Crystal Habit Modification\n- *Terminalia chebula* fruit contains 20 to 40 percent hydrolysable tannins: **chebulagic acid, chebulinic acid, corilagin, gallic and ellagic acid**.\n- Their galloyl and catechol (ortho-dihydroxy) groups **chelate Ca2+**, forming calcium-tannate complexes.\n- Tannins adsorb onto the fastest-growing calcite faces, acting as **growth inhibitors**. Instead of a few large rhombohedra, carbonation yields many **nanometre to submicron calcite crystals** in a dense, interlocked fabric, similar to the amylopectin effect measured in Chinese sticky-rice lime.\n- Tannin-protein and tannin-polysaccharide cross-links create an organic-inorganic composite with higher flexural strength and lower water absorption.\n- Tannins are also antimicrobial and help resist biodeterioration.\n\n### 3. Egg Albumin and Mucilages: Dispersants and Air Entrainers\n- **Egg white** (mostly ovalbumin) adsorbs on portlandite particles, increasing electrostatic and steric repulsion. Rheologically this lowers the **Bingham yield stress** and plastic viscosity, so the finishing paste flows smoothly under the trowel.\n- Whipped albumin entrains **fine air bubbles** that improve workability and frost/salt resistance and reduce shrinkage.\n- Proteins denature and cross-link during drying, giving a slightly water-repellent, glossy skin that burnishes well.\n- Plant mucilages (fenugreek, *vendai* okra, aloe, *kadukkai* pulp itself) are polysaccharide hydrocolloids that **retain water**, preventing over-rapid drying in hot weather and allowing carbonation to proceed in the optimal humidity window.\n\n### 4. Fermentation Chemistry\n- Fermenting kadukkai and jaggery together for one to three weeks produces organic acids, partly hydrolyses tannins to gallic acid, and generates microbial polysaccharides. The resulting liquor is more uniform and less likely to over-retard than raw sugar.\n\n### 5. Measured Effects (Laboratory Ranges)\n- Compressive strength increases of 20 to 60 percent over plain lime mortar at 90 days.\n- Lower water absorption and porosity; finer pore-size distribution.\n- Slower initial set, faster later strength gain once carbonation proceeds.\n"
  },
  {
    "slug": "concept-sangam-and-medieval-architectural-stucco-relief-iconography-and-aesthetic-canons",
    "file": "concept-sangam-and-medieval-architectural-stucco-relief-iconography-and-aesthetic-canons.md",
    "category": "concept",
    "name_en": "Sangam & Medieval Architectural Stucco Relief Iconography & Aesthetic Canons",
    "name_ta": "சங்க மற்றும் இடைக்காலக் கட்டடச் சுதைப் புடைப்புச் சிற்ப உருவவியல் மற்றும் அழகியல் நெறிகள்",
    "era": "Sangam Era to Nayak Era",
    "year_start": -300,
    "year_end": 1750,
    "thinai": "marutham",
    "summary_en": "Iconographic and proportional canon of Tamil stucco: figures are laid out by the tala-mana system in which the face length is one tala, with the uttama dasatala ten-tala canon reserved for major deities and shorter navatala and astatala canons for attendants and dwarfish bhuta-ganas; the superstructure follows a fixed vocabulary of hara parapets with kuta and sala pavilions, kudu or nasi horseshoe dormers crowned by a kirtimukha lion face, makara-torana arches, corner Nandis on the griva, and directional deities in the devakoshtha niches, with Nayak-period gopurams multiplying painted narrative stucco tiers.",
    "summary_ta": "தமிழ்ச் சுதைச் சிற்பங்களின் உருவவியல் மற்றும் அளவியல் நெறி: முக நீளத்தை ஒரு தாளமாகக் கொண்ட தாளமான முறை; முதன்மைத் தெய்வங்களுக்கு உத்தம தசதாளம், பரிவாரங்களுக்கும் பூதகணங்களுக்கும் நவதாளம், அஷ்டதாளம்; ஆரம், கூடம், சாலை, கூடு எனும் நாசிகை, கீர்த்திமுகம், மகர தோரணம், கிரீவ மூலை நந்திகள், தேவகோட்டத் தெய்வங்கள்.",
    "sources": [
      "Mayamata and Manasara, chapters on tala-mana and vimana ornament",
      "T. A. Gopinatha Rao, Elements of Hindu Iconography (1914-16)",
      "Pattinappalai and Maduraikkanji descriptions of painted white mansions"
    ],
    "content": "---\nslug: concept-sangam-and-medieval-architectural-stucco-relief-iconography-and-aesthetic-canons\ncategory: concept\nname_en: Sangam & Medieval Architectural Stucco Relief Iconography & Aesthetic Canons\nname_ta: சங்க மற்றும் இடைக்காலக் கட்டடச் சுதைப் புடைப்புச் சிற்ப உருவவியல் மற்றும் அழகியல் நெறிகள்\nera: Sangam Era to Nayak Era\nyear_start: -300\nyear_end: 1750\nthinai: marutham\nsummary_en: Iconographic and proportional canon of Tamil stucco: figures are laid out by the tala-mana system in which the face length is one tala, with the uttama dasatala ten-tala canon reserved for major deities and shorter navatala and astatala canons for attendants and dwarfish bhuta-ganas; the superstructure follows a fixed vocabulary of hara parapets with kuta and sala pavilions, kudu or nasi horseshoe dormers crowned by a kirtimukha lion face, makara-torana arches, corner Nandis on the griva, and directional deities in the devakoshtha niches, with Nayak-period gopurams multiplying painted narrative stucco tiers.\nsummary_ta: தமிழ்ச் சுதைச் சிற்பங்களின் உருவவியல் மற்றும் அளவியல் நெறி: முக நீளத்தை ஒரு தாளமாகக் கொண்ட தாளமான முறை; முதன்மைத் தெய்வங்களுக்கு உத்தம தசதாளம், பரிவாரங்களுக்கும் பூதகணங்களுக்கும் நவதாளம், அஷ்டதாளம்; ஆரம், கூடம், சாலை, கூடு எனும் நாசிகை, கீர்த்திமுகம், மகர தோரணம், கிரீவ மூலை நந்திகள், தேவகோட்டத் தெய்வங்கள்.\nsources:\n  - Mayamata and Manasara, chapters on tala-mana and vimana ornament\n  - T. A. Gopinatha Rao, Elements of Hindu Iconography (1914-16)\n  - Pattinappalai and Maduraikkanji descriptions of painted white mansions\n---\n\n# Sangam & Medieval Architectural Stucco Relief Iconography & Aesthetic Canons\n\nStucco is the medium that gives the Tamil temple its silhouette. Stone carries the sanctum and the lower storeys; above the cornice, the vimana and gopuram dissolve into hundreds of lime figures and ornaments that follow strict iconographic and proportional rules.\n\n### 1. Sangam Antecedents\n- Sangam poems describe **white-plastered mansions** (*ven-sudhai maadam*), painted walls and figured lintels in Puhar, Madurai and Uraiyur. These were brick-and-timber buildings whose lime-washed surfaces carried painted or moulded decoration, the ancestors of later stucco ornament.\n- The aesthetic ideal emphasised **dazzling whiteness**, compared to moonlight, conch and the Himalaya.\n\n### 2. The Tala-Mana Proportional Canon\n- The *Shilpa Shastras* (Mayamata, Manasara) measure figures in **talas**, one tala being the length of the face (hairline to chin), subdivided into 12 angulas.\n- **Uttama dasatala** (ten talas): principal deities such as Shiva, Vishnu and the Devi.\n- **Navatala** (nine talas): goddesses, attendant deities and kings.\n- **Astatala** and shorter canons: human devotees; **panchatala** and below for dwarfish **bhuta-ganas** and Ganesha.\n- Stucco sculptors (sudhai sirpis) mark tala intervals on the brick core with string and charcoal before modelling.\n\n### 3. The Superstructure Vocabulary\n- **Hara:** the parapet chain on each storey, alternating square **kuta** (domed) pavilions and oblong **sala** (barrel-vaulted) pavilions joined by connecting panjara cloisters.\n- **Kudu / nasi:** horseshoe-arched dormer windows, each crowned by a **kirtimukha** \"face of glory\" and often framing a small head or figure.\n- **Makara-torana:** arches springing from the mouths of the crocodile-like makara.\n- **Griva and sikhara:** the neck and crowning dome of the vimana carry **corner Nandis** (for Shiva temples) or Garudas (for Vishnu), with directional deities in the griva niches: Dakshinamurti south, Narasimha or Vishnu west, Brahma north, Indra east.\n- **Devakoshtha** niches on the lower walls repeat this directional programme.\n\n### 4. Nayak-Period Gopuram Exuberance\n- From the 16th century, gopurams of Madurai, Srirangam and Thiruvannamalai rise in seven to eleven tiers, each densely populated with painted stucco: Puranic narratives, dancers, guardians, donors and mythical beasts.\n- Bright synthetic and mineral colours were reapplied at each kumbhabhishekam.\n\n### 5. Aesthetic Principles\n- **Bhava and rasa:** expression and emotional flavour are conveyed by posture (bhanga: samabhanga, abhanga, tribhanga, atibhanga) and hand gestures (mudras).\n- **Rhythm and repetition:** the hara and kudu modules create a visual rhythm leading the eye upward.\n- **Whiteness and polish:** the burnished lime skin catches light, fulfilling the ancient ideal of a temple \"white as the moon\".\n"
  },
  {
    "slug": "artifact-circular-shell-calcination-kilns-granite-edge-runner-lime-mortars-and-plastering-trowels",
    "file": "artifact-circular-shell-calcination-kilns-granite-edge-runner-lime-mortars-and-plastering-trowels.md",
    "category": "artifact",
    "name_en": "Circular Shell Calcination Kilns, Granite Edge-Runner Lime Mortars & Plastering Trowels",
    "name_ta": "வட்டச் சிப்பி நீற்றுச் சூளைகள், கருங்கல் சுண்ணாம்பு அரைக்கும் உருளைச் செக்குகள் மற்றும் பூச்சுக் கரண்டிகள்",
    "era": "Pallava Era to Modern Era",
    "year_start": 600,
    "year_end": 2026,
    "thinai": "neithal",
    "summary_en": "Material toolkit of the chunam trade: cylindrical brick or laterite shell kilns 2 to 3.5 metres in internal diameter and 2.5 to 4 metres high with four to eight arched draught openings at the base and a mud-plastered outer wall, drawn from the bottom eye; a circular stone trough 5 to 8 metres across in which a bullock harnessed to a timber sweep arm rolls a vertical granite edge-runner wheel about 1 to 1.5 metres in diameter and 25 to 30 cm thick to grind lime, sand and additive liquor; and the mason's kit of leaf-shaped iron karandi trowels, wooden floats, plumb bob, bamboo mixing rakes and agate or quartz palingu burnishing pebbles.",
    "summary_ta": "சுண்ணாம்புத் தொழிலின் கருவிகள்: 2 முதல் 3.5 மீட்டர் உள் விட்டமும் 2.5 முதல் 4 மீட்டர் உயரமும் கொண்ட வட்டச் செங்கல் சிப்பிச் சூளைகள்; அடியில் நான்கு முதல் எட்டு வளைவுக் காற்று வாயில்கள்; 5 முதல் 8 மீட்டர் வட்டக் கல் தொட்டியில் எருது இழுக்கும் சுமார் 1 முதல் 1.5 மீட்டர் விட்டக் கருங்கல் உருளைச் சக்கரம்; இரும்புக் கரண்டி, மரத் தேய்ப்பான், தூக்குக் குண்டு, பளிங்கு மெருகுக் கற்கள்.",
    "sources": [
      "Madras Presidency District Gazetteers (South Arcot, Chingleput), entries on lime-burning",
      "INTACH Tamil Nadu chapter, documentation of traditional lime mills",
      "Archaeological Survey of India conservation manuals on lime mortar preparation"
    ],
    "content": "---\nslug: artifact-circular-shell-calcination-kilns-granite-edge-runner-lime-mortars-and-plastering-trowels\ncategory: artifact\nname_en: Circular Shell Calcination Kilns, Granite Edge-Runner Lime Mortars & Plastering Trowels\nname_ta: வட்டச் சிப்பி நீற்றுச் சூளைகள், கருங்கல் சுண்ணாம்பு அரைக்கும் உருளைச் செக்குகள் மற்றும் பூச்சுக் கரண்டிகள்\nera: Pallava Era to Modern Era\nyear_start: 600\nyear_end: 2026\nthinai: neithal\nsummary_en: Material toolkit of the chunam trade: cylindrical brick or laterite shell kilns 2 to 3.5 metres in internal diameter and 2.5 to 4 metres high with four to eight arched draught openings at the base and a mud-plastered outer wall, drawn from the bottom eye; a circular stone trough 5 to 8 metres across in which a bullock harnessed to a timber sweep arm rolls a vertical granite edge-runner wheel about 1 to 1.5 metres in diameter and 25 to 30 cm thick to grind lime, sand and additive liquor; and the mason's kit of leaf-shaped iron karandi trowels, wooden floats, plumb bob, bamboo mixing rakes and agate or quartz palingu burnishing pebbles.\nsummary_ta: சுண்ணாம்புத் தொழிலின் கருவிகள்: 2 முதல் 3.5 மீட்டர் உள் விட்டமும் 2.5 முதல் 4 மீட்டர் உயரமும் கொண்ட வட்டச் செங்கல் சிப்பிச் சூளைகள்; அடியில் நான்கு முதல் எட்டு வளைவுக் காற்று வாயில்கள்; 5 முதல் 8 மீட்டர் வட்டக் கல் தொட்டியில் எருது இழுக்கும் சுமார் 1 முதல் 1.5 மீட்டர் விட்டக் கருங்கல் உருளைச் சக்கரம்; இரும்புக் கரண்டி, மரத் தேய்ப்பான், தூக்குக் குண்டு, பளிங்கு மெருகுக் கற்கள்.\nsources:\n  - Madras Presidency District Gazetteers (South Arcot, Chingleput), entries on lime-burning\n  - INTACH Tamil Nadu chapter, documentation of traditional lime mills\n  - Archaeological Survey of India conservation manuals on lime mortar preparation\n---\n\n# Circular Shell Calcination Kilns, Granite Edge-Runner Lime Mortars & Plastering Trowels\n\nThe chunam industry left a distinctive set of structures and tools along the Tamil coast and around every major temple building site.\n\n### 1. Circular Shell Calcination Kilns (Chunnambu Kaalavaai)\n- **Form:** a cylindrical or slightly tapering shaft built of brick or laterite, 2 to 3.5 m internal diameter and 2.5 to 4 m high, often partly sunk into a sand mound for insulation. The outer face is mud-plastered and periodically repaired.\n- **Draught:** four to eight small arched openings at ground level admit air; the kiln operates as a natural-draught **intermittent updraft kiln**.\n- **Charging:** alternating layers of shell and fuel (charcoal, coconut husk, palm stalks) are packed from the top. A central vertical flue of loosely stacked shell helps ignition.\n- **Draw:** after burning and cooling, lime is raked out through a larger \"eye\" at the base. Burnt shell keeps its form but crumbles at a touch.\n- **Capacity:** a village kiln yields roughly 3 to 10 tonnes of quicklime per firing.\n- Abandoned kiln rings, vitrified brick, shell waste and lime crust are common archaeological markers near the Marakkanam, Pulicat and Pazhaverkadu backwaters.\n\n### 2. Granite Edge-Runner Lime Mortar Mill (Chunnambu Araikkum Chekku)\n- **Trough:** a circular channel 5 to 8 m in diameter, cut from granite blocks or built of brick lined with stone, about 30 to 45 cm wide.\n- **Runner:** a vertical **granite wheel** about 1 to 1.5 m in diameter and 25 to 30 cm thick, pierced at the centre for a timber axle.\n- **Drive:** the axle is fixed to a central post; a **bullock** harnessed to the outer end of a timber sweep arm walks the circuit, rolling the wheel through the trough.\n- **Function:** lime putty, sand, brick powder (surkhi) and the kadukkai-jaggery liquor are fed in and ground for several hours to a homogeneous, plastic mortar. The grinding coats every grain with binder and mechanically activates the lime.\n- Such mills stood at major temple construction sites; some survive at Srirangam, Chidambaram and Thanjavur temple precincts.\n\n### 3. Plastering and Stucco Tools\n- **Karandi (கரண்டி):** leaf-shaped or pointed iron trowels in several sizes for laying and shaping.\n- **Wooden floats and straight-edges:** for flat wall plaster.\n- **Iron spatulas and modelling tools:** spoon, knife and loop shapes for stucco anatomy and ornament.\n- **Thookku-kundu (தூக்குக் குண்டு):** plumb bob of iron or stone for verticals.\n- **Palingu burnishers:** smooth agate, quartz or river pebbles for polishing the finishing coat.\n- **Bamboo rakes, palm-leaf baskets and earthen fermentation jars** for slaking, carrying and preparing additive liquor.\n\n### 4. Continuity\n- The same kiln, mill and toolkit are still used in heritage conservation projects in Tamil Nadu, where traditional lime is preferred over cement for compatibility with historic fabric.\n"
  },
  {
    "slug": "artifact-ancient-sudhai-temple-sculptures-decorative-stucco-cornices-and-fresco-lime-bases",
    "file": "artifact-ancient-sudhai-temple-sculptures-decorative-stucco-cornices-and-fresco-lime-bases.md",
    "category": "artifact",
    "name_en": "Ancient Sudhai Temple Sculptures, Decorative Stucco Cornices & Fresco Lime Bases",
    "name_ta": "பண்டைய சுதைக் கோயில் சிற்பங்கள், அலங்காரச் சுதைக் கொடுங்கைகள் மற்றும் சுவரோவியச் சுண்ணாம்பு அடித்தளங்கள்",
    "era": "Pallava Era to Nayak Era",
    "year_start": 600,
    "year_end": 1750,
    "thinai": "marutham",
    "summary_en": "Surviving lime artifacts: the stucco-coated sandstone vimana and enclosure-wall cells of the Pallava Kailasanatha temple at Kanchipuram with traces of painting on lime plaster; the Jain cave paintings of Sittannavasal with the lotus pond, bathers and elephants painted on a thin lime ground over the rock; the Chola murals inside the circumambulatory passage of the Thanjavur Brihadisvara temple, painted on lime plaster in true fresco technique and found in 1931 beneath Nayak-period overpainting; and the kapota cornices, kudu dormers and stucco figures of the vimana tiers.",
    "summary_ta": "எஞ்சியுள்ள சுண்ணாம்புக் கலைப்பொருட்கள்: காஞ்சிபுரம் பல்லவக் கைலாசநாதர் கோயிலின் சுதைப் பூச்சும் ஓவியத் தடங்களும்; சித்தன்னவாசல் சமணக் குகையில் சுண்ணாம்புத் தளத்தின் மேல் தாமரைக் குளம், யானைகள் ஓவியம்; 1931இல் நாயக்கர் ஓவியங்களின் அடியில் கண்டறியப்பட்ட தஞ்சைப் பெருவுடையார் கோயிலின் சோழர் சுவரோவியங்கள்; கபோதக் கொடுங்கைகள், கூடு நாசிகைகள்.",
    "sources": [
      "S. K. Govindaswami, discovery of the Chola frescoes at Thanjavur (1931)",
      "C. Sivaramamurti, South Indian Paintings (1968)",
      "Archaeological Survey of India reports on Kailasanatha, Kanchipuram and Sittannavasal"
    ],
    "content": "---\nslug: artifact-ancient-sudhai-temple-sculptures-decorative-stucco-cornices-and-fresco-lime-bases\ncategory: artifact\nname_en: Ancient Sudhai Temple Sculptures, Decorative Stucco Cornices & Fresco Lime Bases\nname_ta: பண்டைய சுதைக் கோயில் சிற்பங்கள், அலங்காரச் சுதைக் கொடுங்கைகள் மற்றும் சுவரோவியச் சுண்ணாம்பு அடித்தளங்கள்\nera: Pallava Era to Nayak Era\nyear_start: 600\nyear_end: 1750\nthinai: marutham\nsummary_en: Surviving lime artifacts: the stucco-coated sandstone vimana and enclosure-wall cells of the Pallava Kailasanatha temple at Kanchipuram with traces of painting on lime plaster; the Jain cave paintings of Sittannavasal with the lotus pond, bathers and elephants painted on a thin lime ground over the rock; the Chola murals inside the circumambulatory passage of the Thanjavur Brihadisvara temple, painted on lime plaster in true fresco technique and found in 1931 beneath Nayak-period overpainting; and the kapota cornices, kudu dormers and stucco figures of the vimana tiers.\nsummary_ta: எஞ்சியுள்ள சுண்ணாம்புக் கலைப்பொருட்கள்: காஞ்சிபுரம் பல்லவக் கைலாசநாதர் கோயிலின் சுதைப் பூச்சும் ஓவியத் தடங்களும்; சித்தன்னவாசல் சமணக் குகையில் சுண்ணாம்புத் தளத்தின் மேல் தாமரைக் குளம், யானைகள் ஓவியம்; 1931இல் நாயக்கர் ஓவியங்களின் அடியில் கண்டறியப்பட்ட தஞ்சைப் பெருவுடையார் கோயிலின் சோழர் சுவரோவியங்கள்; கபோதக் கொடுங்கைகள், கூடு நாசிகைகள்.\nsources:\n  - S. K. Govindaswami, discovery of the Chola frescoes at Thanjavur (1931)\n  - C. Sivaramamurti, South Indian Paintings (1968)\n  - Archaeological Survey of India reports on Kailasanatha, Kanchipuram and Sittannavasal\n---\n\n# Ancient Sudhai Temple Sculptures, Decorative Stucco Cornices & Fresco Lime Bases\n\n### 1. Kailasanatha Temple, Kanchipuram (Pallava, c. 700 CE)\n- Built by Rajasimha Pallava of soft sandstone, the temple's vimana and the 58 small shrines of its enclosure wall were originally **coated in lime plaster and painted**.\n- The sandstone was too friable to hold fine detail, so carved forms were finished and refined in stucco. Restorations have replaced much original plaster, but fragments of painting survive in the enclosure cells, including a Somaskanda panel.\n\n### 2. Sittannavasal Cave (Pudukkottai, c. 7th to 9th century)\n- A Jain rock-cut shrine whose ceiling and pillars carry paintings on a **thin lime plaster ground** applied over the rock.\n- The famous **lotus pond** scene shows bathers, lotuses, fish, ducks and elephants. Pigments (ochres, lamp black, terre verte, lime white) were applied with a fresco-secco method; the lime base has survived where it remained dry.\n\n### 3. Brihadisvara Temple, Thanjavur (Chola, 1010 CE)\n- In the dark circumambulatory passage around the sanctum, **Chola murals** were painted on lime plaster, largely in **true fresco** technique on damp lime.\n- They were hidden beneath **Nayak-period overpainting** of the 17th century until **S. K. Govindaswami** recognised them in **1931**. Scenes include Shiva as Tripurantaka, Dakshinamurti, Sundarar's ascent to Kailasa and court dancers.\n- Analyses identify a two-layer lime plaster: a coarser base with sand and a fine finishing layer that held pigment.\n\n### 4. Vimana and Gopuram Stucco\n- Brick vimanas from the Pallava period onwards (e.g. surviving early brick shrines and later Chola and Pandya temples) carry stucco **kudu dormers, kirtimukhas, corner Nandis and deity figures** above the stone cornice.\n- **Kapota cornices:** the curved overhanging roll-cornice (kodungai) is often formed or finished in lime, with stucco kudus at regular intervals.\n- Nayak gopurams at Madurai, Srirangam and Thiruvannamalai preserve thousands of painted stucco figures, constantly renewed.\n\n### 5. Composition of the Artifacts\n- Stucco: shell or limestone lime, river sand, organic additives, often a brick or laterite core.\n- Fresco base: two coats of lime plaster, the upper fine and polished.\n- Decay patterns include salt efflorescence, loss of the burnished skin, and biological growth, addressed in conservation with compatible lime-based repairs.\n"
  },
  {
    "slug": "place-marakkanam-ancient-seashell-calcination-and-chunam-haven",
    "file": "place-marakkanam-ancient-seashell-calcination-and-chunam-haven.md",
    "category": "place",
    "name_en": "Marakkanam: Ancient Seashell Calcination & Chunam Haven",
    "name_ta": "மரக்காணம்: பண்டைய கடற்சிப்பி நீற்றல் மற்றும் சுண்ணாம்புத் துறைமுகம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "neithal",
    "summary_en": "Marakkanam in Villupuram district, between Puducherry and Mamallapuram, identified with Sangam Eyilpattinam and the Sopatma of the Periplus, where the Kaliveli lagoon and the Yedayanthittu backwater supplied dredged subfossil clam and oyster shell beds to lime kilns; in the colonial era country boats on the Buckingham Canal carried bags of shell chunam north to Madras and south to Pondicherry, alongside the salt pans and the Bhumisvara temple with its Chola inscriptions.",
    "summary_ta": "விழுப்புரம் மாவட்டத்தில் புதுச்சேரிக்கும் மாமல்லபுரத்துக்கும் இடையிலுள்ள மரக்காணம், சங்ககால எயில்பட்டினம் மற்றும் பெரிப்ளசின் சோபட்மா; கழுவேலி ஏரி, எடையந்திட்டு உப்பங்கழியிலிருந்து எடுத்த புதைபடிவச் சிப்பிப் படுகைகள் சுண்ணாம்புச் சூளைகளுக்கு; பக்கிங்ஹாம் கால்வாய் படகுகள் சுண்ணாம்பைச் சென்னைக்கும் புதுச்சேரிக்கும் கொண்டுசென்றன.",
    "sources": [
      "Sirupanarruppadai reference to Eyilpattinam",
      "Periplus of the Erythraean Sea, Sopatma",
      "South Arcot District Gazetteer (1906), entries on Marakkanam salt and lime"
    ],
    "content": "---\nslug: place-marakkanam-ancient-seashell-calcination-and-chunam-haven\ncategory: place\nname_en: Marakkanam: Ancient Seashell Calcination & Chunam Haven\nname_ta: மரக்காணம்: பண்டைய கடற்சிப்பி நீற்றல் மற்றும் சுண்ணாம்புத் துறைமுகம்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: neithal\nsummary_en: Marakkanam in Villupuram district, between Puducherry and Mamallapuram, identified with Sangam Eyilpattinam and the Sopatma of the Periplus, where the Kaliveli lagoon and the Yedayanthittu backwater supplied dredged subfossil clam and oyster shell beds to lime kilns; in the colonial era country boats on the Buckingham Canal carried bags of shell chunam north to Madras and south to Pondicherry, alongside the salt pans and the Bhumisvara temple with its Chola inscriptions.\nsummary_ta: விழுப்புரம் மாவட்டத்தில் புதுச்சேரிக்கும் மாமல்லபுரத்துக்கும் இடையிலுள்ள மரக்காணம், சங்ககால எயில்பட்டினம் மற்றும் பெரிப்ளசின் சோபட்மா; கழுவேலி ஏரி, எடையந்திட்டு உப்பங்கழியிலிருந்து எடுத்த புதைபடிவச் சிப்பிப் படுகைகள் சுண்ணாம்புச் சூளைகளுக்கு; பக்கிங்ஹாம் கால்வாய் படகுகள் சுண்ணாம்பைச் சென்னைக்கும் புதுச்சேரிக்கும் கொண்டுசென்றன.\nsources:\n  - Sirupanarruppadai reference to Eyilpattinam\n  - Periplus of the Erythraean Sea, Sopatma\n  - South Arcot District Gazetteer (1906), entries on Marakkanam salt and lime\n---\n\n# Marakkanam: Ancient Seashell Calcination & Chunam Haven\n\nMarakkanam (மரக்காணம்) lies on the Coromandel coast of Villupuram district, about 35 km north of Puducherry and 60 km south of Mamallapuram. It sits at the junction of the sea, the **Kaliveli lagoon** (one of the largest wetlands of peninsular India) and the **Yedayanthittu estuary** backwaters.\n\n### 1. Ancient Identity\n- Scholars identify Marakkanam with **Eyilpattinam** (எயில்பட்டினம்), the walled port of Oyma Nadu praised in the Sangam *Sirupanarruppadai*, and with the **Sopatma** listed in the 1st-century Greek *Periplus* among the ports between Puhar and Poduke (Arikamedu).\n- The town's Bhumisvara (Bhoomeeswarar) temple carries Chola inscriptions recording endowments and local institutions.\n\n### 2. Shell Resources\n- The shallow, brackish Kaliveli lagoon and the Yedayanthittu backwater host living beds of clam (*Meretrix*), oyster (*Crassostrea*) and cockle (*Anadara*).\n- More importantly, the lagoon floor and surrounding flats contain **subfossil shell beds** (ancient shell banks left by Holocene sea-level changes) that were **dredged** by hand from small boats and dug from the flats. These provided an almost inexhaustible, salt-leached, near-pure calcium carbonate feedstock.\n- Lime-burners' kilns clustered along the lagoon margin, close to fuel from casuarina, palmyra and coconut groves.\n\n### 3. The Chunam Trade\n- Marakkanam chunam was prized for its whiteness and fat consistency, ideal for plaster, limewash and the betel-chewing *vetrilai chunnambu*.\n- After the construction of the **Buckingham Canal** in the 19th century (linking the Kaliveli backwaters to Madras and beyond), **country boats** carried bags of shell lime north to **Madras (Fort St George and the growing city)** and south to **French Pondicherry**, where it was used in colonial buildings, churches and temples.\n- Colonial gazetteers list lime alongside **salt** as the twin industries of the Marakkanam coast; the salt pans (uppalam) still operate today.\n\n### 4. Landscape and Ecology\n- The Kaliveli wetland is a major bird habitat; overextraction of shell and conversion of wetlands have raised conservation concerns.\n- The coast suffered heavily in the 2004 tsunami, revealing older structures and shell deposits.\n\n### 5. Significance\n- Marakkanam exemplifies the Neithal-tract economy: salt, shell lime, fishing and maritime trade, sustaining both ancient ports and the white-plastered temples and towns of the Tamil interior.\n"
  },
  {
    "slug": "institution-kothanar-mason-guilds-and-temple-chunam-plasterer-assemblies",
    "file": "institution-kothanar-mason-guilds-and-temple-chunam-plasterer-assemblies.md",
    "category": "institution",
    "name_en": "Kothanar Mason Guilds & Temple Chunam Plasterer Assemblies",
    "name_ta": "கொத்தனார் கொத்தர் குழுமங்களும் கோயில் சுண்ணாம்புப் பூச்சாளர் சபைகளும்",
    "era": "Pallava Era to Modern Era",
    "year_start": 600,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Organisation of Tamil building crafts: hereditary kothanar bricklayers and plasterers working under a mestri master mason, alongside the Vishvakarma kammalar five-craft community whose kal-thachar stone carvers and sudhai sirpis stucco modellers trace descent from Maya; Chola and Pandya inscriptions record temple tirupani renovation works, assignments of paddy in kalam and kasu coin for plasterers and whitewashers, tax privileges granted to the artisan communities, and the trowel, plumb bob and measuring rod worshipped at Ayudha Puja, with apprenticeships lasting about twelve years.",
    "summary_ta": "தமிழ்க் கட்டடக் கலைஞர் அமைப்பு: மேஸ்திரியின் கீழ் பணியாற்றும் பரம்பரைக் கொத்தனார்கள், பூச்சாளர்கள்; மயனின் வழிவந்தவர்கள் எனக் கருதும் விஸ்வகர்ம கம்மாளர் ஐந்தொழில் சமூகத்தின் கல்தச்சர்கள், சுதைச் சிற்பிகள்; சோழ, பாண்டியக் கல்வெட்டுகளில் திருப்பணி, நெல் கலம், காசு கூலி, வரிச்சலுகைகள்; ஆயுத பூசையில் கரண்டி, தூக்குக் குண்டு, அளவுகோல் வழிபாடு.",
    "sources": [
      "South Indian Inscriptions, volumes on Chola temple endowments",
      "K. A. Nilakanta Sastri, The Colas (1955)",
      "Edgar Thurston, Castes and Tribes of Southern India (1909), entries on Kammalan"
    ],
    "content": "---\nslug: institution-kothanar-mason-guilds-and-temple-chunam-plasterer-assemblies\ncategory: institution\nname_en: Kothanar Mason Guilds & Temple Chunam Plasterer Assemblies\nname_ta: கொத்தனார் கொத்தர் குழுமங்களும் கோயில் சுண்ணாம்புப் பூச்சாளர் சபைகளும்\nera: Pallava Era to Modern Era\nyear_start: 600\nyear_end: 2026\nthinai: marutham\nsummary_en: Organisation of Tamil building crafts: hereditary kothanar bricklayers and plasterers working under a mestri master mason, alongside the Vishvakarma kammalar five-craft community whose kal-thachar stone carvers and sudhai sirpis stucco modellers trace descent from Maya; Chola and Pandya inscriptions record temple tirupani renovation works, assignments of paddy in kalam and kasu coin for plasterers and whitewashers, tax privileges granted to the artisan communities, and the trowel, plumb bob and measuring rod worshipped at Ayudha Puja, with apprenticeships lasting about twelve years.\nsummary_ta: தமிழ்க் கட்டடக் கலைஞர் அமைப்பு: மேஸ்திரியின் கீழ் பணியாற்றும் பரம்பரைக் கொத்தனார்கள், பூச்சாளர்கள்; மயனின் வழிவந்தவர்கள் எனக் கருதும் விஸ்வகர்ம கம்மாளர் ஐந்தொழில் சமூகத்தின் கல்தச்சர்கள், சுதைச் சிற்பிகள்; சோழ, பாண்டியக் கல்வெட்டுகளில் திருப்பணி, நெல் கலம், காசு கூலி, வரிச்சலுகைகள்; ஆயுத பூசையில் கரண்டி, தூக்குக் குண்டு, அளவுகோல் வழிபாடு.\nsources:\n  - South Indian Inscriptions, volumes on Chola temple endowments\n  - K. A. Nilakanta Sastri, The Colas (1955)\n  - Edgar Thurston, Castes and Tribes of Southern India (1909), entries on Kammalan\n---\n\n# Kothanar Mason Guilds & Temple Chunam Plasterer Assemblies\n\nBehind every white temple tower stood an organised body of craftsmen. The Tamil word **kothanar** (கொத்தனார், from *koththu*, \"to chip, lay, work brick\") denotes the bricklayer-plasterer, the hands that built and limed the brick superstructures and the town houses.\n\n### 1. Craft Hierarchy\n- **Mestri / maistry:** the master mason who contracted work, set out the building and supervised the crew.\n- **Kothanar:** skilled bricklayers and plasterers who laid courses, applied rough and finishing coats, and limewashed.\n- **Chithal (helpers):** labourers, often women, who carried lime, sand and water and worked the slaking pits.\n- **Sudhai sirpi:** the stucco sculptor, usually from the **Vishvakarma / kammalar** community.\n\n### 2. The Vishvakarma Five Crafts\n- The kammalar community comprises five hereditary crafts: goldsmiths, coppersmiths/bronze casters, blacksmiths, carpenters and **stone carvers (kal-thachar)**.\n- They claim descent from **Vishvakarma** and the divine architect **Maya** (Mayan), to whom the *Mayamata* is attributed, and transmitted Shilpa Shastra knowledge in families.\n- Stucco and plaster work for temples was commissioned through their **sthapati** (chief architect-sculptor) lineages, while the lime itself came from coastal lime-burner groups.\n\n### 3. Epigraphic Evidence\n- Chola and Pandya inscriptions record **tirupani** (temple renovation) works, including repairs to vimanas, gopurams, mandapams and enclosure walls, with grants of paddy, land or coin to pay craftsmen.\n- Endowments specify payments in **kalam** (a paddy measure) and **kasu** (coin) for artisans, including whitewashers who limed temples before festivals.\n- Inscriptions also record privileges granted to the artisan communities, such as the right to blow conches, wear sandals or plaster their houses with lime, which reflect their changing social status.\n- Rajaraja I's Thanjavur inscriptions list hundreds of temple servants and craftsmen supported by the temple.\n\n### 4. Assemblies and Training\n- Crews worked as **kootam** (groups) under a mestri, with fixed shares of wages.\n- Disputes were settled within the community assembly, with appeals to temple trustees.\n- Apprenticeship lasted roughly **twelve years**, from mixing lime and carrying mortar to laying courses, plastering and finally modelling ornament.\n\n### 5. Ritual Life\n- At **Ayudha Puja** the trowel (karandi), plumb bob (thookku-kundu), measuring rod (kol) and chisels are cleaned, smeared with sandal paste and kumkum and worshipped.\n- Building rituals such as the first brick, the foundation deposit and the opening of the eyes of a stucco image are performed with the mestri and sthapati.\n"
  },
  {
    "slug": "text-sangam-manimekalai-and-chola-epigraphs-on-sudhai-stucco-and-white-washed-palaces",
    "file": "text-sangam-manimekalai-and-chola-epigraphs-on-sudhai-stucco-and-white-washed-palaces.md",
    "category": "text",
    "name_en": "Sangam, Manimekalai & Chola Epigraphs on Sudhai Stucco & White-Washed Palaces",
    "name_ta": "சுதைச் சிற்பம் மற்றும் வெள்ளையடித்த மாளிகைகள் பற்றிய சங்க இலக்கியம், மணிமேகலை மற்றும் சோழர் கல்வெட்டுகள்",
    "era": "Sangam Era to Chola Era",
    "year_start": -300,
    "year_end": 1279,
    "thinai": "marutham",
    "summary_en": "Literary and epigraphic witnesses to Tamil lime architecture: Sangam poems liken towering mansions to moonlit clouds and describe sudhai-plastered walls and painted halls in Madurai and Puhar; Seethalai Sathanar's Buddhist epic Manimekalai describes the white plaster towers (ven-sudhai) and figured stucco of Puhar's Chakravalakottam and painted mansions; Chola inscriptions record donations for re-plastering vimanas, lime for tirupani renewal, and the kalvettu formula naming the sculptor, tying the poetic white city to documented building practice.",
    "summary_ta": "தமிழ்ச் சுண்ணாம்புக் கட்டடக் கலைக்கான இலக்கியச் சான்றுகளும் கல்வெட்டுகளும்: நிலவொளி முகில் போன்ற மாடங்கள், சுதை பூசிய சுவர்கள் பற்றிய சங்கப் பாடல்கள்; சீத்தலைச் சாத்தனாரின் மணிமேகலையில் புகாரின் வெண்சுதை மாடங்கள், சக்கரவாளக்கோட்டம், ஓவிய மாளிகைகள்; விமானம் மீண்டும் பூசவும் திருப்பணிக்குச் சுண்ணாம்புக்கும் கொடை அளித்த சோழர் கல்வெட்டுகள்.",
    "sources": [
      "Manimekalai of Seethalai Sathanar, ed. U. V. Swaminatha Iyer",
      "Maduraikkanji and Pattinappalai (Pattuppattu)",
      "South Indian Inscriptions, Chola temple endowment records"
    ],
    "content": "---\nslug: text-sangam-manimekalai-and-chola-epigraphs-on-sudhai-stucco-and-white-washed-palaces\ncategory: text\nname_en: Sangam, Manimekalai & Chola Epigraphs on Sudhai Stucco & White-Washed Palaces\nname_ta: சுதைச் சிற்பம் மற்றும் வெள்ளையடித்த மாளிகைகள் பற்றிய சங்க இலக்கியம், மணிமேகலை மற்றும் சோழர் கல்வெட்டுகள்\nera: Sangam Era to Chola Era\nyear_start: -300\nyear_end: 1279\nthinai: marutham\nsummary_en: Literary and epigraphic witnesses to Tamil lime architecture: Sangam poems liken towering mansions to moonlit clouds and describe sudhai-plastered walls and painted halls in Madurai and Puhar; Seethalai Sathanar's Buddhist epic Manimekalai describes the white plaster towers (ven-sudhai) and figured stucco of Puhar's Chakravalakottam and painted mansions; Chola inscriptions record donations for re-plastering vimanas, lime for tirupani renewal, and the kalvettu formula naming the sculptor, tying the poetic white city to documented building practice.\nsummary_ta: தமிழ்ச் சுண்ணாம்புக் கட்டடக் கலைக்கான இலக்கியச் சான்றுகளும் கல்வெட்டுகளும்: நிலவொளி முகில் போன்ற மாடங்கள், சுதை பூசிய சுவர்கள் பற்றிய சங்கப் பாடல்கள்; சீத்தலைச் சாத்தனாரின் மணிமேகலையில் புகாரின் வெண்சுதை மாடங்கள், சக்கரவாளக்கோட்டம், ஓவிய மாளிகைகள்; விமானம் மீண்டும் பூசவும் திருப்பணிக்குச் சுண்ணாம்புக்கும் கொடை அளித்த சோழர் கல்வெட்டுகள்.\nsources:\n  - Manimekalai of Seethalai Sathanar, ed. U. V. Swaminatha Iyer\n  - Maduraikkanji and Pattinappalai (Pattuppattu)\n  - South Indian Inscriptions, Chola temple endowment records\n---\n\n# Sangam, Manimekalai & Chola Epigraphs on Sudhai Stucco & White-Washed Palaces\n\nTamil literature remembers its cities as **white**. Long before surviving stone temples, poets described lime-plastered mansions glowing like moonlight, and medieval inscriptions record the money and lime spent to keep temples white.\n\n### 1. Sangam Poetry\n- The *Pattuppattu* idylls *Maduraikkanji* and *Pattinappalai* describe the many-storeyed mansions (*nedunilai maadam*) of Madurai and Puhar, with lofty terraces, painted walls, windows like deer's eyes and white surfaces compared to clouds or the moon.\n- The term **sudhai** (சுதை) for lime plaster appears in Sangam and post-Sangam texts; *ven-sudhai* (வெண்சுதை) means brilliant white plaster.\n- Such passages indicate brick buildings rendered and painted in lime, consistent with excavated lime-plastered brick structures at Kaveripattinam and Uraiyur.\n\n### 2. Manimekalai (c. 6th century)\n- Seethalai Sathanar's Buddhist epic describes the city of **Puhar (Kaveripattinam)** with towers and mansions gleaming with **white plaster**, painted halls, and figured decoration.\n- The **Chakravalakottam** (cosmic shrine/cemetery precinct) and other buildings are described with images and ornament, implying sculpted and painted stucco.\n- The epic's sister poem *Silappadikaram* likewise describes Puhar's streets of mansions, painted walls and artisans, including painters and plasterers.\n\n### 3. Chola Epigraphs (9th to 13th century)\n- Temple inscriptions record **endowments for tirupani**: renovation of vimanas, gopurams and mandapams, and the re-plastering and whitewashing of temple structures.\n- Grants specify paddy, gold or coin for craftsmen and for materials including lime.\n- Some inscriptions name sculptors and architects, preserving the identity of builders, and the term *sudhai* or *chunnambu* appears in the context of stucco images and plaster works.\n\n### 4. Bridging Text and Practice\n- The poetic ideal of the dazzling white city is the same ideal expressed in the kumbhabhishekam re-limewashing of temples today.\n- Together, poems, the Buddhist epic and Chola records document an unbroken tradition of lime-plastered and stucco-ornamented architecture from the Sangam age to the medieval temple.\n\n### 5. Textual Notes\n- Translations differ between editions; U. V. Swaminatha Iyer's critical editions remain standard for Manimekalai and the Pattuppattu. Readings of inscriptions follow the volumes of *South Indian Inscriptions*.\n"
  }
]

EDGES = [
  [
    "technology-traditional-chunam-seashell-calcination-and-slaked-lime-putty-technology",
    "utilizes_artifact",
    "artifact-circular-shell-calcination-kilns-granite-edge-runner-lime-mortars-and-plastering-trowels",
    "material_culture",
    "Pallava Era to Modern Era",
    "Circular updraft shell kilns burn oyster and cockle shell to quicklime near 900 degrees Celsius",
    "Madras Presidency District Gazetteers"
  ],
  [
    "technology-traditional-chunam-seashell-calcination-and-slaked-lime-putty-technology",
    "located_in",
    "place-marakkanam-ancient-seashell-calcination-and-chunam-haven",
    "material_culture",
    "Sangam Era to Modern Era",
    "Kaliveli lagoon subfossil shell beds fed the Marakkanam lime kilns",
    "South Arcot District Gazetteer (1906)"
  ],
  [
    "technology-traditional-chunam-seashell-calcination-and-slaked-lime-putty-technology",
    "precedes_process",
    "technology-sudhai-stucco-sculpture-jaggery-kadukkai-fermentation-and-lime-plastering-technology",
    "material_culture",
    "Pallava Era to Modern Era",
    "Aged Ca(OH)2 putty is ground with fermented liquor and sand for stucco modelling",
    "INTACH lime documentation"
  ],
  [
    "technology-sudhai-stucco-sculpture-jaggery-kadukkai-fermentation-and-lime-plastering-technology",
    "applies_concept",
    "concept-organic-viscosity-modifiers-kadukkai-jaggery-and-egg-albumin-additive-chemistry",
    "material_culture",
    "Pallava Era to Modern Era",
    "Kadukkai tannins, jaggery saccharate and egg albumin modify rheology and calcite habit",
    "Thirumalini et al., VIT Vellore"
  ],
  [
    "technology-sudhai-stucco-sculpture-jaggery-kadukkai-fermentation-and-lime-plastering-technology",
    "applies_concept",
    "concept-carbonation-reaction-kinetics-and-crystal-growth-in-ancient-tamil-lime-mortar",
    "material_culture",
    "Pallava Era to Modern Era",
    "Shaded spray-curing keeps stucco in the 50 to 70 percent humidity carbonation window",
    "Van Balen and Van Gemert 1994"
  ],
  [
    "concept-organic-viscosity-modifiers-kadukkai-jaggery-and-egg-albumin-additive-chemistry",
    "modifies_process",
    "concept-carbonation-reaction-kinetics-and-crystal-growth-in-ancient-tamil-lime-mortar",
    "material_culture",
    "Pallava Era to Modern Era",
    "Organic chelators inhibit calcite growth to yield nanocrystalline interlocked carbonate",
    "Yang et al. 2016"
  ],
  [
    "technology-sudhai-stucco-sculpture-jaggery-kadukkai-fermentation-and-lime-plastering-technology",
    "produces_artifact",
    "artifact-ancient-sudhai-temple-sculptures-decorative-stucco-cornices-and-fresco-lime-bases",
    "material_culture",
    "Pallava Era to Nayak Era",
    "Three-coat lime modelling produces vimana stucco figures, cornices and fresco grounds",
    "Sivaramamurti, South Indian Paintings"
  ],
  [
    "concept-sangam-and-medieval-architectural-stucco-relief-iconography-and-aesthetic-canons",
    "manifested_in",
    "artifact-ancient-sudhai-temple-sculptures-decorative-stucco-cornices-and-fresco-lime-bases",
    "material_culture",
    "Pallava Era to Nayak Era",
    "Tala-mana canon and kudu-kirtimukha vocabulary shape surviving stucco sculpture",
    "Mayamata; Gopinatha Rao"
  ],
  [
    "institution-kothanar-mason-guilds-and-temple-chunam-plasterer-assemblies",
    "practices_technology",
    "technology-sudhai-stucco-sculpture-jaggery-kadukkai-fermentation-and-lime-plastering-technology",
    "material_culture",
    "Chola Era to Modern Era",
    "Kothanar plasterers and Vishvakarma sudhai sirpis execute temple stucco tirupani",
    "South Indian Inscriptions"
  ],
  [
    "text-sangam-manimekalai-and-chola-epigraphs-on-sudhai-stucco-and-white-washed-palaces",
    "documents_concept",
    "concept-sangam-and-medieval-architectural-stucco-relief-iconography-and-aesthetic-canons",
    "material_culture",
    "Sangam Era to Chola Era",
    "Ven-sudhai mansions of Manimekalai and Chola re-plastering grants record the white-city ideal",
    "Manimekalai; Chola epigraphs"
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
