#!/usr/bin/env python3
"""
Harvester: Batch 58 - Ancient Tamil Shell Inlay, Chank Bangle Sawing & Shankha Lapidary Craftsmanship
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
    "slug": "technology-turbinella-pyrum-sacred-chank-curved-saw-bangle-sectioning-and-grinding-technology",
    "file": "technology-turbinella-pyrum-sacred-chank-curved-saw-bangle-sectioning-and-grinding-technology.md",
    "category": "technology",
    "name_en": "Turbinella pyrum Sacred Chank Curved-Saw Bangle Sectioning & Grinding Technology",
    "name_ta": "வெண்சங்கு வளைவாள் வளையல் அறுப்பு மற்றும் தேய்ப்புத் தொழில்நுட்பம்",
    "era": "Iron Age to Modern Era",
    "year_start": -600,
    "year_end": 2026,
    "thinai": "neithal",
    "summary_en": "Five-stage chank bangle reduction sequence (Turbinella pyrum): apex knocking with a hammerstone, body-whorl lip trimming, perpendicular-to-axis ring sectioning with a hand-drawn crescent-arc saw whose 4 to 6 cm chord sweeps a 0.8 to 1.2 mm kerf at roughly 60 to 90 strokes per minute under a wet quartz-sand slurry, columella core knock-out with an iron drift, and inner-bore truing on a tapered iron mandrel followed by outer-face grinding on a sandstone slab; one adult shell yields 2 to 4 rings.",
    "summary_ta": "வெண்சங்கு வளையல் உருவாக்கத்தின் ஐந்து படிகள்: சுத்தியல் கல்லால் உச்சி தட்டி நீக்குதல், உதடு செதுக்குதல், ஈர மணல் கலவையுடன் கைவளைவாளால் அச்சுக்குச் செங்குத்தாக 0.8 முதல் 1.2 மி.மீ. அறுப்புத் தடத்தில் வளையம் அறுத்தல், இரும்பு உந்துகோலால் நடு அச்சுத் தண்டு நீக்குதல், கூம்பு இரும்பு உருளையில் உள்வட்டம் சீராக்கி மணற்கல் பலகையில் வெளிப்புறம் தேய்த்தல்.",
    "sources": [
      "J. Hornell, The Sacred Chank of India (Madras Fisheries Bulletin 7, 1914)",
      "J. M. Kenoyer, Shell Working Industries of the Indus Civilization (1983)",
      "Tamil Nadu State Department of Archaeology, Korkai and Alagankulam excavation reports"
    ],
    "content": "---\nslug: technology-turbinella-pyrum-sacred-chank-curved-saw-bangle-sectioning-and-grinding-technology\ncategory: technology\nname_en: Turbinella pyrum Sacred Chank Curved-Saw Bangle Sectioning & Grinding Technology\nname_ta: வெண்சங்கு வளைவாள் வளையல் அறுப்பு மற்றும் தேய்ப்புத் தொழில்நுட்பம்\nera: Iron Age to Modern Era\nyear_start: -600\nyear_end: 2026\nthinai: neithal\nsummary_en: Five-stage chank bangle reduction sequence (Turbinella pyrum): apex knocking with a hammerstone, body-whorl lip trimming, perpendicular-to-axis ring sectioning with a hand-drawn crescent-arc saw whose 4 to 6 cm chord sweeps a 0.8 to 1.2 mm kerf at roughly 60 to 90 strokes per minute under a wet quartz-sand slurry, columella core knock-out with an iron drift, and inner-bore truing on a tapered iron mandrel followed by outer-face grinding on a sandstone slab; one adult shell yields 2 to 4 rings.\nsummary_ta: வெண்சங்கு வளையல் உருவாக்கத்தின் ஐந்து படிகள்: சுத்தியல் கல்லால் உச்சி தட்டி நீக்குதல், உதடு செதுக்குதல், ஈர மணல் கலவையுடன் கைவளைவாளால் அச்சுக்குச் செங்குத்தாக 0.8 முதல் 1.2 மி.மீ. அறுப்புத் தடத்தில் வளையம் அறுத்தல், இரும்பு உந்துகோலால் நடு அச்சுத் தண்டு நீக்குதல், கூம்பு இரும்பு உருளையில் உள்வட்டம் சீராக்கி மணற்கல் பலகையில் வெளிப்புறம் தேய்த்தல்.\nsources:\n  - J. Hornell, The Sacred Chank of India (Madras Fisheries Bulletin 7, 1914)\n  - J. M. Kenoyer, Shell Working Industries of the Indus Civilization (1983)\n  - Tamil Nadu State Department of Archaeology, Korkai and Alagankulam excavation reports\n---\n\n# Turbinella pyrum Sacred Chank Curved-Saw Bangle Sectioning & Grinding Technology\n\nThe sacred chank (*Turbinella pyrum*, Tamil *sangu* / சங்கு, *valai* / வளை for the bangle) was the raw material for the most widely traded shell ornament of early South Asia: the plain or incised white bangle. From Indus sites (Nageshwar, Chanhudaro) to Sangam ports (Korkai, Alagankulam, Arikamedu), the reduction sequence stayed remarkably stable. The Tamil craft is called *sangu aruththal* (சங்கு அறுத்தல், \"chank sawing\"), and Sangam poets repeatedly describe the finished ring as *arampōḻ avvaḷai* (அரம்போழ் அவ்வளை), \"the lovely bangle split by the saw\".\n\n### 1. Stage I: Apex Knocking and Lip Trimming\n- The shell is soaked in sea water to keep the organic periostracum and conchiolin matrix plastic, which reduces chipping.\n- A rounded hammerstone (or iron hammer in later levels) knocks off the spire and apex. The siphonal canal and the thin outer lip are trimmed so that only the thick body whorl remains as a rough cylinder.\n- Korkai and Alagankulam waste dumps contain hundreds of detached apices with fresh conchoidal fracture scars: the signature of this first stage.\n\n### 2. Stage II: Ring Sectioning with the Crescent-Arc Saw\n- The body-whorl cylinder is clamped against a wooden block or held between the worker's feet, with the columella axis horizontal.\n- The saw is a thin crescent-shaped blade (bronze in early phases, iron later) with a chord of 4 to 6 cm and a radius of curvature close to that of the shell's outer surface. Because the blade arc matches the shell, every stroke keeps the cutting edge in contact along a long arc rather than a single point, distributing load and preventing the blade from wandering.\n- The blade is either finely toothed or toothless. In both cases cutting is effectively **three-body abrasion**: wet quartz-sand slurry (Mohs 7) fed into the kerf does the work on aragonite (Mohs 3.5 to 4). Teeth serve mainly to carry slurry into the cut.\n- Kerf width runs from 0.8 to 1.2 mm. At 60 to 90 strokes per minute, an experienced *sangu aruppōr* (சங்கு அறுப்போர்) sections a full ring in 10 to 20 minutes. Cuts are made **perpendicular to the columella axis**, giving 2 to 4 rings per adult shell depending on whorl height.\n- Water spraying cools the blade and flushes debris. Overheating aragonite above about 300 degrees Celsius would begin the aragonite-to-calcite transition and make the ring chalky; wet sawing prevents this.\n\n### 3. Stage III: Columella Core Knock-Out\n- Each sawn ring still contains a segment of the solid central pillar (columella). It is driven out with an iron drift or punch struck against a wooden anvil with a central hole.\n- The discarded columella segments, showing parallel saw facets on both ends, are the most diagnostic waste product of the industry (see the artifact dossier on columella cores).\n\n### 4. Stage IV: Mandrel Truing and Face Grinding\n- The rough ring is slipped over a tapered iron or hardwood mandrel. Rotating it against a sandstone or granite rubber trues the inner bore to a circle and sets the wrist size (typically 5.5 to 6.5 cm internal diameter).\n- The two cut faces are then ground flat on a wet sandstone slab with a figure-eight motion, and the outer convex face is rounded.\n- Final smoothing uses progressively finer sand and powdered brick, leaving a surface ready for incising and lac inlay.\n\n### 5. Yields and Losses\n- Breakage of 15 to 30 percent at the sawing stage is typical in ethnographic Bengal *shankhari* workshops, which preserve the same toolkit.\n- Every adult shell therefore produces four waste classes: apex, lip fragments, columella cores and sawdust, each identifiable in excavated middens.\n"
  },
  {
    "slug": "technology-chank-bangle-surface-grooving-vermilion-lac-inlay-and-quartz-abrasive-polishing-technology",
    "file": "technology-chank-bangle-surface-grooving-vermilion-lac-inlay-and-quartz-abrasive-polishing-technology.md",
    "category": "technology",
    "name_en": "Chank Bangle Surface Grooving, Vermilion-Lac Inlay & Quartz-Abrasive Polishing Technology",
    "name_ta": "சங்கு வளையல் மேற்பரப்புக் கீறல், சாதிலிங்க-அரக்குப் பதிப்பு மற்றும் படிக மணல் மெருகூட்டல் தொழில்நுட்பம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "neithal",
    "summary_en": "Decorative finishing of sawn chank bangles: chevron, herringbone and twisted-rope grooves 0.3 to 0.6 mm deep cut with a triangular-section iron graver along a scribed guide line, then packed with hot Kerria lacca stick-lac compounded 3:1 with ground cinnabar (mercuric sulphide, sadhilingam) or red-ochre hematite, scraped flush once cool, and lapped with graded quartz flour then dry-buffed with soft cloth and powdered cuttlebone to restore the porcellaneous white aragonite gloss.",
    "summary_ta": "அறுக்கப்பட்ட சங்கு வளையல்களின் அலங்கார முடிவு: முக்கோண இரும்பு உளியால் 0.3 முதல் 0.6 மி.மீ. ஆழமான கோணக்கீறல், மீன்முள் கீறல், முறுக்குக் கயிற்றுக் கீறல்கள் செதுக்கி, சூடான கொம்பரக்குடன் 3:1 விகிதத்தில் சாதிலிங்கம் அல்லது செம்மண் கலந்து நிரப்பி, குளிர்ந்ததும் சுரண்டி, படிக மணல் மாவு மற்றும் கடல்நுரை எலும்புத் தூளால் மெருகேற்றுதல்.",
    "sources": [
      "J. Hornell, The Sacred Chank of India (1914)",
      "Kurunthokai and Akananuru references to the white valai bangle",
      "Ethnographic studies of the Bengal shankhari bangle craft"
    ],
    "content": "---\nslug: technology-chank-bangle-surface-grooving-vermilion-lac-inlay-and-quartz-abrasive-polishing-technology\ncategory: technology\nname_en: Chank Bangle Surface Grooving, Vermilion-Lac Inlay & Quartz-Abrasive Polishing Technology\nname_ta: சங்கு வளையல் மேற்பரப்புக் கீறல், சாதிலிங்க-அரக்குப் பதிப்பு மற்றும் படிக மணல் மெருகூட்டல் தொழில்நுட்பம்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: neithal\nsummary_en: Decorative finishing of sawn chank bangles: chevron, herringbone and twisted-rope grooves 0.3 to 0.6 mm deep cut with a triangular-section iron graver along a scribed guide line, then packed with hot Kerria lacca stick-lac compounded 3:1 with ground cinnabar (mercuric sulphide, sadhilingam) or red-ochre hematite, scraped flush once cool, and lapped with graded quartz flour then dry-buffed with soft cloth and powdered cuttlebone to restore the porcellaneous white aragonite gloss.\nsummary_ta: அறுக்கப்பட்ட சங்கு வளையல்களின் அலங்கார முடிவு: முக்கோண இரும்பு உளியால் 0.3 முதல் 0.6 மி.மீ. ஆழமான கோணக்கீறல், மீன்முள் கீறல், முறுக்குக் கயிற்றுக் கீறல்கள் செதுக்கி, சூடான கொம்பரக்குடன் 3:1 விகிதத்தில் சாதிலிங்கம் அல்லது செம்மண் கலந்து நிரப்பி, குளிர்ந்ததும் சுரண்டி, படிக மணல் மாவு மற்றும் கடல்நுரை எலும்புத் தூளால் மெருகேற்றுதல்.\nsources:\n  - J. Hornell, The Sacred Chank of India (1914)\n  - Kurunthokai and Akananuru references to the white valai bangle\n  - Ethnographic studies of the Bengal shankhari bangle craft\n---\n\n# Chank Bangle Surface Grooving, Vermilion-Lac Inlay & Quartz-Abrasive Polishing Technology\n\nA plain sawn chank ring is an ornament; an incised ring with red inlay is a social signal. From Sangam-period levels onward, chank bangles found at Korkai, Alagankulam and Arikamedu carry incised geometric bands. The colour contrast between the porcellaneous white of polished aragonite and the deep red of a cinnabar-lac filling was the craft's aesthetic signature.\n\n### 1. Layout and Scribing\n- The ground ring is mounted on a wooden mandrel so it can be rotated by hand.\n- The craftsman scribes guide lines with a fine iron point: a central circumferential line and two border lines 2 to 4 mm on either side.\n- Motif families attested on excavated pieces: **chevrons** (V-bands), **herringbone**, **twisted rope** (diagonal hatch alternating direction), **ladder bands**, and occasional **floral rosettes** on wide bridal bangles.\n\n### 2. Groove Cutting\n- Grooves are cut with an iron graver ground to a triangular (V) section, pushed or rocked along the guide line.\n- Depth is held to 0.3 to 0.6 mm. Deeper cuts risk cleaving along the shell's crossed-lamellar planes; shallower cuts will not key the inlay.\n- Aragonite at Mohs 3.5 to 4 is soft enough to cut cleanly with carbon steel or work-hardened iron, but the shell's internal lamellar fabric means the cut must run **across** the growth bands, not along them, to avoid spalling.\n- Groove walls are cleaned with a fine bristle brush and sea water to remove powder that would weaken adhesion.\n\n### 3. Inlay Compounding\n- **Binder:** stick-lac from the lac insect (*Kerria lacca*, Tamil *arakku* / அரக்கு), melted and strained. Shellac is a polyester of aleuritic and shellolic acids that softens near 75 degrees Celsius and sets hard and glossy on cooling.\n- **Pigment:** finely ground cinnabar (mercuric sulphide, Tamil *sadhilingam* / சாதிலிங்கம்) gives the brilliant vermilion; cheaper bangles use red ochre (hematite, *kaavi*). A typical mix is about three parts lac to one part pigment by weight.\n- The compound is formed into pencil-like sticks.\n\n### 4. Insetting\n- The ring is warmed over a charcoal brazier so the lac will flow and wet the aragonite.\n- The heated lac stick is rubbed along the groove, filling it proud of the surface.\n- Once cool, the excess is scraped flush with a thin iron blade held nearly flat.\n\n### 5. Abrasive Polishing Sequence\n- **Lapping:** graded quartz flour (sieved river sand ground to a fine powder) on wet leather or a soft wooden lap removes scraper marks from both shell and inlay.\n- **Final buffing:** dry cloth with powdered cuttlebone (*kadal nurai*) or fine lime brings up the satin, slightly translucent gloss of aragonite.\n- Abrasive must be finer than the lac's own particle size, or it will drag pigment out of the grooves and smear pink haloes onto the white.\n\n### 6. Durability\n- Excavated bangles often retain traces of red in the grooves after two millennia, especially where cinnabar (chemically stable) rather than ochre was used.\n- Lac inlay can be renewed by a craftsman, and medieval texts mention bangle-sellers who re-filled faded bangles at weekly markets.\n"
  },
  {
    "slug": "concept-calcium-carbonate-aragonite-lamellar-microstructure-and-fracture-toughness-of-turbinella-pyrum",
    "file": "concept-calcium-carbonate-aragonite-lamellar-microstructure-and-fracture-toughness-of-turbinella-pyrum.md",
    "category": "concept",
    "name_en": "Calcium Carbonate Aragonite Crossed-Lamellar Microstructure & Fracture Toughness of Turbinella pyrum",
    "name_ta": "வெண்சங்கின் கால்சியம் கார்பனேட் அரகோனைட் குறுக்கடுக்கு நுண்கட்டமைப்பு மற்றும் முறிவு உறுதி",
    "era": "Natural History",
    "year_start": -600,
    "year_end": 2026,
    "thinai": "neithal",
    "summary_en": "Materials science of the chank shell wall: about 99 percent orthorhombic aragonite (CaCO3) with under 1 percent conchiolin protein, arranged in a three-level hierarchical crossed-lamellar architecture (first-order lamels tens of micrometres wide, second-order lamels tilted about plus or minus 45 degrees, third-order aragonite laths 0.1 to 0.3 micrometres thick); crack deflection, channel cracking, lamel pull-out and organic-interface bridging raise the work of fracture by roughly two to three orders of magnitude over monolithic aragonite, explaining why the shell must be sawn rather than split.",
    "summary_ta": "சங்கின் சுவர் பொருளியல்: சுமார் 99 சதவீதம் சாய்சதுர அரகோனைட், 1 சதவீதத்துக்கும் குறைவான கொங்கியோலின் புரதம்; மூன்று நிலை குறுக்கடுக்கு கட்டமைப்பு; விரிசல் திசைதிருப்பல், அடுக்கு இழுபடுதல், கரிம இடைமுகப் பாலம் ஆகியவை முறிவு வேலையை நூறு முதல் ஆயிரம் மடங்கு உயர்த்துவதால் சங்கைப் பிளக்க முடியாது, அறுக்க வேண்டும்.",
    "sources": [
      "S. Kamat, X. Su, R. Ballarini, A. H. Heuer, Structural basis for the fracture toughness of the shell of the conch Strombus gigas (Nature, 2000)",
      "J. D. Currey and A. J. Kohn, Fracture in the crossed-lamellar structure of Conus shells (1976)",
      "J. Hornell, The Sacred Chank of India (1914)"
    ],
    "content": "---\nslug: concept-calcium-carbonate-aragonite-lamellar-microstructure-and-fracture-toughness-of-turbinella-pyrum\ncategory: concept\nname_en: Calcium Carbonate Aragonite Crossed-Lamellar Microstructure & Fracture Toughness of Turbinella pyrum\nname_ta: வெண்சங்கின் கால்சியம் கார்பனேட் அரகோனைட் குறுக்கடுக்கு நுண்கட்டமைப்பு மற்றும் முறிவு உறுதி\nera: Natural History\nyear_start: -600\nyear_end: 2026\nthinai: neithal\nsummary_en: Materials science of the chank shell wall: about 99 percent orthorhombic aragonite (CaCO3) with under 1 percent conchiolin protein, arranged in a three-level hierarchical crossed-lamellar architecture (first-order lamels tens of micrometres wide, second-order lamels tilted about plus or minus 45 degrees, third-order aragonite laths 0.1 to 0.3 micrometres thick); crack deflection, channel cracking, lamel pull-out and organic-interface bridging raise the work of fracture by roughly two to three orders of magnitude over monolithic aragonite, explaining why the shell must be sawn rather than split.\nsummary_ta: சங்கின் சுவர் பொருளியல்: சுமார் 99 சதவீதம் சாய்சதுர அரகோனைட், 1 சதவீதத்துக்கும் குறைவான கொங்கியோலின் புரதம்; மூன்று நிலை குறுக்கடுக்கு கட்டமைப்பு; விரிசல் திசைதிருப்பல், அடுக்கு இழுபடுதல், கரிம இடைமுகப் பாலம் ஆகியவை முறிவு வேலையை நூறு முதல் ஆயிரம் மடங்கு உயர்த்துவதால் சங்கைப் பிளக்க முடியாது, அறுக்க வேண்டும்.\nsources:\n  - S. Kamat, X. Su, R. Ballarini, A. H. Heuer, Structural basis for the fracture toughness of the shell of the conch Strombus gigas (Nature, 2000)\n  - J. D. Currey and A. J. Kohn, Fracture in the crossed-lamellar structure of Conus shells (1976)\n  - J. Hornell, The Sacred Chank of India (1914)\n---\n\n# Calcium Carbonate Aragonite Crossed-Lamellar Microstructure & Fracture Toughness of Turbinella pyrum\n\nWhy did ancient Tamil craftsmen invest in saws, slurry and hours of labour rather than simply splitting the chank? The answer lies in the shell's microstructure, which is one of nature's toughest ceramic composites.\n\n### 1. Composition\n- The shell wall of *Turbinella pyrum* is about 99 percent calcium carbonate in the **aragonite** polymorph (orthorhombic, density 2.93 g/cm3, Mohs hardness 3.5 to 4).\n- Less than 1 percent is organic matrix (conchiolin: chitin, glycoproteins and acidic proteins), which acts as interfacial glue between crystals.\n- The porcellaneous outer and inner layers give the shell its milky, slightly translucent white lustre, which Sangam poets compared to moonlight and to the white of a swan.\n\n### 2. Three-Level Crossed-Lamellar Architecture\n- **First-order lamels:** long plates tens of micrometres wide and hundreds of micrometres long, stacked like planks. Adjacent first-order lamels alternate orientation.\n- **Second-order lamels:** inside each first-order lamel, parallel plates tilted at roughly plus or minus 45 degrees, alternating between neighbouring first-order lamels. This creates a woven, plywood-like fabric.\n- **Third-order lamels:** individual aragonite laths about 0.1 to 0.3 micrometres thick, sheathed in organic matrix.\n- In the body whorl, three macro-layers (inner, middle, outer) alternate their first-order orientation by about 90 degrees, adding a fourth level of cross-ply.\n\n### 3. Toughening Mechanisms\n- **Crack deflection:** a crack running into the shell meets planes at 45 and 90 degrees and is forced to zig-zag, greatly lengthening its path.\n- **Channel cracking:** many small microcracks form harmlessly in the middle layer, dissipating energy before a single catastrophic crack can run.\n- **Lamel pull-out and crack bridging:** third-order laths and organic ligaments bridge the crack wake, much like fibres in a composite.\n- The result is a work of fracture roughly two to three orders of magnitude higher than monolithic geological aragonite (measured for the analogous crossed-lamellar conch *Strombus gigas*).\n\n### 4. Consequences for the Craftsman\n- **Splitting fails:** a hammer blow on the body whorl produces an irregular, jagged break rather than a clean ring. Hence controlled **abrasive sawing** is the only reliable way to section bangle blanks.\n- **Saw direction matters:** sawing perpendicular to the columella cuts across the first-order lamels, which is mechanically efficient and leaves smooth faces.\n- **Heat sensitivity:** aragonite is metastable; heating above about 300 to 400 degrees Celsius converts it to calcite and burns off the organic matrix, turning the shell chalky and brittle. Wet sawing and cool grinding protect the ring.\n- **Durability in wear:** the same toughening lets a thin chank bangle survive years of daily wear, matching its symbolic role as an enduring marital token.\n\n### 5. The Columella\n- The central columella is the densest and least porous part of the shell, with the same crossed-lamellar fabric wound helically. It is too thick to use as a bangle wall and is knocked out as waste, though columella segments were sometimes turned into beads.\n"
  },
  {
    "slug": "concept-sangam-chank-bangle-symbolism-marital-chastity-and-thalaivan-separation-wasting-aesthetics",
    "file": "concept-sangam-chank-bangle-symbolism-marital-chastity-and-thalaivan-separation-wasting-aesthetics.md",
    "category": "concept",
    "name_en": "Sangam Chank Bangle Symbolism: Marital Chastity & Thalaivan-Separation Wasting Aesthetics",
    "name_ta": "சங்க இலக்கியத்தில் சங்கு வளையல் குறியீடு: கற்பு மற்றும் தலைவன் பிரிவில் வளை நெகிழ்தல் அழகியல்",
    "era": "Sangam Era",
    "year_start": -300,
    "year_end": 300,
    "thinai": "palai",
    "summary_en": "Akam poetic convention in which the heroine's white chank bangle (valai) is an index of love and fidelity: during the thalaivan's separation (pirivu) her forearm wastes with pasalai pallor so that the bangles loosen and slip off (valai negizhthal, nekizh thodi), revealing her grief to the foster mother and friend (thozhi); the unbroken bangle signals karpu (marital chastity), and breaking or removing it marks widowhood.",
    "summary_ta": "அகப் பாடல் மரபில் தலைவியின் வெண்சங்கு வளை காதல் மற்றும் கற்பின் அடையாளம்: தலைவன் பிரிவின்போது பசலை பாய்ந்து தோள் மெலிந்து வளை நெகிழ்ந்து கழன்று விழுதல் அவளது துயரைத் தோழிக்கும் செவிலிக்கும் வெளிப்படுத்துகிறது; உடையாத வளை கற்பைக் குறிக்கும்; வளை உடைத்தல் கைம்மையைக் குறிக்கும்.",
    "sources": [
      "Kurunthokai (anthology of short akam poems)",
      "Akananuru and Ainkurunuru",
      "Tolkappiyam, Porulathikaram (Karpiyal, Kalaviyal)"
    ],
    "content": "---\nslug: concept-sangam-chank-bangle-symbolism-marital-chastity-and-thalaivan-separation-wasting-aesthetics\ncategory: concept\nname_en: Sangam Chank Bangle Symbolism: Marital Chastity & Thalaivan-Separation Wasting Aesthetics\nname_ta: சங்க இலக்கியத்தில் சங்கு வளையல் குறியீடு: கற்பு மற்றும் தலைவன் பிரிவில் வளை நெகிழ்தல் அழகியல்\nera: Sangam Era\nyear_start: -300\nyear_end: 300\nthinai: palai\nsummary_en: Akam poetic convention in which the heroine's white chank bangle (valai) is an index of love and fidelity: during the thalaivan's separation (pirivu) her forearm wastes with pasalai pallor so that the bangles loosen and slip off (valai negizhthal, nekizh thodi), revealing her grief to the foster mother and friend (thozhi); the unbroken bangle signals karpu (marital chastity), and breaking or removing it marks widowhood.\nsummary_ta: அகப் பாடல் மரபில் தலைவியின் வெண்சங்கு வளை காதல் மற்றும் கற்பின் அடையாளம்: தலைவன் பிரிவின்போது பசலை பாய்ந்து தோள் மெலிந்து வளை நெகிழ்ந்து கழன்று விழுதல் அவளது துயரைத் தோழிக்கும் செவிலிக்கும் வெளிப்படுத்துகிறது; உடையாத வளை கற்பைக் குறிக்கும்; வளை உடைத்தல் கைம்மையைக் குறிக்கும்.\nsources:\n  - Kurunthokai (anthology of short akam poems)\n  - Akananuru and Ainkurunuru\n  - Tolkappiyam, Porulathikaram (Karpiyal, Kalaviyal)\n---\n\n# Sangam Chank Bangle Symbolism: Marital Chastity & Thalaivan-Separation Wasting Aesthetics\n\nIn the *akam* (interior, love) poetry of the Sangam anthologies, few objects carry as much emotional weight as the white chank bangle, *valai* (வளை) or *thodi* (தொடி). It is simultaneously a material product of the Neithal coast's sawing workshops and a literary instrument that makes an invisible emotion visible.\n\n### 1. The Bangle as Body Index\n- The poets treat the heroine's (*thalaivi*) body as a gauge of her inner state. When her beloved (*thalaivan*) leaves on a journey for wealth, war or embassy (*pirivu*), she pines.\n- Her shoulders and forearms grow thin (*thol meliyal*), a sallow pallor called *pasalai* (பசலை) spreads over her skin, and her bangles, sized to a healthy wrist, **loosen and slip** (*valai negizhthal* / வளை நெகிழ்தல்).\n- The slipping bangle is a public sign. The foster mother (*sevili*) and the friend (*thozhi*) read it as proof of a hidden love, and many poems are framed as the friend's speech pointing at the loosened bangle.\n\n### 2. Recurring Formulae\n- *Arampōḻ avvaḷai* (அரம்போழ் அவ்வளை), \"the lovely bangle split by the saw\", appears across the anthologies. It foregrounds the craft origin of the ornament and its finely sawn edge.\n- *Nekizh thodi* (நெகிழ் தொடி), \"the slipping bracelet\", and *irai nekizh valai*, \"the bangle slipping from the wrist-joint\", are standard epithets for the separated heroine.\n- In the Kurunthokai, the heroine or her friend often complains that the absent lover has \"taken\" the bangles, since it is his absence that makes them fall.\n\n### 3. Chastity (*Karpu*) and Marriage\n- In the *karpu* (married life) phase codified by Tolkappiyam, the bangle stays on the wrist as a token of fidelity. A wife's bangles are not removed while her husband lives.\n- Breaking or removing the bangles is a rite of widowhood. The puram (exterior) poems describing widows who have \"removed the bangle\" (*valai kazhiththal*) use the same ornament to mark the end of married life.\n- This parallels the Bengali *shankha* tradition, where the white chank bangle is the core marker of a married woman and is broken at widowhood.\n\n### 4. Aesthetic Logic\n- The sound of bangles (*valai oli*) signals the heroine's presence; silence of the bangles implies stillness, sleeplessness or absence.\n- The whiteness of the chank, compared with the moon, the swan and sea foam, contrasts with the darkening *pasalai* of the grieving body.\n- The mechanical fact that a rigid chank ring cannot be stretched or resized (it is sawn from a single whorl) is exactly what makes the slipping bangle a precise measure of wasting.\n\n### 5. Material-Literary Link\n- The convention presupposes a large, socially universal supply of chank bangles, consistent with the dense bangle waste at Korkai and Alagankulam and the Pandya monopoly over chank fisheries.\n"
  },
  {
    "slug": "concept-gulf-of-mannar-shallow-bank-chank-diving-ecology-and-columella-spiral-morphometry",
    "file": "concept-gulf-of-mannar-shallow-bank-chank-diving-ecology-and-columella-spiral-morphometry.md",
    "category": "concept",
    "name_en": "Gulf of Mannar Shallow-Bank Chank Diving Ecology & Columella Spiral Morphometry",
    "name_ta": "மன்னார் வளைகுடா ஆழமற்ற திட்டுச் சங்கு குளிப்பு சூழலியல் மற்றும் நடு அச்சுச் சுழல் அளவியல்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "neithal",
    "summary_en": "Ecology and morphometrics of Turbinella pyrum on the Gulf of Mannar and Palk Bay sandy-silt banks (paars) at 8 to 20 metres, where the carnivorous chank preys on polychaete worms and bivalves; breath-hold divers worked October to May between monsoons; shell grading uses body-whorl diameter (the 2.25 inch Hornell trade threshold), columella plait count (typically three to four oblique folds), whorl count and coiling direction, the rare sinistral valampuri being prized above dextral idampuri shells.",
    "summary_ta": "மன்னார் வளைகுடா மற்றும் பாக் விரிகுடாவின் 8 முதல் 20 மீட்டர் ஆழ மணல்-வண்டல் பாறுகளில் வாழும் வெண்சங்கின் சூழலியல் மற்றும் அளவியல்: பலசீட்டுப் புழுக்கள், இருவோட்டு உயிரிகளை உண்ணும் ஊனுண்ணிச் சங்கு; பருவமழைகளுக்கு இடையே அக்டோபர் முதல் மே வரை மூச்சடக்கிக் குளிப்பு; உடல்சுருள் விட்டம், நடு அச்சு மடிப்பு எண்ணிக்கை, சுருள் திசை அடிப்படையில் தரம் பிரித்தல்; அரிய வலம்புரி இடம்புரியினும் மதிப்புமிக்கது.",
    "sources": [
      "J. Hornell, The Sacred Chank of India (1914)",
      "Central Marine Fisheries Research Institute (CMFRI) bulletins on Gulf of Mannar chank beds",
      "Madras Fisheries Department chank fishery reports"
    ],
    "content": "---\nslug: concept-gulf-of-mannar-shallow-bank-chank-diving-ecology-and-columella-spiral-morphometry\ncategory: concept\nname_en: Gulf of Mannar Shallow-Bank Chank Diving Ecology & Columella Spiral Morphometry\nname_ta: மன்னார் வளைகுடா ஆழமற்ற திட்டுச் சங்கு குளிப்பு சூழலியல் மற்றும் நடு அச்சுச் சுழல் அளவியல்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: neithal\nsummary_en: Ecology and morphometrics of Turbinella pyrum on the Gulf of Mannar and Palk Bay sandy-silt banks (paars) at 8 to 20 metres, where the carnivorous chank preys on polychaete worms and bivalves; breath-hold divers worked October to May between monsoons; shell grading uses body-whorl diameter (the 2.25 inch Hornell trade threshold), columella plait count (typically three to four oblique folds), whorl count and coiling direction, the rare sinistral valampuri being prized above dextral idampuri shells.\nsummary_ta: மன்னார் வளைகுடா மற்றும் பாக் விரிகுடாவின் 8 முதல் 20 மீட்டர் ஆழ மணல்-வண்டல் பாறுகளில் வாழும் வெண்சங்கின் சூழலியல் மற்றும் அளவியல்: பலசீட்டுப் புழுக்கள், இருவோட்டு உயிரிகளை உண்ணும் ஊனுண்ணிச் சங்கு; பருவமழைகளுக்கு இடையே அக்டோபர் முதல் மே வரை மூச்சடக்கிக் குளிப்பு; உடல்சுருள் விட்டம், நடு அச்சு மடிப்பு எண்ணிக்கை, சுருள் திசை அடிப்படையில் தரம் பிரித்தல்; அரிய வலம்புரி இடம்புரியினும் மதிப்புமிக்கது.\nsources:\n  - J. Hornell, The Sacred Chank of India (1914)\n  - Central Marine Fisheries Research Institute (CMFRI) bulletins on Gulf of Mannar chank beds\n  - Madras Fisheries Department chank fishery reports\n---\n\n# Gulf of Mannar Shallow-Bank Chank Diving Ecology & Columella Spiral Morphometry\n\nThe raw material of the Tamil bangle industry came from a narrow stretch of sea: the shallow banks of the Gulf of Mannar and Palk Bay between Rameswaram, Tuticorin and the north-western coast of Sri Lanka. The ecology of these banks determined where chank divers worked, when, and what quality of shell reached the sawing sheds.\n\n### 1. Habitat\n- *Turbinella pyrum* is a large carnivorous gastropod (family Turbinellidae) living on sandy and silty-sand bottoms, often near seagrass and among the coral-rubble banks locally called *paar* (பார்).\n- Productive beds lie at depths of about 8 to 20 metres (roughly 4 to 11 fathoms), shallow enough for breath-hold diving.\n- The chank burrows partly into sand and hunts polychaete worms and small bivalves. It is most active and most easily found when water is clear.\n\n### 2. Diving Season and Technique\n- Fishing runs in the calm inter-monsoon windows, roughly October to May, avoiding the turbid south-west monsoon swell.\n- Divers (*kulikkaarar*, of the Parathavar coastal communities) descend on a weighted stone with a rope, stay down for about 50 to 80 seconds, and gather 1 to 3 shells per dive into a net bag.\n- A good diver might make 40 to 60 dives a day. Unlike the pearl fishery, which is concentrated into a short boom season on oyster beds (*paars*), chank fishing is steady, low-volume and spread across many banks.\n\n### 3. Morphometrics Used in Grading\n- **Body-whorl diameter:** the main trade measure, since it fixes the bangle sizes the shell can yield. Hornell records a colonial minimum size around 2.25 inches (about 5.7 cm) for legal sale; smaller shells were returned to the sea.\n- **Columella plaits:** the columella carries typically three to four oblique folds (plicae). Plait form and count help separate *T. pyrum* from related species and were used informally to judge maturity.\n- **Whorl count and spire height:** a long, heavy body whorl with a low spire gives more rings per shell.\n- **Coiling direction:** nearly all shells are **dextral** (opening on the right when held spire up), called *idampuri* (இடம்புரி) in Tamil usage. A tiny fraction (well under 1 in 100,000) are **sinistral** and called *valampuri* (வலம்புரி). Valampuri shells are sacred to Vishnu and Lakshmi and were never sawn; they were reserved for temple and royal treasuries.\n\n### 4. Shell Condition\n- Live-collected shells have a brown periostracum and an unaltered porcellaneous wall; these are preferred for bangles.\n- **Dead or \"worm-eaten\" shells** bored by sponges (*Cliona*) and polychaetes are graded down, as the borings ruin the ring wall.\n\n### 5. Sustainability and Monopoly\n- Because the beds are finite and slow to recover, Pandya and later Nayak and colonial authorities treated the chank fishery as a state monopoly, leasing banks and taxing every shell landed.\n"
  },
  {
    "slug": "artifact-toothed-curved-bronze-chank-saws-iron-mandrels-and-chank-waste-columella-cores",
    "file": "artifact-toothed-curved-bronze-chank-saws-iron-mandrels-and-chank-waste-columella-cores.md",
    "category": "artifact",
    "name_en": "Toothed Curved Bronze Chank Saws, Iron Mandrels & Chank-Waste Columella Cores",
    "name_ta": "பல்லுள்ள வளைந்த வெண்கலச் சங்கு வாள்கள், இரும்பு உருளைகள் மற்றும் சங்குக் கழிவு நடு அச்சுத் தண்டுகள்",
    "era": "Iron Age to Medieval Era",
    "year_start": -600,
    "year_end": 1300,
    "thinai": "neithal",
    "summary_en": "Toolkit and debitage of chank workshops: thin crescent-shaped bronze (later iron) saw blades with fine teeth and wooden grips, tapered iron mandrels and drifts for bore truing and core knock-out, and the diagnostic waste stream of discarded columella cores bearing parallel saw facets at both ends, struck apices, lip flakes and half-sawn rejects recovered in workshop middens at Korkai, Alagankulam, Kaveripattinam and Arikamedu.",
    "summary_ta": "சங்குத் தொழிற்கூடக் கருவிகளும் கழிவுகளும்: மெல்லிய பிறை வடிவ வெண்கல (பின்னர் இரும்பு) பல்லுள்ள வாள்கள், உள்வட்டம் சீராக்கவும் நடு அச்சு நீக்கவும் கூம்பு இரும்பு உருளைகள், உந்துகோல்கள்; இரு முனையிலும் இணை அறுப்புத் தடங்கள் கொண்ட நடு அச்சுத் தண்டுக் கழிவுகள், உச்சிகள், உதட்டுச் சில்லுகள், பாதி அறுத்த நிராகரிப்புகள் கொற்கை, அழகன்குளம், காவிரிப்பூம்பட்டினம், அரிக்கமேட்டில் கிடைத்தன.",
    "sources": [
      "Tamil Nadu State Department of Archaeology, Korkai excavation report",
      "Tamil Nadu State Department of Archaeology, Alagankulam excavation reports",
      "J. M. Kenoyer, Shell Working Industries of the Indus Civilization (1983)"
    ],
    "content": "---\nslug: artifact-toothed-curved-bronze-chank-saws-iron-mandrels-and-chank-waste-columella-cores\ncategory: artifact\nname_en: Toothed Curved Bronze Chank Saws, Iron Mandrels & Chank-Waste Columella Cores\nname_ta: பல்லுள்ள வளைந்த வெண்கலச் சங்கு வாள்கள், இரும்பு உருளைகள் மற்றும் சங்குக் கழிவு நடு அச்சுத் தண்டுகள்\nera: Iron Age to Medieval Era\nyear_start: -600\nyear_end: 1300\nthinai: neithal\nsummary_en: Toolkit and debitage of chank workshops: thin crescent-shaped bronze (later iron) saw blades with fine teeth and wooden grips, tapered iron mandrels and drifts for bore truing and core knock-out, and the diagnostic waste stream of discarded columella cores bearing parallel saw facets at both ends, struck apices, lip flakes and half-sawn rejects recovered in workshop middens at Korkai, Alagankulam, Kaveripattinam and Arikamedu.\nsummary_ta: சங்குத் தொழிற்கூடக் கருவிகளும் கழிவுகளும்: மெல்லிய பிறை வடிவ வெண்கல (பின்னர் இரும்பு) பல்லுள்ள வாள்கள், உள்வட்டம் சீராக்கவும் நடு அச்சு நீக்கவும் கூம்பு இரும்பு உருளைகள், உந்துகோல்கள்; இரு முனையிலும் இணை அறுப்புத் தடங்கள் கொண்ட நடு அச்சுத் தண்டுக் கழிவுகள், உச்சிகள், உதட்டுச் சில்லுகள், பாதி அறுத்த நிராகரிப்புகள் கொற்கை, அழகன்குளம், காவிரிப்பூம்பட்டினம், அரிக்கமேட்டில் கிடைத்தன.\nsources:\n  - Tamil Nadu State Department of Archaeology, Korkai excavation report\n  - Tamil Nadu State Department of Archaeology, Alagankulam excavation reports\n  - J. M. Kenoyer, Shell Working Industries of the Indus Civilization (1983)\n---\n\n# Toothed Curved Bronze Chank Saws, Iron Mandrels & Chank-Waste Columella Cores\n\nArchaeologists rarely find the saws themselves, because metal was recycled. What they find in quantity is the **waste** the saws left behind. Together, the rare tools and the abundant debitage let us reconstruct the chank workshop.\n\n### 1. The Curved Saw\n- Blades are thin sheets (about 0.5 to 1 mm) of bronze in early contexts and iron in later ones, shaped as a crescent or segment of a circle with a chord of roughly 4 to 6 cm.\n- Some examples (and the ethnographic Bengal *karat*) have very fine teeth; others have a plain edge. In either case the cutting agent is the quartz-sand slurry carried into the kerf.\n- The blade is fixed into a wooden handle or a bow-shaped frame and pulled with both hands. Its curvature follows the outer surface of the chank body whorl.\n- Bronze, being softer than iron, wears quickly, so blades were constantly resharpened and replaced, which explains why so few survive.\n\n### 2. Iron Mandrels and Drifts\n- **Mandrels:** tapered iron or hardwood rods on which rough rings are slipped and turned while their inner bore is ground true. A taper lets one mandrel serve many wrist sizes.\n- **Drifts and punches:** short iron rods used to drive the columella segment out of each sawn ring, struck against a holed wooden anvil.\n- **Gravers:** small iron points with triangular tips for incising decorative grooves.\n- **Grinding slabs:** sandstone and granite slabs with shallow troughs worn by repeated face grinding, often found next to bangle waste.\n\n### 3. Columella Cores: the Diagnostic Waste\n- Each ring sawn from the body whorl contains a segment of the central pillar. Once knocked out, these cylindrical **columella cores** carry flat saw facets at both ends, with parallel striations from the blade.\n- Long sawn columellae preserving multiple facets (from serial cuts) let researchers measure kerf width (about 0.8 to 1.2 mm) and ring height, and therefore infer the bangle sizes produced.\n- Some columella cores were themselves drilled and turned into beads, so partly reworked cores also appear.\n\n### 4. Other Waste Classes\n- **Struck apices** with fresh fracture scars (stage I).\n- **Lip and siphonal-canal flakes** (stage I).\n- **Half-sawn rings and failed sections** broken along crossed-lamellar planes (stage II).\n- **Unfinished rings** with rough faces awaiting grinding (stage IV).\n- **Sawdust and fine shell powder**, sometimes forming lenses within the workshop floor.\n\n### 5. Sites\n- **Korkai:** excavations by the Tamil Nadu State Department of Archaeology recovered shell waste and sawn chank in levels dated by radiocarbon to around the 8th century BCE onward, together with bangle fragments.\n- **Alagankulam:** at the mouth of the Vaigai, large deposits of chank waste and unfinished bangles in early historic levels.\n- **Kaveripattinam and Arikamedu:** shell bangle fragments and worked chank in port contexts linked to Indian Ocean trade.\n"
  },
  {
    "slug": "artifact-incised-chank-bangles-shell-beads-and-conch-blowing-trumpets",
    "file": "artifact-incised-chank-bangles-shell-beads-and-conch-blowing-trumpets.md",
    "category": "artifact",
    "name_en": "Incised Chank Bangles, Shell Beads & Conch Blowing Trumpets",
    "name_ta": "செதுக்கிய சங்கு வளையல்கள், சங்கு மணிகள் மற்றும் ஊதும் சங்குகள்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "neithal",
    "summary_en": "Finished products of the Tamil chank industry: narrow and broad incised bangles with red-filled chevron bands, columella and body-whorl disc and barrel beads drilled with bow drills, and the sangu blowing trumpet made by grinding off the apex to form a 1 to 2 cm mouthpiece so the spiral cavity acts as a lip-buzzed resonating horn used in temple ritual, war (porch sangu) and processions, plus the valampuri conch kept as a sacred libation vessel.",
    "summary_ta": "தமிழ் சங்குத் தொழிலின் முடிவுப் பொருட்கள்: சிவப்பு நிரப்பிய கோணக்கீறல் வரிசைகளுடன் குறுகிய மற்றும் அகன்ற வளையல்கள், வில் துரப்பணத்தால் துளையிட்ட வட்ட மற்றும் உருளை மணிகள், உச்சியைத் தேய்த்து 1 முதல் 2 செ.மீ. ஊதுவாய் அமைத்து சுழல் குழியை ஒலி அதிர்வுக் கொம்பாக்கும் ஊதும் சங்கு; கோயில், போர், ஊர்வலங்களில் பயன்பாடு; வலம்புரிச் சங்கு புனித அபிடேகக் கலம்.",
    "sources": [
      "Tamil Nadu State Department of Archaeology, Korkai and Alagankulam excavation reports",
      "Purananuru and Pattinappalai references to the sangu",
      "J. Hornell, The Sacred Chank of India (1914)"
    ],
    "content": "---\nslug: artifact-incised-chank-bangles-shell-beads-and-conch-blowing-trumpets\ncategory: artifact\nname_en: Incised Chank Bangles, Shell Beads & Conch Blowing Trumpets\nname_ta: செதுக்கிய சங்கு வளையல்கள், சங்கு மணிகள் மற்றும் ஊதும் சங்குகள்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: neithal\nsummary_en: Finished products of the Tamil chank industry: narrow and broad incised bangles with red-filled chevron bands, columella and body-whorl disc and barrel beads drilled with bow drills, and the sangu blowing trumpet made by grinding off the apex to form a 1 to 2 cm mouthpiece so the spiral cavity acts as a lip-buzzed resonating horn used in temple ritual, war (porch sangu) and processions, plus the valampuri conch kept as a sacred libation vessel.\nsummary_ta: தமிழ் சங்குத் தொழிலின் முடிவுப் பொருட்கள்: சிவப்பு நிரப்பிய கோணக்கீறல் வரிசைகளுடன் குறுகிய மற்றும் அகன்ற வளையல்கள், வில் துரப்பணத்தால் துளையிட்ட வட்ட மற்றும் உருளை மணிகள், உச்சியைத் தேய்த்து 1 முதல் 2 செ.மீ. ஊதுவாய் அமைத்து சுழல் குழியை ஒலி அதிர்வுக் கொம்பாக்கும் ஊதும் சங்கு; கோயில், போர், ஊர்வலங்களில் பயன்பாடு; வலம்புரிச் சங்கு புனித அபிடேகக் கலம்.\nsources:\n  - Tamil Nadu State Department of Archaeology, Korkai and Alagankulam excavation reports\n  - Purananuru and Pattinappalai references to the sangu\n  - J. Hornell, The Sacred Chank of India (1914)\n---\n\n# Incised Chank Bangles, Shell Beads & Conch Blowing Trumpets\n\nThe chank workshop produced three families of finished object: bangles worn on the body, beads strung for ornament and trade, and whole conchs converted into sound-producing ritual instruments.\n\n### 1. Incised Bangles\n- **Narrow bangles** (4 to 8 mm wide) were worn in sets of many on each forearm and were the everyday ornament of women across social classes.\n- **Broad bangles** (15 to 30 mm wide), cut from the thickest part of the body whorl, carry the most elaborate incision: multiple chevron bands, rope twists and rosettes, filled with red cinnabar-lac.\n- Excavated fragments from Korkai and Alagankulam show polished inner bores, ground faces and parallel incised lines, often with surviving traces of red inlay.\n- Broken bangles were sometimes re-drilled at the ends and tied together, or ground into smaller rings for children.\n\n### 2. Shell Beads\n- **Columella beads:** sections of the dense central pillar were cut, perforated and ground into barrel or cylinder beads.\n- **Disc beads:** small flat discs sawn or snapped from body-whorl offcuts, drilled with a bow drill using a fine iron or chert bit and water-sand abrasive.\n- Beads were strung alone or alternating with carnelian, glass and gold, and travelled with Tamil merchants to Sri Lanka and South-East Asia.\n\n### 3. The Blowing Conch (*Sangu* as Trumpet)\n- To make a trumpet, the craftsman grinds off the apex of a whole shell to open a mouthpiece of about 1 to 2 cm diameter into the spiral cavity.\n- The player buzzes the lips against the mouthpiece as in a brass instrument. The tapering spiral bore acts as a resonating horn, producing a loud, sustained tone with a strong fundamental and a characteristic wavering overtone.\n- Uses attested in Tamil literature and practice:\n  - **War:** the *porch sangu* (war conch) signalled advance; Purananuru poems describe conchs and drums at the battle front.\n  - **Temple ritual:** conchs sound at dawn, during processions and at the waving of lamps.\n  - **Civic signals:** watchmen and processions in port cities like Kaveripattinam used conchs, as described in Pattinappalai.\n  - **Funerary rites:** the conch announces the passing and the cremation procession.\n- Decorated trumpets carry incised bands and sometimes metal mouthpiece mounts.\n\n### 4. The Valampuri Conch\n- The rare sinistral *valampuri* shell is not sawn or blown. It is mounted in silver or gold and used as a sacred vessel for pouring water or milk in temple *abhishekam* and royal rituals.\n- Tamil kings claimed the valampuri as a royal emblem of prosperity, and Pandya and later dynasties kept them in treasuries.\n\n### 5. Trade\n- Tamil chank bangles and beads circulated widely; chank was among the exports of the Pandya coast mentioned alongside pearls in classical accounts of the Erythraean trade.\n"
  },
  {
    "slug": "place-korkai-ancient-pandya-sacred-chank-sawing-and-shell-craft-haven",
    "file": "place-korkai-ancient-pandya-sacred-chank-sawing-and-shell-craft-haven.md",
    "category": "place",
    "name_en": "Korkai: Ancient Pandya Sacred Chank Sawing & Shell Craft Haven",
    "name_ta": "கொற்கை: பண்டைய பாண்டியச் சங்கு அறுப்பு மற்றும் சங்குக் கைவினைத் துறைமுகம்",
    "era": "Iron Age to Medieval Era",
    "year_start": -800,
    "year_end": 1300,
    "thinai": "neithal",
    "summary_en": "Korkai on the Tamirabarani estuary in Thoothukudi district, the early Pandya port called Kolchoi by the Periplus and Ptolemy, now about 6 km inland because of delta progradation; excavations in 1968-69 and 2019-21 recovered sawn chank, bangle debitage, Tamil-Brahmi sherds, ring wells and a brick structure, with radiocarbon dates around the 8th century BCE, supporting its role as the seat of the Pandya pearl and chank fishery and shell-sawing workshops.",
    "summary_ta": "தூத்துக்குடி மாவட்டத்தில் தாமிரபரணி கழிமுகத்திலுள்ள கொற்கை, பெரிப்ளசும் தாலமியும் கொல்கோய் என்றழைத்த முற்காலப் பாண்டியத் துறைமுகம்; கழிமுக வளர்ச்சியால் இப்போது கடலிலிருந்து சுமார் 6 கி.மீ. உள்ளே; 1968-69 மற்றும் 2019-21 அகழாய்வுகளில் அறுத்த சங்கு, வளையல் கழிவுகள், தமிழ்-பிராமி ஓடுகள், உறைகிணறுகள் கிடைத்தன; கதிரியக்கக் கரிமக் காலக்கணிப்பு கி.மு. 8ஆம் நூற்றாண்டு.",
    "sources": [
      "Periplus of the Erythraean Sea (Kolchoi)",
      "Ptolemy, Geography",
      "Tamil Nadu State Department of Archaeology, Korkai excavation reports (1968-69; 2019-21)"
    ],
    "content": "---\nslug: place-korkai-ancient-pandya-sacred-chank-sawing-and-shell-craft-haven\ncategory: place\nname_en: Korkai: Ancient Pandya Sacred Chank Sawing & Shell Craft Haven\nname_ta: கொற்கை: பண்டைய பாண்டியச் சங்கு அறுப்பு மற்றும் சங்குக் கைவினைத் துறைமுகம்\nera: Iron Age to Medieval Era\nyear_start: -800\nyear_end: 1300\nthinai: neithal\nsummary_en: Korkai on the Tamirabarani estuary in Thoothukudi district, the early Pandya port called Kolchoi by the Periplus and Ptolemy, now about 6 km inland because of delta progradation; excavations in 1968-69 and 2019-21 recovered sawn chank, bangle debitage, Tamil-Brahmi sherds, ring wells and a brick structure, with radiocarbon dates around the 8th century BCE, supporting its role as the seat of the Pandya pearl and chank fishery and shell-sawing workshops.\nsummary_ta: தூத்துக்குடி மாவட்டத்தில் தாமிரபரணி கழிமுகத்திலுள்ள கொற்கை, பெரிப்ளசும் தாலமியும் கொல்கோய் என்றழைத்த முற்காலப் பாண்டியத் துறைமுகம்; கழிமுக வளர்ச்சியால் இப்போது கடலிலிருந்து சுமார் 6 கி.மீ. உள்ளே; 1968-69 மற்றும் 2019-21 அகழாய்வுகளில் அறுத்த சங்கு, வளையல் கழிவுகள், தமிழ்-பிராமி ஓடுகள், உறைகிணறுகள் கிடைத்தன; கதிரியக்கக் கரிமக் காலக்கணிப்பு கி.மு. 8ஆம் நூற்றாண்டு.\nsources:\n  - Periplus of the Erythraean Sea (Kolchoi)\n  - Ptolemy, Geography\n  - Tamil Nadu State Department of Archaeology, Korkai excavation reports (1968-69; 2019-21)\n---\n\n# Korkai: Ancient Pandya Sacred Chank Sawing & Shell Craft Haven\n\nKorkai (கொற்கை) was the premier early port of the Pandya kingdom and the centre of its pearl and chank fisheries. Sangam poets call the Pandya king \"lord of Korkai\" (*Korkai komaan*), and Greek and Roman sources know it as **Kolchoi**, the pearl mart of the Kolchic Gulf (the Gulf of Mannar).\n\n### 1. Geography\n- Korkai lies on the delta of the Tamirabarani river in present-day Thoothukudi (Tuticorin) district.\n- In antiquity it stood at the river mouth on the open sea. Silt deposition has since pushed the shoreline seaward, so the village now lies about 6 km inland. The port function later shifted to Kayal (Kayalpatnam) and then Tuticorin.\n- Its location gave direct access to the shallow pearl and chank banks of the Gulf of Mannar.\n\n### 2. Archaeology\n- **1968-69 excavation** (Tamil Nadu State Department of Archaeology) recovered black-and-red ware, Tamil-Brahmi inscribed sherds, ring wells, a brick structure and large quantities of shell, including sawn chank and bangle fragments. A charcoal sample yielded a radiocarbon date around 785 BCE, among the earliest for an early historic Tamil port.\n- **2019-21 renewed excavations** documented further structures, shell waste, imported ceramics and craft debris.\n- Workshop debris includes struck apices, columella cores with saw facets, half-sawn rings and finished bangle fragments, showing every stage of the bangle reduction sequence on site.\n\n### 3. Chank Industry\n- Korkai combined three activities in one place: diving for raw shell on nearby banks, sawing and finishing bangles in workshop quarters, and shipping both raw chank and finished products to inland markets and overseas.\n- Sangam poems place pearl divers and chank cutters together in the Pandya coastal towns; the Maduraikkanji describes the riches of Korkai's pearl and shell trade flowing into Madurai.\n- Chank waste deposits at Korkai are comparable to those at Alagankulam, Kaveripattinam and Arikamedu, making the Tamil coast one of the two great chank-working zones of South Asia, alongside Gujarat and later Bengal.\n\n### 4. Political Role\n- As the coastal capital and seat of the crown prince in some accounts, Korkai housed the officials who controlled the pearl and chank fisheries, licensed divers and collected the royal share.\n- The Pandya fish emblem (*kayal*) and the dynasty's association with pearls and chank are rooted in Korkai's maritime economy.\n\n### 5. Legacy\n- The village preserves a sacred banyan and local traditions of the ancient port. Excavated material is displayed at the site museum and in Tamil Nadu archaeology collections.\n"
  },
  {
    "slug": "institution-valampuri-chank-harvester-guilds-and-pandya-state-shell-monopoly-boards",
    "file": "institution-valampuri-chank-harvester-guilds-and-pandya-state-shell-monopoly-boards.md",
    "category": "institution",
    "name_en": "Valampuri Chank Harvester Guilds & Pandya State Shell Monopoly Boards",
    "name_ta": "வலம்புரிச் சங்கு குளிப்போர் குழுமங்களும் பாண்டிய அரசுச் சங்கு ஏகபோக வாரியங்களும்",
    "era": "Sangam Era to Colonial Era",
    "year_start": -300,
    "year_end": 1900,
    "thinai": "neithal",
    "summary_en": "Institutional regime of the Tamil chank fishery: Parathavar diver collectives organised under hereditary headmen (pattangatti) who allocated banks and boats, a Pandya crown monopoly that claimed every valampuri sinistral shell and a fixed royal share of the ordinary catch, toll and landing officials at Korkai and Kayal, and successor rent systems under the Nayaks, the Dutch VOC and the Madras Presidency, which auctioned chank-fishing rights by the thousand shells.",
    "summary_ta": "தமிழ்ச் சங்கு மீன்பிடியின் நிறுவன அமைப்பு: பரம்பரைப் பட்டங்கட்டித் தலைவர்களின் கீழ் இயங்கிய பரதவர் குளிப்போர் குழுக்கள்; ஒவ்வொரு வலம்புரிச் சங்கையும் சாதாரணப் பிடியில் ஒரு நிலையான பங்கையும் கோரிய பாண்டிய அரச ஏகபோகம்; கொற்கை, காயலில் சுங்க அதிகாரிகள்; பின்னர் நாயக்கர், டச்சு, சென்னை மாகாண ஆட்சிகளில் ஆயிரம் சங்குக்கு ஏலம் விடும் குத்தகை முறைகள்.",
    "sources": [
      "Maduraikkanji (Mangudi Maruthanar)",
      "J. Hornell, The Sacred Chank of India (1914)",
      "Madras Presidency fisheries administration reports"
    ],
    "content": "---\nslug: institution-valampuri-chank-harvester-guilds-and-pandya-state-shell-monopoly-boards\ncategory: institution\nname_en: Valampuri Chank Harvester Guilds & Pandya State Shell Monopoly Boards\nname_ta: வலம்புரிச் சங்கு குளிப்போர் குழுமங்களும் பாண்டிய அரசுச் சங்கு ஏகபோக வாரியங்களும்\nera: Sangam Era to Colonial Era\nyear_start: -300\nyear_end: 1900\nthinai: neithal\nsummary_en: Institutional regime of the Tamil chank fishery: Parathavar diver collectives organised under hereditary headmen (pattangatti) who allocated banks and boats, a Pandya crown monopoly that claimed every valampuri sinistral shell and a fixed royal share of the ordinary catch, toll and landing officials at Korkai and Kayal, and successor rent systems under the Nayaks, the Dutch VOC and the Madras Presidency, which auctioned chank-fishing rights by the thousand shells.\nsummary_ta: தமிழ்ச் சங்கு மீன்பிடியின் நிறுவன அமைப்பு: பரம்பரைப் பட்டங்கட்டித் தலைவர்களின் கீழ் இயங்கிய பரதவர் குளிப்போர் குழுக்கள்; ஒவ்வொரு வலம்புரிச் சங்கையும் சாதாரணப் பிடியில் ஒரு நிலையான பங்கையும் கோரிய பாண்டிய அரச ஏகபோகம்; கொற்கை, காயலில் சுங்க அதிகாரிகள்; பின்னர் நாயக்கர், டச்சு, சென்னை மாகாண ஆட்சிகளில் ஆயிரம் சங்குக்கு ஏலம் விடும் குத்தகை முறைகள்.\nsources:\n  - Maduraikkanji (Mangudi Maruthanar)\n  - J. Hornell, The Sacred Chank of India (1914)\n  - Madras Presidency fisheries administration reports\n---\n\n# Valampuri Chank Harvester Guilds & Pandya State Shell Monopoly Boards\n\nThe Gulf of Mannar's chank and pearl banks were among the most valuable natural resources of the Tamil kingdoms. For over two thousand years, a layered set of institutions governed who could dive, how much they could take, and what share went to the state.\n\n### 1. Diver Communities and Headmen\n- The divers belonged mainly to the **Parathavar** (பரதவர்) coastal communities of the Neithal tract, celebrated in Sangam poetry as fishers, divers and sea-traders.\n- Diving was organised by **boat crews** and **village collectives** under hereditary headmen (later known as *pattangatti* or *jathi thalaivan*). The headman allocated banks, settled disputes, negotiated with royal officials and represented divers at rituals.\n- Crews shared the catch according to customary shares for divers, rope-tenders (who hauled divers up), boat owners and the headman.\n\n### 2. The Pandya Crown Monopoly\n- The Pandya kings, styled lords of Korkai, treated the pearl and chank banks as royal property.\n- **Valampuri claim:** every sinistral *valampuri* shell found was the property of the crown (or a temple designated by the crown). Finders were rewarded but could not sell it privately. The valampuri was a royal emblem of fortune.\n- **Royal share:** the ordinary dextral catch was taxed, either by a fixed share of shells landed or by licence fees per boat.\n- **Officials:** port officers at Korkai and later Kayal supervised landings, counted shells and collected dues; the Maduraikkanji depicts the wealth of pearl and shell flowing from the Pandya coast into Madurai's markets.\n\n### 3. Workshop Guilds\n- Chank cutters (*sangu aruppōr*) and bangle sellers (*valai vanigar*) formed specialised craft groups clustered in workshop streets of port towns and of Madurai.\n- Medieval inscriptions record craft guilds and merchant bodies (such as the Ainnurruvar) dealing in pearls, chank and other luxury goods, with privileges granted by kings and temples.\n\n### 4. Successor Regimes\n- **Nayak and Sethupathi period:** the Ramnad Sethupathis and Madurai Nayaks leased fishing rights to renters.\n- **Portuguese and Dutch:** the Dutch East India Company (VOC) at Tuticorin controlled the pearl and chank fisheries and bought shell for export to Bengal.\n- **British Madras Presidency:** the chank fishery became a government monopoly managed by the Fisheries Department; rights were auctioned or divers were paid per thousand shells, and a minimum size limit was enforced. Hornell's 1914 study was written to rationalise this monopoly.\n\n### 5. Continuity\n- The pattern is consistent across millennia: a scarce marine resource, a hereditary skilled diving community, a crown or state claiming ownership, and a special sacred status for the rare valampuri shell.\n"
  },
  {
    "slug": "text-sangam-nedunalvadai-and-maduraikkanji-descriptions-of-chank-sawing-artisan-streets",
    "file": "text-sangam-nedunalvadai-and-maduraikkanji-descriptions-of-chank-sawing-artisan-streets.md",
    "category": "text",
    "name_en": "Sangam Nedunalvadai & Maduraikkanji Descriptions of Chank-Sawing Artisan Streets",
    "name_ta": "நெடுநல்வாடை மற்றும் மதுரைக்காஞ்சியில் சங்கு அறுப்போர் தெருக்கள் பற்றிய விவரணைகள்",
    "era": "Sangam Era",
    "year_start": -100,
    "year_end": 250,
    "thinai": "marutham",
    "summary_en": "Literary evidence from the Pattuppattu idylls for urban chank craft: Mangudi Maruthanar's Maduraikkanji (782 lines, addressed to Pandya Nedunchezhiyan) lists Madurai's day and night markets with bangle cutters (valai pozhnar, those who saw bangles) among artisans, and celebrates Korkai pearls and shell; Nakkirar's Nedunalvadai (188 lines) depicts the separated queen in the palace with bangles loosened and ornaments set aside, while Kurunthokai and Akananuru supply the formula arampozh avvalai, the lovely bangle cut by the saw.",
    "summary_ta": "பத்துப்பாட்டு நூல்களில் நகரச் சங்குக் கைவினைச் சான்றுகள்: மாங்குடி மருதனாரின் மதுரைக்காஞ்சி (782 அடிகள், பாண்டியன் நெடுஞ்செழியனுக்கு) மதுரையின் நாளங்காடி, அல்லங்காடிகளில் வளை போழ்நர் உள்ளிட்ட கைவினைஞர்களைப் பட்டியலிடுகிறது; கொற்கை முத்தையும் சங்கையும் புகழ்கிறது; நக்கீரரின் நெடுநல்வாடை (188 அடிகள்) பிரிவில் அணிகலன்களைக் களைந்த அரசியைச் சித்தரிக்கிறது; குறுந்தொகை, அகநானூறு அரம்போழ் அவ்வளை என்னும் தொடரைத் தருகின்றன.",
    "sources": [
      "Maduraikkanji (Mangudi Maruthanar), Pattuppattu",
      "Nedunalvadai (Nakkirar), Pattuppattu",
      "Kurunthokai and Akananuru"
    ],
    "content": "---\nslug: text-sangam-nedunalvadai-and-maduraikkanji-descriptions-of-chank-sawing-artisan-streets\ncategory: text\nname_en: Sangam Nedunalvadai & Maduraikkanji Descriptions of Chank-Sawing Artisan Streets\nname_ta: நெடுநல்வாடை மற்றும் மதுரைக்காஞ்சியில் சங்கு அறுப்போர் தெருக்கள் பற்றிய விவரணைகள்\nera: Sangam Era\nyear_start: -100\nyear_end: 250\nthinai: marutham\nsummary_en: Literary evidence from the Pattuppattu idylls for urban chank craft: Mangudi Maruthanar's Maduraikkanji (782 lines, addressed to Pandya Nedunchezhiyan) lists Madurai's day and night markets with bangle cutters (valai pozhnar, those who saw bangles) among artisans, and celebrates Korkai pearls and shell; Nakkirar's Nedunalvadai (188 lines) depicts the separated queen in the palace with bangles loosened and ornaments set aside, while Kurunthokai and Akananuru supply the formula arampozh avvalai, the lovely bangle cut by the saw.\nsummary_ta: பத்துப்பாட்டு நூல்களில் நகரச் சங்குக் கைவினைச் சான்றுகள்: மாங்குடி மருதனாரின் மதுரைக்காஞ்சி (782 அடிகள், பாண்டியன் நெடுஞ்செழியனுக்கு) மதுரையின் நாளங்காடி, அல்லங்காடிகளில் வளை போழ்நர் உள்ளிட்ட கைவினைஞர்களைப் பட்டியலிடுகிறது; கொற்கை முத்தையும் சங்கையும் புகழ்கிறது; நக்கீரரின் நெடுநல்வாடை (188 அடிகள்) பிரிவில் அணிகலன்களைக் களைந்த அரசியைச் சித்தரிக்கிறது; குறுந்தொகை, அகநானூறு அரம்போழ் அவ்வளை என்னும் தொடரைத் தருகின்றன.\nsources:\n  - Maduraikkanji (Mangudi Maruthanar), Pattuppattu\n  - Nedunalvadai (Nakkirar), Pattuppattu\n  - Kurunthokai and Akananuru\n---\n\n# Sangam Nedunalvadai & Maduraikkanji Descriptions of Chank-Sawing Artisan Streets\n\nThe archaeological record of chank sawing at Korkai and Alagankulam is complemented by Sangam literature, which places shell workers inside the social landscape of Pandya cities and makes the chank bangle a central poetic object.\n\n### 1. Maduraikkanji\n- The **Maduraikkanji** (மதுரைக்காஞ்சி), by Mangudi Maruthanar, is the longest of the Ten Idylls (*Pattuppattu*) at 782 lines. It is addressed to the Pandya king Thalaiyalanganathu Seru Vendra Nedunchezhiyan and teaches the transience of worldly glory (*kanchi*) while describing his capital in loving detail.\n- The poem walks through **Madurai's two markets**: the day market (*naalangaadi* / நாளங்காடி) and the evening market (*allangaadi* / அல்லங்காடி). Among the crowds it lists artisans and traders: goldsmiths, cloth sellers, perfumers, coppersmiths, painters, and craftsmen who **cut and saw shell bangles** (commonly glossed as *valai pōzhnar*, \"bangle splitters\").\n- It praises the **pearls of Korkai** and the produce of the five landscapes flowing into Madurai, including Neithal sea products (pearls, chank, salt, dried fish), anchoring the bangle trade in the Pandya maritime economy.\n- The poem's ordering of craft streets reflects a planned city in which specialist workshops clustered by trade, consistent with medieval descriptions of artisan streets around Tamil temples.\n\n### 2. Nedunalvadai\n- The **Nedunalvadai** (நெடுநல்வாடை, \"the long, good north wind\"), by Nakkirar, 188 lines, is set in a Pandya palace during the cold season while the king is away at a war camp.\n- The poem's palace section portrays the queen in separation. She lies in her chamber with her **heavy ornaments set aside**, keeping only minimal tokens of marriage; her body has grown thin and her bangles loose. This is the *pirivu* (separation) convention transposed to a royal setting.\n- Nedunalvadai's precise descriptions of palace architecture, lamps, bed, ivory work and wall paintings make it a key source for elite Sangam material culture; the bangle imagery sits within this inventory of crafted luxury.\n\n### 3. Kurunthokai and Akananuru\n- The anthologies supply the recurrent formula *arampōḻ avvaḷai* (அரம்போழ் அவ்வளை), \"the lovely bangle split by the saw\". The word *aram* (அரம்) means saw or file, and *pōḻ* means to cleave. The phrase is a direct literary witness to the sawing technology.\n- The Kurunthokai repeatedly uses the slipping bangle (*nekizh thodi*) as the visible sign of the heroine's grief.\n\n### 4. Reading the Texts with Archaeology\n- Maduraikkanji's bangle cutters correspond to the workshop debitage (columella cores, struck apices) at Korkai and Alagankulam.\n- The saw formula corresponds to crescent saws and kerf-marked waste.\n- The literature also shows the social demand side: every married woman wore chank bangles, so the industry served the whole population, not only elites.\n\n### 5. Caution on Line References\n- Translations and line numbering differ between editions (U. V. Swaminatha Iyer's critical editions are the standard). Glosses such as \"bangle splitters\" follow traditional commentators like Naccinarkkiniyar.\n"
  }
]

EDGES = [
  [
    "technology-turbinella-pyrum-sacred-chank-curved-saw-bangle-sectioning-and-grinding-technology",
    "utilizes_artifact",
    "artifact-toothed-curved-bronze-chank-saws-iron-mandrels-and-chank-waste-columella-cores",
    "material_culture",
    "Iron Age to Medieval Era",
    "Crescent saws, iron drifts and tapered mandrels perform ring sectioning, core knock-out and bore truing",
    "Hornell, The Sacred Chank of India"
  ],
  [
    "technology-turbinella-pyrum-sacred-chank-curved-saw-bangle-sectioning-and-grinding-technology",
    "applies_concept",
    "concept-calcium-carbonate-aragonite-lamellar-microstructure-and-fracture-toughness-of-turbinella-pyrum",
    "material_culture",
    "Iron Age to Modern Era",
    "Crossed-lamellar aragonite toughness forces wet abrasive sawing instead of splitting",
    "Kamat et al., Nature 2000"
  ],
  [
    "technology-turbinella-pyrum-sacred-chank-curved-saw-bangle-sectioning-and-grinding-technology",
    "precedes_process",
    "technology-chank-bangle-surface-grooving-vermilion-lac-inlay-and-quartz-abrasive-polishing-technology",
    "material_culture",
    "Sangam Era to Modern Era",
    "Ground and trued rings pass to groove incising and cinnabar-lac inlay",
    "Bengal shankhari ethnography"
  ],
  [
    "technology-turbinella-pyrum-sacred-chank-curved-saw-bangle-sectioning-and-grinding-technology",
    "located_in",
    "place-korkai-ancient-pandya-sacred-chank-sawing-and-shell-craft-haven",
    "material_culture",
    "Iron Age to Medieval Era",
    "Korkai workshop middens preserve every stage of the bangle reduction sequence",
    "Korkai excavation report 1968-69"
  ],
  [
    "technology-chank-bangle-surface-grooving-vermilion-lac-inlay-and-quartz-abrasive-polishing-technology",
    "produces_artifact",
    "artifact-incised-chank-bangles-shell-beads-and-conch-blowing-trumpets",
    "material_culture",
    "Sangam Era to Modern Era",
    "Incised red-filled chevron bands decorate finished chank bangles",
    "Alagankulam excavation reports"
  ],
  [
    "concept-gulf-of-mannar-shallow-bank-chank-diving-ecology-and-columella-spiral-morphometry",
    "supplies_material",
    "technology-turbinella-pyrum-sacred-chank-curved-saw-bangle-sectioning-and-grinding-technology",
    "material_culture",
    "Sangam Era to Modern Era",
    "Gulf of Mannar bank-dived shells graded by body-whorl diameter feed the sawing sheds",
    "CMFRI chank fishery bulletins"
  ],
  [
    "concept-gulf-of-mannar-shallow-bank-chank-diving-ecology-and-columella-spiral-morphometry",
    "manifested_at",
    "place-korkai-ancient-pandya-sacred-chank-sawing-and-shell-craft-haven",
    "material_culture",
    "Sangam Era to Medieval Era",
    "Korkai sat beside the Gulf of Mannar chank and pearl banks",
    "Periplus of the Erythraean Sea"
  ],
  [
    "institution-valampuri-chank-harvester-guilds-and-pandya-state-shell-monopoly-boards",
    "governs",
    "concept-gulf-of-mannar-shallow-bank-chank-diving-ecology-and-columella-spiral-morphometry",
    "material_culture",
    "Sangam Era to Colonial Era",
    "Crown monopoly claimed valampuri shells and a royal share of the dived chank catch",
    "Madras Presidency fisheries reports"
  ],
  [
    "concept-sangam-chank-bangle-symbolism-marital-chastity-and-thalaivan-separation-wasting-aesthetics",
    "documented_in",
    "text-sangam-nedunalvadai-and-maduraikkanji-descriptions-of-chank-sawing-artisan-streets",
    "material_culture",
    "Sangam Era",
    "Slipping-bangle separation imagery and the arampozh avvalai formula appear in the Pattuppattu and anthologies",
    "Kurunthokai; Nedunalvadai"
  ],
  [
    "text-sangam-nedunalvadai-and-maduraikkanji-descriptions-of-chank-sawing-artisan-streets",
    "describes_artifact",
    "artifact-incised-chank-bangles-shell-beads-and-conch-blowing-trumpets",
    "material_culture",
    "Sangam Era",
    "Maduraikkanji bangle cutters and saw-split bangles correspond to excavated incised chank bangles",
    "Maduraikkanji"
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
