#!/usr/bin/env python3
"""
Harvester: Batch 64 Corpus 1 - Ancient Tamil Palm-Leaf Manuscript Scribing & Palmyrography
(Borassus Flabellifer Curing, Ezhuthani Stylus Incision, Lampblack Groove Inking & Kaasu Palagai Binding)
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
    "slug": "technology-palm-leaf-tender-spear-curing-and-herbal-desiccation-technology",
    "file": "technology-palm-leaf-tender-spear-curing-and-herbal-desiccation-technology.md",
    "category": "technology",
    "name_en": "Palm-Leaf Tender Spear Curing & Herbal Desiccation Technology",
    "name_ta": "பனை ஓலைக் குருத்து பதப்படுத்துதல் மற்றும் மூலிகை உலர்த்தும் தொழில்நுட்பம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "palai",
    "summary_en": "Extraction of unopened apical tender spear leaves (kuruthu olai) from Borassus flabellifer palmyra palms, followed by rib-stripping, boiling in turmeric and calcium carbonate slaked lime water (chuna neer), controlled shade desiccation, and rib-smoothing with conch shells; preserves cellulose matrix flexibility, prevents embrittlement, and confers insect-resistant antimicrobial longevity.",
    "summary_ta": "பனை மரத்தின் விரியாத குருத்தோலைகளைப் பிரித்தெடுத்து, ஈர்க்கு நீக்கி, மஞ்சள் மற்றும் சுண்ணாம்பு கலந்த நீரில் வேகவைத்து, நிழலில் உலர்த்தி, சங்கு கொண்டு தேய்த்து மெருகேற்றும் பண்டைய பதப்படுத்தும் முறை; செல்லுலோஸ் நார்ப் பிணைப்பின் நெகிழ்வுத்தன்மையைப் பேணி பூச்சிகள் அரிக்காமல் பல நூற்றாண்டுகள் ஓலைகளைப் பாதுகாக்கிறது.",
    "sources": [
      "Tolkappiyam: Porulatikaram scribal codex transmission notes",
      "Saraswathi Mahal Library Palm-leaf Preservation Manuals",
      "Government Oriental Manuscripts Library (GOML) Conservation Records"
    ],
    "content": """---
slug: technology-palm-leaf-tender-spear-curing-and-herbal-desiccation-technology
category: technology
name_en: Palm-Leaf Tender Spear Curing & Herbal Desiccation Technology
name_ta: பனை ஓலைக் குருத்து பதப்படுத்துதல் மற்றும் மூலிகை உலர்த்தும் தொழில்நுட்பம்
era: Sangam Era to Modern Era
thinai: palai
tags: [palmyra, palm-leaf, manuscript, curing, kuruthu-olai, borassus-flabellifer, conservation]
---

# Palm-Leaf Tender Spear Curing & Herbal Desiccation Technology
(பனை ஓலைக் குருத்து பதப்படுத்துதல் மற்றும் மூலிகை உலர்த்தும் தொழில்நுட்பம்)

## 1. Overview & Civilizational Significance
In traditional Tamil civilization, the palmyra palm (*Borassus flabellifer*, பனை மரம்) formed the material foundation for literary preservation and administrative record-keeping. Unopened apical tender spear leaves (*kuruthu olai*, குருத்தோலை) possess optimal fiber density, uniform thickness, and pale surface coloration suitable for incised writing.

Without specialized chemical curing, raw palm leaves dry brittle, curl under humidity fluctuations, and degrade rapidly through fungal decay and cellulose-boring insect attack. The ancient Tamil curing process stabilized the leaf through alkaline boiling, herbal desiccation, and friction smoothing, creating a writing medium that survives for centuries.

## 2. Chemical Curing & Processing Stages
1. **Spear Leaf Harvesting (*Kuruthu Aruppu*)**: Harvesters climb the male or female palmyra to carefully sever the tightly packed, tender inner spear before fan-leaf unfolding occurs.
2. **Rib Extraction & Sizing**: The thick central fibrous rib (*eerku*) is removed with a curved razor knife. The blades are cut to standard codex lengths (typically 30 cm to 60 cm) and widths (3 cm to 5 cm).
3. **Alkaline Herbal Boiling (*Manjal-Chuna Vevikkal*)**: Leaf strips are bundled and immersed in large copper or earthenware caldrons containing boiling water infused with wild turmeric rhizome (*Curcuma aromatica*) and slaked lime (*chunam*, calcium carbonate). The alkali softens tough lignin fibers while curcumin infiltrates the plant cells as a permanent fungicide and insect repellent.
4. **Shade Desiccation (*Nizhal Ularthuthal*)**: The boiled leaves are removed and spread on reed mats under open-air thatched pavilions to dry slowly without direct UV sun exposure, preventing thermal warping and leaf cracking.
5. **Polishing with Conch Shells (*Sangu Theippu*)**: Dry leaves are stretched between wooden clamps and polished across both epidermal faces using heavy marine conch shells (*chank*) or smooth agate stones, creating a glass-smooth micro-planed surface.

## 3. Physical & Material Properties
- **Tensile Resilience**: High longitudinal tensile strength due to parallel unbranched vascular bundles.
- **Moisture Hysteresis**: Controlled equilibrium moisture content (10-12%) resistant to tropical fungal mildew.
- **Micro-Smoothness**: Conch polishing compresses outer epidermal cell walls, allowing smooth iron stylus gliding without transverse snags.
"""
  },
  {
    "slug": "artifact-tempered-iron-pointed-stylus-ezhuthani-engraving-implement",
    "file": "artifact-tempered-iron-pointed-stylus-ezhuthani-engraving-implement.md",
    "category": "artifact",
    "name_en": "Tempered Iron Pointed Stylus (Ezhuthani) Engraving Implement",
    "name_ta": "பதப்படுத்தப்பட்ட இரும்பு எழுத்தாணி வரைதல் கருவி",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Precision hand-forged wrought iron and steel stylus (ezhuthani / ezhuthu-kole) featuring an ultra-fine tempered needle point, balanced cylindrical brass or silver grip, palm-resting groove, and a top-mounted razor-sharp leaf trimming blade (vettu kathi); incises microscopic Tamil script grooves into the epidermal leaf layer without puncturing the leaf matrix.",
    "summary_ta": "நுண்முனை கொண்ட எஃகு ஊசி, பித்தளை அல்லது வெள்ளிப் பிடி, உள்ளங்கை தாங்கும் பள்ளம் மற்றும் மேற்பகுதியில் ஓலை வெட்டும் கூரிய கத்தி (வெட்டுக் கத்தி) இணைந்த இரும்பு எழுத்தாணி; பனை ஓலையின் மேல் அடுக்கைத் துளைக்காமல் வரைகோடு கிழித்துத் தமிழ் எழுத்துக்களைப் பொறிக்கும் முதன்மைக் கருவி.",
    "sources": [
      "Periyapuranam: scribal depictions and Thiru-murai writing",
      "Madras Government Museum Archaeological Metalwork Catalog",
      "Epigraphia Carnatica and Epigraphia Indica scribal implements review"
    ],
    "content": """---
slug: artifact-tempered-iron-pointed-stylus-ezhuthani-engraving-implement
category: artifact
name_en: Tempered Iron Pointed Stylus (Ezhuthani) Engraving Implement
name_ta: பதப்படுத்தப்பட்ட இரும்பு எழுத்தாணி வரைதல் கருவி
era: Sangam Era to Modern Era
thinai: marutham
tags: [stylus, ezhuthani, ezhuthukole, engraving, scribing, iron-implement, script]
---

# Tempered Iron Pointed Stylus (Ezhuthani) Engraving Implement
(பதப்படுத்தப்பட்ட இரும்பு எழுத்தாணி வரைதல் கருவி)

## 1. Overview & Tool Anatomy
The *Ezhuthani* (எழுத்தாணி) or *Ezhuthu-kole* (எழுத்துக் கோல்) is the quintessential writing implement of the classical and medieval Tamil world. Unlike ink pens that apply pigment to a surface, the ezhuthani is an engraving tool that physically carves incisions into the tough outer epidermis of cured palm leaves.

A master scribe's ezhuthani was a marvel of ergonomic and metallurgical balance, traditionally divided into four functional zones:
- **Needle Point (*Koormai Munai*)**: Quenched and tempered high-carbon steel point ground to a smooth parabolic contour that incises without tearing the leaf's parallel fiber veins.
- **Central Grip (*Pidi*)**: Octagonal or fluted cylindrical grip cast in brass, bronze, or silver to provide counterweight balance and prevent finger cramping during continuous 10-hour writing sessions.
- **Palm Rest (*Kai-Thaangi*)**: Curved ergonomic contour resting in the web between index finger and thumb.
- **Trimming Blade (*Vettu Kathi*)**: A razor-sharp curved chisel blade forged at the upper finial, used to trim ragged leaf margins, cut fresh leaves to exact length, and scrape away errors.

## 2. Typology of Tamil Styluses
1. **Gundu Ezhuthani (குண்டு எழுத்தாணி)**: Heavy spherical brass pommel creating downward gravitational pressure for rapid monumental transcriptions.
2. **Kadaayam Ezhuthani (கடைய எழுத்தாணி)**: Fine needle-thin stylus designed for miniature commentary scribing between the main lines (*urai ezhuthu*).
3. **Madakku Ezhuthani (மடக்கு எழுத்தாணி)**: Folding pocket stylus with bone or horn sheath, carried by traveling scholars, astrologers, and administrative tax assessors (*kanakkar*).

## 3. Scribal Mechanics
The scribe holds the cured palm leaf balanced across the left hand thumb and fingers. The ezhuthani is gripped firmly in the right hand with the left thumb acting as a sliding fulcrum. Letters are carved through swift circular wrist motions rather than finger movement.
"""
  },
  {
    "slug": "concept-lampblack-and-dhavana-oil-incised-groove-inking-mechanics",
    "file": "concept-lampblack-and-dhavana-oil-incised-groove-inking-mechanics.md",
    "category": "concept",
    "name_en": "Lampblack & Dhavana Oil Incised Groove Inking Mechanics",
    "name_ta": "விளக்கரி மற்றும் மரிக்கொழுந்துத் தைல உறைந்த மை நுட்பம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Chemical mechanics of contrasting incised palm leaf script grooves: ultrafine amorphous carbon lampblack (kan-mai / vilakku kari) collected from burnt sesame oil flames is blended with aromatic essential oils (dhavana, lemongrass, citronella, or clove oil) and rubbed over the carved leaf; carbon particles permanently lodge inside the microscopic incisions while the essential oils condition the leaf matrix and wipe clean from the uncarved epidermal plane.",
    "summary_ta": "எழுத்தாணியால் கீறப்பட்ட ஓலை வரிகளில் மை பூசும் வேதியியல் நுட்பம்; நல்லெண்ணெய் விளக்கில் சேகரிக்கப்பட்ட கார்பன் விளக்கரி (கண்மை), மரிக்கொழுந்து அல்லது எலுமிச்சைப் புல் தைலத்துடன் கலக்கப்பட்டு ஓலை மீது தேய்க்கப்படுகிறது; கார்பன் துகள்கள் கீறல்களில் படிந்து எழுத்துக்களைத் தெளிவாக்க, நறுமணத் தைலம் ஓலையின் வறட்சியைப் போக்கி பூச்சிகளை விரட்டுகிறது.",
    "sources": [
      "Traditional Indian Palm Leaf Preservation Handbooks (INTACH & NRLC)",
      "Saraswathi Mahal Rare Manuscript Chemical Treatment Monographs",
      "Journal of Chemical Heritage & Manuscript Pigment Studies"
    ],
    "content": """---
slug: concept-lampblack-and-dhavana-oil-incised-groove-inking-mechanics
category: concept
name_en: Lampblack & Dhavana Oil Incised Groove Inking Mechanics
name_ta: விளக்கரி மற்றும் மரிக்கொழுந்துத் தைல உறைந்த மை நுட்பம்
era: Sangam Era to Modern Era
thinai: marutham
tags: [lampblack, inking, dhavana-oil, kan-mai, palm-leaf, contrast, preservation]
---

# Lampblack & Dhavana Oil Incised Groove Inking Mechanics
(விளக்கரி மற்றும் மரிக்கொழுந்துத் தைல உறைந்த மை நுட்பம்)

## 1. Physical Mechanics of Contrast Enhancement
When an iron stylus incises a palm leaf, the freshly opened cellular channels appear faint and translucent. To make the text legibly readable, the leaf must undergo *Kan-mai Theithal* (கண்மை தேய்த்தல்) — an inking process governed by differential surface physics.

The process depends on two fundamental principles:
- **Mechanical Trapping**: Microscopic sub-micron amorphous carbon particles lodge securely within the rough microscopic fissures of the cut vascular channels.
- **Hydrophobic Epidermal Slip**: The smooth, waxy epidermal cuticle of the uncut leaf surface resists carbon adhesion, allowing excess slurry to be wiped off completely using soft cotton cloth or fine wood ash (*marath-thool*).

## 2. Chemical Composition of Traditional Scribal Slurry
- **Amorphous Carbon Lampblack (*Vilakku Kari / Kan-mai*)**: Formed by placing unglazed terracotta saucers over earthenware wick lamps fueled by cold-pressed sesame oil (*nallennai*) or castor oil (*aamanakku ennai*). The resulting soot consists of pure, nano-scale carbon spherical aggregates that never fade under ultraviolet sunlight.
- **Botanical Solvents & Plasticizers (*Mooligai Thailam*)**:
  - *Dhavana Thailam* (*Artemisia pallens*): Imparts high anti-microbial protection and persistent sweet herbal fragrance.
  - *Citronella & Lemongrass Oil* (*Karpura-pul Thailam*): Contains high concentrations of citronellal and citral, rendering the palm leaf utterly repellent to silverfish (*Lepisma saccharina*) and booklice (*Liposcelis*).
  - *Sesame Carrier Oil*: Plasticizes dried leaf fibers, restoring flexural resilience and preventing brittle fracture during seasonal humidity drops.

## 3. Application & Rubbing Protocol
1. The ink slurry is prepared in a brass mortar (*kallural*).
2. A soft cotton dauber (*panju thuni*) applies the mixture generously across the incised leaf surface.
3. Fine sieved river sand or bran powder (*thavidu*) is rubbed over the face to scrub off surface residue while packing the carbon deeply into every inscribed groove.
4. The leaf is polished with a dry flannel cloth, leaving glistening jet-black script against an amber-gold parchment background.
"""
  },
  {
    "slug": "artifact-perforated-manuscript-leaf-cord-binding-and-kaasu-palagai-chassis",
    "file": "artifact-perforated-manuscript-leaf-cord-binding-and-kaasu-palagai-chassis.md",
    "category": "artifact",
    "name_en": "Perforated Manuscript Leaf Cord Binding & Kaasu Palagai Chassis",
    "name_ta": "துளையிடப்பட்ட ஓலைநூல் கோர்ப்பு மற்றும் காசுப் பலகைச் சட்டம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Mechanical codex architecture of the Tamil palm leaf manuscript: leaves are punched with paired circular holes positioned at one-third and two-thirds span, strung upon braided hemp or raw silk cords (kayiru korthal), and clamped between heavy carved protective teak, rosewood, or ebony end-boards (kaasu palagai) secured with copper locking coins or wooden pins; prevents leaf warping, protects margins, and facilitates sequential flip-reading.",
    "summary_ta": "தமிழ் ஓலைச்சுவடியின் கூட்டுக் கட்டமைப்பு; ஓலையின் நீளத்தில் மூன்றில் ஒரு பங்கு இடைவெளியில் இரண்டு துளைகள் இடப்பட்டு, உறுதியான சணல் அல்லது பட்டு நூலால் கோர்க்கப்படுதல்; தேக்கு, ஈட்டி அல்லது கருங்காலி மரத்தாலான கனத்த பாதுகாப்புக் காசுப் பலகைகளுக்கு இடையில் வைத்து செப்புக் காசு அல்லது மர ஆணியால் இறுக்கிக் கட்டுதல்; ஓலைகள் வளைவதைத் தடுத்து வரிசை குலையாமல் பாதுகாக்க உதவுகிறது.",
    "sources": [
      "Traditional Tamil Palm-leaf Bookbinding Manuals (U.V. Swaminatha Iyer Library)",
      "Oriental Research Institute Manuscript Curation Records",
      "Archaeological Survey of India Conservation Directives"
    ],
    "content": """---
slug: artifact-perforated-manuscript-leaf-cord-binding-and-kaasu-palagai-chassis
category: artifact
name_en: Perforated Manuscript Leaf Cord Binding & Kaasu Palagai Chassis
name_ta: துளையிடப்பட்ட ஓலைநூல் கோர்ப்பு மற்றும் காசுப் பலகைச் சட்டம்
era: Sangam Era to Modern Era
thinai: marutham
tags: [binding, cord, kaasu-palagai, codex, chassis, manuscript, suwadi]
---

# Perforated Manuscript Leaf Cord Binding & Kaasu Palagai Chassis
(துளையிடப்பட்ட ஓலைநூல் கோர்ப்பு மற்றும் காசுப் பலகைச் சட்டம்)

## 1. Codex Structure & Engineering Principles
A complete classical Tamil palm leaf book (*Suwadi*, சுவடி or *Eedu*, ஏடு) is an ingenious portable mechanical filing system designed to hold between 50 and 500 individual folios in rigid compression while allowing free pagination.

The chassis relies on three core components:
1. **Precision Perforation (*Thulai Ittal*)**: Hot copper round punches melt and sever clean circular apertures (4 mm diameter) without propagating longitudinal stress fractures along the leaf grain. The holes are positioned precisely at balanced nodal points (traditionally located at one-third and two-thirds along the horizontal axis).
2. **Braided Binding Cord (*Korthal Kayiru*)**: Hand-twisted vegetable cords spun from sunn hemp (*Crotalaria juncea*) or multi-strand muga raw silk thread pass through the apertures. One cord serves as a permanent indexing pivot while the other cord loosens to allow the reader to pivot folios upward like modern flip-cards.
3. **Kaasu Palagai End-Boards (காசுப் பலகை)**: Heavy rectangular covers planed from dense heartwood — teak (*Tectona grandis*), East Indian rosewood (*Dalbergia latifolia*), or ebony (*Diospyros ebenum*). They bear beveled edges and outer relief carvings depicting Saraswati, Shiva, or floral creepers.

## 2. The Locking "Kaasu" Coin Mechanism
At the loose end of the binding cord sits a pierced copper coin (*kaasu*) or a turned ivory toggled peg (*kole*). Once the codex is closed, the cord is wrapped tightly around the wooden sandwich and wedged beneath the coin toggle, exerting constant hydraulic compression that flattens any hygroscopic leaf curling.

## 3. Storage & Pest Prevention
Assembled suwadis were stored wrapped in red or saffron-dyed turmeric khadi cloth (*kavi thuni*), which absorbs excess moisture and repels subterranean termites. They were placed inside ventilated teak cupboards (*marap-petti*) alongside dried calamus roots (*vasambu* / *Acorus calamus*) and whole black peppercorns.
"""
  },
  {
    "slug": "institution-ancient-thanjavur-saraswathi-mahal-manuscript-conservancy",
    "file": "institution-ancient-thanjavur-saraswathi-mahal-manuscript-conservancy.md",
    "category": "institution",
    "name_en": "Ancient Thanjavur Saraswathi Mahal Manuscript Conservancy",
    "name_ta": "பண்டைய தஞ்சாவூர் சரசுவதி மகால் ஓலைச்சுவடிப் பாதுகாப்புப் பேணகம்",
    "era": "Medieval Chola to Maratha Era",
    "year_start": 1000,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Royal archival repository and conservation institution situated within the Thanjavur palace complex; originated under the Imperial Cholas as a palace scriptorium (Saraswathi Bhandaram), expanded by Nayaka kings, and transformed by Serfoji II into one of Asia's oldest living manuscript repositories housing over 60,000 palm leaf and paper codices in Tamil, Sanskrit, Marathi, and Telugu.",
    "summary_ta": "தஞ்சாவூர் அரண்மனை வளாகத்தில் அமைந்துள்ள வரலாற்றுப் புகழ்பெற்ற அரச ஆவணக் காப்பகம் மற்றும் சுவடிப் பாதுகாப்பு நிறுவனம்; சோழர் காலத்தில் 'சரசுவதி பண்டாரம்' என்ற பெயரில் தோன்றி, நாயக்க மன்னர்களால் விரிவுபடுத்தப்பட்டு, தஞ்சை சரபோஜி மன்னரால் அரிய சுவடிப் பேணகமாக உருப்பெற்றது; தமிழ், சமஸ்கிருதம், மராத்தி மற்றும் தெலுங்கு மொழிகளில் 60,000-க்கும் மேற்பட்ட சுவடிகளைப் பாதுகாத்து வரும் ஆசியாவின் தொன்மையான களஞ்சியம்.",
    "sources": [
      "Thanjavur Saraswathi Mahal Library Descriptive Catalogues",
      "Serfoji II Royal Royal Records and European Correspondence",
      "Epigraphia Indica Vol. 21 (Rajaraja Chola temple library inscriptions)"
    ],
    "content": """---
slug: institution-ancient-thanjavur-saraswathi-mahal-manuscript-conservancy
category: institution
name_en: Ancient Thanjavur Saraswathi Mahal Manuscript Conservancy
name_ta: பண்டைய தஞ்சாவூர் சரசுவதி மகால் ஓலைச்சுவடிப் பாதுகாப்புப் பேணகம்
era: Medieval Chola to Maratha Era
thinai: marutham
tags: [saraswathi-mahal, thanjavur, manuscript, conservancy, chola, serfoji, library, archives]
---

# Ancient Thanjavur Saraswathi Mahal Manuscript Conservancy
(பண்டைய தஞ்சாவூர் சரசுவதி மகால் ஓலைச்சுவடிப் பாதுகாப்புப் பேணகம்)

## 1. Institutional Evolution & Lineage
The Thanjavur Saraswathi Mahal Library (*Thanjai Saraswathi Mahal Noolagam*) stands as one of the world's most enduring royal libraries and scriptoria. Inscriptional evidence from the Brihadisvara Temple indicates that Rajaraja Chola I and his successors maintained palace archives known as *Saraswathi Bhandaram* (சரசுவதி பண்டாரம்) to store state administrative decrees, temple endowments, musical treatises, and theological literature.

During the Thanjavur Nayaka era (16th-17th centuries), Raghunatha Nayaka and Achyutappa Nayaka systematically collected palm leaf manuscripts from across South India. The institution attained its golden age under Maratha Maharaja Serfoji II (reigned 1798–1832), an enlightened polymath who personally financed manuscript acquisition expeditions across Kashi, Varanasi, Bengal, and Tamil Nadu, employing squads of master scribes to clean, transcribe, catalog, and preserve fragile codices.

## 2. Conservation Protocols Developed at the Conservancy
The Saraswathi Mahal established rigorous traditional palm-leaf conservation techniques:
- **Periodic Oil Massaging (*Thailam Poosuthal*)**: Applying a formulated emulsion of citronella oil and cedarwood oil to keep ancient leaves supple.
- **Transcriptional Recension (*Padiyeduthal*)**: Systematically re-copying decaying manuscripts onto fresh cured kuruthu olai before the originals suffered fiber embrittlement.
- **Fumigation Chambers**: Treating codices in wooden chambers infused with smoke from neem leaves (*veppilai*), benzoin resin (*sambrani*), and sulfur vapors to kill hidden insect larvae.

## 3. Scope of Holdings
The collection encompasses over 60,000 manuscripts covering Medicine (Siddha, Ayurveda, and Unani pharmacopeias), Astronomy & Mathematics, Grammar (*Tolkappiyam*, *Nannool*), Sangam anthologies, Natya Sastra, and Chola administrative land surveys.
"""
  },
  {
    "slug": "place-thanjavur-ancient-chola-saraswathi-mahal-manuscript-haven",
    "file": "place-thanjavur-ancient-chola-saraswathi-mahal-manuscript-haven.md",
    "category": "place",
    "name_en": "Ancient Thanjavur Saraswathi Mahal Manuscript Haven",
    "name_ta": "பண்டைய தஞ்சாவூர் சரசுவதி மகால் சுவடிப் பேணகப் புவிசார் மையம்",
    "era": "Imperial Chola to Modern Era",
    "year_start": 850,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Historic royal citadel and manuscript scriptorium precinct within the Thanjavur palace grounds (latitude 10.7925° N, longitude 79.1378° E) in the heart of the fertile Cauvery Delta; served as the intellectual command center of the Chola, Nayaka, and Maratha dynasties, housing imperial scribes, palm-leaf seasoning yards, and manuscript vaults.",
    "summary_ta": "காவிரிப் படுகையின் வளமான தஞ்சாவூர் அரண்மனை வளாகத்தில் (10.7925° N, 79.1378° E) அமைந்துள்ள வரலாற்றுச் சிறப்புமிக்க அரச ஆவண மற்றும் சுவடிக் களஞ்சியம்; சோழ, நாயக்க, மராத்திய ஆட்சிக் காலங்களில் அறிவார்ந்த தலைமை மையமாகத் திகழ்ந்து, அரசவை எழுத்தர்கள், ஓலை பதப்படுத்தும் முற்றங்கள் மற்றும் சுவடிக் காப்பகங்களைக் கொண்டு விளங்கியது.",
    "sources": [
      "Archaeological Survey of India Thanjavur Palace Monuments Register",
      "Imperial Gazetteer of India: Tanjore District",
      "Tamil University Spatial Heritage GIS Mapping of Chola Capital"
    ],
    "content": """---
slug: place-thanjavur-ancient-chola-saraswathi-mahal-manuscript-haven
category: place
name_en: Ancient Thanjavur Saraswathi Mahal Manuscript Haven
name_ta: பண்டைய தஞ்சாவூர் சரசுவதி மகால் சுவடிப் பேணகப் புவிசார் மையம்
era: Imperial Chola to Modern Era
thinai: marutham
tags: [thanjavur, saraswathi-mahal, haven, chola-capital, cauvery-delta, palace, scriptorium]
---

# Ancient Thanjavur Saraswathi Mahal Manuscript Haven
(பண்டைய தஞ்சாவூர் சரசுவதி மகால் சுவடிப் பேணகப் புவிசார் மையம்)

## 1. Geographic & Spatial Context
The Saraswathi Mahal precinct is situated within the majestic Nayaka-Maratha Royal Palace complex of Thanjavur, located at coordinates 10.7925° N, 79.1378° E at an elevation of 57 meters above mean sea level in the agrarian *Marutham* delta of the Cauvery River.

This location provided ideal micro-climatic conditions for manuscript curatorship: protected thick masonry walls sheltered the vaults from extreme tropical thermal shocks, while nearby agrarian palm groves yielded a continuous supply of *Borassus flabellifer* fronds.

## 2. Architectural Features for Document Preservation
The manuscript chambers were constructed using classical hydraulic lime mortar and granite basement foundations:
- **High Vaulted Ceilings**: Facilitated hot air evacuation through clerestory ventilators, keeping the floor-level humidity steady.
- **Deep Recessed Niches (*Mada-kuzhigal*)**: Wall vaults insulated manuscripts from seasonal monsoonal humidity surges.
- **Teak Shelving Arrays**: Aromatic oils naturally present in Burma teak prevented wood-boring beetle penetration into stored codices.

## 3. Cultural & Academic Pilgrimage
Through the 19th and 20th centuries, scholars such as Dr. U.V. Swaminatha Iyer ("Tamil Thatha") frequented this haven to rediscover lost Sangam literary masterworks, transcribing fragile decaying palm-leaf leaves into printed editions that revived classical Tamil identity.
"""
  },
  {
    "slug": "text-tholkaappiyam-and-sangam-literary-transmission-scribal-recensions",
    "file": "text-tholkaappiyam-and-sangam-literary-transmission-scribal-recensions.md",
    "category": "text",
    "name_en": "Tholkaappiyam & Sangam Literary Transmission Scribal Recensions",
    "name_ta": "தொல்காப்பியம் மற்றும் சங்க இலக்கியச் சுவடிப் படிமுறைப் பெயர்ப்புகள்",
    "era": "Classical Sangam to Medieval Era",
    "year_start": -300,
    "year_end": 1800,
    "thinai": "marutham",
    "summary_en": "Corpus of primary grammatical, poetic, and philosophical recensions (Tholkaappiyam, Pathuppattu, Ettuthokai, Thirukkural) transmitted continuously across two millennia through iterative scribal copying on cured palm-leaf manuscripts; reflects orthographic innovations, scribal colophons (chuvadi paayiram), and editorial corrections by lineage commentators (Ilampooranar, Senavaraiyar, Nachinarkiniyar).",
    "summary_ta": "ஈராயிரத்திற்கும் மேற்பட்ட ஆண்டுகளாகப் பனை ஓலைச் சுவடிகள் வாயிலாகத் தலைமுறை தலைமுறையாகப் படி எடுத்துப் பேணப்பட்ட தொல்காப்பியம், பத்துப்பாட்டு, எட்டுத்தொகை, திருக்குறள் உள்ளிட்ட செவ்வியல் இலக்கியத் தொகுதிகள்; சுவடிப் பாயிரங்கள், எழுத்தர் குறிப்புகள் மற்றும் உரையாசிரியர்களின் (இளம்பூரணர், சேனாவரையர், நச்சினார்க்கினியர்) செப்பனிட்ட பாடபேதங்களை உள்ளடக்கியது.",
    "sources": [
      "U.V. Swaminatha Iyer: En Sarithiram (Autobiography on manuscript discovery)",
      "Tolkappiyam with Ilampooranam (S. Vaiyapuri Pillai Edition)",
      "Bulletin of the Institute of Traditional Cultures of South East Asia"
    ],
    "content": """---
slug: text-tholkaappiyam-and-sangam-literary-transmission-scribal-recensions
category: text
name_en: Tholkaappiyam & Sangam Literary Transmission Scribal Recensions
name_ta: தொல்காப்பியம் மற்றும் சங்க இலக்கியச் சுவடிப் படிமுறைப் பெயர்ப்புகள்
era: Classical Sangam to Medieval Era
thinai: marutham
tags: [tholkaappiyam, sangam, recensions, scribes, transmission, commentaries, manuscripts]
---

# Tholkaappiyam & Sangam Literary Transmission Scribal Recensions
(தொல்காப்பியம் மற்றும் சங்க இலக்கியச் சுவடிப் படிமுறைப் பெயர்ப்புகள்)

## 1. Transmission Dynamics & The Copyist Tradition
The preservation of pre-Christian Sangam literature represents a monumental civilizational achievement. Because a single palm leaf physically degrades within 250 to 350 years under tropical conditions, every surviving Sangam text was preserved through at least 6 to 8 successive generations of scribal re-copying (*Padiyeduthal*).

Scribes (*Ezhuthalar* / *Kanakkayar*) working in mutts, temple colleges (*ghatikas*), and royal courts copied texts letter by letter. To prevent transmission errors, pairs of scholars practiced cross-verification: one reader recited the exemplar leaf aloud while the copyist reviewed the freshly carved folio.

## 2. Anatomical Parts of a Scribal Recension
1. **Kaapu (Invocation)**: Opening verse seeking divine protection for the preservation of the manuscript.
2. **Patha-urai & Polippurai**: Parallel interlinear or bottom-margin commentaries elucidating obscure Sangam vocabulary.
3. **Paayiram (Colophon)**: Scribes typically concluded codices with a signature stanza stating:
   - Name of the patron who funded the copying.
   - Scribe's ancestral village and lineage.
   - The exact Tamil cyclic year, month, and solar asterism (*nakshatra*).
   - Humorous or poignant scribal pleas, such as: *"Ezhuthiya ezhuthu azhiyathu vaazhga; ezhuthinai thiruthi padithidum nallar periyoor"* (May the written word live forever; may benevolent readers forgive and correct any slip of the stylus).

## 3. Preservation of Commentarial Schools
Without palm-leaf suwadi recensions, the profound analytical commentaries of medieval savants—such as Ilampooranar, Senavaraiyar, Parimelazhagar, and Nachinarkiniyar—would have vanished. Their interlinear glosses preserved crucial definitions of Sangam landscapes (*thinai*), maritime trade routes, and extinct metallurgical terminologies.
"""
  },
  {
    "slug": "concept-scribal-orthography-and-circular-tamil-vatteluttu-script-evolution",
    "file": "concept-scribal-orthography-and-circular-tamil-vatteluttu-script-evolution.md",
    "category": "concept",
    "name_en": "Scribal Orthography & Circular Tamil-Vatteluttu Script Evolution",
    "name_ta": "சுவடி எழுத்துமுறையும் வட்டெழுத்து வரிவடிவப் பரிணாமமும்",
    "era": "Sangam Era to Medieval Era",
    "year_start": -300,
    "year_end": 1200,
    "thinai": "marutham",
    "summary_en": "Evolutionary palaeographical adaptation of Tamil script morphology driven by the physical constraints of palm-leaf substrates: angular, horizontal straight lines characteristic of stone epigraphy were replaced by rounded, circular loop ligatures (Vatteluttu and modern circular Tamil script) because horizontal cuts split the longitudinal vascular fibers, severing the fragile leaf into ribbons.",
    "summary_ta": "பனை ஓலையின் இயற்பியல் அமைப்பிற்கு ஏற்ப தமிழ் எழுத்துக்களின் வரிவடிவம் வட்டமாக மாறிய வரிவடிவப் பரிணாமம்; கற்பாறைகளில் செதுக்கப்பட்ட நேர்கோடுகள் ஓலையின் நரம்புகளுக்கு நேராகக் கீறப்படும் போது ஓலை கிழிந்துவிடும் என்பதால், கிடைமட்டக் கோடுகளுக்குப் பதிலாக வளைந்த வட்ட வடிவங்கள் (வட்டெழுத்து மற்றும் தற்காலத் தமிழ்) தோன்றி நிலைபெற்றன.",
    "sources": [
      "Iravatham Mahadevan: Early Tamil Epigraphy from the Earliest Times to the Sixth Century A.D.",
      "K.V. Ramesh: Indian Palaeography & Tamil Inscriptional Orthography",
      "Prof. Subbarayalu: Studies in Tamil Palm Leaf Epigraphy and Script Evolution"
    ],
    "content": """---
slug: concept-scribal-orthography-and-circular-tamil-vatteluttu-script-evolution
category: concept
name_en: Scribal Orthography & Circular Tamil-Vatteluttu Script Evolution
name_ta: சுவடி எழுத்துமுறையும் வட்டெழுத்து வரிவடிவப் பரிணாமமும்
era: Sangam Era to Medieval Era
thinai: marutham
tags: [orthography, vatteluttu, palaeography, script-evolution, palm-leaf, morphology]
---

# Scribal Orthography & Circular Tamil-Vatteluttu Script Evolution
(சுவடி எழுத்துமுறையும் வட்டெழுத்து வரிவடிவப் பரிணாமமும்)

## 1. Material Determinism in Epigraphy and Palaeography
In historical linguistics, the physical medium dictates the physical morphology of writing characters. While early Tamil-Brahmi inscriptions carved into granitic cave overhangs featured angular, straight vertical and horizontal strokes, the transition to palm-leaf writing (*Olai Ezhuthu*) necessitated a total re-engineering of letter shapes.

The anatomical structure of *Borassus flabellifer* leaves consists of millions of parallel, longitudinal cellulose tubes (vascular bundles). If a sharp iron stylus point is drawn horizontally parallel to these veins, it wedges between the fibers and rips the leaf apart.

## 2. Orthographic Adaptations
To safeguard leaf integrity, scribes innovated three fundamental morphological rules:
1. **Replacement of Horizontal Bars with Arcs**: Horizontal headers and crossbars were bent into semi-circular or sweeping curved loops.
2. **Circular Loop Ligatures (*Vatteluttu*)**: In the Pandya and Chera realms, letters transformed into *Vatteluttu* ("rounded script"), where characters consisted of continuous swirling curves executed without lifting the stylus tip.
3. **Absence of Punctuation Dots (*Pulli Illaamai*)**: Scribes deliberately omitted the grammatical diacritic dot (*pulli*, denoting a pure consonant like க், ச், த்) because pressing a sharp point deeply into a stationary spot punctured a hole through the leaf. Readers deduced whether a consonant was pure or vocalic through syntactic context (*sandhi*).

## 3. Structural Legacy in Modern Tamil
Modern Tamil orthography's fluid, rounded elegance—seen in characters like க, ங, ச, ஞ, த, ந, ப, ம, ய, ர, ல, வ—is the direct structural legacy of two millennia of palm-leaf scribal constraints.
"""
  },
  {
    "slug": "concept-integrated-palmyrographic-manuscript-preservation-paradigm",
    "file": "concept-integrated-palmyrographic-manuscript-preservation-paradigm.md",
    "category": "concept",
    "name_en": "Integrated Palmyrographic Manuscript Preservation Paradigm",
    "name_ta": "ஒருங்கிணைந்த பனை ஓலைச்சுவடிப் பாதுகாப்பு மற்றும் ஆவணவியல் முறைமை",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Comprehensive synthesis of Tamil palmyrographic science combining botanic leaf selection, alkaline curing, iron stylus engraving mechanics, lampblack aromatic inking, wood chassis binding, and traditional pest control protocols into an unbroken civilizational knowledge ecosystem.",
    "summary_ta": "பனை மரக் குருத்தோலைத் தேர்வு, காரநீர் வேவிப்பு, இரும்பு எழுத்தாணி வரைவியல், விளக்கெண்ணெய் விளக்கரி மை பூசுதல், மரப் பலகைக் கோர்ப்பு மற்றும் பாரம்பரிய பூச்சி விரட்டுதல் முறைகளை ஒருங்கிணைக்கும் முழுமையான தமிழ் ஆவணவியல் மற்றும் சுவடிப் பாதுகாப்பு அறிவியல் முறைமை.",
    "sources": [
      "Tamil University Thanjavur Palm Leaf Manuscript Heritage Series",
      "National Mission for Manuscripts (NMM) India Curation Protocols",
      "UNESCO Memory of the World: Tamil Palm-leaf Collections Register"
    ],
    "content": """---
slug: concept-integrated-palmyrographic-manuscript-preservation-paradigm
category: concept
name_en: Integrated Palmyrographic Manuscript Preservation Paradigm
name_ta: ஒருங்கிணைந்த பனை ஓலைச்சுவடிப் பாதுகாப்பு மற்றும் ஆவணவியல் முறைமை
era: Sangam Era to Modern Era
thinai: marutham
tags: [palmyrography, synthesis, preservation, manuscript-conservation, suwadi, knowledge-system]
---

# Integrated Palmyrographic Manuscript Preservation Paradigm
(ஒருங்கிணைந்த பனை ஓலைச்சுவடிப் பாதுகாப்பு மற்றும் ஆவணவியல் முறைமை)

## 1. The Palmyrographic Knowledge Loop
The survival of Tamil literature over millennia was not an accident of nature, but the outcome of a highly engineered, multi-disciplinary cultural technology known as Palmyrography (*Suwadi Iyal*).

This ecosystem seamlessly bridged:
- **Agronomy & Forestry**: Selective harvesting of *Borassus flabellifer* tender spear leaves without damaging maternal palm growth.
- **Biochemical Processing**: Alkaline turmeric-lime boiling preventing biological attack while preserving cellulose flexibility.
- **Metallurgy & Toolcraft**: Quenched carbon steel styluses (*ezhuthani*) capable of sub-millimeter precision incision.
- **Chemical Inking**: Stable amorphous carbon pigment suspended in aromatic essential oils combining visual contrast with anti-pest fumigation.
- **Micro-climate Architecture**: Wooden compression chassis (*kaasu palagai*) and dry herbal repository storage keeping humidity constant.

## 2. Preservation Through Reciprocal Copying
The fundamental tenet of the Tamil manuscript paradigm was active regenerative renewal. Rather than treating books as static museum relics, monastic academies (*aadheenams*) and royal courts maintained an institutional duty of periodic transcription. When a codex reached two centuries of age, disciples were assigned to re-incise fresh duplicates, ensuring textual immortality.
"""
  },
  {
    "slug": "technology-modern-curation-and-digitization-of-chola-palmleaf-manuscripts",
    "file": "technology-modern-curation-and-digitization-of-chola-palmleaf-manuscripts.md",
    "category": "technology",
    "name_en": "Modern Curation & Multispectral Digitization of Chola Palmleaf Manuscripts",
    "name_ta": "சோழர் கால ஓலைச்சுவடிகளின் நவீனப் பாதுகாப்பும் பன்னிறமாலை எண்ணிமமயமாக்கலும்",
    "era": "Modern Era",
    "year_start": 1950,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Contemporary archival methodology for preserving ancient palm leaf codices: combining non-destructive ultrasonic cleaning, citronella-cedarwood rehydration plasticization, optical character recognition (OCR) adapted for ancient scripts, and multispectral infrared reflectance imaging to reveal faded, degraded, or ink-eroded inscriptions.",
    "summary_ta": "பண்டைய ஓலைச்சுவடிகளைப் பாதுகாக்கும் நவீன ஆவணப் பாதுகாப்பு முறை; மீயொலி தூய்மையாக்கல், சிட்ரோனெல்லா-தேவதாரு தைல மறுநீரேற்றம், பன்னிறமாலை அகச்சிவப்பு ஒளிப்படவியல் மற்றும் தொல் எழுத்துக்களுக்கான தானியங்கி எண்ணிம உரைமாற்றத் (OCR) தொழில்நுட்பங்களின் ஒருங்கிணைப்பு.",
    "sources": [
      "National Mission for Manuscripts (NMM) Standard Operating Procedures for Preventive Conservation",
      "British Library Endangered Archives Programme: Tamil Manuscript Digitization Projects",
      "International Journal of Heritage Digital Imaging & Conservation"
    ],
    "content": """---
slug: technology-modern-curation-and-digitization-of-chola-palmleaf-manuscripts
category: technology
name_en: Modern Curation & Multispectral Digitization of Chola Palmleaf Manuscripts
name_ta: சோழர் கால ஓலைச்சுவடிகளின் நவீனப் பாதுகாப்பும் பன்னிறமாலை எண்ணிமமயமாக்கலும்
era: Modern Era
thinai: marutham
tags: [digitization, conservation, multispectral-imaging, palm-leaf, modern-curation, ocr, archives]
---

# Modern Curation & Multispectral Digitization of Chola Palmleaf Manuscripts
(சோழர் கால ஓலைச்சுவடிகளின் நவீனப் பாதுகாப்பும் பன்னிறமாலை எண்ணிமமயமாக்கலும்)

## 1. Challenges of Contemporary Palm Leaf Conservation
In modern archives such as the Saraswathi Mahal Library, the U.V. Swaminatha Iyer Library, and the Roja Muthiah Research Library, curators face accelerated degradation driven by atmospheric pollution, severe thermal fluctuations, and biological attacks by silverfish and dry rot fungi.

## 2. Conservation Protocol Pipeline
1. **Mechanical & Ultrasonic Dusting**: Brushing leaf margins with soft camel-hair brushes and gentle vacuum aspiration to remove insect frass and dust without scratching remaining ink.
2. **Re-humidification & Plasticizing**: Stiff, embrittled leaves are placed in controlled relative humidity chambers (65% RH) and conditioned with a micro-emulsion of citronella oil and virgin coconut oil, restoring leaf pliability so leaves can be flattened under light weights.
3. **Multispectral Infrared Imaging**: High-resolution sensors capture reflected light across infrared and ultraviolet wavelengths. Even where carbon lampblack has eroded away, the structural depressions carved by the iron stylus alter light scattering, allowing deep learning software to render crisp, readable digital facsimiles.
4. **Digital Archiving**: Uploading lossless TIFF and open IIIF compliant digital files into global heritage repositories, ensuring eternal worldwide access to classical Tamil thought.
"""
  }
]

NODES = [
  {
    "slug": "lore-chola-palmleaf-manuscript-scribing-tradition",
    "node_type": "tradition",
    "name_en": "Chola Palm-Leaf Manuscript Scribing & Palmyrography Tradition",
    "name_ta": "சோழர் காலப் பனை ஓலைச்சுவடி எழுத்து மற்றும் ஆவணவியல் மரபு",
    "era": "Imperial Chola Era",
    "year_start": 850,
    "year_end": 1279,
    "thinai": "marutham",
    "summary_en": "The institutionalized scribal and archival tradition of the Chola empire and Tamil civilization, producing durable palm-leaf codices (suwadi) through specialized kuruthu olai curing, iron stylus incision, aromatic lampblack inking, and wooden compression binding.",
    "summary_ta": "குருத்தோலை பதப்படுத்துதல், இரும்பு எழுத்தாணி வரைவியல், நறுமண விளக்கரி மை பூசுதல் மற்றும் மரப் பலகைக் கோர்ப்பு மூலம் நீடித்து நிற்கும் சுவடிகளை உருவாக்கிய சோழர் மற்றும் தமிழ் நாகரிகத்தின் முறைசார்ந்த ஆவணவியல் மரபு.",
    "metadata": {
      "haven": "place-thanjavur-ancient-chola-saraswathi-mahal-manuscript-haven",
      "primary_material": "Borassus flabellifer leaf, wrought iron, amorphous carbon",
      "institutional_hub": "institution-ancient-thanjavur-saraswathi-mahal-manuscript-conservancy"
    }
  }
]

EDGES = [
  {
    "source_slug": "lore-chola-palmleaf-manuscript-scribing-tradition",
    "target_slug": "technology-palm-leaf-tender-spear-curing-and-herbal-desiccation-technology",
    "relation_type": "employs_technology",
    "properties": {"phase": "raw_material_curing"}
  },
  {
    "source_slug": "lore-chola-palmleaf-manuscript-scribing-tradition",
    "target_slug": "artifact-tempered-iron-pointed-stylus-ezhuthani-engraving-implement",
    "relation_type": "utilizes_implement",
    "properties": {"role": "incision_and_engraving"}
  },
  {
    "source_slug": "lore-chola-palmleaf-manuscript-scribing-tradition",
    "target_slug": "concept-lampblack-and-dhavana-oil-incised-groove-inking-mechanics",
    "relation_type": "embodies_concept",
    "properties": {"role": "contrast_enhancement_and_preservation"}
  },
  {
    "source_slug": "lore-chola-palmleaf-manuscript-scribing-tradition",
    "target_slug": "artifact-perforated-manuscript-leaf-cord-binding-and-kaasu-palagai-chassis",
    "relation_type": "structures_into",
    "properties": {"format": "chassis_codex_binding"}
  },
  {
    "source_slug": "lore-chola-palmleaf-manuscript-scribing-tradition",
    "target_slug": "institution-ancient-thanjavur-saraswathi-mahal-manuscript-conservancy",
    "relation_type": "anchored_at_institution",
    "properties": {"role": "royal_scriptorium_and_conservation"}
  },
  {
    "source_slug": "lore-chola-palmleaf-manuscript-scribing-tradition",
    "target_slug": "place-thanjavur-ancient-chola-saraswathi-mahal-manuscript-haven",
    "relation_type": "spatial_haven",
    "properties": {"terrain": "marutham_cauvery_delta"}
  },
  {
    "source_slug": "lore-chola-palmleaf-manuscript-scribing-tradition",
    "target_slug": "text-tholkaappiyam-and-sangam-literary-transmission-scribal-recensions",
    "relation_type": "transmits_text",
    "properties": {"significance": "classical_canonical_recensions"}
  },
  {
    "source_slug": "lore-chola-palmleaf-manuscript-scribing-tradition",
    "target_slug": "concept-scribal-orthography-and-circular-tamil-vatteluttu-script-evolution",
    "relation_type": "shapes_orthography",
    "properties": {"evolution": "vatteluttu_circular_ligatures"}
  },
  {
    "source_slug": "lore-chola-palmleaf-manuscript-scribing-tradition",
    "target_slug": "concept-integrated-palmyrographic-manuscript-preservation-paradigm",
    "relation_type": "synthesizes_paradigm",
    "properties": {"domain": "holistic_palmyrography"}
  },
  {
    "source_slug": "lore-chola-palmleaf-manuscript-scribing-tradition",
    "target_slug": "technology-modern-curation-and-digitization-of-chola-palmleaf-manuscripts",
    "relation_type": "modernized_by",
    "properties": {"domain": "multispectral_imaging_and_ocr"}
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
            "corpus": "palm_leaf_scribing"
        }
        if d["category"] == "place":
            props["coordinates"] = [10.7925, 79.1378]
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
    print("=== Harvester Complete for palm_leaf_scribing! ===")

if __name__ == "__main__":
    main()
