#!/usr/bin/env python3
"""
Harvester: Batch 70 Corpus 1 - Country Bullock Cart Cartwrighting, Wheelwright Mechanics & Draft Harnessing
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
        "slug": "technology-hardwood-spoke-felloe-wheelwrighting-and-iron-tire-shrink-fitting",
        "file": "technology-hardwood-spoke-felloe-wheelwrighting-and-iron-tire-shrink-fitting.md",
        "category": "technology",
        "name_en": "Hardwood Spoke-Felloe Wheelwrighting & Iron Tire Shrink-Fitting Technology",
        "name_ta": "கடின மர ஆரை-வட்ட அச்சு வனப்பு மற்றும் இரும்புப் பட்டை அனல் பொருத்துத் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Heavy wheelwright craft of the Tamil country bullock cart (maattu vandi): hewing the wheel hub or nave (kudam) from dense Albizia procera Vagai timber, adzing radiating spokes (aarai) from resilient Acacia nilotica Karuvelam, mortising and joining the curved perimeter felloe segments (vatta-palagai) into a polygonal rim, and forge-heating an endless welded iron hoop tire (vandi pattu) red-hot in a ring of blazing coconut husk before hammering it over the wooden wheel and quenching it with cold water so that the contracting iron shrink-locks every joint into a monolithic stress-compressed structure.",
        "summary_ta": "தமிழ்நாட்டு மாட்டு வண்டிச் சக்கரம் செய்யும் கடின வனப்புத் தொழில்: அடர்த்தியான வாகை மரத்திலிருந்து சக்கரக் குடத்தை (நாபி) செதுக்கி, உறுதிமிக்க கருவேல மரத்திலிருந்து ஆரைகளை வாய்ச்சியால் சீவி, வளைந்த வட்ட அச்சுப் பலகைகளை உளி வாய்ப் பொருத்தால் இணைத்து, முனையின்றி இணைக்கப்பட்ட இரும்புப் பட்டையை தேங்காய் நார்த் தீயில் செந்தணலாகக் காய்ச்சி மரச் சக்கரத்தின் மேல் அடித்து ஏற்றி, குளிர்ந்த நீரை ஊற்றி அணைத்து, சுருங்கும் இரும்பு ஒவ்வொரு பொருத்தையும் இறுக்கி ஒற்றைத் திணிவான அழுத்த உறுதிக் கட்டமைப்பாக மாற்றும் முறை.",
        "sources": [
            "Monograph on the Carpentry and Woodwork Industry of the Madras Presidency",
            "Tamil Nadu Agricultural Engineering Department, Traditional Bullock Cart Studies",
            "Oral Testimony of Pollachi and Kangeyam Vandi Aasari Cartwrights"
        ],
        "content": "# Hardwood Spoke-Felloe Wheelwrighting & Iron Tire Shrink-Fitting Technology\n\nThe wheel of the **maattu vandi** (மாட்டு வண்டி) is the single most demanding object a village **Aasari** (ஆசாரி) ever builds: a five-foot disc that must carry two tonnes over rutted red mud without a single bolt.\n\n### 1. The Hub / Nave (*குடம்*)\n- The **kudam** is hewn from a green block of dense **Vagai** (*Albizia procera*) or tamarind, turned true on a rope-driven pole lathe, then pierced for a bronze or iron **bush** and chiselled with twelve radial **mortises** at slightly staggered depths so no two spokes split the same grain line.\n\n### 2. Spokes (*ஆரை*)\n- **Aarai** are adzed from naturally curved **Karuvelam** (*Acacia nilotica*) limbs, seasoned two to three years in a timber yard, and driven home with a wooden maul. The craftsman gives the wheel a slight outward **dish**, so that side-thrust on a cambered track loads the spokes in compression rather than shear.\n\n### 3. Felloes (*வட்ட அச்சுப் பலகை*)\n- Six curved **vatta-palagai** segments are sawn to a template, each taking two spoke tenons, and joined end to end with hardwood **dowels** to close the polygonal rim. At this stage the whole wheel is deliberately left loose.\n\n### 4. Iron Tire Shrink-Fitting (*வண்டிப் பட்டு ஏற்றுதல்*)\n- The smith forge-welds an **endless iron hoop** measured a fraction *smaller* than the rim with a traveller wheel, lays it in a ring of burning **coconut husk and tamarind wood** until it glows red and expands, then four men lift it with tongs onto the wheel and hammer it down in seconds.\n- **Cold water** is poured on immediately. The hoop contracts, crushing felloes, spokes and hub together: the wheel becomes one **pre-stressed monolith** in which every joint is permanently in compression. A correctly tired wheel rings like a bell and lasts a human lifetime.\n"
    },
    {
        "slug": "technology-kangeyam-bullock-draft-yoke-harnessing-and-axle-greasing-physics",
        "file": "technology-kangeyam-bullock-draft-yoke-harnessing-and-axle-greasing-physics.md",
        "category": "technology",
        "name_en": "Kangeyam Bullock Draft-Yoke Harnessing & Axle-Greasing Physics Technology",
        "name_ta": "காங்கேய மாட்டுக் காளை நுகத்தடிப் பூட்டு மற்றும் அச்சாணி உயவு விசைத் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Engineering of the Tamil draught harness and running gear: carving balanced hardwood yokes (nugathadi) hollowed to seat across the muscular shoulder humps of paired Kangeyam draft bullocks, lashing leather collar-straps and neck-ties (kazhuthani) with coir so the pull passes through the hump and not the windpipe, mounting a heavy seasoned timber axle-beam (achaani maram) through the wheel bushes and securing each wheel with a hand-forged hooked iron linchpin (achaani), and smearing castor-oil, neem-oil or tallow grease formulations into the hub bore to mitigate rotational friction and stop the bearing burning out during multi-ton cargo haulage.",
        "summary_ta": "தமிழ் மாட்டு வண்டியின் பூட்டுத் தொழில் மற்றும் ஓட்டு உறுப்பு பொறியியல்: காங்கேயக் காளை இணையின் தசைமிக்க திமிலின் மேல் பொருந்தும்படி குழிவாகச் செதுக்கிய சமநிலை நுகத்தடி, மூச்சுக்குழலை அழுத்தாமல் திமிலின் வழியே இழுவிசை செல்லும்படி கயிற்றால் கட்டிய கழுத்தணி தோல் வார்கள், சக்கரக் குடங்களின் வழியே செல்லும் பழுத்த மரத்தின் அச்சு மரம், ஒவ்வொரு சக்கரத்தையும் தாங்கும் கொல்லனால் அடித்த கொக்கி அச்சாணி, மேலும் பல டன் சரக்கு இழுக்கையில் சுழற்சி உராய்வைக் குறைத்து தாங்கி எரிந்துவிடாமல் காக்க ஆமணக்கு எண்ணெய், வேப்ப எண்ணெய் அல்லது விலங்குக் கொழுப்பு உயவுப் பொருளைக் குடத்துள் தடவும் நுட்பம்.",
        "sources": [
            "Kangayam Cattle Research Station Records, Tamil Nadu Veterinary University",
            "Imperial Gazetteer of India, Coimbatore District Draught Cattle Notes",
            "Oral Testimony of Kangeyam and Dharapuram Vandi Drivers"
        ],
        "content": "# Kangeyam Bullock Draft-Yoke Harnessing & Axle-Greasing Physics Technology\n\nA cart is only as good as the interface between **animal muscle** and **wooden axle**. Tamil cartwrights solved both ends with carpentry and grease, never with metal bearings.\n\n### 1. The Yoke (*நுகத்தடி*)\n- The **nugathadi** is a straight hardwood beam, often **Vembu** (neem) or **Vagai**, with two shallow hollows adzed to the exact curve of each bullock's **hump** (*thimil*). Because the **Kangeyam** breed carries a high, hard hump, the yoke seats *behind* it and the draught load is taken on bone and muscle, never on the throat.\n- Twin vertical pegs (*kunju*) drop either side of the neck and are closed underneath with a **leather or coir kazhuthani** (கழுத்தணி) collar-tie. The yoke is lashed to the cart pole (*thongu-maram*) so it can pitch freely: the bullocks can drop their heads on a climb without lifting the cart bed.\n- Balance is the craftsman's real skill. He sets the yoke so each bullock takes an **equal share**, and so only a light downward load rests on the necks.\n\n### 2. Axle and Linchpin (*அச்சு மரம், அச்சாணி*)\n- A single **seasoned timber axle-beam** spans the cart, its ends turned down to round **arms** that run inside the wheels' bronze or iron **bushings**. A hand-forged **hooked iron linchpin (achaani)** dropped through the arm's outer end is all that holds the wheel on — the famous Tamil proverb of the linchpin that carries the whole load.\n\n### 3. Greasing and Friction (*உயவு, உராய்வு*)\n- Every few kosu the driver lifts the wheel, hooks out the achaani, and packs the bore with **castor oil (*aamanakku*) thickened with tallow**, sometimes neem oil or crushed tamarind-seed paste.\n- Unlubricated, the wood-on-iron bearing heats, chars and seizes; greased, the **coefficient of friction** drops enough that a pair of bullocks can move a two-tonne load all day. The rhythmic **creak of the dry axle** (*vandi kirrr*) is the sound Sangam poets used to announce a caravan — and the cartman's signal to re-grease.\n"
    },
    {
        "slug": "artifact-solid-and-spoked-wooden-vandi-wheels-axle-linchpins-and-yokes",
        "file": "artifact-solid-and-spoked-wooden-vandi-wheels-axle-linchpins-and-yokes.md",
        "category": "artifact",
        "name_en": "Solid & Spoked Wooden Vandi Wheels, Axle-Linchpins & Yokes",
        "name_ta": "மர மாட்டு வண்டிச் சக்கரங்கள், அச்சாணிகள் மற்றும் பூட்டு நுகத்தடிகள்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "The complete surviving vehicular wheel and chassis artifact assemblage of the Tamil bullock cart: early solid tripartite plank wheels and later 1.5-metre tall twelve-spoked timber wheels bound in segmented iron strakes or an endless hoop tire, pierced bronze or wrought-iron hub bushings worn glassy by centuries of rotation, hand-forged hooked iron linchpins (achaani) with ring heads and leather keepers, long curved teakwood draught shafts and cart poles (thongu-maram), and the double-bullock crossbeam yokes with their peg sockets and coir lashing grooves.",
        "summary_ta": "தமிழ் மாட்டு வண்டியின் முழுமையான சக்கர மற்றும் சட்டக உறுப்புத் தொகுதி: தொடக்கக் காலத்தின் மூன்று பலகைகள் கொண்ட திண்மச் சக்கரங்கள், பின்னர் வந்த 1.5 மீட்டர் உயரமுள்ள பன்னிரு ஆரைக் கொண்ட மரச் சக்கரங்களும் அவற்றைச் சுற்றிய இரும்புப் பட்டைகளும், நூற்றாண்டுக் கால சுழற்சியால் பளபளப்பாகத் தேய்ந்த வெண்கல அல்லது இரும்புக் குட உருளைகள், வளைய முனையும் தோல் பூட்டும் கொண்ட கொல்லனடித்த கொக்கி அச்சாணிகள், நீண்ட வளைந்த தேக்கு மரத் தோங்கு மரம், மேலும் குஞ்சுக் குழிகளும் கயிறு கட்டும் பள்ளங்களும் கொண்ட இரட்டைக் காளை நுகத்தடிகள்.",
        "sources": [
            "Government Museum Chennai, Ethnographic Transport Collection",
            "Archaeological Survey of India, Megalithic and Early Historic Vehicle Remains",
            "Tamil Nadu State Department of Archaeology Field Catalogue"
        ],
        "content": "# Solid & Spoked Wooden Vandi Wheels, Axle-Linchpins & Yokes\n\nWhat survives of the Tamil cart is mostly its **running gear**: wheels, bushings, pins and yokes recovered from village lofts, temple car sheds and museum transport galleries.\n\n### 1. Wheels (*சக்கரம்*)\n- The oldest type is the **solid tripartite plank wheel**, three dowelled boards cut to a disc — heavy, almost unbreakable, still seen on sugarcane carts.\n- The classic type is the **twelve-spoked wheel**, up to **1.5 metres (five feet) tall**, bound either in **segmented iron strakes** nailed through the felloes or in a single **endless hoop tire**. Height, not width, is the design choice: a tall wheel rolls out of a rut instead of climbing it.\n\n### 2. Hub Bushings (*குட உருளை*)\n- Museum hubs retain **pierced bronze or wrought-iron bushings**, their bores polished glassy and often oval from decades of one-directional wear — the wear pattern itself is datable evidence of route and load.\n\n### 3. Linchpins (*அச்சாணி*)\n- **Hand-forged hooked iron linchpins** with ring or crook heads, many with a leather thong keeper so a dropped pin is never lost on the road. Smiths stamped or filed personal marks on the head.\n\n### 4. Shafts and Yokes (*தோங்கு மரம், நுகத்தடி*)\n- Long **curved teakwood shafts** (*thongu-maram*) rise from the cart bed to the yoke; the **double-bullock crossbeam yoke** carries two adzed hollows, four peg sockets and worn **coir lashing grooves**. Ceremonial examples are carved with lotus finials and brass horn-caps.\n"
    },
    {
        "slug": "artifact-arched-bamboo-lattice-vandi-canopies-and-coir-freight-ropes",
        "file": "artifact-arched-bamboo-lattice-vandi-canopies-and-coir-freight-ropes.md",
        "category": "artifact",
        "name_en": "Arched Bamboo-Lattice Vandi Canopies & Coir Freight Ropes",
        "name_ta": "மூங்கில் வளைவு வண்டிக் கூண்டுகள் மற்றும் தென்னை நார்க் கட்டுக் கயிறுகள்",
        "era": "Medieval to Modern Era",
        "year_start": 1000,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Weatherproof superstructure of the Tamil bullock cart: the arched barrel-vaulted wagon hood or cage (vandi koondu) built by steam-bending split river bamboo into hoops, lashing them into a diagonal lattice and thatching the shell with plaited palmyra and coconut fronds or tarred gunny so that passengers, brides, pilgrims and grain sacks stay dry under tropical sun and torrential monsoon rain; together with the high-tensile three-strand twisted coconut coir tie-down freight ropes, nets and cargo lashings that bind paddy sacks, cotton bales and timber to the cart bed.",
        "summary_ta": "தமிழ் மாட்டு வண்டியின் மேற்கட்டுமானம்: பிளந்த ஆற்று மூங்கிலை நீராவியில் வளைத்து வட்ட வில்களாக்கி, குறுக்கு நெடுக்காகக் கட்டிப் பின்னி, பனையோலை தென்னையோலைப் பின்னல் அல்லது தார் பூசிய சாக்குத் துணியால் வேய்ந்த வளைவு வண்டிக் கூண்டு — வெப்பச் சூரியனிலும் கொட்டும் பெருமழையிலும் பயணிகள், மணமகள், யாத்திரிகர், தானியச் சாக்குகளைக் காக்கும் கூரை; மேலும் நெல் மூட்டைகள், பருத்திப் பொதிகள், மரங்களை வண்டித் தட்டில் இறுகக் கட்டும் முப்பிரி திரித்த உயர் இழு வலிமை தென்னை நார்க் கயிறுகள், வலைகள் மற்றும் கட்டுக் கயிறுகள்.",
        "sources": [
            "Monograph on the Coir Industry of the Madras Presidency",
            "Government Museum Chennai, Ethnographic Transport Collection",
            "Oral Testimony of Tamil Nadu Vandi Koondu Weavers"
        ],
        "content": "# Arched Bamboo-Lattice Vandi Canopies & Coir Freight Ropes\n\nAbove the hardwood chassis sits the light, cheap, replaceable half of the cart: a **bamboo cage** and a **coil of coir rope**.\n\n### 1. The Arched Hood (*வண்டிக் கூண்டு*)\n- **River bamboo** is split, soaked and **steam-bent over a fire** into a series of identical hoops, which are stepped along the cart bed and tied into a **diagonal lattice** with bamboo splints — a barrel vault that sheds weight onto the side rails.\n- The shell is thatched with **plaited palmyra and coconut fronds**, later with **tarred gunny or canvas**, overlapped downward so monsoon water runs clear of the load. Front and rear flaps roll up for air.\n- The *koondu* cart was the long-distance passenger vehicle of Tamil country: **wedding parties, pilgrims to Palani and Sabarimala, and merchant families** all travelled inside it, and a decorated hood with mirror-work and tassels marked a bridal cart.\n\n### 2. Coir Freight Ropes (*நார்க் கயிறு*)\n- Coconut husk is retted in backwaters, beaten, and the fibre **twisted into three-strand rope** on a hand wheel. Coir is chosen over cotton because it is **high-tensile, cheap, grips a knot when wet and does not rot** in rain.\n- The cartman carries graded ropes: thick **tie-downs** for cotton bales and timber, thinner lines woven into **cargo nets** for loose paddy sacks, and short lashings for the yoke. Loads are tensioned with a **lever stick twist** — a windlass made of nothing but rope and a stake.\n"
    },
    {
        "slug": "concept-rotational-friction-bearing-tribology-and-axle-load-distribution",
        "file": "concept-rotational-friction-bearing-tribology-and-axle-load-distribution.md",
        "category": "concept",
        "name_en": "Rotational Friction, Bearing Tribology & Axle Load Distribution",
        "name_ta": "சுழற்சி உராய்வு, தாங்கி உராய்வியல் மற்றும் அச்சு சுமைப் பகிர்வு இயற்பியல்",
        "era": "Ancient to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "science",
        "summary_en": "Applied Newtonian mechanics and tribology embedded in traditional Tamil cartwrighting: loading the cart so its centre of gravity falls slightly forward of the transverse wheel axis, transferring 10 to 15 percent of the vertical payload onto the bullocks' necks as beneficial yoke weight for traction while keeping the rest on the axle; minimising ground rolling resistance by using tall five-foot wheel diameters that bridge ruts and reduce the sinkage of narrow iron tires in unpaved red mud and sand; and managing boundary-layer lubrication, bearing pressure and heat in the wood-on-metal hub journal where castor-oil grease separates the sliding surfaces.",
        "summary_ta": "பாரம்பரிய தமிழ் வண்டி வனப்பில் பொதிந்துள்ள நியூட்டனியப் பொறிமுறையும் உராய்வியலும்: வண்டியின் ஈர்ப்பு மையத்தைச் சக்கர அச்சுக் கோட்டின் சற்று முன்பாக அமைத்து, செங்குத்துச் சுமையில் 10 முதல் 15 விழுக்காட்டைக் காளைகளின் கழுத்தின் மேல் பிடிமானத்துக்கான நுகச் சுமையாக மாற்றி, மீதியை அச்சின் மேல் தாங்கச் செய்தல்; ஐந்து அடி உயர் சக்கர விட்டத்தால் பள்ளங்களைத் தாண்டி, செம்மண், மணல் பாதைகளில் குறுகிய இரும்புப் பட்டை அழுந்துவதைக் குறைத்து தரை உருளல் தடையைக் குறைத்தல்; மேலும் ஆமணக்கு உயவு பிரிக்கும் மரம்-உலோகத் தாங்கியில் எல்லை அடுக்கு உயவு, தாங்கி அழுத்தம் மற்றும் வெப்பத்தைக் கட்டுப்படுத்துதல்.",
        "sources": [
            "Indian Institute of Technology Studies on Animal-Drawn Vehicle Mechanics",
            "Central Institute of Agricultural Engineering, Bullock Cart Draught Measurements",
            "Tamil Nadu Agricultural Engineering Department, Traditional Bullock Cart Studies"
        ],
        "content": "# Rotational Friction, Bearing Tribology & Axle Load Distribution\n\nThe village cartwright had no equations, but the cart he built is a solved physics problem.\n\n### 1. Centre of Gravity and Yoke Weight\n- Loading is deliberate: the **centre of gravity is placed just forward of the transverse axle line**. Too far back and the cart tips and the yoke rises off the humps; too far forward and the bullocks are crushed.\n- The correct setting passes **10–15% of the vertical payload** onto the necks. This is not waste — that downward force is what gives the bullocks' hooves the **normal load they need for traction** on loose sand. A cart loaded dead over the axle slips its feet and cannot start.\n\n### 2. Rolling Resistance and Wheel Diameter\n- On unpaved **red mud, black cotton soil and river sand**, resistance is dominated by **sinkage and rut-climbing**, not by bearing drag. Doubling wheel diameter roughly halves the effort of climbing an obstacle of given height, so Tamil wheels grew to **five feet (1.5 m)** — tall enough to bridge a cart rut rather than drop into it.\n- The tire stays **narrow** so it cuts through surface slush to firm subsoil; the price is high contact pressure, which is why the iron hoop exists at all.\n\n### 3. Hub Tribology (*தாங்கி உராய்வியல்*)\n- The hub is a **plain journal bearing**: iron arm sliding in a bronze bush inside a wooden nave. Dry, it runs in **boundary friction** (μ ≈ 0.3–0.5), generates heat, chars the wood and seizes.\n- **Castor oil thickened with tallow** is a high-viscosity, high-film-strength lubricant that survives low speed and high pressure, dropping μ by severalfold. The cartman's habit of re-greasing by the sound of the axle is **acoustic condition monitoring** by another name.\n\n### 4. Why the Shrink-Fit Works\n- The red-hot hoop quenched on the rim puts the whole wheel in **radial compression**. Timber is strong in compression and weak in tension, so the pre-stress keeps every mortise closed under shock loading — the same principle as a pre-tensioned concrete beam, achieved with fire and water.\n"
    },
    {
        "slug": "concept-kongunadu-trans-ghats-trade-gap-cart-caravans-and-draft-cattle-terroir",
        "file": "concept-kongunadu-trans-ghats-trade-gap-cart-caravans-and-draft-cattle-terroir.md",
        "category": "concept",
        "name_en": "Kongunadu Trans-Ghats Trade Gap, Cart Caravans & Draft Cattle Terroir",
        "name_ta": "கொங்குப் பெருவழி கணவாய் வணிக வண்டிச் சாத்து மற்றும் காங்கேய மாடுகளின் புவியியல்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Geographic logic of Kongu Nadu as the cart country of South India: the Palakkad Gap, the only major breach in the Western Ghats wall, funnelled the Kongu highway known as the Rajakesari Peruvazhi through Coimbatore, Pollachi and Palakkad, while the semi-arid thorn pastures, korangadu silvipasture grasslands and calcium-rich soils of Kangeyam, Dharapuram and Udumalpet bred the world-class humped Kangeyam draft bullock, renowned for bone density, compact hard hooves, heat tolerance and stamina, and these two facts together propelled immense bullock cart freight caravans hauling cotton, iron, salt and spices between the Coromandel coast and the Kerala ports of Malabar.",
        "summary_ta": "தென்னிந்தியாவின் வண்டி நாடாகக் கொங்கு நாடு விளங்கிய புவியியல் தர்க்கம்: மேற்குத் தொடர்ச்சி மலைச் சுவரில் உள்ள ஒரே பெரும் இடைவெளியான பாலக்காட்டுக் கணவாய், கோயம்புத்தூர், பொள்ளாச்சி, பாலக்காடு வழியாக ராஜகேசரி பெருவழி எனும் கொங்கு நெடுஞ்சாலையைச் செலுத்தியது; அதே நேரத்தில் காங்கேயம், தாராபுரம், உடுமலைப்பேட்டையின் அரை வறண்ட முள்காட்டு மேய்ச்சல் நிலங்கள், கொறங்காடு புல்வெளிகள், சுண்ணாம்புச் சத்து மண் உலகத் தரம் வாய்ந்த திமில் கொண்ட காங்கேயக் காளையை — எலும்பு அடர்த்தி, இறுகிய குளம்பு, வெப்பத் தாங்குதிறன், விடாமுயற்சிக்காகப் புகழ்பெற்றதை — உருவாக்கியது; இவ்விரண்டும் சேர்ந்து சோழமண்டலக் கரையிலிருந்து மலபார் கேரளத் துறைமுகங்களுக்குப் பருத்தி, இரும்பு, உப்பு, வாசனைப் பொருட்களை ஏற்றிச் சென்ற பெரும் வண்டிச் சாத்துகளை இயக்கியது.",
        "sources": [
            "Imperial Gazetteer of India, Coimbatore District Draught Cattle Notes",
            "Kangayam Cattle Research Station Records, Tamil Nadu Veterinary University",
            "Kongu Nadu Historical Geography and Trade Route Surveys"
        ],
        "content": "# Kongunadu Trans-Ghats Trade Gap, Cart Caravans & Draft Cattle Terroir\n\nTwo accidents of geography made **Kongu Nadu** (கொங்கு நாடு) the cart country of the peninsula: a hole in a mountain wall, and a grass that builds bone.\n\n### 1. The Palakkad Gap (*பாலக்காட்டுக் கணவாய்*)\n- The Western Ghats run almost unbroken for 1,600 km — except for a **30 km breach at Palakkad**. Every wheeled vehicle crossing between the **Coromandel** plains and the **Malabar** ports had to pass it.\n- Through it ran the **Kongu highway**, remembered in Chola inscriptions as the **Rajakesari Peruvazhi** (ராஜகேசரி பெருவழி), threading **Karur – Dharapuram – Udumalpet – Pollachi – Palakkad**. Sangam-age Roman coin hoards and Chola toll inscriptions mark its stages.\n\n### 2. Draft Cattle Terroir (*காங்கேய மாடுகளின் புவியியல்*)\n- The **Kangeyam tract** — Kangeyam, Dharapuram, Udumalpet, Vellakoil — is semi-arid thorn country of **korangadu silvipasture**: *Kolukattai* and *Kanchi* grasses under *Acacia* and *Albizia*, grazed on **calcium- and phosphorus-rich soils**.\n- That diet produces the **Kangeyam bullock**: compact, grey-white, with a **high hard hump**, dense bone, short hard hooves that need no shoeing, and famous **heat tolerance and stamina** — the breed standard against which Indian draught cattle are still measured.\n\n### 3. The Caravans\n- Put the two together and you get **freight caravans of hundreds of carts** moving **cotton and iron** west to Malabar, and **coconut, areca, pepper and salt** back east. The cart was not a village toy here; it was the region's **trunk freight infrastructure** until the Madras Railway reached Coimbatore in 1862 — and it carried the cotton that built the Coimbatore mills long after.\n"
    },
    {
        "slug": "concept-sangam-highway-freight-logistics-and-itinerant-vandi-saathu-culture",
        "file": "concept-sangam-highway-freight-logistics-and-itinerant-vandi-saathu-culture.md",
        "category": "concept",
        "name_en": "Sangam Highway Freight Logistics & Itinerant Vandi-Saathu Culture",
        "name_ta": "சங்க கால நெடுஞ்சாலை சரக்குப் போக்குவரத்து மற்றும் வண்டிச் சாத்து வணிக மரபு",
        "era": "Sangam Era",
        "year_start": -300,
        "year_end": 300,
        "thinai": "mullai",
        "summary_en": "The itinerant cart-merchant world of the Sangam age: guild-led convoys called saathu or sartha, scores of bullock carts moving in column across treacherous arid palai and pastoral mullai highways, guarded by hired armed escort warriors (padai-kavalar) against the maravar highwaymen of the thorn scrub, halting at wayside rest houses and water-sheds (chathiram, thanneer pandhal, ambalam) endowed by merchants and kings, camping in laagers under banyan trees with the carts drawn into a ring, and bartering coastal salt (umanar salt caravans) for inland paddy, hill pulses, pepper and honey in a barter freight economy that preceded coinage on these routes.",
        "summary_ta": "சங்க காலத்தின் நாடோடி வண்டி வணிக உலகம்: சாத்து அல்லது சார்த்தம் எனப்பட்ட கூட்டமைப்பு வணிகக் குழுக்கள், பாலை மற்றும் முல்லை நெடுஞ்சாலைகளில் அணிவகுத்துச் சென்ற பல்லாயிரம் மாட்டு வண்டிகள், முள்காட்டு மறவர் வழிப்பறிக் கொள்ளையரிடமிருந்து காக்கக் கூலிக்கு அமர்த்தப்பட்ட படைக் காவலர், வணிகரும் அரசரும் அமைத்த சத்திரம், தண்ணீர்ப் பந்தல், அம்பலம் எனும் வழியோர இளைப்பாறு மடங்கள், ஆலமரத்தின் கீழ் வண்டிகளை வட்டமாக நிறுத்திப் பாளையம் அமைத்துத் தங்குதல், மேலும் உமணர் உப்பு வண்டிகள் கடலுப்பைக் கொண்டு உள்நாட்டு நெல், மலைப் பருப்பு, மிளகு, தேனுடன் பண்டமாற்று செய்த நாணயத்துக்கு முந்திய சரக்குப் பொருளாதாரம்.",
        "sources": [
            "Perumpanarruppadai and Porunararruppadai (Pathupattu)",
            "Sangam Literature Studies on Trade and Travel",
            "Epigraphia Indica, Merchant Guild and Chathiram Endowment Inscriptions"
        ],
        "content": "# Sangam Highway Freight Logistics & Itinerant Vandi-Saathu Culture\n\nBefore roads had names, Tamil freight moved as the **saathu** (சாத்து) — a merchant convoy that was equal parts caravan, guild and marching camp.\n\n### 1. The Convoy (*சாத்து, சார்த்தம்*)\n- A *saathu* was scores of **bullock carts in column**, organised by a merchant guild under a headman, with drivers, cooks, cattle-handlers and spare bullocks. Its daily march was a **kaadham** or two, set by the slowest axle.\n- The **umanar** (உமணர்), the salt caravanners, are Sangam poetry's archetype: cart-dwelling families hauling **coastal salt** inland and returning with **paddy, hill pulses, pepper and honey** — barter, not coin, on these stages.\n\n### 2. Escorts and Robbers (*படைக் காவலர்*)\n- The dangerous legs crossed **palai** waste and **mullai** scrub, haunt of the **maravar** highwaymen who cut a convoy's weakest cart out of the column. Guilds hired **padai-kavalar**, armed escort warriors, and inscriptions later record them as a recognised profession; hero-stones along the Kongu road commemorate those who died defending a caravan.\n\n### 3. Wayside Infrastructure (*சத்திரம், தண்ணீர்ப் பந்தல்*)\n- Routes were punctuated by endowed **chathiram** rest houses, **thanneer pandhal** water-sheds, **ambalam** village halls, cattle troughs and tanks — charity that was also **logistics capital**, funded by merchants and kings and recorded on stone.\n- At night the carts were drawn into a **ring laager** under a banyan, yokes outward, bullocks tethered inside, fires and **hound dogs** on the perimeter. The creak of axles and the dust cloud of a *saathu* on the horizon is one of the stock images of classical Tamil travel poetry.\n"
    },
    {
        "slug": "institution-pollachi-traditional-vandi-carpenter-guilds-and-cattle-fairs",
        "file": "institution-pollachi-traditional-vandi-carpenter-guilds-and-cattle-fairs.md",
        "category": "institution",
        "name_en": "Pollachi Traditional Vandi Carpenter Guilds & Cattle Fairs",
        "name_ta": "பொள்ளாச்சி பாரம்பரிய வண்டித் தச்சர் கூட்டமைப்புகள் மற்றும் மாட்டுச் சந்தைகள்",
        "era": "Medieval to Modern Era",
        "year_start": 1200,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "The craft and market institutions that sustained the Tamil bullock cart: hereditary master cartwright clans of the Aasari and Viswakarma carpenter-smith guilds (Kammalar, kula thozhil lineages) clustered around Pollachi, Udumalpet and Kangeyam, each family holding its own wheel templates, traveller gauges and apprentice lines; the regional timber seasoning yards of Pollachi that stacked Anaimalai teak, vagai and karuvelam logs for years before sale; the paired carpenter-and-blacksmith workshop in which wright and smith jointly tire a wheel; and the weekly Pollachi cattle market, historically the largest bovine trading hub in southern peninsular India, where Kangeyam draft pairs, yokes, carts, coir rope and bells all changed hands.",
        "summary_ta": "தமிழ் மாட்டு வண்டியைத் தாங்கி நிறுத்திய கைவினை மற்றும் சந்தை நிறுவனங்கள்: பொள்ளாச்சி, உடுமலைப்பேட்டை, காங்கேயம் சுற்றிலும் குழுமியிருந்த ஆசாரி மற்றும் விசுவகர்மா தச்சர்-கொல்லர் கூட்டமைப்புகளின் (கம்மாளர், குலத் தொழில் வழித்தோன்றல்) பரம்பரை வண்டித் தச்சர் குடும்பங்கள், ஒவ்வொன்றும் தனக்கே உரிய சக்கர வார்ப்படம், அளவு சக்கரம், சீடர் வரிசையைக் கொண்டிருந்தது; ஆனைமலைத் தேக்கு, வாகை, கருவேல மரக் கட்டைகளை ஆண்டுகள் அடுக்கிப் பழுக்க வைத்த பொள்ளாச்சி மரப் பட்டறைக் களங்கள்; தச்சனும் கொல்லனும் இணைந்து சக்கரத்துக்குப் பட்டை ஏற்றிய கூட்டுப் பட்டறை; மேலும் தென் தீபகற்பத்தின் மிகப் பெரிய வரலாற்று மாட்டு வணிக மையமாக விளங்கிய வாராந்திரப் பொள்ளாச்சி மாட்டுச் சந்தை — காங்கேயக் காளை இணைகள், நுகத்தடிகள், வண்டிகள், நார்க் கயிறு, மணிகள் கைமாறிய இடம்.",
        "sources": [
            "Monograph on the Carpentry and Woodwork Industry of the Madras Presidency",
            "Coimbatore District Gazetteer, Markets and Fairs",
            "Oral Testimony of Pollachi and Kangeyam Vandi Aasari Cartwrights"
        ],
        "content": "# Pollachi Traditional Vandi Carpenter Guilds & Cattle Fairs\n\nA cart is an institution before it is an object: it needs a **lineage of wrights**, a **yard of seasoned timber**, and a **market for bullocks**. Pollachi had all three.\n\n### 1. Aasari and Viswakarma Guilds (*ஆசாரி, விசுவகர்மா*)\n- Cartwrighting belonged to the **Kammalar / Viswakarma** fivefold artisan community, whose **Thachan** (carpenter) and **Kollan** (blacksmith) branches worked as a pair. Skill passed as **kula thozhil**, father to son, with apprentices serving years before being allowed to cut a hub.\n- Each clan guarded its own **wheel templates, traveller gauges and dish settings** — a family's wheel could be recognised on the road. Guilds set prices, settled disputes and received temple car (*ther*) commissions, the prestige work of the trade.\n\n### 2. Timber Seasoning Yards\n- Pollachi sits at the foot of the **Anaimalai** forests. Its yards stacked **teak, vagai, karuvelam and tamarind** logs under shade for **two to four years**; unseasoned timber warps and a warped felloe destroys a wheel. Control of seasoned stock was the yard-owner's real capital.\n\n### 3. The Pollachi Cattle Market (*மாட்டுச் சந்தை*)\n- The **weekly Pollachi santhai** was historically the **largest bovine trading hub in southern peninsular India**, drawing buyers from across Tamil Nadu and Kerala. Alongside **Kangeyam draft pairs**, it traded **carts, yokes, linchpins, coir rope, neck bells and bridles**, and set the going rate for a working pair.\n- Nearby **Kangeyam and Udumalpet fairs** complemented it, together forming the market layer that turned a regional breed and a regional craft into a trans-Ghats freight industry.\n"
    },
    {
        "slug": "place-pollachi-ancient-kongunadu-maattu-vandi-haven",
        "file": "place-pollachi-ancient-kongunadu-maattu-vandi-haven.md",
        "category": "place",
        "name_en": "Pollachi: Ancient Kongu-Nadu Maattu Vandi & Cartwrighting Haven",
        "name_ta": "பொள்ளாச்சி - பண்டைய கொங்குநாட்டு மாட்டு வண்டி மற்றும் தச்சுத் தொழில் தளம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Pollachi (lat 10.6600, lng 77.0100), a thriving market town in Coimbatore district of western Tamil Nadu set at the mouth of the Anaimalai hills and the eastern end of the Palakkad trade corridor, renowned across Tamil history as the cartwrighting capital of Kongu Nadu for its Anaimalai timber seasoning yards, hereditary vandi carpenter streets, bullock cart manufacturing workshops, Kangeyam draft cattle breeding hinterland, the great weekly cattle market, and its coconut, jaggery and cotton agricultural logistics that kept thousands of freight carts on the Rajakesari Peruvazhi highway.",
        "summary_ta": "பொள்ளாச்சி (அட்சரேகை 10.6600, தீர்க்கரேகை 77.0100), மேற்குத் தமிழ்நாட்டுக் கோயம்புத்தூர் மாவட்டத்தில் ஆனைமலையின் அடிவாரத்திலும் பாலக்காட்டு வணிக வழித்தடத்தின் கிழக்கு முனையிலும் அமைந்த செழிப்பான சந்தை நகரம்; ஆனைமலை மரப் பழுக்கும் களங்கள், பரம்பரை வண்டித் தச்சர் தெருக்கள், மாட்டு வண்டி உற்பத்திப் பட்டறைகள், காங்கேய மாடு வளர்ப்பு உள்நாடு, பெரும் வாராந்திர மாட்டுச் சந்தை, மேலும் ராஜகேசரி பெருவழியில் ஆயிரக்கணக்கான சரக்கு வண்டிகளை ஓடவைத்த தென்னை, வெல்லம், பருத்தி வேளாண் போக்குவரத்துக்காகத் தமிழ் வரலாறு முழுதும் கொங்குநாட்டுத் தச்சுத் தொழிலின் தலைநகராகப் புகழ்பெற்றது.",
        "sources": [
            "Coimbatore District Gazetteer, Markets and Fairs",
            "Imperial Gazetteer of India, Coimbatore District Draught Cattle Notes",
            "Kongu Nadu Historical Geography and Trade Route Surveys"
        ],
        "content": "# Pollachi: Ancient Kongu-Nadu Maattu Vandi & Cartwrighting Haven\n\n**Pollachi** (பொள்ளாச்சி, `lat 10.6600, lng 77.0100`) lies in **Coimbatore district**, where the plains of **Kongu Nadu** run up against the **Anaimalai** hills.\n\n### 1. Gateway Setting\n- The town stands at the **eastern mouth of the Palakkad trade corridor**, the stage on the **Rajakesari Peruvazhi** where carts rested and reloaded before the climb west to Malabar. Hills on one side, black-soil and red-soil farmland on the other.\n\n### 2. Cart Town\n- Pollachi's **timber yards** took logs down from the Anaimalai forests and seasoned them for years; whole streets belonged to **vandi Aasari** carpenter families, with the smith's forge next door for tires and linchpins. Carts built here ran the length of the Kongu highway.\n\n### 3. Cattle and Cargo\n- Its **weekly cattle market** was the largest in southern peninsular India, fed by the **Kangeyam** breeding tract to the east. What the carts carried was grown around the town: **coconut, jaggery, cotton, groundnut and timber** — an agricultural logistics hub that still moves the same crops by lorry today, with the old carts kept for ceremony, temple festivals and the rekla racing tradition.\n"
    },
    {
        "slug": "text-sangam-corpus-perumpanarruppadai-and-porunarattruppadai-on-bullock-caravans",
        "file": "text-sangam-corpus-perumpanarruppadai-and-porunarattruppadai-on-bullock-caravans.md",
        "category": "text",
        "name_en": "Sangam Corpus: Perumpanarruppadai & Porunarattruppadai on Bullock Caravans",
        "name_ta": "சங்க இலக்கியம் - பெரும்பாணாற்றுப்படை மற்றும் பொருநராற்றுப்படையில் வண்டிச் சாத்து பதிவுகள்",
        "era": "Sangam Era",
        "year_start": -300,
        "year_end": 300,
        "thinai": "texts",
        "summary_en": "Evocative classical Tamil verses of the Pathupattu guide-poems, chiefly Perumpanarruppadai and Porunararruppadai, which preserve the earliest detailed literary record of the Tamil bullock cart: white bullocks with gilded and brass-capped horn-tips hauling heavily loaded grain and salt carts whose dry axles creak and groan over rugged stony terrain, caravans halting to rest and unyoke beneath spreading banyan trees, cart-dwelling umanar salt merchants and their families, and the fierce hound dogs that guard the camp at night, together with the Akananuru, Narrinai and Silappadikaram passages on highways, wheel ruts and merchant convoys.",
        "summary_ta": "பத்துப்பாட்டின் ஆற்றுப்படை நூல்களில், சிறப்பாகப் பெரும்பாணாற்றுப்படை மற்றும் பொருநராற்றுப்படையில் பதிவாகியுள்ள தமிழ் மாட்டு வண்டி பற்றிய மிகப் பழைய விரிவான இலக்கியச் சான்றுகள்: பொன் முலாம் பூசிய, பித்தளை அணிந்த கொம்பு நுனிகளுடன் வெண்ணிற எருதுகள் இழுத்துச் சென்ற நிறைந்த தானிய, உப்பு வண்டிகள், கற்பாறை வழியில் கிறீச்சிட்டு முனகிய வறண்ட அச்சுகள், பரந்த ஆலமரத்தின் கீழ் நுகம் விலக்கி இளைப்பாறிய சாத்துகள், வண்டியிலே வாழ்ந்த உமணர் குடும்பங்கள், இரவில் பாளையத்தைக் காத்த கொடிய வேட்டை நாய்கள்; மேலும் அகநானூறு, நற்றிணை, சிலப்பதிகாரத்தில் நெடுஞ்சாலை, வண்டிச் சால், வணிகக் குழு பற்றிய பாடல்கள்.",
        "sources": [
            "Perumpanarruppadai and Porunararruppadai (Pathupattu)",
            "Akananuru and Narrinai Anthologies",
            "Sangam Literature Studies on Trade and Travel"
        ],
        "content": "# Sangam Corpus: Perumpanarruppadai & Porunarattruppadai on Bullock Caravans\n\nThe **aatruppadai** (ஆற்றுப்படை) guide-poems of the **Pathupattu** send a bard along a road — and in doing so leave the earliest close description of the Tamil cart.\n\n### 1. Perumpanarruppadai (*பெரும்பாணாற்றுப்படை*)\n- The poem's road passes the **umanar**, salt merchants whose **carts are their houses**, moving with wives and children, dogs and cooking fires.\n- Its bullocks are **white, strong-humped beasts with gilded or brass-capped horn-tips**, bells at the neck, dragging **grain and salt carts** loaded past the rails; the **dry axle creaks and groans** over stony ground — the sound by which a village knows a caravan is coming.\n- The convoy **unyokes to rest beneath a spreading banyan**, and **fierce hound dogs** keep the night watch against robbers and beasts.\n\n### 2. Porunararruppadai (*பொருநராற்றுப்படை*)\n- Here the road is one of plenty: carts carrying tribute and grain into a patron's court, **wheel ruts cut deep** in the highway, and the hospitality of **wayside halts** where travellers are fed.\n\n### 3. Wider Corpus\n- **Akananuru** and **Narrinai** add the dust cloud of a *saathu* on the horizon, highways through **palai** waste, and the merchant's wife counting days; **Silappadikaram** later shows carts and caravans entering the gates of Madurai and Puhar.\n- Taken together these verses let us date the **spoked, iron-tired, yoke-drawn cart with greased axle** to the early centuries of the Common Era in the Tamil country — a vehicle still recognisable in a Pollachi cart shed two thousand years later.\n"
    }
]


EDGES = [
    [
        "technology-hardwood-spoke-felloe-wheelwrighting-and-iron-tire-shrink-fitting",
        "produces",
        "artifact-solid-and-spoked-wooden-vandi-wheels-axle-linchpins-and-yokes",
        "material_culture",
        "Classical to Modern Era",
        "Hub, spoke, felloe and shrink-fitted iron tire work yields the surviving spoked wheel and chassis artifacts",
        "Museum Collections"
    ],
    [
        "technology-hardwood-spoke-felloe-wheelwrighting-and-iron-tire-shrink-fitting",
        "applies_concept",
        "concept-rotational-friction-bearing-tribology-and-axle-load-distribution",
        "material_culture",
        "Ancient to Modern Era",
        "Red-hot hoop quenching pre-stresses the wheel in radial compression and tall wheels cut rolling resistance",
        "Engineering Analysis"
    ],
    [
        "technology-kangeyam-bullock-draft-yoke-harnessing-and-axle-greasing-physics",
        "applies_concept",
        "concept-rotational-friction-bearing-tribology-and-axle-load-distribution",
        "material_culture",
        "Ancient to Modern Era",
        "Castor-oil greasing of the hub journal and forward centre of gravity govern friction and yoke load share",
        "Engineering Analysis"
    ],
    [
        "technology-kangeyam-bullock-draft-yoke-harnessing-and-axle-greasing-physics",
        "uses_tool",
        "artifact-solid-and-spoked-wooden-vandi-wheels-axle-linchpins-and-yokes",
        "material_culture",
        "Classical to Modern Era",
        "Harnessing depends on the crossbeam yoke, timber axle-beam, hub bushings and hooked iron linchpins",
        "Field Survey"
    ],
    [
        "artifact-arched-bamboo-lattice-vandi-canopies-and-coir-freight-ropes",
        "supplies",
        "concept-sangam-highway-freight-logistics-and-itinerant-vandi-saathu-culture",
        "material_culture",
        "Medieval to Modern Era",
        "Bamboo hoods and coir tie-down ropes made long-haul caravan travel and cargo lashing possible",
        "Ethnographic Record"
    ],
    [
        "concept-kongunadu-trans-ghats-trade-gap-cart-caravans-and-draft-cattle-terroir",
        "supplies",
        "technology-kangeyam-bullock-draft-yoke-harnessing-and-axle-greasing-physics",
        "material_culture",
        "Sangam Era to Modern Era",
        "Korangadu pastures of the Kangeyam tract bred the humped draft bullocks the yoke is carved to fit",
        "Breed Survey"
    ],
    [
        "concept-kongunadu-trans-ghats-trade-gap-cart-caravans-and-draft-cattle-terroir",
        "applies_concept",
        "concept-sangam-highway-freight-logistics-and-itinerant-vandi-saathu-culture",
        "material_culture",
        "Sangam Era to Modern Era",
        "The Palakkad Gap and Rajakesari Peruvazhi channelled the saathu freight convoys across the Ghats",
        "Historical Geography"
    ],
    [
        "institution-pollachi-traditional-vandi-carpenter-guilds-and-cattle-fairs",
        "located_in",
        "place-pollachi-ancient-kongunadu-maattu-vandi-haven",
        "material_culture",
        "Medieval to Modern Era",
        "Aasari cartwright streets, timber seasoning yards and the weekly cattle santhai are based at Pollachi",
        "Gazetteer Records"
    ],
    [
        "institution-pollachi-traditional-vandi-carpenter-guilds-and-cattle-fairs",
        "uses_tool",
        "technology-hardwood-spoke-felloe-wheelwrighting-and-iron-tire-shrink-fitting",
        "material_culture",
        "Medieval to Modern Era",
        "Hereditary Viswakarma wright and smith pairs practised wheelwrighting with clan templates and gauges",
        "Guild Testimony"
    ],
    [
        "text-sangam-corpus-perumpanarruppadai-and-porunarattruppadai-on-bullock-caravans",
        "documents",
        "concept-sangam-highway-freight-logistics-and-itinerant-vandi-saathu-culture",
        "material_culture",
        "Sangam Era",
        "Perumpanarruppadai and Porunararruppadai record umanar salt carts, creaking axles and banyan halts",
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
