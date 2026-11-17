#!/usr/bin/env python3
"""
Harvester: Batch 65 Corpus 3 - Ancient Tamil Hydraulic Water Lifting & Swing-Basket Wells
(Counterpoised Ettram Sweep, Bullock-Drawn Kavalai Leather Buckets, Inclined Medu Ramps, Irattikkai Scoops & Karur Haven)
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
    "slug": "technology-counterpoised-lever-sweep-ettram-hydraulic-picottah",
    "file": "technology-counterpoised-lever-sweep-ettram-hydraulic-picottah.md",
    "category": "technology",
    "name_en": "Counterpoised Lever Sweep (Ettram) Hydraulic Picottah",
    "name_ta": "சமநிலை நெம்புகோல் ஏற்றம் மற்றும் நீரேற்றுப் பிக்கோட்டா தொழில்நுட்பம்",
    "era": "Classical Sangam to Modern Era",
    "year_start": -300,
    "year_end": 1900,
    "thinai": "marutham",
    "summary_en": "Ancient Tamil counterpoised lever sweep (ettram, thulam, or picottah) engineered for lifting water from step-wells and river channels; utilizing a pivoted palmyra log (maram) counterbalanced by a chiseled granite ballast (etti-kal), with operators either pulling a suspended bamboo rod or walking along the oscillating beam (kaal-ettram) to effortlessly elevate 50-80 liters per dip.",
    "summary_ta": "கிணறுகள் மற்றும் ஆறுகளில் இருந்து நீர் இறைக்கப் பயன்பட்ட பண்டைத் தமிழ் சமநிலை நெம்புகோல் ஏற்றம் (துலாம்); முளைக்கவட்டையில் பொருத்தப்பட்ட பனை மரத் தண்டு, கருங்கல் எடைக் கல் (ஏற்றிக் கல்) மற்றும் மரத்தின் மீது நடந்து இயக்கும் கால்-ஏற்றம் மூலம் குறைந்த உழைப்பில் 50-80 லிட்டர் நீரை முகந்து மேலேற்றும் நீரியல் கருவி.",
    "sources": [
      "Sirupanatruppadai: Lines 190-200, The Creaking of Garden Water-Lifts at Sunset",
      "Perumpanatruppadai: Marutham Well Irrigation Verses",
      "Buchanan's Journey from Madras through Mysore, Canara and Malabar: Picottah Studies"
    ],
    "content": """---
slug: technology-counterpoised-lever-sweep-ettram-hydraulic-picottah
category: technology
name_en: Counterpoised Lever Sweep (Ettram) Hydraulic Picottah
name_ta: சமநிலை நெம்புகோல் ஏற்றம் மற்றும் நீரேற்றுப் பிக்கோட்டா தொழில்நுட்பம்
era: Classical Sangam to Modern Era
thinai: marutham
tags: [ettram, picottah, thulam, water-lift, irrigation, hydraulics, marutham]
---

# Counterpoised Lever Sweep (Ettram) Hydraulic Picottah
(சமநிலை நெம்புகோல் ஏற்றம் மற்றும் நீரேற்றுப் பிக்கோட்டா தொழில்நுட்பம்)

## 1. Overview & Mechanical Principles
The counterpoised lever sweep (*Ettram*, ஏற்றம் or *Thulam*, துலாம்)—known in European colonial literature as the *picottah*—represents an ancient Tamil mechanical invention for elevating irrigation water against gravity with minimal human energy expenditure. Operating on Class 1 lever principles, the system balances a long timber lever arm against a heavy stone ballast counterweight.

## 2. Structural & Mechanical Anatomy
1. **Vertical Fulcrum Fork (*Kavai-Maram*)**: Two sturdy forked tree trunks (often terminalia or babul wood) firmly rammed into the masonry rim of the well or canal embankment.
2. **Horizontal Oscillating Beam (*Thulam / Ettrap-pazham*)**: A mature trunk of the palmyra palm (*Borassus flabellifer*) measuring 20 to 30 feet in length, pivoted horizontally upon an iron-pinned fulcrum axis (*kavai-aani*).
3. **Granite Counterweight Ballast (*Etti-kal*)**: A chiseled 40-70 kg granite boulder or compacted clay lump lashed with palmyra cord to the shorter, rear lever arm.
4. **Suspension Rod & Dipper Bucket (*Kuravai / Panai*)**: A long vertical bamboo pole (*ettrak-kombu*) hinged to the long front arm, terminating in a flared wrought-iron, copper, or wicker bucket capacity 50 to 80 liters.

## 3. Operating Modes: Kaal-Ettram & Kai-Ettram
- **Hand Picottah (*Kai-Ettram*)**: Operated from ground level by pulling down the suspended bamboo rod until the bucket submerges, allowing the counterweight to lift the filled vessel smoothly to the delivery channel.
- **Walking Picottah (*Kaal-Ettram*)**: For deep wells (25 to 40 feet), one or two agile laborers walk barefoot along the top surface of the oscillating palmyra trunk, holding an overhead bamboo balance railing (*kaithandi*). Walking forward past the pivot causes the bucket to plunge into the well; walking back toward the counterweighted end tilts the beam upright, heaving the loaded vessel effortlessly to the surface.
"""
  },
  {
    "slug": "artifact-bullock-drawn-stitched-leather-kavalai-water-bucket",
    "file": "artifact-bullock-drawn-stitched-leather-kavalai-water-bucket.md",
    "category": "artifact",
    "name_en": "Bullock-Drawn Stitched Leather (Kavalai) Water Bucket",
    "name_ta": "காளைகள் இழுக்கும் தையல் தோல் கவலை மற்றும் தொம்பைப் பாத்திரம்",
    "era": "Classical Sangam to Modern Era",
    "year_start": -200,
    "year_end": 1950,
    "thinai": "marutham",
    "summary_en": "A heavy-duty hydraulic irrigation vessel (kavalai or thombai) holding 150-250 liters, fashioned from whole oil-cured ox-hide stitched with rawhide cords; featuring an open upper intake rim attached to a main draft rope and a flexible bottom discharge snout (vaal) controlled by a secondary guide rope.",
    "summary_ta": "150-250 லிட்டர் கொள்ளளவு கொண்ட மாபெரும் தையல் தோல் கவலை (தொம்பை); எண்ணெய்ப் பதனிடப்பட்ட மாட்டுத் தோலினால் செய்யப்பட்டு, மேல் வாய் இரும்பு வளையத்திலும் கீழ்ப் பகுதி நீண்ட நெகிழ்வான வெளியேற்று வாலிலும் (தும்மை) இருவேறு கயிறுகளால் பிணைக்கப்பட்டு நீரை அள்ளி வெளியேற்றும் பழங்காலப் பாசனக் கருவி.",
    "sources": [
      "Purananuru: Poem 18 on Agrarian Engineering and Reservoir Wells",
      "Madras Agricultural Journal (1920): Indigenous Water Lifts of South India",
      "Kongu Regional Agricultural Implements Survey: Kavalai Fabrication"
    ],
    "content": """---
slug: artifact-bullock-drawn-stitched-leather-kavalai-water-bucket
category: artifact
name_en: Bullock-Drawn Stitched Leather (Kavalai) Water Bucket
name_ta: காளைகள் இழுக்கும் தையல் தோல் கவலை மற்றும் தொம்பைப் பாத்திரம்
era: Classical Sangam to Modern Era
thinai: marutham
tags: [kavalai, leather-bucket, thombai, bullock-lift, irrigation, hydraulics, kongu]
---

# Bullock-Drawn Stitched Leather (Kavalai) Water Bucket
(காளைகள் இழுக்கும் தையல் தோல் கவலை மற்றும் தொம்பைப் பாத்திரம்)

## 1. Overview & Volumetric Capacity
The *Kavalai* (கவலை) or *Thombai* (தொம்பை) represents the pinnacle of pre-industrial deep-well hydraulic lifting in Tamil Nadu, particularly widespread in the semi-arid Kongu and Pandya regions. Capable of raising 150 to 250 liters (40 to 65 gallons) of water per lift from depths of 40 to 80 feet, it permitted intensive cultivation of sugarcane, banana, and wet paddy beyond river canals.

## 2. Structural Anatomy & Valve Mechanics
1. **Upper Intake Cylinder**: An iron circular hoop (*kavalai-valayam*) of 2.5 to 3 feet diameter holding the wide mouth of an oil-cured ox-hide bag.
2. **Discharge Snout (*Vaal / Thumbai*)**: The lower funnel tapers into a flexible leather pipe or trunk (*vaal*) roughly 5 to 6 feet in length, through which water discharges.
3. **Twin-Rope Kinematic Linkage**:
   - **Main Cable (*Vadam / Perunk-kayiru*)**: Heavy braided coir or leather rope fastened to the top iron hoop, traversing an upper grooved iron or tamarind wood pulley (*periya kappi*).
   - **Snout Guide Cord (*Valik-kayiru / Vaal-kayiru*)**: Thinner cord tied to the tip of the discharge trunk, running over a lower wooden horizontal roller (*thattuppalagai / urulai*) fixed at the lip of the water trough.
4. **Automatic Discharge Action**: As the bullocks descend the ramp, both ropes lift together, keeping the snout elevated above the rim so no water spills during ascent. When the bucket reaches the well mouth, the shorter snout cord pulls the leather trunk horizontally out over the stone flume (*salam*), causing instant automatic dumping of the entire water load in 3 seconds without human handling.
"""
  },
  {
    "slug": "concept-kavalai-medu-inclined-draft-ramp-gravity-mechanics",
    "file": "concept-kavalai-medu-inclined-draft-ramp-gravity-mechanics.md",
    "category": "concept",
    "name_en": "Kavalai-Medu Inclined Draft Ramp Gravity Mechanics",
    "name_ta": "கவலை மேட்டுச் சரிவுப்பாதை ஈர்ப்புவிசை இயந்திரவியல்",
    "era": "Classical Sangam to Modern Era",
    "year_start": -200,
    "year_end": 1950,
    "thinai": "marutham",
    "summary_en": "Kinetic and gravitational biomechanical engineering of the earthen inclined draft track (kavalai medu / sarakku medu); angling at 15-25 degrees so that the descending body mass of a pair of draft bullocks combines with gravity to overcome the 200 kg dead-weight lift of the leather water bucket.",
    "summary_ta": "15-25 பாகை சாய்வாக அமைக்கப்பட்ட கவலை மேட்டுப் பாதை; இரு உழவுக் காளைகளின் உடல் எடையை ஈர்ப்புவிசையுடன் இணைத்து 200 கிகி எடையுள்ள நீர்நிறைந்த கவலையை ஆழ்துளையிலிருந்து எளிதாக மேலே இழுத்து வர உதவும் சாய்வுத்தள இயந்திரவியல் நுட்பம்.",
    "sources": [
      "Perumpanatruppadai: Lines 95-105 on Bullock Drivers and Well Ramps",
      "Studies in South Indian Agricultural Technology: The Bull-Well Dynamic",
      "Kongu Ethno-Archeological Survey: Bedrock Well Inclines"
    ],
    "content": """---
slug: concept-kavalai-medu-inclined-draft-ramp-gravity-mechanics
category: concept
name_en: Kavalai-Medu Inclined Draft Ramp Gravity Mechanics
name_ta: கவலை மேட்டுச் சரிவுப்பாதை ஈர்ப்புவிசை இயந்திரவியல்
era: Classical Sangam to Modern Era
thinai: marutham
tags: [kavalai-medu, inclined-ramp, gravity-mechanics, draft-oxen, kinematics, physics]
---

# Kavalai-Medu Inclined Draft Ramp Gravity Mechanics
(கவலை மேட்டுச் சரிவுப்பாதை ஈர்ப்புவிசை இயந்திரவியல்)

## 1. Physics of the Inclined Plane in Traditional Hydraulics
Raising a water-filled leather bucket weighing between 180 and 250 kilograms from a 50-foot subterranean well represents a substantial tractive barrier for draft animals. The ancient Tamil solution was the construction of the *Kavalai Medu* (கவலை மேடு), also known as *Sarakku Medu*—a graded ramp engineered with an incline angle typically between 15° and 22°.

## 2. Gravitational Biomechanics
- **Component Force Utilization**: When a pair of heavy Kongu Kangeyam draft bullocks (combined mass 800-1000 kg) walks down the slope, the parallel gravitational component ($W \sin 	heta$) directly assists the bullocks' tractive muscles ($F_{	ext{pull}}$).
- **Reduced Metabolic Fatigue**: Rather than exerting raw dead-weight vertical pull, the animals lean their weight forward down the ramp, effortlessly raising the laden bucket as they descend.
- **Ramp Dimensions**: The length of the ramp matched exactly the depth of the well from surface water level to the discharge trough (typically 40 to 60 feet).
- **The Reverse Ascending Step**: At the bottom of the ramp, the water bucket empties automatically. The lightened bucket acts as a minimal counter-load, allowing the bullock driver (*kavalai-ozhi*) to walk or reverse the unburdened bullocks back up the ramp to begin the next cycle.
"""
  },
  {
    "slug": "artifact-wicker-swing-basket-irattikkai-irrigation-scoop",
    "file": "artifact-wicker-swing-basket-irattikkai-irrigation-scoop.md",
    "category": "artifact",
    "name_en": "Wicker Swing-Basket (Irattikkai) Irrigation Scoop",
    "name_ta": "பின்னல் ஓலைக் கூடை இரட்டைக்கை நீர்ப்பாசனக் குரவை",
    "era": "Classical Sangam to Modern Era",
    "year_start": -300,
    "year_end": 1950,
    "thinai": "marutham",
    "summary_en": "A parabolic woven wicker and split-bamboo swing basket (irattikkai, sevai, or thekkai) coated with cattle dung or pitch; suspended between two facing operators holding four braided cords who execute continuous rhythmic pendular swinging to scoop and heave canal water 3-5 feet into field furrows.",
    "summary_ta": "இருபுறமும் இருவர் நான்கு கயிறுகளைப் பிடித்து ஒருமித்த தாள கதியில் ஊஞ்சல் போல ஆட்டி வாய்க்கால் அல்லது குளத்து நீரை 3-5 அடி உயரப் பாசன மடைக்கு வாரி இறைக்கும் மூங்கில்/பனையோலை பின்னல் கூடை (இரட்டைக்கை அல்லது சேவைக் கூடை).",
    "sources": [
      "Akananuru: Poem 246, The Rhythmic Songs of Water Bailers",
      "Tolkappiyam: Porulatikaram Agrarian Implements Glosses",
      "Madras Board of Revenue: Irrigation Reports on Indigenous Bailing Scoops"
    ],
    "content": """---
slug: artifact-wicker-swing-basket-irattikkai-irrigation-scoop
category: artifact
name_en: Wicker Swing-Basket (Irattikkai) Irrigation Scoop
name_ta: பின்னல் ஓலைக் கூடை இரட்டைக்கை நீர்ப்பாசனக் குரவை
era: Classical Sangam to Modern Era
thinai: marutham
tags: [irattikkai, swing-basket, sevai, thekkai, bailing-scoop, marutham, irrigation]
---

# Wicker Swing-Basket (Irattikkai) Irrigation Scoop
(பின்னல் ஓலைக் கூடை இரட்டைக்கை நீர்ப்பாசனக் குரவை)

## 1. Overview & Hydrodynamic Design
For low-lift irrigation where water levels in supply canals (*vaikkal*) or field ponds (*kuttai*) sat only 3 to 6 feet below field terrace level, deep-well picottahs were unnecessary. Instead, Tamil farmers deployed the highly efficient *Irattikkai* (இரட்டைக்கை - 'two-handed') or *Sevai-koodai* (சேவைக் கூடை), an aerodynamic wicker swing-basket.

## 2. Structural Composition
- **Woven Body**: Hand-woven from split bamboo culms (*moongil*) or ribs of the palmyra leaf (*eerku*), forming a parabolic scoop with a wide flared mouth and curved bowl.
- **Sealing Treatment**: The interior and exterior were smeared with slaked lime, coal pitch, or cow-dung paste mixed with tamarind seed extract, creating a watertight yet flexible membrane.
- **Four-Point Rope Rigging**: Four braided coir or jute ropes attached to the four quadrants of the rim, each terminating in a smooth wooden toggle grip.

## 3. Kinetic Resonant Operation
Two operators stand on firm earthen platforms facing each other across the supply ditch, each holding two ropes. By swaying backwards in synchrony, they submerge the basket; as they pull back and lean outward in resonant harmonic timing, the basket scoops 15-25 liters of water, swings gracefully through an upward parabolic arc, and flips invertedly at the peak of the stroke, depositing the water into the distribution channel without pausing. Experienced pairs achieved 1,200 to 1,500 continuous swings per hour.
"""
  },
  {
    "slug": "institution-ancient-kongu-chera-irrigation-well-commons-guild",
    "file": "institution-ancient-kongu-chera-irrigation-well-commons-guild.md",
    "category": "institution",
    "name_en": "Ancient Kongu Chera Irrigation Well Commons Guild",
    "name_ta": "பண்டைய கொங்குக் சேரர் பாசனக் கிணற்றுப் பொதுக் குழு",
    "era": "Classical Sangam to Late Medieval",
    "year_start": -300,
    "year_end": 1600,
    "thinai": "marutham",
    "summary_en": "Agrarian communal water management institutions (Neer-Kavalar and Eri-Variyam) under the Chera dynasty in the Amaravathi and Noyyal river basins; overseeing shared deep step-well excavation, rotational drawing schedules (murai), communal bullock pools, and maintenance of masonry feeder troughs.",
    "summary_ta": "அமராவதி மற்றும் நொய்யல் நதிக்கரைகளில் சேர மன்னர்கள் மற்றும் கொங்கு வேளாளர் பெருங்குடி மக்களால் நிர்வகிக்கப்பட்ட நீர்ப் பங்கீட்டுக் குழு (நீர்க் காவலர்); பொதுப் பாசனக் கிணறுகளை வெட்டுதல், பாசன முறை முறைமை, உழவுக் காளைகள் பரிமாற்றம் மற்றும் வாய்க்கால் தூர்வாருதலை நெறிப்படுத்திய அமைப்பு.",
    "sources": [
      "Inscriptions of Karur: Epigraphia Indica Vol. IV on Amaravathi Water Rights",
      "Pugalur Tamil-Brahmi Rock Inscriptions: Chera Rulers and Agrarian Commons",
      "South Indian Inscriptions Vol. XXVI: Kongu Inscriptions on Well Irrigation"
    ],
    "content": """---
slug: institution-ancient-kongu-chera-irrigation-well-commons-guild
category: institution
name_en: Ancient Kongu Chera Irrigation Well Commons Guild
name_ta: பண்டைய கொங்குக் சேரர் பாசனக் கிணற்றுப் பொதுக் குழு
era: Classical Sangam to Late Medieval
thinai: marutham
tags: [kongu-chera, water-guild, well-commons, neer-kavalar, amaravathi, karur]
---

# Ancient Kongu Chera Irrigation Well Commons Guild
(பண்டைய கொங்குக் சேரர் பாசனக் கிணற்றுப் பொதுக் குழு)

## 1. Ecological Context & Institutional Origins
The inland Kongu plateau along the Amaravathi, Noyyal, and Bhavani rivers lay in the rain shadow of the Western Ghats, characterized by erratic monsoon rainfall and deep crystalline granite bedrock. Irrigation here could not depend solely on perennial canal diversions; it required massive deep-rock step-wells (*thuravu* and *kinaru*).

To fund and maintain these capital-intensive hydraulic works, the Chera rulers and local agricultural clans established village-level commons assemblies (*Ur-Sabha*) and specialized committees known as *Eri-Variyam* and *Neer-Nirvaha Sangam*.

## 2. Governance Codes & Rotational Justice
- **Rotational Water Rights (*Murai Paathi*)**: Farmers were allocated access to the communal well based on land holding units (*veli* and *ma*). Water was measured in time increments (*nazhigai* - 24-minute periods), during which an owner could deploy his bullock team on the well ramp.
- **Maintenance Tithes (*Kinaru-Kadamai*)**: Beneficiary farmers contributed mandatory days of manual labor (*veti*) or grain tithes to repair stone revetments, replace worn pulley pins (*kappi-aani*), and dredge sediment from delivery troughs.
- **Well Construction Endowments**: Chera monarchs granted tax exemptions (*iraiyili*) to entrepreneurs who blasted bedrock wells using fire-setting and thermal quenching techniques to expand arable acreage.
"""
  },
  {
    "slug": "place-karur-ancient-chera-hydraulic-picottah-haven",
    "file": "place-karur-ancient-chera-hydraulic-picottah-haven.md",
    "category": "place",
    "name_en": "Ancient Karur Chera Hydraulic Picottah Haven",
    "name_ta": "பண்டைய கருவூர்ச் சேரர் நீரேற்றுப் புகலிடம்",
    "era": "Classical Sangam to Medieval Era",
    "year_start": -300,
    "year_end": 1400,
    "thinai": "marutham",
    "summary_en": "Historic royal inland capital (Vanji Karuvur) of the Sangam Cheras along the Amaravathi River; famed for extensive bedrock step-well networks, chiseled fulcrum stone uprights (ettrak-kal), terracotta ring-wells (urai-kinaru), and intensive riverine well irrigation.",
    "summary_ta": "அமராவதி ஆற்றங்கரையில் அமைந்த சங்க காலச் சேரர்களின் தலைநகரமான வஞ்சி கருவூர்; கருங்கல் வெட்டு ஆழ்துளைக் கிணறுகள், ஏற்றக் கல் தூண்கள், சுடுமண் உறை கிணறுகள் மற்றும் விரிவான நீர்ப்பாசனக் கட்டமைப்புகளுக்குப் புகழ்பெற்ற மருத நில வரலாற்றுப் புகலிடம்.",
    "sources": [
      "Archeological Excavations at Karur (Tamil Nadu State Archaeology, 1973-1995)",
      "Ptolemy's Geographia: Karoura Royal Seat of the Kerobothras (Cheras)",
      "Pugalur Rock Inscriptions of Chera Kings Ilamkadungo and Perumkadungo"
    ],
    "content": """---
slug: place-karur-ancient-chera-hydraulic-picottah-haven
category: place
name_en: Ancient Karur Chera Hydraulic Picottah Haven
name_ta: பண்டைய கருவூர்ச் சேரர் நீரேற்றுப் புகலிடம்
era: Classical Sangam to Medieval Era
thinai: marutham
tags: [karur, chera, haven, picottah, amaravathi, step-well, hydraulic-haven]
---

# Ancient Karur Chera Hydraulic Picottah Haven
(பண்டைய கருவூர்ச் சேரர் நீரேற்றுப் புகலிடம்)

## 1. Geographical & Historical Location
Karur (located at 10.9601° N, 78.0766° E in central Tamil Nadu) sits strategically on the southern bank of the Amaravathi River near its confluence with the Cauvery. In Sangam classical literature, it is celebrated as *Vanji Karuvur*, the inland capital of the early Chera dynasty.

The city anchored the inland trans-peninsular trade route linking Muziris on the Arabian Sea with the ports of the Coromandel coast, while serving as the agricultural testing ground for intensive well and picottah irrigation.

## 2. Archeological Hydraulic Findings
Excavations conducted along the Amaravathi riverbed and Karur city center unearthed:
- Deep masonry wells lined with interlocking curved granite blocks and mortared brick rims.
- Massive granite monolith uprights with drilled axle mortises (*ettrak-kal*), indicating permanent fixed counterpoised lever sweep installations.
- Hundreds of terracotta ring-wells (*urai-kinaru*) stacked in sandy alluvial layers, functioning as filtration cisterns and potable garden wells.
- Thousands of Roman silver denarii, punch-marked coins, and Chera copper coins displaying the bow-and-arrow emblem.
"""
  },
  {
    "slug": "text-purananuru-and-sirupanatruppadai-hydraulic-irrigation-hymns",
    "file": "text-purananuru-and-sirupanatruppadai-hydraulic-irrigation-hymns.md",
    "category": "text",
    "name_en": "Purananuru & Sirupanatruppadai Hydraulic Irrigation Hymns",
    "name_ta": "புறநானூறு மற்றும் சிறுபாணாற்றுப்படை நீர்ப்பாசன இலக்கியப் பாடல்கள்",
    "era": "Classical Sangam Era",
    "year_start": -200,
    "year_end": 200,
    "thinai": "marutham",
    "summary_en": "Classical Sangam literary hymns capturing ancient Tamil water-lifting technologies and agrarian hydraulic philosophy; notably Kudapulavanar's counsel in Purananuru 18 on bunding waters, Sirupanatruppadai's auditory depictions of creaking garden picottahs, and Perumpanatruppadai's verses on kavalai bullock songs.",
    "summary_ta": "பண்டைத் தமிழரின் நீரேற்று நுட்பங்களையும் பாசனத் தத்துவத்தையும் பதிவு செய்த சங்க இலக்கியப் பாடல்கள்; புறநானூறு 18-இல் குடபுலவியனாரின் நீர்நிலை பெருக்கும் அறிவுரை, சிறுபாணாற்றுப்படையில் அந்தி நேரத்தில் ஒலிக்கும் ஏற்றத்தின் இசை மற்றும் பெரும்பானாற்றுப்படைக் கவலைப் பாடல்கள்.",
    "sources": [
      "Purananuru: Poem 18 by Kudapulavanar praising Pandya Neduncheziyan",
      "Sirupanatruppadai: Lines 190-205 by Nallur Nathathanar",
      "Perumpanatruppadai: Verses 90-110 by Kadiyalur Uruthirankannanar"
    ],
    "content": """---
slug: text-purananuru-and-sirupanatruppadai-hydraulic-irrigation-hymns
category: text
name_en: Purananuru & Sirupanatruppadai Hydraulic Irrigation Hymns
name_ta: புறநானூறு மற்றும் சிறுபாணாற்றுப்படை நீர்ப்பாசன இலக்கியப் பாடல்கள்
era: Classical Sangam Era
thinai: marutham
tags: [purananuru, sirupanatruppadai, sangam-text, irrigation-hymns, literature, marutham]
---

# Purananuru & Sirupanatruppadai Hydraulic Irrigation Hymns
(புறநானூறு மற்றும் சிறுபாணாற்றுப்படை நீர்ப்பாசன இலக்கியப் பாடல்கள்)

## 1. Classical Bardic Witness to Agrarian Technology
Sangam bardic anthologies provide vivid eyewitness documentation of hydraulic implements in daily operation across the *Marutham* (agricultural lowlands) and *Mullai* (pastoral margins). Rather than abstract theology, poets celebrated the physical mechanics of water extraction and its sovereign political centrality.

## 2. Textual Selections & Technical Analysis
1. **Purananuru (Poem 18 - Kudapulavanar to Pandya Neduncheziyan)**:
   - Proclaims that land without impounded water is dead earth:
     > *"நீரும் நிலனும் புணரி யோரே ஈண்டு உடம்பும் உயிரும் படைத்திசி னோரே... நிலன்நெளி மருங்கின் நீர்நிலை பெருகத் தட்டோ ரம்ம இவட்டட் டோரே"*
     *(Those who bring water and earth together give life to bodies in this world... whoever builds reservoirs where the land dips low establishes everlasting fame)*.
2. **Sirupanatruppadai (Lines 195-200)**:
   - Captures the melancholic auditory landscape of rural gardens at twilight, marked by the rhythmic groaning of the wooden lever sweep:
     > *"திண்திரள் ஏற்றத்துப் பையெனப் பெயர்ந்து..."*
     *(The sturdy, thick-limbed ettram lever slowly rocking and creaking as cold water splashes into channels)*.
3. **Perumpanatruppadai (Lines 95-102)**:
   - Details the kavalai ramp where the bullock driver sings work shanties (*aerotik-kannigal*) to keep time with the rhythm of the descending draft team and gushing leather snout.
"""
  },
  {
    "slug": "concept-gravity-fed-stone-flume-salam-field-distribution-hydrology",
    "file": "concept-gravity-fed-stone-flume-salam-field-distribution-hydrology.md",
    "category": "concept",
    "name_en": "Gravity-Fed Stone Flume (Salam) Field Distribution Hydrology",
    "name_ta": "ஈர்ப்புவிசைக் கருங்கல் நீரோடை சலப் பாசன நீரியல்",
    "era": "Classical Sangam to Medieval Era",
    "year_start": -300,
    "year_end": 1600,
    "thinai": "marutham",
    "summary_en": "Surface hydraulic conveyance system channeling lifted well water across tiered agricultural plots; utilizing chiseled granite receiver basins (salam or neer-thotti), sub-degree graded masonry flumes (kannaru), and wooden slide-gate distributors (madai) to prevent seepage and soil scour.",
    "summary_ta": "கிணற்றிலிருந்து இறைக்கப்பட்ட நீரை வயல்வெளிகளுக்குச் சமமாகக் கடத்தும் ஈர்ப்புவிசைக் கால்வாய் அமைப்பு; கருங்கல் தொட்டி (சலம்), மிக நுட்பமான சாய்வு கொண்ட கல் வாய்க்கால்கள் (கண்ணாறு) மற்றும் நீர் ஒழுங்கு மர மதகுகள் (மடை) மூலம் மண் அரிப்பைத் தடுத்து நீர் பாய்ச்சும் நீரியல் கலை.",
    "sources": [
      "Tamil Epigraphical Dictionary: Salam and Kannaru Terms",
      "Epigraphia Indica: Chola Channel Maintenance Decrees",
      "Field Hydro-Engineering Studies of Amaravathi Basin Irrigation Networks"
    ],
    "content": """---
slug: concept-gravity-fed-stone-flume-salam-field-distribution-hydrology
category: concept
name_en: Gravity-Fed Stone Flume (Salam) Field Distribution Hydrology
name_ta: ஈர்ப்புவிசைக் கருங்கல் நீரோடை சலப் பாசன நீரியல்
era: Classical Sangam to Medieval Era
thinai: marutham
tags: [salam, stone-flume, kannaru, field-hydrology, irrigation-channels, marutham]
---

# Gravity-Fed Stone Flume (Salam) Field Distribution Hydrology
(ஈர்ப்புவிசைக் கருங்கல் நீரோடை சலப் பாசன நீரியல்)

## 1. Hydraulic Architecture
Lifting water from deep wells represents only the initial phase of hydraulic engineering; conveying that water across porous sandy or loamy soils without excessive transmission loss requires calibrated surface flumes. Ancient Tamil water engineers developed the *Salam* (சலம்) and *Kannaru* (கண்ணாறு) conveyance network.

## 2. Technical Infrastructure
1. **Stilling Cistern (*Salam / Neer-Thotti*)**: A heavy chiseled granite or lime-plastered masonry cistern built immediately beneath the well discharge roller. It dissipates the kinetic impact of the 200-liter torrent pouring from the kavalai snout, stilling turbulence before entering the conduits.
2. **Masonry Feeder Flumes (*Kannaru*)**: Primary distribution channels elevated on stone masonry berms with a calculated hydraulic gradient of 1:300 to 1:500. This maintains steady laminar flow without scouring the ditch bed or stagnating.
3. **Distribution Sluice Gates (*Madai / Kalingu*)**: Fitted with grooved granite uprights and sliding wooden shut-off boards (*palagai*) allowing farmers to divert precise water volumes into secondary field ridges (*paathi*).
4. **Soil Moisture Conservation**: Water was led directly to the root zones of crop ridges (*varappu*) during dawn and dusk hours, minimizing evapotranspiration in the arid Kongu landscape.
"""
  },
  {
    "slug": "concept-integrated-kongu-chera-groundwater-hydrology-and-well-ecology",
    "file": "concept-integrated-kongu-chera-groundwater-hydrology-and-well-ecology.md",
    "category": "concept",
    "name_en": "Integrated Kongu Chera Groundwater Hydrology & Well Ecology",
    "name_ta": "கொங்குச் சேரர் ஒருங்கிணைந்த நிலத்தடி நீரியல் மற்றும் கிணற்றுச் சூழலியல் கோட்பாடு",
    "era": "Classical Sangam to Late Medieval",
    "year_start": -300,
    "year_end": 1600,
    "thinai": "marutham",
    "summary_en": "The comprehensive hydrological and agro-ecological science of the semi-arid Amaravathi and Noyyal basins; integrating watershed bunding, fractured crystalline aquifer recharge, sub-surface percolation, and balanced mechanical well extraction to support perennial crop polycultures.",
    "summary_ta": "வறண்ட கொங்கு நிலத்தின் அமராவதி மற்றும் நொய்யல் படுகைகளில் நிலத்தடி நீர் மேலாண்மைக்கான முழுமையான நீரியல் அறிவியல்; நீர்ப்பிடிப்புத் தடுப்பணைகள், படிகப் பாறை நிலத்தடி நீர் செறிவூட்டல், கசிவுப் பாசனம் மற்றும் ஏற்றக் கிணறுகள் வழியே ஆண்டு முழுமைக்கான பயிர் சாகுபடித் திட்டம்.",
    "sources": [
      "Kongu Chola Inscriptions on Watershed Boundaries (Karur and Dharapuram)",
      "Central Ground Water Board (CGWB) Hydrological Studies of Amaravathi Basin",
      "Epigraphia Carnatica Vol. X: Water Harvesting in Western Tamil Nadu"
    ],
    "content": """---
slug: concept-integrated-kongu-chera-groundwater-hydrology-and-well-ecology
category: concept
name_en: Integrated Kongu Chera Groundwater Hydrology & Well Ecology
name_ta: கொங்குச் சேரர் ஒருங்கிணைந்த நிலத்தடி நீரியல் மற்றும் கிணற்றுச் சூழலியல் கோட்பாடு
era: Classical Sangam to Late Medieval
thinai: marutham
tags: [groundwater, hydrology, kongu, chera, well-ecology, aquifer-recharge, watershed]
---

# Integrated Kongu Chera Groundwater Hydrology & Well Ecology
(கொங்குச் சேரர் ஒருங்கிணைந்த நிலத்தடி நீரியல் மற்றும் கிணற்றுச் சூழலியல் கோட்பாடு)

## 1. Agro-Ecological Equilibrium in the Kongu Rain-Shadow
The ancient farmers of Kongu Nadu developed an integrated hydrological equilibrium. Recognizing that crystalline gneiss aquifers yielded limited fracture storage, agrarian communities coordinated surface check-dams (*anaikattu*) with deep recharge wells.

## 2. Integrated Principles
- **Aquifer Replenishment via Eri Interception**: Seasonal storm runoff was guided into chain tanks (*kadavu eri*) situated upstream of well clusters, creating localized hydraulic recharge mounds that replenished the water table throughout dry summers.
- **Micro-Climate Buffering**: Dense multi-tier groves of neem, tamarind, and banyan planted around well perimeters reduced wind velocity and evapotranspiration from open water surfaces.
- **Polycultural Irrigation Rotations**: Lifted water was allocated with strict parsimony—early season paddy followed by drought-tolerant pulses (*kollu* / horsegram) and oilseeds (*ellu* / sesame), avoiding aquifer over-extraction.
"""
  },
  {
    "slug": "technology-modern-restoration-and-aquifer-recharge-of-historic-step-wells",
    "file": "technology-modern-restoration-and-aquifer-recharge-of-historic-step-wells.md",
    "category": "technology",
    "name_en": "Modern Restoration & Aquifer Recharge of Historic Step-Wells",
    "name_ta": "வரலாற்றுப் பெருங்கிணறுகள் நவீன மறுசீரமைப்பு மற்றும் நீர்ச்செறிவூட்டல் தொழில்நுட்பம்",
    "era": "Modern Era",
    "year_start": 1980,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Contemporary civil engineering and community-led restoration of ancient Chera stone step-wells (thuravu) in Karur and Kongu Nadu; utilizing silt desedimentation, injection well recharge shafts, bio-filtration sand beds, and solar-powered hydraulic lifting systems.",
    "summary_ta": "கரூர் மற்றும் கொங்குப் பகுதியில் உள்ள பழங்கால சேரர் கல்வெட்டுக் கிணறுகளைத் (துரவு) தூர்வாரி, நிலத்தடி நீர்மட்டம் உயர்த்தும் உட்செலுத்து குழாய்கள், மணல் வடிகட்டிகள் மற்றும் சூரியசக்தி நீரேற்றுப் பொறிகள் மூலம் புனரமைக்கும் நவீன தொழில்நுட்பம்.",
    "sources": [
      "Tamil Nadu Water Resources Department (WRD) Heritage Well Rehabilitation Reports",
      "Siruthuli & Kovai Kulangal Pathukaappu Amaippu Community Water Revival Studies",
      "UNESCO Heritage Guidelines on Ancient Water Architecture Conservation"
    ],
    "content": """---
slug: technology-modern-restoration-and-aquifer-recharge-of-historic-step-wells
category: technology
name_en: Modern Restoration & Aquifer Recharge of Historic Step-Wells
name_ta: வரலாற்றுப் பெருங்கிணறுகள் நவீன மறுசீரமைப்பு மற்றும் நீர்ச்செறிவூட்டல் தொழில்நுட்பம்
era: Modern Era
thinai: marutham
tags: [well-restoration, recharge-shaft, thuravu, karur, kongu, groundwater-revival, ecology]
---

# Modern Restoration & Aquifer Recharge of Historic Step-Wells
(வரலாற்றுப் பெருங்கிணறுகள் நவீன மறுசீரமைப்பு மற்றும் நீர்ச்செறிவூட்டல் தொழில்நுட்பம்)

## 1. Revival of Neglected Hydraulic Heritage
With the advent of motorized borewells in the late 20th century, thousands of ancient Chera step-wells (*thuravu*) fell into disuse and became choked with domestic silt and debris. Recent ecological movements in Karur and western Tamil Nadu have spearheaded systematic technical rehabilitation of these monumental water structures.

## 2. Restoration & Recharge Engineering
1. **Hydraulic Desiltation**: Gentle vacuum-suction desedimentation clears centuries of accumulated silt without damaging ancient mortared granite revetment walls.
2. **Rainwater Injection Shafts**: Perforated PVC shafts encased in gravel-and-charcoal biofilters direct monsoon roof and field runoff into dry step-wells, transforming them into high-volume groundwater recharge aquifers.
3. **Structural Stabilization**: Eroded granite coping stones and ettrak-kal fulcrum monoliths are consolidated using lime-surkhi pozzolanic mortars, matching original Sangam-era material elasticity.
4. **Solar Micro-Irrigation Integration**: Heritage wells are outfitted with low-head submersible solar pumps, feeding drip irrigation networks for community organic vegetable farming and agro-forestry.
"""
  }
]

NODES = [
  {
    "slug": "tradition-marutham-well-hydraulic-and-picottah-lift",
    "node_type": "tradition",
    "name_en": "Marutham Agricultural Well Hydraulics & Picottah Water-Lift Tradition",
    "name_ta": "மருதம் பாசனக் கிணற்று நீரியல் மற்றும் ஏற்ற நீரேற்று மரபு",
    "era": "Classical Sangam to Modern Era",
    "year_start": -300,
    "year_end": 1950,
    "thinai": "marutham",
    "summary_en": "Millennial riverine and inland agricultural tradition of lifting deep groundwater using counterpoised lever sweeps (ettram), bullock-driven leather buckets (kavalai), swing-baskets (irattikkai), and stone flume networks across central Tamil Nadu.",
    "summary_ta": "சமநிலை நெம்புகோல் ஏற்றம், காளைகள் இயக்கும் தோல் கவலை, பின்னல் இரட்டைக்கைக் கூடை மற்றும் கருங்கல் சல வாய்க்கால்கள் வழியே நிலத்தடி நீரை இறைத்துப் பாசனம் செய்த பண்டைத் தமிழரின் ஆயிரமாண்டு மருத நில நீரியல் மரபு.",
    "metadata": {
      "civilization": "Ancient Tamil",
      "corpus": "hydraulic_wells",
      "haven": "place-karur-ancient-chera-hydraulic-picottah-haven"
    }
  }
]

EDGES = [
  {
    "source_slug": "technology-counterpoised-lever-sweep-ettram-hydraulic-picottah",
    "target_slug": "tradition-marutham-well-hydraulic-and-picottah-lift",
    "relation_type": "PART_OF",
    "properties": {"role": "Primary lever sweep water-lift technology"}
  },
  {
    "source_slug": "artifact-bullock-drawn-stitched-leather-kavalai-water-bucket",
    "target_slug": "tradition-marutham-well-hydraulic-and-picottah-lift",
    "relation_type": "PART_OF",
    "properties": {"role": "Deep-well heavy volume lifting implement"}
  },
  {
    "source_slug": "concept-kavalai-medu-inclined-draft-ramp-gravity-mechanics",
    "target_slug": "artifact-bullock-drawn-stitched-leather-kavalai-water-bucket",
    "relation_type": "OPERATES",
    "properties": {"function": "Gravitational mechanical advantage for bullock draft"}
  },
  {
    "source_slug": "artifact-wicker-swing-basket-irattikkai-irrigation-scoop",
    "target_slug": "tradition-marutham-well-hydraulic-and-picottah-lift",
    "relation_type": "ENCOMPASSES",
    "properties": {"role": "Low-lift harmonic swing irrigation"}
  },
  {
    "source_slug": "institution-ancient-kongu-chera-irrigation-well-commons-guild",
    "target_slug": "place-karur-ancient-chera-hydraulic-picottah-haven",
    "relation_type": "LOCATED_AT",
    "properties": {"function": "Regional water administration and commons assembly"}
  },
  {
    "source_slug": "place-karur-ancient-chera-hydraulic-picottah-haven",
    "target_slug": "tradition-marutham-well-hydraulic-and-picottah-lift",
    "relation_type": "HAVEN_FOR",
    "properties": {"function": "Chera royal inland hydraulic capital"}
  },
  {
    "source_slug": "text-purananuru-and-sirupanatruppadai-hydraulic-irrigation-hymns",
    "target_slug": "place-karur-ancient-chera-hydraulic-picottah-haven",
    "relation_type": "RECORDS",
    "properties": {"evidence": "Sangam bardic hymns on river and well irrigation"}
  },
  {
    "source_slug": "concept-gravity-fed-stone-flume-salam-field-distribution-hydrology",
    "target_slug": "tradition-marutham-well-hydraulic-and-picottah-lift",
    "relation_type": "INTEGRATED_WITH",
    "properties": {"role": "Field conveyance and stone cistern hydrology"}
  },
  {
    "source_slug": "technology-counterpoised-lever-sweep-ettram-hydraulic-picottah",
    "target_slug": "place-karur-ancient-chera-hydraulic-picottah-haven",
    "relation_type": "PRACTICED_AT",
    "properties": {"site": "Amaravathi basin agricultural groves"}
  },
  {
    "source_slug": "artifact-bullock-drawn-stitched-leather-kavalai-water-bucket",
    "target_slug": "place-karur-ancient-chera-hydraulic-picottah-haven",
    "relation_type": "DEPLOYED_AT",
    "properties": {"site": "Karur bedrock step-well irrigation systems"}
  },
  {
    "source_slug": "concept-integrated-kongu-chera-groundwater-hydrology-and-well-ecology",
    "target_slug": "tradition-marutham-well-hydraulic-and-picottah-lift",
    "relation_type": "THEORIZES",
    "properties": {"science": "Aquifer recharge and polycultural water budgeting"}
  },
  {
    "source_slug": "technology-modern-restoration-and-aquifer-recharge-of-historic-step-wells",
    "target_slug": "place-karur-ancient-chera-hydraulic-picottah-haven",
    "relation_type": "REHABILITATES",
    "properties": {"initiative": "Community step-well desiltation and injection recharge"}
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
            n["summary_ta"], ["Moolam Chronicles Marutham Hydraulic Well Tradition"], "tradition",
            json.dumps(n.get("metadata", {}))
        ))
        print(f"Upserted tradition node: {n['slug']}")

    for d in DOSSIERS:
        props = {
            "source_file": f"{CATEGORY_DIRS[d['category']]}/{d['file']}",
            "civilization": "Ancient Tamil",
            "batch": "batch_65",
            "corpus": "hydraulic_wells"
        }
        if d["category"] == "place":
            props["coordinates"] = [10.9601, 78.0766]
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
            """, (src_slug, rel_type, tgt_slug, "material_culture", "Classical Sangam to Modern Era", json.dumps(e.get("properties", {})), "Moolam Chronicles"))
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
    print("=== Harvester Complete for hydraulic_wells! ===")

if __name__ == "__main__":
    main()
