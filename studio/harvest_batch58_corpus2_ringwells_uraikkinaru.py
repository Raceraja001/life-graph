#!/usr/bin/env python3
"""
Harvester: Batch 58 - Terracotta Ring-Wells (Uraikkinaru), Hydraulic Filtration & Urban Drainage Pyrotechnics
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
    "slug": "technology-uraikkinaru-wheel-thrown-flanged-terracotta-ring-fabrication-and-stacking-technology",
    "file": "technology-uraikkinaru-wheel-thrown-flanged-terracotta-ring-fabrication-and-stacking-technology.md",
    "category": "technology",
    "name_en": "Uraikkinaru Wheel-Thrown Flanged Terracotta Ring Fabrication & Stacking Technology",
    "name_ta": "உறைக்கிணறு சக்கரத்தில் வனைந்த விளிம்புடைச் சுடுமண் உறை வளையங்கள் உருவாக்கமும் அடுக்குதல் தொழில்நுட்பமும்",
    "era": "Sangam Era to Early Medieval Era",
    "year_start": -300,
    "year_end": 900,
    "thinai": "marutham",
    "summary_en": "How the uraikkinaru (terracotta ring-well) was made and sunk: wide flanged terracotta rings (urai) 60-100 cm in diameter and 20-45 cm tall, built on a heavy potter's wheel by coil-and-throw then paddle-and-anvil beating, given an inward lip or rebated flange, fired in open clamps and updraught kilns, then lowered one by one into a hand-dug shaft by undercutting (well-sinking), with each flange seating on the ring below to form a self-aligning, sand-backfilled cylinder reaching the shallow alluvial water table.",
    "summary_ta": "உறைக்கிணறு உருவாக்கம்: அறுபது முதல் நூறு செ.மீ. விட்டமுள்ள விளிம்புடைச் சுடுமண் உறைகளைக் கனத்த குயவர் சக்கரத்தில் சுருள்-வனைதல், தட்டுப்பலகை-அடைகல் அடித்தல் மூலம் செய்து, சூளையில் சுட்டு, கிணற்றுக் குழிக்குள் அடியைத் தோண்டிக் கீழிறக்கி, ஒவ்வொரு உறையின் விளிம்பும் கீழ் உறையில் அமரும்படி அடுக்கி, மணல் நிரப்பிய நிலையான உருளையாக நிலத்தடி நீர்மட்டம் வரை இறக்கும் தொழில்நுட்பம்.",
    "sources": [
      "Pattinappalai (uraikkinarru-p-puraccheri, Kaveripattinam)",
      "Keezhadi Excavation Reports, Tamil Nadu State Department of Archaeology (2017-2023)",
      "Wheeler, Ghosh & Deva, Arikamedu (Ancient India 2, 1946)",
      "Indian Archaeology - A Review, Kaveripattinam and Uraiyur seasons"
    ],
    "content": "---\nslug: technology-uraikkinaru-wheel-thrown-flanged-terracotta-ring-fabrication-and-stacking-technology\ncategory: technology\nname_en: Uraikkinaru Wheel-Thrown Flanged Terracotta Ring Fabrication & Stacking Technology\nname_ta: உறைக்கிணறு சக்கரத்தில் வனைந்த விளிம்புடைச் சுடுமண் உறை வளையங்கள் உருவாக்கமும் அடுக்குதல் தொழில்நுட்பமும்\nera: Sangam Era to Early Medieval Era\nyear_start: -300\nyear_end: 900\nthinai: marutham\nsummary_en: How the uraikkinaru (terracotta ring-well) was made and sunk: wide flanged terracotta rings (urai) 60-100 cm in diameter and 20-45 cm tall, built on a heavy potter's wheel by coil-and-throw then paddle-and-anvil beating, given an inward lip or rebated flange, fired in open clamps and updraught kilns, then lowered one by one into a hand-dug shaft by undercutting (well-sinking), with each flange seating on the ring below to form a self-aligning, sand-backfilled cylinder reaching the shallow alluvial water table.\nsummary_ta: உறைக்கிணறு உருவாக்கம்: அறுபது முதல் நூறு செ.மீ. விட்டமுள்ள விளிம்புடைச் சுடுமண் உறைகளைக் கனத்த குயவர் சக்கரத்தில் சுருள்-வனைதல், தட்டுப்பலகை-அடைகல் அடித்தல் மூலம் செய்து, சூளையில் சுட்டு, கிணற்றுக் குழிக்குள் அடியைத் தோண்டிக் கீழிறக்கி, ஒவ்வொரு உறையின் விளிம்பும் கீழ் உறையில் அமரும்படி அடுக்கி, மணல் நிரப்பிய நிலையான உருளையாக நிலத்தடி நீர்மட்டம் வரை இறக்கும் தொழில்நுட்பம்.\nsources:\n  - Pattinappalai (uraikkinarru-p-puraccheri, Kaveripattinam)\n  - Keezhadi Excavation Reports, Tamil Nadu State Department of Archaeology (2017-2023)\n  - Wheeler, Ghosh & Deva, Arikamedu (Ancient India 2, 1946)\n  - Indian Archaeology - A Review, Kaveripattinam and Uraiyur seasons\n---\n\n# Uraikkinaru Wheel-Thrown Flanged Terracotta Ring Fabrication & Stacking Technology\n\nThe *uraikkinaru* (உறைக்கிணறு, 'ring-well', from *urai*, a sleeve or casing ring) is the signature water structure of early historic Tamil towns. Stacked terracotta rings line a narrow shaft dug into soft alluvium, so a household or a street can reach the shallow water table without the shaft walls collapsing. Ring-wells have been excavated at **Keezhadi** (Sivagangai), **Arikamedu** (Puducherry), **Uraiyur** (Tiruchirappalli) and **Kaveripattinam / Poompuhar**. The Kaveripattinam suburb is remembered in Pattinappalai as the *uraikkinarru-p-puraccheri*, 'the outer quarter of ring-wells'.\n\n### 1. Ring Geometry (Measured Ranges)\n- **Diameter:** typically 60–100 cm internal. Narrower 40–55 cm rings occur in soak-pits and latrine pits. Wider rings over 1 m are rare because they are hard to fire without cracking.\n- **Height per ring:** 20–45 cm. **Wall thickness:** 2.5–5 cm, often thicker (5–7 cm) at the flange.\n- **Flange / lip:** the upper or lower rim is thickened into an **inward-turned collar or a rebated (stepped) flange** about 3–6 cm wide, so the next ring seats into or onto it like a spigot-and-socket joint.\n- **Stack depth:** excavated stacks run from 5–6 rings to over 20 rings, i.e. 2–7 m, set by the depth to the dry-season water table in each locality.\n\n### 2. Fabrication on the Heavy Wheel\n1. **Clay preparation:** levigated alluvial clay from tank beds and riverbanks is mixed with **rice husk, chaff or dung (organic temper)** and fine river sand, then trodden and wedged.\n2. **Coil-and-throw:** on a heavy, slow-spinning stone or timber flywheel, the potter lays thick coils and draws them up into a short, wide cylinder. Rings this large are too heavy to throw from one lump.\n3. **Paddle-and-anvil beating:** once leather-hard, the wall is beaten with a **timber tamping paddle (*thattu-palagai*) against a stone or terracotta anvil (*adaikal*)** held inside. This compacts the clay, aligns the platy clay particles parallel to the surface and closes voids, which raises fired strength.\n4. **Flange forming:** the rim is folded and thickened by hand, then trued with a wet cloth and a template stick while the wheel turns slowly.\n5. **Surface finishing:** rings may carry finger-tip impressions, cord or mat impressions, or incised bands. These patterns increase friction against backfill and serve as potter's marks.\n6. **Slow drying** in shade for 2–4 weeks, turned periodically, to avoid differential shrinkage and S-cracks.\n\n### 3. Firing\n- Rings are fired in **open clamps** (stacked with dung cakes, straw and wood under a sherd-and-mud cover) or in **updraught kilns**, reaching about **700–900 °C**.\n- Clamp firing gives a red-to-buff oxidised exterior with a grey/black core, the 'sandwich' section seen in thin-sections of Keezhadi and Arikamedu rings. This is the signature of short soaking time with organic temper burning out.\n\n### 4. Sinking and Stacking (Well-Sinking by Undercutting)\n- **Undercutting method:** the first ring is laid on the ground at the well site and a worker inside digs out soil beneath its edge. The ring sinks under its own weight and the weight of rings added above it. Ring after ring is added at the top while excavation continues at the bottom, so the shaft is always cased.\n- **Open-pit method:** in firm soil, a pit is dug first and rings are lowered down with ropes from a timber tripod, then the annulus between rings and pit wall is **backfilled with sand, sherds and rammed earth**.\n- **Self-aligning joints:** because each flange seats into the ring below, the column stays plumb and resists lateral shifting even when the soil is wet.\n- **Base:** the lowest ring sits on a bed of coarse sand or a sherd pavement in the aquifer, so water rises through the base without carrying fine silt into the shaft.\n- Some excavated stacks combine rings of different diameters, showing that wells were deepened, repaired or re-cased over generations.\n"
  },
  {
    "slug": "technology-multi-stage-percolation-sand-charcoal-pottery-sherd-filtration-and-aquifer-recharge-technology",
    "file": "technology-multi-stage-percolation-sand-charcoal-pottery-sherd-filtration-and-aquifer-recharge-technology.md",
    "category": "technology",
    "name_en": "Multi-Stage Percolation Sand-Charcoal-Pottery-Sherd Filtration & Aquifer Recharge Technology",
    "name_ta": "பலநிலை ஊடுருவல் மணல்-கரி-ஓட்டுச்சில் வடிகட்டலும் நிலத்தடி நீர் மீள்நிரப்புத் தொழில்நுட்பமும்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "The graded-media filtration logic of ring-wells and soak-pits: a coarse layer of broken pottery sherds and brickbats, then gravel, then coarse and fine river sand, with interbedded wood charcoal, packed around and under terracotta rings so that seepage percolates downward through decreasing grain sizes, trapping silt, adsorbing organic taint on charcoal and building a biologically active schmutzdecke layer, while soak-pits return monsoon runoff and greywater to the shallow aquifer.",
    "summary_ta": "உறைக்கிணறு மற்றும் உறிஞ்சுக்குழிகளின் படிநிலை வடிகட்டல்: உடைந்த ஓட்டுச்சில்கள், செங்கல் துண்டுகள், சரளைக்கல், பரும மணல், நுண்மணல், இடையே மரக்கரி அடுக்குகளைச் சுடுமண் உறைகளைச் சுற்றியும் அடியிலும் நிரப்பி, நீர் கீழ்நோக்கி ஊடுருவும்போது வண்டல் தேங்கவும் கரியில் மாசு உறிஞ்சப்படவும், மழைநீரும் கழிவுநீரும் நிலத்தடி நீர்ப்படுகைக்கு மீளவும் செய்யும் தொழில்நுட்பம்.",
    "sources": [
      "Keezhadi Excavation Reports, Tamil Nadu State Department of Archaeology",
      "Begley et al., The Ancient Port of Arikamedu (1996, 2004)",
      "Huisman & Wood, Slow Sand Filtration (WHO, 1974)",
      "Sushruta Samhita, Sutrasthana 45 (water purification with sand, charcoal and stones)"
    ],
    "content": "---\nslug: technology-multi-stage-percolation-sand-charcoal-pottery-sherd-filtration-and-aquifer-recharge-technology\ncategory: technology\nname_en: Multi-Stage Percolation Sand-Charcoal-Pottery-Sherd Filtration & Aquifer Recharge Technology\nname_ta: பலநிலை ஊடுருவல் மணல்-கரி-ஓட்டுச்சில் வடிகட்டலும் நிலத்தடி நீர் மீள்நிரப்புத் தொழில்நுட்பமும்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: marutham\nsummary_en: The graded-media filtration logic of ring-wells and soak-pits: a coarse layer of broken pottery sherds and brickbats, then gravel, then coarse and fine river sand, with interbedded wood charcoal, packed around and under terracotta rings so that seepage percolates downward through decreasing grain sizes, trapping silt, adsorbing organic taint on charcoal and building a biologically active schmutzdecke layer, while soak-pits return monsoon runoff and greywater to the shallow aquifer.\nsummary_ta: உறைக்கிணறு மற்றும் உறிஞ்சுக்குழிகளின் படிநிலை வடிகட்டல்: உடைந்த ஓட்டுச்சில்கள், செங்கல் துண்டுகள், சரளைக்கல், பரும மணல், நுண்மணல், இடையே மரக்கரி அடுக்குகளைச் சுடுமண் உறைகளைச் சுற்றியும் அடியிலும் நிரப்பி, நீர் கீழ்நோக்கி ஊடுருவும்போது வண்டல் தேங்கவும் கரியில் மாசு உறிஞ்சப்படவும், மழைநீரும் கழிவுநீரும் நிலத்தடி நீர்ப்படுகைக்கு மீளவும் செய்யும் தொழில்நுட்பம்.\nsources:\n  - Keezhadi Excavation Reports, Tamil Nadu State Department of Archaeology\n  - Begley et al., The Ancient Port of Arikamedu (1996, 2004)\n  - Huisman & Wood, Slow Sand Filtration (WHO, 1974)\n  - Sushruta Samhita, Sutrasthana 45 (water purification with sand, charcoal and stones)\n---\n\n# Multi-Stage Percolation Sand-Charcoal-Pottery-Sherd Filtration & Aquifer Recharge Technology\n\nRing-wells and soak-pits were more than holes lined with pottery. The material packed around and beneath the rings acted as a **graded percolation filter**. Excavated sections at Keezhadi and Arikamedu show sherd-packed and sand-filled annuli around rings and sherd beds at their bases. The engineering principle is the same one later formalised as **slow sand filtration**: pass water slowly through progressively finer granular media.\n\n### 1. The Layered Filter Stack (Top to Bottom of the Annulus / Base)\n| Layer | Material | Typical grain / piece size | Function |\n|---|---|---|---|\n| 1 | Broken pottery sherds, brickbats | 2–10 cm | Spreads inflow, prevents scouring, supports upper layers |\n| 2 | Gravel / laterite pebbles | 5–20 mm | Coarse straining of leaves, grit |\n| 3 | Coarse river sand | 0.5–2 mm | Mechanical straining of suspended silt |\n| 4 | Wood charcoal (interbedded lenses) | 1–10 mm | Adsorbs organic taint, colour and odour |\n| 5 | Fine river sand | 0.15–0.35 mm | Fine straining and biological filtration |\n| 6 | Sherd / coarse-sand base pavement | — | Lets aquifer water rise into the shaft without fines |\n\n- For **inflow filtration** (runoff entering a soak-pit), water meets coarse media first and fine media last. For **upward entry into a drinking well**, the coarse base pavement keeps fine aquifer silt from piping into the shaft.\n\n### 2. Granulometry: Why Grading Works\n- The key design numbers in modern slow-sand practice are an **effective size (d10) of 0.15–0.35 mm** and a **uniformity coefficient (d60/d10) under 3**. River sands sorted by the Kaveri and Vaigai fall naturally in this range.\n- **Terzaghi filter rule:** a filter layer must be coarse enough to drain freely but fine enough that the finer soil next to it cannot wash through (d15 filter < 4–5 × d85 of the protected soil). Sherd → gravel → sand grading meets this step by step, so no layer migrates into the next.\n- Slow percolation rates of roughly **0.1–0.3 m/h** let particles settle and contact grain surfaces.\n\n### 3. Charcoal Adsorption\n- Wood charcoal from hearths and kilns has a large internal pore surface, partly activated by the high-temperature, low-oxygen conditions of clamp firing.\n- It adsorbs tannins, humic colour, sulphide odour and some organic contaminants. Classical Indian medical texts (Sushruta Samhita) prescribe purifying water with **sand, charcoal (*angara*), heated stones and the *kataka* (clearing-nut) seed**, showing the practice was known in South Asian water lore.\n\n### 4. The Biological Layer (Schmutzdecke)\n- In a slow sand bed, a thin biofilm of bacteria, algae and protozoa forms on the top few centimetres. This *schmutzdecke* ('dirt layer') consumes pathogens and organic matter. Its formation explains why wells and soak-pits that were 'aged' gave better water than new ones.\n\n### 5. Aquifer Recharge\n- In Keezhadi-type towns sited on Vaigai alluvium, **soak-pits and ring-well annuli recharged the shallow unconfined aquifer** with monsoon runoff and household greywater after filtering.\n- Recharge raised local water tables between the north-east monsoon and the dry season, which is why clusters of ring-wells and soak-pits occur together within single habitation blocks.\n- Risk: drinking ring-wells placed too close to soak-pits could short-circuit the filter. Excavated layouts suggest people kept the two apart, although the exact separation distances are not documented.\n"
  },
  {
    "slug": "concept-terracotta-flange-interlocking-mechanics-and-subsoil-hydrostatic-pressure-distribution",
    "file": "concept-terracotta-flange-interlocking-mechanics-and-subsoil-hydrostatic-pressure-distribution.md",
    "category": "concept",
    "name_en": "Terracotta Flange Interlocking Mechanics & Subsoil Hydrostatic Pressure Distribution",
    "name_ta": "சுடுமண் விளிம்புப் பிணைப்பு இயக்கவியலும் நிலத்தடி நீர்நிலை அழுத்தப் பரவலும்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Structural mechanics of a stacked terracotta ring-well: lateral earth pressure from saturated alluvium (Rankine active coefficient Ka, K0 at rest) plus pore-water hydrostatic pressure acting on a thin cylindrical shell, converted by ring geometry into uniform hoop compression that fired clay resists well, with interlocking spigot-and-socket flanges transferring shear between rings, preventing differential slip and keeping the column plumb under asymmetric soil thrust and arching.",
    "summary_ta": "அடுக்கிய சுடுமண் உறைக்கிணற்றின் கட்டமைப்பு இயக்கவியல்: நனைந்த வண்டல் மண்ணின் பக்கவாட்டு மண் அழுத்தமும் நுண்துளை நீர் அழுத்தமும் மெல்லிய உருளை ஓட்டின் மீது செயல்படுவதும், வளைய வடிவம் அதைச் சுடுமண் தாங்கும் சீரான சுற்றழுத்தமாக மாற்றுவதும், விளிம்புப் பிணைப்பு உறைகளுக்கிடையே வெட்டுவிசையைக் கடத்தி நழுவலைத் தடுப்பதும்.",
    "sources": [
      "Terzaghi, Theoretical Soil Mechanics (1943)",
      "Rankine, On the Stability of Loose Earth (1857)",
      "Timoshenko & Woinowsky-Krieger, Theory of Plates and Shells",
      "Keezhadi Excavation Reports, Tamil Nadu State Department of Archaeology"
    ],
    "content": "---\nslug: concept-terracotta-flange-interlocking-mechanics-and-subsoil-hydrostatic-pressure-distribution\ncategory: concept\nname_en: Terracotta Flange Interlocking Mechanics & Subsoil Hydrostatic Pressure Distribution\nname_ta: சுடுமண் விளிம்புப் பிணைப்பு இயக்கவியலும் நிலத்தடி நீர்நிலை அழுத்தப் பரவலும்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: marutham\nsummary_en: Structural mechanics of a stacked terracotta ring-well: lateral earth pressure from saturated alluvium (Rankine active coefficient Ka, K0 at rest) plus pore-water hydrostatic pressure acting on a thin cylindrical shell, converted by ring geometry into uniform hoop compression that fired clay resists well, with interlocking spigot-and-socket flanges transferring shear between rings, preventing differential slip and keeping the column plumb under asymmetric soil thrust and arching.\nsummary_ta: அடுக்கிய சுடுமண் உறைக்கிணற்றின் கட்டமைப்பு இயக்கவியல்: நனைந்த வண்டல் மண்ணின் பக்கவாட்டு மண் அழுத்தமும் நுண்துளை நீர் அழுத்தமும் மெல்லிய உருளை ஓட்டின் மீது செயல்படுவதும், வளைய வடிவம் அதைச் சுடுமண் தாங்கும் சீரான சுற்றழுத்தமாக மாற்றுவதும், விளிம்புப் பிணைப்பு உறைகளுக்கிடையே வெட்டுவிசையைக் கடத்தி நழுவலைத் தடுப்பதும்.\nsources:\n  - Terzaghi, Theoretical Soil Mechanics (1943)\n  - Rankine, On the Stability of Loose Earth (1857)\n  - Timoshenko & Woinowsky-Krieger, Theory of Plates and Shells\n  - Keezhadi Excavation Reports, Tamil Nadu State Department of Archaeology\n---\n\n# Terracotta Flange Interlocking Mechanics & Subsoil Hydrostatic Pressure Distribution\n\nA terracotta ring-well is a **buried thin-walled cylindrical shell** loaded from outside by soil and water. It survives two thousand years in waterlogged alluvium because its shape turns soil thrust into the kind of stress fired clay handles best: **compression**. The flanges then lock the separate rings into one column.\n\n### 1. Loads on the Shell\n- **Lateral earth pressure:** at depth *z*, the horizontal effective stress is σ'h = K · γ' · z, where γ' is the submerged unit weight of the soil (about 8–10 kN/m³ below the water table) and K is the earth-pressure coefficient.\n  - **At-rest K₀ ≈ 1 − sin φ'** ≈ 0.4–0.5 for loose to medium alluvial sand (φ' ≈ 30–35°).\n  - **Rankine active Ka = tan²(45° − φ'/2)** ≈ 0.27–0.33, reached once the soil yields slightly toward the shaft.\n- **Hydrostatic pore-water pressure:** u = γw · (z − zw), about 10 kPa per metre below the water table. When the well is bailed down, the inside water level drops while the outside stays high, and the **net inward water pressure** is added to the soil pressure.\n- **Arching:** in a circular shaft, soil arches horizontally around the ring. Pressures on a cylinder are therefore lower than on a flat wall of the same depth. This is why thin rings 3–5 cm thick can stand at 5–7 m depth.\n\n### 2. Hoop Compression: Why the Ring Shape Wins\n- For uniform external pressure *p* on a ring of radius *r* and wall thickness *t*, the **hoop (circumferential) compressive stress is σθ = p·r / t**.\n- Example: p = 40 kPa at 5 m, r = 0.4 m, t = 0.04 m gives σθ ≈ 0.4 MPa. Well-fired terracotta has a compressive strength of roughly **10–40 MPa**, so the safety margin is large.\n- Fired clay is weak in **tension** (roughly 1–3 MPa) and in **bending**. A flat panel under the same pressure would bend and crack. A circle carries the load as pure compression as long as the pressure is fairly even.\n- **Buckling** of very thin shells under external pressure scales with E·(t/r)³. A thickness-to-radius ratio of about 1:10 keeps rings well clear of buckling.\n\n### 3. Asymmetric Thrust and the Role of the Flange\n- Real soil pressure is not perfectly uniform. Uneven backfill, a nearby trench, or a heavy wall foundation pushes harder from one side and creates **bending moments and lateral shear** at each ring joint.\n- **Spigot-and-socket / rebated flange interlock:** the stepped rim of each ring nests into the one below, so lateral shear is carried by bearing across the flange step, not just by friction. This prevents **differential slip** that would open a joint and let fine sand pipe into the well.\n- The vertical weight of the rings above adds **normal force across each joint**, which increases frictional resistance (μ·N, with μ ≈ 0.5–0.7 for rough terracotta). Deeper joints are therefore more stable.\n- A flanged stack behaves like a **segmented column with hinge-like joints**. It can tilt a little and seat itself again without breaking, which explains the slightly curved but intact stacks seen in some excavation sections.\n\n### 4. Flotation and Uplift\n- An empty shaft below the water table feels upward water pressure on its base. Ring weight, side friction and the sherd-sand base prevent the lowest rings from 'floating' or being lifted out of line by monsoon water-table rise.\n\n### 5. Failure Modes Observed Archaeologically\n- Cracked or collapsed upper rings near the surface, where loads are uneven and freeze-thaw is absent but wetting-drying cycles are strongest.\n- Displaced rings next to later pits that removed side support.\n- Intact lower stacks in saturated, uniform alluvium: the regime where hoop compression and flange locking work best.\n"
  },
  {
    "slug": "concept-sangam-urban-hydraulic-sanitation-keezhadi-and-arikamedu-soak-pit-drainage-engineering",
    "file": "concept-sangam-urban-hydraulic-sanitation-keezhadi-and-arikamedu-soak-pit-drainage-engineering.md",
    "category": "concept",
    "name_en": "Sangam Urban Hydraulic Sanitation: Keezhadi & Arikamedu Soak-Pit Drainage Engineering",
    "name_ta": "சங்ககால நகர நீரியல் சுகாதாரம்: கீழடி மற்றும் அரிக்கமேடு உறிஞ்சுக்குழி வடிகால் பொறியியல்",
    "era": "Sangam Era",
    "year_start": -600,
    "year_end": 300,
    "thinai": "marutham",
    "summary_en": "Urban sanitation design of early historic Tamil towns: at Keezhadi, brick-lined channels, interlocking terracotta pipe drains with collared joints, closed and open drains leading to terracotta-ring soak-pits, and brick tank structures; at Arikamedu, brick-lined drains, ring-well and soak-jar features beside the Ariyankuppam river; the soak-pit as an on-site greywater disposal and infiltration unit separating drinking ring-wells from wastewater in dense habitation.",
    "summary_ta": "தொடக்க வரலாற்றுக்காலத் தமிழ் நகரங்களின் சுகாதார வடிவமைப்பு: கீழடியில் செங்கல் வாய்க்கால்கள், கழுத்துப்பட்டையுடன் பிணையும் சுடுமண் குழாய் வடிகால்கள், சுடுமண் உறை உறிஞ்சுக்குழிகள்; அரிக்கமேட்டில் செங்கல் வடிகால்கள், உறைக்கிணறுகள்; குடிநீர்க் கிணறுகளையும் கழிவுநீரையும் பிரித்த உறிஞ்சுக்குழி நெறி.",
    "sources": [
      "Keezhadi: An Urban Settlement of Sangam Age on the Banks of River Vaigai, Tamil Nadu State Department of Archaeology (2019)",
      "Amarnath Ramakrishna, ASI Keezhadi Excavation Reports (2015-2017)",
      "Wheeler, Ghosh & Deva, Arikamedu (Ancient India 2, 1946)",
      "Begley et al., The Ancient Port of Arikamedu (1996, 2004)"
    ],
    "content": "---\nslug: concept-sangam-urban-hydraulic-sanitation-keezhadi-and-arikamedu-soak-pit-drainage-engineering\ncategory: concept\nname_en: Sangam Urban Hydraulic Sanitation: Keezhadi & Arikamedu Soak-Pit Drainage Engineering\nname_ta: சங்ககால நகர நீரியல் சுகாதாரம்: கீழடி மற்றும் அரிக்கமேடு உறிஞ்சுக்குழி வடிகால் பொறியியல்\nera: Sangam Era\nyear_start: -600\nyear_end: 300\nthinai: marutham\nsummary_en: Urban sanitation design of early historic Tamil towns: at Keezhadi, brick-lined channels, interlocking terracotta pipe drains with collared joints, closed and open drains leading to terracotta-ring soak-pits, and brick tank structures; at Arikamedu, brick-lined drains, ring-well and soak-jar features beside the Ariyankuppam river; the soak-pit as an on-site greywater disposal and infiltration unit separating drinking ring-wells from wastewater in dense habitation.\nsummary_ta: தொடக்க வரலாற்றுக்காலத் தமிழ் நகரங்களின் சுகாதார வடிவமைப்பு: கீழடியில் செங்கல் வாய்க்கால்கள், கழுத்துப்பட்டையுடன் பிணையும் சுடுமண் குழாய் வடிகால்கள், சுடுமண் உறை உறிஞ்சுக்குழிகள்; அரிக்கமேட்டில் செங்கல் வடிகால்கள், உறைக்கிணறுகள்; குடிநீர்க் கிணறுகளையும் கழிவுநீரையும் பிரித்த உறிஞ்சுக்குழி நெறி.\nsources:\n  - Keezhadi: An Urban Settlement of Sangam Age on the Banks of River Vaigai, Tamil Nadu State Department of Archaeology (2019)\n  - Amarnath Ramakrishna, ASI Keezhadi Excavation Reports (2015-2017)\n  - Wheeler, Ghosh & Deva, Arikamedu (Ancient India 2, 1946)\n  - Begley et al., The Ancient Port of Arikamedu (1996, 2004)\n---\n\n# Sangam Urban Hydraulic Sanitation: Keezhadi & Arikamedu Soak-Pit Drainage Engineering\n\nThe excavations at **Keezhadi** (Sivagangai district, on the Vaigai) and **Arikamedu** (on the Ariyankuppam estuary near Puducherry) show that early historic Tamil towns managed water at street and household scale. They combined **drinking ring-wells, brick and terracotta drains, and terracotta-ring soak-pits** in one urban system.\n\n### 1. Keezhadi: An Urban Drainage Assemblage\n- **Brick structures and channels:** burnt-brick walls and floors with **brick-lined drains**, some with a lime-plastered bed, run between structures. Bricks follow a large early-historic module, roughly 1:2:6 in proportion to about 1:4:6, depending on phase.\n- **Terracotta pipe drains:** cylindrical terracotta pipes laid end to end, each with a narrow **spigot fitting into the collared socket** of the next, so the line forms a continuous, self-aligning conduit. Some lines step down in a series of joined pipes to keep a steady gradient.\n- **Open and closed drains:** open channels for roof and courtyard runoff, and closed pipe lines where wastewater ran under floors or walkways.\n- **Ring-wells and soak-pits:** stacked terracotta rings occur both as wells and as soak-pits. Soak-pit rings are often perforated or sit on a bed of sherds and sand.\n- Keezhadi's charcoal dates from the State Department's excavations reach the **6th century BCE**, which puts this urban water culture firmly in the early historic period.\n\n### 2. Arikamedu: Port Town Sanitation\n- Wheeler's 1945 excavation and Begley's later seasons exposed a **northern sector with brick-lined tanks and channels** (often read as dyeing or washing vats) and a **southern residential and warehouse sector**.\n- Brick drains, ring-wells and large **soakage jars** (big jars sunk into the ground, sometimes perforated or bottomless) disposed of household water close to the river bank, where the water table is very shallow.\n- The port setting, with high groundwater and sandy soil, favoured **many small infiltration units** instead of long drains to the river.\n\n### 3. The Soak-Pit as an Engineering Unit\n- **Function:** a buried, open-bottomed, ring-lined chamber that receives greywater and lets it seep into the surrounding soil through the base and the joints between rings.\n- **Design features:** rings stacked dry (no mortar) so joints stay permeable; a sherd/gravel/sand base and annulus to filter (see the multi-stage percolation filter dossier); a cover of slabs or sherds.\n- **Capacity logic:** infiltration area = base area + wetted side area. A 0.8 m ring stacked 2 m deep gives roughly 5–6 m² of infiltration surface, enough for one household's greywater in sandy alluvium.\n- **Hygiene separation:** by disposing of waste water locally and underground, soak-pits keep streets dry and keep wastewater out of open drinking sources. Wells and pits in the same compound are kept apart rather than mixed.\n\n### 4. Comparative Note\n- Indus cities (Mohenjo-daro, Harappa) used covered brick street drains and soak-jars. Early historic Gangetic towns (e.g. Kaushambi, Rajghat) used ring-wells and soak-pits widely. The **Keezhadi–Arikamedu assemblage places Tamilakam within this wider South Asian urban sanitation tradition**, with local preference for terracotta rings and pipes made by the Kuyavar.\n"
  },
  {
    "slug": "concept-alluvial-clay-mineralogy-organic-temper-pyrotechnics-and-water-leaching-resistance",
    "file": "concept-alluvial-clay-mineralogy-organic-temper-pyrotechnics-and-water-leaching-resistance.md",
    "category": "concept",
    "name_en": "Alluvial Clay Mineralogy, Organic Temper Pyrotechnics & Water-Leaching Resistance",
    "name_ta": "வண்டல் களிமண் கனிமவியல், கரிமக் கலவை சுடுதல் நுட்பம் மற்றும் நீர்க்கரைவு எதிர்ப்பு",
    "era": "Sangam Era to Modern Era",
    "year_start": -600,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Ceramic science behind long-lived well rings: kaolinite, illite and smectite clays of Vaigai and Kaveri alluvium, dehydroxylation of kaolinite to metakaolin near 450-600 C, calcite decomposition above 700 C, incipient vitrification and sintering at 850-950 C, rice-husk organic temper burning out to leave porosity and amorphous silica, black-core reducing firing atmospheres, and why underfired or lime-spalling rings leach, rehydrate and crumble in groundwater while properly fired terracotta resists water leaching.",
    "summary_ta": "நீண்டகாலம் நிலைக்கும் உறைகளின் பீங்கான் அறிவியல்: வைகை, காவிரி வண்டலின் கயோலினைட், இலைட், ஸ்மெக்டைட் களிமண், 450-600 பாகையில் நீர்நீக்கம், 700 பாகைக்கு மேல் சுண்ணாம்புச் சிதைவு, 850-950 பாகையில் கண்ணாடியாதல், நெல் உமி எரிந்து துளை விடுதல், கருப்பு உள்ளகம், குறைவாகச் சுட்ட உறைகள் நிலத்தடி நீரில் கரைந்து நொறுங்குவது.",
    "sources": [
      "Rice, Pottery Analysis: A Sourcebook (2nd ed., 2015)",
      "Rye, Pottery Technology: Principles and Reconstruction (1981)",
      "Grim, Clay Mineralogy (1968)",
      "Archaeometric studies of Keezhadi and Arikamedu ceramics (XRD, petrography)"
    ],
    "content": "---\nslug: concept-alluvial-clay-mineralogy-organic-temper-pyrotechnics-and-water-leaching-resistance\ncategory: concept\nname_en: Alluvial Clay Mineralogy, Organic Temper Pyrotechnics & Water-Leaching Resistance\nname_ta: வண்டல் களிமண் கனிமவியல், கரிமக் கலவை சுடுதல் நுட்பம் மற்றும் நீர்க்கரைவு எதிர்ப்பு\nera: Sangam Era to Modern Era\nyear_start: -600\nyear_end: 2026\nthinai: marutham\nsummary_en: Ceramic science behind long-lived well rings: kaolinite, illite and smectite clays of Vaigai and Kaveri alluvium, dehydroxylation of kaolinite to metakaolin near 450-600 C, calcite decomposition above 700 C, incipient vitrification and sintering at 850-950 C, rice-husk organic temper burning out to leave porosity and amorphous silica, black-core reducing firing atmospheres, and why underfired or lime-spalling rings leach, rehydrate and crumble in groundwater while properly fired terracotta resists water leaching.\nsummary_ta: நீண்டகாலம் நிலைக்கும் உறைகளின் பீங்கான் அறிவியல்: வைகை, காவிரி வண்டலின் கயோலினைட், இலைட், ஸ்மெக்டைட் களிமண், 450-600 பாகையில் நீர்நீக்கம், 700 பாகைக்கு மேல் சுண்ணாம்புச் சிதைவு, 850-950 பாகையில் கண்ணாடியாதல், நெல் உமி எரிந்து துளை விடுதல், கருப்பு உள்ளகம், குறைவாகச் சுட்ட உறைகள் நிலத்தடி நீரில் கரைந்து நொறுங்குவது.\nsources:\n  - Rice, Pottery Analysis: A Sourcebook (2nd ed., 2015)\n  - Rye, Pottery Technology: Principles and Reconstruction (1981)\n  - Grim, Clay Mineralogy (1968)\n  - Archaeometric studies of Keezhadi and Arikamedu ceramics (XRD, petrography)\n---\n\n# Alluvial Clay Mineralogy, Organic Temper Pyrotechnics & Water-Leaching Resistance\n\nA well ring sits for centuries in wet ground, often in slightly alkaline, salt-bearing groundwater. Whether it lasts or crumbles depends on **clay mineralogy, temper and firing history**. The Kuyavar learned by trial which tank-bed clays, which tempers and which fires gave durable rings. Ceramic science explains why their rules worked.\n\n### 1. Clay Mineralogy of Tamil Alluvium\n- **Kaolinite** (Al₂Si₂O₅(OH)₄): from weathered granite-gneiss in the Kaveri and Vaigai catchments. It is refractory and fires light red or buff, but has low plasticity on its own.\n- **Illite**: potassium-bearing mica-like clay that provides fluxing (K₂O) and helps sintering at moderate temperatures.\n- **Smectite / montmorillonite**: abundant in black-cotton (regur) and tank-bed silts. It is highly plastic and shrinks and swells a lot, so it must be tempered or it cracks on drying.\n- **Accessory minerals:** quartz silt, feldspar, mica flakes, iron oxides (haematite and goethite, which give the red colour) and sometimes **calcite or kankar nodules**.\n\n### 2. Organic Temper\n- **Rice husk, chaff, straw and dung** are mixed into the clay. They:\n  - open the body so water escapes evenly during drying, which reduces cracking in thick ring walls;\n  - lower the density and weight of large rings;\n  - burn out during firing, leaving **elongated voids** and a lining of **amorphous silica** (rice husk is about 15–20 percent silica by weight), which can react with the clay matrix.\n- Burning organic matter creates locally **reducing conditions** inside the wall, which leaves the **black or grey core** seen in many ring sections.\n\n### 3. Firing Transformations (Pyrotechnics)\n| Temperature | Change | Effect on ring |\n|---|---|---|\n| 100–200 °C | Loss of pore and adsorbed water | Steam must escape slowly ('water-smoking') or the ring spalls |\n| 450–600 °C | Kaolinite dehydroxylates to metakaolin | Clay becomes irreversibly 'ceramic': will not slake back to mud |\n| 573 °C | α→β quartz inversion | Volume jump; fast heating or cooling here causes cracks |\n| 700–850 °C | Calcite → CaO + CO₂ | Free lime forms if calcareous clay is used |\n| 850–950 °C | Incipient vitrification, sintering | Glassy bridges between grains raise strength, lower porosity |\n\n- Open clamps often peak at **700–850 °C** with short soaking. Updraught kilns reach **850–950 °C** more evenly. Thin-section and XRD studies of early historic South Indian wares generally point to firing in the 700–900 °C range.\n\n### 4. Water-Leaching and Durability\n- **Underfiring (below ~550–600 °C):** not all clay has converted to metakaolin, so the body can **rehydrate and soften** in wet ground. Such rings slake, swell and crumble.\n- **Lime spalling ('lime blowing'):** CaO from calcite nodules fired above 750 °C reacts with groundwater to form Ca(OH)₂, which expands about two-fold and **pops out craters or splits the ring**. Potters avoided kankar-rich clays, or fired them below calcite decomposition, or quenched the hot ware to slake the lime.\n- **Soluble salt attack:** in coastal sites such as Arikamedu and Kaveripattinam, chlorides and sulphates move into the pores, crystallise on wetting and drying, and spall the surface. A denser, better-sintered body reduces this.\n- **Leaching of the matrix:** alkali (K, Na) and Ca can leach slowly from poorly sintered bodies, leaving a weak, chalky surface. Well-sintered terracotta loses very little.\n- **Practical outcome:** the best rings are moderately porous (water-absorption about 10–20 percent), fully dehydroxylated, low in free lime and with a dense sintered skin. This is the combination that survives in the waterlogged lower stacks found intact at Keezhadi and Uraiyur.\n"
  },
  {
    "slug": "artifact-flanged-terracotta-well-rings-terracotta-drainage-pipes-and-perforated-filtration-strainers",
    "file": "artifact-flanged-terracotta-well-rings-terracotta-drainage-pipes-and-perforated-filtration-strainers.md",
    "category": "artifact",
    "name_en": "Flanged Terracotta Well Rings, Terracotta Drainage Pipes & Perforated Filtration Strainers",
    "name_ta": "விளிம்புடைச் சுடுமண் கிணற்று உறைகள், சுடுமண் வடிகால் குழாய்கள் மற்றும் துளையிட்ட வடிகட்டிச் சல்லடைகள்",
    "era": "Sangam Era to Early Medieval Era",
    "year_start": -600,
    "year_end": 900,
    "thinai": "marutham",
    "summary_en": "Typology of hydraulic terracotta objects from Tamil excavations: flanged and rebated well rings (urai) with finger-tip and cord-impressed bands; spigot-and-socket terracotta drainage pipes with collared joints laid in graded lines at Keezhadi; perforated terracotta strainers, sieve-bottomed vessels and perforated soak-pit rings used to strain water and let wastewater infiltrate; and terracotta spouts and gutters, all in red ware and black-and-red ware fabrics.",
    "summary_ta": "தமிழக அகழாய்வுகளில் கிடைத்த நீரியல் சுடுமண் பொருள்களின் வகைப்பாடு: விளிம்பு மற்றும் படிவிளிம்புடைய கிணற்று உறைகள், கீழடியில் கழுத்துப்பட்டையுடன் பிணையும் சுடுமண் வடிகால் குழாய்கள், துளையிட்ட சுடுமண் சல்லடைகள், சல்லடை அடிப் பாண்டங்கள், துளையிட்ட உறிஞ்சுக்குழி உறைகள், சுடுமண் மூக்குகள்.",
    "sources": [
      "Keezhadi Excavation Reports, Tamil Nadu State Department of Archaeology",
      "Wheeler, Ghosh & Deva, Arikamedu (Ancient India 2, 1946)",
      "Raman, Uraiyur Excavations (University of Madras, 1965-69)",
      "Indian Archaeology - A Review, Kaveripattinam seasons"
    ],
    "content": "---\nslug: artifact-flanged-terracotta-well-rings-terracotta-drainage-pipes-and-perforated-filtration-strainers\ncategory: artifact\nname_en: Flanged Terracotta Well Rings, Terracotta Drainage Pipes & Perforated Filtration Strainers\nname_ta: விளிம்புடைச் சுடுமண் கிணற்று உறைகள், சுடுமண் வடிகால் குழாய்கள் மற்றும் துளையிட்ட வடிகட்டிச் சல்லடைகள்\nera: Sangam Era to Early Medieval Era\nyear_start: -600\nyear_end: 900\nthinai: marutham\nsummary_en: Typology of hydraulic terracotta objects from Tamil excavations: flanged and rebated well rings (urai) with finger-tip and cord-impressed bands; spigot-and-socket terracotta drainage pipes with collared joints laid in graded lines at Keezhadi; perforated terracotta strainers, sieve-bottomed vessels and perforated soak-pit rings used to strain water and let wastewater infiltrate; and terracotta spouts and gutters, all in red ware and black-and-red ware fabrics.\nsummary_ta: தமிழக அகழாய்வுகளில் கிடைத்த நீரியல் சுடுமண் பொருள்களின் வகைப்பாடு: விளிம்பு மற்றும் படிவிளிம்புடைய கிணற்று உறைகள், கீழடியில் கழுத்துப்பட்டையுடன் பிணையும் சுடுமண் வடிகால் குழாய்கள், துளையிட்ட சுடுமண் சல்லடைகள், சல்லடை அடிப் பாண்டங்கள், துளையிட்ட உறிஞ்சுக்குழி உறைகள், சுடுமண் மூக்குகள்.\nsources:\n  - Keezhadi Excavation Reports, Tamil Nadu State Department of Archaeology\n  - Wheeler, Ghosh & Deva, Arikamedu (Ancient India 2, 1946)\n  - Raman, Uraiyur Excavations (University of Madras, 1965-69)\n  - Indian Archaeology - A Review, Kaveripattinam seasons\n---\n\n# Flanged Terracotta Well Rings, Terracotta Drainage Pipes & Perforated Filtration Strainers\n\nThis dossier sets out the **hydraulic terracotta toolkit** recovered from early historic Tamil sites. Each object type matches a job in the water system: casing a well, carrying wastewater, straining, or letting water soak away.\n\n### 1. Flanged Terracotta Well Rings (Urai / உறை)\n- **Form:** open cylinders, 60–100 cm across, 20–45 cm tall, 2.5–5 cm walls.\n- **Rim types:**\n  - *Inturned collar*: the upper rim folds inward to form a ledge for the ring above.\n  - *Rebated flange*: a stepped rim forming a spigot-and-socket joint.\n  - *Plain butt-joint rings*: found mainly in shallow soak-pits.\n- **Surface treatment:** finger-tip impressed bands, cord or mat impressions, incised wavy lines and occasional **potter's marks / graffiti** near the rim.\n- **Fabric:** coarse red ware with rice-husk voids and often a grey/black core; occasionally slipped.\n- **Find contexts:** stacks in situ at Keezhadi, Arikamedu, Uraiyur and Kaveripattinam, and reused or broken rings in later fills.\n\n### 2. Terracotta Drainage Pipes\n- **Form:** tapered cylinders, about 40–60 cm long and 10–20 cm in bore, with one narrow **spigot end** and one wider **collared socket end**.\n- **Jointing:** each spigot seats into the socket of the next, giving an aligned, nearly leak-tight conduit without mortar. Clay or lime may be packed around joints.\n- **Laying:** at Keezhadi, pipe lines were laid on a slope, sometimes with **multiple pipes nesting in a stepped series** and connecting to brick channels or soak-pits.\n- **Diagnostic wear:** internal sediment rings and lime scale record flow levels.\n\n### 3. Perforated Filtration Strainers\n- **Perforated vessels:** bowls and jars with many small holes (3–8 mm) punched through the base or walls before firing. They strained solids from water, curd and grain, and served as drip filters over storage jars.\n- **Sieve-bottomed pots** set in the mouth of a storage jar so water poured through sand and charcoal in the upper pot drips clean into the lower one. This is the domestic version of the multi-stage percolation filter.\n- **Perforated soak-pit rings:** well rings with holes punched through the wall so wastewater leaves the pit sideways as well as through the base.\n\n### 4. Associated Fittings\n- **Spouts and gutter-tiles** that throw roof runoff clear of walls into channels.\n- **Ring-lids and sherd covers** over soak-pits.\n- **Terracotta pipe bends or junction pieces** are rare but reported in some urban sites.\n\n### 5. Ceramic Context\n- These hydraulic forms occur with the **Black-and-Red Ware (BRW), Red Slipped Ware and Rouletted Ware** that date early historic levels. At Arikamedu they occur with Mediterranean amphora sherds, giving a firm 1st century BCE–2nd century CE horizon.\n"
  },
  {
    "slug": "artifact-heavy-clay-potters-wheel-timber-tamping-paddles-and-trench-excavation-iron-spades",
    "file": "artifact-heavy-clay-potters-wheel-timber-tamping-paddles-and-trench-excavation-iron-spades.md",
    "category": "artifact",
    "name_en": "Heavy Clay Potter's Wheel, Timber Tamping Paddles & Trench Excavation Iron Spades",
    "name_ta": "கனமான குயவர் சக்கரம், மரத் தட்டுப்பலகைகள் மற்றும் அகழ்வுக்கான இரும்பு மண்வெட்டிகள்",
    "era": "Iron Age to Modern Era",
    "year_start": -1000,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "The production and excavation toolkit behind ring-wells: the heavy stick-turned kuyavar wheel (thiruvai / sakkaram) with a massive clay-and-fibre or stone-weighted rim spun by a stick in a socket for flywheel momentum, its stone pivot bearing; timber tamping paddles (thattu-palagai) and stone or terracotta anvils (adaikal) for paddle-and-anvil beating; and forged iron spades, mamatti hoes, crowbars and baskets used for trench excavation and well shaft sinking, linked to Iron Age smithing at Kodumanal.",
    "summary_ta": "உறைக்கிணறுகளுக்குப் பின்னால் உள்ள கருவிகள்: கனமான விளிம்புடன் கம்பால் சுழற்றப்படும் குயவர் சக்கரம், அதன் கல் அச்சுத் தாங்கி; தட்டி வனையும் மரத் தட்டுப்பலகைகள், கல் அல்லது சுடுமண் அடைகல்கள்; கிணறு தோண்டவும் அகழி வெட்டவும் பயன்பட்ட இரும்பு மண்வெட்டி, மம்மட்டி, கடப்பாரை, கூடைகள்.",
    "sources": [
      "Saraswati & Behura, Pottery Techniques in Peasant India (Anthropological Survey of India, 1966)",
      "Rajan, Kodumanal Excavations Reports",
      "Rye, Pottery Technology: Principles and Reconstruction (1981)",
      "Thurston, Castes and Tribes of Southern India (Kusavan entry, 1909)"
    ],
    "content": "---\nslug: artifact-heavy-clay-potters-wheel-timber-tamping-paddles-and-trench-excavation-iron-spades\ncategory: artifact\nname_en: Heavy Clay Potter's Wheel, Timber Tamping Paddles & Trench Excavation Iron Spades\nname_ta: கனமான குயவர் சக்கரம், மரத் தட்டுப்பலகைகள் மற்றும் அகழ்வுக்கான இரும்பு மண்வெட்டிகள்\nera: Iron Age to Modern Era\nyear_start: -1000\nyear_end: 2026\nthinai: marutham\nsummary_en: The production and excavation toolkit behind ring-wells: the heavy stick-turned kuyavar wheel (thiruvai / sakkaram) with a massive clay-and-fibre or stone-weighted rim spun by a stick in a socket for flywheel momentum, its stone pivot bearing; timber tamping paddles (thattu-palagai) and stone or terracotta anvils (adaikal) for paddle-and-anvil beating; and forged iron spades, mamatti hoes, crowbars and baskets used for trench excavation and well shaft sinking, linked to Iron Age smithing at Kodumanal.\nsummary_ta: உறைக்கிணறுகளுக்குப் பின்னால் உள்ள கருவிகள்: கனமான விளிம்புடன் கம்பால் சுழற்றப்படும் குயவர் சக்கரம், அதன் கல் அச்சுத் தாங்கி; தட்டி வனையும் மரத் தட்டுப்பலகைகள், கல் அல்லது சுடுமண் அடைகல்கள்; கிணறு தோண்டவும் அகழி வெட்டவும் பயன்பட்ட இரும்பு மண்வெட்டி, மம்மட்டி, கடப்பாரை, கூடைகள்.\nsources:\n  - Saraswati & Behura, Pottery Techniques in Peasant India (Anthropological Survey of India, 1966)\n  - Rajan, Kodumanal Excavations Reports\n  - Rye, Pottery Technology: Principles and Reconstruction (1981)\n  - Thurston, Castes and Tribes of Southern India (Kusavan entry, 1909)\n---\n\n# Heavy Clay Potter's Wheel, Timber Tamping Paddles & Trench Excavation Iron Spades\n\nMaking a ring-well needs two toolkits. The **potter's toolkit** shapes and compacts the heavy rings. The **digger's toolkit** sinks the shaft and cuts drain trenches. Both are attested ethnographically in Tamil Nadu and are consistent with archaeological evidence for Iron Age iron tools and wheel-made pottery.\n\n### 1. The Heavy Stick-Turned Potter's Wheel\n- **Form:** a solid or spoked wheel **about 90–120 cm across**, with a thick, heavy rim made of clay mixed with fibre (or weighted with stones), giving it high **rotational inertia**.\n- **Bearing:** the wheel rests on a pointed wooden or stone pivot set in the ground. A cup-shaped stone or hardwood socket under the hub takes the load. Archaeologically, worn **stone pivot-stones and socket-stones** are the most durable wheel parts recovered.\n- **Driving:** the potter inserts a stick into a notch near the rim and spins the wheel up to speed, then works while it slows down. The heavy rim acts as a **flywheel**, storing enough energy to keep turning through a ring-forming sequence.\n- **Use for rings:** rings are too large to throw from a single lump, so the wheel is run slowly for **coil-building and truing**, and for shaping the flange with a wet cloth or template.\n\n### 2. Timber Tamping Paddles and Anvils\n- **Paddle (*thattu-palagai*, தட்டுப்பலகை):** a flat or slightly convex hardwood bat (tamarind, neem or jackfruit wood), 20–30 cm long, sometimes carved with grooves or wrapped in cord so it leaves **cord or check impressions**.\n- **Anvil (*adaikal*, அடைகல்):** a mushroom-shaped stone or fired-clay tool held inside the wall to oppose each blow.\n- **Function:** paddle-and-anvil beating thins and widens the wall, aligns clay platelets, squeezes out air and joins coils, which raises density and fired strength.\n\n### 3. Trench Excavation and Well-Sinking Iron Tools\n- **Iron spade / *mamatti* (மம்மட்டி):** a broad iron blade on a wooden handle at an angle, used as a hoe-spade to cut and lift soil. This is still the standard Tamil digging tool.\n- **Crowbar (*kadappaarai*, கடப்பாரை):** a heavy iron bar to break kankar and laterite crusts.\n- **Short-handled scoops and baskets:** used by the worker inside the shaft to undercut beneath the lowest ring and pass soil up by rope.\n- **Timber tripod, rope and pulley:** for lowering rings and lifting spoil.\n- **Iron Age context:** iron tools including hoes, axes, chisels and sickles are well known from megalithic burials and from industrial sites such as **Kodumanal**, where crucible steel and iron smelting are attested. Iron digging tools made deep shaft sinking in compact alluvium practical.\n\n### 4. Ethnographic Continuity\n- The Kuyavar / Kusavan potters of Tamil Nadu still made **well rings (*urai*) and drain pipes** on commission well into the 20th century. Village well-diggers (*kinaru-vettikal*) used the same undercutting method, the same tools and the same tripod-and-rope rig. This gives a living model for reading ancient ring-well stratigraphy.\n"
  },
  {
    "slug": "place-uraiyur-ancient-chola-terracotta-ring-well-and-urban-drainage-haven",
    "file": "place-uraiyur-ancient-chola-terracotta-ring-well-and-urban-drainage-haven.md",
    "category": "place",
    "name_en": "Uraiyur: Ancient Chola Terracotta Ring-Well & Urban Drainage Haven",
    "name_ta": "உறையூர்: பண்டைச் சோழர் சுடுமண் உறைக்கிணறு மற்றும் நகர வடிகால் தலைநகர்",
    "era": "Sangam Era to Early Medieval Era",
    "year_start": -300,
    "year_end": 900,
    "thinai": "marutham",
    "summary_en": "Uraiyur (Urandai, Kozhi), the inland Sangam-age Chola capital on the south bank of the Kaveri near Tiruchirappalli, whose University of Madras excavations (1965-69) yielded ring-well stacks, terracotta rings, brick structures, a dyeing-vat complex and black-and-red and rouletted wares; set with Kaveripattinam (the coastal Chola port with its uraikkinarru-p-puraccheri ring-well quarter), Keezhadi and Arikamedu in the Tamil ring-well landscape.",
    "summary_ta": "உறையூர் (உறந்தை, கோழி): திருச்சிராப்பள்ளி அருகே காவிரியின் தென்கரையில் இருந்த சங்ககாலச் சோழர் உள்நாட்டுத் தலைநகர்; சென்னைப் பல்கலைக்கழக அகழாய்வில் (1965-69) உறைக்கிணறுகள், சுடுமண் உறைகள், செங்கல் கட்டடங்கள், சாயத்தொட்டி அமைப்பு, கருப்பு-சிவப்பு மட்பாண்டங்கள் கிடைத்தன; காவிரிப்பூம்பட்டினத்தின் உறைகிணற்றுப் புறச்சேரியுடன் இணைந்த நிலப்பரப்பு.",
    "sources": [
      "Raman, Uraiyur Excavations (University of Madras, 1965-69)",
      "Pattinappalai (Kadiyalur Uruttirankannanar)",
      "Purananuru (Uraiyur / Urandai references)",
      "Indian Archaeology - A Review, Kaveripattinam seasons"
    ],
    "content": "---\nslug: place-uraiyur-ancient-chola-terracotta-ring-well-and-urban-drainage-haven\ncategory: place\nname_en: Uraiyur: Ancient Chola Terracotta Ring-Well & Urban Drainage Haven\nname_ta: உறையூர்: பண்டைச் சோழர் சுடுமண் உறைக்கிணறு மற்றும் நகர வடிகால் தலைநகர்\nera: Sangam Era to Early Medieval Era\nyear_start: -300\nyear_end: 900\nthinai: marutham\nsummary_en: Uraiyur (Urandai, Kozhi), the inland Sangam-age Chola capital on the south bank of the Kaveri near Tiruchirappalli, whose University of Madras excavations (1965-69) yielded ring-well stacks, terracotta rings, brick structures, a dyeing-vat complex and black-and-red and rouletted wares; set with Kaveripattinam (the coastal Chola port with its uraikkinarru-p-puraccheri ring-well quarter), Keezhadi and Arikamedu in the Tamil ring-well landscape.\nsummary_ta: உறையூர் (உறந்தை, கோழி): திருச்சிராப்பள்ளி அருகே காவிரியின் தென்கரையில் இருந்த சங்ககாலச் சோழர் உள்நாட்டுத் தலைநகர்; சென்னைப் பல்கலைக்கழக அகழாய்வில் (1965-69) உறைக்கிணறுகள், சுடுமண் உறைகள், செங்கல் கட்டடங்கள், சாயத்தொட்டி அமைப்பு, கருப்பு-சிவப்பு மட்பாண்டங்கள் கிடைத்தன; காவிரிப்பூம்பட்டினத்தின் உறைகிணற்றுப் புறச்சேரியுடன் இணைந்த நிலப்பரப்பு.\nsources:\n  - Raman, Uraiyur Excavations (University of Madras, 1965-69)\n  - Pattinappalai (Kadiyalur Uruttirankannanar)\n  - Purananuru (Uraiyur / Urandai references)\n  - Indian Archaeology - A Review, Kaveripattinam seasons\n---\n\n# Uraiyur: Ancient Chola Terracotta Ring-Well & Urban Drainage Haven\n\n**Uraiyur** (உறையூர்; also *Urandai* உறந்தை and *Kozhi* கோழி) was the inland capital of the early Cholas, on the south bank of the Kaveri, now a locality within Tiruchirappalli. Its coastal twin was **Kaveripattinam / Puhar** at the Kaveri mouth. Together they frame the Chola part of the Tamil ring-well landscape.\n\n### 1. Setting\n- Uraiyur lies on **Kaveri alluvium** with a shallow water table, close to the river and its channels. This is ideal ground for ring-wells: soft enough to dig, saturated a few metres down, and rich in tank-bed and riverbank clays for rings.\n- The name tradition linking *Uraiyur* with *urai* ('dwelling') is a folk etymology. No firm link to *urai* 'well ring' is claimed here, but it is a convenient memory hook for this dossier.\n\n### 2. Excavations (University of Madras, 1965–69)\n- Trenches at Uraiyur exposed **early historic occupation with black-and-red ware, rouletted ware, russet-coated painted ware** and Tamil-Brahmi inscribed sherds.\n- Finds include **brick structures, terracotta ring-wells / ring stacks** and a brick-built **dyeing-vat complex**. The vats point to a textile-dyeing industry (Uraiyur's fine cotton was known to classical writers), and dyeing needs a reliable supply of clean water and a way to drain waste dye water.\n- Ring-wells in the occupation levels show that households drew water from cased shallow shafts, not just from the river.\n\n### 3. Drainage and Water Use\n- A dyeing town needs **three water functions**: clean intake (ring-wells), process vats (brick tanks), and disposal (drains and soak-pits). The Uraiyur assemblage fits that pattern, although the full layout of drains is not exposed.\n- Flood risk from the Kaveri made **soak-pits and raised brick floors** preferable to long drains toward the river.\n\n### 4. Kaveripattinam: The Coastal Comparison\n- Excavations at Kaveripattinam (ASI and Tamil Nadu State Department, from 1962) exposed a **brick wharf, a brick reservoir with inlet channel, Buddhist vihara structures and ring-wells**.\n- Pattinappalai's line describing the *uraikkinarru-p-puraccheri* ('the outer quarter with ring-wells') of Puhar is one of the few Sangam texts that names the ring-well directly.\n\n### 5. Place in the Wider Network\n- **Keezhadi** (Pandya country, on the Vaigai): the fullest urban drainage assemblage, with terracotta pipes, brick drains and ring-wells.\n- **Arikamedu** (on the Ariyankuppam estuary): port-town ring-wells and soakage jars beside Indo-Roman trade levels.\n- **Uraiyur and Kaveripattinam** (Chola country): the inland capital and the port of the same polity, both using ring-wells on Kaveri alluvium.\n"
  },
  {
    "slug": "institution-kuyavar-potter-guilds-and-municipal-well-digging-assembly-guilds",
    "file": "institution-kuyavar-potter-guilds-and-municipal-well-digging-assembly-guilds.md",
    "category": "institution",
    "name_en": "Kuyavar Potter Guilds & Municipal Well-Digging Assembly Guilds",
    "name_ta": "குயவர் மட்பாண்டக் குழுக்களும் ஊர்க் கிணறு தோண்டும் சபைக் குழுக்களும்",
    "era": "Sangam Era to Early Modern Era",
    "year_start": -300,
    "year_end": 1800,
    "thinai": "marutham",
    "summary_en": "The social organisation of ring-well production and maintenance: Kuyavar / Velar hereditary potter communities with clamp-and-kiln firing know-how, kiln sites on tank-bed clay, rights to tank silt and fuel, temple and village service tenures, and Chola-era sabha and ur assemblies that commissioned, endowed and maintained public wells (kinaru), tanks and drains through committees such as the eri-variyam, with inscriptions recording grants of land whose produce paid for digging and repairing wells.",
    "summary_ta": "உறைக்கிணறு உற்பத்தி மற்றும் பராமரிப்பின் சமூக அமைப்பு: சூளையில் சுடும் அறிவு கொண்ட குயவர் (வேளார்) பரம்பரைச் சமூகங்கள், ஏரிப்படுகைக் களிமண் உரிமை, கோயில் மற்றும் ஊர் ஊழிய நிலங்கள்; சோழர் காலச் சபை, ஊர் அவைகள் ஏரிவாரியம் போன்ற குழுக்கள் மூலம் பொதுக்கிணறுகள், ஏரிகள், வடிகால்களை அமைத்துப் பராமரித்த முறை.",
    "sources": [
      "Uttaramerur Inscriptions of Parantaka I (919-921 CE)",
      "South Indian Inscriptions (SII), Chola well and tank grants",
      "Karashima, South Indian History and Society (1984)",
      "Thurston, Castes and Tribes of Southern India (Kusavan entry, 1909)"
    ],
    "content": "---\nslug: institution-kuyavar-potter-guilds-and-municipal-well-digging-assembly-guilds\ncategory: institution\nname_en: Kuyavar Potter Guilds & Municipal Well-Digging Assembly Guilds\nname_ta: குயவர் மட்பாண்டக் குழுக்களும் ஊர்க் கிணறு தோண்டும் சபைக் குழுக்களும்\nera: Sangam Era to Early Modern Era\nyear_start: -300\nyear_end: 1800\nthinai: marutham\nsummary_en: The social organisation of ring-well production and maintenance: Kuyavar / Velar hereditary potter communities with clamp-and-kiln firing know-how, kiln sites on tank-bed clay, rights to tank silt and fuel, temple and village service tenures, and Chola-era sabha and ur assemblies that commissioned, endowed and maintained public wells (kinaru), tanks and drains through committees such as the eri-variyam, with inscriptions recording grants of land whose produce paid for digging and repairing wells.\nsummary_ta: உறைக்கிணறு உற்பத்தி மற்றும் பராமரிப்பின் சமூக அமைப்பு: சூளையில் சுடும் அறிவு கொண்ட குயவர் (வேளார்) பரம்பரைச் சமூகங்கள், ஏரிப்படுகைக் களிமண் உரிமை, கோயில் மற்றும் ஊர் ஊழிய நிலங்கள்; சோழர் காலச் சபை, ஊர் அவைகள் ஏரிவாரியம் போன்ற குழுக்கள் மூலம் பொதுக்கிணறுகள், ஏரிகள், வடிகால்களை அமைத்துப் பராமரித்த முறை.\nsources:\n  - Uttaramerur Inscriptions of Parantaka I (919-921 CE)\n  - South Indian Inscriptions (SII), Chola well and tank grants\n  - Karashima, South Indian History and Society (1984)\n  - Thurston, Castes and Tribes of Southern India (Kusavan entry, 1909)\n---\n\n# Kuyavar Potter Guilds & Municipal Well-Digging Assembly Guilds\n\nRing-wells were made by specialists and maintained by communities. The **Kuyavar** (குயவர், potters; also called *Kusavar* and, in some regions, *Velar*) supplied rings, pipes and strainers. Village and town **assemblies** paid for, sited and maintained public wells and drains.\n\n### 1. Kuyavar Potter Communities\n- **Hereditary craft:** the Kuyavar passed down clay selection, tempering, wheel-and-paddle shaping and above all **firing control** within families. Sangam poems refer to the potter (*kuyavan*) and the kiln (*soolai*), and to the potter as a ritual officiant in some contexts.\n- **Resources:** potters held customary rights to **tank-bed silt and clay** after the water receded, to dung and straw fuel, and to kiln sites on the edge of the settlement where smoke and fire risk were tolerated.\n- **Pyrotechnic knowledge:** knowing when a clamp has 'come through' from smoke colour, flame, and the ring of a struck test piece was the guild's core expertise. A bad firing of large rings wasted weeks of work, so this knowledge was carefully guarded.\n- **Service tenures:** in the medieval period, potters appear in inscriptions as recipients of **village service land (*kuyavar-kani* / *kusa-kani*)** in exchange for supplying pots to temples and villages. Ring and pipe supply for public wells fits this model.\n- **Ethnography:** Thurston and later surveys record Kusavan potters making well rings, drain pipes and large storage jars to order, with clan-based kiln groups sharing firing.\n\n### 2. Assemblies that Built and Kept Wells\n- **Sabha and ur:** Chola-period villages were governed by the *sabha* (brahmadeya villages) or the *ur* (non-brahmadeya villages). These bodies managed land, water, temples and justice.\n- **Committees (*variyam*):** the **Uttaramerur inscriptions of Parantaka I (919–921 CE)** set rules for electing committees including the **eri-variyam (tank committee)** and the garden and fields committees. Water infrastructure was formally a public office.\n- **Endowments for wells:** Chola inscriptions record **gifts of land or gold whose income paid for digging, lining and repairing wells (*kinaru*) and tanks**, often near temples, rest-houses or roads. The donor's merit came from giving water.\n- **Maintenance duties:** silt removal, re-lining collapsed rings, clearing drains before the monsoon and preventing pollution near drinking wells were assigned to villagers or paid workers, with fines for neglect.\n\n### 3. Well-Digger Groups\n- Specialist **well-sinking crews** (later called *kinaru-vettikal* or *odde* / *Vaddar* earth-workers in some regions) worked with potters: the potters made the rings and the diggers sank them.\n- Crews moved from village to village during the dry season, when the water table was lowest and shafts could be sunk deep enough to last through drought.\n\n### 4. Why the Institutional Layer Matters\n- A ring-well is cheap to build but needs **periodic de-silting and re-casing**. The continuity of rings over generations at sites like Keezhadi and Uraiyur implies stable arrangements for maintenance, whether by household, street, guild or assembly.\n"
  },
  {
    "slug": "text-sangam-purananuru-305-and-chola-epigraphs-on-drinking-water-uraikkinaru-and-soak-pits",
    "file": "text-sangam-purananuru-305-and-chola-epigraphs-on-drinking-water-uraikkinaru-and-soak-pits.md",
    "category": "text",
    "name_en": "Sangam Purananuru 305 & Chola Epigraphs on Drinking Water, Uraikkinaru & Soak-Pits",
    "name_ta": "சங்கப் புறநானூறு 305 மற்றும் குடிநீர், உறைக்கிணறு, உறிஞ்சுக்குழிகள் பற்றிய சோழர் கல்வெட்டுகள்",
    "era": "Sangam Era to Chola Era",
    "year_start": -300,
    "year_end": 1279,
    "thinai": "marutham",
    "summary_en": "Textual evidence for Tamil drinking-water culture: Purananuru 305 (the vayalaik kodiyin slender young envoy whose calm words made a besieging king withdraw ladders and war elephants), read here only as an analogy of clear, settling speech and not as a description of wells; Pattinappalai's uraikkinarru-p-puraccheri ring-well quarter of Kaveripattinam; Tirukkural 396 on the sand-dug well (thottanaith ooru manarkeni); and Chola epigraphs recording endowments for digging, lining and repairing kinaru wells, tanks and drinking-water sheds (thanneer-pandal).",
    "summary_ta": "தமிழ்க் குடிநீர்ப் பண்பாட்டின் இலக்கியச் சான்றுகள்: புறநானூறு 305 (வயலைக் கொடியின் வாடிய மருங்குல் இளம் தூதுவனின் அமைதியான சொல்லால் முற்றுகை நீங்கியது) தெளிந்த சொல்லின் உவமையாக மட்டுமே; பட்டினப்பாலையின் உறைகிணற்றுப் புறச்சேரி; திருக்குறள் 396 தொட்டனைத் தூறும் மணற்கேணி; கிணறு தோண்டல், தண்ணீர்ப்பந்தல் அறக்கொடைகளைப் பதிவுசெய்த சோழர் கல்வெட்டுகள்.",
    "sources": [
      "Purananuru 305",
      "Pattinappalai (Kadiyalur Uruttirankannanar)",
      "Tirukkural 396",
      "South Indian Inscriptions (SII), Chola well, tank and thanneer-pandal endowments"
    ],
    "content": "---\nslug: text-sangam-purananuru-305-and-chola-epigraphs-on-drinking-water-uraikkinaru-and-soak-pits\ncategory: text\nname_en: Sangam Purananuru 305 & Chola Epigraphs on Drinking Water, Uraikkinaru & Soak-Pits\nname_ta: சங்கப் புறநானூறு 305 மற்றும் குடிநீர், உறைக்கிணறு, உறிஞ்சுக்குழிகள் பற்றிய சோழர் கல்வெட்டுகள்\nera: Sangam Era to Chola Era\nyear_start: -300\nyear_end: 1279\nthinai: marutham\nsummary_en: Textual evidence for Tamil drinking-water culture: Purananuru 305 (the vayalaik kodiyin slender young envoy whose calm words made a besieging king withdraw ladders and war elephants), read here only as an analogy of clear, settling speech and not as a description of wells; Pattinappalai's uraikkinarru-p-puraccheri ring-well quarter of Kaveripattinam; Tirukkural 396 on the sand-dug well (thottanaith ooru manarkeni); and Chola epigraphs recording endowments for digging, lining and repairing kinaru wells, tanks and drinking-water sheds (thanneer-pandal).\nsummary_ta: தமிழ்க் குடிநீர்ப் பண்பாட்டின் இலக்கியச் சான்றுகள்: புறநானூறு 305 (வயலைக் கொடியின் வாடிய மருங்குல் இளம் தூதுவனின் அமைதியான சொல்லால் முற்றுகை நீங்கியது) தெளிந்த சொல்லின் உவமையாக மட்டுமே; பட்டினப்பாலையின் உறைகிணற்றுப் புறச்சேரி; திருக்குறள் 396 தொட்டனைத் தூறும் மணற்கேணி; கிணறு தோண்டல், தண்ணீர்ப்பந்தல் அறக்கொடைகளைப் பதிவுசெய்த சோழர் கல்வெட்டுகள்.\nsources:\n  - Purananuru 305\n  - Pattinappalai (Kadiyalur Uruttirankannanar)\n  - Tirukkural 396\n  - South Indian Inscriptions (SII), Chola well, tank and thanneer-pandal endowments\n---\n\n# Sangam Purananuru 305 & Chola Epigraphs on Drinking Water, Uraikkinaru & Soak-Pits\n\nThis dossier collects the texts that bear on drinking water, ring-wells and wastewater in Tamil tradition. It is careful to separate **what the texts say** from **how this corpus uses them**.\n\n### 1. Purananuru 305: An Analogy, Not a Well Text\n- **What the poem is:** Purananuru 305 opens *'vayalaik kodiyin vaadiya marungul'* ('waist thin as a wilted vayalai creeper'). It describes a **slender young envoy** who arrives at night at a besieging king's camp. His few calm words make the king **remove the scaling ladders and the war elephants' gear** from the fort wall. It is a poem about the power of measured speech to end a siege.\n- **What it is not:** the poem does **not** describe wells, ring-wells or drinking water. Any 'clear-water' reading is this corpus's interpretation.\n- **How it is used here:** as a **metaphor of settling and clarifying**. Just as a percolation filter lets turbulence settle and passes clear water, the envoy's quiet speech lets the violence of the siege settle. Treat this link as a teaching analogy, not as textual evidence.\n\n### 2. Pattinappalai: The Ring-Well Quarter of Puhar\n- Pattinappalai (Kadiyalur Uruttirankannanar, in praise of Karikal Chola) describes Kaveripattinam's quarters. It includes the ***uraikkinarru-p-puraccheri*** (உறைகிணற்றுப் புறச்சேரி), **'the outer settlement with ring-wells'**.\n- This is one of the clearest Sangam references to the **urai-kinaru (ring-lined well)** as a feature of a named town. It matches the ring-wells found in excavations at Kaveripattinam.\n\n### 3. Tirukkural 396: The Sand-Dug Well\n- ***'Thottanaith thoorum manarkeni maantharkku / katranaith thoorum arivu'*** ('As a well dug in sand yields water in proportion to the digging, so learning yields wisdom in proportion to study').\n- The *manarkeni* (மணற்கேணி) is a well dug into sandy riverbed or alluvium, where **water seeps in through sand that filters it**. The couplet assumes a shared, everyday understanding that **digging deeper in sand gives more water**, which is the same hydrogeology the ring-well exploits.\n\n### 4. Chola Epigraphs on Wells, Tanks and Water Sheds\n- Chola inscriptions (9th–13th centuries) record many **endowments for water works**:\n  - digging or deepening **wells (*kinaru*, கிணறு)** and stepped wells near temples and along roads;\n  - repairing and de-silting **tanks (*eri*, ஏரி)**, with land set aside whose produce paid for the work;\n  - maintaining **drinking-water sheds (*thanneer-pandal*, தண்ணீர்ப்பந்தல்)** where travellers were given water, sometimes cooled in pots.\n- The **Uttaramerur inscriptions (919–921 CE)** describe the election of the **eri-variyam (tank committee)**, which shows water management as an organised civic duty.\n- Some grants specify the **lining of wells with stone or brick**, a later development of the early terracotta-ring tradition.\n\n### 5. Soak-Pits in the Record\n- Soak-pits are known mainly from **archaeology** (Keezhadi, Arikamedu) rather than from poetry. Texts on purity and household conduct stress keeping wastewater away from drinking sources, which matches the spatial separation of wells and soak-pits in excavated houses.\n\n### 6. Reading Texts and Excavations Together\n- Pattinappalai names the ring-well. Tirukkural assumes the filtering sand well. Chola epigraphs show wells as public endowments. Excavations at **Keezhadi, Arikamedu, Uraiyur and Kaveripattinam** show the rings, pipes and soak-pits themselves. Purananuru 305 adds a metaphor, not data.\n"
  }
]

EDGES = [
  [
    "technology-uraikkinaru-wheel-thrown-flanged-terracotta-ring-fabrication-and-stacking-technology",
    "applies_concept",
    "concept-terracotta-flange-interlocking-mechanics-and-subsoil-hydrostatic-pressure-distribution",
    "material_culture",
    "Sangam Era to Early Medieval Era",
    "Flanged ring stacking relies on hoop compression and flange interlock against lateral soil and pore-water pressure",
    "Terzaghi (1943)"
  ],
  [
    "technology-uraikkinaru-wheel-thrown-flanged-terracotta-ring-fabrication-and-stacking-technology",
    "utilizes_artifact",
    "artifact-heavy-clay-potters-wheel-timber-tamping-paddles-and-trench-excavation-iron-spades",
    "material_culture",
    "Sangam Era to Early Medieval Era",
    "Rings are coil-built on the heavy stick-turned wheel, paddle-and-anvil beaten, and sunk with iron mamatti spades",
    "Saraswati & Behura (1966)"
  ],
  [
    "technology-uraikkinaru-wheel-thrown-flanged-terracotta-ring-fabrication-and-stacking-technology",
    "produces_artifact",
    "artifact-flanged-terracotta-well-rings-terracotta-drainage-pipes-and-perforated-filtration-strainers",
    "material_culture",
    "Sangam Era to Early Medieval Era",
    "The fabrication process yields flanged well rings and the related pipe and strainer forms",
    "Keezhadi Excavation Reports"
  ],
  [
    "technology-uraikkinaru-wheel-thrown-flanged-terracotta-ring-fabrication-and-stacking-technology",
    "applies_concept",
    "concept-alluvial-clay-mineralogy-organic-temper-pyrotechnics-and-water-leaching-resistance",
    "material_culture",
    "Sangam Era to Early Medieval Era",
    "Ring durability depends on rice-husk temper, dehydroxylation and sintering during clamp and kiln firing",
    "Rice (2015)"
  ],
  [
    "technology-multi-stage-percolation-sand-charcoal-pottery-sherd-filtration-and-aquifer-recharge-technology",
    "applies_concept",
    "concept-sangam-urban-hydraulic-sanitation-keezhadi-and-arikamedu-soak-pit-drainage-engineering",
    "material_culture",
    "Sangam Era",
    "Graded sherd-sand-charcoal packing makes Keezhadi and Arikamedu soak-pits filter and recharge greywater",
    "Keezhadi Excavation Reports"
  ],
  [
    "technology-multi-stage-percolation-sand-charcoal-pottery-sherd-filtration-and-aquifer-recharge-technology",
    "utilizes_artifact",
    "artifact-flanged-terracotta-well-rings-terracotta-drainage-pipes-and-perforated-filtration-strainers",
    "material_culture",
    "Sangam Era to Modern Era",
    "Perforated strainers and perforated soak-pit rings act as the containment shells for the filter media",
    "Wheeler, Ghosh & Deva (1946)"
  ],
  [
    "concept-sangam-urban-hydraulic-sanitation-keezhadi-and-arikamedu-soak-pit-drainage-engineering",
    "compares_with_place",
    "place-uraiyur-ancient-chola-terracotta-ring-well-and-urban-drainage-haven",
    "material_culture",
    "Sangam Era",
    "Keezhadi and Arikamedu drainage assemblages compare with Uraiyur and Kaveripattinam ring-wells on Kaveri alluvium",
    "Raman, Uraiyur Excavations"
  ],
  [
    "place-uraiyur-ancient-chola-terracotta-ring-well-and-urban-drainage-haven",
    "documented_in",
    "text-sangam-purananuru-305-and-chola-epigraphs-on-drinking-water-uraikkinaru-and-soak-pits",
    "material_culture",
    "Sangam Era to Chola Era",
    "Pattinappalai's uraikkinarru-p-puraccheri and Chola well endowments document the Chola ring-well landscape",
    "Pattinappalai"
  ],
  [
    "institution-kuyavar-potter-guilds-and-municipal-well-digging-assembly-guilds",
    "organizes_practice",
    "technology-uraikkinaru-wheel-thrown-flanged-terracotta-ring-fabrication-and-stacking-technology",
    "material_culture",
    "Sangam Era to Early Modern Era",
    "Kuyavar potters made and fired the rings while assemblies and well-digger crews commissioned and sank public wells",
    "Thurston (1909)"
  ],
  [
    "institution-kuyavar-potter-guilds-and-municipal-well-digging-assembly-guilds",
    "documented_in",
    "text-sangam-purananuru-305-and-chola-epigraphs-on-drinking-water-uraikkinaru-and-soak-pits",
    "material_culture",
    "Chola Era",
    "Uttaramerur eri-variyam rules and Chola kinaru endowments record assembly management of wells",
    "Uttaramerur Inscriptions (919-921 CE)"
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
