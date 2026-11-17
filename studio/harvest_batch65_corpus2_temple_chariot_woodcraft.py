#!/usr/bin/env python3
"""
Harvester: Batch 65 Corpus 2 - Ancient Tamil Temple Chariot (Thaer) Woodcarving & Wheel Mechanics
(Madhuca Longifolia Joinery, Solid Disc Segmented Wheels, Thirugu-Kal Steering, Vadam Coir Cables & Thiruvarur Azhi Thaer)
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
    "slug": "technology-monolithic-temple-chariot-joinery-and-structural-engineering",
    "file": "technology-monolithic-temple-chariot-joinery-and-structural-engineering.md",
    "category": "technology",
    "name_en": "Monolithic Temple Chariot Joinery & Structural Engineering",
    "name_ta": "பெருங்கோயில் மரத் தேர் மூட்டுவேலை மற்றும் கட்டமைப்புப் பொறியியல்",
    "era": "Early Medieval to Modern Era",
    "year_start": 700,
    "year_end": 1900,
    "thinai": "marutham",
    "summary_en": "Architectural and structural engineering of colossal Tamil processional temple cars (Thaer / Ratha) scaling up to 300+ tons; utilizing mortise-and-tenon interlocking joinery without iron spikes, dense seasoned Madhuca longifolia (iluppai) and teak timber frameworks, and stepped pyramidal vimana superstructures.",
    "summary_ta": "300 டன்களுக்கும் அதிகமான எடைகொண்ட தமிழ் பெருங்கோயில் மரத் தேர்களின் கட்டமைப்பு மற்றும் மூட்டுவேலைப் பொறியியல்; இரும்பு ஆணிகள் இன்றி மரக் குடைவு-முளை மூட்டுகளைக் கொண்டு இலுப்பை மற்றும் தேக்கு மர சட்டகங்களால் அமைக்கப்பட்ட அடுக்கு மாட விமானக் கட்டமைப்பு முறை.",
    "sources": [
      "Manasara Shilpa Shastra: Ratha Lakshana Vidhi Chapters",
      "Mayamata Vastu Shastra: Chariot Carpentry and Wood Selection",
      "Thiruvarur Temple Inscriptions: Azhi Thaer Rebuilding Records"
    ],
    "content": """---
slug: technology-monolithic-temple-chariot-joinery-and-structural-engineering
category: technology
name_en: Monolithic Temple Chariot Joinery & Structural Engineering
name_ta: பெருங்கோயில் மரத் தேர் மூட்டுவேலை மற்றும் கட்டமைப்புப் பொறியியல்
era: Early Medieval to Modern Era
thinai: marutham
tags: [chariot-joinery, azhi-thaer, thiruvarur, woodcraft, ratha, carpentry, marutham]
---

# Monolithic Temple Chariot Joinery & Structural Engineering
(பெருங்கோயில் மரத் தேர் மூட்டுவேலை மற்றும் கட்டமைப்புப் பொறியியல்)

## 1. Overview & Structural Grandeur
The Dravidian temple chariot (*Thaer*, தேர் or *Ratha*) represents mobile monumental sacred architecture. Reaching monumental heights exceeding 90 feet and dry weights over 300 metric tons—exemplified by the *Thiruvarur Azhi Thaer*—these vehicles are constructed entirely from seasoned timber joined by intricate interlocking joinery capable of withstanding colossal torsional and dynamic shock forces during transit.

## 2. Timber Selection & Seasoning Science
1. **Madhuca longifolia (*Iluppai*, இலுப்பை)**: Dense, oily, close-grained hardwood resistant to termite attack, selected specifically for bottom chassis beams (*adi-maram*), axle beds (*achu-maram*), and wheel segments due to high compressive strength.
2. **Tectona grandis (*Thekku*, தேக்கு)**: High-tensile, dimensionally stable teak used for upright vertical columns (*thoon*), cross-braces (*kavai*), and decorative canopy tiers.
3. **Timber Seasoning (*Maram Parthal*)**: Massive tree trunks were felled according to lunar cycles and submerged in river silt or temple tank mud for two to three years to leech out water-soluble sap before prolonged air desiccation in shaded sheds.

## 3. Structural Joinery & Mechanical Assembly
- **Interlocking Tenon-and-Mortise (*Kudai-Mulai*)**: Structural joints utilize blind mortises and hardwood dowels (*aani / mulai*) carved from ebony (*karungali*) or tamarind heartwood, avoiding metal bolts which rust and cause localized fiber split.
- **Stepped Tier Framework (*Thattu Varisai*)**:
  - *Upapitham / Adhistana*: Heavy foundation plinth absorbing kinetic road shocks.
  - *Deva-Koshtam / Simhasanam*: Mid-level sanctum deck housing the consecrated bronze murtis.
  - *Vimana Superstructure*: Stepped octagonal or circular pyramidal bamboo-and-timber canopy terminating in a copper kalasam finial.
"""
  },
  {
    "slug": "artifact-segmented-solid-timber-chariot-disc-wheels-and-iron-linchpins",
    "file": "artifact-segmented-solid-timber-chariot-disc-wheels-and-iron-linchpins.md",
    "category": "artifact",
    "name_en": "Segmented Solid Timber Chariot Disc Wheels & Iron Linchpins",
    "name_ta": "கண்ட மரத் தேர் உருளைச் சக்கரங்கள் மற்றும் இரும்பு அச்சாணிகள்",
    "era": "Early Medieval to Modern Era",
    "year_start": 700,
    "year_end": 1900,
    "thinai": "marutham",
    "summary_en": "Massive multi-segment solid wooden wheels (kadalai / thirugu kal) measuring up to 9 feet in diameter and 3 feet in tread width, crafted from curved iluppai timber segments secured by shrunk-on wrought-iron tire rings and heavy forged axle linchpins (achani).",
    "summary_ta": "9 அடி விட்டமும் 3 அடி அகலமும் கொண்ட பிரம்மாண்டமான பலகண்ட மர உருளைச் சக்கரங்கள் (கடலை / திருகு கால்); வளைந்த இலுப்பை மரக் கண்டங்களை இணைத்து தீயில் காய்ச்சி இறக்கப்பட்ட இரும்புப் பட்டய வளையங்கள் மற்றும் அச்சாணிகளால் பிணைக்கப்பட்ட தேர் சக்கர அமைப்பு.",
    "sources": [
      "South Indian Temple Inscriptions: Epigraphical References to Chariot Wheels",
      "Manual of the District of Tanjore: Construction of the Great Car of Tiruvarur",
      "Shilpa Ratna: Wooden Chariot Wheel Proportion Rules"
    ],
    "content": """---
slug: artifact-segmented-solid-timber-chariot-disc-wheels-and-iron-linchpins
category: artifact
name_en: Segmented Solid Timber Chariot Disc Wheels & Iron Linchpins
name_ta: கண்ட மரத் தேர் உருளைச் சக்கரங்கள் மற்றும் இரும்பு அச்சாணிகள்
era: Early Medieval to Modern Era
thinai: marutham
tags: [chariot-wheels, kadalai, achani, iluppai, thirugu-kal, mechanical-engineering]
---

# Segmented Solid Timber Chariot Disc Wheels & Iron Linchpins
(கண்ட மரத் தேர் உருளைச் சக்கரங்கள் மற்றும் இரும்பு அச்சாணிகள்)

## 1. Mechanical Anatomy & Load Capacity
The wheels of a monumental temple chariot bear dynamic loads exceeding 80 to 90 metric tons per wheel. Rather than spoked wheels, which would shatter under such immense concentrated weight, ancient Tamil master wheelwrights developed segmented solid timber discs known colloquially as *Kadalai* (கடலை) or *Thirugu Kal* (திருகு கால்).

## 2. Construction Methodology
1. **Curved Segment Assembly (*Kandam*)**: Each wheel is composed of 3 to 4 massive interlocking segments sawn from colossal trunks of *Madhuca longifolia* (*iluppai*). The inner seams are cut with interlocking zig-zag tongue-and-groove joints.
2. **Central Hub (*Kudam / Nabhi*)**: A central bore of 12-16 inches diameter lined with a forged iron bushing sleeve receives the massive stationary or rotating iron-clad timber axle (*achuk-kodu*).
3. **Thermal Iron Tire Fitting (*Irumbu Pattai*)**: A heavy wrought-iron tire ring (2-3 inches thick) forged slightly undersized was heated in open charcoal trenches until glowing red expansion occurred. It was quickly levered onto the wooden wheel circumference and immediately quenched with cold water, shrinking fiercely to bind the timber segments into an indestructible monolithic disc.
4. **Forged Steel Linchpins (*Achani*)**: Heavy tapered iron linchpins with ornate elephant or yali finials inserted through the outer axle ends to prevent axial wheel slippage during intense lateral cornering forces.
"""
  },
  {
    "slug": "concept-chariot-mechanical-turning-leverage-and-thirugu-kal-braking",
    "file": "concept-chariot-mechanical-turning-leverage-and-thirugu-kal-braking.md",
    "category": "concept",
    "name_en": "Chariot Mechanical Turning Leverage & Thirugu-Kal Braking",
    "name_ta": "தேர் திருப்புநெம்புகோல் விசை மற்றும் திருகுகால் நிறுத்து முறை",
    "era": "Early Medieval to Modern Era",
    "year_start": 700,
    "year_end": 1900,
    "thinai": "marutham",
    "summary_en": "Kinetic and maneuvering mechanics for steering and braking 300-ton temple chariots around 90-degree street corners; combining wedge-shaped wooden pivoting chocks (thirugu-kattai), heavy timber crowbar levers (muttuk-kollu), and frictional wheel-arrest wedges to halt runaway inertia.",
    "summary_ta": "300 டன் எடையுள்ள பிரம்மாண்டத் தேர்களை மாட வீதிகளின் செங்கோணத் திருப்பங்களில் திருப்பவும் நிறுத்தவும் பயன்படும் நெம்புகோல் விசை, ஆப்பு மரக் கட்டைகள் (திருகுக் கட்டை), நீண்ட தடி நெம்புகோல்கள் மற்றும் உடனடி வேகத்தடை உத்திகள் அடங்கிய இயந்திரவியல் முறை.",
    "sources": [
      "Traditional Tamil Shilpi Guild Oral Archives (Thatcha Acharyas)",
      "Madras District Gazetteers: Tanjore Volume on Chariot Festivals",
      "Field Observations: Thiruvarur Azhi Thaer Annual Panguni Festival"
    ],
    "content": """---
slug: concept-chariot-mechanical-turning-leverage-and-thirugu-kal-braking
category: concept
name_en: Chariot Mechanical Turning Leverage & Thirugu-Kal Braking
name_ta: தேர் திருப்புநெம்புகோல் விசை மற்றும் திருகுகால் நிறுத்து முறை
era: Early Medieval to Modern Era
thinai: marutham
tags: [chariot-steering, thirugu-kal, braking, lever-mechanics, kinetics, physics]
---

# Chariot Mechanical Turning Leverage & Thirugu-Kal Braking
(தேர் திருப்புநெம்புகோல் விசை மற்றும் திருகுகால் நிறுத்து முறை)

## 1. The Challenge of Monumental Inertia
Unlike modern vehicles with differential gearboxes and steering knuckles, a monumental temple chariot possesses fixed rigid axles. When navigating the four right-angled corners (*Mada Veethi Sandhukkal*) around the temple perimeter, turning a 300-ton apparatus without flipping or de-rimming requires sophisticated application of mechanical lever principles and friction control.

## 2. Cornering Mechanics (*Thiruppu Murai*)
1. **The Pivot Anchor (*Kattai Poduthal*)**: Master mechanics thrust a heavy wedge-shaped mahogany or tamarind wooden chock (*thirugu-kattai*) directly under the inner rear wheel. As the front towing ropes pull diagonally, the inner wheel locks as a stationary pivot point, forcing the outer wheels to skid and arc through the turn.
2. **Leverage Squads (*Muttuk-kollu / Alavangu*)**: Teams of 20 to 30 skilled artisans armed with 25-foot seasoned timber poles (*muttuk-kollu*) place the ends beneath the wheel rim and heave in rhythm to manual chants (*aielo-aielo*), hopping the wheel sideways inch by inch.
3. **Emergency Braking**: To arrest forward momentum on downhill road slopes or prevent collisions, wedge runners throw thick wooden brake chocks (*muttu-kattai*) under the front wheels simultaneously, converting rolling kinetic energy into frictional heat and acoustic groaning.
"""
  },
  {
    "slug": "artifact-braided-coconut-coir-monumental-towing-ropes",
    "file": "artifact-braided-coconut-coir-monumental-towing-ropes.md",
    "category": "artifact",
    "name_en": "Braided Coconut-Coir Monumental Towing Ropes (Vadam)",
    "name_ta": "முறுக்கேற்றிய தென்னை நார்க் பெருவடம்",
    "era": "Early Medieval to Modern Era",
    "year_start": 700,
    "year_end": 1900,
    "thinai": "marutham",
    "summary_en": "Colossal hand-braided four-strand coconut coir haulage cables (thaer vadam) measuring up to 1.5-2 feet in circumference and 300-400 meters in length; engineered with high tensile resilience and shock-absorbing elongation to harness the synchronized tractive force of 10,000+ devotees.",
    "summary_ta": "1.5 முதல் 2 அடி சுற்றளவும் 300-400 மீட்டர் நீளமும் கொண்ட நான்கு புரி தென்னை நார்க் பெருவடங்கள் (தேர் வடம்); பதினாயிரத்துக்கும் மேற்பட்ட பக்தர்கள் ஒரே நேரத்தில் இழுக்கும்போது அறுந்துவிடாமல் இழுவிசையைத் தாங்கும் மீள்தன்மை கொண்ட வட அமைப்பு.",
    "sources": [
      "Thiruvarur Temple Devasthanam Festival Records: Vadam Procurement Accounts",
      "Traditional Coir Manufacturing Guild Records of Pollachi and Cauvery Delta",
      "Madras Government Museum Bulletins on Indigenous Rope Technology"
    ],
    "content": """---
slug: artifact-braided-coconut-coir-monumental-towing-ropes
category: artifact
name_en: Braided Coconut-Coir Monumental Towing Ropes (Vadam)
name_ta: முறுக்கேற்றிய தென்னை நார்க் பெருவடம்
era: Early Medieval to Modern Era
thinai: marutham
tags: [thaer-vadam, coir-rope, tensile-strength, pulling-cable, thiruvarur, marutham]
---

# Braided Coconut-Coir Monumental Towing Ropes (Vadam)
(முறுக்கேற்றிய தென்னை நார்க் பெருவடம்)

## 1. Material Architecture & Tensile Properties
The movement of a monumental temple chariot requires immense tractive force. This power is transmitted exclusively through giant ropes known as *Vadam* (வடம்). Coconut coir fiber (*Cocos nucifera*) is chosen because of its extraordinary natural elasticity (elongation up to 30% before rupture) and high resistance to microbial rot and abrasion.

## 2. Fabrication Process
1. **Retting & Beating**: Coconut husks soaked for six months in backwater ponds are beaten with wooden mallets to extract golden bristle fibers (*naaru*).
2. **Multi-Ply Twisting (*Muru-Kettuthal*)**: Thousands of yarn strands are spun on rotating wooden twisters into primary cords, which are then combined into four secondary thick strands (*puri*).
3. **Core Cable Weaving**: Four heavy strands are braided around a central treated core rope, producing a final cable measuring 18 to 24 inches in circumference and weighing several metric tons.
4. **Anchor Fastening**: The ropes are looped around the main lower bolster beam (*adi-maram*) of the chariot using oversized timber toggles and double clove-hitch knots wrapped in raw buffalo leather to prevent chafing.
"""
  },
  {
    "slug": "institution-ancient-thiruvarur-chola-ratha-shilpi-guild",
    "file": "institution-ancient-thiruvarur-chola-ratha-shilpi-guild.md",
    "category": "institution",
    "name_en": "Ancient Thiruvarur Chola Ratha Shilpi Guild",
    "name_ta": "பண்டைய திருவாரூர்ச் சோழர் இரத சிற்ப ஆசாரியர் குழாம்",
    "era": "Early Medieval to Modern Era",
    "year_start": 800,
    "year_end": 1800,
    "thinai": "marutham",
    "summary_en": "Hereditary guild of master chariot architects, carpenters, and wood sculptors (Ratha Shilpis and Thatcha Acharyas) centered at Thiruvarur; operating under royal Chola endowments to design, build, maintain, and steer colossal processional chariots across South Indian temple citadels.",
    "summary_ta": "திருவாரூரை மையமாகக் கொண்டு சோழர் அரச மானியங்களின் கீழ் செயல்பட்ட பரம்பரை இரத சிற்பிகள் மற்றும் தச்ச ஆசாரியர் குழாம்; பிரம்மாண்ட கோயில் தேர்களை வடிவமைத்தல், செதுக்குதல், பராமரித்தல் மற்றும் உற்சவங்களில் இயக்குவதற்கான சிறப்புரிமை பெற்ற கலைஞர் சங்கம்.",
    "sources": [
      "Rajaraja Chola Epigraphs at Thiruvarur Thyagaraja Temple",
      "South Indian Inscriptions Vol. II: Architectural Guild Charters",
      "Manuscripts of Thatcha Sasthiram in Saraswathi Mahal Library"
    ],
    "content": """---
slug: institution-ancient-thiruvarur-chola-ratha-shilpi-guild
category: institution
name_en: Ancient Thiruvarur Chola Ratha Shilpi Guild
name_ta: பண்டைய திருவாரூர்ச் சோழர் இரத சிற்ப ஆசாரியர் குழாம்
era: Early Medieval to Modern Era
thinai: marutham
tags: [ratha-shilpi, thatch-acharyas, guild, chola, thiruvarur, wood-sculptors]
---

# Ancient Thiruvarur Chola Ratha Shilpi Guild
(பண்டைய திருவாரூர்ச் சோழர் இரத சிற்ப ஆசாரியர் குழாம்)

## 1. Guild History & Royal Charters
The Ratha Shilpis (இரத சிற்பிகள்) and Thatcha Acharyas (தச்ச ஆசாரியர்கள்) formed an elite guild of architectural carpenters endowed with royal tax-free land (*shilpa-kaani*). Established during the Imperial Chola era and patronized through subsequent Nayaka and Maratha dynasties, this guild preserved oral and manuscript canons of sacred mobile engineering.

## 2. Institutional Responsibilities
- **Canonic Architectural Design**: Creating scale cord layouts (*soothiram*) defining the sacred proportions of base plinths, pillar modules, and canopy curvatures.
- **Ritual Timber Felling**: Performing *Vriksha Pooja* (tree blessing rituals) in protected sacred groves (*nandavanam*) to inspect tree vitality and grain alignment before cutting.
- **Sculptural Execution**: Carving hundreds of puranic panels, bracket figures, and guardian deities covering the exterior plinth.
- **Flight Direction & Steering**: During the annual car festival, master guild leaders stand on the front beam platform directing the 10,000 pullers and coordinating lever crews with whistle and flag signals.
"""
  },
  {
    "slug": "place-thiruvarur-ancient-chola-azhi-thaer-woodcraft-haven",
    "file": "place-thiruvarur-ancient-chola-azhi-thaer-woodcraft-haven.md",
    "category": "place",
    "name_en": "Ancient Thiruvarur Chola Azhi Thaer Woodcraft Haven",
    "name_ta": "பண்டைய திருவாரூர்ச் சோழர் ஆழித்தேர் மரச்சிற்பப் புகலிடம்",
    "era": "Early Medieval to Modern Era",
    "year_start": 800,
    "year_end": 1900,
    "thinai": "marutham",
    "summary_en": "Sacred Chola temple city in the fertile Cauvery Delta, home to Sri Thyagaraja Swamy Temple and the monumental Azhi Thaer; celebrated for wide processional car avenues (mada veethi), car-rest sheds (thaer mutti), and centuries of continuous temple chariot craftsmanship.",
    "summary_ta": "காவிரி டெல்டாவில் அமைந்துள்ள சோழர் காலப் புகழ்பெற்ற திருவாரூர் தியாகராஜ சுவாமி கோயில் திருத்தலம்; ஆசியாவின் மிகப்பெரிய ஆழித்தேர், நான்கு பெரும் மாட வீதிகள், தேர் முட்டி மற்றும் தலைமுறை தலைமுறையாகத் தொடரும் மரச்சிற்பக் கலைக்குரிய வரலாற்றுப் புகலிடம்.",
    "sources": [
      "Thevaram: Appar and Sundarar Hymns on Thiruvarur Temple Car",
      "Imperial Gazetteer of India: Thanjavur District, Tiruvarur",
      "Tamil Nadu State Archaeology Department: Thiruvarur Monuments Survey"
    ],
    "content": """---
slug: place-thiruvarur-ancient-chola-azhi-thaer-woodcraft-haven
category: place
name_en: Ancient Thiruvarur Chola Azhi Thaer Woodcraft Haven
name_ta: பண்டைய திருவாரூர்ச் சோழர் ஆழித்தேர் மரச்சிற்பப் புகலிடம்
era: Early Medieval to Modern Era
thinai: marutham
tags: [thiruvarur, azhi-thaer, haven, chola, cauvery-delta, thyagaraja, marutham]
---

# Ancient Thiruvarur Chola Azhi Thaer Woodcraft Haven
(பண்டைய திருவாரூர்ச் சோழர் ஆழித்தேர் மரச்சிற்பப் புகலிடம்)

## 1. Geographical & Sacred Setting
Thiruvarur (located at 10.7761° N, 79.6344° E in the heart of the Cauvery Delta, Tamil Nadu) is synonymous with temple chariot culture in South India. Surrounding the immense Thyagarajaswamy temple complex and the 33-acre Kamalalayam sacred tank are the four majestic *Mada Veethigal*—broad paved processional avenues designed explicitly to accommodate the grand sweep of the temple car.

## 2. The Colossus: Azhi Thaer
The Thiruvarur *Azhi Thaer* (ஆழித்தேர்) is celebrated as the largest operational temple chariot in Asia:
- **Base Weight**: 300 to 360 metric tons without decorative superstructure.
- **Overall Height**: 96 feet when fully adorned with ceremonial fabric canopies and finials.
- **Wheel Geometry**: 4 massive solid iluppai timber wheels, each 9 feet in diameter and 3.5 feet in face width.
- **Processional Route**: 2.5 kilometers traversed across several days through the collective manual labor of over 20,000 citizens from surrounding agricultural villages.

## 3. Civic & Urban Infrastructure
- **Thaer Mutti**: Massive covered masonry sheds flanking the eastern temple gopuram where the chariot sits sheltered from tropical sun and rain during off-festival months.
- **Corner Clearances**: Broad rounded street corners engineered centuries ago to prevent wheel rim impaction on corner houses.
"""
  },
  {
    "slug": "text-azhi-thaer-vaibhavam-and-shilpa-shastra-ratha-lakshana-texts",
    "file": "text-azhi-thaer-vaibhavam-and-shilpa-shastra-ratha-lakshana-texts.md",
    "category": "text",
    "name_en": "Azhi Thaer Vaibhavam & Shilpa Shastra Ratha Lakshana Texts",
    "name_ta": "ஆழித்தேர் வைபவம் மற்றும் சிற்ப சாஸ்திர இரத லட்சண நூல்கள்",
    "era": "Medieval Era",
    "year_start": 900,
    "year_end": 1700,
    "thinai": "marutham",
    "summary_en": "Canonical technical treatises and temple chronicle literature, including the Manasara Shilpa Shastra (Ratha Lakshana) and the Tamil chronicle Azhi Thaer Vaibhavam; detailing canonical modular proportions (Mana-Pramanam), wheel-to-body ratios, and timber ritual protocols for chariot building.",
    "summary_ta": "மானசார சிற்ப சாஸ்திரம் (இரத லட்சணம்) மற்றும் தமிழ் வரலாற்று நூலான ஆழித்தேர் வைபவம் உள்ளிட்ட கட்டடக் கலை நூல்கள்; தேரின் மூல அளவு விகிதங்கள் (மான-பிரமாணம்), சக்கர-உடல் விகிதங்கள் மற்றும் மரத் தேர்வு விதிகளை விவரிக்கும் சான்றாவணங்கள்.",
    "sources": [
      "Manasara Shilpa Shastra: Chapters 43-44 on Chariot Classification",
      "Azhi Thaer Vaibhavam: Palm-Leaf Chronicle preserved at Thiruvarur",
      "Thevaram: Sundarar's Thiruvarur Hymns celebrating the Chariot Festival"
    ],
    "content": """---
slug: text-azhi-thaer-vaibhavam-and-shilpa-shastra-ratha-lakshana-texts
category: text
name_en: Azhi Thaer Vaibhavam & Shilpa Shastra Ratha Lakshana Texts
name_ta: ஆழித்தேர் வைபவம் மற்றும் சிற்ப சாஸ்திர இரத லட்சண நூல்கள்
era: Medieval Era
thinai: marutham
tags: [azhi-thaer-vaibhavam, shilpa-shastra, ratha-lakshana, text, architecture, canon]
---

# Azhi Thaer Vaibhavam & Shilpa Shastra Ratha Lakshana Texts
(ஆழித்தேர் வைபவம் மற்றும் சிற்ப சாஸ்திர இரத லட்சண நூல்கள்)

## 1. Overview & Technical Codices
The design and fabrication of grand Tamil temple cars were strictly governed by mathematical and liturgical texts belonging to the *Shilpa Shastra* tradition. Foremost among these are the Sanskrit *Manasara* and the local Tamil chronicle *Azhi Thaer Vaibhavam* (ஆழித்தேர் வைபவம்), which bridge theoretical geometry with empirical workshop practices.

## 2. Canonical Proportional Systems (*Mana-Pramanam*)
The texts categorize chariots into five architectural types based on their floor plan and tier count: *Nabho-vimanaka*, *Prithvi-jaya*, *Padma-ratha*, *Garuda-ratha*, and *Simha-ratha*.
- **The Modular Unit (*Angula / Thalam*)**: Every chariot element—wheel diameter, track width, axle clearance, and plinth height—is calculated as a fixed harmonic multiple of the sanctum deity's core height.
- **Wheel Canonical Rule**: The diameter of the wheel must equal the height of the primary deity pedestal (*peedam*), ensuring visual balance and kinetic equilibrium.
- **The Seven Tier Structure**: Mandates seven vertical strata representing cosmological realms: *Adhistana* (Earth), *Upapitha* (Atmosphere), *Jangha* (Spiritual realm), up to the *Shikhara* and *Stupi* (Transcendence).
"""
  },
  {
    "slug": "concept-multi-tiered-mythological-wooden-frieze-iconography",
    "file": "concept-multi-tiered-mythological-wooden-frieze-iconography.md",
    "category": "concept",
    "name_en": "Multi-Tiered Mythological Wooden Frieze Iconography",
    "name_ta": "பல அடுக்கு மரச்சிற்பத் தொன்மச் சிற்பத்தொகுதி உருவவியல்",
    "era": "Early Medieval to Modern Era",
    "year_start": 800,
    "year_end": 1900,
    "thinai": "marutham",
    "summary_en": "High-relief wood sculpture program adorning the tiered plinths of Tamil temple cars; featuring mythical Yali beasts, dancing apsaras, 64 manifestations of Shiva, scenes from the Periya Puranam, and floral scrollwork (kodi-karukku) cut into seasoned teak and iluppai panels.",
    "summary_ta": "கோயில் தேர்களின் அடித்தளத் தட்டுகளில் செதுக்கப்பட்ட பல அடுக்கு மரச்சிற்பத் தொகுதி; யாளி வரிசைகள், நடன மாதர்கள், சிவனின் அறுபத்து நான்கு திருவிளையாடல்கள், பெரியபுராணக் காட்சிகள் மற்றும் கொடிக்கருக்கு அலங்காரங்கள் அடங்கிய நுண்ணிய மரச்சிற்ப உருவவியல்.",
    "sources": [
      "Census of India 1961: Volume IX - Wood Carvings of Tamil Nadu",
      "Stella Kramrisch: The Hindu Temple, Chapter on Chariot Architecture and Friezes",
      "Government Museum Chennai: Bulletins on South Indian Temple Wood Carvings"
    ],
    "content": """---
slug: concept-multi-tiered-mythological-wooden-frieze-iconography
category: concept
name_en: Multi-Tiered Mythological Wooden Frieze Iconography
name_ta: பல அடுக்கு மரச்சிற்பத் தொன்மச் சிற்பத்தொகுதி உருவவியல்
era: Early Medieval to Modern Era
thinai: marutham
tags: [wooden-friezes, yali, iconography, woodcarving, thiruvarur, sculpture]
---

# Multi-Tiered Mythological Wooden Frieze Iconography
(பல அடுக்கு மரச்சிற்பத் தொன்மச் சிற்பத்தொகுதி உருவவியல்)

## 1. Iconographic Architecture
A Tamil temple chariot is conceived not merely as a mechanical conveyance, but as a moving mountain of deities (*Ratha-Meru*). Every superficial square inch of the wooden plinth and pillar system is carved with intricate high-relief mythological friezes, transforming the structural car into an open-air theological encyclopedia.

## 2. Vertical Iconographic Hierarchy
1. **Yali Plinth (*Yali Vari*)**: The lowest frieze tier directly above the wheel axles features rows of roaring *Yalis* (composite mythical predators with leonine bodies and elephant trunks) symbolizing primordial energy and cosmic protection.
2. **Puranic Narrative Bands**: Mid-tier panels recount linear narrative sequences from regional literature:
   - The 64 Shaivite sacred sports (*Thiruvilaiyadal Puranam*).
   - Lives of the 63 Nayanmar saints from Sekkizhar's *Periya Puranam*.
   - Battle sequences from the *Ramayana* and *Mahabharata*.
3. **Bracket Figures (*Madhanikai / Kodungai*)**: Projecting diagonal brackets carved as celestial dancers (*Apsaras*), Gandharvas, and dwarf attendants (*Bhoothaganas*) that appear to bear the upper canopy weight on their shoulders.
4. **Floral & Foliate Arabesques (*Kodi-Karukku*)**: Interlaced tendrils of lotus creepers framing each narrative niche, executed with undercutting depths of up to 4 inches into dense teakwood.
"""
  },
  {
    "slug": "concept-integrated-chola-ratha-kinetics-and-sacred-temple-car-cosmology",
    "file": "concept-integrated-chola-ratha-kinetics-and-sacred-temple-car-cosmology.md",
    "category": "concept",
    "name_en": "Integrated Chola Ratha Kinetics & Sacred Temple Car Cosmology",
    "name_ta": "சோழர் ஒருங்கிணைந்த இரத இயக்கவியல் மற்றும் திருத்தேர் பிரபஞ்சவியல் கோட்பாடு",
    "era": "Early Medieval to Modern Era",
    "year_start": 700,
    "year_end": 1900,
    "thinai": "marutham",
    "summary_en": "The metaphysical and mechanical synthesis governing Dravidian temple cars; uniting sacred cosmology (the chariot as the moving cosmos and temple on wheels) with applied physics—weight distribution, rotational friction, timber stress mitigation, and harmonic manual traction.",
    "summary_ta": "திராவிடத் திருத்தேர்களின் மெய்யியல் மற்றும் இயக்கவியல் ஒருங்கிணைப்பு; நகரும் திருக்கோயிலாகவும் பிரபஞ்ச உருவகமாகவும் விளங்கும் தேரின் கட்டமைப்புப் பொறியியல், எடைப் பகிர்வு, உருளை உராய்வு கட்டுப்பாடு மற்றும் பல்லாயிரவர் ஒருமித்த இழுவிசை ஒருங்கிணைப்பு தத்துவம்.",
    "sources": [
      "Chola Temple Architectural Manuscripts in Saraswathi Mahal Library",
      "Journal of South Indian History: Ratha Festivals as Civic Integrators",
      "Karanagama: Uthsava Vidhi and Temple Car Procession Ordinances"
    ],
    "content": """---
slug: concept-integrated-chola-ratha-kinetics-and-sacred-temple-car-cosmology
category: concept
name_en: Integrated Chola Ratha Kinetics & Sacred Temple Car Cosmology
name_ta: சோழர் ஒருங்கிணைந்த இரத இயக்கவியல் மற்றும் திருத்தேர் பிரபஞ்சவியல் கோட்பாடு
era: Early Medieval to Modern Era
thinai: marutham
tags: [chola-ratha, cosmology, kinetics, applied-physics, temple-car, civic-ritual]
---

# Integrated Chola Ratha Kinetics & Sacred Temple Car Cosmology
(சோழர் ஒருங்கிணைந்த இரத இயக்கவியல் மற்றும் திருத்தேர் பிரபஞ்சவியல் கோட்பாடு)

## 1. Synthesis of Divinity and Dynamics
In Dravidian civilizational thought, the temple chariot (*Ratha*) reconciles static stone sanctums with dynamic cosmic mobility. While the stone temple represents the immovable axis mundi (*Sthavara*), the festival chariot represents the kinetic cosmos (*Jangama*).

## 2. Kinetic Stress Management
- **Center of Mass Calibration**: The heaviest elements (solid iluppai bolster beams and wheel assemblies) reside within the lowest 20% of the elevation profile, keeping the center of gravity (*Guru-Madhya*) exceptionally low to eliminate rollover hazards.
- **Micro-Torsional Flexibility**: The mortise-and-tenon timber joints are designed with fractional clearance (1-2 mm), permitting the massive wooden framework to flex elastoplastically across uneven stone road pavements without snapping structural members.
- **Harmonic Force Accumulation**: Chanted cadences (*Aielo-Aielo*) synchronize the pulling surges of thousands of participants, creating momentary peak tractive impulses that overcome static friction (*stiction*) without tearing the coir ropes.
"""
  },
  {
    "slug": "technology-modern-preservation-and-hydraulic-braking-retrofitting-of-azhi-thaer",
    "file": "technology-modern-preservation-and-hydraulic-braking-retrofitting-of-azhi-thaer.md",
    "category": "technology",
    "name_en": "Modern Preservation & Hydraulic Braking Retrofitting of Azhi Thaer",
    "name_ta": "ஆழித்தேர் நவீனப் பராமரிப்பு மற்றும் நீரியல் வேகத்தடைப் பொருத்துகைத் தொழில்நுட்பம்",
    "era": "Modern Era",
    "year_start": 1970,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Modern structural conservation and mechanical safety retrofitting of the Thiruvarur Azhi Thaer; including heavy-duty aircraft pneumatic tires and hydraulic disc brakes engineered by BHEL, epoxy resin wood stabilization, and structural steel reinforcement of the axle tree.",
    "summary_ta": "திருவாரூர் ஆழித்தேரின் நவீனப் பாதுகாப்பு மற்றும் பொறியியல் மாற்றங்கள்; பெல் (BHEL) நிறுவனத்தால் வடிவமைக்கப்பட்ட கனரக நீரியல் வேகத்தடை (ஹைட்ராலிக் பிரேக்) அமைப்பு, இரும்பு உள்ளக அச்சுப் பலப்படுத்தல் மற்றும் பூஞ்சை-பூச்சித் தடுப்பு மரப் பதனிடல் நுட்பங்கள்.",
    "sources": [
      "Bharat Heavy Electricals Limited (BHEL) Engineering Reports on Temple Car Braking Systems",
      "Tamil Nadu Hindu Religious and Charitable Endowments (HR&CE) Conservation Reports",
      "National Research Laboratory for Conservation of Cultural Property (NRLC) Technical Bulletins"
    ],
    "content": """---
slug: technology-modern-preservation-and-hydraulic-braking-retrofitting-of-azhi-thaer
category: technology
name_en: Modern Preservation & Hydraulic Braking Retrofitting of Azhi Thaer
name_ta: ஆழித்தேர் நவீனப் பராமரிப்பு மற்றும் நீரியல் வேகத்தடைப் பொருத்துகைத் தொழில்நுட்பம்
era: Modern Era
thinai: marutham
tags: [azhi-thaer-modern, bhel, hydraulic-brakes, conservation, safety, retrofitting]
---

# Modern Preservation & Hydraulic Braking Retrofitting of Azhi Thaer
(ஆழித்தேர் நவீனப் பராமரிப்பு மற்றும் நீரியல் வேகத்தடைப் பொருத்துகைத் தொழில்நுட்பம்)

## 1. Engineering Challenge of the Modern Era
Following an unfortunate incident in 1927 where the giant car was damaged, and subsequent road metalling that increased roll speed, safety became paramount. In the late 20th century, the Tamil Nadu Government partnered with Bharat Heavy Electricals Limited (BHEL, Tiruchirappalli) to engineer a high-reliability mechanical braking and steering apparatus while preserving ancient wooden superstructures.

## 2. Technological Innovations
1. **BHEL Hydraulic Disc Braking System**:
   - Heavy-duty caliper disc brakes operated by hydraulic accumulators installed on the rear axle carriage.
   - Operated by an onboard safety pilot using hand levers to halt the 360-ton vehicle within 2-3 feet upon emergency signal.
2. **Steel Reinforcement of Axle Assemblies**:
   - High-tensile forged alloy steel axle cores inserted inside the traditional hollowed wooden axle timbers, providing fatigue resistance without altering exterior historic appearances.
3. **Chemical Wood Consolidation**:
   - Micro-crystalline paraffin waxes, neem extract bio-pesticides, and ethyl silicate consolidants sprayed annually onto the intricate puranic friezes to prevent dry rot and insect infestation.
"""
  }
]

NODES = [
  {
    "slug": "tradition-marutham-temple-chariot-and-ratha-carpentry",
    "node_type": "tradition",
    "name_en": "Marutham Temple Chariot (Thaer) Woodcarving & Ratha Carpentry Tradition",
    "name_ta": "மருதம் பெருங்கோயில் மரத் தேர் சிற்பக்கலை மற்றும் தச்சு மரபு",
    "era": "Early Medieval to Modern Era",
    "year_start": 700,
    "year_end": 1900,
    "thinai": "marutham",
    "summary_en": "Millennial riverine agricultural civilizational tradition of designing, carving, assembling, and maneuvering massive processional wooden chariots; combining structural timber engineering, sacred iconography, massive coir cables, and civic community pull festivals across the Cauvery Delta.",
    "summary_ta": "காவிரி டெல்டாவின் மருத நிலப் பண்பாட்டுப் பெருமிதமான பெருங்கோயில் மரத் தேர் கலை; பிரம்மாண்ட மர மூட்டுவேலை, சிற்ப வேலைப்பாடுகள், தென்னை நார்க் பெருவடங்கள் மற்றும் ஆயிரக்கணக்கான மக்களின் ஒன்றிணைந்த திருவிழா இயக்கம் அடங்கிய பெருமரபு.",
    "metadata": {
      "civilization": "Ancient Tamil",
      "corpus": "temple_chariot_woodcraft",
      "haven": "place-thiruvarur-ancient-chola-azhi-thaer-woodcraft-haven"
    }
  }
]

EDGES = [
  {
    "source_slug": "technology-monolithic-temple-chariot-joinery-and-structural-engineering",
    "target_slug": "tradition-marutham-temple-chariot-and-ratha-carpentry",
    "relation_type": "PART_OF",
    "properties": {"role": "Core architectural joinery framework"}
  },
  {
    "source_slug": "artifact-segmented-solid-timber-chariot-disc-wheels-and-iron-linchpins",
    "target_slug": "technology-monolithic-temple-chariot-joinery-and-structural-engineering",
    "relation_type": "SUPPORTS",
    "properties": {"function": "Dynamic load-bearing wheel and axle mechanism"}
  },
  {
    "source_slug": "concept-chariot-mechanical-turning-leverage-and-thirugu-kal-braking",
    "target_slug": "technology-monolithic-temple-chariot-joinery-and-structural-engineering",
    "relation_type": "OPERATES",
    "properties": {"function": "Cornering steering and friction arrest mechanics"}
  },
  {
    "source_slug": "artifact-braided-coconut-coir-monumental-towing-ropes",
    "target_slug": "technology-monolithic-temple-chariot-joinery-and-structural-engineering",
    "relation_type": "TOWS",
    "properties": {"function": "Tensile traction linkage for thousands of pullers"}
  },
  {
    "source_slug": "institution-ancient-thiruvarur-chola-ratha-shilpi-guild",
    "target_slug": "place-thiruvarur-ancient-chola-azhi-thaer-woodcraft-haven",
    "relation_type": "LOCATED_AT",
    "properties": {"function": "Carpentry guild center and master artisan sheds"}
  },
  {
    "source_slug": "place-thiruvarur-ancient-chola-azhi-thaer-woodcraft-haven",
    "target_slug": "tradition-marutham-temple-chariot-and-ratha-carpentry",
    "relation_type": "HAVEN_FOR",
    "properties": {"function": "Epicenter of Tamil temple car architecture"}
  },
  {
    "source_slug": "text-azhi-thaer-vaibhavam-and-shilpa-shastra-ratha-lakshana-texts",
    "target_slug": "institution-ancient-thiruvarur-chola-ratha-shilpi-guild",
    "relation_type": "GUIDES",
    "properties": {"function": "Canonical mathematical and architectural treatises"}
  },
  {
    "source_slug": "concept-multi-tiered-mythological-wooden-frieze-iconography",
    "target_slug": "tradition-marutham-temple-chariot-and-ratha-carpentry",
    "relation_type": "ENCOMPASSES",
    "properties": {"function": "Relief wood sculptures and theological iconographic panels"}
  },
  {
    "source_slug": "technology-monolithic-temple-chariot-joinery-and-structural-engineering",
    "target_slug": "place-thiruvarur-ancient-chola-azhi-thaer-woodcraft-haven",
    "relation_type": "CENTERED_AT",
    "properties": {"monument": "Thiruvarur Azhi Thaer"}
  },
  {
    "source_slug": "concept-multi-tiered-mythological-wooden-frieze-iconography",
    "target_slug": "place-thiruvarur-ancient-chola-azhi-thaer-woodcraft-haven",
    "relation_type": "PRACTICED_AT",
    "properties": {"site": "Thiruvarur car street artisan quarters"}
  },
  {
    "source_slug": "concept-integrated-chola-ratha-kinetics-and-sacred-temple-car-cosmology",
    "target_slug": "tradition-marutham-temple-chariot-and-ratha-carpentry",
    "relation_type": "THEORIZES",
    "properties": {"philosophy": "Cosmic movement and structural flexibility"}
  },
  {
    "source_slug": "technology-modern-preservation-and-hydraulic-braking-retrofitting-of-azhi-thaer",
    "target_slug": "place-thiruvarur-ancient-chola-azhi-thaer-woodcraft-haven",
    "relation_type": "PRESERVES",
    "properties": {"initiative": "BHEL hydraulic disc brake safety retrofit"}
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
            n["summary_ta"], ["Moolam Chronicles Marutham Temple Chariot Tradition"], "tradition",
            json.dumps(n.get("metadata", {}))
        ))
        print(f"Upserted tradition node: {n['slug']}")

    for d in DOSSIERS:
        props = {
            "source_file": f"{CATEGORY_DIRS[d['category']]}/{d['file']}",
            "civilization": "Ancient Tamil",
            "batch": "batch_65",
            "corpus": "temple_chariot_woodcraft"
        }
        if d["category"] == "place":
            props["coordinates"] = [10.7761, 79.6344]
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
            """, (src_slug, rel_type, tgt_slug, "material_culture", "Early Medieval to Modern Era", json.dumps(e.get("properties", {})), "Moolam Chronicles"))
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
    print("=== Harvester Complete for temple_chariot_woodcraft! ===")

if __name__ == "__main__":
    main()
