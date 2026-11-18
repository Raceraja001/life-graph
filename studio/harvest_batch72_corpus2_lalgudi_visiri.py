#!/usr/bin/env python3
"""
Harvester: Batch 72 Corpus 2 - Ancient Tamil Palm Leaf Fan Panai Visiri & Handloom Bamboo Splint Weaving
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
        "slug": "technology-palmyra-frond-segmentation-circular-trimming-and-bamboo-splint-pinning",
        "file": "technology-palmyra-frond-segmentation-circular-trimming-and-bamboo-splint-pinning.md",
        "category": "technology",
        "name_en": "Circular Palmyra Frond Trimming, Border Cloth Binding & Split-Bamboo Radial Pinning",
        "name_ta": "வட்ட வடிவ பனை ஓலை சீவுதல், துணி ஓரக்கட்டு மற்றும் மூங்கில் பிளாச்சு ஆப்பு செருகும் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Lalgudi preparation of the rigid circular hand fan blank, a trimming-and-pinning craft rather than a boiling-and-pleating one: the half-opened palmyra fan frond is cut from the crown at first light, its segments shade-wilted two days on a rope line in the cattle shed and then limbered in cold tamarind water, never a turmeric cauldron, so the lamina keeps a pale sage green and does not go brittle at the fold; the fanner lays the opened frond on a portia wood trimming block, scribes a true circle with a pivoted thread-and-stylus compass pegged at the petiole knuckle, and cuts the disc free with a crescent chisel so every segment tip ends on one radius, which is what gives the vatta visiri blank its unbroken rim; eighteen to twenty-four split bamboo splints are then driven inward as radial pins through the folded segment valleys, each splint seated in the groove of a midrib so the loose segments lock into a single stiff plate that will not gape when swung; and the raw edge is bound with a doubled calico border strip, the oram kattu, hemmed down in a running saddle stitch of palmyra naar and sized with a thin rice-starch kanji wash that shrinks the cloth drum-tight as it dries.",
        "summary_ta": "லால்குடியில் வட்டக் கைவிசிறியின் அடித்தளத் தட்டைத் தயாரிக்கும் முறை - இது கொதிக்கவைத்து மடிக்கும் முறை அன்று, சீவி ஆப்பு செருகும் முறை: பாதி விரிந்த பனை ஓலை மட்டை விடியற்காலையில் மரத்தின் உச்சியிலிருந்து அறுக்கப்பட்டு, அதன் ஓலைப் பிரிவுகள் தொழுவத்தில் கயிற்றில் இரண்டு நாள் நிழலில் வாட்டப்பட்டு, பின் மஞ்சள் கொப்பரையில் அன்றி குளிர்ந்த புளித் தண்ணீரில் பதமாக்கப்படுகின்றன; இதனால் ஓலை வெளிரிய பசுமையைத் தக்கவைத்து மடிப்பில் உடையாமல் இருக்கிறது; பின் விரித்த ஓலையை பூவரச மரத் தச்சுப் பலகையில் வைத்து, மட்டையின் கணுவில் முளைநட்டு நூல்-எழுத்தாணி கவராயத்தால் செம்மையான வட்டம் வரைந்து, பிறைவடிவ உளியால் தட்டை வெட்டி எடுப்பதால் ஒவ்வோர் ஓலை நுனியும் ஒரே ஆரத்தில் முடிந்து வட்ட விசிறிக்கு அறுபடாத விளிம்பு கிடைக்கிறது; பின் பதினெட்டு முதல் இருபத்துநான்கு பிளந்த மூங்கில் பிளாச்சுகள் மடிந்த ஓலைப் பள்ளங்களின் வழியே விளிம்பிலிருந்து மையம் நோக்கி ஆர ஆப்புகளாகச் செருகப்பட்டு, ஒவ்வொன்றும் நடுநரம்புப் பள்ளத்தில் அமர்வதால் தனித்தனி ஓலைகள் ஒரே இறுகிய தட்டாகப் பிணைகின்றன; இறுதியில் வெட்டிய விளிம்பு இரட்டிப்பு பருத்தித் துணி ஓரக்கட்டால் சுற்றப்பட்டு, பனை நாரால் ஓடும் தையலில் தைக்கப்பட்டு, உலரும்போது துணியை இழுத்து இறுக்கும் மெல்லிய அரிசிக் கஞ்சிப் பூச்சால் பதப்படுத்தப்படுகிறது.",
        "sources": [
            "Trichinopoly District Gazetteer (Hemingway, 1907)",
            "Tamil Nadu Palm Products Development Board, Leaf Craft Processing Manual",
            "Oral Testimony of Lalgudi Vatta Visiri Trimmers and Splint Pinners"
        ],
        "content": "# Circular Palmyra Frond Trimming, Border Cloth Binding & Split-Bamboo Radial Pinning\n\nThe Lalgudi fan blank is **trimmed and pinned, not boiled and pleated** — a stiff plate is wanted, not a folding ribbon.\n\n### 1. Shade-Wilting and Cold Tamarind Limbering (*புளித் தண்ணீர் பதம்*)\n- The **half-opened fan frond** is cut from the crown at **first light** and **shade-wilted two days** on a rope line in the cattle shed.\n- It is then **limbered in cold tamarind water** — **never a turmeric cauldron** — so the lamina keeps a **pale sage green** and will not go **brittle at the fold**.\n\n### 2. The Thread-and-Stylus Compass Circle (*கவராய வட்டம்*)\n- The frond is opened on a **portia wood trimming block**; a **pivoted thread-and-stylus compass** is **pegged at the petiole knuckle** and a **true circle** scribed.\n- A **crescent chisel** cuts the disc free so **every segment tip ends on one radius** — the source of the *vatta visiri*'s **unbroken rim**.\n\n### 3. Radial Splint Pinning (*மூங்கில் ஆப்பு செருகல்*)\n- **Eighteen to twenty-four split bamboo splints** are driven **inward from rim to centre** through the **folded segment valleys**.\n- Each splint **seats in the groove of a midrib**, locking the loose segments into **one stiff plate that will not gape** when the fan is swung.\n\n### 4. The Oram Kattu Border Hem (*ஓரக்கட்டு*)\n- The raw edge takes a **doubled calico border strip**, the *oram kattu*, hemmed with a **running saddle stitch of palmyra naar**.\n- A thin **rice-starch kanji wash** sizes the hem and **shrinks the cloth drum-tight** as it dries.\n"
    },
    {
        "slug": "technology-intricate-colored-palm-leaf-folding-and-swiveling-visiri-assembly",
        "file": "technology-intricate-colored-palm-leaf-folding-and-swiveling-visiri-assembly.md",
        "category": "technology",
        "name_en": "Dyed Strip Lattice Weaving, Swiveling Pivot Jointing & Folding Palm Fan Assembly",
        "name_ta": "வண்ண ஓலை வரி பின்னல், சுழலும் மைய அச்சு பொருத்துதல் மற்றும் மடி விசிறி கட்டும் நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The decorated and articulated stage of Lalgudi fan making, where a plain pinned disc becomes a coloured lattice on a working joint: bleached strips are steeped in three cold dye vats of indigo blue, catechu brown and lac red, wrung and shade-dried so the colour sets without bleeding, then interlaced over the pinned blank in a two-over-two twill check whose offset courses throw up the chevron, diamond and concentric ring bands that name each pattern in the bazaar; the two leaf plates are next jointed at the hub with a turned brass pivot rivet passed through a teak ferrule and peened over a cup washer so the plate turns under thumb pressure yet holds any angle by friction alone, giving the swiveling fan its hundred-and-eighty-degree sweep from closed baton to open disc; and the folding madi visiri is assembled from eighteen separately pinned leaf gores radiating off that same rivet, their outer corners tied to a naar guide cord so a single scissor action opens all gores together and a thread-stop detent catches them at full span.",
        "summary_ta": "லால்குடி விசிறித் தொழிலின் அலங்காரமும் இயங்கும் பொருத்தும் நிலை - வெறும் ஆப்புத் தட்டு இங்கே வண்ணப் பின்னலாகவும் இயங்கும் மூட்டாகவும் மாறுகிறது: வெளுத்த ஓலை இழைகள் கருநீலம், கருங்காலிப் பழுப்பு, அரக்குச் சிவப்பு எனும் மூன்று குளிர்ந்த சாயத் தொட்டிகளில் ஊறி, பிழிந்து நிழலில் உலர்த்தப்படுவதால் நிறம் கசியாமல் பிடிக்கிறது; பின் அவை ஆப்பிட்ட தட்டின்மேல் இரண்டுக்கு இரண்டு முறுக்குக் கட்டப் பின்னலில் ஊடுபாவாக நெய்யப்பட்டு, வரிசைகள் இடம் மாறுவதால் சந்தையில் பெயர் பெற்ற கொடிவரி, சதுரக் கண்ணி, வட்டவளைய வடிவங்கள் எழுகின்றன; அடுத்து இரு ஓலைத் தட்டுகள் மையத்தில் தேக்கு வளையத்தின் வழியே செலுத்தப்பட்ட திருகிய பித்தளை அச்சு ஆணியால் இணைக்கப்பட்டு, கிண்ணத் தகட்டின்மேல் தட்டி அடைக்கப்படுவதால், கட்டைவிரல் அழுத்தத்தில் தட்டு சுழன்று உராய்வினால் எந்தக் கோணத்திலும் நிற்கிறது - மூடிய தடியிலிருந்து விரிந்த வட்டம் வரை நூற்றெண்பது பாகைச் சுழற்சி இதுவே; மடி விசிறி அதே ஆணியிலிருந்து விரியும் பதினெட்டு தனித்தனி ஓலை அடுக்குகளால் கட்டப்பட்டு, அவற்றின் வெளி மூலைகள் நார் வழிக் கயிற்றில் கட்டப்படுவதால் ஒரே கத்திரி அசைவில் எல்லா அடுக்குகளும் ஒருங்கே விரிந்து, நூல் தடுப்புப் பிடிப்பு அவற்றை முழு விரிவில் நிறுத்துகிறது.",
        "sources": [
            "Census of India, Monograph on Tamil Leaf and Cane Industries",
            "Trichinopoly District Gazetteer (Hemingway, 1907)",
            "Oral Testimony of Lalgudi Dyed Lattice Weavers and Pivot Rivet Setters"
        ],
        "content": "# Dyed Strip Lattice Weaving, Swiveling Pivot Jointing & Folding Palm Fan Assembly\n\nThe pinned disc is only a blank. **Colour, a joint and a cord** turn it into the fan the bazaar names and prices.\n\n### 1. Three Cold Dye Vats (*சாயத் தொட்டி*)\n- Bleached strips are steeped in **indigo blue, catechu brown and lac red** — **cold vats**, then **wrung and shade-dried** so colour **sets without bleeding** into the next course.\n\n### 2. The Two-Over-Two Twill Check (*முறுக்குக் கட்டப் பின்னல்*)\n- Strips are interlaced over the pinned blank in a **two-over-two twill check**; **offset courses** throw up the **chevron, diamond and concentric ring bands** that give each pattern its market name.\n\n### 3. The Brass Pivot Rivet Joint (*பித்தளை அச்சு ஆணி*)\n- Two leaf plates are jointed at the hub by a **turned brass pivot rivet** through a **teak ferrule**, **peened over a cup washer**.\n- The plate **turns under thumb pressure** yet **holds any angle by friction alone** — a **one-hundred-and-eighty-degree sweep** from **closed baton to open disc**.\n\n### 4. The Folding Madi Visiri (*மடி விசிறி*)\n- **Eighteen separately pinned leaf gores** radiate off that same rivet, outer corners **tied to a naar guide cord**.\n- One **scissor action opens every gore together**, and a **thread-stop detent** catches them at **full span**.\n"
    },
    {
        "slug": "artifact-traditional-circular-hand-cranked-and-swiveling-panai-visiri-fans",
        "file": "artifact-traditional-circular-hand-cranked-and-swiveling-panai-visiri-fans.md",
        "category": "artifact",
        "name_en": "Traditional Circular Hand Fans, Swiveling Wooden-Handled Visiri & Royal Punkah Blades",
        "name_ta": "பாரம்பரிய வட்டக் கைவிசிறிகள், சுழல் கைப்பிடி விசிறிகள் மற்றும் அரச பெரு விசிறித் தட்டுகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The finished Lalgudi fan range, graded by span, by joint and by who swings it: the plain vatta kai visiri of one span, a pinned and cloth-bordered leaf disc on a stub haft, sold by the dozen for kitchen hearth and summer verandah; the swiveling wooden-handled visiri whose brass-riveted plate folds down along the teak handle into a baton for the waistband and opens with one thumb push, the travelling fan of the cart road and the market walk; the broad two-hand pankha fan of three to four spans, gripped by both wrists to drive the winnowing floor breeze and to blow up a cooking fire; the hand-cranked geared pedestal fan of the late workshops, a leaf-bladed rotor spun by a crank and gut belt to cool a weaving shed; and the great royal punkah blade, a rectangular leaf-and-cloth slab hung on ceiling cords with a frilled calico valance, pulled on a long rope by a punkah puller seated outside the hall so the breeze crossed the room without the servant in it.",
        "summary_ta": "லால்குடி விசிறி வரிசை அதன் அளவு, மூட்டு மற்றும் வீசுபவரால் வகைப்படுகிறது: ஒரு சாண் அளவுள்ள எளிய வட்டக் கைவிசிறி - ஆப்பிட்டு துணி ஓரம் கட்டிய ஓலைத் தட்டு, குறுங்கைப்பிடியுடன், சமையல் அடுப்புக்கும் கோடைத் திண்ணைக்கும் டஜன் கணக்கில் விற்பனை; சுழல் மரக் கைப்பிடி விசிறி - பித்தளை ஆணியிட்ட தட்டு தேக்குக் கைப்பிடியோடு மடிந்து இடுப்புக் கச்சையில் தடியாகச் செருகப்பட்டு, ஒரு கட்டைவிரல் அழுத்தத்தில் விரியும் பயணிகளின் விசிறி; மூன்று நான்கு சாண் அகலமுள்ள இரு கை பங்கா விசிறி - இரு மணிக்கட்டுகளால் பிடித்து களத்துமேட்டுக் காற்றை எழுப்பவும் அடுப்பை ஊதவும் பயன்படுவது; பின்னாளைய பட்டறைகளின் கைச்சுழல் பல்சக்கர விசிறி - கைப்பிடியும் தோல் வார்ப் பட்டையும் சுழற்றும் ஓலைத் தட்டு சுழலி, நெசவுக் கொட்டகையைக் குளிர்விக்கப் பயன்பட்டது; மற்றும் அரச பெரு விசிறித் தட்டு - கூரைக் கயிறுகளில் தொங்கும் செவ்வக ஓலை-துணிப் பலகை, சுற்றிலும் சுருக்கிய பருத்தித் தொங்கல், கூடத்திற்கு வெளியே அமர்ந்த இழுப்பாளன் நீண்ட கயிற்றால் இழுக்க, பணியாளன் அறையினுள் இன்றியே தென்றல் அறையைக் கடந்தது.",
        "sources": [
            "Castes and Tribes of Southern India (Thurston, 1909)",
            "Trichinopoly District Gazetteer (Hemingway, 1907)",
            "Oral Testimony of Lalgudi Fan Bazaar Dealers and Old Household Servants"
        ],
        "content": "# Traditional Circular Hand Fans, Swiveling Wooden-Handled Visiri & Royal Punkah Blades\n\nThe Lalgudi range is **graded by span, by joint, and by whose arm moves it**.\n\n### 1. The Plain Vatta Kai Visiri (*வட்டக் கைவிசிறி*)\n- **One span** across: a **pinned, cloth-bordered leaf disc on a stub haft**, sold **by the dozen** for the **kitchen hearth and summer verandah**.\n\n### 2. The Swiveling Wooden-Handled Visiri (*சுழல் கைப்பிடி விசிறி*)\n- Its **brass-riveted plate folds down along the teak handle into a baton** for the waistband and **opens with one thumb push**.\n- The **travelling fan** of the cart road and the market walk.\n\n### 3. The Two-Hand Pankha (*இரு கை பங்கா*)\n- **Three to four spans**, gripped by **both wrists**, to drive the **winnowing floor breeze** and to **blow up a cooking fire**.\n\n### 4. The Hand-Cranked Geared Pedestal Fan (*கைச்சுழல் விசிறி*)\n- A **leaf-bladed rotor** spun by a **crank and gut belt** in the late workshops, set up to **cool a weaving shed** at the loom.\n\n### 5. The Royal Punkah Blade (*அரச பெரு விசிறி*)\n- A **rectangular leaf-and-cloth slab** hung on **ceiling cords** with a **frilled calico valance**.\n- A **punkah puller seated outside the hall** worked a **long rope**, so the **breeze crossed the room without the servant in it**.\n"
    },
    {
        "slug": "artifact-carved-teak-fan-handles-brass-pivot-rivets-and-border-hemming-needles",
        "file": "artifact-carved-teak-fan-handles-brass-pivot-rivets-and-border-hemming-needles.md",
        "category": "artifact",
        "name_en": "Carved Teakwood Handles, Turned Brass Pivot Rivets & Calico Cloth Hemming Needles",
        "name_ta": "செதுக்கப்பட்ட தேக்கு மரக் கைப்பிடிகள், பித்தளை அச்சு ஆணிகள் மற்றும் பருத்தித் துணி தைக்கும் ஊசிகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The hard fittings and bench tools of the Lalgudi fan trade, bought from four other crafts and kept for a lifetime: the carved teakwood handle turned on a bow lathe and finished with a lotus-bud finial, a waisted grip chip-carved in bands so a sweating palm will not slip, mortised at the head to take the leaf plate and drilled through for the pivot; the turned brass pivot rivet with its cup washer and burr, upset cold on a small peening anvil with a ball hammer so the joint grips by friction and never by thread, sold in three shank lengths for single plate, double plate and gore stack; the triangular-section calico hemming needle and the heavier curved leather needle that carry palmyra naar twine through four thicknesses of border cloth, worked with a brass thimble ring and a bone bodkin that opens the stitch hole without cutting a strip; and the bench kit proper, the crescent trimming chisel, the thread-and-stylus compass, the splint-splitting froe and the beeswax block that waxes the twine before every seam.",
        "summary_ta": "லால்குடி விசிறித் தொழிலின் உறுதிப் பொருத்துகளும் பட்டறைக் கருவிகளும் - நான்கு வேறு கைவினைகளிடமிருந்து வாங்கி வாழ்நாள் முழுதும் காக்கப்படுபவை: வில் இயந்திரத்தில் திருகி தாமரை மொட்டு நுனியுடன் முடிக்கப்பட்ட செதுக்கு தேக்கு மரக் கைப்பிடி - வியர்த்த கை வழுக்காதவாறு வரிவரியாகச் செதுக்கிய இடுக்கிய பிடி, தலைப்பில் ஓலைத் தட்டைப் பொருத்தப் பொத்தல் செய்யப்பட்டு அச்சுக்காகத் துளைக்கப்பட்டது; கிண்ணத் தகடும் விளிம்பும் கொண்ட திருகிய பித்தளை அச்சு ஆணி - சிறிய தட்டுப் பட்டையில் உருளைச் சுத்தியால் குளிரிலே தட்டி அடைக்கப்படுவதால் மூட்டு திருகால் அன்று உராய்வால் பிடிக்கிறது, ஒற்றைத் தட்டு, இரட்டைத் தட்டு, அடுக்குத் தொகுதி என மூன்று நீள அளவுகளில் விற்கப்படுகிறது; முக்கோண வடிவ பருத்தித் துணி தைக்கும் ஊசியும், ஓரத் துணியின் நான்கு அடுக்குகளின் வழியே பனை நார்க் கயிற்றைக் கொண்டுசெல்லும் கனமான வளைவு தோல் ஊசியும் - பித்தளை மேற்விரல் வளையத்துடனும், இழையை அறுக்காமல் தையல் துளையைத் திறக்கும் எருமெய் எலும்பு ஊசியுடனும் இயக்கப்படுகின்றன; மற்றும் பட்டறைக் கருவித் தொகுதி - பிறைவடிவ சீவு உளி, நூல்-எழுத்தாணி கவராயம், பிளாச்சு பிளக்கும் கத்தி, ஒவ்வொரு தையலுக்கும் முன் கயிற்றை மெழுகும் தேன்மெழுகுக் கட்டி.",
        "sources": [
            "Census of India, Monograph on Tamil Leaf and Cane Industries",
            "Tamil Nadu Palm Products Development Board, Leaf Craft Processing Manual",
            "Oral Testimony of Lalgudi Fan Handle Turners and Brass Rivet Smiths"
        ],
        "content": "# Carved Teakwood Handles, Turned Brass Pivot Rivets & Calico Cloth Hemming Needles\n\nThe leaf is the fan's body; its **handle, rivet and needle come from four other crafts** and outlast several fans.\n\n### 1. The Carved Teakwood Handle (*தேக்கு கைப்பிடி*)\n- **Turned on a bow lathe**, finished with a **lotus-bud finial**, the **waisted grip chip-carved in bands** so a **sweating palm will not slip**.\n- **Mortised at the head** for the leaf plate and **drilled through for the pivot**.\n\n### 2. The Turned Brass Pivot Rivet (*அச்சு ஆணி*)\n- Supplied with **cup washer and burr**, **upset cold on a small peening anvil** with a **ball hammer** — the joint **grips by friction, never by thread**.\n- Sold in **three shank lengths**: **single plate, double plate and gore stack**.\n\n### 3. Hemming Needles and Bodkin (*தைக்கும் ஊசி*)\n- A **triangular-section calico hemming needle** and a heavier **curved leather needle** carry **palmyra naar twine through four thicknesses of border cloth**.\n- Worked with a **brass thimble ring** and a **bone bodkin** that **opens the stitch hole without cutting a strip**.\n\n### 4. The Bench Kit (*பட்டறைக் கருவி*)\n- The **crescent trimming chisel**, the **thread-and-stylus compass**, the **splint-splitting froe**, and the **beeswax block** that **waxes the twine before every seam**.\n"
    },
    {
        "slug": "concept-rotational-aerodynamic-vortex-generation-and-evaporative-cooling-physics",
        "file": "concept-rotational-aerodynamic-vortex-generation-and-evaporative-cooling-physics.md",
        "category": "concept",
        "name_en": "Radial Leaf Airfoil Aerodynamics, Vortical Airflow Generation & Cutaneous Evaporative Cooling",
        "name_ta": "ஆர ஓலை காற்றுமடலின் காற்றியக்கவியல், சுழல் காற்றோட்ட உருவாக்கம் மற்றும் தோலின் ஆவியாதல் குளிர்ச்சி விசை",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "science",
        "summary_en": "Why a stiff pinned leaf plate cools a body better than its small size suggests, and why it must be stiff: each hand stroke is an impulsively started low Reynolds number plate motion that sheds a starting vortex off the trailing edge and rolls a counter-rotating tip vortex pair off the rim, and the added-mass reaction of that accelerated slug of air is the thrust the wrist feels, so a plate that flexes spills its circulation and moves almost no air, which is precisely what the radial bamboo splints prevent; the vortical jet leaves as a puffed ring rather than a steady stream, entraining still room air as it travels so the volume arriving at the chest is several times the volume the plate swept; and on the skin it works twice over, first by convective stripping of the humid saturated boundary layer that clings to the body, and then by driving evaporation of sweat at the latent heat of vaporisation, so a face velocity of only half a metre to one and a half metres a second yields an apparent temperature drop of two to four degrees whose ceiling is set by the wet-bulb depression of the day, which is why the fan fails in a saturated monsoon night and succeeds in dry Agni Nakshatram heat.",
        "summary_ta": "இறுகிய ஆப்பிட்ட ஓலைத் தட்டு அதன் சிறிய அளவுக்கு மேலாக உடலைக் குளிர்விப்பதன் காரணமும், அது இறுகியிருக்க வேண்டியதன் காரணமும்: ஒவ்வொரு கை வீச்சும் திடீரெனத் தொடங்கும் குறைந்த ரெனால்ட்ஸ் எண் தட்டு இயக்கமாகி, பின் விளிம்பில் தொடக்கச் சுழியை உதிர்த்து, விளிம்பில் எதிர்த்திசையில் சுழலும் நுனிச் சுழி இணையை உருட்டுகிறது; முடுக்கப்பட்ட அந்தக் காற்றுத் திணிவின் கூட்டுநிறை எதிர்வினையே மணிக்கட்டு உணரும் உந்துவிசை - எனவே வளையும் தட்டு தன் சுழற்சியைச் சிந்தி ஏறத்தாழ காற்றையே நகர்த்தாது; இதைத்தான் ஆர மூங்கில் ஆப்புகள் தடுக்கின்றன; சுழல் காற்றுக் கற்றை நிலையான ஓட்டமாக அன்றி ஊதிய வளையமாக வெளியேறி, செல்லும்வழி அசையாத அறைக் காற்றை இழுத்துக்கொள்வதால், நெஞ்சை அடையும் காற்றின் கனம் தட்டு தள்ளிய கனத்தைவிடப் பல மடங்கு; தோலின்மேல் அது இரு வகையில் வேலை செய்கிறது - முதலில் உடலை ஒட்டிநிற்கும் ஈரம் நிறைந்த எல்லைப் படலத்தை வெப்பச்சலனத்தால் அகற்றி, பின் ஆவியாதல் மறை வெப்பத்தில் வியர்வையை ஆவியாக்கி; எனவே வினாடிக்கு அரை மீட்டர் முதல் ஒன்றரை மீட்டர் முக வேகமே இரண்டு முதல் நான்கு பாகை தோற்ற வெப்பநிலைக் குறைவைத் தருகிறது - அதன் உச்ச வரம்பு அந்நாளின் ஈர மானிக் குறைவால் நிர்ணயிக்கப்படுவதால், நிறைவுற்ற பருவமழை இரவில் விசிறி தோற்கிறது, வறண்ட அக்னி நட்சத்திர வெயிலில் வெல்கிறது.",
        "sources": [
            "Indian Institute of Science, Studies in Impulsively Started Plate Vortex Shedding",
            "Journal of Applied Physiology, Convective and Evaporative Skin Heat Loss",
            "Central Building Research Institute, Thermal Comfort and Air Movement in Warm Humid Climates"
        ],
        "content": "# Radial Leaf Airfoil Aerodynamics, Vortical Airflow Generation & Cutaneous Evaporative Cooling\n\nA hand fan is **not a small breeze machine** — it is a **vortex pump** working against a **boundary layer**.\n\n### 1. The Impulsively Started Plate (*தொடக்கச் சுழி*)\n- Each stroke is an **impulsively started low Reynolds number plate motion** that **sheds a starting vortex** off the trailing edge and rolls a **counter-rotating tip vortex pair** off the rim.\n- The **added-mass reaction** of that accelerated slug of air **is the thrust the wrist feels**.\n\n### 2. Why Stiffness Is the Whole Design (*இறுக்கமே வடிவம்*)\n- A **plate that flexes spills its circulation** and **moves almost no air** — exactly what the **radial bamboo splints prevent**.\n- The jet leaves as a **puffed vortex ring, not a steady stream**, **entraining still room air** so the volume at the chest is **several times the volume swept**.\n\n### 3. Twice Over on the Skin (*இரட்டைக் குளிர்ச்சி*)\n- First, **convective stripping of the humid saturated boundary layer** clinging to the body.\n- Then, **evaporation of sweat at the latent heat of vaporisation** — the larger term by far.\n\n### 4. The Wet-Bulb Ceiling (*ஈர மானி வரம்பு*)\n- A face velocity of only **0.5 to 1.5 metres per second** yields an **apparent temperature drop of two to four degrees**.\n- That ceiling is fixed by the day's **wet-bulb depression**: the fan **fails in a saturated monsoon night** and **succeeds in dry Agni Nakshatram heat**.\n"
    },
    {
        "slug": "concept-lalgudi-kaveri-alluvial-delta-palmyra-groves-and-riverine-bamboo-terroir",
        "file": "concept-lalgudi-kaveri-alluvial-delta-palmyra-groves-and-riverine-bamboo-terroir.md",
        "category": "concept",
        "name_en": "Lalgudi Kaveri-Coleroon Riverine Alluvium, Dense Riparian Palmyra Belts & Bamboo Groves Terroir",
        "name_ta": "லால்குடி காவேரி-கொள்ளிட வண்டல்மண், கரையோரப் பனைமரத் தோப்புகள் மற்றும் மூங்கில் சூழலியல்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The material reason a fan craft settled in this particular doab: Lalgudi taluk occupies the narrow tongue of land between the Kaveri and the Coleroon where both rivers lay down a deep silt-clay loam of high base saturation, a vandal soil that grows rice in the fields and, on every bund and boundary line above it, a palmyra that is never planted as a plantation but inherited as a boundary marker, so the raw frond supply is spread in thousands of single trees within walking distance of every house instead of being concentrated in one grove that one landlord controls; the taluk's palmyra belt is also a leaf belt rather than a toddy belt, so fronds are cut on the fan maker's schedule and not the tapper's, and a tree in boundary service yields a usable half-opened crown frond every few months for a century; and along the Coleroon levee itself the seasonally flooded sandy loam carries thorny Bambusa bambos clumps that are coppiced on a three-year rotation, giving the short, straight, dense-noded culm lengths that split cleanly into the radial splints, while the same floodplain supplies the fine river sand used to scour green leaf before trimming.",
        "summary_ta": "இந்தக் குறிப்பிட்ட ஆற்றிடைக்குறையில் விசிறிக் கைவினை நிலைத்ததற்கான பொருள்சார் காரணம்: லால்குடி வட்டம் காவேரிக்கும் கொள்ளிடத்திற்கும் இடையிலான குறுகிய நிலநாக்கில் அமைந்து, இரு ஆறுகளும் அடுக்கிய ஆழமான, உயர் கார அடித்தள நிறைவுள்ள வண்டல் களிமண் - வயலில் நெல்லை வளர்க்கும் அதே மண், அதற்கு மேலுள்ள ஒவ்வொரு வரப்பிலும் எல்லைக் கோட்டிலும் பனையை வளர்க்கிறது; அந்தப் பனை தோட்டமாக நடப்படுவதில்லை, எல்லைக் குறியாக மரபுரிமையாகப் பெறப்படுகிறது - எனவே மூலப்பொருள் ஒரு நிலக்கிழார் கட்டுப்படுத்தும் ஒரே தோப்பில் குவியாமல், ஒவ்வொரு வீட்டிலிருந்தும் நடை தூரத்தில் ஆயிரக்கணக்கான தனி மரங்களாகப் பரவியுள்ளது; மேலும் இந்த வட்டத்தின் பனைப் பட்டை கள் பட்டை அன்று, ஓலைப் பட்டை - எனவே மட்டைகள் நுங்கு இறக்குபவரின் நேரப்படி அன்றி விசிறி செய்பவரின் நேரப்படி அறுக்கப்படுகின்றன, எல்லைப் பணியிலுள்ள ஒரு மரம் நூறாண்டுக் காலம் சில மாதங்களுக்கு ஒருமுறை பயன்தரும் பாதி விரிந்த உச்சி மட்டையைத் தருகிறது; கொள்ளிடக் கரை மேட்டில், பருவத்தில் வெள்ளம் பாயும் மணற்கலந்த மண் முள் மூங்கில் புதர்களைத் தாங்கி, மூன்றாண்டு மாற்றுமுறையில் வெட்டப்படுவதால், ஆர ஆப்புகளாகச் செம்மையாகப் பிளக்கும் குட்டையான, நேரான, அடர்ந்த கணுக் கழிகள் கிடைக்கின்றன; அதே வெள்ளச் சமவெளியே சீவுவதற்கு முன் பச்சை ஓலையைத் தேய்க்கும் நுண்ணிய ஆற்று மணலையும் தருகிறது.",
        "sources": [
            "Geological Survey of India, Alluvial Stratigraphy of the Kaveri-Coleroon Doab",
            "Tiruchirappalli District Statistical Handbook",
            "Forest Survey of India, Riverine Bambusa bambos Stands of the Coleroon Levee"
        ],
        "content": "# Lalgudi Kaveri-Coleroon Riverine Alluvium, Dense Riparian Palmyra Belts & Bamboo Groves Terroir\n\nA fan needs **leaf, splint and sand**. The **doab between the Kaveri and the Coleroon** supplies all three within walking distance.\n\n### 1. The Vandal Silt-Clay Loam (*வண்டல் களிமண்*)\n- Lalgudi taluk sits on the **narrow tongue between the two rivers**, on a **deep silt-clay loam of high base saturation** — rice below, **palmyra on every bund above it**.\n\n### 2. Boundary Palms, Not Plantations (*எல்லைப் பனை*)\n- The palmyra here is **never planted as a plantation but inherited as a boundary marker**.\n- Supply is therefore **spread over thousands of single trees**, not **concentrated in one grove under one landlord**.\n\n### 3. A Leaf Belt, Not a Toddy Belt (*ஓலைப் பட்டை*)\n- Fronds are cut on the **fan maker's schedule, not the tapper's**.\n- A tree in **boundary service yields a usable half-opened crown frond every few months for a century**.\n\n### 4. The Coleroon Levee Bamboo (*கரை மூங்கில்*)\n- **Seasonally flooded sandy loam** carries **thorny Bambusa bambos clumps** **coppiced on a three-year rotation**.\n- These give the **short, straight, dense-noded culm** that **splits cleanly into radial splints** — and the same floodplain yields the **fine river sand** that **scours green leaf before trimming**.\n"
    },
    {
        "slug": "concept-sangam-courtly-kavari-visiri-breeze-and-temple-pankah-fan-ministrations",
        "file": "concept-sangam-courtly-kavari-visiri-breeze-and-temple-pankah-fan-ministrations.md",
        "category": "concept",
        "name_en": "Sangam Courtly Royal Fan Etiquette, Temple Deity Upachara Fanning & Festive Agrarian Lore",
        "name_ta": "சங்ககால அரச கவரி வீசல் மரபு, கோவில் திருமேனி விசிறி உபசாரங்கள் மற்றும் உழவர் வாழ்வியல் நெறிகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The etiquette that governs who may raise a fan, over whom, and at what tempo, read across court, sanctum and threshing floor: in the Sangam courtly convention the fan is a mark of rank held by another hand, the bearer standing at the left shoulder of the seated patron, timing the stroke to the exhale and never letting the plate rise above the crown of the head, while the fan passed to a departing guest or to a bride is a formal courtesy object and the fan refused to a suppliant is a recorded insult; in temple service the fan belongs to the vyajana upachara, the fanning service of the sixteen-fold ministration sequence, raised over the deity only after abhishekam and alankaram with slow strokes answering the bell, carried in the Chithirai car festival as a relay in which each street's fanners hand over at the ward boundary; and in agrarian custom the fan governs the threshing floor, where the raised fan signals the winnowing breeze and the laid-down fan ends the day's work, where a new fan is woven for the Tamil New Year and hung on the granary post, and where the summer loan of a fan to a traveller at the village choultry is held to be as binding a hospitality as water.",
        "summary_ta": "யார், யார்மேல், எந்தத் தாளத்தில் விசிறியை உயர்த்தலாம் என்பதை ஆளும் மரபு - அரசவை, கருவறை, களம் என மூன்றிலும்: சங்க அரசவை மரபில் விசிறி பிறர் கையால் தாங்கப்படும் பதவிக் குறி; தாங்குபவர் அமர்ந்த புரவலரின் இடது தோள் அருகே நின்று, மூச்சு வெளியேறும் தாளத்தில் வீசி, தட்டை தலையுச்சிக்கு மேல் உயர்த்தாமல் காக்க வேண்டும்; விடைபெறும் விருந்தினருக்கோ மணமகளுக்கோ அளிக்கப்படும் விசிறி முறையான உபசாரப் பொருள், இரப்பவனுக்கு மறுக்கப்பட்ட விசிறி பதிவுபெற்ற இகழ்ச்சி; கோவில் வழிபாட்டில் விசிறி பதினாறு உபசாரங்களின் வரிசையில் வியசன உபசாரமாகி, அபிஷேகம் அலங்காரம் முடிந்த பின்னரே திருமேனிமேல் மணியோசைக்கு ஏற்ப மெல்லிய வீச்சுகளில் உயர்த்தப்படுகிறது, சித்திரைத் தேர்த் திருவிழாவில் ஒவ்வொரு தெருவின் விசிறியாளரும் வட்ட எல்லையில் கையளிக்கும் தொடர் ஓட்டமாகச் செல்கிறது; உழவர் மரபில் விசிறி களத்தை ஆள்கிறது - உயர்த்திய விசிறி தூற்றும் காற்றை அறிவிக்கிறது, கீழே வைத்த விசிறி அந்நாள் வேலையை முடிக்கிறது, தமிழ்ப் புத்தாண்டுக்குப் புதிய விசிறி பின்னப்பட்டு களஞ்சியத் தூணில் தொங்கவிடப்படுகிறது, ஊர் மடத்தில் வழிப்போக்கனுக்குக் கோடையில் விசிறி கொடுத்து உதவுவது தண்ணீர் தருவதற்கு இணையான கட்டுப்பாடுள்ள விருந்தோம்பலாகக் கொள்ளப்படுகிறது.",
        "sources": [
            "Mullaippattu (Pattuppattu Anthology)",
            "Tolkappiyam Porulatikaram",
            "Oral Testimony of Lalgudi Temple Fanning Attendants and Threshing Floor Elders"
        ],
        "content": "# Sangam Courtly Royal Fan Etiquette, Temple Deity Upachara Fanning & Festive Agrarian Lore\n\nThe fan is never **only air**: in three settings it is a **rule about rank, service and hospitality**.\n\n### 1. Courtly Convention (*அரசவை மரபு*)\n- The fan is a **mark of rank held by another hand**: the bearer stands at the **left shoulder of the seated patron**, times the **stroke to the exhale**, and **never lets the plate rise above the crown of the head**.\n- A fan **passed to a departing guest or to a bride** is a **formal courtesy object**; a fan **refused to a suppliant** is a **recorded insult**.\n\n### 2. The Vyajana Upachara (*வியசன உபசாரம்*)\n- In temple service the fan belongs to the **vyajana upachara**, the **fanning service of the sixteen-fold ministration sequence**.\n- It is raised over the deity **only after abhishekam and alankaram**, in **slow strokes answering the bell**.\n- In the **Chithirai car festival** it travels as a **relay**, each street's fanners **handing over at the ward boundary**.\n\n### 3. The Threshing Floor (*களத்து நெறி*)\n- The **raised fan signals the winnowing breeze**; the **laid-down fan ends the day's work**.\n- A **new fan is woven for the Tamil New Year** and **hung on the granary post**.\n- The **summer loan of a fan to a traveller at the village choultry** is held **as binding a hospitality as water**.\n"
    },
    {
        "slug": "institution-lalgudi-traditional-panai-visiri-artisans-guilds-and-fan-bazaars",
        "file": "institution-lalgudi-traditional-panai-visiri-artisans-guilds-and-fan-bazaars.md",
        "category": "institution",
        "name_en": "Lalgudi Hereditary Palmyra Fan Artisans Guilds and Kaveri Delta Summer Shandy Bazaars",
        "name_ta": "லால்குடி பாரம்பரிய பனை விசிறி கைவினைஞர் சங்கங்கள் மற்றும் காவேரி டெல்டா கோடைச் சந்தைகள்",
        "era": "Medieval to Modern Era",
        "year_start": 900,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "How the Lalgudi fan trade is organised as a seasonal institution rather than a workshop: the craft is held by hereditary leaf-working households who share a street, a trimming block and a dye vat, and whose guild fixes the dozen-count piece rate, the three grades of border cloth and the apprentice's progression from splint splitting to rivet peening, while the household division of labour has the men turn handles and peen rivets and the women trim discs, weave the dyed lattice and hem the oram kattu border; the year is worked backwards from the hot months, frond cut and leaf cured through the cool season, weaving through Thai and Maasi, so that stock is at full height before Chithirai and Vaikasi, when the whole output moves in a few weeks and the household lives on that season for the year; and the selling channel is the weekly shandy, the Lalgudi santhai and the ring of delta market fairs around it, where fans are sold in tied dozens to travelling pedlars and in consignment lots to Tiruchirappalli and Thanjavur wholesalers, with the cooperative society formed under the state palm products board now handling bulk orders, temple festival supply and the cheap mill-cloth borders that undercut calico.",
        "summary_ta": "லால்குடி விசிறி வணிகம் பட்டறையாக அன்றி பருவகால நிறுவனமாக ஒழுங்கமைந்திருக்கும் முறை: இந்தக் கைவினை ஒரே தெரு, ஒரே தச்சுப் பலகை, ஒரே சாயத் தொட்டியைப் பகிரும் பரம்பரை ஓலைத் தொழில் குடும்பங்களிடம் உள்ளது; அவர்களின் சங்கம் டஜன் கணக்குக் கூலி, ஓரத் துணியின் மூன்று தரங்கள், பிளாச்சு பிளத்தலிலிருந்து ஆணி தட்டுதல் வரையான பழகுநரின் படிநிலை ஆகியவற்றை நிர்ணயிக்கிறது; குடும்பத் தொழில் பிரிவில் ஆண்கள் கைப்பிடி திருகி ஆணி தட்டுகிறார்கள், பெண்கள் தட்டு சீவி, வண்ணப் பின்னல் நெய்து, ஓரக்கட்டு தைக்கிறார்கள்; ஆண்டு வெயில் மாதங்களிலிருந்து பின்னோக்கிக் கணக்கிடப்படுகிறது - குளிர் பருவத்தில் மட்டை அறுத்து ஓலை பதப்படுத்தி, தை மாசி மாதங்களில் நெய்து, சித்திரை வைகாசிக்கு முன் சரக்கு முழு உயரத்தை எட்டுகிறது; அப்போது ஒட்டுமொத்த உற்பத்தியும் சில வாரங்களில் விற்று, அந்தப் பருவத்தின் வருவாயிலே குடும்பம் ஆண்டு முழுதும் வாழ்கிறது; விற்பனை வழி வாரச் சந்தை - லால்குடி சந்தையும் அதைச் சுற்றிய டெல்டா சந்தைத் திருவிழாக்களும்; இங்கு விசிறிகள் கட்டிய டஜன்களாக நாடோடி வியாபாரிகளுக்கும், அடுக்குச் சரக்காகத் திருச்சிராப்பள்ளி, தஞ்சாவூர் மொத்த வணிகர்களுக்கும் விற்கப்படுகின்றன; மாநிலப் பனைப் பொருள் வாரியத்தின்கீழ் அமைந்த கூட்டுறவுச் சங்கம் இன்று மொத்த ஆர்டர்கள், கோவில் திருவிழா வழங்கல், பருத்தியை விலையில் வீழ்த்தும் மலிவு ஆலைத் துணி ஓரங்கள் ஆகியவற்றைக் கையாளுகிறது.",
        "sources": [
            "Trichinopoly District Gazetteer (Hemingway, 1907)",
            "Tamil Nadu Palm Products Development Board, Cooperative Societies Register",
            "Oral Testimony of Lalgudi Fan Artisan Guild Elders and Santhai Pedlars"
        ],
        "content": "# Lalgudi Hereditary Palmyra Fan Artisans Guilds and Kaveri Delta Summer Shandy Bazaars\n\nThe Lalgudi fan is made by **households on one street** and sold in **a few weeks of one season**.\n\n### 1. The Guild and the Street (*கைவினைஞர் சங்கம்*)\n- Hereditary leaf-working households **share a street, a trimming block and a dye vat**.\n- The guild fixes the **dozen-count piece rate**, the **three grades of border cloth**, and the apprentice's path from **splint splitting to rivet peening**.\n\n### 2. Division of Labour (*தொழிற் பகுப்பு*)\n- Men **turn handles and peen rivets**; women **trim discs, weave the dyed lattice and hem the oram kattu border**.\n\n### 3. A Year Worked Backwards (*பருவக் கணக்கு*)\n- **Frond cut and leaf cured** through the cool season, **weaving through Thai and Maasi**, stock at **full height before Chithirai and Vaikasi**.\n- The whole output **moves in a few weeks**, and the household **lives on that season for the year**.\n\n### 4. The Santhai and the Consignment (*சந்தையும் சரக்கும்*)\n- Fans sell in **tied dozens to travelling pedlars** at the **weekly Lalgudi santhai** and the **ring of delta market fairs**.\n- **Consignment lots** go to **Tiruchirappalli and Thanjavur wholesalers**; the **cooperative society under the state palm products board** now handles **bulk orders, temple festival supply**, and the **cheap mill-cloth borders that undercut calico**.\n"
    },
    {
        "slug": "place-lalgudi-ancient-cholanadu-visiri-haven",
        "file": "place-lalgudi-ancient-cholanadu-visiri-haven.md",
        "category": "place",
        "name_en": "Lalgudi: Ancient Chola-Nadu Kaveri Delta Handloom Palm Leaf Visiri Craft Haven",
        "name_ta": "லால்குடி - பண்டைய சோழநாட்டு காவேரி டெல்டா பனை விசிறிக் கைவினைத் தளம்",
        "era": "Medieval to Modern Era",
        "year_start": 900,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Lalgudi as a fan town: a marutham taluk seat at lat 10.8700 lng 78.8200 in Tiruchirappalli district, set in the doab tongue between the Kaveri and the Coleroon in what was the rice heart of ancient Chola-Nadu, which this dossier takes not as a temple or music town but as the hereditary seat of the palmyra leaf hand fan, the panai visiri; its leaf-working streets keep the portia wood trimming blocks and cold dye vats where discs are compass-scribed, splint-pinned and hemmed in dyed lattice; the thousands of boundary palmyras standing on the field bunds of the surrounding ayacut, rather than any single grove, are its raw material, and the thorny bamboo clumps on the Coleroon levee behind the town are its splint supply; and its weekly shandy is the summer fan bazaar of the central delta, from which tied dozens went out by cart and later by Tiruchirappalli rail to the Vaikasi fairs, the choultry charities and the wholesale rooms of the delta towns.",
        "summary_ta": "விசிறி நகரமாக லால்குடி: திருச்சிராப்பள்ளி மாவட்டத்தில் அட்சரேகை 10.8700, தீர்க்கரேகை 78.8200 இல், காவேரிக்கும் கொள்ளிடத்திற்கும் இடையிலான ஆற்றிடை நாக்கில், பண்டைய சோழநாட்டின் நெல் நடுநிலமாக இருந்த பகுதியில் அமைந்த மருதத் தாலுகாத் தலைநகர்; இந்த ஆவணம் இதனைக் கோவில் நகரமாகவோ இசை நகரமாகவோ அன்றி, பனை ஓலைக் கைவிசிறியின் - பனை விசிறியின் - பரம்பரைத் தலைமையிடமாகக் கொள்கிறது; அதன் ஓலைத் தொழில் தெருக்கள் பூவரச மரத் தச்சுப் பலகைகளையும் குளிர்ந்த சாயத் தொட்டிகளையும் காக்கின்றன - அங்கே தட்டுகள் கவராயத்தால் வரையப்பட்டு, ஆப்பு செருகப்பட்டு, வண்ணப் பின்னலில் ஓரம் தைக்கப்படுகின்றன; சுற்றியுள்ள ஆயக்கட்டு வயல் வரப்புகளில் நிற்கும் ஆயிரக்கணக்கான எல்லைப் பனைகளே - ஒரு தனித் தோப்பு அன்று - இதன் மூலப்பொருள்; நகரத்தின் பின்புறம் கொள்ளிடக் கரை மேட்டிலுள்ள முள் மூங்கில் புதர்களே ஆப்புக்கான வழங்கல்; இதன் வாரச் சந்தை நடு டெல்டாவின் கோடை விசிறிச் சந்தை - அங்கிருந்து கட்டிய டஜன்கள் வண்டியிலும் பின்னர் திருச்சிராப்பள்ளி ரயிலிலும் வைகாசித் திருவிழாக்களுக்கும், மடச் சத்திரத் தர்மங்களுக்கும், டெல்டா நகரங்களின் மொத்த வணிக அறைகளுக்கும் சென்றன.",
        "sources": [
            "Trichinopoly District Gazetteer (Hemingway, 1907)",
            "Tiruchirappalli District Statistical Handbook",
            "Geological Survey of India, Alluvial Stratigraphy of the Kaveri-Coleroon Doab"
        ],
        "content": "# Lalgudi: Ancient Chola-Nadu Kaveri Delta Handloom Palm Leaf Visiri Craft Haven\n\n**Lalgudi** (லால்குடி, `lat 10.8700, lng 78.8200`), a **marutham taluk seat in Tiruchirappalli district**, stands on the **doab tongue between the Kaveri and the Coleroon**, in the **rice heart of ancient Chola-Nadu** — read here as a **fan town**, not a temple or music town.\n\n### 1. The Leaf-Working Streets (*ஓலைத் தெரு*)\n- Its streets keep the **portia wood trimming blocks and cold dye vats** where discs are **compass-scribed, splint-pinned and hemmed in dyed lattice**.\n\n### 2. Boundary Palms of the Ayacut (*வரப்புப் பனை*)\n- The **thousands of boundary palmyras on the field bunds** of the surrounding **ayacut** — **not any single grove** — are the town's **raw material**.\n\n### 3. Splints off the Coleroon Levee (*கொள்ளிடக் கரை*)\n- The **thorny bamboo clumps on the Coleroon levee** behind the town are its **splint supply**.\n\n### 4. The Summer Fan Bazaar (*கோடைச் சந்தை*)\n- Its **weekly shandy is the summer fan bazaar of the central delta**.\n- **Tied dozens** went out by **cart, and later by Tiruchirappalli rail**, to the **Vaikasi fairs**, the **choultry charities** and the **wholesale rooms of the delta towns**.\n"
    },
    {
        "slug": "text-sangam-corpus-mullaippattu-and-nedunalvadai-on-cooling-fans-and-royal-breeze",
        "file": "text-sangam-corpus-mullaippattu-and-nedunalvadai-on-cooling-fans-and-royal-breeze.md",
        "category": "text",
        "name_en": "Sangam Classical Poems Mullaippattu & Nedunalvadai on Royal Court Fans and Gentle Summer Breeze",
        "name_ta": "அரச விசிறி மற்றும் கோடைத் தென்றல் குறித்த சங்க இலக்கிய முல்லைப்பாட்டு மற்றும் நெடுநல்வாடைப் பாடல்கள்",
        "era": "Sangam Era to Medieval Era",
        "year_start": -300,
        "year_end": 1600,
        "thinai": "texts",
        "summary_en": "The textual trail of the fan and the made breeze in the Pattuppattu ten idylls, where two poems hold the subject from opposite ends of the year: Mullaippattu, attributed to Nappoothanar, keeps the camp and the waiting consort in the hot season, its attendants raising fans over the sleepless chamber while the breeze that is wanted is the one the fan must imitate; and Nedunalvadai takes the cold vadai north wind of the winter night, where fanning is withheld and the drawn curtain, the brazier and the closed lattice replace the fan, so the pair read together give the classical scale of comfort as something made by hand in both directions, cooled and warmed; alongside these run the courtly attendant conventions of the puram anthologies, the Tolkappiyam Porulatikaram assignment of hot-season imagery to the Mullai and Marutham thinai, medieval commentaries that gloss visiri, kavari and alavattam as distinct objects rather than synonyms, and the Tamil Lexicon entries that preserve the fan maker's words for plate, splint, rim and pivot.",
        "summary_ta": "பத்துப்பாட்டில் விசிறியும் கையால் உருவாக்கப்பட்ட தென்றலும் பதிந்த இலக்கியச் சுவடு - ஆண்டின் இரு எதிர் முனைகளிலிருந்து இரு பாடல்கள் இதே பொருளைப் பிடித்துள்ளன: நப்பூதனார் இயற்றிய முல்லைப்பாட்டு பாசறையையும் காத்திருக்கும் தலைவியையும் வெயிற் பருவத்தில் நிறுத்தி, உறக்கமற்ற அறையின்மேல் பரிசாரகர் விசிறி வீசும் காட்சியைத் தருகிறது - விரும்பப்படும் தென்றல் விசிறி பின்பற்ற வேண்டிய அதே தென்றல்; நெடுநல்வாடை குளிர்கால இரவின் தண் வாடைக் காற்றை எடுத்து, விசிறி விலக்கப்பட்டு, இழுத்த திரையும் கணப்புக் கனலும் அடைத்த சாளரமும் விசிறியின் இடத்தை நிரப்பும் நிலையைக் காட்டுகிறது; எனவே இரண்டையும் சேர்த்து வாசிக்கையில், செவ்வியல் தமிழின் சுகநிலை இரு திசையிலும் - குளிர்விப்பிலும் வெப்பமூட்டலிலும் - கையால் ஆக்கப்படுவதாகவே வரையறுக்கப்படுகிறது; இவற்றுடன் புறத்திணைத் தொகைகளின் அரசவைப் பரிசாரக மரபுகள், வெயிற் பருவப் படிமங்களை முல்லை மருதத் திணைகளுக்கு ஒதுக்கும் தொல்காப்பியப் பொருளதிகாரம், விசிறி, கவரி, ஆலவட்டம் ஆகியவற்றை ஒரு பொருட் சொற்களாக அன்றி தனித்தனிப் பொருள்களாக உரைக்கும் இடைக்கால உரைகள், தட்டு, ஆப்பு, விளிம்பு, அச்சு எனும் விசிறி கட்டுபவரின் சொற்களைக் காக்கும் தமிழ்ப் பேரகராதிப் பதிவுகளும் இணைந்து படிக்கப்படுகின்றன.",
        "sources": [
            "Mullaippattu (Pattuppattu Anthology)",
            "Nedunalvadai (Pattuppattu Anthology)",
            "Tolkappiyam Porulatikaram"
        ],
        "content": "# Sangam Classical Poems Mullaippattu & Nedunalvadai on Royal Court Fans and Gentle Summer Breeze\n\nTwo of the **Pattuppattu ten idylls** hold the fan and the made breeze from **opposite ends of the year**.\n\n### 1. Mullaippattu: The Hot-Season Chamber (*முல்லைப்பாட்டு*)\n- Attributed to **Nappoothanar**, it keeps the **camp and the waiting consort in the hot season**.\n- **Attendants raise fans over the sleepless chamber**, and the breeze that is wanted is exactly the one the **fan must imitate**.\n\n### 2. Nedunalvadai: The Withheld Fan (*நெடுநல்வாடை*)\n- Here the **cold vadai north wind** of the winter night rules; **fanning is withheld**, and the **drawn curtain, the brazier and the closed lattice** take the fan's place.\n- Read as a pair, the poems give comfort as something **made by hand in both directions — cooled and warmed**.\n\n### 3. Attendants, Grammar and Gloss (*உரை மரபு*)\n- The **puram anthologies** carry the **courtly attendant conventions**; **Tolkappiyam Porulatikaram** assigns **hot-season imagery to the Mullai and Marutham thinai**.\n- **Medieval commentaries gloss visiri, kavari and alavattam as distinct objects, not synonyms**, and the **Tamil Lexicon** preserves the fan maker's words for **plate, splint, rim and pivot**.\n"
    }
]

EDGES = [
    [
        "technology-palmyra-frond-segmentation-circular-trimming-and-bamboo-splint-pinning",
        "supplies",
        "technology-intricate-colored-palm-leaf-folding-and-swiveling-visiri-assembly",
        "material_culture",
        "Sangam Era to Modern Era",
        "The compass-trimmed, splint-pinned and oram kattu bordered disc is the blank the dyed lattice and pivot joint are built onto",
        "Field Survey"
    ],
    [
        "technology-intricate-colored-palm-leaf-folding-and-swiveling-visiri-assembly",
        "produces",
        "artifact-traditional-circular-hand-cranked-and-swiveling-panai-visiri-fans",
        "material_culture",
        "Sangam Era to Modern Era",
        "Twill lattice weaving, brass rivet jointing and gore stacking yield the plain disc fan, the swiveling baton fan and the punkah blade",
        "Field Survey"
    ],
    [
        "artifact-carved-teak-fan-handles-brass-pivot-rivets-and-border-hemming-needles",
        "uses_tool",
        "technology-intricate-colored-palm-leaf-folding-and-swiveling-visiri-assembly",
        "material_culture",
        "Sangam Era to Modern Era",
        "Bow-lathed teak handles, peened brass rivets and triangular hemming needles are the fittings and bench tools the assembly stage depends on",
        "Field Survey"
    ],
    [
        "concept-rotational-aerodynamic-vortex-generation-and-evaporative-cooling-physics",
        "explains",
        "technology-palmyra-frond-segmentation-circular-trimming-and-bamboo-splint-pinning",
        "material_culture",
        "Classical to Modern Era",
        "Because a flexing plate spills its circulation, vortex thrust physics is the reason radial bamboo splints are pinned at all",
        "Scientific Analysis"
    ],
    [
        "concept-rotational-aerodynamic-vortex-generation-and-evaporative-cooling-physics",
        "explains",
        "artifact-traditional-circular-hand-cranked-and-swiveling-panai-visiri-fans",
        "material_culture",
        "Classical to Modern Era",
        "Added-mass thrust, vortex ring entrainment and the wet-bulb ceiling account for the span grades and for why the punkah beats the hand fan",
        "Scientific Analysis"
    ],
    [
        "concept-lalgudi-kaveri-alluvial-delta-palmyra-groves-and-riverine-bamboo-terroir",
        "enables",
        "technology-palmyra-frond-segmentation-circular-trimming-and-bamboo-splint-pinning",
        "material_culture",
        "Classical to Modern Era",
        "Boundary palmyras on the ayacut bunds, Coleroon levee bamboo and floodplain scouring sand put every input within walking distance",
        "Scientific Analysis"
    ],
    [
        "place-lalgudi-ancient-cholanadu-visiri-haven",
        "hosts",
        "institution-lalgudi-traditional-panai-visiri-artisans-guilds-and-fan-bazaars",
        "material_culture",
        "Medieval to Modern Era",
        "The taluk town's leaf-working streets and weekly santhai house the hereditary fan households and their summer bazaar trade",
        "Field Survey"
    ],
    [
        "institution-lalgudi-traditional-panai-visiri-artisans-guilds-and-fan-bazaars",
        "practices",
        "technology-palmyra-frond-segmentation-circular-trimming-and-bamboo-splint-pinning",
        "material_culture",
        "Medieval to Modern Era",
        "Guild piece rates and the backwards-worked season schedule govern when frond is cut, cured, trimmed and pinned",
        "Field Survey"
    ],
    [
        "concept-sangam-courtly-kavari-visiri-breeze-and-temple-pankah-fan-ministrations",
        "contextualizes",
        "artifact-traditional-circular-hand-cranked-and-swiveling-panai-visiri-fans",
        "material_culture",
        "Sangam Era to Modern Era",
        "Court etiquette, vyajana upachara service and threshing floor custom fix who may raise which fan, over whom and at what tempo",
        "Literary Evidence"
    ],
    [
        "text-sangam-corpus-mullaippattu-and-nedunalvadai-on-cooling-fans-and-royal-breeze",
        "documents",
        "concept-sangam-courtly-kavari-visiri-breeze-and-temple-pankah-fan-ministrations",
        "material_culture",
        "Sangam Era to Medieval Era",
        "Mullaippattu's fanned hot-season chamber and Nedunalvadai's withheld fan are the earliest record of courtly fan service convention",
        "Literary Evidence"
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
