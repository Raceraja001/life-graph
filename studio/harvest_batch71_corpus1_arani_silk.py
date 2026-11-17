#!/usr/bin/env python3
"""
Harvester: Batch 71 Corpus 1 - Ancient Tamil Handloom Silk Saree Weaving, Zari Warp & Korvai Interlocking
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
        "slug": "technology-pit-loom-korvai-interlocking-and-shuttle-catch-weaving",
        "file": "technology-pit-loom-korvai-interlocking-and-shuttle-catch-weaving.md",
        "category": "technology",
        "name_en": "Pit-Loom Korvai Weft Interlocking, Contrast Temple Border Catching & Three-Shuttle Weaving",
        "name_ta": "குழித்தறி கோர்வை ஊடை பிணைப்பு, முரண் கோவில் கரை மற்றும் மூன்று நாடா நெசவுத் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The Arani kuzhi-thari sunken pit-loom weaving craft of the Cheyyar river basin in Tondai-Nadu: two weavers of the Arani silk street sit shoulder to shoulder with their legs dropped into an earthen floor pit, the damp sub-floor air of the Arani pit keeping the mulberry warp supple, and on every single pick they throw three shuttles in sequence, one central body shuttle plus two contrast border shuttles, pausing mid-shed so the Arani master weaver can hand-catch the body weft loop around the border weft loop at the colour boundary. This hand catch is the korvai interlock, and it is what lets an Arani handloom silk saree carry a solid contrast temple border and a saw-tooth reku spire edge that cannot be pulled apart, with no stitching, no join and no glue anywhere along the five and a half metre colour line.",
        "summary_ta": "தொண்டைநாட்டுச் செய்யாறு வடிநிலத்தில் அமைந்த ஆரணியின் குழித்தறி நெசவுத் தொழில்: ஆரணிப் பட்டுத் தெருவின் இரு நெசவாளர்கள் தோளோடு தோள் அமர்ந்து, கால்களைத் தரைக் குழியில் இறக்கிக் கொள்கிறார்கள்; ஆரணிக் குழியின் ஈரப்பதமான காற்று மல்பெரி பாவை நெகிழ்வாக வைத்திருக்கிறது. ஒவ்வொரு ஊடைக்கும் மூன்று நாடாக்களை வரிசையாக எறிகிறார்கள் — நடுவில் ஒரு உடல் நாடா, இருபுறமும் இரண்டு முரண் கரை நாடாக்கள்; திறந்த வாயில் நாடாவை நிறுத்தி, ஆரணித் தலைமை நெசவாளர் நிற எல்லையில் உடல் ஊடைச் சுருளைக் கரை ஊடைச் சுருளுடன் கையால் கொளுவிப் பிணைக்கிறார். இந்தக் கைப் பிணைப்பே கோர்வை; இதனால்தான் ஆரணி கைத்தறிப் பட்டுச் சேலை எந்தத் தையலும் இணைப்பும் பசையும் இன்றி, ஐந்தரை மீட்டர் நிற எல்லை முழுவதும் பிரியாத திண்மையான முரண் கோவில் கரையையும் ரேகு கொடிப் பல் முனையையும் தாங்குகிறது.",
        "sources": [
            "Arani Silk Handloom Weavers Co-operative Society Production Records",
            "Office of the Development Commissioner for Handlooms, Arani Silk Cluster Survey",
            "Oral Testimony of Arani and Cheyyar Kuzhi-Thari Master Weavers"
        ],
        "content": "# Pit-Loom Korvai Weft Interlocking, Contrast Temple Border Catching & Three-Shuttle Weaving\n\nIn **Arani** (ஆரணி), the silk town of the **Cheyyar river basin** in old **Tondai-Nadu**, the loom is not a machine that stands on the floor. It is a hole in the floor. The **kuzhi thari** (குழித்தறி) is a sunken pit loom: the frame sits over a waist-deep earthen pit, and the Arani weaver drops his legs into it to reach the treadles. The pit is the whole point. Its damp, cool, unventilated sub-floor air holds the **mulberry silk warp** at a humidity no Arani weaver can get above ground, and a dry warp is a broken warp.\n\n### 1. Two Weavers, One Saree (*ஒரு சேலை, இரு நெசவாளர்*)\n- An Arani korvai saree cannot be woven alone. The **periya nesavaalar** (master) and a second hand sit **shoulder to shoulder** in the same pit mouth. One commands the body, the other serves the two borders.\n- Output is brutal: **a hand-span a day**. A six-yard Arani silk saree with full korvai borders takes ten to fifteen days of two men in a pit.\n\n### 2. The Three Shuttles (*மூன்று நாடா*)\n- On **every single pick**, three shuttles cross in sequence: the **udal** (body) shuttle down the centre, and a **karai** (border) shuttle entering from each selvedge. The body weft is one colour, the two border wefts another.\n- The weave would simply fall into three loose strips if nothing joined them. Nothing does join them — except a hand.\n\n### 3. The Korvai Catch (*கோர்வை கொளுவுதல்*)\n- With the shed still **open**, the shuttles are halted at the colour boundary. The weaver reaches in and **catches** the body weft loop around the border weft loop, hooking one through the other like two linked fingers, then lets the reed beat them home together.\n- This hand catch, repeated on every pick for twenty thousand picks, is **korvai** (கோர்வை). The result is a **mechanical weft-to-weft interlock** along the colour line — no stitch, no overlap, no adhesive, no join.\n- Pull an Arani korvai border and the *silk* tears before the *boundary* opens. That is the test, and it is why the technique survived.\n\n### 4. Temple Border and Reku Edge (*கோவில் கரை, ரேகு*)\n- Where the interlock is stepped forward and back on a counted rhythm, the boundary itself becomes a **saw-tooth spire line** — the **reku** or **mokku** temple edge that reads as a row of miniature gopuram finials.\n- Arani's signature is a **plain or kattam-checked body with a heavy solid contrast korvai border**: arakku red body on mustard border, peacock-neck blue on parrot green. The contrast is total because the two colours were never in the same shuttle.\n\n### 5. Treadles and Beat (*மிதி, அடி*)\n- Four to six **mitthi** foot treadles hang in the pit, worked barefoot; the hands never leave the shuttles or the catch. The **reed beat** is deliberately light on border picks so the fresh interlock is not crushed before it seats.\n"
    },
    {
        "slug": "technology-zari-silver-gilt-thread-warping-and-jacquard-precursor-harnessing",
        "file": "technology-zari-silver-gilt-thread-warping-and-jacquard-precursor-harnessing.md",
        "category": "technology",
        "name_en": "Zari Pure Silver-Gilded Silk Warping, Jala Harnessing & Adai Design Card Drafting",
        "name_ta": "தூய வெள்ளி முலாம் ஜரிகைப் பாவு, ஜாலா தறி இணைப்பு மற்றும் அடை வடிவமைப்பு வரைவு முறை",
        "era": "Medieval to Modern Era",
        "year_start": 850,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The preparatory and figure-raising trades that stand behind every Arani handloom silk saree, carried out in the open lanes of Arani town before a single pick is woven: theru-pavu street warping, in which kilometre-long bouts of dyed mulberry silk and silver-gilt zari are walked out between pegs down an Arani side street, sized with boiled rice kanji, drawn end by end through the pannai reed and heald eyes, and beamed under even tension; and jala harnessing, the Arani figured-harness rig of hundreds of looped pattern cords hung in a canopy above the pit loom and pulled in sequence by a boy sitting on the loom beam, the hand-knotted analogue ancestor of the punched-card jacquard. The pattern itself is first drafted as an adai, a counted graph-paper design card translating a motif into lift-by-lift instructions for the jala cords.",
        "summary_ta": "ஒவ்வொரு ஆரணி கைத்தறிப் பட்டுச் சேலைக்கும் பின்னால் நிற்கும் முன்னேற்பாட்டுத் தொழில்கள், ஆரணி நகரத் தெருக்களில் நெசவு தொடங்கும் முன்பே நடப்பவை: தெரு பாவு — சாயம் ஏற்றிய மல்பெரி பட்டையும் வெள்ளி முலாம் ஜரிகையையும் ஆரணி சந்து முழுவதும் முளைகளுக்கு இடையே கிலோமீட்டர் நீளமாக நடந்து பாவு ஏற்றி, அரிசிக் கஞ்சி பூசி, ஒவ்வொரு நூலையும் பண்ணை மற்றும் கண்ணறைகளின் வழியே கோத்து, சமமான இழுவிசையில் பாவுக் கட்டையில் சுற்றுதல்; மேலும் ஜாலா இணைப்பு — குழித்தறிக்கு மேல் கூரை போல் தொங்கும் நூற்றுக்கணக்கான வடிவச் சுருள் கயிறுகளை, தறி மேல் அமர்ந்த சிறுவன் வரிசையாக இழுக்கும் ஆரணி வடிவத் தறி அமைப்பு — துளையிட்ட அட்டை ஜக்கார்டுக்கு முற்பட்ட கைமுடிச்சு மூதாதை. வடிவம் முதலில் அடை எனும் கட்டக் காகித வடிவமைப்பு வரைவாக எழுதப்பட்டு, ஜாலாக் கயிறுகளுக்கான ஒவ்வொரு தூக்கல் கட்டளையாக மாற்றப்படுகிறது.",
        "sources": [
            "Weavers Service Centre Kanchipuram, Arani Jala and Adai Drafting Documentation",
            "Monograph on the Silk Fabric Industry of the Madras Presidency",
            "Oral Testimony of Arani Theru-Pavu Warpers and Jala Cord Tiers"
        ],
        "content": "# Zari Pure Silver-Gilded Silk Warping, Jala Harnessing & Adai Design Card Drafting\n\nNothing is woven in **Arani** until the street has been used as a machine. The loom is in the pit; the **warp** is made outdoors.\n\n### 1. Theru-Pavu: Street Warping (*தெரு பாவு*)\n- Rows of **wooden pegs** are driven down an Arani side lane. A warper walks the lane again and again with a creel of bobbins on his shoulder, laying out **bouts of dyed mulberry silk** — commonly **4,000 to 6,000 ends** for a saree width — plus the separate **zari** ends that will ride in the border and pallu.\n- The silk is sized on the pegs with **boiled rice kanji** (rice starch), sometimes with a little coconut oil, brushed in and sun-dried. Sizing is what stops a filament warp fraying to fluff under twenty thousand reed beats.\n\n### 2. The Zari Itself (*ஜரிகை*)\n- Arani buys in **pure zari**: a flattened **silver-gilt badla ribbon** wound helically around a dyed silk core. The weaver's concern is not the metallurgy but the **handling** — zari is heavy, abrasive, and will cut a silk neighbour, so zari ends are given **their own healds, their own tension weights, and a slacker bout** than the silk beside them.\n- Border and **pallu** zari warps are therefore beamed **separately** from the body warp and let off at their own rate. A single beam for both guarantees a puckered border.\n\n### 3. Drawing-In and Beaming (*கோத்தல்*)\n- Each end is drawn **one by one** through its **heald eye** and then through a slot of the **pannai** reed — two people, two days, a lapse of one end visible in the cloth forever. The sized warp is then **beamed** under even tension, zari bouts weighted apart.\n\n### 4. Jala: The Harness Before the Jacquard (*ஜாலா*)\n- Above the pit hangs the **jala**: a canopy of **hundreds of looped pattern cords**, each tied to a bunch of warp ends that must rise together for one line of the motif. The cords are knotted into a **figure harness** that physically stores the design.\n- A **drawboy** perches on the loom beam and pulls the cords **in sequence**, one loop per pick, calling the count with the weaver. This is a hand-knotted, fully analogue **ancestor of the punched-card jacquard** — same job, cords instead of cards, a boy instead of a cylinder.\n- Retying a jala for a new design takes **days**, which is why an Arani motif, once hung, stays in production for years.\n\n### 5. Adai: The Design Card (*அடை*)\n- Before any cord is tied, the motif is drafted as an **adai** — a counted **graph-paper design card** in which every square is one warp-by-weft intersection. The designer converts rudraksham, mango, annam swan and gopuram motifs into a **lift-by-lift instruction set**.\n- The adai is the Arani trade's **written code**; the jala is its **compiled form**; the saree is the output.\n"
    },
    {
        "slug": "artifact-arani-handloom-pure-mulberry-silk-sarees-and-temple-border-dhotis",
        "file": "artifact-arani-handloom-pure-mulberry-silk-sarees-and-temple-border-dhotis.md",
        "category": "artifact",
        "name_en": "Arani Handloom Pure Mulberry Silk Sarees, Contrast Korvai Borders & Gold Zari Dhotis",
        "name_ta": "ஆரணி கைத்தறி தூய மல்பெரி பட்டுச் சேலைகள், கோர்வை கரைகள் மற்றும் தங்க ஜரிகை வேட்டிகள்",
        "era": "Medieval to Modern Era",
        "year_start": 1000,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The finished woven goods that leave Arani town: the Arani pattu saree, a six-yard or nine-yard madisar length of pure Bombyx mori mulberry silk weighing a comparatively light 380 to 600 grams, built as a plain or kattam-checked body scattered with small butta motifs and finished with a solid contrast korvai border and a heavy zari pallu; the lighter Arani plain-body silk sold as everyday and office wear that made the town the volume silk market of northern Tamil Nadu; and the men's goods, namely the gold zari-bordered pattu veshti dhoti, the matching angavastram shoulder cloth and the temple-border bridal set still mandatory at Tondai-Nadu weddings. Each piece carries its loom marks: the Arani selvedge, the interlocked korvai colour line, the petni-joined pallu, and the handloom mark issued against the Arani silk saree Geographical Indication.",
        "summary_ta": "ஆரணி நகரத்திலிருந்து வெளியேறும் முடிவுற்ற நெசவுப் பொருட்கள்: ஆரணி பட்டுச் சேலை — ஆறு முழம் அல்லது ஒன்பது முழ மடிசார் நீளத்தில், தூய பாம்பிக்ஸ் மோரி மல்பெரி பட்டில், ஒப்பீட்டளவில் இலகுவான 380 முதல் 600 கிராம் எடையில், வெற்று அல்லது கட்டம் போட்ட உடல் மேல் சிறு புட்டாக்கள் சிதறியும், திண்மையான முரண் கோர்வை கரையும் கனமான ஜரிகை முந்தானையும் கொண்டு நெய்யப்பட்டது; நாளாந்த மற்றும் அலுவலக உடைக்காக விற்கப்படும் இலகுவான ஆரணி வெற்று உடல் பட்டு, இதுவே வட தமிழ்நாட்டின் மொத்தப் பட்டுச் சந்தையாக இந்நகரை மாற்றியது; மேலும் ஆண்களுக்கான தங்க ஜரிகைக் கரை பட்டு வேட்டி, பொருந்திய அங்கவஸ்திரம், தொண்டைநாட்டுத் திருமணங்களில் இன்றும் கட்டாயமான கோவில் கரை மணமகள் தொகுதி. ஒவ்வொரு துணியும் தன் தறிச் சுவடுகளைச் சுமக்கிறது: ஆரணி ஓரச் சரம், பிணைந்த கோர்வை நிற எல்லை, பேட்னி இணைப்பு முந்தானை, மற்றும் ஆரணி பட்டுச் சேலைப் புவிசார் குறியீட்டின் கைத்தறி முத்திரை.",
        "sources": [
            "Geographical Indications Registry India, Arani Silk Saree Application Dossier",
            "Co-optex Tamil Nadu Handloom Weavers Co-operative Society Product Catalogue",
            "Government Museum Chennai, Textile and Costume Gallery"
        ],
        "content": "# Arani Handloom Pure Mulberry Silk Sarees, Contrast Korvai Borders & Gold Zari Dhotis\n\nWhat actually comes out of the **Arani** pit looms is a short list of objects, each immediately identifiable in the hand.\n\n### 1. The Arani Pattu Saree (*ஆரணி பட்டுச் சேலை*)\n- Pure **Bombyx mori mulberry silk**, woven **six yards** (or the **nine-yard madisar** for ritual wear), finished weight **380 to 600 grams**. This lightness is Arani's commercial identity: a genuine korvai silk saree that can be worn to work, not a two-kilogram heirloom.\n- Structure is consistent: a **plain or kattam (checked) body** sprinkled with **small buttas**, a **solid contrast korvai border** on both selvedges, and a **heavier zari pallu** at one end.\n- Classic Arani colour pairs are deliberately violent: **arakku** lac-red body with mustard border, **mayil kazhuthu** peacock-neck blue with parrot green, elephant grey with pink.\n\n### 2. Marks of the Loom\n- A genuine piece shows an **interlocked korvai colour line** with the two wefts visibly linked when held to light, a **petni-joined pallu** where the body warp was knotted end-to-end to the pallu warp, a firm **hand-thrown selvedge**, and the **Handloom Mark** issued under the **Arani silk saree Geographical Indication**.\n- The reverse of the border shows **no floats, no cut threads and no stitching** — the single fastest way to separate an Arani handloom from a powerloom imitation.\n\n### 3. Men's Goods (*பட்டு வேட்டி, அங்கவஸ்திரம்*)\n- The **pattu veshti** (silk dhoti) with a **gold zari border**, usually eight or nine cubits, with the matching **angavastram** shoulder cloth. Plain cream or off-white ground, zari karai of one, two or four inches.\n- The **temple-border bridal set** — saree, veshti and angavastram woven as a matched suite — remains effectively **mandatory** at Tondai-Nadu weddings, and is the single largest order category in Arani.\n\n### 4. Trade Forms\n- Arani also ships **grey and semi-finished pieces**, **pallu-only lengths**, and **blouse bits** cut from the same warp, so a buyer in Chennai or Bengaluru receives a matched set from one beam.\n"
    },
    {
        "slug": "artifact-throw-shuttles-reed-combs-and-wooden-pit-loom-harness-frames",
        "file": "artifact-throw-shuttles-reed-combs-and-wooden-pit-loom-harness-frames.md",
        "category": "artifact",
        "name_en": "Rosewood Throw Shuttles, Split-Bamboo Reed Combs, Foot Treadles & Loom Harness Frames",
        "name_ta": "ஈட்டி மரத் தறி நாடாக்கள், மூங்கில் பண்ணைகள், மிதி பலகைகள் மற்றும் தறிச் சட்டகங்கள்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The hardware assemblage of the Arani kuzhi-thari pit loom, every piece of it made by village carpenters and still found in Arani weaving sheds: boat-shaped throw shuttles (nadaa) hollowed from rosewood, ebony or tamarind with brass-shod tips, a steel pirn spindle and a porcupine-quill or horn eyelet worn glassy by silk; split-bamboo reed combs (pannai) whose hundreds of fine dents are bound in beeswax and twine and graded by ends-per-inch count; the paired heald shafts of looped cotton eyes, the hanging jala pattern cord canopy and the lingo pulley rollers; four to six hanging mitthi foot treadles worked barefoot inside the pit; and the loom carcass itself of palmyra or casuarina posts sunk into the earth around the pit with a warp beam, cloth beam, ratchet, temple stretcher, stone or brick tension weights and a coconut-shell oil cup.",
        "summary_ta": "ஆரணிக் குழித்தறியின் கருவித் தொகுதி, ஒவ்வொன்றும் ஊர்த் தச்சரால் செய்யப்பட்டு இன்றும் ஆரணி நெசவுக் கொட்டகைகளில் காணப்படுபவை: ஈட்டி, கருங்காலி அல்லது புளிய மரத்தில் குடைந்த படகு வடிவ எறி நாடாக்கள், பித்தளை முனைகள், எஃகுக் கதிர், பட்டால் பளபளப்பாகத் தேய்ந்த முள்ளம்பன்றி முள் அல்லது கொம்புக் கண்; நூற்றுக்கணக்கான நுண் பற்களை மெழுகும் நூலும் கொண்டு கட்டிய பிளவு மூங்கில் பண்ணைகள், அங்குல நூல் எண்ணிக்கையால் தரம் பிரிக்கப்பட்டவை; சுருள் பருத்திக் கண்கள் கொண்ட இரட்டைக் கண்ணறைச் சட்டங்கள், தொங்கும் ஜாலா வடிவக் கயிற்றுக் கூரை மற்றும் கப்பிகள்; குழிக்குள் வெறுங்காலால் இயக்கப்படும் நான்கு முதல் ஆறு தொங்கு மிதி பலகைகள்; மேலும் குழியைச் சுற்றி மண்ணில் புதைக்கப்பட்ட பனை அல்லது சவுக்குக் கம்பத் தறிச் சட்டகம், பாவுக் கட்டை, துணிக் கட்டை, பல்சக்கரம், விரிவுக் கோல், கல் அல்லது செங்கல் இழுவிசைச் சுமைகள், தேங்காய் ஓட்டு எண்ணெய்க் கிண்ணம்.",
        "sources": [
            "Government Museum Chennai, Ethnographic Handloom Equipment Collection",
            "Weavers Service Centre Kanchipuram, Loom Accessory Inventory",
            "Oral Testimony of Arani Loom Carpenters and Pannai Reed Makers"
        ],
        "content": "# Rosewood Throw Shuttles, Split-Bamboo Reed Combs, Foot Treadles & Loom Harness Frames\n\nThe **kuzhi thari** of **Arani** is almost entirely **wood, bamboo, cotton cord and stone**. Not one part of it was ever bought from a factory.\n\n### 1. Throw Shuttles (*நாடா*)\n- The **nadaa** is a **boat-shaped block** hollowed from **rosewood (eetti), ebony (karungali) or tamarind**, 30 to 40 cm long, its tips **shod in brass** so a dropped shuttle does not split.\n- Inside, a **steel spindle** holds the pirn of weft. The thread leaves through an **eyelet of porcupine quill, buffalo horn or glass bead**, deliberately chosen because silk polishes it **glassy** instead of letting it abrade the yarn.\n- An Arani loom needs **three** matched shuttles in constant use — one body, two border — plus spares, and a weaver knows each by weight in the dark.\n\n### 2. Reed Combs (*பண்ணை*)\n- The **pannai** is the beating comb: **hundreds of fine dents split from seasoned bamboo**, laid between twin top and bottom ribs and bound with **twine set in beeswax or lac**.\n- Reeds are **graded by ends per inch**; a weaver keeps a rack of them, coarse for cotton bits and very fine for a dense Arani silk body. A sprung dent streaks the cloth, so reeds are replaced, not repaired.\n\n### 3. Healds, Jala Cords and Rollers (*கண்ணறை, ஜாலா*)\n- **Heald shafts** carry rows of hand-looped **cotton eyes**, one per warp end, hung from **lingo pulley rollers** over the loom. Above them hangs the **jala canopy** of pattern cords.\n\n### 4. Treadles (*மிதி*)\n- **Four to six mitthi treadles** hang on cords into the pit, worked **barefoot**; the toes learn the order so the hands are never taken off the shuttles or the korvai catch.\n\n### 5. Frame, Beams and Weights\n- The carcass is **palmyra or casuarina posts rammed into the earth** at the four corners of the pit, carrying the **warp beam**, the **cloth beam with its ratchet and pawl**, and a bamboo **temple stretcher** that holds the cloth to width.\n- Let-off tension is nothing but **hung stones or brick bundles** on a cord — adjusted by the weaver's hand, by feel, all day. A **coconut-shell oil cup** sits wedged in the frame for the shuttle race.\n"
    },
    {
        "slug": "concept-warp-weft-interlocking-mechanics-and-color-boundary-tensile-integrity",
        "file": "concept-warp-weft-interlocking-mechanics-and-color-boundary-tensile-integrity.md",
        "category": "concept",
        "name_en": "Warp-Weft Boundary Interlocking Friction Mechanics, Tensile Cohesion & Silk Fiber Crystallinity",
        "name_ta": "பாவு-ஊடை எல்லைப் பிணைப்பு உராய்வு விசை, இழுவிசை உறுதி மற்றும் பட்டு இழை படிகவியல் கோட்பாடு",
        "era": "Ancient to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "science",
        "summary_en": "The textile mechanics that explain why a hand-caught Arani korvai colour boundary does not come apart: at the body-to-border junction the two wefts form a mutually threaded loop pair, so a pull across the boundary is resisted not by any adhesive or stitch but by yarn-on-yarn capstan friction inside the loop, where tension in one leg of the loop multiplies the normal force clamping the other and the slip threshold rises exponentially with wrap angle. The dossier covers how this converts an otherwise free colour seam into a load-bearing shear-resistant junction, how crimp interchange and the reed beat preload the interlock, why a lapped or overlapped border instead fails in progressive pull-out, and how the beta-pleated sheet crystallinity of degummed Bombyx mori fibroin, roughly fifty to sixty percent crystalline with a high elastic modulus and only fifteen to twenty percent extension at break, supplies the stiff low-creep legs the friction lock needs.",
        "summary_ta": "ஆரணிக் கோர்வையின் கைப் பிணைப்பு நிற எல்லை பிரியாததற்கான நெசவுப் பொறிமுறை விளக்கம்: உடல்-கரை சந்திப்பில் இரு ஊடைகளும் ஒன்றினுள் ஒன்று கோக்கப்பட்ட சுருள் இணையை உருவாக்குகின்றன; எனவே எல்லையைக் குறுக்காக இழுக்கும் விசையை எதிர்ப்பது பசையோ தையலோ அல்ல, சுருளுக்குள் நிகழும் நூல்-மேல்-நூல் கப்ஸ்டன் உராய்வே. சுருளின் ஒரு காலில் உள்ள இழுவிசை மற்றொன்றை அழுத்தும் செங்குத்து விசையைப் பெருக்குகிறது, சுற்று கோணத்துக்கு ஏற்ப நழுவல் வரம்பு படிமுறையாக உயர்கிறது. இந்தத் தொகுப்பு, தளர்வான நிறச் சந்திப்பு எவ்வாறு சுமை தாங்கும் தெறி-எதிர்ப்புச் சந்திப்பாக மாறுகிறது, நெளிவு பரிமாற்றமும் பண்ணை அடியும் எவ்வாறு பிணைப்பை முன்னழுத்துகின்றன, மேற்பொருத்து அல்லது மடிப்புக் கரை எவ்வாறு படிப்படியான வெளியிழுப்பில் தோல்வியடைகிறது, மேலும் பசைநீக்கப்பட்ட பட்டு ஃபைப்ரோயினின் ஐம்பது முதல் அறுபது விழுக்காடு படிகத் தன்மை, உயர் மீள்தன்மைக் கெழு, பதினைந்து முதல் இருபது விழுக்காடு மட்டுமே நீட்சி ஆகியவை உராய்வுப் பிணைப்புக்குத் தேவையான விறைப்பான குறை-நெகிழ்வுக் கால்களை எவ்வாறு வழங்குகின்றன என்பதை விளக்குகிறது.",
        "sources": [
            "Textile Research Journal, Mechanics of Interlocked Weft Junctions in Handwoven Fabrics",
            "Indian Institute of Technology Delhi, Department of Textile Technology Studies",
            "ASTM D5034 Grab Test Protocols Applied to Handloom Border Seams"
        ],
        "content": "# Warp-Weft Boundary Interlocking Friction Mechanics, Tensile Cohesion & Silk Fiber Crystallinity\n\nThe **Arani korvai** border poses a question the weaver never asks and the engineer cannot avoid: **what holds the colour boundary together?** There is no stitch, no adhesive, no overlap. There is a hand catch. Why does it hold?\n\n### 1. The Junction Is a Threaded Loop Pair\n- At the colour line, the **body weft** turns back on itself and the **border weft** is passed **through** that turn before it too turns back. The two wefts are **mutually threaded** — a linked loop pair, like two fingers hooked together.\n- Crucially the junction is **not a knot**. It can be undone in principle. It simply never is, because of friction.\n\n### 2. Capstan Friction: Why the Loop Locks\n- A pull across the boundary tries to **drag one loop through the other**. The loop wraps the opposing yarn through a substantial **wrap angle**, and the governing relation is the **capstan equation**: the holding force rises **exponentially with wrap angle times the yarn-on-yarn coefficient of friction**.\n- The feedback is what matters: **tension in one leg of the loop multiplies the normal force clamping the other**. Load the border and the border clamps itself harder. The **slip threshold** climbs with the very force trying to break it. This is a **self-locking junction**.\n- Silk's scroop and its filament-to-filament contact give a useful yarn-on-yarn **mu of roughly 0.2 to 0.3** — low enough to weave, high enough to lock.\n\n### 3. Preload: Crimp Interchange and the Reed Beat\n- The **reed beat** drives the fresh interlock against the fell of the cloth, setting an initial **preload** in the loop pair before any garment load exists.\n- Thereafter **crimp interchange** keeps it tight: tension applied along the warp flattens warp crimp and forces weft crimp **up**, which shortens the weft path and **pulls the loops tighter**. The boundary tightens under drape and under wear.\n\n### 4. Why the Alternatives Fail\n- A **lapped or overlapped** border, where the two colours merely run past each other for a few centimetres, has no threaded loop. It carries load only by **inter-yarn friction over the lap**, and fails by **progressive pull-out**: the lap creeps, then opens, then gapes. This is exactly the failure a cheap imitation border shows after a few washes.\n- A **stitched** join concentrates stress at the needle line and tears the silk. The interlock distributes load along **every pick** of the boundary instead — twenty thousand small locks in series rather than one seam.\n\n### 5. The Fibre Underneath (*ஃபைப்ரோயின் படிகத் தன்மை*)\n- The friction lock only works with a **stiff, low-creep** yarn. Degummed **Bombyx mori fibroin** supplies it: the antiparallel **beta-pleated sheet** regions give roughly **50 to 60 percent crystallinity**, a high **elastic modulus**, tenacity in the region of **4 to 5 grams per denier**, and **only 15 to 20 percent extension at break**.\n- A high-extension, high-creep yarn would simply **relax out of the loop** over months. Silk does not relax; the geometry the weaver's hand set in the shed is still the geometry a century later, which is why museum korvai borders are intact while their stitched contemporaries are not.\n"
    },
    {
        "slug": "concept-tondainadu-cheyyar-river-water-mineral-content-and-silk-degumming-terroir",
        "file": "concept-tondainadu-cheyyar-river-water-mineral-content-and-silk-degumming-terroir.md",
        "category": "concept",
        "name_en": "Tondai-Nadu Cheyyar River Hydro-Mineral Profile, Alkaline Sericin Degumming & Luster Terroir",
        "name_ta": "தொண்டைநாட்டுச் செய்யாற்று நீர் கனிம வளம், கார செரிசின் பசைநீக்கம் மற்றும் பட்டு பளபளப்பு சூழலியல்",
        "era": "Ancient to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Why the silk finished at Arani takes a particular shine, read as a question of local water: the Cheyyar or Seyyaru river and the Kamandala Naganadhi that drain the Javadi and Jawadhu foothills into the Palar system carry a moderately hard calcium-magnesium bicarbonate water over this Tondai-Nadu granite-gneiss and red loam terrain, and the shallow river-bed sand wells and open dug wells of the Arani silk lanes draw it at roughly 180 to 350 ppm total hardness with a mildly alkaline pH of 7.4 to 8.3 and useful carbonate buffering. That buffering is exactly what an open-pan sericin degumming bath wants, because it holds the kettle near pH 9.5 to 10 while the soap-nut and soda-ash lye strips the 22 to 25 percent gum coat off the fibroin without ever spiking alkaline enough to hydrolyse and dull the filament; the dossier also covers the hardness penalty of calcium soap scum, the monsoon seasonality of the Arani water table, and how dyers switch to rain-filled tank water or soft rinse water for the critical final rinse that fixes luster.",
        "summary_ta": "ஆரணியில் பட்டுக்கு ஒரு தனித்த பளபளப்பு வருவது ஏன் என்பதை உள்ளூர் நீரின் கேள்வியாகப் படிக்கும் தொகுப்பு: ஜவ்வாதி மலை அடிவாரத்திலிருந்து பாலாறு அமைப்பை நோக்கி வடியும் செய்யாறு மற்றும் கமண்டல நாகநதி, இந்தத் தொண்டைநாட்டுப் பாறை-கிரானைட் மற்றும் செம்மண் நிலப் பரப்பின் மேல் மிதமான கடினத்தன்மை கொண்ட கால்சியம்-மெக்னீசியம் பைகார்பனேட் நீரைக் கொண்டு வருகின்றன; ஆரணிப் பட்டுத் தெருக்களின் ஆற்றுமணல் கிணறுகளும் திறந்த கிணறுகளும் அதை ஏறத்தாழ 180 முதல் 350 பிபிஎம் மொத்தக் கடினத்தன்மையிலும், 7.4 முதல் 8.3 வரையான மெல்லிய கார pH இலும், பயனுள்ள கார்பனேட் தாங்குதிறனுடனும் எடுக்கின்றன. திறந்த பாத்திர செரிசின் பசைநீக்கத் தொட்டிக்கு வேண்டியது அதே தாங்குதிறன்தான்; பூவந்திக் கொட்டையும் சோடா உப்புக் காரமும் ஃபைப்ரோயின் மேலுள்ள 22 முதல் 25 விழுக்காடு பசை உறையை நீக்கும்போது, இழையை நீராற்பகுத்து மங்கலாக்கும் அளவு கார அதிர்வு ஏறாமல் கொப்பரையை pH 9.5 முதல் 10 அருகே நிலைப்படுத்துகிறது. கால்சியம் சோப்புக் கசடின் பாதிப்பு, ஆரணி நிலத்தடி நீரின் பருவகாலத் தன்மை, மேலும் பளபளப்பை நிலைப்படுத்தும் இறுதிக் கழுவலுக்குச் சாயக்காரர் மழைநீர் ஏரி நீருக்கு மாறுவது ஆகியவையும் இதில் அடங்கும்.",
        "sources": [
            "Central Ground Water Board, Palar and Cheyyar Sub-Basin Hydrogeology Reports",
            "Tamil Nadu Water Supply and Drainage Board, Tiruvannamalai District Water Quality Data",
            "Central Silk Board, Degumming Bath Water Quality Guidelines"
        ],
        "content": "# Tondai-Nadu Cheyyar River Hydro-Mineral Profile, Alkaline Sericin Degumming & Luster Terroir\n\nAsk an old **Arani** dyer why his silk shines and he will not talk about chemistry. He will point at a **well**.\n\n### 1. The Water That Reaches Arani (*செய்யாறு, கமண்டல நாகநதி*)\n- The **Cheyyar** (Seyyaru) and the **Kamandala Naganadhi** drain the **Javadi / Jawadhu foothills** eastward into the **Palar** system, crossing the **granite-gneiss and red loam** country of old **Tondai-Nadu**.\n- These are **seasonal rivers**: surface flow in the northeast monsoon, and for the rest of the year a **sand bed** that works as a filter and a reservoir. Arani's silk lanes draw from **river-bed sand wells and open dug wells** in that bed.\n- Typical draw: **total hardness 180 to 350 ppm** as calcium carbonate, **pH 7.4 to 8.3**, dominated by **calcium-magnesium bicarbonate** with real **carbonate buffering capacity**. Moderately hard, mildly alkaline, well buffered.\n\n### 2. Why a Degumming Kettle Wants Exactly That\n- Raw silk arrives coated in **sericin gum**, **22 to 25 percent of its weight**, stiff and dull. Degumming boils it off in an open pan with **poovanthi soap-nut** and **soda-ash lye** at **90 to 98 degrees Celsius** for about an hour.\n- The bath must sit near **pH 9.5 to 10**. Below that the gum will not leave; **above** it the alkali starts **hydrolysing the fibroin itself**, and a hydrolysed filament is weak, fuzzy and permanently **dull**.\n- Soft, unbuffered water lets a careless lye addition **spike** straight past that ceiling. The **bicarbonate buffering** of Arani well water resists the spike: the pan drifts up and holds. The weaver's margin for error is the river's gift.\n\n### 3. The Hardness Penalty\n- Hardness is not free. Calcium and magnesium react with soap to throw an insoluble **lime-soap scum** that deposits on the skein, greying the white and **blocking even dye uptake**.\n- So the trade **splits its water**: hard well water for the **degumming boil**, where buffering is worth the scum, and **soft water for the rinse**, where scum is fatal.\n\n### 4. The Luster Rinse (*பளபளப்புக் கழுவல்*)\n- Luster is a **surface optics** property: a clean, smooth, scum-free triangular fibroin filament is a **prism**, and it is the final rinse that decides whether that surface is clean.\n- Arani dyers therefore keep **rain-filled tank water** or softened rinse water for the **last rinse**, sometimes finished with a trace of **acetic acid or tamarind sourwater** to neutralise residual alkali and brighten the hand.\n\n### 5. Seasonality (*பருவகாலம்*)\n- The **water table** under the Arani sand beds rises after the northeast monsoon and drops hard by **May and June**, when hardness and dissolved solids climb. Old dyers timed the year's best **white and pale shades** for the post-monsoon months and left the deep reds and blacks for the dry season — an unwritten **terroir calendar** for silk.\n"
    },
    {
        "slug": "concept-sangam-aristocratic-kalingam-silk-drapery-and-chola-weaving-guilds",
        "file": "concept-sangam-aristocratic-kalingam-silk-drapery-and-chola-weaving-guilds.md",
        "category": "concept",
        "name_en": "Sangam Aristocratic Kalingam Silk Drapery, Royal Regalia & Medieval Chola Kaikkolar Guilds",
        "name_ta": "சங்ககால உயர்குடி கலிங்கப் பட்டாடை, அரச அணிகலன் மற்றும் இடைக்காலச் சோழர் நெசவாளர் வணிகக் குழுக்கள்",
        "era": "Sangam Era to Medieval Era",
        "year_start": -300,
        "year_end": 1300,
        "thinai": "marutham",
        "summary_en": "The social history of costly woven drapery in the Tamil country, traced through one word and one institution. The word is kalingam, the Sangam and post-Sangam term for the expensive imported or finely woven garment length worn only by aristocracy, a word that sits in the classical wardrobe lexicon beside thukil, aruvai, nunnool fine-count cloth and pattadai silk, and that marks the wearer's rank as plainly as an ornament: the kalingam of the patron chieftain, the drapery of a Vel-Pari or a Chera king, the garment given as paricil gift to a bard, the cloth of royal regalia at coronation, and the deity vastra draped on a temple bronze. The institution is the medieval weaving guild that industrialised that demand, the Kaikkolar and Sengundar weaver corporations and their Saliyar and Pattu-Saliyar counterparts who, under Chola and later Vijayanagara charters, held loom privileges, paid the thari-irai loom levy, sat inside the Ayyavole Ainnurruvar merchant federation, occupied dedicated weaver quarters around temples, and converted aristocratic drapery from tribute into a taxed trade.",
        "summary_ta": "தமிழகத்தில் விலையுயர்ந்த ஆடைகளின் சமூக வரலாறு, ஒரு சொல்லையும் ஒரு நிறுவனத்தையும் கொண்டு பின்தொடரப்படுகிறது. சொல் கலிங்கம் — உயர்குடியினர் மட்டுமே அணிந்த விலையுயர்ந்த இறக்குமதி அல்லது நுண்ணிய நெசவு ஆடை முழத்துக்கான சங்க மற்றும் சங்கம் மருவிய கால வழக்கு; துகில், அருவை, நுண்ணூல், பட்டாடை ஆகியவற்றுடன் செந்தமிழ் ஆடைச் சொற்களில் இடம்பெறுவது; அணிகலன் போலவே அணிந்தவரின் குடிநிலையை வெளிப்படுத்துவது: வள்ளல் தலைவனின் கலிங்கம், வேள்பாரி அல்லது சேர மன்னனின் பட்டாடை, பாணனுக்குப் பரிசிலாக அளிக்கப்பட்ட ஆடை, முடிசூட்டு விழாவின் அரச அணிகலன் ஆடை, கோயில் வெண்கலத் திருமேனிக்கு அணியப்பட்ட வஸ்திரம். நிறுவனம் என்பது அந்தத் தேவையைத் தொழிலாக மாற்றிய இடைக்கால நெசவுக் குழுக்கள் — கைக்கோளர், செங்குந்தர் நெசவாளர் அமைப்புகள், அவற்றின் சாலியர் மற்றும் பட்டுச் சாலியர் இணையினர்; சோழர் மற்றும் பின்னர் விஜயநகரப் பட்டயங்களின் கீழ் தறி உரிமைகளைப் பெற்று, தறி இறையைச் செலுத்தி, ஐயவோளே ஐந்நூற்றுவர் வணிகக் கூட்டமைப்பில் அங்கம் வகித்து, கோயில்களைச் சுற்றிய நெசவாளர் சேரிகளில் வாழ்ந்து, உயர்குடி ஆடையைத் திறையிலிருந்து வரிவிதிக்கப்பட்ட வணிகமாக மாற்றினர்.",
        "sources": [
            "South Indian Inscriptions, Chola Weaver Guild and Thari-Irai Loom Levy Charters",
            "Sangam Lexicon Studies on Kalingam, Thukil and Aruvai Garment Terminology",
            "Noboru Karashima and Studies on Medieval South Indian Weaver Corporations"
        ],
        "content": "# Sangam Aristocratic Kalingam Silk Drapery, Royal Regalia & Medieval Chola Kaikkolar Guilds\n\nTwo things made fine woven drapery a **historical force** in the Tamil country rather than a craft curiosity: a **word** and a **guild**.\n\n### 1. Kalingam: The Aristocrat's Cloth (*கலிங்கம்*)\n- **Kalingam** is the classical Tamil term for a **costly garment length** — either imported from the Kalinga coast or woven to that standard — and in the Sangam and post-Sangam wardrobe it denotes **rank**, not merely cloth. A **kalingam** is what a chieftain wears, never a herdsman.\n- It sits in a precise lexical family: **thukil** (துகில்), **aruvai** (அருவை), **nunnool** (நுண்ணூல், fine-count cloth) and **pattadai** (பட்டாடை, silk drapery). Classical Tamil distinguishes these as carefully as it distinguishes weapons.\n- Drapery functions as **regalia**. The **kalingam** of a patron, the **pattadai** of a Chera or Pandya king, the garment draped at a **coronation**, and the **vastra** given to a temple bronze are all the same statement: cloth as **visible sovereignty**.\n\n### 2. Cloth as Gift and Tribute (*பரிசில், திறை*)\n- In the **paricil** economy of the bardic poems, a patron's gift to a **panar** bard is food, gold, a chariot — and **cloth**. The garment is portable, rankable wealth, and the poet records its fineness as the measure of the giver's generosity.\n- Early drapery of this grade therefore moved as **tribute and gift**, not as market goods. Demand existed; an industry did not.\n\n### 3. The Guilds That Industrialised It (*கைக்கோளர், சாலியர்*)\n- From roughly the **ninth century** the **Kaikkolar** and **Sengundar** weaver corporations, with their **Saliyar** and **Pattu-Saliyar** silk-weaving counterparts, organised the trade as a **corporate body** with assemblies, common funds, temple trusteeships and internal courts.\n- **Chola** charters, later renewed under **Vijayanagara** and the Nayaks, granted them **loom privileges and residential quarters** — dedicated **weaver streets** beside major temples — in exchange for the **thari-irai** (தறி இறை), the per-loom levy. Inscriptions fix loom counts, rates and exemptions in stone.\n- Many weaver bodies sat inside the great merchant federation **Ayyavole Ainnurruvar** (the Five Hundred of Ayyavole) and the **Thisai Ayirathu Ainnurruvar**, linking a village loom to Indian Ocean export.\n\n### 4. What Changed\n- Under the guilds, aristocratic drapery stopped being an object of **tribute** and became a **taxed, contracted, exported trade** with named producers, fixed levies and temple patronage.\n- The lineages that later filled the silk towns of northern Tamil Nadu — the weaver quarters of the **Tondai-Nadu** belt among them — descend institutionally from exactly these corporations, which is why a modern weavers co-operative still looks structurally like a medieval guild: common purchase, common sale, internal discipline, temple attachment.\n"
    },
    {
        "slug": "institution-arani-traditional-padmasaliyar-handloom-silk-weavers-guilds",
        "file": "institution-arani-traditional-padmasaliyar-handloom-silk-weavers-guilds.md",
        "category": "institution",
        "name_en": "Arani Traditional Padmasaliyar & Devanga Master Silk Weaving Guilds and Cooperative Cottages",
        "name_ta": "ஆரணி பாரம்பரிய பத்மசாலியர் மற்றும் தேவாங்கர் பட்டு நெசவு வணிகக் குழுக்கள் மற்றும் கூட்டுறவுப் பட்டறைகள்",
        "era": "Medieval to Modern Era",
        "year_start": 1000,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The human organisation of the Arani silk trade across three overlapping layers. First the hereditary weaving communities themselves, the Padmasaliyar and Pattu-Saliyar silk-weaver lineages alongside Devanga, Sengunthar Kaikkolar and Sedan families, whose households hold the kula-thozhil craft as caste occupation, run the pit loom in the front room of the dwelling, and train children at the pirn-winder before the loom. Second the master-weaver or sethu system, the putting-out network in which a financing master buys zari and degummed silk in bulk, drafts the adai design, hands out warped beams to scores of household looms on piece rates, and takes back finished sarees for the Arani Big Bazaar Street wholesale market. Third the co-operative layer, the Arani silk handloom weavers co-operative production and sale societies federated to Co-optex, which supply yarn at controlled rates, pay wages against delivery, administer the Handloom Mark and Geographical Indication, operate welfare, thrift and pension schemes, and exist precisely to break the master weaver's monopoly on credit.",
        "summary_ta": "ஆரணிப் பட்டுத் தொழிலின் மனித அமைப்பு மூன்று அடுக்குகளாக விரிகிறது. முதலில் பரம்பரை நெசவுச் சமூகங்கள் — பத்மசாலியர், பட்டுச் சாலியர் பட்டு நெசவு வழித்தோன்றல்கள், அவர்களுடன் தேவாங்கர், செங்குந்தர் கைக்கோளர், சேடர் குடும்பங்கள்; இவர்களின் வீடுகள் குலத்தொழிலைச் சாதித் தொழிலாகக் கொண்டு, வீட்டு முன்னறையிலேயே குழித்தறியை இயக்கி, தறிக்கு முன்பே குழந்தைகளைக் கதிர் சுற்றும் பணியில் பழக்குகின்றன. இரண்டாவது தலைமை நெசவாளர் அல்லது சேட்டு முறை — ஜரிகையையும் பசைநீக்கிய பட்டையும் மொத்தமாக வாங்கி, அடை வடிவமைப்பை வரைந்து, பாவு ஏற்றிய கட்டைகளை பல்லாயிரம் வீட்டுத் தறிகளுக்குக் கூலி அடிப்படையில் வழங்கி, முடிந்த சேலைகளை ஆரணி பெரிய பஜார் தெரு மொத்த வணிகச் சந்தைக்குத் திரும்பப் பெறும் வெளிவழங்கல் வலையமைப்பு. மூன்றாவது கூட்டுறவு அடுக்கு — கோஆப்டெக்ஸுடன் இணைந்த ஆரணிப் பட்டுக் கைத்தறி நெசவாளர் கூட்டுறவு உற்பத்தி மற்றும் விற்பனைச் சங்கங்கள்; கட்டுப்பாட்டு விலையில் நூல் வழங்கி, ஒப்படைப்புக்கு ஊதியம் தந்து, கைத்தறி முத்திரையையும் புவிசார் குறியீட்டையும் நிர்வகித்து, நலன், சேமிப்பு, ஓய்வூதியத் திட்டங்களை இயக்கி, தலைமை நெசவாளரின் கடன் ஏகபோகத்தை உடைக்கவே உருவானவை.",
        "sources": [
            "Registrar of Co-operative Societies Tamil Nadu, Handloom Weavers Society Registers",
            "Census of India Handloom Census, Tiruvannamalai District Weaver Household Returns",
            "Oral Testimony of Arani Padmasaliyar and Devanga Master Weaver Families"
        ],
        "content": "# Arani Traditional Padmasaliyar & Devanga Master Silk Weaving Guilds and Cooperative Cottages\n\nA pit loom is cheap. **Silk and zari are not.** Everything about how **Arani** is organised follows from that one fact: the weaver owns the skill and the loom, somebody else owns the **working capital**.\n\n### 1. The Weaving Communities (*குலத்தொழில்*)\n- Arani's looms belong overwhelmingly to hereditary weaving lineages: the **Padmasaliyar** and **Pattu-Saliyar** silk weavers, with **Devanga**, **Sengunthar / Kaikkolar** and **Sedan** families alongside them.\n- The craft is held as **kula thozhil** — caste occupation passed in the household. The **kuzhi thari** sits in the **front room of the dwelling**, not in a workshop; the house *is* the factory.\n- Children start at the **pirn winder (raatchai)** and the warping pegs, graduate to throwing a single shuttle, and only years later are trusted with a **korvai catch**, where one careless pick ruins a saree.\n\n### 2. The Master Weaver / Sethu System (*தலைமை நெசவாளர்*)\n- The **master weaver** finances the trade. He buys **degummed silk and pure zari** in bulk, commissions or drafts the **adai** design, has the warp made and beamed, and **puts out** ready beams to scores of household looms.\n- The weaver is paid a **piece rate per saree**, not a wage. The master takes delivery, grades the piece, and sells wholesale on **Arani Big Bazaar Street** to buyers from Chennai, Bengaluru and Hyderabad.\n- The system is efficient and the dependency is total: the master also supplies **consumption credit** between deliveries, so debt and employment are the same relationship.\n\n### 3. The Co-operative Layer (*கூட்டுறவுச் சங்கம்*)\n- Against that, the twentieth century set the **Arani silk handloom weavers co-operative production and sale societies**, federated to **Co-optex**, the Tamil Nadu apex handloom body.\n- Their function is precisely **credit substitution**: yarn and zari at **controlled rates**, wages paid **against delivery**, assured offtake through Co-optex showrooms, plus **thrift, welfare, housing, insurance and pension** schemes, and the rebate-backed sales on which the retail trade turns.\n- Societies also administer the **Handloom Mark** and police the **Arani silk saree Geographical Indication** against powerloom passing-off — the trade's only real defence against imitation.\n\n### 4. What the Guild Does That Neither Can\n- Beyond credit, the community bodies hold the **intangibles**: dispute settlement between master and weaver, maintenance of **temple trusteeships** and festival obligations, apprenticeship norms, and the collective memory of designs. An Arani **adai** is in this sense guild property, not private property.\n"
    },
    {
        "slug": "place-arani-ancient-tondainadu-silk-weaving-haven",
        "file": "place-arani-ancient-tondainadu-silk-weaving-haven.md",
        "category": "place",
        "name_en": "Arani: Ancient Tondai-Nadu Handloom Silk Weaving, Zari & Korvai Craft Haven",
        "name_ta": "ஆரணி - பண்டைய தொண்டைநாட்டு கைத்தறி பட்டு நெசவு, ஜரிகை மற்றும் கோர்வை கலைத் தளம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Arani (lat 12.6700, lng 79.2800), a silk weaving town of Tiruvannamalai district in northern Tamil Nadu, set in the marutham wetland country of old Tondai-Nadu on the Kamandala Naganadhi within the Cheyyar and Palar river basin, between Polur, Vandavasi, Cheyyar and Vellore and on the road down from the Javadi hills. Long the seat of the Arani Jagir, the Maratha-era zamindari estate whose palace and patronage stabilised the craft, Arani is known across Tamil Nadu as a silk town of a specific kind: thousands of household kuzhi-thari pit looms in the front rooms of Padmasaliyar and Devanga weaver streets, warping bouts walked out along the lanes, dyeing and degumming yards on the river sand wells, zari and silk yarn depots, weavers co-operative societies and the Big Bazaar Street wholesale silk market, all of it producing the lighter, affordable, GI-tagged Arani silk saree with its hand-caught contrast korvai border that supplies the everyday silk wardrobe of northern Tamil Nadu rather than the heavyweight bridal trade.",
        "summary_ta": "ஆரணி (அட்சரேகை 12.6700, தீர்க்கரேகை 79.2800), வட தமிழ்நாட்டுத் திருவண்ணாமலை மாவட்டத்தின் பட்டு நெசவு நகரம்; பண்டைய தொண்டைநாட்டு மருதநில வயல்வெளியில், கமண்டல நாகநதிக் கரையில், செய்யாறு மற்றும் பாலாறு வடிநிலத்தில், போளூர், வந்தவாசி, செய்யாறு, வேலூர் ஆகியவற்றுக்கு இடையே, ஜவ்வாதி மலையிறங்கும் பாதையில் அமைந்துள்ளது. மராட்டியக் கால ஆரணி ஜாகிர் ஜமீன் எஸ்டேட்டின் தலைமையிடமாக நெடுங்காலம் இருந்து, அதன் அரண்மனையும் ஆதரவும் இக்கலையை நிலைநிறுத்தின. ஆரணி ஒரு தனித்த வகைப் பட்டு நகரமாகத் தமிழ்நாடு முழுதும் அறியப்படுகிறது: பத்மசாலியர், தேவாங்கர் நெசவாளர் தெருக்களின் வீட்டு முன்னறைகளில் ஆயிரக்கணக்கான குழித்தறிகள், சந்துகளில் நடந்து ஏற்றப்படும் பாவு, ஆற்றுமணல் கிணறுகளை ஒட்டிய சாயம் மற்றும் பசைநீக்கக் களங்கள், ஜரிகை மற்றும் பட்டு நூல் கிடங்குகள், நெசவாளர் கூட்டுறவுச் சங்கங்கள், பெரிய பஜார் தெரு மொத்தப் பட்டுச் சந்தை — இவை அனைத்தும் கனமான மணமகள் வணிகத்துக்கு அல்லாமல், வட தமிழ்நாட்டின் அன்றாடப் பட்டு உடைக்கு, கையால் கொளுவிய முரண் கோர்வை கரை கொண்ட இலகுவான, எட்டும் விலையிலான புவிசார் குறியீட்டு ஆரணிப் பட்டுச் சேலையை உற்பத்தி செய்கின்றன.",
        "sources": [
            "Tiruvannamalai District Gazetteer, Arani Taluk Industries and Handlooms",
            "Geographical Indications Registry India, Arani Silk Saree Application Dossier",
            "Census of India Town Directory, Arani Municipality Returns"
        ],
        "content": "# Arani: Ancient Tondai-Nadu Handloom Silk Weaving, Zari & Korvai Craft Haven\n\n**Arani** (ஆரணி, `lat 12.6700, lng 79.2800`) stands in **Tiruvannamalai district**, northern Tamil Nadu — the old **marutham** wetland country of **Tondai-Nadu**, on the **Kamandala Naganadhi** inside the **Cheyyar and Palar** river basin.\n\n### 1. Setting\n- The town sits where the road off the **Javadi hills** meets the plain, within easy reach of **Polur, Vandavasi, Cheyyar, Arcot and Vellore**, and a short run from **Kanchipuram** — close enough to share the silk economy, far enough to have built its own.\n- Water comes from **sand wells in the seasonal river bed**: moderately hard, well-buffered, and the quiet reason Arani became a **dyeing and degumming** centre as well as a weaving one.\n\n### 2. The Arani Jagir (*ஆரணி ஜாகிர்*)\n- Arani was long the seat of the **Arani Jagir**, a **Maratha-era zamindari** estate granted in the Carnatic and surviving into the colonial period. Its palace, temples and household demand gave the weaver streets a **stable local patron** through centuries when regional powers changed hands repeatedly — patronage is why the craft has continuity here.\n\n### 3. A Silk Town of a Particular Kind\n- Walk the **Padmasaliyar and Devanga weaver streets** and the looms are indoors: **thousands of household kuzhi thari pit looms** in **front rooms**, two weavers to a saree, the pit mouth open to the street.\n- The lanes themselves are machinery — **warping bouts walked out along the road** between pegs at dawn. Nearby are the **dyeing and degumming yards**, the **zari and silk yarn depots**, the **weavers co-operative societies**, and the **Big Bazaar Street wholesale silk market** where the week's output is graded and sold.\n\n### 4. What Arani Chose to Be\n- Arani's market position is deliberate and distinct: the **lighter, affordable, 380 to 600 gram Arani silk saree** with a genuine **hand-caught contrast korvai border** and a modest zari pallu.\n- Where the heavyweight bridal trade belongs elsewhere, Arani took the **everyday and office silk wardrobe of northern Tamil Nadu** — real handloom korvai silk at a price a schoolteacher can buy — and became, by volume, one of the largest silk saree producing towns in the state, now protected by the **Arani silk saree Geographical Indication**.\n"
    },
    {
        "slug": "text-sangam-corpus-porunarattruppadai-and-sirupanarruppadai-on-spider-web-fine-silk",
        "file": "text-sangam-corpus-porunarattruppadai-and-sirupanarruppadai-on-spider-web-fine-silk.md",
        "category": "text",
        "name_en": "Sangam Literature Canons Porunarattruppadai & Sirupanarruppadai on Spider-Web Fine Silk Textiles",
        "name_ta": "சிலந்தி வலை போன்ற நுண்ணிய பட்டாடைகள் குறித்த சங்க இலக்கியப் பொருநராற்றுப்படை மற்றும் சிறுபாணாற்றுப்படை பதிவுகள்",
        "era": "Sangam Era",
        "year_start": -300,
        "year_end": 300,
        "thinai": "marutham",
        "summary_en": "The two Pathupattu guide-poems that give the earliest surviving technical praise of ultra-fine woven cloth in Tamil, read here as textile evidence rather than as literature. Porunarattruppadai, Mudathamakanniyar's guide-poem for a war-bard to the Chola Karikal Valavan, describes garments of a fineness it can only convey by comparison, cloth likened to the sloughed skin of a snake and to a spider drawing out its web, worn by a court whose women are draped in it; Sirupanarruppadai, Nallur Nathathanar's guide-poem to Nalliyakodan, inventories the gifts and dress of the chieftain's court and the fine garment lengths given to bards. Taken together with the parallel garment vocabulary of Perumpanarruppadai, Nedunalvadai, Maduraikkanchi and Silappadikaram, these verses establish that filament-fine, translucent, high-reed-count drapery was being produced and valued in the Tamil country in the early centuries of the Common Era, and they supply the vocabulary, kalingam, thukil, aruvai, nunnool and pattadai, by which the trade described itself.",
        "summary_ta": "தமிழில் மிக நுண்ணிய நெசவுத் துணிக்கான பழமையான தொழில்நுட்பப் புகழ்மொழியைத் தரும் இரு பத்துப்பாட்டு ஆற்றுப்படைகள், இலக்கியமாக அல்லாமல் நெசவுச் சான்றாக இங்கு வாசிக்கப்படுகின்றன. முடத்தாமக் கண்ணியார் சோழன் கரிகால் வளவனிடம் பொருநனை ஆற்றுப்படுத்தும் பொருநராற்றுப்படை, ஒப்புமையால் மட்டுமே உணர்த்த முடியும் நுண்மை கொண்ட ஆடைகளை — பாம்பின் தோல் உரித்த சட்டை போன்றும், சிலந்தி நூலை இழுத்து வலை பின்னுவது போன்றும் — விவரிக்கிறது; நல்லூர் நத்தத்தனார் நல்லியக்கோடனிடம் பாடும் சிறுபாணாற்றுப்படை, தலைவன் அரசவையின் கொடைகளையும் உடைகளையும், பாணர்களுக்கு அளிக்கப்பட்ட நுண்ணிய ஆடை முழங்களையும் பட்டியலிடுகிறது. பெரும்பாணாற்றுப்படை, நெடுநல்வாடை, மதுரைக்காஞ்சி, சிலப்பதிகாரம் ஆகியவற்றின் இணை ஆடைச் சொற்களோடு சேர்த்துப் பார்க்கையில், பொது ஊழியின் தொடக்க நூற்றாண்டுகளில் தமிழகத்தில் இழை நுண்மையான, ஒளி கசியும், உயர் நூல் அடர்த்தி கொண்ட ஆடைகள் உற்பத்தியாகி மதிக்கப்பட்டன என்பதை இப்பாடல்கள் நிறுவுகின்றன; கலிங்கம், துகில், அருவை, நுண்ணூல், பட்டாடை எனும் தொழில் சொற்களையும் தருகின்றன.",
        "sources": [
            "Pathupattu Critical Edition with Nachinarkiniyar Commentary",
            "Sangam Literature Studies on Textile and Costume Vocabulary",
            "Tamil Lexicon, Madras University, Garment and Weaving Entries"
        ],
        "content": "# Sangam Literature Canons Porunarattruppadai & Sirupanarruppadai on Spider-Web Fine Silk Textiles\n\nThe **aatruppadai** (ஆற்றுப்படை) guide-poems of the **Pathupattu** exist to send one bard to a generous patron. Along the way they describe what the patron's court **wore** — and that makes them the earliest close technical witness to ultra-fine cloth in Tamil.\n\n### 1. Porunarattruppadai (*பொருநராற்றுப்படை*)\n- Composed by **Mudathamakanniyar** for a **porunan** (war-bard) and addressed to the Chola **Karikal Valavan** (Karikalan) of Uraiyur.\n- Its famous textile lines reach for **comparison** because no measure existed: the garment is likened to the **sloughed skin of a snake** (*pamban thol*) and to a **spider drawing out its web** (*silandhi valai*) — two images that between them describe **translucency, continuous filament, and impossible thinness**.\n- This is not loose praise. To liken woven cloth to a **spider's web** is to claim a **filament-fine, high-reed-count, translucent** fabric, and to liken it to a **shed snakeskin** is to claim it comes away as **one continuous sheet** without visible structure. Both are claims about **weaving**, and both are testable descriptions of fine silk.\n\n### 2. Sirupanarruppadai (*சிறுபாணாற்றுப்படை*)\n- Composed by **Nallur Nathathanar** and addressed to **Nalliyakodan**, it guides a **siru-panan**, a bard of the small lute, through a tour of patrons.\n- Its value here is **inventory**: it lists the court's gifts and dress, including the **fine garment lengths given to bards** as *paricil*. Cloth appears as a standard unit of **reward** beside gold and food — the clearest sign that fine drapery had an agreed, high, almost monetary value.\n\n### 3. The Wider Corpus\n- **Perumpanarruppadai** adds the dress of the pastoral and agricultural tracts; **Nedunalvadai** describes courtly interiors and drapery in the cold season; **Maduraikkanchi** shows the **cloth markets of Madurai** with their traders and streets; **Silappadikaram**, later, catalogues garment types sold in **Puhar** by name.\n\n### 4. What the Poems Establish\n- Together they fix three facts for the early centuries of the Common Era in the Tamil country: fine **filament** drapery was **produced**, it was socially **ranked and priced**, and the language had a **precise vocabulary** for it — **kalingam**, **thukil**, **aruvai**, **nunnool** and **pattadai**.\n- The *spider-web* line in particular remains the Tamil textile trade's own chosen proof of antiquity, quoted on every modern silk cluster's letterhead from **Kanchipuram** to **Arani**.\n"
    }
]


EDGES = [
    [
        "technology-pit-loom-korvai-interlocking-and-shuttle-catch-weaving",
        "produces",
        "artifact-arani-handloom-pure-mulberry-silk-sarees-and-temple-border-dhotis",
        "material_culture",
        "Medieval to Modern Era",
        "Three-shuttle pit-loom korvai catching yields the Arani silk saree with its solid contrast temple border",
        "Co-operative Production Records"
    ],
    [
        "technology-pit-loom-korvai-interlocking-and-shuttle-catch-weaving",
        "applies_concept",
        "concept-warp-weft-interlocking-mechanics-and-color-boundary-tensile-integrity",
        "material_culture",
        "Ancient to Modern Era",
        "The hand-caught weft loop pair locks by capstan friction, making the colour boundary load-bearing without any stitch",
        "Textile Mechanics Analysis"
    ],
    [
        "technology-pit-loom-korvai-interlocking-and-shuttle-catch-weaving",
        "uses_tool",
        "artifact-throw-shuttles-reed-combs-and-wooden-pit-loom-harness-frames",
        "material_culture",
        "Classical to Modern Era",
        "Korvai weaving needs three matched rosewood throw shuttles, a fine split-bamboo pannai reed and the sunken pit frame",
        "Loom Inventory"
    ],
    [
        "technology-zari-silver-gilt-thread-warping-and-jacquard-precursor-harnessing",
        "produces",
        "artifact-arani-handloom-pure-mulberry-silk-sarees-and-temple-border-dhotis",
        "material_culture",
        "Medieval to Modern Era",
        "Street warping, separate zari beaming and jala figure harnessing produce the zari pallu sarees and bordered veshtis",
        "Weavers Service Centre Documentation"
    ],
    [
        "technology-zari-silver-gilt-thread-warping-and-jacquard-precursor-harnessing",
        "uses_tool",
        "artifact-throw-shuttles-reed-combs-and-wooden-pit-loom-harness-frames",
        "material_culture",
        "Classical to Modern Era",
        "Drawing-in, beaming and jala cord tying work through the heald shafts, pannai reed and pulley rollers",
        "Loom Inventory"
    ],
    [
        "concept-tondainadu-cheyyar-river-water-mineral-content-and-silk-degumming-terroir",
        "supplies",
        "technology-pit-loom-korvai-interlocking-and-shuttle-catch-weaving",
        "material_culture",
        "Ancient to Modern Era",
        "Buffered Cheyyar sand-well water degums and lustres the silk yarn that reaches the Arani pit loom",
        "Hydrogeology Reports"
    ],
    [
        "concept-sangam-aristocratic-kalingam-silk-drapery-and-chola-weaving-guilds",
        "supplies",
        "institution-arani-traditional-padmasaliyar-handloom-silk-weavers-guilds",
        "material_culture",
        "Medieval Era",
        "Chola-chartered Kaikkolar and Pattu-Saliyar corporations are the institutional ancestors of the Arani weaver societies",
        "Epigraphic Record"
    ],
    [
        "institution-arani-traditional-padmasaliyar-handloom-silk-weavers-guilds",
        "located_in",
        "place-arani-ancient-tondainadu-silk-weaving-haven",
        "material_culture",
        "Medieval to Modern Era",
        "Padmasaliyar and Devanga weaver streets, yarn depots and co-operative societies are based at Arani town",
        "Gazetteer Records"
    ],
    [
        "institution-arani-traditional-padmasaliyar-handloom-silk-weavers-guilds",
        "uses_tool",
        "technology-pit-loom-korvai-interlocking-and-shuttle-catch-weaving",
        "material_culture",
        "Medieval to Modern Era",
        "Hereditary weaver households and master-weaver putting-out networks practise korvai pit-loom weaving as kula thozhil",
        "Guild Testimony"
    ],
    [
        "text-sangam-corpus-porunarattruppadai-and-sirupanarruppadai-on-spider-web-fine-silk",
        "documents",
        "concept-sangam-aristocratic-kalingam-silk-drapery-and-chola-weaving-guilds",
        "material_culture",
        "Sangam Era",
        "Porunarattruppadai and Sirupanarruppadai record spider-web fine drapery and the kalingam garment vocabulary of rank",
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
