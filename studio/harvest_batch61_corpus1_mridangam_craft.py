#!/usr/bin/env python3
"""
Harvester: Batch 61 - Ancient Tamil Thannumai & Mridangam Classical Percussion Craft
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
    "slug": "technology-jackwood-barrel-hollowing-parabolic-inner-bore-and-lathe-turning-technology",
    "file": "technology-jackwood-barrel-hollowing-parabolic-inner-bore-and-lathe-turning-technology.md",
    "category": "technology",
    "name_en": "Jackwood Barrel Hollowing: Parabolic Inner Bore & Lathe-Turning Technology",
    "name_ta": "பலா மரக் கட்டை குடைவு: பரவளைய உட்துளை மற்றும் கடைசல் தொழில்நுட்பம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Single-log jackwood pala maram Artocarpus heterophyllus mridangam kattai shell 53 to 60 cm long hollowed green with long-shanked augers and kudai uli gouges, shade-seasoned for years, then turned on a two-person strap bow lathe kadaisal: convex exterior barrel, twin near-parabolic inner bore flares from a central waist ridge, wall thinned to 12 to 18 mm, narrow treble valanthalai mouth versus wide bass thoppi mouth, coupled air-cavity resonance and turned vizhimbu bearing edges; mrd clay plus anga body etymology.",
    "summary_ta": "ஒற்றைப் பலா மரத் துண்டில் மிருதங்கக் கட்டை: பச்சை மரத்தில் துரப்பணம் மற்றும் குடை உளியால் குடைதல், நிழலில் பல ஆண்டு உலர்த்தல், கயிற்றுக் கடைசல் இயந்திரத்தில் வெளிப்புறப் பீப்பாய் வடிவம், நடு முகட்டிலிருந்து இரு பரவளைய உட்துளைகள், 12–18 மி.மீ சுவர், குறுகிய வலந்தலை வாய் மற்றும் அகன்ற தொப்பி வாய், விளிம்பு அமர்வுகள்.",
    "sources": [
      "T. M. Krishna: Sebastian & Sons: A Brief History of Mrdangam Makers (Context/Westland, 2020)",
      "B. Chaitanya Deva: Musical Instruments of India (Calcutta, 1978)",
      "Ramanathan, N. and Sangeet Natak Akademi: Organology notes on the Mridangam",
      "P. Sambamoorthy: Catalogue of Musical Instruments Exhibited in the Government Museum, Madras (1931)"
    ],
    "content": "---\nslug: technology-jackwood-barrel-hollowing-parabolic-inner-bore-and-lathe-turning-technology\ncategory: technology\nname_en: Jackwood Barrel Hollowing: Parabolic Inner Bore & Lathe-Turning Technology\nname_ta: பலா மரக் கட்டை குடைவு: பரவளைய உட்துளை மற்றும் கடைசல் தொழில்நுட்பம்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2000\nthinai: marutham\nsummary_en: Single-log jackwood pala maram Artocarpus heterophyllus mridangam kattai shell 53 to 60 cm long hollowed green with long-shanked augers and kudai uli gouges, shade-seasoned for years, then turned on a two-person strap bow lathe kadaisal: convex exterior barrel, twin near-parabolic inner bore flares from a central waist ridge, wall thinned to 12 to 18 mm, narrow treble valanthalai mouth versus wide bass thoppi mouth, coupled air-cavity resonance and turned vizhimbu bearing edges; mrd clay plus anga body etymology.\nsummary_ta: ஒற்றைப் பலா மரத் துண்டில் மிருதங்கக் கட்டை: பச்சை மரத்தில் துரப்பணம் மற்றும் குடை உளியால் குடைதல், நிழலில் பல ஆண்டு உலர்த்தல், கயிற்றுக் கடைசல் இயந்திரத்தில் வெளிப்புறப் பீப்பாய் வடிவம், நடு முகட்டிலிருந்து இரு பரவளைய உட்துளைகள், 12–18 மி.மீ சுவர், குறுகிய வலந்தலை வாய் மற்றும் அகன்ற தொப்பி வாய், விளிம்பு அமர்வுகள்.\nsources:\n  - T. M. Krishna: Sebastian & Sons: A Brief History of Mrdangam Makers (Context/Westland, 2020)\n  - B. Chaitanya Deva: Musical Instruments of India (Calcutta, 1978)\n  - Ramanathan, N. and Sangeet Natak Akademi: Organology notes on the Mridangam\n  - P. Sambamoorthy: Catalogue of Musical Instruments Exhibited in the Government Museum, Madras (1931)\n---\n\n# Jackwood Barrel Hollowing: Parabolic Inner Bore & Lathe-Turning Technology\n\nThe body (*kattai / கட்டை*) of the South Indian mridangam, the classical heir of the Sangam *thannumai* and *muzhavu*, is a **single log of jackwood (*pala maram*, *Artocarpus heterophyllus*)** hollowed into an asymmetric barrel about **53–60 cm (21–24 in) long**, swelling to its greatest girth roughly one-third of the way from the treble end. The name *mrdangam* (Sanskrit *mrd*, clay + *anga*, body) remembers an older fired-clay shell; the Tamil craft replaced clay with timber.\n\n### 1. Log Selection and Seasoning\n- Makers seek **old, slow-grown jack trees** (the Panruti–Cuddalore belt and the Kaveri delta orchards are classic sources), felled after fruiting has declined. A sound, knot-free **bole section free of heart-shake** is cross-cut to length.\n- The billet is **rough-hollowed green** to relieve growth stress, then **seasoned in shade for one to several years** so the wall dries evenly and does not check; traditional lore prizes wood from trees that \"heard temple bells.\"\n\n### 2. Rough Hollowing (Adze, Auger and Gouge)\n- The core is removed from both ends with **long-shanked augers and curved gouges (*kudai uli*)**, leaving a central **waist ridge** inside the barrel that separates the two resonating cavities.\n- The **treble (valanthalai) mouth** is bored narrower (~6.5–7 in head) and the **bass (thoppi) mouth** wider (~7.5–8 in head).\n\n### 3. Lathe Turning and the Parabolic Bore\n- The shell is mounted between centres on a **two-person strap or bow lathe (*kadaisal*)** — one worker pulls the rope, the other holds the hook-tool — and later on motorised lathes.\n- The **exterior is turned to a smooth convex barrel**; the **interior is profiled as two near-parabolic flares** that open from the waist ridge toward each mouth, so the wall thins progressively to about **12–18 mm** at the bulge.\n- This **parabolic inner bore** acts as a coupled air-cavity behind each membrane: the bass cavity's enclosed air mass lowers and lengthens the thoppi \"gumki\" boom, while the shorter, tighter treble cavity stiffens the valanthalai for crisp, sustained pitched strokes (*chapu*, *dhin*).\n- Rim **bearing edges (*vizhimbu*)** are turned as flat, slightly rounded seats so the head lies evenly; the finished shell is oiled and sometimes ring-grooved for ornament.\n"
  },
  {
    "slug": "technology-dual-membrane-skin-tanning-valanthalai-thoppi-and-braided-rawhide-lacing",
    "file": "technology-dual-membrane-skin-tanning-valanthalai-thoppi-and-braided-rawhide-lacing.md",
    "category": "technology",
    "name_en": "Dual-Membrane Skin Tanning: Valanthalai, Thoppi & Braided Rawhide Lacing",
    "name_ta": "இருதோல் சவ்வு பதப்படுத்தல்: வலந்தலை, தொப்பி மற்றும் பின்னிய பச்சைத்தோல் வார்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Drum-skin craft for the mridangam: lime-dehaired, crescent-scraped, frame-dried untanned parchment goat skin and buffalo hide; valanthalai treble head of full inner goat skin plus ring-cut vettu thol outer annulus at the meettu rim with chutti grass strips between layers and a central black karani soru patch; thoppi bass head of goat inner and buffalo outer skins loaded before each concert with moist rava semolina dough for the gumki; 16-hole pinnal braided hoop, single wet rawhide vaar varan thong laced zig-zag that shrinks on drying, and stone-tapping the braid to tune.",
    "summary_ta": "மிருதங்கத் தோல் கைவினை: சுண்ணாம்பால் மயிர் நீக்கி மெலிதாகச் சுரண்டிய ஆட்டுத்தோல், எருமைத்தோல்; உள் முழுத்தோலும் வெளி வெட்டுத்தோல் வளையமும் கொண்ட வலந்தலை, இடையில் சுட்டிப் புல்; நடுவில் கருப்புச் சோறு; ஆட்டுத்தோலும் எருமைத்தோலும் கொண்ட தொப்பி, கச்சேரிக்கு முன் ஈர ரவை மாவு; 16 துளைப் பின்னல், சுருங்கி இறுகும் பச்சைத்தோல் வார், கல்லால் தட்டிச் சுருதி சேர்த்தல்.",
    "sources": [
      "T. M. Krishna: Sebastian & Sons: A Brief History of Mrdangam Makers (2020)",
      "C. V. Raman: The Indian Musical Drums, Proceedings of the Indian Academy of Sciences A1 (1934)",
      "B. Chaitanya Deva: Musical Instruments of India (1978)",
      "Umayalpuram K. Sivaraman: interviews on mridangam head-making in Sruti magazine"
    ],
    "content": "---\nslug: technology-dual-membrane-skin-tanning-valanthalai-thoppi-and-braided-rawhide-lacing\ncategory: technology\nname_en: Dual-Membrane Skin Tanning: Valanthalai, Thoppi & Braided Rawhide Lacing\nname_ta: இருதோல் சவ்வு பதப்படுத்தல்: வலந்தலை, தொப்பி மற்றும் பின்னிய பச்சைத்தோல் வார்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2000\nthinai: marutham\nsummary_en: Drum-skin craft for the mridangam: lime-dehaired, crescent-scraped, frame-dried untanned parchment goat skin and buffalo hide; valanthalai treble head of full inner goat skin plus ring-cut vettu thol outer annulus at the meettu rim with chutti grass strips between layers and a central black karani soru patch; thoppi bass head of goat inner and buffalo outer skins loaded before each concert with moist rava semolina dough for the gumki; 16-hole pinnal braided hoop, single wet rawhide vaar varan thong laced zig-zag that shrinks on drying, and stone-tapping the braid to tune.\nsummary_ta: மிருதங்கத் தோல் கைவினை: சுண்ணாம்பால் மயிர் நீக்கி மெலிதாகச் சுரண்டிய ஆட்டுத்தோல், எருமைத்தோல்; உள் முழுத்தோலும் வெளி வெட்டுத்தோல் வளையமும் கொண்ட வலந்தலை, இடையில் சுட்டிப் புல்; நடுவில் கருப்புச் சோறு; ஆட்டுத்தோலும் எருமைத்தோலும் கொண்ட தொப்பி, கச்சேரிக்கு முன் ஈர ரவை மாவு; 16 துளைப் பின்னல், சுருங்கி இறுகும் பச்சைத்தோல் வார், கல்லால் தட்டிச் சுருதி சேர்த்தல்.\nsources:\n  - T. M. Krishna: Sebastian & Sons: A Brief History of Mrdangam Makers (2020)\n  - C. V. Raman: The Indian Musical Drums, Proceedings of the Indian Academy of Sciences A1 (1934)\n  - B. Chaitanya Deva: Musical Instruments of India (1978)\n  - Umayalpuram K. Sivaraman: interviews on mridangam head-making in Sruti magazine\n---\n\n# Dual-Membrane Skin Tanning: Valanthalai, Thoppi & Braided Rawhide Lacing\n\nEach mridangam head is a **laminated composite of two or more skins** held in a braided leather hoop and drawn toward its partner by a continuous rawhide thong. Unlike bark-tanned shoe leather, drum skins are **only lime-dehaired and scraped, never fully tanned** — they must stay thin, elastic and resonant like parchment.\n\n### 1. Skin Preparation\n- **Goat skin (*aattu thol*)** for the treble and inner layers, **cow/calf and water-buffalo (*erumai*) hide** for the bass outer and for straps.\n- Skins are soaked, **lime-pasted on the hair side and folded** for a few days, unhaired, then **scraped thin with a crescent knife over a beam** and stretched to dry on frames. Uniform thickness across the head is the decisive quality test.\n\n### 2. Valanthalai (Right, Treble Head)\n- A **full inner goat skin** forms the base; over it lies a **ring-shaped outer skin, the *vettu thol* (\"cut skin\")**, whose centre is cut away, leaving an annulus at the rim (*meettu*).\n- Thin **grass or reed strips (*chutti*)** are inserted between the two layers at the rim so the overlap vibrates without buzzing and gives the ringing *meettu* stroke.\n- At the centre the black **karani / soru** loading patch of boiled rice and iron-manganese powder is built up in thin polished coats.\n\n### 3. Thoppi (Left, Bass Head)\n- **Goat inner skin plus a heavier buffalo outer skin** laminated together, left unloaded.\n- Before every concert the player presses a **small disc of moist semolina (*rava*) or wheat dough mixed with water** onto its centre; the added mass lowers the pitch and gives the deep, bending *gumki*. It is scraped off after the performance.\n\n### 4. Braided Rim (Pinnal) and Varan Lacing\n- The rim of each head is sewn into a **braided leather hoop (*pinnal*) with 16 lacing holes**; strips of buffalo rawhide are plaited around it.\n- A single long **rawhide thong (*vaar / varan*)**, soaked to soften, is laced in a zig-zag between the two hoops along the shell and pulled tight; as it dries it **shrinks and locks both heads under immense tension**.\n- Final tuning is done by **tapping the pinnal braid with a stone or hammer**: striking toward the shell raises pitch, striking outward lowers it.\n"
  },
  {
    "slug": "artifact-monolithic-jackwood-mridangam-shell-tamarind-tuning-pegs-and-stone-hammer",
    "file": "artifact-monolithic-jackwood-mridangam-shell-tamarind-tuning-pegs-and-stone-hammer.md",
    "category": "artifact",
    "name_en": "Monolithic Jackwood Mridangam Shell, Tamarind Tuning Pegs & Stone Hammer",
    "name_ta": "ஒற்றைப் பலாமர மிருதங்கக் கட்டை, புளியமரச் சுருதி ஆப்புகள் மற்றும் சுருதிக் கல்",
    "era": "Medieval Era to Modern Era",
    "year_start": 600,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Tamil drummer's instrument kit: seamless one-piece golden-brown jackwood kattai barrel about 56 cm long with 17 cm treble and 20 cm bass mouths and 25 cm bulge weighing 6 to 9 kg; cylindrical puli-kattai aappu tamarind heartwood Tamarindus indica wedge pegs slid under varan thongs on folk thannumai, mathalam and Kerala maddalam like tabla gatta blocks for coarse tuning; the palm-sized river-stone or granite sruti kal hammer striking the pinnal braid at 16 lacing points down to raise and up to lower pitch, and the karani burnishing stone.",
    "summary_ta": "ஒட்டுப்போடாத ஒற்றைப் பலாமரக் கட்டை சுமார் 56 செ.மீ நீளம், 6–9 கிலோ எடை; நாட்டுத் தண்ணுமை, மத்தளத்தில் வார்களின் கீழ் செருகும் புளியமர ஆப்புகள்; பின்னலின் 16 இடங்களில் தட்டிச் சுருதி சேர்க்கும் ஆற்றுக் கல் / கருங்கல் சுருதிக் கல்; சோற்றை மெருகூட்டும் தேய்ப்புக் கல்.",
    "sources": [
      "P. Sambamoorthy: Catalogue of Musical Instruments Exhibited in the Government Museum, Madras (1931)",
      "T. M. Krishna: Sebastian & Sons: A Brief History of Mrdangam Makers (2020)",
      "B. Chaitanya Deva: Musical Instruments of India (1978)",
      "L. S. Rajagopalan: Temple Musical Instruments of Kerala (Sangeet Natak Akademi, 2010)"
    ],
    "content": "---\nslug: artifact-monolithic-jackwood-mridangam-shell-tamarind-tuning-pegs-and-stone-hammer\ncategory: artifact\nname_en: Monolithic Jackwood Mridangam Shell, Tamarind Tuning Pegs & Stone Hammer\nname_ta: ஒற்றைப் பலாமர மிருதங்கக் கட்டை, புளியமரச் சுருதி ஆப்புகள் மற்றும் சுருதிக் கல்\nera: Medieval Era to Modern Era\nyear_start: 600\nyear_end: 2000\nthinai: marutham\nsummary_en: Tamil drummer's instrument kit: seamless one-piece golden-brown jackwood kattai barrel about 56 cm long with 17 cm treble and 20 cm bass mouths and 25 cm bulge weighing 6 to 9 kg; cylindrical puli-kattai aappu tamarind heartwood Tamarindus indica wedge pegs slid under varan thongs on folk thannumai, mathalam and Kerala maddalam like tabla gatta blocks for coarse tuning; the palm-sized river-stone or granite sruti kal hammer striking the pinnal braid at 16 lacing points down to raise and up to lower pitch, and the karani burnishing stone.\nsummary_ta: ஒட்டுப்போடாத ஒற்றைப் பலாமரக் கட்டை சுமார் 56 செ.மீ நீளம், 6–9 கிலோ எடை; நாட்டுத் தண்ணுமை, மத்தளத்தில் வார்களின் கீழ் செருகும் புளியமர ஆப்புகள்; பின்னலின் 16 இடங்களில் தட்டிச் சுருதி சேர்க்கும் ஆற்றுக் கல் / கருங்கல் சுருதிக் கல்; சோற்றை மெருகூட்டும் தேய்ப்புக் கல்.\nsources:\n  - P. Sambamoorthy: Catalogue of Musical Instruments Exhibited in the Government Museum, Madras (1931)\n  - T. M. Krishna: Sebastian & Sons: A Brief History of Mrdangam Makers (2020)\n  - B. Chaitanya Deva: Musical Instruments of India (1978)\n  - L. S. Rajagopalan: Temple Musical Instruments of Kerala (Sangeet Natak Akademi, 2010)\n---\n\n# Monolithic Jackwood Mridangam Shell, Tamarind Tuning Pegs & Stone Hammer\n\nThe physical instrument kit of the Tamil classical drummer consists of the turned shell, the laced heads and a small set of tuning tools carried in a cloth bag.\n\n### 1. The Monolithic Shell (*Kattai*)\n- A **one-piece, seamless jackwood barrel** of golden-brown heartwood that darkens to reddish brown with age and oiling; joined or glued shells are regarded as inferior because the seam deadens resonance.\n- Typical dimensions: **length ~56 cm, treble mouth ~17 cm, bass mouth ~20 cm, maximum bulge ~25 cm**; weight of a finished instrument **about 6–9 kg**.\n- Older temple and *periya melam* era drums were heavier and thicker-walled; 20th-century players such as Palghat Mani Iyer's makers favoured thinner, more resonant walls.\n\n### 2. Tamarind Tuning Pegs (*Puli-kattai Aappu*)\n- On folk *thannumai*, *mathalam* and older barrel drums, **cylindrical wedges of tamarind heartwood (*Tamarindus indica*, *puli maram*)** — one of the hardest, densest Tamil timbers — were slid under the varan thongs along the shell. Driving a peg toward the wide end tightened the thong and raised pitch, a coarse tuning method still seen on the tabla's *gatta* blocks and on the Kerala *maddalam*.\n- On the classical mridangam the pegs are usually **absent or used only as temporary spacers** while lacing; fine tuning moved to the braid.\n\n### 3. The Stone Hammer (*Sruti Kal*)\n- A **palm-sized smooth river stone or granite pebble**, later a small brass-headed or wooden hammer, used to **strike the pinnal braid at each of the 16 lacing points**.\n- Downward strikes (toward the shell) increase head tension and pitch; upward strikes lower it. Players work around the circle until every point rings at the same pitch — evenness, not just pitch, is the goal.\n- A **smooth polishing stone** is also used by the maker to burnish each karani layer to a mirror sheen.\n"
  },
  {
    "slug": "artifact-braided-leather-varan-straps-iron-slag-karani-paste-and-brass-bell-accents",
    "file": "artifact-braided-leather-varan-straps-iron-slag-karani-paste-and-brass-bell-accents.md",
    "category": "artifact",
    "name_en": "Braided Leather Varan Straps, Iron-Slag Karani Paste & Brass Bell Accents",
    "name_ta": "பின்னிய தோல் வார்கள், இரும்புக் கிட்டக் கரணைப் பசை மற்றும் பித்தளை மணி அணிகள்",
    "era": "Medieval Era to Modern Era",
    "year_start": 600,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Mridangam lacing and loading materials: varan thong cut spirally from a single buffalo rawhide 15 to 20 m long and 6 to 8 mm wide passed through 16 holes of each plaited pinnal hoop in a zig-zag V carrying hundreds of newtons; karani soru sadham black paste of kittam kittan finely ground iron slag or magnetite-manganese black stone kneaded with mashed boiled rice starch, applied in 10 to 20 thin concentric layers each stone-burnished to a glossy dome; brass ferrules, salangai jingles and gejje bells on ceremonial temple and procession drums.",
    "summary_ta": "ஒற்றை எருமைப் பச்சைத்தோலில் சுருளாக வெட்டிய 15–20 மீ நீள வார், பின்னலின் 16 துளைகளில் கோர்த்த V வடிவம்; நுண்ணிய இரும்புக் கிட்டத் தூள் மற்றும் பிசைந்த சோறு கலந்த கருப்புக் கரணைப் பசை 10–20 மெல்லிய அடுக்குகளாகக் கல்லால் மெருகூட்டல்; கோயில் ஊர்வல மத்தளங்களில் பித்தளைக் குமிழ், சலங்கை, கெஜ்ஜை மணிகள்.",
    "sources": [
      "T. M. Krishna: Sebastian & Sons: A Brief History of Mrdangam Makers (2020)",
      "C. V. Raman: The Indian Musical Drums, Proceedings of the Indian Academy of Sciences A1 (1934)",
      "B. S. Ramakrishna and M. M. Sondhi: Vibrations of Indian Musical Drums Regarded as Composite Membranes, JASA 26 (1954)",
      "P. Sambamoorthy: Catalogue of Musical Instruments, Government Museum Madras (1931)"
    ],
    "content": "---\nslug: artifact-braided-leather-varan-straps-iron-slag-karani-paste-and-brass-bell-accents\ncategory: artifact\nname_en: Braided Leather Varan Straps, Iron-Slag Karani Paste & Brass Bell Accents\nname_ta: பின்னிய தோல் வார்கள், இரும்புக் கிட்டக் கரணைப் பசை மற்றும் பித்தளை மணி அணிகள்\nera: Medieval Era to Modern Era\nyear_start: 600\nyear_end: 2000\nthinai: marutham\nsummary_en: Mridangam lacing and loading materials: varan thong cut spirally from a single buffalo rawhide 15 to 20 m long and 6 to 8 mm wide passed through 16 holes of each plaited pinnal hoop in a zig-zag V carrying hundreds of newtons; karani soru sadham black paste of kittam kittan finely ground iron slag or magnetite-manganese black stone kneaded with mashed boiled rice starch, applied in 10 to 20 thin concentric layers each stone-burnished to a glossy dome; brass ferrules, salangai jingles and gejje bells on ceremonial temple and procession drums.\nsummary_ta: ஒற்றை எருமைப் பச்சைத்தோலில் சுருளாக வெட்டிய 15–20 மீ நீள வார், பின்னலின் 16 துளைகளில் கோர்த்த V வடிவம்; நுண்ணிய இரும்புக் கிட்டத் தூள் மற்றும் பிசைந்த சோறு கலந்த கருப்புக் கரணைப் பசை 10–20 மெல்லிய அடுக்குகளாகக் கல்லால் மெருகூட்டல்; கோயில் ஊர்வல மத்தளங்களில் பித்தளைக் குமிழ், சலங்கை, கெஜ்ஜை மணிகள்.\nsources:\n  - T. M. Krishna: Sebastian & Sons: A Brief History of Mrdangam Makers (2020)\n  - C. V. Raman: The Indian Musical Drums, Proceedings of the Indian Academy of Sciences A1 (1934)\n  - B. S. Ramakrishna and M. M. Sondhi: Vibrations of Indian Musical Drums Regarded as Composite Membranes, JASA 26 (1954)\n  - P. Sambamoorthy: Catalogue of Musical Instruments, Government Museum Madras (1931)\n---\n\n# Braided Leather Varan Straps, Iron-Slag Karani Paste & Brass Bell Accents\n\n### 1. Varan Straps and Pinnal Hoops\n- The **varan (வார்)** is a continuous strap cut spirally from a single **buffalo rawhide**, producing a thong 15–20 m long and ~6–8 mm wide.\n- It passes through the **16 holes of each pinnal hoop**, the plaited rawhide ring that grips the head laminate, forming the zig-zag \"V\" pattern along the shell. Wet-laced and dried, it carries **several hundred newtons of tension per run**; a broken varan ends a concert.\n- Spare **plaited-leather tie rings** around the shell's waist let the player shift tension between heads.\n\n### 2. Karani Paste (Soru / Sadham)\n- The **karani** is the black disc at the centre of the valanthalai. Its ingredients:\n  - **Kittam / kittan (கிட்டம்)** — finely ground **iron slag or magnetite-manganese black stone**, sifted to flour fineness.\n  - **Boiled rice (*sadham / soru*)**, mashed fresh into a sticky starch binder.\n- The two are kneaded into a stiff black dough; **10–20 thin concentric layers** are applied, each **dried and burnished with a smooth stone** until the patch is hard, glossy and slightly domed — thicker at the centre, feathered at the edge.\n- Makers test after each layer by striking the head and listening for the harmonics to \"lock\".\n\n### 3. Brass Bell and Metal Accents\n- Ceremonial temple, procession and dance-hall drums carry **turned brass ferrules on the strap ends, small brass *salangai* jingles or *gejje* bells on the waist ring**, and brass caps on the tuning pegs — accents marking temple ownership or a patron's gift.\n- Bells never touch the heads; on the concert mridangam they are omitted because they would add noise to the sustained *chapu* tone.\n"
  },
  {
    "slug": "concept-karani-soru-manganese-iron-oxide-boiled-rice-paste-acoustic-loading-physics",
    "file": "concept-karani-soru-manganese-iron-oxide-boiled-rice-paste-acoustic-loading-physics.md",
    "category": "concept",
    "name_en": "Karani / Soru: Manganese-Iron Oxide Boiled-Rice Paste Acoustic Loading Physics",
    "name_ta": "கரணை / சோறு: மாங்கனீசு-இரும்பு ஆக்சைடு சோற்றுப் பசை ஒலிச்சுமை இயற்பியல்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Acoustic loading physics of the karani soru black patch: an unloaded circular membrane has inharmonic Bessel-function J_m zero overtone ratios 1 : 1.59 : 2.14 : 2.30 : 2.65, but C. V. Raman with Sivakumar Kumar in Nature 1920 and Proceedings of the Indian Academy of Sciences 1934 showed nine normal modes of the loaded head collapse into five harmonics, (0,1) fundamental, (1,1) second, (2,1)+(0,2) third, (3,1)+(1,2) fourth, (4,1)+(2,2)+(0,3) fifth; dense magnetite, hematite and manganese oxide MnO2 particles in a retrograded rice-starch gel act as a graded central mass load; Ramakrishna and Sondhi 1954 JASA composite membrane with 10 to 1 surface density ratio.",
    "summary_ta": "சுமையில்லா வட்டச் சவ்வின் பெசல் சார்பு மேல்சுரங்கள் இசைவில்லாதவை; 1920-இல் சி. வி. இராமன் கரணை ஏற்றிய வலந்தலையின் ஒன்பது இயல்பு அதிர்வுகள் ஐந்து இசைவுச் சுரங்களாக ஒன்றிணைவதைக் கண்டார்; இரும்பு, மாங்கனீசு ஆக்சைடுத் துகள்கள் சோற்று மாவுப் பசையில் நடுவில் சுமையாக அமைந்து அதிர்வுகளை முழு எண் விகிதங்களாக்குகின்றன; ராமகிருஷ்ணா–சோந்தி கூட்டுச் சவ்வு மாதிரி.",
    "sources": [
      "C. V. Raman and Sivakumar Kumar: Musical Drums with Harmonic Overtones, Nature 104 (1920)",
      "C. V. Raman: The Indian Musical Drums, Proceedings of the Indian Academy of Sciences A1 (1934)",
      "B. S. Ramakrishna and M. M. Sondhi: Vibrations of Indian Musical Drums Regarded as Composite Membranes, Journal of the Acoustical Society of America 26 (1954)",
      "T. D. Rossing and W. A. Sykes: Acoustics of Indian Drums, Percussive Notes 19 (1982)"
    ],
    "content": "---\nslug: concept-karani-soru-manganese-iron-oxide-boiled-rice-paste-acoustic-loading-physics\ncategory: concept\nname_en: Karani / Soru: Manganese-Iron Oxide Boiled-Rice Paste Acoustic Loading Physics\nname_ta: கரணை / சோறு: மாங்கனீசு-இரும்பு ஆக்சைடு சோற்றுப் பசை ஒலிச்சுமை இயற்பியல்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2000\nthinai: marutham\nsummary_en: Acoustic loading physics of the karani soru black patch: an unloaded circular membrane has inharmonic Bessel-function J_m zero overtone ratios 1 : 1.59 : 2.14 : 2.30 : 2.65, but C. V. Raman with Sivakumar Kumar in Nature 1920 and Proceedings of the Indian Academy of Sciences 1934 showed nine normal modes of the loaded head collapse into five harmonics, (0,1) fundamental, (1,1) second, (2,1)+(0,2) third, (3,1)+(1,2) fourth, (4,1)+(2,2)+(0,3) fifth; dense magnetite, hematite and manganese oxide MnO2 particles in a retrograded rice-starch gel act as a graded central mass load; Ramakrishna and Sondhi 1954 JASA composite membrane with 10 to 1 surface density ratio.\nsummary_ta: சுமையில்லா வட்டச் சவ்வின் பெசல் சார்பு மேல்சுரங்கள் இசைவில்லாதவை; 1920-இல் சி. வி. இராமன் கரணை ஏற்றிய வலந்தலையின் ஒன்பது இயல்பு அதிர்வுகள் ஐந்து இசைவுச் சுரங்களாக ஒன்றிணைவதைக் கண்டார்; இரும்பு, மாங்கனீசு ஆக்சைடுத் துகள்கள் சோற்று மாவுப் பசையில் நடுவில் சுமையாக அமைந்து அதிர்வுகளை முழு எண் விகிதங்களாக்குகின்றன; ராமகிருஷ்ணா–சோந்தி கூட்டுச் சவ்வு மாதிரி.\nsources:\n  - C. V. Raman and Sivakumar Kumar: Musical Drums with Harmonic Overtones, Nature 104 (1920)\n  - C. V. Raman: The Indian Musical Drums, Proceedings of the Indian Academy of Sciences A1 (1934)\n  - B. S. Ramakrishna and M. M. Sondhi: Vibrations of Indian Musical Drums Regarded as Composite Membranes, Journal of the Acoustical Society of America 26 (1954)\n  - T. D. Rossing and W. A. Sykes: Acoustics of Indian Drums, Percussive Notes 19 (1982)\n---\n\n# Karani / Soru: Manganese-Iron Oxide Boiled-Rice Paste Acoustic Loading Physics\n\nA uniform circular membrane is a poor musical instrument: its normal-mode frequencies follow the **zeros of Bessel functions J_m**, giving overtone ratios of about **1 : 1.59 : 2.14 : 2.30 : 2.65 : 2.92 …** relative to the (0,1) fundamental — an *inharmonic* clatter with no clear pitch. The Indian loaded drum head solves this.\n\n### 1. Raman's Discovery\n- **C. V. Raman and Sivakumar Kumar (Nature, 1920, \"Musical Drums with Harmonic Overtones\")** and Raman's fuller paper (**Proc. Indian Acad. Sci., 1934**) showed that the mridangam and tabla treble head produces a **harmonic series of five tones** from **nine normal modes**:\n  - 1st harmonic: mode (0,1) — the fundamental;\n  - 2nd: (1,1);\n  - 3rd: (2,1) and (0,2) degenerate;\n  - 4th: (3,1) and (1,2);\n  - 5th: (4,1), (2,2) and (0,3).\n- The higher modes are strongly damped, so the ear hears a clear pitched tone with true harmonic partials.\n\n### 2. Why the Paste Works\n- The **karani** is a **mass load, not a stiffener**: dense mineral particles (iron slag / magnetite Fe₃O₄, hematite, manganese oxides MnO₂, specific gravity ~4.5–5.2) are bound in a flexible **retrograded rice-starch (amylose/amylopectin) gel**.\n- Mass concentrated at the centre lowers the frequencies of modes with large central amplitude (axisymmetric (0,n) modes) much more than modes with nodal diameters ((m,1) modes, which have zero displacement at the centre). Grading the thickness from centre to edge tunes each family into integer ratios.\n- **Ramakrishna and Sondhi (JASA, 1954)** modelled the head as a **composite membrane** of two concentric regions of different surface density; a loaded-to-unloaded density ratio near **10 : 1** over roughly the inner third of the radius yields near-harmonic spacing.\n\n### 3. Bass Head Contrast\n- The thoppi's temporary **moist semolina dough** adds mass without harmonic tuning; it lowers pitch and lengthens the bass decay rather than creating overtones.\n"
  },
  {
    "slug": "concept-sangam-thannumai-percussion-battlefield-and-dance-meter-aesthetics",
    "file": "concept-sangam-thannumai-percussion-battlefield-and-dance-meter-aesthetics.md",
    "category": "concept",
    "name_en": "Sangam Thannumai Percussion: Battlefield & Dance-Meter Aesthetics",
    "name_ta": "சங்கத் தண்ணுமை இசை: போர்க்களம் மற்றும் நடனத் தாள அழகியல்",
    "era": "Sangam Era",
    "year_start": -300,
    "year_end": 300,
    "thinai": "marutham",
    "summary_en": "Sangam aesthetics of the barrel thannumai muzhavu drum: Tolkappiyam assigns a parai to the karupporul of each thinai; in puram poetry drums announce vetchi cattle raid, vanji invasion and thumbai battle and accompany thunangai and kuravai victory dances with thunder-like muzhangu roar; in koothu dance-drama the thannumai aasiriyan keeps tala meter for singer, yazh and kuzhal with mathirai beat units, kalam tempo grades and eduppu entry points later formalised as sama atita anagata; isaivu ideal of drum following the song, mellisai soft strokes for akam, and solkattu syllables tha dhi thom nam.",
    "summary_ta": "தொல்காப்பியக் கருப்பொருளில் ஒவ்வொரு திணைக்கும் பறை; புறப் பாடல்களில் வெட்சி, வஞ்சி, தும்பைப் போர்களில் தண்ணுமை, முரசு முழக்கம், துணங்கை குரவைக் கூத்து; கூத்தில் தண்ணுமை ஆசிரியன் யாழ், குழல், பாடலுக்குத் தாளம் காத்தல்; மாத்திரை, காலம், எடுப்பு; பாடலைப் பின்பற்றும் இசைவு அழகியல்; தகதிமி சொற்கட்டு.",
    "sources": [
      "Tolkappiyam, Porulatikaram: Akattinaiyiyal (karupporul list)",
      "George L. Hart and Hank Heifetz: The Four Hundred Songs of War and Wisdom: Purananuru (1999)",
      "Ilango Adigal: Silappadikaram, Arangerrukathai, with Adiyarkunallar's commentary",
      "S. Ramanathan: Music in Cilappatikaaram (PhD thesis, Wesleyan University, 1979)"
    ],
    "content": "---\nslug: concept-sangam-thannumai-percussion-battlefield-and-dance-meter-aesthetics\ncategory: concept\nname_en: Sangam Thannumai Percussion: Battlefield & Dance-Meter Aesthetics\nname_ta: சங்கத் தண்ணுமை இசை: போர்க்களம் மற்றும் நடனத் தாள அழகியல்\nera: Sangam Era\nyear_start: -300\nyear_end: 300\nthinai: marutham\nsummary_en: Sangam aesthetics of the barrel thannumai muzhavu drum: Tolkappiyam assigns a parai to the karupporul of each thinai; in puram poetry drums announce vetchi cattle raid, vanji invasion and thumbai battle and accompany thunangai and kuravai victory dances with thunder-like muzhangu roar; in koothu dance-drama the thannumai aasiriyan keeps tala meter for singer, yazh and kuzhal with mathirai beat units, kalam tempo grades and eduppu entry points later formalised as sama atita anagata; isaivu ideal of drum following the song, mellisai soft strokes for akam, and solkattu syllables tha dhi thom nam.\nsummary_ta: தொல்காப்பியக் கருப்பொருளில் ஒவ்வொரு திணைக்கும் பறை; புறப் பாடல்களில் வெட்சி, வஞ்சி, தும்பைப் போர்களில் தண்ணுமை, முரசு முழக்கம், துணங்கை குரவைக் கூத்து; கூத்தில் தண்ணுமை ஆசிரியன் யாழ், குழல், பாடலுக்குத் தாளம் காத்தல்; மாத்திரை, காலம், எடுப்பு; பாடலைப் பின்பற்றும் இசைவு அழகியல்; தகதிமி சொற்கட்டு.\nsources:\n  - Tolkappiyam, Porulatikaram: Akattinaiyiyal (karupporul list)\n  - George L. Hart and Hank Heifetz: The Four Hundred Songs of War and Wisdom: Purananuru (1999)\n  - Ilango Adigal: Silappadikaram, Arangerrukathai, with Adiyarkunallar's commentary\n  - S. Ramanathan: Music in Cilappatikaaram (PhD thesis, Wesleyan University, 1979)\n---\n\n# Sangam Thannumai Percussion: Battlefield & Dance-Meter Aesthetics\n\nClassical Tamil distinguishes many drums: the royal **murasu**, the hourglass **thudi**, the frame **parai** and **tadari**, and the barrel **muzhavu / thannumai (தண்ணுமை)** — the double-headed, strap-laced ancestor of the mridangam. The *Tolkappiyam* lists a characteristic **parai** among the *karupporul* (native elements) of every thinai landscape, making percussion part of the poetics of place.\n\n### 1. Thannumai on the Battlefield (Puram)\n- In *puram* poetry the drum marks **muster, march, charge and victory**: the thannumai and murasu announce the *vetchi* cattle raid, the *vanji* invasion and the *thumbai* pitched battle; **victory dances (*thunangai*, *kuravai*) of warriors around the slain king's corpse** are accompanied by drums.\n- Rawhide-laced heads were valued for **loud, carrying, low-frequency strokes** that signal across a field; poets compare drum roar to thunder and rain-clouds (*muzhangu*).\n\n### 2. Thannumai in Dance and Song (Akam and Koothu)\n- In the *koothu* (dance-drama) tradition the thannumai keeps the **tala** — the cyclic meter — for singer, *yazh* and *kuzhal* (flute). *Silappadikaram* calls its player the **thannumai aasiriyan**, master of the drum, a member of Madhavi's five-person ensemble.\n- Tamil rhythmic theory already distinguishes **beat-units (*mathirai*)**, **tempo grades (*kalam*)** and the **eduppu / point of entry**; later Carnatic terms for **sama, atita and anagata eduppu** formalise this.\n- The aesthetic ideal is *isaivu* — **the drum must follow and adorn the song, never drown it**: soft-handed strokes (*mellisai*) for the *akam* love lyric, vigorous ones for *puram* martial dance.\n\n### 3. Spoken Syllables\n- Drum strokes are taught as **solkattu** syllables — *tha, dhi, thom, nam, ki-ta-tha-ka* — a pedagogy continuous from medieval temple drumming to today's mridangam.\n"
  },
  {
    "slug": "concept-jackwood-artocarpus-heterophyllus-acoustic-damping-and-resonance-densitometry",
    "file": "concept-jackwood-artocarpus-heterophyllus-acoustic-damping-and-resonance-densitometry.md",
    "category": "concept",
    "name_en": "Jackwood (Artocarpus heterophyllus): Acoustic Damping & Resonance Densitometry",
    "name_ta": "பலா மரம் (ஆர்டோகார்பஸ் ஹெட்டரோஃபில்லஸ்): ஒலித் தணிப்பு மற்றும் அதிர்வு அடர்த்தியளவியல்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Tonewood properties of jackwood pala maram Artocarpus heterophyllus, one of the mukkani fruits: air-dry density 0.55 to 0.65 g/cm3 near 600 kg/m3, longitudinal modulus of elasticity 10 to 12 GPa, sound velocity c = sqrt(E/rho) 4000 to 4300 m/s, acoustic radiation coefficient 6.5 to 7, internal friction loss factor tan delta 0.008 to 0.012 damping rattles and wolf tones; diffuse-porous interlocked grain with tyloses and morin and artocarpin extractives resisting termites, fungi and splitting; maker's densitometry by weight-in-hand, tap tone ring versus thud and 10 to 12 percent moisture content.",
    "summary_ta": "பலா மரத்தின் ஒலி இயல்புகள்: அடர்த்தி சுமார் 600 கிலோ/கன மீ., மீள்தன்மை எண் 10–12 GPa, ஒலி வேகம் 4000–4300 மீ/வி, உள் உராய்வுத் தணிப்பு 0.008–0.012; பின்னிய நார், மோரின், ஆர்டோகார்பின் சாயப்பொருள்கள் கரையான் எதிர்ப்பு; எடை, தட்டொலி கொண்டு கைவினைஞர் மரத் தேர்வு.",
    "sources": [
      "Forest Research Institute Dehradun: Indian Woods: Their Identification, Properties and Uses, Vol. V (Artocarpus heterophyllus)",
      "U. G. K. Wegst: Wood for Sound, American Journal of Botany 93 (2006)",
      "D. W. Haines: On Musical Instrument Wood, Catgut Acoustical Society Newsletter 31 (1979)",
      "T. M. Krishna: Sebastian & Sons: A Brief History of Mrdangam Makers (2020)"
    ],
    "content": "---\nslug: concept-jackwood-artocarpus-heterophyllus-acoustic-damping-and-resonance-densitometry\ncategory: concept\nname_en: Jackwood (Artocarpus heterophyllus): Acoustic Damping & Resonance Densitometry\nname_ta: பலா மரம் (ஆர்டோகார்பஸ் ஹெட்டரோஃபில்லஸ்): ஒலித் தணிப்பு மற்றும் அதிர்வு அடர்த்தியளவியல்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2000\nthinai: marutham\nsummary_en: Tonewood properties of jackwood pala maram Artocarpus heterophyllus, one of the mukkani fruits: air-dry density 0.55 to 0.65 g/cm3 near 600 kg/m3, longitudinal modulus of elasticity 10 to 12 GPa, sound velocity c = sqrt(E/rho) 4000 to 4300 m/s, acoustic radiation coefficient 6.5 to 7, internal friction loss factor tan delta 0.008 to 0.012 damping rattles and wolf tones; diffuse-porous interlocked grain with tyloses and morin and artocarpin extractives resisting termites, fungi and splitting; maker's densitometry by weight-in-hand, tap tone ring versus thud and 10 to 12 percent moisture content.\nsummary_ta: பலா மரத்தின் ஒலி இயல்புகள்: அடர்த்தி சுமார் 600 கிலோ/கன மீ., மீள்தன்மை எண் 10–12 GPa, ஒலி வேகம் 4000–4300 மீ/வி, உள் உராய்வுத் தணிப்பு 0.008–0.012; பின்னிய நார், மோரின், ஆர்டோகார்பின் சாயப்பொருள்கள் கரையான் எதிர்ப்பு; எடை, தட்டொலி கொண்டு கைவினைஞர் மரத் தேர்வு.\nsources:\n  - Forest Research Institute Dehradun: Indian Woods: Their Identification, Properties and Uses, Vol. V (Artocarpus heterophyllus)\n  - U. G. K. Wegst: Wood for Sound, American Journal of Botany 93 (2006)\n  - D. W. Haines: On Musical Instrument Wood, Catgut Acoustical Society Newsletter 31 (1979)\n  - T. M. Krishna: Sebastian & Sons: A Brief History of Mrdangam Makers (2020)\n---\n\n# Jackwood (Artocarpus heterophyllus): Acoustic Damping & Resonance Densitometry\n\nJackwood (*pala maram / பலா மரம்*), one of the Tamil *mukkani* (three fruits: mango, jack, banana), is the preferred timber for the mridangam, the *veena* body and temple doors. Its suitability can be stated in tonewood numbers.\n\n### 1. Physical Properties\n- **Air-dry density ρ ≈ 0.55–0.65 g/cm³ (~600 kg/m³)** — medium-light, between teak (~0.65) and rosewood (~0.85).\n- **Longitudinal modulus of elasticity E_L ≈ 10–12 GPa**, giving a **longitudinal sound velocity c = √(E/ρ) ≈ 4,000–4,300 m/s**.\n- **Acoustic radiation coefficient R = c/ρ ≈ 6.5–7 m⁴·kg⁻¹·s⁻¹** — moderate, so the shell radiates some sound of its own without competing with the heads.\n- **Internal friction (loss factor tan δ) ≈ 0.008–0.012**, higher than spruce soundboards; the wall **damps rattles and wolf tones**, so the drum's tone stays focused on the membrane harmonics.\n\n### 2. Anatomy\n- **Diffuse-porous, medium-coarse, interlocked grain**; vessels partly occluded by **tyloses and yellow extractives** — the dye **morin** and the flavonoid **artocarpin** — which lower moisture uptake and **resist termites and fungi**.\n- Interlocked fibres **resist splitting** under the radial clamping force of hundreds of newtons of varan tension, and the wood **turns cleanly** on the lathe.\n- Heartwood ages from **bright yellow to reddish-brown**; low shrinkage ratio gives a stable bore across monsoon humidity swings.\n\n### 3. Maker's Densitometry\n- Makers judge billets by **weight-in-hand, tap tone (ring versus thud), and the sound after hollowing**; long-seasoned wood with **lower moisture content (~10–12 %)** gives the \"bright\" ring prized by players.\n- Modern studies of mridangam shells confirm that **wall thickness and wood density shift the low cavity resonance** of the bass side by tens of hertz.\n"
  },
  {
    "slug": "institution-thannumai-kottu-artisan-guilds-and-temple-kottu-murasu-hereditary-guilds",
    "file": "institution-thannumai-kottu-artisan-guilds-and-temple-kottu-murasu-hereditary-guilds.md",
    "category": "institution",
    "name_en": "Thannumai Kottu Artisan Guilds & Temple Kottu-Murasu Hereditary Guilds",
    "name_ta": "தண்ணுமை கொட்டு கைவினைக் குழுக்கள் மற்றும் கோயில் கொட்டு முரசு மரபுக் குழுக்கள்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Hereditary drum-making and drumming groups: Sangam panar, porunar, kodiyar and viraliyar bards and murasu-kattil royal drummers; uvachchar temple drummers with kottimaddalam and karadigai players paid by nivandham grants in Rajaraja I's Thanjavur Brihadisvara endowments c. 1010 CE; Isai Vellalar periya melam nagaswaram-thavil and Parayar kottu drummers; Dalit Christian and Arunthathiyar Chakkiliyar mridangam-making families of Thanjavur, Tiruchirappalli and Chennai (Sebastian, Parlandu, Selvaraj lineages) documented by T. M. Krishna's Sebastian and Sons with Palghat Mani Iyer partnership; kaani and maniyam hereditary temple drumming rights.",
    "summary_ta": "சங்கப் பாணர், பொருநர், கோடியர், விறலியர், முரசுக் கட்டில் அரசு முரசறைவோர்; முதலாம் இராசராசனின் தஞ்சைப் பெரிய கோயில் கல்வெட்டுகளில் உவச்சர் கோயில் கொட்டுவோர், கொட்டிமத்தளம், கரடிகை; இசை வேளாளர் பெரிய மேளம், பறையர் கொட்டு; தஞ்சை, திருச்சி, சென்னையின் தலித் கிறித்தவ மற்றும் அருந்ததியர் மிருதங்கம் செய்யும் குடும்பங்கள்; காணி, மானிய உரிமைகள்.",
    "sources": [
      "T. M. Krishna: Sebastian & Sons: A Brief History of Mrdangam Makers (2020)",
      "South Indian Inscriptions Vol. II: Rajaraja I's Thanjavur temple inscriptions",
      "Saskia C. Kersenboom: Nityasumangali: Devadasi Tradition in South India (1987)",
      "Zoe C. Sherinian: Tamil Folk Music as Dalit Liberation Theology (2014)"
    ],
    "content": "---\nslug: institution-thannumai-kottu-artisan-guilds-and-temple-kottu-murasu-hereditary-guilds\ncategory: institution\nname_en: Thannumai Kottu Artisan Guilds & Temple Kottu-Murasu Hereditary Guilds\nname_ta: தண்ணுமை கொட்டு கைவினைக் குழுக்கள் மற்றும் கோயில் கொட்டு முரசு மரபுக் குழுக்கள்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2000\nthinai: marutham\nsummary_en: Hereditary drum-making and drumming groups: Sangam panar, porunar, kodiyar and viraliyar bards and murasu-kattil royal drummers; uvachchar temple drummers with kottimaddalam and karadigai players paid by nivandham grants in Rajaraja I's Thanjavur Brihadisvara endowments c. 1010 CE; Isai Vellalar periya melam nagaswaram-thavil and Parayar kottu drummers; Dalit Christian and Arunthathiyar Chakkiliyar mridangam-making families of Thanjavur, Tiruchirappalli and Chennai (Sebastian, Parlandu, Selvaraj lineages) documented by T. M. Krishna's Sebastian and Sons with Palghat Mani Iyer partnership; kaani and maniyam hereditary temple drumming rights.\nsummary_ta: சங்கப் பாணர், பொருநர், கோடியர், விறலியர், முரசுக் கட்டில் அரசு முரசறைவோர்; முதலாம் இராசராசனின் தஞ்சைப் பெரிய கோயில் கல்வெட்டுகளில் உவச்சர் கோயில் கொட்டுவோர், கொட்டிமத்தளம், கரடிகை; இசை வேளாளர் பெரிய மேளம், பறையர் கொட்டு; தஞ்சை, திருச்சி, சென்னையின் தலித் கிறித்தவ மற்றும் அருந்ததியர் மிருதங்கம் செய்யும் குடும்பங்கள்; காணி, மானிய உரிமைகள்.\nsources:\n  - T. M. Krishna: Sebastian & Sons: A Brief History of Mrdangam Makers (2020)\n  - South Indian Inscriptions Vol. II: Rajaraja I's Thanjavur temple inscriptions\n  - Saskia C. Kersenboom: Nityasumangali: Devadasi Tradition in South India (1987)\n  - Zoe C. Sherinian: Tamil Folk Music as Dalit Liberation Theology (2014)\n---\n\n# Thannumai Kottu Artisan Guilds & Temple Kottu-Murasu Hereditary Guilds\n\nTamil drumming has always rested on two linked hereditary groups: those who **make** drums from wood and skin, and those who **play** them in court, temple and village.\n\n### 1. Sangam Bards and Royal Drummers\n- Sangam poems name bardic families — **panar, porunar, kodiyar, viraliyar** — who travelled with drums and harps; the **murasu-kattil** (drum-couch) of the king was served by appointed drummers who beat the *murasu* at dawn, for proclamations and for war.\n\n### 2. Chola Temple Drummers (Uvachchar)\n- Chola inscriptions — notably **Rajaraja I's Brihadisvara (Thanjavur) temple endowments, c. 1010 CE** — list temple service personnel including **uvachchar (உவச்சர்), hereditary temple drummers**, alongside dancers, singers and players of the *kottimaddalam* and *karadigai*, each paid by grants of land or paddy shares (*nivandham*).\n- The **periya melam** (nagaswaram and thavil) ensemble of the temple processions is maintained by the **Isai Vellalar** community; temple parai and *kottu* drumming by **Parayar** village drummers.\n\n### 3. Mridangam-Making Families\n- As T. M. Krishna documents in *Sebastian & Sons* (2020), the classical mridangam has for over a century been made largely by **Dalit Christian and Arunthathiyar / Chakkiliyar leather-working families** in **Thanjavur, Tiruchirappalli and Chennai** — the Sebastian, Parlandu and Selvaraj lineages among them — who knew skin preparation intimately, while upper-caste players received the credit.\n- Maker–player partnerships (e.g., Parlandu with **Palghat Mani Iyer**) shaped modern tone ideals; makers hold **family secrets of karani recipe, skin selection and lacing** passed father to son.\n\n### 4. Kottu-Murasu Guild Rights\n- Hereditary rights (*kaani*, *maniyam* land) bound drummer families to particular temples and villages: the right to drum at festivals, funerals and announcements, and a share of offerings — a system surviving in temple *kottu* service today.\n"
  },
  {
    "slug": "text-sangam-silappadikaram-and-porunararruppadai-verses-on-thannumai-percussion",
    "file": "text-sangam-silappadikaram-and-porunararruppadai-verses-on-thannumai-percussion.md",
    "category": "text",
    "name_en": "Sangam Silappadikaram & Porunararruppadai Verses on Thannumai Percussion",
    "name_ta": "சிலப்பதிகாரம் மற்றும் பொருநராற்றுப்படையில் தண்ணுமை இசைப் பாடல்கள்",
    "era": "Sangam Era",
    "year_start": -100,
    "year_end": 500,
    "thinai": "marutham",
    "summary_en": "Classical Tamil texts on thannumai percussion: Ilango Adigal's Silappadikaram Arangerrukathai stage-debut canto of Madhavi at Puhar listing aadal aasiriyan, isai aasiriyan, iyal pulavan, thannumai aasiriyan drum master, kuzhalon and yazh aasiriyan, the drummer following the singer's voice and the yazh and kuzhal without overpowering them, the seven by eight kol stage; Adiyarkunallar's akamuzhavu, akappuramuzhavu and puramuzhavu drum classification; Mudathama Kanniyar's Porunararruppadai for Karikal Valavan with the deer-hoof paalai yazh description and the porunar's tadari drum; Malaipadukadam muzhavu and kodu-muzhavu.",
    "summary_ta": "இளங்கோவடிகளின் சிலப்பதிகாரம் அரங்கேற்று காதையில் மாதவியின் அரங்கேற்றம்: ஆடல் ஆசிரியன், இசை ஆசிரியன், இயல் புலவன், தண்ணுமை ஆசிரியன், குழலோன், யாழ் ஆசிரியன்; பாடலைப் பின்பற்றும் தண்ணுமை; அடியார்க்குநல்லார் அகமுழவு, அகப்புறமுழவு, புறமுழவு பகுப்பு; முடத்தாமக் கண்ணியாரின் பொருநராற்றுப்படையில் கரிகால் வளவன், பாலை யாழ் வருணனை, பொருநனின் தடாரி; மலைபடுகடாம்.",
    "sources": [
      "Ilango Adigal: Silappadikaram, Arangerrukathai, ed. U. V. Swaminatha Iyer with Adiyarkunallar's commentary",
      "Mudathama Kanniyar: Porunararruppadai (Pattuppattu), ed. U. V. Swaminatha Iyer",
      "R. Parthasarathy: The Cilappatikaram: The Tale of an Anklet (Columbia, 1993)",
      "J. V. Chelliah: Pattupattu: Ten Tamil Idylls (1946)"
    ],
    "content": "---\nslug: text-sangam-silappadikaram-and-porunararruppadai-verses-on-thannumai-percussion\ncategory: text\nname_en: Sangam Silappadikaram & Porunararruppadai Verses on Thannumai Percussion\nname_ta: சிலப்பதிகாரம் மற்றும் பொருநராற்றுப்படையில் தண்ணுமை இசைப் பாடல்கள்\nera: Sangam Era\nyear_start: -100\nyear_end: 500\nthinai: marutham\nsummary_en: Classical Tamil texts on thannumai percussion: Ilango Adigal's Silappadikaram Arangerrukathai stage-debut canto of Madhavi at Puhar listing aadal aasiriyan, isai aasiriyan, iyal pulavan, thannumai aasiriyan drum master, kuzhalon and yazh aasiriyan, the drummer following the singer's voice and the yazh and kuzhal without overpowering them, the seven by eight kol stage; Adiyarkunallar's akamuzhavu, akappuramuzhavu and puramuzhavu drum classification; Mudathama Kanniyar's Porunararruppadai for Karikal Valavan with the deer-hoof paalai yazh description and the porunar's tadari drum; Malaipadukadam muzhavu and kodu-muzhavu.\nsummary_ta: இளங்கோவடிகளின் சிலப்பதிகாரம் அரங்கேற்று காதையில் மாதவியின் அரங்கேற்றம்: ஆடல் ஆசிரியன், இசை ஆசிரியன், இயல் புலவன், தண்ணுமை ஆசிரியன், குழலோன், யாழ் ஆசிரியன்; பாடலைப் பின்பற்றும் தண்ணுமை; அடியார்க்குநல்லார் அகமுழவு, அகப்புறமுழவு, புறமுழவு பகுப்பு; முடத்தாமக் கண்ணியாரின் பொருநராற்றுப்படையில் கரிகால் வளவன், பாலை யாழ் வருணனை, பொருநனின் தடாரி; மலைபடுகடாம்.\nsources:\n  - Ilango Adigal: Silappadikaram, Arangerrukathai, ed. U. V. Swaminatha Iyer with Adiyarkunallar's commentary\n  - Mudathama Kanniyar: Porunararruppadai (Pattuppattu), ed. U. V. Swaminatha Iyer\n  - R. Parthasarathy: The Cilappatikaram: The Tale of an Anklet (Columbia, 1993)\n  - J. V. Chelliah: Pattupattu: Ten Tamil Idylls (1946)\n---\n\n# Sangam Silappadikaram & Porunararruppadai Verses on Thannumai Percussion\n\n### 1. Silappadikaram — Arangerrukathai\n- In the *Arangerrukathai* (\"canto of the stage debut\") of **Ilango Adigal's Silappadikaram**, the courtesan-dancer **Madhavi** performs her first public recital before the Chola king at Puhar. The poet lists the ensemble and the qualifications of each master: the **dance master (*aadal aasiriyan*)**, the **music composer (*isai aasiriyan*)**, the **poet (*iyal pulavan*)**, the **thannumai aasiriyan (drum master)**, the **kuzhalon (flautist)** and the **yazh aasiriyan (harpist)**.\n- The **thannumai aasiriyan** must know song, dance, and the rhythmic *thaalam*; his drumming must **follow the voice of the singer, bring out the sweetness of the yazh and kuzhal, and never overpower them**, filling silences with ornament and ending exactly with the dancer.\n- The stage itself is precisely measured (seven by eight *kol* of bamboo), and the ensemble's seating is described — the earliest Tamil description of a classical concert ensemble with a barrel drum at its heart.\n- The commentator **Adiyarkunallar (12th–13th c.)** classifies drums (*muzhavu*) into categories such as *akamuzhavu*, *akappuramuzhavu* and *puramuzhavu*, preserving names of dozens of drums.\n\n### 2. Porunararruppadai\n- **Mudathama Kanniyar's Porunararruppadai** (Pattuppattu), a guide-poem praising **Karikal Valavan Chola**, opens with the celebrated anatomical description of the **paalai yazh** — its body likened to a deer's hoof-print, its skin covering and strings.\n- The **porunar** bard carries the small **tadari drum**, beating it at the king's gate; the poem describes Karikalan's lavish gifts to drummer-bards, showing percussion as a recognised bardic profession under the early Cholas.\n\n### 3. Wider Corpus\n- *Malaipadukadam* lists bardic instruments including **muzhavu, kodu-muzhavu, thoompu and yazh**; *Purananuru* and *Pathitruppathu* repeatedly name the **muzhavu** at feasts and victory dances.\n"
  },
  {
    "slug": "place-lalgudi-ancient-chola-thannumai-and-mridangam-haven",
    "file": "place-lalgudi-ancient-chola-thannumai-and-mridangam-haven.md",
    "category": "place",
    "name_en": "Lalgudi: Ancient Chola Thannumai & Mridangam Haven",
    "name_ta": "லால்குடி: பண்டைச் சோழத் தண்ணுமை மற்றும் மிருதங்க மையம்",
    "era": "Sangam to Nayaka Era",
    "year_start": -300,
    "year_end": 1750,
    "thinai": "marutham",
    "lat": 10.8667,
    "lng": 78.8167,
    "summary_en": "Lalgudi, ancient Thiruthavathurai at 10.87 N 78.82 E, 20 km north-east of Tiruchirappalli on the north bank of the Kollidam Coleroon near early Chola Uraiyur in marutham rice country: Thevaram-hymned Saptharishishwarar temple with Chola endowments, uvachchar drummers and periya melam; Lalgudi lineage from Lalgudi Rama Iyer disciple of Tyagaraja to violinist Lalgudi G. Jayaraman and the Lalgudi bani shadowed by mridangam accompanists; delta jackwood, buffalo and goat skins, Kollidam river stones and rice for karani; Vijayanagara-Nayaka patronage with Tiruchirappalli and Thanjavur mridangam centres.",
    "summary_ta": "திருச்சிக்கு வடகிழக்கே கொள்ளிடத்தின் வடகரையில் பண்டைய திருத்தவத்துறை லால்குடி; தேவாரப் பாடல் பெற்ற சப்தரிஷீசுவரர் கோயில், சோழர் கொடைகள், உவச்சர் கொட்டுவோர், பெரிய மேளம்; தியாகராசரின் சீடர் லால்குடி இராம ஐயர் முதல் லால்குடி ஜெயராமன் வரை இசை மரபு; பலா மரம், எருமை, ஆட்டுத் தோல், ஆற்றுக் கல், சோறு; நாயக்கர் ஆதரவு.",
    "sources": [
      "Thevaram: Tirugnanasambandar hymns on Thiruthavathurai",
      "W. Francis / F. R. Hemingway: Madras District Gazetteers: Trichinopoly (1907)",
      "Annual Reports on South Indian Epigraphy: Lalgudi taluk Chola inscriptions",
      "Lakshmi Subramanian: From the Tanjore Court to the Madras Music Academy (2006)"
    ],
    "content": "---\nslug: place-lalgudi-ancient-chola-thannumai-and-mridangam-haven\ncategory: place\nname_en: Lalgudi: Ancient Chola Thannumai & Mridangam Haven\nname_ta: லால்குடி: பண்டைச் சோழத் தண்ணுமை மற்றும் மிருதங்க மையம்\nera: Sangam to Nayaka Era\nyear_start: -300\nyear_end: 1750\nthinai: marutham\nlat: 10.8667\nlng: 78.8167\nsummary_en: Lalgudi, ancient Thiruthavathurai at 10.87 N 78.82 E, 20 km north-east of Tiruchirappalli on the north bank of the Kollidam Coleroon near early Chola Uraiyur in marutham rice country: Thevaram-hymned Saptharishishwarar temple with Chola endowments, uvachchar drummers and periya melam; Lalgudi lineage from Lalgudi Rama Iyer disciple of Tyagaraja to violinist Lalgudi G. Jayaraman and the Lalgudi bani shadowed by mridangam accompanists; delta jackwood, buffalo and goat skins, Kollidam river stones and rice for karani; Vijayanagara-Nayaka patronage with Tiruchirappalli and Thanjavur mridangam centres.\nsummary_ta: திருச்சிக்கு வடகிழக்கே கொள்ளிடத்தின் வடகரையில் பண்டைய திருத்தவத்துறை லால்குடி; தேவாரப் பாடல் பெற்ற சப்தரிஷீசுவரர் கோயில், சோழர் கொடைகள், உவச்சர் கொட்டுவோர், பெரிய மேளம்; தியாகராசரின் சீடர் லால்குடி இராம ஐயர் முதல் லால்குடி ஜெயராமன் வரை இசை மரபு; பலா மரம், எருமை, ஆட்டுத் தோல், ஆற்றுக் கல், சோறு; நாயக்கர் ஆதரவு.\nsources:\n  - Thevaram: Tirugnanasambandar hymns on Thiruthavathurai\n  - W. Francis / F. R. Hemingway: Madras District Gazetteers: Trichinopoly (1907)\n  - Annual Reports on South Indian Epigraphy: Lalgudi taluk Chola inscriptions\n  - Lakshmi Subramanian: From the Tanjore Court to the Madras Music Academy (2006)\n---\n\n# Lalgudi: Ancient Chola Thannumai & Mridangam Haven\n\n**Lalgudi (லால்குடி)**, ancient **Thiruthavathurai**, lies at about **10.87° N, 78.82° E**, some 20 km north-east of Tiruchirappalli on the north bank of the **Kollidam (Coleroon)**, in the fertile *marutham* rice country between the Kaveri and Kollidam close to the early Chola capital **Uraiyur**.\n\n### 1. Temple Setting\n- The **Saptharishishwarar temple** (Thiruthavathurai), praised in the *Thevaram* hymns of the Nayanmars, received Chola endowments; like other delta temples it maintained **uvachchar drummers, periya melam ensembles and dancers** for daily rituals and festivals.\n- Temple festivals (*thiruvizha*) with processional *kottu*, *mathalam* and nagaswaram created continuous demand for drums and drum repair.\n\n### 2. Music Lineage\n- Lalgudi is famed in Carnatic music through the **Lalgudi lineage descended from Lalgudi Rama Iyer, a disciple of Tyagaraja**, culminating in the violinist **Lalgudi G. Jayaraman (1930–2013)**, whose *Lalgudi bani* is renowned for vocal-style bowing that mridangam accompanists had to shadow closely.\n- The region's concert culture linked it with nearby **Tiruchirappalli and Thanjavur**, the main 20th-century mridangam-making centres.\n\n### 3. Material Ecology\n- The delta orchards supply **jackwood** for shells, river buffalo and goat herds provide **skins**, and the Kollidam sands yield **river stones** for tuning hammers; rice for the **karani paste** is the region's staple.\n- From the Sangam muzhavu through Chola temple drumming and **Vijayanagara–Nayaka** patronage at Tiruchirappalli and Thanjavur, the Lalgudi tract stands for the continuity of the Tamil barrel drum.\n"
  }
]

EDGES = [
  [
    "technology-jackwood-barrel-hollowing-parabolic-inner-bore-and-lathe-turning-technology",
    "applies_concept",
    "concept-jackwood-artocarpus-heterophyllus-acoustic-damping-and-resonance-densitometry",
    "material_culture",
    "Sangam Era to Modern Era",
    "Jackwood density, damping and interlocked grain govern how thin the parabolic bore can be turned",
    "Wegst 2006; FRI Indian Woods"
  ],
  [
    "technology-jackwood-barrel-hollowing-parabolic-inner-bore-and-lathe-turning-technology",
    "produces_artifact",
    "artifact-monolithic-jackwood-mridangam-shell-tamarind-tuning-pegs-and-stone-hammer",
    "material_culture",
    "Medieval Era to Modern Era",
    "Lathe hollowing yields the seamless monolithic kattai shell",
    "Krishna 2020"
  ],
  [
    "technology-jackwood-barrel-hollowing-parabolic-inner-bore-and-lathe-turning-technology",
    "precedes",
    "technology-dual-membrane-skin-tanning-valanthalai-thoppi-and-braided-rawhide-lacing",
    "material_culture",
    "Sangam Era to Modern Era",
    "The turned shell's bearing edges receive the laminated heads and varan lacing",
    "Chaitanya Deva 1978"
  ],
  [
    "technology-dual-membrane-skin-tanning-valanthalai-thoppi-and-braided-rawhide-lacing",
    "utilizes_artifact",
    "artifact-braided-leather-varan-straps-iron-slag-karani-paste-and-brass-bell-accents",
    "material_culture",
    "Medieval Era to Modern Era",
    "Pinnal hoops, buffalo-rawhide varan and karani paste complete the dual-membrane heads",
    "Krishna 2020"
  ],
  [
    "technology-dual-membrane-skin-tanning-valanthalai-thoppi-and-braided-rawhide-lacing",
    "applies_concept",
    "concept-karani-soru-manganese-iron-oxide-boiled-rice-paste-acoustic-loading-physics",
    "material_culture",
    "Sangam Era to Modern Era",
    "The valanthalai's graded karani patch converts inharmonic membrane modes into harmonics",
    "Raman 1920; Raman 1934"
  ],
  [
    "artifact-braided-leather-varan-straps-iron-slag-karani-paste-and-brass-bell-accents",
    "embodies_concept",
    "concept-karani-soru-manganese-iron-oxide-boiled-rice-paste-acoustic-loading-physics",
    "material_culture",
    "Medieval Era to Modern Era",
    "Iron-slag kittam and boiled-rice binder are the mass load of Raman's harmonic drum",
    "Ramakrishna and Sondhi 1954"
  ],
  [
    "concept-sangam-thannumai-percussion-battlefield-and-dance-meter-aesthetics",
    "documented_in",
    "text-sangam-silappadikaram-and-porunararruppadai-verses-on-thannumai-percussion",
    "material_culture",
    "Sangam Era",
    "Arangerrukathai and Porunararruppadai describe the thannumai aasiriyan and bardic drums",
    "Silappadikaram; Pattuppattu"
  ],
  [
    "institution-thannumai-kottu-artisan-guilds-and-temple-kottu-murasu-hereditary-guilds",
    "organizes_practice",
    "concept-sangam-thannumai-percussion-battlefield-and-dance-meter-aesthetics",
    "material_culture",
    "Sangam Era to Modern Era",
    "Bardic, uvachchar and periya melam families transmitted battlefield and dance drumming",
    "SII Vol. II; Hart and Heifetz 1999"
  ],
  [
    "institution-thannumai-kottu-artisan-guilds-and-temple-kottu-murasu-hereditary-guilds",
    "governs_place",
    "place-lalgudi-ancient-chola-thannumai-and-mridangam-haven",
    "material_culture",
    "Medieval Era to Nayaka Era",
    "Hereditary temple drummers served the Saptharishishwarar temple at Lalgudi",
    "ARE Lalgudi inscriptions"
  ],
  [
    "place-lalgudi-ancient-chola-thannumai-and-mridangam-haven",
    "supplies",
    "artifact-monolithic-jackwood-mridangam-shell-tamarind-tuning-pegs-and-stone-hammer",
    "material_culture",
    "Sangam to Nayaka Era",
    "Delta jackwood, Kollidam river stones and skins supply shell, hammer and heads",
    "Trichinopoly Gazetteer 1907"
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
            props.update({"lat": d["lat"], "lng": d["lng"]})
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
