#!/usr/bin/env python3
"""
Harvester: Batch 66 Corpus 2 - Varma Maruthuvam, Pressure Point Therapeutics & Traditional Bone-Setting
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
        "slug": "technology-varma-pulli-manipulation-adangal-revival-and-trauma-resuscitation",
        "file": "technology-varma-pulli-manipulation-adangal-revival-and-trauma-resuscitation.md",
        "category": "technology",
        "name_en": "Varma-Pulli Manipulation, Adangal Revival & Trauma Resuscitation Technology",
        "name_ta": "வர்மப் புள்ளி அழுத்தம், அடங்கல் மீட்பு மற்றும் அதிர்ச்சி விழிப்புத் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "Emergency bedside resuscitation craft of the Varma physician: reading the signs of a person collapsed by a blunt blow to a vital point (Varma-Pulli), such as fainting, locked jaw, rolled-up eyes, cold limbs, stalled breathing and limb paresis, then reviving them within the fixed rescue time-limit (Kaala-Pramanam, counted in naazhigai) by applying counter-pressure releases: Adangal Murai (finger-pressure unlocking points), Thattu-Adangal (rhythmic palm tapping on the back, crown and sternum) and Thadavu-Murai (stroking massage along the limbs), restarting breathing and heartbeat before the injury becomes fatal.",
        "summary_ta": "வர்மப் புள்ளியில் அடிபட்டு மயங்கி விழுந்தவரின் அறிகுறிகளான பல் கிட்டுதல், கண் மேல் சொருகுதல், கை கால் குளிர்தல், மூச்சு நிற்றல், உறுப்புச் செயலிழப்பு ஆகியவற்றைக் கண்டறிந்து, ஒவ்வொரு வர்மத்துக்கும் விதிக்கப்பட்ட நாழிகைக் கால அளவுக்குள் (கால பிரமாணம்) அடங்கல் முறை விரல் அழுத்தம், தட்டு அடங்கல் உள்ளங்கைத் தட்டல், தடவு முறை நீவுதல் ஆகியவற்றால் மூச்சையும் இதயத் துடிப்பையும் மீட்டெடுக்கும் அவசர உயிர் மீட்புத் தொழில்நுட்பம்.",
        "sources": [
            "Varma Odi Murivu Saari (Agastya palm-leaf tradition)",
            "Varma Kannadi and Adangal Thiravukol manuscripts, Kanyakumari Asan families",
            "Central Council for Research in Siddha, Varma Therapy Monographs"
        ],
        "content": "# Varma-Pulli Manipulation, Adangal Revival & Trauma Resuscitation Technology\n\nIn Varma Maruthuvam (வர்ம மருத்துவம்) the same knowledge that tells a fighter where a blow is lethal tells the physician how to **reverse** it. The resuscitation craft is a sequence of diagnosis, timed rescue and graded manipulation.\n\n### 1. Diagnosis of Varma Injury (*வர்ம அடி அறிகுறி*)\n- The Asan first identifies which point was struck from the position of the fall and the signs: **locked jaw** (*pal kittal*), **eyes rolled upward**, frothing, cold sweat, loss of pulse at the wrist, stalled breathing, involuntary urination, and sudden **paresis** of a limb or organ.\n- Pulse reading (*Naadi*) distinguishes simple shock from deep injury to a Paduvarmam.\n\n### 2. The Rescue Window (*கால பிரமாணம்*)\n- Each vital point carries a fixed **time limit** within which revival must begin, counted in *naazhigai* (24-minute units): some lethal points allow only 3 to 7 naazhigai, others a day or more. Beyond that window the text declares the injury incurable (*asaadhyam*).\n\n### 3. Adangal Murai (*அடங்கல் முறை*)\n- **Adangal** points are release or unlocking points distinct from the striking points. The physician presses them with the thumb or finger-tip in a set order and depth (measured in *mathirai*, a grain's depth), usually starting at the crown (*Uchi*), the nape and behind the ears, to restart breathing and the heartbeat.\n- **Thattu-Adangal**: rhythmic open-palm or fist tapping on the upper back, crown and sternum to jolt the patient awake.\n- **Thadavu-Murai**: firm stroking massage from the limb extremities toward the trunk with medicated oil, restoring warmth, sensation and muscle tone to the paralysed part.\n\n### 4. After-Care\n- Once revived, the patient is given ginger and pepper decoctions, nasal drops (*nasiyam*), and a course of medicated oil massage and herbal poultices to clear residual pain and stiffness.\n"
    },
    {
        "slug": "technology-traditional-murivu-kattu-bone-setting-bamboo-splinting-and-herbal-poulticing",
        "file": "technology-traditional-murivu-kattu-bone-setting-bamboo-splinting-and-herbal-poulticing.md",
        "category": "technology",
        "name_en": "Traditional Murivu-Kattu Bone-Setting, Bamboo Splinting & Herbal Poulticing Technology",
        "name_ta": "பாரம்பரிய முறிவுக் கட்டு, மூங்கில் பட்டைக் கட்டு மற்றும் மூலிகைப் பத்துப் போடுதல் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "The bone-setter's (Murivu Vaidyar) orthopedic fracture-care procedure: manual traction and reduction of a broken limb back into anatomical alignment, immobilisation of simple and compound fractures with flexible planed bamboo splints (Mungil-Pattai), and wrapping with starched cotton bandages soaked in beaten raw egg-white mixed with ground Pirandai (Cissus quadrangularis), drumstick Murungai bark paste and lime, which sets into a hard cast; the herbal plaster is renewed every few days to speed osteogenesis and callus formation until the bone knits.",
        "summary_ta": "எலும்பு முறிவு வைத்தியர் உடைந்த கை கால்களை இழுத்து எலும்புகளைச் சரியான நிலைக்குப் பொருத்தி, வளையும் மூங்கில் பட்டைகளை வைத்துக் கட்டி, முட்டை வெள்ளைக் கரு, அரைத்த பிரண்டை, முருங்கைப் பட்டை, சுண்ணாம்பு கலந்த பசையில் நனைத்த பருத்தித் துணியால் சுற்றிக் கெட்டியான கட்டு அமைத்து, சில நாட்களுக்கு ஒருமுறை மூலிகைப் பத்தை மாற்றி எலும்பு விரைவாகக் கூடச் செய்யும் முறிவுக் கட்டுத் தொழில்நுட்பம்.",
        "sources": [
            "Varma Odi Murivu Saari (fracture and dislocation sections)",
            "Puttur Kattu and South Indian bone-setter ethnography",
            "Siddha Formulary of India, external applications"
        ],
        "content": "# Traditional Murivu-Kattu Bone-Setting, Bamboo Splinting & Herbal Poulticing Technology\n\n**Murivu-kattu** (முறிவுக் கட்டு, fracture binding) is the village orthopaedics of Tamil Nadu and the Ay country, practised by hereditary bone-setters (*Murivu Vaidyar*, *Kattu Vaidyar*) who often also teach Varma and Silambam.\n\n### 1. Assessment and Reduction (*எலும்பு பொருத்துதல்*)\n- The setter palpates for crepitus, deformity and shortening, distinguishing simple fracture (*murivu*), crack (*odivu*), dislocation (*sulukku / pidippu*) and compound fracture where bone pierces skin.\n- Under oil massage the limb is placed in **traction** by assistants while the setter manipulates the fragments back into line by touch, comparing with the opposite limb.\n\n### 2. Bamboo Splinting (*மூங்கில் பட்டைக் கட்டு*)\n- Thin, flexible **Mungil-Pattai** slats split from mature bamboo are laid lengthwise around the limb over a padding cloth, giving rigid support yet allowing swelling and air.\n\n### 3. Egg-White Herbal Cast (*முட்டைப் பத்து*)\n- Strips of starched cotton are soaked in **beaten raw egg-white** mixed with ground **Pirandai** (Cissus quadrangularis), **Murungai** (Moringa) bark paste, black gram flour and lime, then wound over the splints. The mixture dries into a hard, breathable cast.\n- The poultice is changed every 3 to 7 days; immobilisation lasts 3 to 6 weeks, followed by Murivu Thailam massage and graded movement. Compound wounds are first dressed with turmeric and neem.\n"
    },
    {
        "slug": "artifact-bamboo-fracture-splints-herbal-poultice-cloths-and-varma-pressure-rods",
        "file": "artifact-bamboo-fracture-splints-herbal-poultice-cloths-and-varma-pressure-rods.md",
        "category": "artifact",
        "name_en": "Bamboo Fracture Splints, Herbal Poultice Cloths & Varma Pressure Rods",
        "name_ta": "மூங்கில் முறிவுப் பட்டைகள், மூலிகைப் பத்துத் துணிகள் மற்றும் வர்மக் குச்சிகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "The physical toolkit of the Varma Asan and bone-setter: smooth planed river-bamboo slats shaved and cut to the contours of the forearm, shin and thigh; rolls of unbleached handspun khadi cotton compression bandage and poultice cloths stained with turmeric and herbal pastes; and short turned buffalo-horn or rosewood pressure rods (Varma-Kuchi), blunt-tipped like a pestle, used for pinpoint micro-stimulation of deep fascia and points too deep or tender for the thumb.",
        "summary_ta": "வர்ம ஆசானின் கருவிகள்: முன்கை, கணுக்கால், தொடை வடிவுக்கு ஏற்பச் செதுக்கி வழுவழுப்பாக்கிய ஆற்று மூங்கில் பட்டைகள், மஞ்சள் மற்றும் மூலிகைப் பசை படிந்த வெளுக்காத கைத்தறிக் கதர் கட்டுத் துணிகள், ஆழமான தசைப் படலப் புள்ளிகளைத் துல்லியமாக அழுத்தக் கடைந்த எருமைக் கொம்பு அல்லது ரோஸ்வுட் மரத்தாலான மழுங்கிய முனை வர்மக் குச்சிகள்.",
        "sources": [
            "Field documentation of Kanyakumari Varma Asan kits",
            "Tamil Nadu Government Museum, ethnomedical collection",
            "Varma Kannadi manuscript (instrument references)"
        ],
        "content": "# Bamboo Fracture Splints, Herbal Poultice Cloths & Varma Pressure Rods\n\nA traditional Asan's kit is small enough to carry in a cloth bundle, yet every object is made to a tested pattern.\n\n### 1. River-Bamboo Splints (*மூங்கில் பட்டை*)\n- Cut from mature, straight-grained bamboo grown along the rivers of the Ghats, split into slats 2 to 3 cm wide, **planed smooth** on both faces with a knife and rubbed with oil so they do not splinter.\n- Sets are graded by length for forearm, wrist, shin and thigh, and the ends are shaved to follow the **anatomical contour** of the limb.\n\n### 2. Khadi Bandages and Poultice Cloths (*பத்துத் துணி*)\n- **Unbleached handspun khadi** cotton is preferred: its rough weave holds the egg-white and herb paste and lets the skin breathe. Rolls are torn into long strips for compression and squares for poultices, often permanently yellow-brown from turmeric and Pirandai.\n\n### 3. Varma-Kuchi Pressure Rods (*வர்மக் குச்சி*)\n- Short rods 10 to 15 cm long, **turned on a lathe from buffalo horn or rosewood** (also tamarind heartwood), with one rounded blunt tip and one finer tip.\n- Used for **pinpoint micro-stimulation** of deep fascial points, for points too tender or deep for the thumb, and to save the Asan's fingers during long Thadavu sessions. The polished horn rod is often passed down from teacher to disciple.\n"
    },
    {
        "slug": "artifact-cissus-quadrangularis-pirandai-ointments-and-medicated-murivu-thailam",
        "file": "artifact-cissus-quadrangularis-pirandai-ointments-and-medicated-murivu-thailam.md",
        "category": "artifact",
        "name_en": "Cissus Quadrangularis Pirandai Ointments & Medicated Murivu Thailam",
        "name_ta": "பிரண்டை முறிவு தைலங்கள் மற்றும் மூலிகைக் குழம்புகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Medicated bone-healing oils and ointments of the bone-setter's pharmacy: Murivu Thailam made by slowly cooking gingelly sesame oil with fresh juice of the four-angled vine Pirandai (Cissus quadrangularis), turmeric, shallots, castor root and resinous dammar or Guggulu, boiled until the water evaporates and the residue reaches wax-like consistency (mezhugu padham); rubbed warm over the skin to relieve joint dislocation, tendon sprain, swelling and bone bruise hematoma.",
        "summary_ta": "நாற்கோண வடிவப் பிரண்டைச் சாறு, மஞ்சள், சின்ன வெங்காயம், ஆமணக்கு வேர், குங்கிலியம் ஆகியவற்றை நல்லெண்ணெயில் மெதுவாகக் காய்ச்சி, நீர் வற்றி மெழுகுப் பதம் வந்ததும் வடித்தெடுக்கும் முறிவு தைலமும் மூலிகைக் குழம்பும்; மூட்டு விலகல், சுளுக்கு, வீக்கம், எலும்பு இரத்தக் கட்டு ஆகியவற்றுக்கு வெதுவெதுப்பாகத் தேய்த்துப் பயன்படுத்தப்படுகிறது.",
        "sources": [
            "Siddha Formulary of India, Part I (Thailam preparations)",
            "Agasthiyar Gunavagadam (Pirandai and Kungiliyam verses)",
            "Kanyakumari bone-setter family formularies"
        ],
        "content": "# Cissus Quadrangularis Pirandai Ointments & Medicated Murivu Thailam\n\n**Murivu Thailam** (முறிவு தைலம், fracture oil) is the signature preparation of the Tamil bone-setter, kept in a dark glass or earthen bottle beside every Varma clinic.\n\n### 1. Ingredients\n- Base: cold-pressed **gingelly (sesame) oil**, *nallennai*.\n- **Pirandai** (Cissus quadrangularis), the fleshy four-angled \"bone-setter\" vine, pounded fresh and its juice expressed.\n- **Turmeric** (*manjal*), **shallots** (*chinna vengayam*), **castor root** (*amanakku ver*), and the aromatic resin **Kungiliyam** (dammar of Shorea robusta) or **Guggulu** (Commiphora).\n\n### 2. Thailam Paakam (*தைலப் பாகம்*)\n- Herb juices and a paste of the dry drugs are added to the oil in a wide earthen or brass vessel and boiled on a low fire for many hours, stirring constantly.\n- The cook watches the residue: when the water has fully evaporated and the paste rolls like **wax between the fingers** (*mezhugu padham*), the oil is filtered through cloth.\n\n### 3. Ointments and Use\n- Thickened with beeswax the same preparation becomes a **kuzhambu** or ointment. Applied warm with circular rubbing over **dislocated joints, sprained tendons and bone bruises (hematoma)**, then covered with a poultice cloth.\n"
    },
    {
        "slug": "concept-108-vital-varma-loci-neuro-fascial-junctions-and-pranic-flow-dynamics",
        "file": "concept-108-vital-varma-loci-neuro-fascial-junctions-and-pranic-flow-dynamics.md",
        "category": "concept",
        "name_en": "108 Vital Varma Loci, Neuro-Fascial Junctions & Pranic Flow Dynamics",
        "name_ta": "108 வர்மப் புள்ளிகள், நரம்பு-தசை இணைப்பு மற்றும் பிராண ஆற்றல் இயங்கியல்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "The anatomical classification of the 108 Varma loci into 12 lethal major points (Paduvarmam), whose injury can kill, and 96 minor functional points (Thoduvarmam), injured by touch or lighter impact; correlated with modern anatomy as junctions of neurovascular bundles, peripheral nerve trunks, ligament insertions and myofascial trigger nodes, through which the vital breath Prana Vayu and the ten Vayus flow along the Nadi channels of the body.",
        "summary_ta": "108 வர்மப் புள்ளிகளை, அடிபட்டால் உயிருக்கு ஆபத்தான 12 படுவர்மங்கள், தொட்டாலே பாதிக்கும் 96 தொடுவர்மங்கள் எனப் பகுக்கும் தமிழ் உடற்கூற்று அறிவியல்; இவை நரம்பு-இரத்தக் குழாய்த் தொகுப்புகள், புற நரம்புகள், தசைநார் இணைப்புகள் சந்திக்கும் இடங்களாகும், அவற்றின் வழியே நாடிகளில் பிராண வாயு உள்ளிட்ட தச வாயுக்கள் ஓடுகின்றன.",
        "sources": [
            "Varma Soothiram and Varma Beerangi (Agastya tradition)",
            "T. Kannan Rajaram, Varma Maruthuva Thirattu",
            "Comparative studies of Varma points and peripheral nerve anatomy"
        ],
        "content": "# 108 Vital Varma Loci, Neuro-Fascial Junctions & Pranic Flow Dynamics\n\nThe Varma texts count **108 vital points** (வர்மப் புள்ளிகள்) in the body and divide them by the force needed to injure them.\n\n### 1. Paduvarmam and Thoduvarmam\n- **12 Paduvarmam** (படுவர்மம்): the major, potentially **lethal** points, injured by a heavy strike, e.g. *Thilartha Kaalam* (between the eyebrows), *Kondai Kolli* (crown), *Chumai* and points over the heart, neck and abdomen.\n- **96 Thoduvarmam** (தொடுவர்மம்): **minor functional** points affected by touch, pressure or light impact, producing pain, numbness, weakness or organ dysfunction rather than death.\n- Other schemes add Thattu, Nakku, Nokku and Meitheendal varmam, but the 12 + 96 division is canonical.\n\n### 2. Neuro-Fascial Correlation\n- Mapped onto modern anatomy, most loci lie where **neurovascular bundles** surface or pass over bone, over **peripheral nerve trunks** (ulnar groove, common peroneal nerve at the fibular head), at carotid sinus and vagal sites, at ligament insertions and **myofascial trigger nodes**.\n\n### 3. Pranic Flow\n- In Siddha physiology the points are nodes on the **Nadi** channels where the vital breath **Prana Vayu**, with the other nine of the *Dasa Vayu*, circulates. A blow blocks or scatters this flow; Adangal pressure restores it.\n"
    },
    {
        "slug": "concept-cissus-quadrangularis-anabolic-ketosteroid-osteogenesis-and-collagen-synthesis",
        "file": "concept-cissus-quadrangularis-anabolic-ketosteroid-osteogenesis-and-collagen-synthesis.md",
        "category": "concept",
        "name_en": "Cissus Quadrangularis Anabolic Ketosteroid Osteogenesis & Collagen Synthesis",
        "name_ta": "பிரண்டை கீட்டோஸ்டீராய்டு எலும்பு வளர்ச்சி மற்றும் கொலாஜன் உருவாக்கம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "The pharmacology of Pirandai (Cissus quadrangularis, Asthisamhrita, the bone-joiner): its stems contain anabolic phytogenic ketosteroids, beta-sitosterol, flavonoids such as quercetin, vitamin C and calcium and phosphorus salts that stimulate osteoblast proliferation, raise alkaline phosphatase activity and bone mineralisation, and accelerate type-I collagen cross-linking in the fracture callus, which animal and clinical studies report shortens bone union time to roughly half.",
        "summary_ta": "எலும்பு ஒட்டி எனப்படும் பிரண்டையில் உள்ள தாவர அனபோலிக் கீட்டோஸ்டீராய்டுகள், பீட்டா சிட்டோஸ்டீரால், குவர்செட்டின், வைட்டமின் சி, கால்சியம் பாஸ்பேட் உப்புகள் எலும்பு உருவாக்கும் ஆஸ்டியோபிளாஸ்ட் செல்களைப் பெருக்கி, ஆல்கலைன் பாஸ்பட்டேஸ் செயல்பாட்டை உயர்த்தி, முதல் வகைக் கொலாஜன் இணைப்பை விரைவுபடுத்தி, எலும்பு கூடும் காலத்தைப் பாதியாகக் குறைக்கும் உயிர்வேதியியல் செயல்முறை.",
        "sources": [
            "Udupa and Prasad, Indian Journal of Medical Research (Cissus quadrangularis fracture healing studies)",
            "Chopra, Indigenous Drugs of India",
            "Siddha Materia Medica (Gunapadam Mooligai)"
        ],
        "content": "# Cissus Quadrangularis Anabolic Ketosteroid Osteogenesis & Collagen Synthesis\n\n**Pirandai** (பிரண்டை, Cissus quadrangularis), called *Asthisamhrita* (\"that which joins bone\") in Sanskrit and *Vajravalli* in Siddha, is the most studied bone-healing herb of South Asia.\n\n### 1. Phytochemistry\n- Fleshy quadrangular stems are rich in **phytogenic anabolic ketosteroids** (3-ketosteroid compounds), **beta-sitosterol**, the triterpenes **friedelin** and alpha-amyrin, flavonoids **quercetin** and resveratrol, **vitamin C** (ascorbic acid), carotene, and **calcium and phosphorus** salts.\n\n### 2. Osteogenic Action\n- The ketosteroids act like non-androgenic anabolic agents, stimulating **osteoblast proliferation** and differentiation; extracts raise **alkaline phosphatase (ALP)** activity, the marker of active mineralisation, and increase calcium and phosphate uptake into the callus.\n- Vitamin C and the flavonoids promote **type-I collagen** synthesis and cross-linking, giving the soft callus tensile strength before it calcifies.\n\n### 3. Healing Time\n- In the classic rat and dog fracture studies of the 1960s, and later clinical trials on mandibular and long-bone fractures, Cissus-treated groups showed **union in about half the normal time**, with reduced pain and swelling, confirming the empirical use of Pirandai in bone-setters' casts and oils.\n"
    },
    {
        "slug": "concept-sangam-warrior-rehabilitation-and-martial-trauma-healing-epistemology",
        "file": "concept-sangam-warrior-rehabilitation-and-martial-trauma-healing-epistemology.md",
        "category": "concept",
        "name_en": "Sangam Warrior Rehabilitation & Martial Trauma Healing Epistemology",
        "name_ta": "சங்க கால போர்வீரர் காய மீட்பு மற்றும் போர்க் காயம் ஆற்றுதல் மரபு",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "palai",
        "summary_en": "The Sangam-age ethic and practice of healing battlefield wounds: Purananuru and Pathitruppathu verses describe surgeons stitching sword-gashed chests of heroes with needle and white silk thread, women guarding wounded warriors with neem leaves (veppilai) and white mustard smoke against evil, and cuts dressed with neem and turmeric paste; this war-surgery knowledge of the Maravar and hero-stone culture later settled into the village bone-setting, wound-care and neurological healing tradition.",
        "summary_ta": "புறநானூறு, பதிற்றுப்பத்து பாடல்களில் வாளால் கிழிந்த வீரர்களின் மார்பை ஊசியும் வெண்பட்டு நூலும் கொண்டு தைத்தல், புண்பட்ட வீரனைக் காக்க வேப்பிலை செருகி வெண்சிறுகடுகு புகைத்தல், வேம்பு மஞ்சள் பூசிப் புண்ணை ஆற்றுதல் போன்ற போர்க்கள மருத்துவ மரபு, பின்னர் ஊர்ப்புற எலும்பு முறிவு வைத்தியமும் நரம்பு மருத்துவமும் ஆக வளர்ந்த வரலாறு.",
        "sources": [
            "Purananuru 281, 296 (Thoduvizh Kaanchi: guarding the wounded warrior)",
            "Pathitruppathu 42 (needle-stitched wounds)",
            "Tolkappiyam, Purathinaiyiyal"
        ],
        "content": "# Sangam Warrior Rehabilitation & Martial Trauma Healing Epistemology\n\nTamil trauma medicine was born on the battlefield. The Puram poems of war (Vetchi, Vanji, Thumbai) record not only death but **the care of the wounded**.\n\n### 1. Battlefield Surgery\n- **Pathitruppathu 42** compares the scars on a warrior's chest to the track of a needle drawn by a tailor, the **sword wound stitched with needle and white silk thread**, an image of wound suturing two thousand years ago.\n- Wounds were washed and coated with **neem (veppilai) and turmeric** paste; arrowheads were extracted and the cavity packed with herbs.\n\n### 2. Guarding the Wounded (*தொடுவிழ் காஞ்சி*)\n- **Purananuru 281 and 296** describe the women of the house hanging **neem leaves** at the doorway, burning **white mustard** and aromatic resin, singing and playing the *yazh* to keep away demons and infection while the hero lies wounded: rest, smoke disinfection and isolation as therapy.\n\n### 3. From War to Village Healing\n- The **Maravar**, Kallar and Ay hill warriors who trained in Kalari, Silambam and Varma carried these skills home. Over centuries the knowledge of reviving the stunned, setting broken limbs and dressing wounds became a **domestic healing tradition**, bone-setting, oil massage and nerve therapy, taught by the same Asans who taught fighting.\n"
    },
    {
        "slug": "institution-kanyakumari-ay-velir-varma-kalari-academies-and-traditional-asans",
        "file": "institution-kanyakumari-ay-velir-varma-kalari-academies-and-traditional-asans.md",
        "category": "institution",
        "name_en": "Kanyakumari Ay-Velir Varma Kalari Academies & Traditional Asans",
        "name_ta": "கன்னியாகுமரி ஆய்-வேளிர் வர்மக் களரிப் பள்ளிகள் மற்றும் பாரம்பரிய ஆசான்கள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "Hereditary schools of Varma Asans and Vaidya-Kalaris in the Ay kingdom foothills of Kanyakumari district and southern Travancore (Thuckalay, Marthandam, Kulasekharam, Nagercoil): physician-martial artist families who keep secret palm-leaf manuscripts, teach Adimurai, Silambam and Varma healing through a Guru-Kula master-disciple apprenticeship of years of service and oath, and run village clinics for fractures and Varma injuries.",
        "summary_ta": "கன்னியாகுமரி மாவட்டம் மற்றும் தென் திருவிதாங்கூரின் ஆய் நாட்டு மலையடிவாரங்களில் (தக்கலை, மார்த்தாண்டம், குலசேகரம், நாகர்கோவில்) பரம்பரையாக வர்மம், அடிமுறை, சிலம்பம், எலும்பு முறிவு வைத்தியம் கற்பிக்கும் ஆசான் குடும்பங்களின் களரிகள்; ரகசிய ஓலைச்சுவடிகளைக் காத்து, குருகுல முறையில் சீடர்களுக்கு உறுதிமொழியுடன் பல ஆண்டுகள் பயிற்சி அளிக்கின்றன.",
        "sources": [
            "Travancore State Manual (Nagam Aiya, 1906)",
            "Zarrilli, When the Body Becomes All Eyes (Kalarippayattu and Varma)",
            "Kanyakumari District Gazetteer"
        ],
        "content": "# Kanyakumari Ay-Velir Varma Kalari Academies & Traditional Asans\n\nThe Varma tradition survived not in universities but in **families and kalaris** of the far south, in the old **Ay** chiefdom (one of the Velir houses of the Sangam age) that later formed southern Travancore.\n\n### 1. The Asan and the Kalari\n- An **Asan** (ஆசான்) is at once martial teacher and physician. His **kalari** is an earthen training ground and a clinic, where Adimurai, Silambam and Varma are taught in the morning and fractures and Varma injuries treated in the afternoon.\n- Centres cluster around **Thuckalay, Marthandam, Kulasekharam, Nagercoil, Kanyakumari and the Agastheeswaram taluk**.\n\n### 2. Guru-Kula Transmission\n- Students serve the Asan for years before the inner knowledge of the **lethal points and Adangal releases** is revealed, and take an oath never to misuse it. Teaching is oral, through mnemonic verses, and demonstration on the teacher's body.\n- **Palm-leaf manuscripts** (*olai chuvadi*) are family property, read aloud and copied but rarely shown; many were deliberately written in cryptic language (*paribhashai*).\n\n### 3. Modern Continuity\n- Today these lineages run registered Varma and bone-setting clinics, and the Government Siddha Medical College at Palayamkottai and Kanyakumari institutes have documented their methods.\n"
    },
    {
        "slug": "place-kanyakumari-ancient-ay-country-varma-maruthuvam-and-martial-haven",
        "file": "place-kanyakumari-ancient-ay-country-varma-maruthuvam-and-martial-haven.md",
        "category": "place",
        "name_en": "Kanyakumari: Ancient Ay Country Varma Maruthuvam & Martial Haven",
        "name_ta": "கன்னியாகுமரி - பண்டைய ஆய் நாட்டு வர்ம மருத்துவம் மற்றும் களரித் தளம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "lat": 8.0883,
        "lng": 77.5385,
        "summary_en": "Kanyakumari (lat 8.0883, lng 77.5385), the southern tip of the subcontinent where the Western Ghats end at the Marunthuvazh Malai medicine-herb hill near Agastheeswaram and Pothigai foothills, revered as the land where Sage Agastya revealed Siddha medicine; the old Ay country of the Velir chieftains, it remains the unbroken heartland of Varma healing, bone-setting and Kalari martial arts.",
        "summary_ta": "மேற்குத் தொடர்ச்சி மலை முடியும் இந்தியத் தீபகற்பத்தின் தென்முனை கன்னியாகுமரி (அகலாங்கு 8.0883, நெட்டாங்கு 77.5385); அகஸ்தீஸ்வரம் அருகே மூலிகைகள் நிறைந்த மருந்துவாழ் மலை, பொதிகை மலையடிவாரம் ஆகியவை அகத்திய முனிவர் சித்த மருத்துவத்தை அருளிய இடமாகப் போற்றப்படுகின்றன; பண்டைய ஆய் வேளிர் நாடான இது இன்றும் வர்ம மருத்துவம், எலும்பு முறிவு வைத்தியம், களரிக் கலையின் மையமாக விளங்குகிறது.",
        "sources": [
            "Purananuru (Ay Andiran verses)",
            "Kanyakumari District Gazetteer",
            "Travancore Archaeological Series"
        ],
        "content": "# Kanyakumari: Ancient Ay Country Varma Maruthuvam & Martial Haven\n\n**Coordinates:** lat 8.0883, lng 77.5385\n\n### 1. Land's End of the Ghats\n- At Kanyakumari the **Western Ghats** make their last rise before the meeting of three seas. The isolated hill **Marunthuvazh Malai** (மருந்துவாழ் மலை, \"hill where medicines live\") near **Agastheeswaram** is said in legend to be a fragment of the Sanjeevi hill dropped by Hanuman, and is famous for medicinal herbs.\n- Northward lie the **Pothigai** (Agastyamalai) ranges, the mythic seat of **Sage Agastya**, first teacher of Tamil grammar and of Siddha medicine and Varma.\n\n### 2. The Ay Country\n- In the Sangam age this was the domain of the **Ay** chieftains (Ay Andiran, praised in Purananuru), a Velir house of hill and coast that later merged into Venad and Travancore.\n\n### 3. Living Epicentre\n- The villages of Agastheeswaram, Thovalai, Kalkulam and Vilavancode taluks still hold the densest concentration of **Varma Asans, bone-setters and Kalari** schools in India. Fracture clinics using bamboo splints and Murivu Thailam stand alongside Silambam and Adimurai training grounds.\n"
    },
    {
        "slug": "text-agastya-varma-classics-varma-odi-murivu-saari-and-beerangi",
        "file": "text-agastya-varma-classics-varma-odi-murivu-saari-and-beerangi.md",
        "category": "text",
        "name_en": "Agastya Varma Classics: Varma Odi Murivu Saari & Varma Beerangi",
        "name_ta": "அகத்தியர் வர்ம நூல்கள் - வர்ம ஒடிவு முறிவு சாரி மற்றும் வர்ம பீரங்கி",
        "era": "Post-Sangam to Medieval Era",
        "year_start": 300,
        "year_end": 1500,
        "thinai": "kurinji",
        "summary_en": "The canonical palm-leaf Varma texts attributed to Sage Agastya, especially Varma Odi Murivu Saari (on cracks, fractures and dislocations) and Varma Beerangi (the 'cannon' of Varma points), in Tamil verse: they give the exact location of each point measured in finger-widths (viral alavu), the depth and direction of strike, the symptoms of injury, the time limit for revival, the Adangal release points, and herbal recipes for oils, poultices and internal medicines.",
        "summary_ta": "அகத்திய முனிவர் இயற்றியதாகக் கருதப்படும் வர்ம ஒடிவு முறிவு சாரி, வர்ம பீரங்கி போன்ற ஓலைச்சுவடி நூல்கள்; ஒவ்வொரு வர்மப் புள்ளியின் இருப்பிடம் விரல் அளவில், அடியின் ஆழம், திசை, அறிகுறிகள், உயிர் மீட்புக்கான கால எல்லை, அடங்கல் புள்ளிகள், தைலம் பத்து மருந்துகளின் செய்முறைகளைப் பாடல்களாக விளக்குகின்றன.",
        "sources": [
            "Varma Odi Murivu Saari 1500 (palm-leaf, GOML Chennai)",
            "Varma Beerangi Thiravukol",
            "Tamil University Thanjavur, Siddha manuscript catalogue"
        ],
        "content": "# Agastya Varma Classics: Varma Odi Murivu Saari & Varma Beerangi\n\nThe Varma corpus is a large family of Tamil verse texts on palm leaf, nearly all ascribed to **Agastya** (அகத்தியர்), with titles that number their verses: Varma Odi Murivu Saari 1500, Varma Beerangi 100, Varma Soothiram, Varma Kannadi, Varma Kaandam.\n\n### 1. Varma Odi Murivu Saari\n- Literally \"the essence of cracks (*odivu*) and fractures (*murivu*) in Varma\": it describes each bone fracture and dislocation, the methods of reduction, splinting and bandaging, and the oils and poultices to apply.\n\n### 2. Varma Beerangi\n- \"The cannon of Varma\": a compact, powerful verse manual locating the points by **finger-width measurements** (*viral alavu*) from bony landmarks, the **depth** (*mathirai*) and direction of the blow, the resulting **symptoms**, the **time limit** for revival, and the matching **Adangal** release.\n\n### 3. Textual Character\n- Written in cryptic *paribhashai* language so that only an initiated disciple could decode them; preserved in Asan families of Kanyakumari and in the Government Oriental Manuscripts Library, Chennai. Dated by language to the medieval period, though drawing on older oral tradition.\n"
    }
]

EDGES = [
    [
        "technology-varma-pulli-manipulation-adangal-revival-and-trauma-resuscitation",
        "applies_concept",
        "concept-108-vital-varma-loci-neuro-fascial-junctions-and-pranic-flow-dynamics",
        "material_culture",
        "Sangam Era to Modern Era",
        "Adangal revival presses release points mapped on the 12 Paduvarmam and 96 Thoduvarmam scheme",
        "Medical Ethnography"
    ],
    [
        "technology-varma-pulli-manipulation-adangal-revival-and-trauma-resuscitation",
        "utilizes",
        "artifact-bamboo-fracture-splints-herbal-poultice-cloths-and-varma-pressure-rods",
        "material_culture",
        "Sangam Era to Modern Era",
        "Horn and rosewood Varma-Kuchi rods stimulate deep fascial points during Thadavu and Adangal sessions",
        "Craft Observation"
    ],
    [
        "technology-traditional-murivu-kattu-bone-setting-bamboo-splinting-and-herbal-poulticing",
        "utilizes",
        "artifact-bamboo-fracture-splints-herbal-poultice-cloths-and-varma-pressure-rods",
        "material_culture",
        "Sangam Era to Modern Era",
        "Planed river-bamboo slats and khadi bandages form the splint and egg-white cast",
        "Craft Observation"
    ],
    [
        "technology-traditional-murivu-kattu-bone-setting-bamboo-splinting-and-herbal-poulticing",
        "utilizes",
        "artifact-cissus-quadrangularis-pirandai-ointments-and-medicated-murivu-thailam",
        "material_culture",
        "Sangam Era to Modern Era",
        "Murivu Thailam massage follows splint removal to restore joint movement",
        "Clinical Practice"
    ],
    [
        "artifact-cissus-quadrangularis-pirandai-ointments-and-medicated-murivu-thailam",
        "embodies",
        "concept-cissus-quadrangularis-anabolic-ketosteroid-osteogenesis-and-collagen-synthesis",
        "material_culture",
        "Sangam Era to Modern Era",
        "Pirandai ketosteroids and calcium salts in the oil support osteoblast activity and callus formation",
        "Pharmacological Studies"
    ],
    [
        "concept-sangam-warrior-rehabilitation-and-martial-trauma-healing-epistemology",
        "evolves_into",
        "technology-traditional-murivu-kattu-bone-setting-bamboo-splinting-and-herbal-poulticing",
        "material_culture",
        "Sangam Era to Modern Era",
        "Battlefield wound stitching and neem-turmeric dressing matured into village bone-setting",
        "Literary Analysis"
    ],
    [
        "institution-kanyakumari-ay-velir-varma-kalari-academies-and-traditional-asans",
        "operates_in",
        "place-kanyakumari-ancient-ay-country-varma-maruthuvam-and-martial-haven",
        "material_culture",
        "Sangam Era to Modern Era",
        "Asan kalaris cluster in Agastheeswaram, Thuckalay and Marthandam of the old Ay country",
        "Historical Geography"
    ],
    [
        "institution-kanyakumari-ay-velir-varma-kalari-academies-and-traditional-asans",
        "preserves",
        "text-agastya-varma-classics-varma-odi-murivu-saari-and-beerangi",
        "material_culture",
        "Post-Sangam to Modern Era",
        "Asan families guard and copy the Varma Odi Murivu Saari and Varma Beerangi palm leaves",
        "Manuscript Survey"
    ],
    [
        "text-agastya-varma-classics-varma-odi-murivu-saari-and-beerangi",
        "documents",
        "technology-varma-pulli-manipulation-adangal-revival-and-trauma-resuscitation",
        "material_culture",
        "Post-Sangam to Medieval Era",
        "Verses give point locations, strike depth, symptoms, revival time limits and Adangal releases",
        "Textual Analysis"
    ],
    [
        "place-kanyakumari-ancient-ay-country-varma-maruthuvam-and-martial-haven",
        "cultivates",
        "technology-traditional-murivu-kattu-bone-setting-bamboo-splinting-and-herbal-poulticing",
        "material_culture",
        "Sangam Era to Modern Era",
        "Kanyakumari villages sustain fracture clinics with bamboo splints and Murivu Thailam",
        "Geographical Survey"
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
        props = {"category": d["category"], "canonical_file": d["file"]}
        if "lat" in d:
            props["lat"] = d["lat"]
            props["lng"] = d["lng"]
        props = json.dumps(props)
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
