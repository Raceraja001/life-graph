#!/usr/bin/env python3
"""
Harvester: Batch 56 Corpus 3 - Monolithic Temple Chariot Woodcraft & Dynamic Steering Mechanics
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

# The knowledge tree uses real English plurals ("technologies", not "technologys").
CATEGORY_DIRS = {
    "technology": "technologies",
    "archaeology": "archaeology",
    "history": "history",
    "science": "science",
}


def category_dir(category: str) -> str:
    return CATEGORY_DIRS.get(category, category + "s")


DOSSIERS = [
    {
        "slug": "technology-monolithic-temple-chariot-joinery-and-structural-engineering",
        "file": "technology-monolithic-temple-chariot-joinery-and-structural-engineering.md",
        "category": "technology",
        "name_en": "Monolithic Temple Chariot Joinery & Structural Engineering Technology",
        "name_ta": "பிரம்மாண்டக் கோயில் தேர் மர இணைப்பியல் மற்றும் கட்டுமானப் பொறியியல் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Structural engineering of the colossal multi-tiered Tamil temple car (Azhi-Thaer) weighing up to 450 tons: selecting dense rot-resistant timbers by function (Madhuca longifolia / Iluppai for load-bearing axles, Shorea robusta / Vengai for the chassis beams, Teak for the carved superstructure), and assembling the whole frame without a single nail through stacked mortise-and-tenon, lap-keyed, scarf and hardwood-dowel joinery that lets the timber breathe, flex and be dismantled and re-pegged.",
        "summary_ta": "450 டன் வரை எடையுள்ள பல அடுக்கு ஆழித் தேரின் கட்டுமானப் பொறியியல்; சுமை தாங்கும் அச்சுகளுக்கு இலுப்பை மரம், அடிச்சட்ட உத்தரங்களுக்கு வேங்கை மரம், சிற்ப மேல்தளங்களுக்குத் தேக்கு மரம் எனப் பயன்பாட்டுக்கு ஏற்ப அடர்த்தியான, உளுக்காத மரங்களைத் தேர்ந்தெடுத்து, ஆணியே இல்லாமல் பொருத்து-துளை (மோர்டிஸ்-டெனன்), பூட்டுச் சாவி மூட்டு, மர முளைகள் கொண்டு முழுத் தேரையும் இணைக்கும் தச்சுக் கலை.",
        "sources": [
            "Mayamata, Ratha-Lakshana chapters",
            "Thiruvarur Thyagarajaswamy Temple Chariot Renovation Records (HR&CE)",
            "Indian Wood Science and Technology studies on Madhuca longifolia and Shorea robusta"
        ],
        "content": """# Monolithic Temple Chariot Joinery & Structural Engineering Technology

The Tamil temple car (**தேர் / Thaer**, Sanskrit *Ratha*) is the largest wooden machine built in the pre-industrial world. The greatest of them, the **Azhi-Thaer** of Thiruvarur, weighs up to **450 tons** when fully dressed and rises close to 96 feet. It is assembled entirely **without nails**: every load path runs through interlocking timber joints.

### 1. Timber Selection by Structural Role
- **Iluppai (இலுப்பை, Madhuca longifolia)** - extremely dense, oily, rot- and termite-resistant; reserved for the **load-bearing axles** (*acchu*) and wheel segments that carry crushing compressive and shear loads.
- **Vengai (வேங்கை, Pterocarpus marsupium) and Sal (Shorea robusta)** - long straight heavy baulks for the **chassis beams** and longitudinal sills of the base platform.
- **Teak (தேக்கு, Tectona grandis)** - dimensionally stable, easily carved; used for the **carved superstructure**, friezes, pillars and canopy frames.
- Logs are felled in the waning moon, water-seasoned in temple tanks and air-dried for years to prevent checking.

### 2. Nail-Free Joinery
- **Mortise-and-tenon** (*pon-pothu*) joints stack the base tiers, with through-tenons wedged from outside.
- **Lap-keyed joints** - half-lapped beams locked by tapered hardwood keys (*aappu*) that are driven tighter as the timber shrinks.
- **Scarf joints** extend chassis sills beyond the length of a single log.
- **Hardwood dowels** (*mara-aani*) pin the carved panels so that each tier can be dismantled, repaired and re-pegged.
- Iron is used only for straps, tire bands and linchpins, never as nails, because nails corrode, split the grain and freeze joints that must flex.

### 3. Structural Behaviour
- The base (*peedam*) is a deep timber grillage that spreads the vertical load to the axles.
- The upper tiers are a lighter framework of bamboo and cloth (*thaer-seelai*) built fresh for each festival, lowering the centre of gravity.
- Joint slip under dynamic loading damps vibration and absorbs shocks from uneven street surfaces.
"""
    },
    {
        "slug": "technology-chariot-turning-lever-mechanics-and-thirugu-kal-braking",
        "file": "technology-chariot-turning-lever-mechanics-and-thirugu-kal-braking.md",
        "category": "technology",
        "name_en": "Chariot Turning Lever Mechanics & Thirugu-Kal Braking Technology",
        "name_ta": "தேர் திருப்பும் நெம்புகோல் இயக்கவியல் மற்றும் திருகுகல் நிறுத்தத் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The field steering craft by which a colossal temple chariot with rigid, non-swivelling solid wooden disc wheels is made to negotiate 90-degree street corners of the four car streets: a crew of master wranglers (Thaer-Sutruvor) jams heavy tapered timber wedge levers (Thirugu-Kal) beneath the wheels of one side to lock them, while thousands of pullers on the Vadam ropes exert tangential force so that the monolithic assembly skids and pivots around the arrested wheels, with drum and conch signals coordinating every lurch.",
        "summary_ta": "திருப்ப இயலாத உறுதியான முழு மரச் சக்கரங்களைக் கொண்ட பெருந்தேரை வீதிகளின் 90 பாகை மூலைகளில் திருப்பும் கள நுட்பம்; தேர் சுற்றுவோர் எனும் வல்லுநர் குழுவினர் ஒரு பக்கச் சக்கரங்களின் அடியில் கனமான கூம்பு வடிவ மர ஆப்பு நெம்புகோல்களான திருகுகல்லைத் திணித்து அச்சக்கரங்களை நிறுத்த, ஆயிரக்கணக்கானோர் வடத்தைப் பக்கவாட்டில் இழுத்துத் தேரை அச்சுழல் மையத்தில் சுழற்றுவர்; முரசு, சங்கொலி சைகைகள் ஒருங்கிணைக்கும்.",
        "sources": [
            "Thiruvarur Azhi-Thaer Festival Field Ethnography",
            "Tamil Nadu HR&CE Temple Car Procession Manuals",
            "Tevaram hymns on the Arur ther festival"
        ],
        "content": """# Chariot Turning Lever Mechanics & Thirugu-Kal Braking Technology

A Tamil temple car has **no steering axle**. Its solid wooden disc wheels are fixed on rigid axles, so the car can only roll straight. Yet every year it must turn four right-angle corners of the *ratha veethi* (car streets) around the temple. This is achieved by a hereditary craft of wedging and hauling.

### 1. The Thaer-Sutruvor (தேர் சுற்றுவோர்) Wrangler Crew
- A specialist crew, often from hereditary carpenter and temple-servant families, walks beside the wheels. Their leader reads the street, the camber and the crowd.
- They carry the **Thirugu-Kal** (திருகுகல்): heavy, tapered timber wedge-levers of Iluppai or Karungali, sometimes iron-shod, 1.5 to 2 metres long.

### 2. The Turning Manoeuvre
1. As the car approaches the corner, the crew **jams Thirugu-Kal wedges under the inner wheels**, forcing the wedge into the contact patch so the wheel rides up and locks.
2. The pullers on the **outer ropes** are signalled with drums, conches and a raised flag to haul **tangentially**, at right angles to the car's axis.
3. The locked inner wheels become a **pivot**; the outer wheels skid and roll around them. The car rotates a few degrees per heave.
4. The wedges are knocked out, re-set further along, and the cycle repeats, sometimes for hours, until the car faces the new street.

### 3. Braking and Stopping
- The same wedges, driven under the front of all wheels, act as **brake chocks** on slopes and at halts.
- Long crowbars (*muttu-kol*) behind the wheels give small forward nudges when the car is stuck.
- Mistimed wedging can crush feet or derail the car, so the commands of the head wrangler are absolute.
"""
    },
    {
        "slug": "artifact-segmented-solid-timber-chariot-disc-wheels-and-iron-linchpins",
        "file": "artifact-segmented-solid-timber-chariot-disc-wheels-and-iron-linchpins.md",
        "category": "artifact",
        "name_en": "Segmented Solid Timber Chariot Disc Wheels & Forged Iron Linchpins",
        "name_ta": "துண்டு மரக் கூட்டுப் பெருந்தேர் சக்கரங்கள் மற்றும் இரும்பு அச்சாணிகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The colossal solid disc wheels (Urul) of Tamil temple cars, reaching 2.5 metres in diameter and nearly 1 metre in tread width, built not from a single log but from dovetailed, interlocking semicircular and wedge-shaped Iluppai timber segments, clamped by heavy shrink-fitted wrought-iron tire bands, bored at the hub for greased wooden axles and locked in place by massive forged iron linchpins (Acchaani) driven through the axle ends.",
        "summary_ta": "2.5 மீட்டர் விட்டமும் ஏறத்தாழ 1 மீட்டர் அகலமும் கொண்ட கோயில் தேரின் பெரும் உருள் சக்கரங்கள்; ஒரே மரத்தில் அல்லாமல், புறா வால் மூட்டுகளால் பின்னிப் பொருத்திய அரைவட்ட இலுப்பை மரத் துண்டுகளால் ஆக்கப்பட்டு, சூடேற்றிப் பொருத்திய கனமான தேனிரும்பு வளையப் பட்டைகளால் இறுக்கப்பட்டு, எண்ணெய் பூசிய அச்சில் கனமான இரும்பு அச்சாணிகளால் பூட்டப்படுபவை.",
        "sources": [
            "Purananuru 87 (wheelwright simile)",
            "Thiruvarur Azhi-Thaer Restoration Survey Reports",
            "Ethnographic studies of Tamil Viswakarma wheelwrights"
        ],
        "content": """# Segmented Solid Timber Chariot Disc Wheels & Forged Iron Linchpins

Spoked wheels, praised in Sangam war-chariot poetry, cannot carry the hundreds of tons of a temple car. Temple cars therefore roll on **solid disc wheels** called **உருள் / Urul**.

### 1. Dimensions
- Diameters up to **2.5 metres** and tread widths approaching **1 metre** on the Thiruvarur Azhi-Thaer; four to six wheels per car.
- A single wheel can weigh several tons.

### 2. Segmented Construction
- No tree yields a sound 2.5 m disc, so each wheel is a **mosaic of Iluppai (Madhuca longifolia) segments**: semicircular slabs and wedge-shaped sectors laid in two or three cross-grained layers.
- Segments interlock by **dovetail (puraa-vaal) joints** and through-keys so that the grain of adjacent layers runs at an angle, resisting splitting.
- A thick hardwood hub block is mortised into the centre and bored for the axle.

### 3. Wrought-Iron Tire Bands
- Heavy **wrought-iron tire bands** (*patti*) are forged slightly undersize, heated red in a ring fire, dropped over the rim and quenched; contraction clamps the segments into a single disc.
- Additional iron straps and bolts on the faces bind the layers.

### 4. Axles and Acchaani Linchpins
- Wheels turn on **greased Iluppai axles**, lubricated with castor oil (*vilakkennai*) and tallow.
- The wheel is retained by a massive **forged iron linchpin (அச்சாணி / Acchaani)** driven through a slot in the axle end. Tamil proverb: a chariot without its acchaani, however great, cannot move.
"""
    },
    {
        "slug": "artifact-braided-coconut-coir-monumental-towing-ropes",
        "file": "artifact-braided-coconut-coir-monumental-towing-ropes.md",
        "category": "artifact",
        "name_en": "Braided Coconut Coir Monumental Towing Ropes (Vadam)",
        "name_ta": "பின்னப்பட்ட பிரம்மாண்டத் தென்னை நார் வடக் கயிறுகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The Vadam, massive temple-car towing cables up to 300 metres long and 30 to 40 centimetres in circumference, braided from many strands of retted coconut coir so that they combine high tensile yield strength with dynamic elastic recoil that absorbs the shock of lurching starts, and are gripped simultaneously along their length by over five thousand devotees during the festive car procession.",
        "summary_ta": "300 மீட்டர் நீளமும் 30 முதல் 40 செ.மீ சுற்றளவும் கொண்ட, ஊறவைத்த தென்னை நாரின் பல இழைகளால் பின்னப்பட்ட தேர் வடக் கயிறுகள்; உயர் இழுவிசை வலிமையும், திடீர் இழுப்பின் அதிர்வைத் தாங்கும் மீள்தன்மையும் கொண்டவை; தேரோட்டத்தில் ஐயாயிரத்துக்கும் மேற்பட்ட பக்தர்கள் ஒரே நேரத்தில் பற்றி இழுப்பவை.",
        "sources": [
            "Coir Board of India Technical Bulletins",
            "Thiruvarur Azhi-Thaer Festival Records",
            "Tevaram hymns on the Arur ther"
        ],
        "content": """# Braided Coconut Coir Monumental Towing Ropes (Vadam)

The **வடம் / Vadam** is the rope by which the people move the god: a multi-strand braided coconut coir towing cable up to 300 metres long and 30 to 40 centimetres in circumference, whose tensile yield strength and dynamic elastic recoil let over five thousand devotees grip and heave it at once. Each new Vadam is consecrated before the festival and its fibres are kept as relics. For the great cars of Thiruvarur, Srivilliputhur and Madurai, four to six vadams are laid out before the festival.

### 1. Scale
- Lengths up to **300 metres** each.
- Circumference of **30 to 40 centimetres** (roughly the thickness of a man's thigh).
- Weights of several tons per rope; they are carried and laid out by teams of dozens.

### 2. Fibre and Construction
- Brown coir from husks of mature coconuts, **retted** in backwaters for months, beaten and spun into yarns.
- Yarns are twisted into strands, strands laid into hawsers, and several hawsers **braided or cable-laid** into the final vadam. Opposing twists at each level keep the rope from unlaying under load.
- Coir's lignin-rich fibres resist rot, sunlight and wet streets.

### 3. Mechanical Properties
- High **tensile yield strength** distributed across thousands of fibres; no single break is catastrophic.
- Large **elastic elongation and recoil**: when five thousand people heave at once, the rope stretches, stores energy and releases it smoothly into the car, cushioning jerks that would otherwise split the timber.
- The thickness gives a good **hand-grip** for more than five thousand devotees pulling side by side.

### 4. Ritual Life
- New vadams are consecrated before the festival; touching or pulling the rope is itself an act of merit, and fibres from it are kept as relics.
"""
    },
    {
        "slug": "concept-chariot-mechanical-turning-leverage-and-thirugu-kal-braking",
        "file": "concept-chariot-mechanical-turning-leverage-and-thirugu-kal-braking.md",
        "category": "concept",
        "name_en": "Chariot Mechanical Turning Leverage & Thirugu-Kal Braking Physics",
        "name_ta": "தேர் திருப்பும் நெம்புகோல் விசை மற்றும் திருகுகல் நிறுத்து இயற்பியல்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The Newtonian physics of turning and braking a rigid multi-axle wooden wheelbase: computing the yaw torque that tangential rope tension must generate about a locked-wheel pivot, the static and dynamic friction coefficients of timber wheels skidding on earth and stone, the ground bearing pressure under each wheel contact patch, the mechanical advantage of the wedge lever, and the centre-of-gravity height and stability margin that prevent the chariot tipping over during high-load cornering.",
        "summary_ta": "பல அச்சுகள் கொண்ட உறுதியான மரச் சக்கர அடித்தளத்தைத் திருப்பவும் நிறுத்தவும் உதவும் நியூட்டன் இயற்பியல்; நிறுத்திய சக்கர மையத்தைச் சுற்றி வடக் கயிற்றின் இழுவிசை உருவாக்கும் திருப்புத் திறன் (டார்க்), மரச் சக்கரம் மண்ணிலும் கல்லிலும் சறுக்கும் நிலை மற்றும் இயக்க உராய்வுக் குணகம், சக்கரத்தின் கீழ் நில அழுத்தம், ஆப்பு நெம்பின் இயந்திரப் பயன், தேர் கவிழாமல் காக்கும் ஈர்ப்பு மைய உயரம் ஆகியவற்றின் கணக்கீடு.",
        "sources": [
            "Classical mechanics of rigid-body yaw and Coulomb friction",
            "IIT Madras structural assessments of Tamil temple cars",
            "Thiruvarur Azhi-Thaer hydraulic brake retrofit studies"
        ],
        "content": """# Chariot Mechanical Turning Leverage & Thirugu-Kal Braking Physics

This concept explains, in the language of mechanics, why the traditional wedge-and-haul method works.

### 1. Yaw Torque About a Locked Pivot
- When the inner wheels are locked, the car rotates about their contact patch. Rope tension T applied at a lever arm r from the pivot gives a yaw torque **tau = T x r**.
- Rotation begins only when tau exceeds the resisting torque of the outer wheels' sliding friction, **mu_k x N x d**, where N is the normal load on the outer wheels and d their distance from the pivot.

### 2. Friction Coefficients
- Static friction of iron-banded timber on packed earth is roughly 0.4 to 0.6, on wet stone or tar lower. Once skidding starts, the **dynamic (kinetic) friction coefficient** drops, which is why the car lurches suddenly after a long strain.
- The crew deliberately wets or sands the street to tune friction.

### 3. Ground Bearing Pressure
- A 400-ton car on four wheels loads each contact patch with about 100 tons. With a patch of perhaps 0.1 m2, **ground bearing pressure** exceeds 9 MPa, enough to crush asphalt and sink into soft earth; hence steel plates and granite slabs are laid at corners.

### 4. Wedge Mechanical Advantage
- A Thirugu-Kal wedge with a taper of 1:6 multiplies the crew's driving force roughly sixfold, converting horizontal blows into vertical lift and locking force at the wheel.

### 5. Centre of Gravity and Tipping
- Tipping occurs when the resultant of weight and lateral (centripetal and rope) forces passes outside the wheel track. Keeping the heavy timber base low and the upper tiers light bamboo-and-cloth keeps the **centre of gravity** low, widening the stability margin during cornering.
"""
    },
    {
        "slug": "concept-multi-tiered-mythological-wooden-frieze-iconography",
        "file": "concept-multi-tiered-mythological-wooden-frieze-iconography.md",
        "category": "concept",
        "name_en": "Multi-Tiered Mythological Wooden Frieze Iconography",
        "name_ta": "பல அடுக்கு புராண மரச் சிற்ப வேலைப்பாடு மற்றும் படிமவியல்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The vast iconographic programme carved into the wooden base tiers of a temple chariot, the Upapitham and Adhisthanam mouldings and their panels, depicting hundreds of cosmic figures (rearing Yali, the Ashta-Dikpala guardians of the eight directions, Sangam warrior heroics, scenes from the Ramayana, Mahabharata and Shiva Puranas, dancers and musicians) laid out according to classical Silpa Sastra proportional canons, so that the chariot functions as a mobile public open-air museum carried through the streets.",
        "summary_ta": "கோயில் தேரின் உபபீடம், அதிஷ்டானம் எனும் மர அடிப்பீட அடுக்குகளில் செதுக்கப்பட்ட நூற்றுக்கணக்கான பிரபஞ்ச உருவங்கள் - யாளி, எட்டுத் திசைக் காவலர்களான அஷ்டதிக்பாலகர், சங்க வீரச் செயல்கள், இராமாயண, மகாபாரத, சிவ புராணக் காட்சிகள் - சிற்ப சாஸ்திர அளவு நெறிகளின்படி அமைக்கப்பட்டு, வீதிகளில் வலம் வரும் நடமாடும் திறந்தவெளி அருங்காட்சியகமாகத் தேரை ஆக்கும் படிமவியல்.",
        "sources": [
            "Manasara Silpa Sastra, Pratima-Lakshana chapters",
            "Mayamata, Adhisthana chapters",
            "Survey of temple car wood carvings, Tamil Nadu Archaeology Department"
        ],
        "content": """# Multi-Tiered Mythological Wooden Frieze Iconography

Below the canopy of cloth and bamboo, the permanent timber body of a Tamil temple car is a carved book.

### 1. The Tiers
- **Upapitham** (உபபீடம்) - the sub-base directly above the axles, with bands of elephants, horses and processional scenes.
- **Adhisthanam** (அதிஷ்டானம்) - the moulded plinth with lotus, kumuda and kapota mouldings carrying small narrative panels.
- Above these, the **pada** and pillar tiers frame the deity's seat (*peedam*).

### 2. The Figures
- **Yali** (யாளி) - rearing lion-elephant composite beasts at the corners, symbolic guardians and load bearers.
- **Ashta-Dikpalas** - Indra, Agni, Yama, Nirriti, Varuna, Vayu, Kubera and Isana, set at the eight directions.
- **Puranic epics** - Shiva's sixty-four sacred sports (*Thiruvilaiyadal*), Ramayana and Mahabharata episodes, Kama and Rati.
- **Sangam heroics** - warriors, hunters, kings such as Manuneethi Cholan, and erotic mithuna couples.
- Hundreds of panels on a single great car.

### 3. Silpa Sastra Canon
- Figure heights follow the **tala** proportional system (dasa-tala for gods, nava-tala for humans).
- The directional placement of each deity follows Agamic cosmology, making the car a moving model of the universe.

### 4. Mobile Open-Air Museum
- Carried through the streets once a year, the friezes teach myth and ethics to every viewer regardless of literacy or caste, a **public open-air museum** in motion.
"""
    },
    {
        "slug": "concept-communal-corvee-cohesion-and-civic-devotional-mass-towing-dynamics",
        "file": "concept-communal-corvee-cohesion-and-civic-devotional-mass-towing-dynamics.md",
        "category": "concept",
        "name_en": "Communal Corvee Cohesion & Civic Devotional Mass-Towing Dynamics",
        "name_ta": "சமூகக் கூட்டு உழைப்பு மற்றும் மக்கள் திரள் தேரிழுக்கும் இயங்கியல்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The anthropological and social dynamics of the Tamil car festival (Thaer-Thiruvizha), in which hierarchies of caste, class and village dissolve as every community shares the pulling, functioning as a monumental civic ritual of collective solidarity, voluntary corvee labour, shared spiritual agency and public accountability between temple, king and people, together with the historical conflicts over who may touch the rope.",
        "summary_ta": "தேர்த் திருவிழாவின் மானுடவியல் மற்றும் சமூக இயங்கியல்; சாதி, வர்க்கம், ஊர் என்ற வேறுபாடுகள் கரைந்து அனைத்துச் சமூகத்தினரும் சேர்ந்து இழுக்கும் கூட்டுழைப்பு; கோயில், அரசன், மக்கள் இடையே பொறுப்பையும் ஒற்றுமையையும் பகிரப்பட்ட ஆன்மீகப் பங்கேற்பையும் உருவாக்கும் பெரும் குடிமைச் சடங்கு; வடம் தொடும் உரிமை குறித்த வரலாற்றுப் போராட்டங்களும் இதில் அடங்கும்.",
        "sources": [
            "Chola inscriptions on temple festival labour obligations",
            "Anthropological studies of Tamil car festivals (Thaer-Thiruvizha)",
            "Tevaram hymns on the Arur festival crowds"
        ],
        "content": """# Communal Corvee Cohesion & Civic Devotional Mass-Towing Dynamics

A temple car cannot move without the people. This fact shapes the social meaning of the **Thaer-Thiruvizha** (தேர்த் திருவிழா).

### 1. Collective Labour
- Medieval inscriptions record villages assigned to supply pullers, ropes, oil and food for the festival, a form of **devotional corvee** (*vetti*, *amanji*).
- In practice thousands came voluntarily; to pull the car is to earn merit (*punniyam*).

### 2. Dissolving Hierarchies
- Along the rope, landlords, farm labourers, artisans, merchants, women and men grip the same coir, shoulder to shoulder; ordinary rules of distance and pollution are suspended in the crush.
- The god leaves the sanctum and comes to the street, to people who could not always enter the temple.
- This **communitas** creates a powerful sense of shared civic identity for the town.

### 3. Contested Access
- Historically some castes were barred from the rope or confined to particular segments, and in the 20th century car festivals became sites of civil-rights struggles for equal participation, sometimes halting the car for years.

### 4. Shared Spiritual Agency
- Because no single person can move the god, success depends on the coordination of all; a stuck car is read as a sign of communal discord, and its successful return as the renewal of social harmony.
"""
    },
    {
        "slug": "institution-ancient-thiruvarur-chola-ratha-shilpi-guild",
        "file": "institution-ancient-thiruvarur-chola-ratha-shilpi-guild.md",
        "category": "institution",
        "name_en": "Ancient Thiruvarur Chola Ratha Shilpi & Woodwright Guild",
        "name_ta": "பண்டைய திருவாரூர் சோழர் இரத சிற்பிகள் மற்றும் மரத் தச்சர் கூட்டமைப்பு",
        "era": "Medieval Era to Modern Era",
        "year_start": 800,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The hereditary guilds of Viswakarma chariot master-engineers (Ratha-Kara and Shilpis) headquartered in Thiruvarur, granted royal charters and tax-free endowment lands (Shilpa-Kani) by the Imperial Cholas in return for the perpetual duty to design, carve, maintain, assemble and navigate the monumental temple cars, passing down measurement manuals, templates and wrangling skills from master to apprentice.",
        "summary_ta": "திருவாரூரைத் தலைமையிடமாகக் கொண்ட விஸ்வகர்மா இரதகாரர் மற்றும் சிற்பிகளின் பரம்பரைக் கூட்டமைப்பு; பெருந்தேர்களை வடிவமைத்து, செதுக்கி, பராமரித்து, ஓட்டும் நிரந்தரப் பணிக்காகப் பேரரசுச் சோழர்களிடமிருந்து அரச பட்டயங்களும் வரியில்லாச் சிற்பக் காணி நிலங்களும் பெற்றவர்கள்; அளவு நூல்கள், வார்ப்புருக்கள், தேர் சுற்றும் திறன்கள் குருவிடமிருந்து சீடருக்குக் கைமாறின.",
        "sources": [
            "Chola copper-plate and temple inscriptions on Shilpa-Kani endowments",
            "South Indian Inscriptions, Thiruvarur volumes",
            "Ethnographies of the Viswakarma (Kammalar) communities"
        ],
        "content": """# Ancient Thiruvarur Chola Ratha Shilpi & Woodwright Guild

The great cars of the Chola country were the work of hereditary professionals: the **Viswakarma** (*Kammalar*) carpenters and sculptors known as **Ratha-Kara** (chariot makers) and **Shilpis**.

### 1. Organisation
- Families of master carpenters (*thachar*) and sculptors were organised as a guild centred on **Thiruvarur**, the chief seat of the Chola-era Thyagaraja cult and its colossal car.
- A head master-engineer (*sthapati*) held the measurement manuals and templates; apprentices trained for years in timber selection, joinery and carving.

### 2. Royal Charters and Shilpa-Kani
- The **Imperial Cholas** (9th to 13th centuries) granted the guild **royal charters** and **tax-free lands** known as **Shilpa-Kani** (சிற்பக் காணி), whose produce supported the craftsmen in return for perpetual service to the temple.
- Inscriptions specify duties: annual repair of the car, re-carving damaged panels, supplying axles and wheels, and leading the car on its route.

### 3. Duties at the Festival
- The guild assembled the bamboo and cloth upper tiers each year, inspected joints and linchpins, and supplied the **Thaer-Sutruvor** wranglers who handled the Thirugu-Kal wedges.

### 4. Continuity
- Descendants of these families continue to build and restore temple cars across Tamil Nadu, and were central to the restoration of the Thiruvarur Azhi-Thaer.
"""
    },
    {
        "slug": "place-thiruvarur-ancient-chola-azhi-thaer-woodcraft-haven",
        "file": "place-thiruvarur-ancient-chola-azhi-thaer-woodcraft-haven.md",
        "category": "place",
        "name_en": "Thiruvarur: Ancient Chola Azhi-Thaer Monolithic Temple Chariot Haven",
        "name_ta": "திருவாரூர் - பண்டைய சோழர் ஆழித் தேர் மரச்சிற்பக் கலைத் தளம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Thiruvarur (lat 10.7760, lng 79.6350) in the Kaveri delta, home of the world's largest functioning temple car, the 96-foot high Azhi-Thaer of the Thyagarajaswamy temple, and the town that celebrates the legendary Chola king Manuneethi Cholan who executed his own son to give justice to a grieving cow that rang his bell of justice; it houses South India's greatest woodcarving ateliers for chariot building.",
        "summary_ta": "காவிரிப் படுகையில் அமைந்த திருவாரூர்; உலகின் மிகப் பெரிய இயங்கும் கோயில் தேரான 96 அடி உயர தியாகராஜர் ஆழித் தேரின் இருப்பிடம்; ஆராய்ச்சி மணியை அடித்த பசுவுக்கு நீதி வழங்கத் தன் மகனையே தண்டித்த மனுநீதிச் சோழனைப் போற்றும் ஊர்; தென்னிந்தியாவின் தலைசிறந்த தேர் மரச்சிற்பப் பட்டறைகள் அமைந்த தலம்.",
        "sources": [
            "Periya Puranam, Thiruvarur and Manuneethi Cholan accounts",
            "Tevaram hymns of Appar, Sambandar and Sundarar on Arur",
            "Thiruvarur Thyagarajaswamy Temple Records"
        ],
        "content": """# Thiruvarur: Ancient Chola Azhi-Thaer Monolithic Temple Chariot Haven

**Thiruvarur** (திருவாரூர், `lat 10.7760, lng 79.6350`), the ancient *Arur*, lies in the fertile **marutham** heart of the Kaveri delta.

### 1. The Azhi-Thaer
- The **Azhi-Thaer** (ஆழித் தேர், "ocean chariot") of the **Thyagarajaswamy temple** is the **world's largest functioning temple car**: about **96 feet** high when dressed and some 300 to 450 tons.
- Its annual run around the four great car streets draws hundreds of thousands of devotees.
- After decades of stoppage it was restored and fitted with hydraulic brakes, returning to the streets in the 2010s.

### 2. Manuneethi Cholan
- Thiruvarur is the city of the legendary Chola king **Manuneethi Cholan**, who hung a **bell of justice** (*aaraichi mani*) at his palace gate. When a cow whose calf had been crushed under his son's chariot rang the bell, the king ran the same chariot over his own son.
- A stone chariot memorial and sculpted scenes of the story stand in the town; the tale links Thiruvarur's identity with chariots and righteous rule.

### 3. Woodcarving Ateliers
- The town and its surroundings house hereditary **woodcarving ateliers** of Viswakarma carpenters who build and restore temple cars for the whole delta.
- The Kamalalayam tank and the vast temple complex form the ritual centre of the festival town.

### 4. Sacred Geography
- Thiruvarur is praised in the Tevaram hymns and is one of the most important Saiva centres in Tamil Nadu.
"""
    },
    {
        "slug": "text-azhi-thaer-vaibhavam-and-shilpa-shastra-ratha-lakshana-texts",
        "file": "text-azhi-thaer-vaibhavam-and-shilpa-shastra-ratha-lakshana-texts.md",
        "category": "text",
        "name_en": "Azhi-Thaer Vaibhavam & Shilpa Shastra Ratha Lakshana Treatises",
        "name_ta": "ஆழித் தேர் வைபவம் மற்றும் சிற்ப சாஸ்திர இரத லட்சண நூல்கள்",
        "era": "Medieval Era",
        "year_start": 900,
        "year_end": 1600,
        "thinai": "marutham",
        "summary_en": "The canonical Sanskrit and Tamil treatises on chariot making, Mayamata, Manasara, the Ratha-Lakshanam and the Thiruvarur Kovil Puranam with its Azhi-Thaer Vaibhavam, which prescribe the exact proportional modules of each chariot tier, astrological rules and auspicious stars for felling and selecting timber, formulae for axle and wheel diameters relative to the car's height, and the liturgical consecration rites that awaken the chariot before the festival.",
        "summary_ta": "தேர் செய்முறை பற்றிய வடமொழி மற்றும் தமிழ் நூல்கள் - மயமதம், மானசாரம், இரத லட்சணம், ஆழித் தேர் வைபவத்துடன் கூடிய திருவாரூர் கோயில் புராணம்; தேரின் ஒவ்வொரு அடுக்கின் துல்லிய அளவு விகிதங்கள், மரம் வெட்டவும் தேர்ந்தெடுக்கவும் உரிய நட்சத்திர சோதிட விதிகள், தேர் உயரத்துக்கு ஏற்ப அச்சு மற்றும் சக்கர விட்ட சூத்திரங்கள், திருவிழாவுக்கு முன் தேருக்குச் செய்யும் பிரதிஷ்டை சடங்குகள் ஆகியவற்றை விளக்குபவை.",
        "sources": [
            "Mayamata (ed. Bruno Dagens)",
            "Manasara (ed. P. K. Acharya)",
            "Thiruvarur Kovil Puranam"
        ],
        "content": """# Azhi-Thaer Vaibhavam & Shilpa Shastra Ratha Lakshana Treatises

Chariot building in Tamil country was governed by written canons as well as by guild memory.

### 1. Mayamata and Manasara
- The **Mayamata**, a South Indian Silpa text, and the **Manasara** include chapters on vehicles (*yana*) and chariots (*ratha*), giving the number of wheels, the height of each tier and the ornaments appropriate to each deity.
- Measurements are expressed in modules (*danda*, *hasta*, *angula*) derived from the width of the base.

### 2. Ratha-Lakshanam
- Specialised **Ratha-Lakshana** manuals preserved by guild families list **axle diameter formulae** (for example, the axle as a fixed fraction of the base width) and wheel diameters proportional to the overall height, so that the car is stable and the wheels can bear the load.
- They classify chariots by plan (square, octagonal, circular) and by the number of tiers.

### 3. Timber Selection Astrology
- Trees are to be chosen under auspicious stars, tested for sound heartwood, free of hollows, bird nests and lightning scars; offerings are made to the tree spirit before felling; certain woods are prescribed for axles, others for carvings.

### 4. Thiruvarur Kovil Puranam and Azhi-Thaer Vaibhavam
- The **Thiruvarur Kovil Puranam** and the hymnic **Azhi-Thaer Vaibhavam** narrate the divine origin of the car, its festival calendar in the month of Panguni, and the order of the procession.

### 5. Consecration Rites
- Before each festival the car is consecrated with **kumbha** water, **homa** fire offerings and the installation of protective deities in each direction, transforming the timber machine into a living vehicle of the god.
"""
    }
]

EDGES = [
    [
        "technology-monolithic-temple-chariot-joinery-and-structural-engineering",
        "produces",
        "artifact-segmented-solid-timber-chariot-disc-wheels-and-iron-linchpins",
        "material_culture",
        "Sangam Era to Modern Era",
        "The nail-free Iluppai joinery of the chassis extends to the dovetailed segmented disc wheels and their linchpinned axles",
        "Structural Survey"
    ],
    [
        "technology-chariot-turning-lever-mechanics-and-thirugu-kal-braking",
        "applies",
        "concept-chariot-mechanical-turning-leverage-and-thirugu-kal-braking",
        "material_culture",
        "Sangam Era to Modern Era",
        "The Thaer-Sutruvor wedge-and-haul manoeuvre is the practical application of yaw torque, friction and wedge advantage",
        "Engineering Analysis"
    ],
    [
        "technology-chariot-turning-lever-mechanics-and-thirugu-kal-braking",
        "utilizes",
        "artifact-braided-coconut-coir-monumental-towing-ropes",
        "material_culture",
        "Sangam Era to Modern Era",
        "Tangential hauling on the outer Vadam ropes supplies the turning force about the wedged wheels",
        "Festival Ethnography"
    ],
    [
        "artifact-segmented-solid-timber-chariot-disc-wheels-and-iron-linchpins",
        "enables",
        "technology-chariot-turning-lever-mechanics-and-thirugu-kal-braking",
        "material_culture",
        "Sangam Era to Modern Era",
        "Rigid non-swivelling disc wheels make wedge-locking and skid-pivoting the only way to turn the car",
        "Engineering Analysis"
    ],
    [
        "artifact-braided-coconut-coir-monumental-towing-ropes",
        "embodies",
        "concept-communal-corvee-cohesion-and-civic-devotional-mass-towing-dynamics",
        "material_culture",
        "Sangam Era to Modern Era",
        "Five thousand hands on one coir Vadam are the physical form of collective devotional labour",
        "Anthropological Study"
    ],
    [
        "concept-multi-tiered-mythological-wooden-frieze-iconography",
        "adorns",
        "technology-monolithic-temple-chariot-joinery-and-structural-engineering",
        "material_culture",
        "Sangam Era to Modern Era",
        "Teak Upapitham and Adhisthanam panels carved with Yali and Dikpalas are pegged onto the load-bearing chassis",
        "Art Historical Survey"
    ],
    [
        "institution-ancient-thiruvarur-chola-ratha-shilpi-guild",
        "administers",
        "technology-monolithic-temple-chariot-joinery-and-structural-engineering",
        "material_culture",
        "Medieval Era to Modern Era",
        "Shilpa-Kani endowed Viswakarma guilds built, repaired and re-pegged the temple car each festival",
        "Epigraphical Records"
    ],
    [
        "institution-ancient-thiruvarur-chola-ratha-shilpi-guild",
        "operates_in",
        "place-thiruvarur-ancient-chola-azhi-thaer-woodcraft-haven",
        "material_culture",
        "Medieval Era to Modern Era",
        "The Ratha-Kara guild was headquartered at Thiruvarur under Chola royal charters",
        "Epigraphical Records"
    ],
    [
        "place-thiruvarur-ancient-chola-azhi-thaer-woodcraft-haven",
        "hosts",
        "concept-communal-corvee-cohesion-and-civic-devotional-mass-towing-dynamics",
        "material_culture",
        "Sangam Era to Modern Era",
        "The Azhi-Thaer festival of Thiruvarur gathers hundreds of thousands of pullers from every community",
        "Festival Ethnography"
    ],
    [
        "text-azhi-thaer-vaibhavam-and-shilpa-shastra-ratha-lakshana-texts",
        "documents",
        "concept-multi-tiered-mythological-wooden-frieze-iconography",
        "material_culture",
        "Medieval Era",
        "Mayamata and Manasara prescribe the tala proportions and directional placement of the chariot's carved figures",
        "Literary Analysis"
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
