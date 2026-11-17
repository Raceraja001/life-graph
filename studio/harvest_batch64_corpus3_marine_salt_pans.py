#!/usr/bin/env python3
"""
Harvester: Batch 64 Corpus 3 - Ancient Tamil Salt Harvesting & Marine Evaporation Pans
(Neithal Uppalam Engineering, Kondam Brine Concentration, Halite Crystallization & Umanar Caravans)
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
    "slug": "technology-tiered-tidal-estuary-brine-concentration-and-evaporation-pans",
    "file": "technology-tiered-tidal-estuary-brine-concentration-and-evaporation-pans.md",
    "category": "technology",
    "name_en": "Tiered Tidal Estuary Brine Concentration & Evaporation Pans",
    "name_ta": "அடுக்குமுறை உப்பங்கழி உவர்நீர்ச் செறிவூட்டல் மற்றும் பாத்தி ஆவியாதல் நுட்பம்",
    "era": "Classical Sangam to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "neithal",
    "summary_en": "Hydraulic civil engineering of coastal saltworks (uppalam) across the Coromandel coast: tidal creek seawater is channeled through sluice gates into large settling reservoirs (kondam), sequentially concentrated through shallow clay-lined intermediate pans, and transferred by wooden gravity flumes into hard-rammed crystallizing beds (paththi) for solar halite harvesting.",
    "summary_ta": "சோழமண்டலக் கடற்கரையில் அமைந்த உப்பளங்களின் நீரியல் தொழில்நுட்பம்; கடலின் உவர்நீரை மதகுகள் வழியே பெரிய தேக்கக் குளங்களில் (கொண்டம்) தேக்கி, தொடர் ஆவியாதல் மூலம் அடர் உவர்நீராக்கி, மரவடிவக் கால்வாய்கள் வழியாகக் களிமண் பூசி இறுக்கப்பட்ட படிகப் பாத்திகளில் (பத்தி) செலுத்திச் சூரிய வெப்பத்தால் படிக உப்பு விளைவிக்கும் முறை.",
    "sources": [
      "Perumpanarruppadai: Eyirpattinam (Marakkanam) salt pans",
      "Akananuru 140 & 390: Neithal salt cultivation and pan architecture",
      "Central Salt & Marine Chemicals Research Institute (CSMCRI) Field Monographs"
    ],
    "content": """---
slug: technology-tiered-tidal-estuary-brine-concentration-and-evaporation-pans
category: technology
name_en: Tiered Tidal Estuary Brine Concentration & Evaporation Pans
name_ta: அடுக்குமுறை உப்பங்கழி உவர்நீர்ச் செறிவூட்டல் மற்றும் பாத்தி ஆவியாதல் நுட்பம்
era: Classical Sangam to Modern Era
thinai: neithal
tags: [salt-pan, uppalam, brine, evaporation, kondam, paththi, neithal, engineering]
---

# Tiered Tidal Estuary Brine Concentration & Evaporation Pans
(அடுக்குமுறை உப்பங்கழி உவர்நீர்ச் செறிவூட்டல் மற்றும் பாத்தி ஆவியாதல் நுட்பம்)

## 1. Civil Engineering of Coastal Saltworks (*Uppalam*)
In the littoral *Neithal* landscape of ancient Tamilakam, the engineering of marine saltworks (*Uppalam*, உப்பளம்) transformed flat coastal mudflats and backwater lagoons (*kazhi*) into highly productive solar chemical refineries.

The architecture was structured in sequential gravitational stages:
1. **Tidal Canal Intake (*Alai-Vaikkaal*)**: Estuarine creek mouths were fitted with one-way wooden flap valves (*madhagu*) that opened during high tide to swallow dense ocean water (approx. 3.5° Baumé), closing during low tide to retain the trapped volume.
2. **Primary Settling Reservoir (*Kondam* / *Perun-kulam*)**: Deep earthen basins where silt, organic suspended matter, and algae precipitated to the bottom, clarifying the water under ambient coastal breeze.
3. **Condenser Evaporators (*Vari-kuzhigaL*)**: Shallow expanses where water evaporated from 5° up to 23° Baumé. Calcium carbonate and gypsum (calcium sulfate) precipitated out of solution here, preventing contamination of edible table salt.
4. **Crystallizing Pans (*Paththi* / *Kala-paththi*)**: Flat, rectangular pans (typically 5m x 10m) sealed with impervious black clay, puddled and rammed with heavy wooden rammers to form an impermeable pavement where pure sodium chloride crystallizes between 25° and 29° Baumé.

## 2. Clay Floor Ramming Protocol (*Kalimann Methi*)
To prevent brine leakage into sandy subterranean aquifers, the beds were lined with dense coastal smectite clay, strewn with crushed cockle shells, and stamped by bare feet in rhythmic coordination before being burnished with smooth flat river stones.
"""
  },
  {
    "slug": "artifact-curved-wooden-salt-skimming-rake-uppu-vaari-and-wicker-baskets",
    "file": "artifact-curved-wooden-salt-skimming-rake-uppu-vaari-and-wicker-baskets.md",
    "category": "artifact",
    "name_en": "Curved Wooden Salt Skimming Rake (Uppu-Vaari) & Wicker Baskets",
    "name_ta": "வளைந்த மர உப்புவாரி மற்றும் பனை ஓலைக் கூடை",
    "era": "Classical Sangam to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "neithal",
    "summary_en": "Traditional harvesting implements of Tamil salt workers: a lightweight, broad wooden scraper-rake (uppu-vaari / marap-palaagai) carved from water-resistant neem or portia wood for gathering fragile cubic halite crystals into pyramidal mounds without scraping up pan bottom clay, paired with loosely woven palmyra wicker drainage baskets (uppuk-koodai) that filter away corrosive bittern mother liquor.",
    "summary_ta": "தமிழ் உப்பளத் தொழிலாளர்களின் அறுவடைக் கருவிகள்; பாத்தியின் அடிப்பகுதிக் களிமண் கிளம்பாமல் உப்புப் படிகங்களை மட்டும் சீவி வார உதவும் வேம்பு அல்லது பூவரசு மரத்தாலான அகன்ற 'உப்புவாரி' மரப்பலகை; கசப்பு உவர்நீர் வடிந்து தூய வெண் படிகங்கள் மட்டும் தங்க உதவும் துளைகளுடைய பனை ஓலைக் கூடை.",
    "sources": [
      "Narrinai 254: descriptions of salt raking and heap formation",
      "Tamil University Marine Heritage & Ethnoarchaeology Series",
      "Traditional Salt Maker Tools of South Coromandel Survey"
    ],
    "content": """---
slug: artifact-curved-wooden-salt-skimming-rake-uppu-vaari-and-wicker-baskets
category: artifact
name_en: Curved Wooden Salt Skimming Rake (Uppu-Vaari) & Wicker Baskets
name_ta: வளைந்த மர உப்புவாரி மற்றும் பனை ஓலைக் கூடை
era: Classical Sangam to Modern Era
thinai: neithal
tags: [uppu-vaari, salt-rake, wicker-basket, harvest-tools, neithal, implements]
---

# Curved Wooden Salt Skimming Rake (Uppu-Vaari) & Wicker Baskets
(வளைந்த மர உப்புவாரி மற்றும் பனை ஓலைக் கூடை)

## 1. Anatomy of the Uppu-Vaari (உப்புவாரி)
The *Uppu-vaari* (உப்புவாரி) or *Vandu-palagai* is a manual push-and-pull skimming blade attached to a long bamboo shaft (2 to 3 meters).

Engineering specifications:
- **Blade Material**: Hewn from dense, saline-tolerant heartwood—typically *Portia* (*Thespesia populnea*, பூவரசு) or seasoned Neem (*Azadirachta indica*, வேம்பு)—which does not crack, corrode, or react with saturated sodium chloride solutions.
- **Chamfered Beveled Edge**: The bottom leading edge of the blade is beveled upward at a 15-degree angle. This hydrodynamic lift allows the rake to skate smoothly across the delicate rammed-clay floor, scraping up newly crystallized halite sheets without gouging dark clay into the pristine white crystals.

## 2. Wicker Drainage Baskets (*Uppuk-Koodai*)
Once scraped into ridge heaps, the wet salt slurry is shoveled into *Uppuk-Koodai* (உப்புக் கூடை) woven from the stiff outer rind of palmyra leaf stalks (*panai-mattai*). 

The loose, hexagonal weave acts as a rapid gravity centrifuge:
- Viscous bittern mother liquor (*kasugu neer*) loaded with bitter magnesium sulfate and magnesium chloride drains rapidly through the weave gaps.
- Pure crystalline sodium chloride remains behind as firm, dazzling white cubic granules.
"""
  },
  {
    "slug": "concept-solar-halite-crystallization-and-mother-liquor-drainage-dynamics",
    "file": "concept-solar-halite-crystallization-and-mother-liquor-drainage-dynamics.md",
    "category": "concept",
    "name_en": "Solar Halite Crystallization & Mother-Liquor Drainage Dynamics",
    "name_ta": "சூரிய வெப்பப் படிகமாதல் மற்றும் கசப்பு உவர்நீர் வடிகால் இயற்பியல்",
    "era": "Classical Sangam to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "neithal",
    "summary_en": "Thermodynamics and phase crystallization chemistry of marine brine under coastal tropical solar radiation and onshore trade winds: fractional precipitation separates edible sodium chloride (halite) from bitter magnesium and potassium salts (bittern / kasugu) when brine concentration reaches 25.5° to 28.5° Baumé; timing draining flumes ensures sweet, non-bitter food-grade salt.",
    "summary_ta": "கடற்கரைச் சூரிய வெப்பம் மற்றும் கடல் காற்றின் துணையால் உவர்நீரில் நிகழும் படிமுறைப் படிகமாதல் இயற்பியல்; 25.5° முதல் 28.5° போமே அடர்த்தியில் நச்சுத்தன்மையற்ற சோடியம் குளோரைடு படிகமாவதும், அதற்கு மேல் அடர்த்தி கூடும் போது கசப்பு மெக்னீசியம் உப்புகள் படியாமல் இருக்கக் 'கசகு' கழிவுநீரை உரிய நேரத்தில் வெளியேற்றும் வடிகால் முறை.",
    "sources": [
      "CSIR-CSMCRI: Marine Chemicals and Salt Pan Physical Chemistry",
      "Indian Journal of Marine Sciences: Evaporite Dynamics in Tropical Coastal Lagoons",
      "Sangam literature ecological annotations: Kuruntokai 269"
    ],
    "content": """---
slug: concept-solar-halite-crystallization-and-mother-liquor-drainage-dynamics
category: concept
name_en: Solar Halite Crystallization & Mother-Liquor Drainage Dynamics
name_ta: சூரிய வெப்பப் படிகமாதல் மற்றும் கசப்பு உவர்நீர் வடிகால் இயற்பியல்
era: Classical Sangam to Modern Era
thinai: neithal
tags: [halite, crystallization, solar-evaporation, bittern, kasugu, neithal, chemistry]
---

# Solar Halite Crystallization & Mother-Liquor Drainage Dynamics
(சூரிய வெப்பப் படிகமாதல் மற்றும் கசப்பு உவர்நீர் வடிகால் இயற்பியல்)

## 1. Fractional Precipitation in Solar Evaporation
Marine seawater contains approximately 35 grams of dissolved salts per liter. As solar radiation and high laminar sea breezes evaporate the brine, dissolved minerals precipitate in a strict sequence determined by their individual solubility products:
1. **Ferric Oxide & Calcium Carbonate ($CaCO_{3}$)**: Precipitates between 3.5° and 7° Baumé ($^{\circ}	ext{Bé}$).
2. **Gypsum ($CaSO_{4} \cdot 2H_{2}O$)**: Precipitates between 14° and 24.5° $^{\circ}	ext{Bé}$.
3. **Pure Halite ($NaCl$)**: Crystallizes rapidly between **25.5° and 28.5° $^{\circ}	ext{Bé}$**, precipitating dense cubic lattices (*velluppu*).
4. **Bittern Salts ($MgSO_{4}, MgCl_{2}, KCl$)**: Precipitate beyond 29.5° $^{\circ}	ext{Bé}$. These salts are intensely bitter, purgative, and hygroscopic.

## 2. Mother-Liquor (*Kasugu Neer*) Drainage Dynamics
The master salt cultivator's skill (*Uppu Viyapari* / *Umanan*) lay in sensory densitometry:
- Testing the brine between fingertips for viscosity.
- Observing the floating "hopper crystals" forming paper-thin rafts across the water surface.
- Opening the drainage bung (*madai*) at precisely 29° Baumé to flush away the red-tinted bittern liquor (*kasugu*) into outflow ditches before bitter magnesium salts could crystallize upon the halite crust.
"""
  },
  {
    "slug": "artifact-heavy-wheeled-umanar-bullock-cart-and-tarred-salt-transport-sacks",
    "file": "artifact-heavy-wheeled-umanar-bullock-cart-and-tarred-salt-transport-sacks.md",
    "category": "artifact",
    "name_en": "Heavy-Wheeled Umanar Bullock Cart & Tarred Salt Transport Sacks",
    "name_ta": "உமணரின் கனத்த மரச் சக்கர வண்டியும் தார் பூசிய உப்புப் பொதிச் சாக்கும்",
    "era": "Classical Sangam to Medieval Era",
    "year_start": -300,
    "year_end": 1200,
    "thinai": "neithal",
    "summary_en": "Long-distance terrestrial freight conveyance engineered for the coastal-to-hinterland salt trade: massive spoked wooden carts (vandi) fitted with hardened iron hub bushings and grease-lubricated timber axles capable of traversing sandy beaches and scrub plains, carrying woven gunny and palmyra sacks lined with tree resin and vegetable oil tar that shielded bulk halite from monsoon downpours.",
    "summary_ta": "கடற்கரையிலிருந்து உள்நாட்டுக்கு உப்பை ஏற்றிச் சென்ற தொலைதூர வணிக வண்டி; மணல்வெளிகள் மற்றும் கரட்டுப் பாதைகளைக் கடக்க உதவும் கனத்த மரச்சக்கரங்கள் மற்றும் இரும்புப் பூண்கள் கொண்ட எருது வண்டி; மழையில் உப்பு கரையாமல் பாதுகாக்க மரப்பிசின் மற்றும் எண்ணெய் பூசி நீர்புகா வண்ணம் செய்யப்பட்ட பனைநார் உப்புப் பொதிச் சாக்குகள்.",
    "sources": [
      "Perumpanarruppadai lines 50-75: Umanar cart caravans and bullock teams",
      "Purananuru 116: Caravans traversing through bandit-infested arid tracks",
      "Archaeological Studies in South Indian Terrestrial Trade Infrastructure"
    ],
    "content": """---
slug: artifact-heavy-wheeled-umanar-bullock-cart-and-tarred-salt-transport-sacks
category: artifact
name_en: Heavy-Wheeled Umanar Bullock Cart & Tarred Salt Transport Sacks
name_ta: உமணரின் கனத்த மரச் சக்கர வண்டியும் தார் பூசிய உப்புப் பொதிச் சாக்கும்
era: Classical Sangam to Medieval Era
thinai: neithal
tags: [bullock-cart, umanar, vandi, salt-transport, packaging, trade-cart, neithal]
---

# Heavy-Wheeled Umanar Bullock Cart & Tarred Salt Transport Sacks
(உமணரின் கனத்த மரச் சக்கர வண்டியும் தார் பூசிய உப்புப் பொதிச் சாக்கும்)

## 1. Engineering the Heavy Coastal Freight Cart
Traversing the soft maritime dune sands of the Coromandel coast required specialized cart engineering. The Umanar salt cart (*Umanar Vandi*, உமணர் வண்டி) was built without fragile mortise joints, relying on flexible lashed timber frames:
- **Wide Wooden Wheel Felloes (*Aazhi*)**: Extra-wide rim rims carved from dense acacia (*karuvelam*) prevented the wheels from sinking deep into tidal sands.
- **Wrought Iron Tires (*Urukkup-Poon*)**: Red-hot forged iron hoops shrunk over the wooden circumferences protected the timber from flint gravel wear across the Western Ghats passes.
- **Castor-Oil Lubricated Bearings**: Hardened rosewood axles were continuously packed with mutton tallow and castor grease to prevent friction fires during continuous 40 km daily hauls.

## 2. Waterproof Salt Packaging (*Uppup-Pothi*)
Salt is extremely hygroscopic and dissolves rapidly when exposed to tropical rainstorms. 

To safeguard the commodity:
- Sacks were woven from heavy sunn hemp and coated with a warm waterproofing slurry made from boiled palmyra jaggery, crushed dammar resin (*kungiliyam*), and castor oil.
- Carts were covered by curved arched hoods (*vandi-koodu*) made from stitched split bamboo and thick water-repellent palmyra leaf thatch.
"""
  },
  {
    "slug": "institution-ancient-sangam-umanar-salt-merchant-guild-and-caravan-network",
    "file": "institution-ancient-sangam-umanar-salt-merchant-guild-and-caravan-network.md",
    "category": "institution",
    "name_en": "Ancient Sangam Umanar Salt Merchant Guild & Caravan Network",
    "name_ta": "பண்டைய சங்க கால உமணர் வணிகக் கூட்டமைப்பும் வண்டிச் சாத்து வலையமைப்பும்",
    "era": "Classical Sangam to Medieval Era",
    "year_start": -300,
    "year_end": 1200,
    "thinai": "neithal",
    "summary_en": "Trans-peninsular merchant confederacy and traveling mercantile guilds (Umanar / Umana-chaathu) who mobilized organized multi-cart trading expeditions across Tamilakam; transported white marine salt, dried salted fish, and marine pearls into inland farming deltas and montane tribal highlands in exchange for paddy, millets, honey, and precious timber, guarded by armed mercenary bowmen (maravar).",
    "summary_ta": "தமிழ்நாட்டின் கடற்கரைகளையும் மலைநாடுகளையும் இணைத்து மாபெரும் வணிக வண்டித் தொடர்களை (உமணச் சாத்து) இயக்கிய சங்க கால உப்பு வணிகர் கூட்டமைப்பு; வெள்ளை உப்பு, உப்புக் கருவாடு, முத்துக்களை உள்நாட்டுக்குக் கொண்டு சென்று நெல், தினை, தேன் போன்றவற்றுடன் பண்டமாற்று செய்த சமூகப் பொருளாதார வர்த்தகக் கூட்டமைப்பு.",
    "sources": [
      "Akananuru 207 & 295: descriptions of Umana Chaathu caravan camps",
      "K.K. Pillay: Social History of the Tamils (The Salt Makers and Traders)",
      "K.A. Nilakanta Sastri: The Pandyan Kingdom and Trade Guilds"
    ],
    "content": """---
slug: institution-ancient-sangam-umanar-salt-merchant-guild-and-caravan-network
category: institution
name_en: Ancient Sangam Umanar Salt Merchant Guild & Caravan Network
name_ta: பண்டைய சங்க கால உமணர் வணிகக் கூட்டமைப்பும் வண்டிச் சாத்து வலையமைப்பும்
era: Classical Sangam to Medieval Era
thinai: neithal
tags: [umanar, guild, caravan, trade-network, neithal, sangam-trade, chaathu]
---

# Ancient Sangam Umanar Salt Merchant Guild & Caravan Network
(பண்டைய சங்க கால உமணர் வணிகக் கூட்டமைப்பும் வண்டிச் சாத்து வலையமைப்பும்)

## 1. Social Organization & Mobile Encampments
The *Umanar* (உமணர்) formed one of the most vital specialized professional guilds of ancient Tamil society. Their entire family structure was organized around mobile trade expeditions known as *Chaathu* (சாத்து, caravan).

A typical Umana-chaathu caravan comprised:
- **50 to 200 Covered Bullock Carts**: Moving in single file along recognized highway corridors (*Peruvazhi*).
- **Armed Outriders (*Kavalar*)**: Mercenary warriors armed with longbows (*vil*) and broadswords (*koduvaal*) who defended the valuable cargo against highway brigands (*eyinar* and *vedar*) across the arid *Palai* tracts.
- **Camp Logistics**: Scribes, veterinarians (*maattu maruthuvar*), and cooks who established temporary tent cities outside fortified river towns.

## 2. Barter Ratios & Market Settlements
The Umanar operated under recognized customary trade laws:
- In agricultural villages (*Marutham*), they traded by the volume measure *Naazhi*, calling out their wares through street cries.
- In highland forests (*Kurunji*), they traded coastal iodine-rich salt for medicinal roots, wild honey, and aromatic sandalwood logs.
"""
  },
  {
    "slug": "place-marakkanam-ancient-thondai-salt-pan-haven",
    "file": "place-marakkanam-ancient-thondai-salt-pan-haven.md",
    "category": "place",
    "name_en": "Ancient Marakkanam (Eyirpattinam) Salt Pan Haven",
    "name_ta": "பண்டைய மரக்காணம் (எயிற்பட்டினம்) உப்பளப் புவிசார் மையம்",
    "era": "Classical Sangam to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "neithal",
    "summary_en": "Major maritime salt extraction haven and Sangam harbor city (historically Eyirpattinam) situated at coordinates 12.2000° N, 79.9500° E along the coastal backwaters of the Thondaimandalam littoral; characterized by vast hypersaline lagoons, steady coastal trade winds, and high evaporation rates that supported Tamilakam's largest solar salt pans.",
    "summary_ta": "தொண்டைமண்டலக் கடற்கரையில் (12.2000° N, 79.9500° E) உப்பங்கழிகள் சூழ அமைந்துள்ள சங்க காலத் துறைமுக நகரியம் (எயிற்பட்டினம்) மற்றும் வரலாற்றுப் புகழ்மிக்க உப்பள மையம்; நிலையான கடல் காற்று, அதிக சூரிய வெப்பம் மற்றும் பரந்த உவர்நீர் ஏரிகள் கொண்டு பண்டைய தமிழகத்தின் மிகப்பெரிய உப்பு உற்பத்தித் தளமாக விளங்கியது.",
    "sources": [
      "Perumpanarruppadai: poetic depiction of Eyirpattinam (Marakkanam)",
      "Periplus of the Erythraean Sea: Sopatma (identified with Marakkanam)",
      "Archaeological Survey of India Coromandel Coastal Surveys"
    ],
    "content": """---
slug: place-marakkanam-ancient-thondai-salt-pan-haven
category: place
name_en: Ancient Marakkanam (Eyirpattinam) Salt Pan Haven
name_ta: பண்டைய மரக்காணம் (எயிற்பட்டினம்) உப்பளப் புவிசார் மையம்
era: Classical Sangam to Modern Era
thinai: neithal
tags: [marakkanam, eyirpattinam, haven, salt-pan, thondai, neithal, coromandel, gis]
---

# Ancient Marakkanam (Eyirpattinam) Salt Pan Haven
(பண்டைய மரக்காணம் (எயிற்பட்டினம்) உப்பளப் புவிசார் மையம்)

## 1. Geographic Location & Coastal Topography
Marakkanam is situated at latitude 12.2000° N, longitude 79.9500° E on the northern Coromandel coast of Tamil Nadu, about 30 km north of Puducherry. It sits adjacent to the Kaliveli backwater lake and estuarine lagoon system, one of the largest coastal wetlands in peninsular India.

This unique landscape combines:
- **Impervious Subsoil**: Dense clay mudflats that hold brine without subterranean sinkage.
- **Climatic Advantages**: High solar insolance (over 300 sunny days per year) coupled with strong sea breezes (*Thendral* and *Kachaan* winds) that rapidly strip moisture from open water pans.

## 2. Historical & Maritime Stature
Known in Sangam poetry as *Eyirpattinam* and referenced in Greco-Roman records (*Periplus*) as the port of *Sopatma*, the site served as an international maritime trading center where ships loaded salt, textiles, and turtle shell for export to Rome and Southeast Asia.

Massive white salt mounds (*uppuk-kundru*) lining the shore were so brilliant that Sangam poets compared them to distant snowy mountains and heaps of pearls.
"""
  },
  {
    "slug": "text-perumpanarruppadai-and-sangam-marine-salt-pan-topographical-poetry",
    "file": "text-perumpanarruppadai-and-sangam-marine-salt-pan-topographical-poetry.md",
    "category": "text",
    "name_en": "Perumpanarruppadai & Sangam Marine Salt Pan Topographical Poetry",
    "name_ta": "பெரும்பாணாற்றுப்படை மற்றும் சங்க இலக்கிய உப்பள நிலவியல் கவிதைகள்",
    "era": "Classical Sangam Era",
    "year_start": -200,
    "year_end": 300,
    "thinai": "neithal",
    "summary_en": "Classical poetic literature from the Pathuppattu anthology composed by Kadiyalur Uruthirankannanar describing the ruler Thondaiman Ilanthiraiyan and providing detailed eyewitness descriptions of Eyirpattinam (Marakkanam): salt pan irrigation channels, raking implements, the glinting beauty of salt heaps, and the nomadic caravans of the Umanar.",
    "summary_ta": "கடியலூர் உருத்திரங்கண்ணனாரால் பாடப்பட்ட பத்துப்பாட்டு நூல்; தொண்டைமான் இளந்திரையனின் எயிற்பட்டினத்து (மரக்காணம்) உப்பளக் காட்சிகள், உவர்நீர்ப் பாத்திகள், உப்புவாரி கருவிகள், முத்துப்போல் குவித்து வைக்கப்பட்ட வெண் உப்புக் குன்றுகள் மற்றும் உமணர்களின் வண்டிச் சாத்து வாழ்வியலைச் சித்தரிக்கும் அரிய நிலவியல் வரலாற்றுப் பாடல்.",
    "sources": [
      "Perumpanarruppadai (Pathuppattu, U.V. Swaminatha Iyer Edition)",
      "Sangam Classical Poetry Geography and Toponymy Monographs",
      "P.T. Srinivasa Iyengar: History of the Tamils from the Earliest Times"
    ],
    "content": """---
slug: text-perumpanarruppadai-and-sangam-marine-salt-pan-topographical-poetry
category: text
name_en: Perumpanarruppadai & Sangam Marine Salt Pan Topographical Poetry
name_ta: பெரும்பாணாற்றுப்படை மற்றும் சங்க இலக்கிய உப்பள நிலவியல் கவிதைகள்
era: Classical Sangam Era
thinai: neithal
tags: [perumpanarruppadai, sangam-text, poetry, eyirpattinam, salt-pans, literature]
---

# Perumpanarruppadai & Sangam Marine Salt Pan Topographical Poetry
(பெரும்பாணாற்றுப்படை மற்றும் சங்க இலக்கிய உப்பள நிலவியல் கவிதைகள்)

## 1. Eyewitness Geography of Sangam Coastal Industry
*Perumpanarruppadai* (பெரும்பாணாற்றுப்படை), composed by the poet Kadiyalur Uruthirankannanar, is an indispensable primary historical source for reconstructing ancient Indian coastal technology.

In guiding a traveling bard (*Paanan*) toward the capital of King Thondaiman Ilanthiraiyan at Kanchipuram, the poet describes the coastal port of Eyirpattinam with exquisite technical accuracy:
- The blinding glare of salt pans reflecting the midday sun like polished mirrors.
- White salt crystals piled in towering conical heaps resembling heaps of marine conch shells (*valampuri sangu*).
- Salt workers wading through ankle-deep brine, balancing wooden scrapers and draining baskets.

## 2. Linguistic Terminology of the Salt Trade
The poem and related Sangam verses preserve specialized technical terms:
- *Alai* (அளை): Salt pan bed or lagoon.
- *Alavan* / *Alavathiyar* (அளவன் / அளவத்தியர்): Male and female salt pan laborers.
- *Umana-chaathu* (உமணச் சாத்து): Organized long-distance bullock cart merchant caravan.
- *Uppuk-koodu* (உப்புக் கூடு): Elevated conical thatched silo built to protect harvested salt mounds from nocturnal dew and rainfall.
"""
  },
  {
    "slug": "concept-white-salt-for-paddy-barter-economics-and-coastal-livelihoods",
    "file": "concept-white-salt-for-paddy-barter-economics-and-coastal-livelihoods.md",
    "category": "concept",
    "name_en": "White Salt for Paddy Barter Economics & Coastal Livelihoods",
    "name_ta": "நெல்லின் நேர்கல் உப்புப் பண்டமாற்றுப் பொருளியலும் நெய்தல் வாழ்வியலும்",
    "era": "Classical Sangam to Medieval Era",
    "year_start": -300,
    "year_end": 1200,
    "thinai": "neithal",
    "summary_en": "The foundational economic barter parity of ancient Tamil civilization: encapsulated in the celebrated Sangam idiom 'Nellin ner-kal uppe' (salt exchanged at equal volume parity for unhusked paddy); established economic interdependency between coastal fisher-saltmaker communities (Neithal) and inland agrarian delta farmers (Marutham).",
    "summary_ta": "'நெல்லின் நேர்கல் உப்பே' என்ற சங்க காலப் புகழ்பெற்ற சமபண்டமாற்றுப் பொருளியல் கோட்பாடு; கடலோர நெய்தல் உப்பளத் தொழிலாளர்களும், ஆற்றுப்படுகை மருத நில வேளாண் உழவர்களும் ஒரே அளவிலான உப்பையும் நெல்லையும் சரிசமமாகப் பண்டமாற்று செய்து கொண்ட நாகரிகப் பிணைப்பு மற்றும் பொருளியல் சமநிலை.",
    "sources": [
      "Akananuru 140 & Kuruntokai 269: Nellin ner-kal uppe songs",
      "K. Rajan: Early Historic Economy and Society of Tamilakam",
      "Historical Barter Ratios in the Indian Ocean Maritime Rim"
    ],
    "content": """---
slug: concept-white-salt-for-paddy-barter-economics-and-coastal-livelihoods
category: concept
name_en: White Salt for Paddy Barter Economics & Coastal Livelihoods
name_ta: நெல்லின் நேர்கல் உப்புப் பண்டமாற்றுப் பொருளியலும் நெய்தல் வாழ்வியலும்
era: Classical Sangam to Medieval Era
thinai: neithal
tags: [barter, economics, nellin-ner-kal-uppu, salt-trade, paddy, neithal, marutham]
---

# White Salt for Paddy Barter Economics & Coastal Livelihoods
(நெல்லின் நேர்கல் உப்புப் பண்டமாற்றுப் பொருளியலும் நெய்தல் வாழ்வியலும்)

## 1. The Socio-Economic Formula: "Nellin Ner-Kal Uppe"
In Sangam poetry, female salt hawkers (*Umanat-thee*, உமணத்தி) pushed carts or walked through delta agrarian villages calling out:
> *"Nellin ner-kal uppe kollan-ro..."*  
> (Take my pure white salt in equal volumetric exchange for your paddy grain!)

Because salt is a biological necessity for both human survival and cattle nutrition, coastal salt pan owners possessed immense economic leverage. An equal volume of salt was accepted as the equivalent value of an equal volume of staple grain (*Nel*).

## 2. Currency Equivalence & Universal Standard
Before the wide circulation of coinage, salt operated as a universal commodity currency across Tamilakam:
- **High Divisibility**: Measured easily in standard grain measures (*sevadu*, *aazhakku*, *uzhakku*, *naazhi*, *marakkal*).
- **Universal Consumption**: Demanded universally across inland jungles, mountains, and royal cities.
- **Ecological Reciprocity**: Enabled arid coastal *Neithal* populations to secure high-carbohydrate grains, pulses, and spices that could not grow in sandy saline soil.
"""
  },
  {
    "slug": "concept-integrated-sangam-salt-pan-marine-chemical-and-trade-ecology",
    "file": "concept-integrated-sangam-salt-pan-marine-chemical-and-trade-ecology.md",
    "category": "concept",
    "name_en": "Integrated Sangam Salt Pan Marine Chemical & Trade Ecology",
    "name_ta": "ஒருங்கிணைந்த சங்க கால உப்பள வேதியியல் மற்றும் வணிகச் சூழலியல்",
    "era": "Classical Sangam to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "neithal",
    "summary_en": "Holistic civilizational integration connecting tidal lagoon hydraulics, fractional halite crystallization, wood-and-wicker harvest implements, heavy cart transportation, and regional barter economics into a thriving coastal ecosystem.",
    "summary_ta": "உப்பங்கழி நீரியல், பகுதிப் படிகமாதல் வேதியியல், மர உப்புவாரி அறுவடைக் கருவிகள், உமணர்களின் வண்டிச் சாத்து மற்றும் சமபண்டமாற்றுப் பொருளியலை ஒருங்கிணைக்கும் பண்டைய தமிழ் உப்பளச் சூழலியல் கட்டமைப்பு.",
    "sources": [
      "Madras Institute of Development Studies (MIDS) Coastal Agro-Ecology Monographs",
      "UNESCO Traditional Marine Knowledge & Coastal Communities",
      "Tamil University Maritime History Department Series"
    ],
    "content": """---
slug: concept-integrated-sangam-salt-pan-marine-chemical-and-trade-ecology
category: concept
name_en: Integrated Sangam Salt Pan Marine Chemical & Trade Ecology
name_ta: ஒருங்கிணைந்த சங்க கால உப்பள வேதியியல் மற்றும் வணிகச் சூழலியல்
era: Classical Sangam to Modern Era
thinai: neithal
tags: [trade-ecology, salt-pan, synthesis, coastal-ecology, neithal, marine-chemistry]
---

# Integrated Sangam Salt Pan Marine Chemical & Trade Ecology
(ஒருங்கிணைந்த சங்க கால உப்பள வேதியியல் மற்றும் வணிகச் சூழலியல்)

## 1. The Marine-Agrarian Symbiosis
The Tamil salt industry was never an isolated resource extract, but the primary link that tied the oceanic fringe (*Neithal*) to the inland agrarian breadbaskets (*Marutham*) and montane forests (*Kurunji*).

Through seasonal tidal rhythms, solar thermodynamics, and the resilient logistics of the Umanar cart networks, marine mineral wealth was converted directly into food security, fostering a cohesive trans-landscape civilization.
"""
  },
  {
    "slug": "technology-modern-curation-and-solar-salt-pan-preservation-of-marakkanam",
    "file": "technology-modern-curation-and-solar-salt-pan-preservation-of-marakkanam.md",
    "category": "technology",
    "name_en": "Modern Curation & Solar Salt Pan Preservation of Marakkanam",
    "name_ta": "மரக்காண உப்பளங்களின் நவீனப் பாதுகாப்பும் சூரிய உப்பு உற்பத்தி மேலாண்மையும்",
    "era": "Modern Era",
    "year_start": 1950,
    "year_end": 2026,
    "thinai": "neithal",
    "summary_en": "Contemporary industrial, ecological, and heritage management of Marakkanam salt works: integrating high-density polyethylene (HDPE) pan liners, iodization technology, and mechanized skimmers while preserving the traditional estuarine wetland habitat of migratory waterfowl.",
    "summary_ta": "மரக்காணம் உப்பளங்களின் நவீனக் கட்டமைப்பு மேலாண்மை; பாலித்தீன் லைனர் பாத்திகள், அயோடின் செறிவூட்டல் மற்றும் எந்திரமயமாக்கல் முறைகளுடன், வலசை வரும் பறவைகளுக்கான உப்பங்கழிச் சதுப்புநிலச் சூழலியலைப் பாதுகாக்கும் ஒருங்கிணைந்த அணுகுமுறை.",
    "sources": [
      "Tamil Nadu Salt Corporation (TNSC) Operational Reports",
      "Kaliveli Wetland and Estuary Biodiversity Conservation Plan",
      "Ministry of Commerce & Industry: Salt Industry Modernization Directives"
    ],
    "content": """---
slug: technology-modern-curation-and-solar-salt-pan-preservation-of-marakkanam
category: technology
name_en: Modern Curation & Solar Salt Pan Preservation of Marakkanam
name_ta: மரக்காண உப்பளங்களின் நவீனப் பாதுகாப்பும் சூரிய உப்பு உற்பத்தி மேலாண்மையும்
era: Modern Era
thinai: neithal
tags: [modern-curation, marakkanam, salt-industry, kaliveli, wetland, preservation]
---

# Modern Curation & Solar Salt Pan Preservation of Marakkanam
(மரக்காண உப்பளங்களின் நவீனப் பாதுகாப்பும் சூரிய உப்பு உற்பத்தி மேலாண்மையும்)

## 1. Ecological Heritage of the Kaliveli Basin
Marakkanam remains the second-largest salt-producing hub in Tamil Nadu after Thoothukudi. Today, salt cultivation coexists with the newly designated Kaliveli Bird Sanctuary, an essential staging ground along the Central Asian Flyway for thousands of migratory flamingos and shorebirds.

## 2. Modern Technological Adaptations
- **Polymer Pan Liners**: Black high-density polyethylene (HDPE) sheets eliminate clay contact while accelerating thermal solar absorption by up to 20%.
- **Universal Salt Iodization**: Mechanical spray blenders fortify raw halite crystals with potassium iodate ($KIO_{3}$), preventing goiter across millions of consumers.
- **Wetland Preservation**: Regulating brine runoff to protect brackish fish nurseries and mangrove stands.
"""
  }
]

NODES = [
  {
    "slug": "lore-thondai-marine-salt-harvesting-pans",
    "node_type": "tradition",
    "name_en": "Thondaimandalam Marine Salt Harvesting & Pan Tradition",
    "name_ta": "தொண்டைமண்டலக் கடல் உப்பள அறுவடை மரபு",
    "era": "Classical Sangam Era",
    "year_start": -300,
    "year_end": 1200,
    "thinai": "neithal",
    "summary_en": "The ancient maritime salt harvesting tradition of the Thondaimandalam coast centered at Marakkanam (Eyirpattinam), harvesting pure halite via estuarine tidal sluices, solar evaporation beds (paththi), and trans-peninsular bullock-cart trade caravans (Umanar).",
    "summary_ta": "எயிற்பட்டினத்து (மரக்காணம்) உப்பங்கழிகள், சூரிய ஆவியாதல் படிகப் பாத்திகள் மற்றும் உமணர்களின் வண்டிச் சாத்து வணிகம் வாயிலாக வெண் உப்பை விளைவித்து விநியோகித்த தொண்டைமண்டலக் கடல்சார் உப்பள மரபு.",
    "metadata": {
      "haven": "place-marakkanam-ancient-thondai-salt-pan-haven",
      "primary_material": "Marine halite (NaCl), estuarine clay, palmwood implements",
      "merchant_guild": "institution-ancient-sangam-umanar-salt-merchant-guild-and-caravan-network"
    }
  }
]

EDGES = [
  {
    "source_slug": "lore-thondai-marine-salt-harvesting-pans",
    "target_slug": "technology-tiered-tidal-estuary-brine-concentration-and-evaporation-pans",
    "relation_type": "employs_technology",
    "properties": {"infrastructure": "kondam_and_paththi_pans"}
  },
  {
    "source_slug": "lore-thondai-marine-salt-harvesting-pans",
    "target_slug": "artifact-curved-wooden-salt-skimming-rake-uppu-vaari-and-wicker-baskets",
    "relation_type": "utilizes_implement",
    "properties": {"role": "halite_skimming_and_drainage"}
  },
  {
    "source_slug": "lore-thondai-marine-salt-harvesting-pans",
    "target_slug": "concept-solar-halite-crystallization-and-mother-liquor-drainage-dynamics",
    "relation_type": "embodies_concept",
    "properties": {"chemistry": "halite_precipitation_and_bittern_drainage"}
  },
  {
    "source_slug": "lore-thondai-marine-salt-harvesting-pans",
    "target_slug": "artifact-heavy-wheeled-umanar-bullock-cart-and-tarred-salt-transport-sacks",
    "relation_type": "transported_via",
    "properties": {"vehicle": "heavy_wheeled_bullock_cart"}
  },
  {
    "source_slug": "lore-thondai-marine-salt-harvesting-pans",
    "target_slug": "institution-ancient-sangam-umanar-salt-merchant-guild-and-caravan-network",
    "relation_type": "distributed_by",
    "properties": {"guild": "umanar_caravan_confederacy"}
  },
  {
    "source_slug": "lore-thondai-marine-salt-harvesting-pans",
    "target_slug": "place-marakkanam-ancient-thondai-salt-pan-haven",
    "relation_type": "spatial_haven",
    "properties": {"terrain": "neithal_coromandel_estuary"}
  },
  {
    "source_slug": "lore-thondai-marine-salt-harvesting-pans",
    "target_slug": "text-perumpanarruppadai-and-sangam-marine-salt-pan-topographical-poetry",
    "relation_type": "celebrated_in_text",
    "properties": {"genre": "pathuppattu_classical_topography"}
  },
  {
    "source_slug": "lore-thondai-marine-salt-harvesting-pans",
    "target_slug": "concept-white-salt-for-paddy-barter-economics-and-coastal-livelihoods",
    "relation_type": "drives_economy",
    "properties": {"parity": "nellin_ner_kal_uppu_barter"}
  },
  {
    "source_slug": "lore-thondai-marine-salt-harvesting-pans",
    "target_slug": "concept-integrated-sangam-salt-pan-marine-chemical-and-trade-ecology",
    "relation_type": "synthesizes_paradigm",
    "properties": {"domain": "holistic_salt_ecology"}
  },
  {
    "source_slug": "lore-thondai-marine-salt-harvesting-pans",
    "target_slug": "technology-modern-curation-and-solar-salt-pan-preservation-of-marakkanam",
    "relation_type": "modernized_by",
    "properties": {"domain": "hdpe_lining_and_biodiversity_protection"}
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
            "corpus": "marine_salt_pans"
        }
        if d["category"] == "place":
            props["coordinates"] = [12.2, 79.95]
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
    print("=== Harvester Complete for marine_salt_pans! ===")

if __name__ == "__main__":
    main()
