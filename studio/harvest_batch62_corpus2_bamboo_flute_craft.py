#!/usr/bin/env python3
"""
Harvester: Batch 62 - Ancient Tamil Bamboo Transverse Flute Craft (Pullanguzhal / Vangiyam), Viralkadai Hole Tuning & Overblowing Acoustic Physics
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
    "slug": "technology-hill-bamboo-culm-seasoning-bore-piercing-and-hot-iron-hole-burning-technology",
    "file": "technology-hill-bamboo-culm-seasoning-bore-piercing-and-hot-iron-hole-burning-technology.md",
    "category": "technology",
    "name_en": "Hill Bamboo Culm Seasoning, Bore Piercing & Hot-Iron Hole Burning Technology",
    "name_ta": "மலை மூங்கில் பதப்படுத்தல், உள்துளை துளைத்தல் மற்றும் பழுக்கக் காய்ச்சிய இரும்பால் விரல்துளை சுடும் தொழில்நுட்பம்",
    "era": "Sangam Era to Vijayanagara Era",
    "year_start": -300,
    "year_end": 1650,
    "thinai": "kurinji",
    "summary_en": "How a kuzhal maker turns a living hill culm into a flute blank: mature three-to-four-year-old female bamboo (pen moongil, Bambusa bambos) with long dense internodes and a narrow 16-22 mm lumen is cut from high slopes in the cold dry months when starch is low and borer beetles are dormant; the culms are soaked in sesame or punnai oil, wrapped and shade-dried for months so the silica-rich wall loses moisture slowly without shrinkage splitting; then a red-hot tapered iron rod heated in a charcoal brazier is pushed through the internal node diaphragms, leaving only the top node closed, burning a clean smooth cylindrical acoustic bore, after which the blowhole and seven finger holes are burned through the wall with pointed hot irons of graded thickness and cleaned with fine files.",
    "summary_ta": "மலைச்சரிவில் வளர்ந்த மூன்று நான்கு ஆண்டு முதிர்ந்த பெண் மூங்கில் (பெண் மூங்கில், Bambusa bambos) நீண்ட அடர்த்தியான கணுவிடையும் 16-22 மி.மீ குறுகிய உள்துளையும் கொண்டது; மாவுச்சத்து குறைந்த குளிர் காலத்தில் வெட்டி, நல்லெண்ணெய் அல்லது புன்னை எண்ணெயில் ஊறவைத்து, நிழலில் பல மாதம் உலர்த்தி வெடிப்பைத் தடுத்து, கரி அடுப்பில் சிவக்கக் காய்ச்சிய கூம்பு இரும்புக் கம்பியால் உள் கணுக்களைத் துளைத்து மென்மையான உருளை உள்துளை அமைத்து, முத்திரை ஊதுதுளையும் ஏழு விரல்துளைகளும் சூடான கூர் இரும்பால் சுட்டு எடுக்கும் புல்லாங்குழல் செய்முறை.",
    "sources": [
      "Silappadikaram, Arangetru Kadai (Canto 3) with the commentary of Adiyarkunallar, ed. U.V. Swaminatha Iyer (1892; repr. 1955)",
      "Sambamoorthy, P., A Dictionary of South Indian Music and Musicians, Vol. II (1959), s.v. kuzhal, pullanguzhal",
      "Gamble, J.S., The Bambuseae of British India, Annals of the Royal Botanic Garden Calcutta, Vol. VII (1896)",
      "Tewari, D.N., A Monograph on Bamboo (1992), harvesting season, starch content and powder-post beetle (Dinoderus) damage",
      "Deva, B.C., Musical Instruments of India (1978), aerophones: transverse flutes"
    ],
    "content": "---\nslug: technology-hill-bamboo-culm-seasoning-bore-piercing-and-hot-iron-hole-burning-technology\ncategory: technology\nname_en: Hill Bamboo Culm Seasoning, Bore Piercing & Hot-Iron Hole Burning Technology\nname_ta: மலை மூங்கில் பதப்படுத்தல், உள்துளை துளைத்தல் மற்றும் பழுக்கக் காய்ச்சிய இரும்பால் விரல்துளை சுடும் தொழில்நுட்பம்\nera: Sangam Era to Vijayanagara Era\nyear_start: -300\nyear_end: 1650\nthinai: kurinji\nsummary_en: How a kuzhal maker turns a living hill culm into a flute blank: mature three-to-four-year-old female bamboo (pen moongil, Bambusa bambos) with long dense internodes and a narrow 16-22 mm lumen is cut from high slopes in the cold dry months when starch is low and borer beetles are dormant; the culms are soaked in sesame or punnai oil, wrapped and shade-dried for months so the silica-rich wall loses moisture slowly without shrinkage splitting; then a red-hot tapered iron rod heated in a charcoal brazier is pushed through the internal node diaphragms, leaving only the top node closed, burning a clean smooth cylindrical acoustic bore, after which the blowhole and seven finger holes are burned through the wall with pointed hot irons of graded thickness and cleaned with fine files.\nsummary_ta: மலைச்சரிவில் வளர்ந்த மூன்று நான்கு ஆண்டு முதிர்ந்த பெண் மூங்கில் (பெண் மூங்கில், Bambusa bambos) நீண்ட அடர்த்தியான கணுவிடையும் 16-22 மி.மீ குறுகிய உள்துளையும் கொண்டது; மாவுச்சத்து குறைந்த குளிர் காலத்தில் வெட்டி, நல்லெண்ணெய் அல்லது புன்னை எண்ணெயில் ஊறவைத்து, நிழலில் பல மாதம் உலர்த்தி வெடிப்பைத் தடுத்து, கரி அடுப்பில் சிவக்கக் காய்ச்சிய கூம்பு இரும்புக் கம்பியால் உள் கணுக்களைத் துளைத்து மென்மையான உருளை உள்துளை அமைத்து, முத்திரை ஊதுதுளையும் ஏழு விரல்துளைகளும் சூடான கூர் இரும்பால் சுட்டு எடுக்கும் புல்லாங்குழல் செய்முறை.\nsources:\n  - Silappadikaram, Arangetru Kadai (Canto 3) with the commentary of Adiyarkunallar, ed. U.V. Swaminatha Iyer (1892; repr. 1955)\n  - Sambamoorthy, P., A Dictionary of South Indian Music and Musicians, Vol. II (1959), s.v. kuzhal, pullanguzhal\n  - Gamble, J.S., The Bambuseae of British India, Annals of the Royal Botanic Garden Calcutta, Vol. VII (1896)\n  - Tewari, D.N., A Monograph on Bamboo (1992), harvesting season, starch content and powder-post beetle (Dinoderus) damage\n  - Deva, B.C., Musical Instruments of India (1978), aerophones: transverse flutes\n---\n\n# Hill Bamboo Culm Seasoning, Bore Piercing & Hot-Iron Hole Burning Technology\n\nThe Tamil bamboo transverse flute has many names: **kuzhal** (குழல், \"tube\"), **pullanguzhal** (புல்லாங்குழல், \"grass-tube\", since bamboo is a giant grass) and the literary **vangiyam** (வங்கியம்). Before any hole is burned, the maker must win a sound, stable tube from the hill. Most failures of a flute are failures of the bamboo, not of the player.\n\n### 1. Choosing the Culm\n1. **Female bamboo (pen moongil):** makers distinguish the hollow \"female\" culm from the nearly solid \"male\" kal moongil (*Dendrocalamus strictus*) used for staffs and bows. For flutes they want a culm with a true, even lumen. *Bambusa bambos* and thin-walled hill bamboos are cut.\n2. **Altitude and age:** culms from **high, well-drained slopes** grow slowly, with **dense fibre walls and long internodes**. The maker takes **3-4 year old** culms: younger ones shrink and crack, older ones are brittle and often bored by insects.\n3. **Bore and internode:** the ideal piece has one internode as long as possible (over 35-40 cm for a concert flute) with a **narrow lumen of about 16-22 mm** and wall **2.5-4 mm** thick, round, not oval, and straight when sighted along its length.\n4. **Season of cutting:** culms are felled in the **cold dry months (Margazhi to Masi)**, traditionally in the waning moon. Starch in the parenchyma is lowest then, so the powder-post beetle (*Dinoderus*, the \"moongil vandu\") has less food and the culm resists rot.\n\n### 2. Curing and Seasoning\n- **Leaching:** green culms are stood upright with the leaves on for some days (clump curing) so the leaves draw sap out, or soaked in a stream.\n- **Oil soaking:** cut lengths are soaked or rubbed repeatedly with **nallennai (gingelly) or punnai (Calophyllum) oil**. Oil slows moisture loss, darkens and seals the skin, and keeps insects away.\n- **Shade drying:** the lengths are wrapped and **dried in shade, never in direct sun, for three months to a year**, turned regularly. Sun drying makes the outer silica skin dry faster than the inner wall and the culm splits along the grain (**shrinkage splitting**).\n- Seasoned stock \"rings\" when tapped and has a golden-brown skin. Makers keep a store of seasoned culms for years.\n\n### 3. Piercing the Bore with Hot Iron\n- Inside each internode the culm is closed by a woody **node diaphragm**. The maker heats a long **tapered iron rod** red in a **charcoal brazier** blown with a small bellows.\n- The red-hot rod is pushed through the internal diaphragm while the culm is turned, **burning rather than cutting** a passage. Burning carbonises and hardens the inner skin and leaves a clean, smooth, **cylindrical acoustic bore** without splinters.\n- The **top node is left closed**: it becomes the stopper end above the blowhole. The lower end is open.\n- Thicker rods follow thinner ones. The bore is then smoothed with a rod wrapped in rough cloth or a fine rasp, and sometimes oiled inside.\n\n### 4. Burning the Blowhole and Finger Holes\n- Positions are marked with a measuring gauge in **viralkadai** finger-breadth units (see the hole-spacing technology dossier).\n- A **pointed hot iron** is held on the mark and turned until it burns through the wall. Irons of graded thickness enlarge the hole step by step: the **embouchure (muthirai) is the largest**, finger holes slightly smaller.\n- Burned edges are sealed and do not fray; the hole is finished with small round files and slightly **undercut** inside, which gives a quicker, cleaner response.\n- The tube is cut to final length, the ends are bound with silk thread or a metal ring against splitting, and the flute goes for tuning.\n"
  },
  {
    "slug": "technology-silappadikaram-viralkadai-hole-spacing-and-heptatonic-pann-tuning-technology",
    "file": "technology-silappadikaram-viralkadai-hole-spacing-and-heptatonic-pann-tuning-technology.md",
    "category": "technology",
    "name_en": "Silappadikaram Viralkadai Hole Spacing & Heptatonic Pann Tuning Technology",
    "name_ta": "சிலப்பதிகார விரற்கடை அளவு துளை இடைவெளி மற்றும் ஏழிசைப் பண் சுருதி சேர்க்கும் தொழில்நுட்பம்",
    "era": "Sangam Era to Medieval Era",
    "year_start": 100,
    "year_end": 1300,
    "thinai": "kurinji",
    "summary_en": "The canonical layout of the Tamil flute as given in the Silappadikaram Arangetru Kadai tradition and Adiyarkunallar's commentary: a tube 20 viralkadai (finger-breadths, about 38 cm) long, the embouchure blowhole (muthirai) set 2 viralkadai from the closed node end, then a pause of 1 viralkadai, then seven finger holes burned at uniform 1 viralkadai intervals; opening the holes in turn sounds the seven svaras of the heptatonic modal system - kural, thutham, kaikkilai, uzhai, ili, vilari, tharam - shared among 22 alagu microtonal units (4-4-3-2-4-3-2), with half-holing, finger shading and enlarging or waxing holes used to fine-tune each step to the pann.",
    "summary_ta": "சிலப்பதிகார அரங்கேற்று காதை மற்றும் அடியார்க்குநல்லார் உரை மரபின்படி குழலின் அளவு: மொத்த நீளம் 20 விரற்கடை; அடைத்த கணு முனையிலிருந்து 2 விரற்கடையில் முத்திரை என்னும் ஊதுதுளை; பின் 1 விரற்கடை இடைவெளி; பின் 1 விரற்கடை சீரான இடைவெளியில் ஏழு விரல்துளைகள். துளைகளைத் திறக்கக் குரல், துத்தம், கைக்கிளை, உழை, இளி, விளரி, தாரம் என்னும் ஏழிசை பிறக்கும்; 22 அலகுகள் (4-4-3-2-4-3-2) பகிர்வு; அரைத் துளை மூடல், மெழுகு, துளை பெரிதாக்கல் மூலம் பண்ணுக்குச் சுருதி சேர்த்தல்.",
    "sources": [
      "Silappadikaram, Arangetru Kadai (Canto 3), lines on the kuzhalasiriyan, with Adiyarkunallar's commentary on kuzhal measurement and hole placement",
      "Ramanathan, S., Music in Cilappatikaaram (PhD thesis, Wesleyan University, 1979)",
      "Vidyananda, Swami (Vipulananda), Yazh Nool (1947), on the seven Tamil svaras and 22 alagu",
      "Sambamoorthy, P., History of Indian Music (1960), Tamil svara names",
      "Tamil Isai Sangam, Pann Araichi proceedings (1949 onward) on the reconstruction of pann scales"
    ],
    "content": "---\nslug: technology-silappadikaram-viralkadai-hole-spacing-and-heptatonic-pann-tuning-technology\ncategory: technology\nname_en: Silappadikaram Viralkadai Hole Spacing & Heptatonic Pann Tuning Technology\nname_ta: சிலப்பதிகார விரற்கடை அளவு துளை இடைவெளி மற்றும் ஏழிசைப் பண் சுருதி சேர்க்கும் தொழில்நுட்பம்\nera: Sangam Era to Medieval Era\nyear_start: 100\nyear_end: 1300\nthinai: kurinji\nsummary_en: The canonical layout of the Tamil flute as given in the Silappadikaram Arangetru Kadai tradition and Adiyarkunallar's commentary: a tube 20 viralkadai (finger-breadths, about 38 cm) long, the embouchure blowhole (muthirai) set 2 viralkadai from the closed node end, then a pause of 1 viralkadai, then seven finger holes burned at uniform 1 viralkadai intervals; opening the holes in turn sounds the seven svaras of the heptatonic modal system - kural, thutham, kaikkilai, uzhai, ili, vilari, tharam - shared among 22 alagu microtonal units (4-4-3-2-4-3-2), with half-holing, finger shading and enlarging or waxing holes used to fine-tune each step to the pann.\nsummary_ta: சிலப்பதிகார அரங்கேற்று காதை மற்றும் அடியார்க்குநல்லார் உரை மரபின்படி குழலின் அளவு: மொத்த நீளம் 20 விரற்கடை; அடைத்த கணு முனையிலிருந்து 2 விரற்கடையில் முத்திரை என்னும் ஊதுதுளை; பின் 1 விரற்கடை இடைவெளி; பின் 1 விரற்கடை சீரான இடைவெளியில் ஏழு விரல்துளைகள். துளைகளைத் திறக்கக் குரல், துத்தம், கைக்கிளை, உழை, இளி, விளரி, தாரம் என்னும் ஏழிசை பிறக்கும்; 22 அலகுகள் (4-4-3-2-4-3-2) பகிர்வு; அரைத் துளை மூடல், மெழுகு, துளை பெரிதாக்கல் மூலம் பண்ணுக்குச் சுருதி சேர்த்தல்.\nsources:\n  - Silappadikaram, Arangetru Kadai (Canto 3), lines on the kuzhalasiriyan, with Adiyarkunallar's commentary on kuzhal measurement and hole placement\n  - Ramanathan, S., Music in Cilappatikaaram (PhD thesis, Wesleyan University, 1979)\n  - Vidyananda, Swami (Vipulananda), Yazh Nool (1947), on the seven Tamil svaras and 22 alagu\n  - Sambamoorthy, P., History of Indian Music (1960), Tamil svara names\n  - Tamil Isai Sangam, Pann Araichi proceedings (1949 onward) on the reconstruction of pann scales\n---\n\n# Silappadikaram Viralkadai Hole Spacing & Heptatonic Pann Tuning Technology\n\nIlango Adigal's **Silappadikaram** lists, in the **Arangetru Kadai** (\"canto of the debut\") of Madhavi, the masters who prepared her performance, among them the **kuzhalasiriyan**, the flute master. The medieval commentator **Adiyarkunallar** preserved, from older music treatises now lost, a precise recipe for the flute. That recipe is the earliest surviving Tamil specification for a wind instrument.\n\n### 1. The Unit: Viralkadai\n- **Viralkadai** (விரற்கடை) is the breadth of one finger, roughly **1.9 cm (3/4 inch)**. Measuring by the player's own body makes the flute proportional to the hand that plays it.\n- Materials named in the commentary tradition are **bamboo, sandalwood, bronze, red catechu (senkali) and ebony (karungali)**; bamboo is the first and standard.\n\n### 2. The Canonical Layout\n| Segment | Length |\n|---|---|\n| Total length of the tube | **20 viralkadai** (~38 cm) |\n| Closed node end to the centre of the blowhole (**muthirai**) | **2 viralkadai** |\n| Pause between blowhole and first finger hole | **1 viralkadai** |\n| Seven finger holes, centre to centre | **1 viralkadai each** (uniform) |\n| Remainder to the open foot | the balance of the tube |\n\n- The **2 viralkadai** above the blowhole form the stopper cavity. Its length is not decoration: it trims the octave relation of the upper registers (see the air-jet concept dossier).\n- The flute is held **transversely**, blown across the muthirai, with the seven holes stopped by the pads of both hands. Commentary also names fingers and a sealed, unused hole in some descriptions; the seven-hole form is the playing standard.\n\n### 3. Seven Svaras, Seven Holes\nOpening holes in turn from the foot upward lifts the pitch through the seven Tamil svaras:\n\n**kural (குரல்) - thutham (துத்தம்) - kaikkilai (கைக்கிளை) - uzhai (உழை) - ili (இளி) - vilari (விளரி) - tharam (தாரம்)**\n\n- These correspond in later usage roughly to sa, ri, ga, ma, pa, dha, ni.\n- The octave is divided into **22 alagu** (microtonal units), distributed in the commentary as **kural 4, thutham 4, kaikkilai 3, uzhai 2, ili 4, vilari 3, tharam 2** = 22.\n\n### 4. Why Uniform Spacing Still Plays a Mode\n- Equal hole spacing does **not** give equal pitch steps: each newly opened hole shortens an already shorter effective tube, and hole diameter, wall thickness and the open-hole lattice all shift the effective length.\n- The maker and player therefore tune with:\n  1. **Hole size:** enlarging a hole with a hot iron or file **sharpens** its note; narrowing it with **beeswax** flattens it.\n  2. **Half-holing (partial covering)** and finger shading for the 2-alagu and 3-alagu steps.\n  3. **Embouchure shading:** rolling the flute in or covering more of the muthirai with the lower lip flattens; rolling out sharpens.\n- The flute is tuned so that the **kural** of the instrument sits on the pitch that the yazh will then copy (see the kuzhal-vazhi concept dossier).\n\n### 5. From Scale to Pann\n- Taking a different svara as the tonic over the same seven holes yields the classical **palai** modes by modal rotation (sempalai, padumalaippalai, sevvazhippalai, arumpalai, kodippalai, vilarippalai, merchempalai).\n- A single well-tuned kuzhal therefore carries a whole family of **pann** melodies.\n"
  },
  {
    "slug": "artifact-seasoned-female-bamboo-pullanguzhal-embouchure-cork-and-cloth-travel-sheaths",
    "file": "artifact-seasoned-female-bamboo-pullanguzhal-embouchure-cork-and-cloth-travel-sheaths.md",
    "category": "artifact",
    "name_en": "Seasoned Female Bamboo Pullanguzhal, Embouchure Cork & Cloth Travel Sheaths",
    "name_ta": "பதப்படுத்திய பெண் மூங்கில் புல்லாங்குழல், ஊதுமுனை அடைப்புத் தக்கை மற்றும் துணி உறைகள்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 1950,
    "thinai": "mullai",
    "summary_en": "The finished pullanguzhal as an object: a golden-brown oil-seasoned female bamboo tube with one closed node or a beeswax-and-cork embouchure stopper plug sealing the head above the muthirai blowhole, seven burned finger holes, ends bound with silk thread whipping, lacquer bands or brass ferrules against splitting, and a set of flutes in graded pitches kept in rolled cotton or silk cloth travel sheaths, oil-cloth wraps and capped bamboo carrying tubes, with care rules - wiping condensation after playing, re-oiling the bore, avoiding sun and monsoon damp - that keep the tube from cracking.",
    "summary_ta": "முடிந்த புல்லாங்குழல்: எண்ணெயில் பதப்படுத்திய பொன்னிற பெண் மூங்கில் குழல்; முத்திரை ஊதுதுளைக்கு மேலே மூடிய கணு அல்லது தேன்மெழுகு, தக்கை அடைப்பு; ஏழு சுட்ட விரல்துளைகள்; வெடிப்பைத் தடுக்கப் பட்டு நூல் சுற்று, அரக்குப் பட்டை, பித்தளை வளையம்; பல சுருதிக் குழல்களை வைக்கும் பருத்தி, பட்டுத் துணிச் சுருள் உறைகள், எண்ணெய்த் துணி, மூடியுள்ள மூங்கில் கூடுகள்; வாசித்த பின் ஈரம் துடைத்து எண்ணெய் தடவிப் பேணுதல்.",
    "sources": [
      "Sambamoorthy, P., A Dictionary of South Indian Music and Musicians, Vol. II (1959), s.v. pullanguzhal",
      "Day, C.R., The Music and Musical Instruments of Southern India and the Deccan (1891), flutes",
      "Government Museum, Chennai: Catalogue of Musical Instruments (Sambamoorthy, 1955), aerophone section",
      "Deva, B.C., Musical Instruments of India (1978)",
      "Silappadikaram, Aaychiyar Kuravai (Canto 17), herdsmen and the kuzhal"
    ],
    "content": "---\nslug: artifact-seasoned-female-bamboo-pullanguzhal-embouchure-cork-and-cloth-travel-sheaths\ncategory: artifact\nname_en: Seasoned Female Bamboo Pullanguzhal, Embouchure Cork & Cloth Travel Sheaths\nname_ta: பதப்படுத்திய பெண் மூங்கில் புல்லாங்குழல், ஊதுமுனை அடைப்புத் தக்கை மற்றும் துணி உறைகள்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 1950\nthinai: mullai\nsummary_en: The finished pullanguzhal as an object: a golden-brown oil-seasoned female bamboo tube with one closed node or a beeswax-and-cork embouchure stopper plug sealing the head above the muthirai blowhole, seven burned finger holes, ends bound with silk thread whipping, lacquer bands or brass ferrules against splitting, and a set of flutes in graded pitches kept in rolled cotton or silk cloth travel sheaths, oil-cloth wraps and capped bamboo carrying tubes, with care rules - wiping condensation after playing, re-oiling the bore, avoiding sun and monsoon damp - that keep the tube from cracking.\nsummary_ta: முடிந்த புல்லாங்குழல்: எண்ணெயில் பதப்படுத்திய பொன்னிற பெண் மூங்கில் குழல்; முத்திரை ஊதுதுளைக்கு மேலே மூடிய கணு அல்லது தேன்மெழுகு, தக்கை அடைப்பு; ஏழு சுட்ட விரல்துளைகள்; வெடிப்பைத் தடுக்கப் பட்டு நூல் சுற்று, அரக்குப் பட்டை, பித்தளை வளையம்; பல சுருதிக் குழல்களை வைக்கும் பருத்தி, பட்டுத் துணிச் சுருள் உறைகள், எண்ணெய்த் துணி, மூடியுள்ள மூங்கில் கூடுகள்; வாசித்த பின் ஈரம் துடைத்து எண்ணெய் தடவிப் பேணுதல்.\nsources:\n  - Sambamoorthy, P., A Dictionary of South Indian Music and Musicians, Vol. II (1959), s.v. pullanguzhal\n  - Day, C.R., The Music and Musical Instruments of Southern India and the Deccan (1891), flutes\n  - Government Museum, Chennai: Catalogue of Musical Instruments (Sambamoorthy, 1955), aerophone section\n  - Deva, B.C., Musical Instruments of India (1978)\n  - Silappadikaram, Aaychiyar Kuravai (Canto 17), herdsmen and the kuzhal\n---\n\n# Seasoned Female Bamboo Pullanguzhal, Embouchure Cork & Cloth Travel Sheaths\n\nA finished **pullanguzhal** is simple to look at: a single straight tube with one blowhole and seven finger holes. Its quality lies in details that keep a hollow grass stem stable for decades.\n\n### 1. The Tube\n- **Material:** oil-seasoned **female bamboo (pen moongil)**, golden to dark brown, the skin polished smooth with use. Good flutes are cut from one internode so no node ridge disturbs the bore.\n- **Sizes:** the canonical concert flute is about **20 viralkadai (~38 cm)**. Makers keep **sets of graded flutes**, longer for lower tonic pitches and shorter for higher, so the player can match a singer or the yazh.\n- **Holes:** the oval-round **muthirai** (blowhole), about 9-11 mm, and **seven finger holes** of 7-10 mm, burned and filed with clean undercut edges.\n\n### 2. The Head: Node or Cork Stopper\n- On a natural flute the **closed top node** is the stopper. Its distance from the blowhole matters for upper-register tuning.\n- When a culm's node falls in the wrong place, or the node cracks, the maker cuts it away and seals the head with an **embouchure cork**: a plug of **cork, soft wood or rolled cloth sealed with beeswax**, pushed to the right depth. Moving the plug a few millimetres corrects sharp or flat octaves.\n- Some flutes add a decorative cap of lacquer, horn or brass over the head.\n\n### 3. Binding and Finish\n- **Silk thread whipping** at both ends and sometimes between holes, coated with lac or resin, stops cracks from running along the grain.\n- Higher-status instruments carry **lacquer bands (arakku)** in red and black, or **brass/silver ferrules**.\n- The bore is kept lightly **oiled** with gingelly oil; the outside is waxed or simply polished by handling.\n\n### 4. Cloth Travel Sheaths and Cases\n- Flutes travel rolled in a **cotton or silk cloth sheath** with one pocket per flute, tied with a tape: the musician unrolls it to choose a pitch.\n- **Oil-cloth wraps** keep out rain; a **capped bamboo carrying tube** or wooden box protects a single prized flute.\n- Pastoral herdsmen of the mullai tract carried a plain kuzhal tucked in the waist cloth, as the Aaychiyar Kuravai of the Silappadikaram pictures.\n\n### 5. Care Rules\n- After playing, **condensation is wiped** from the bore with a cloth on a stick; moisture left inside swells the inner wall and splits the tube.\n- Flutes are **never left in sun or near a fire**, and are wrapped in monsoon damp.\n- A new flute is \"played in\" for short periods before long concerts so the wall adjusts to breath moisture.\n"
  },
  {
    "slug": "artifact-tapered-iron-boring-rods-braziers-and-viralkadai-calibrated-tuning-gauges",
    "file": "artifact-tapered-iron-boring-rods-braziers-and-viralkadai-calibrated-tuning-gauges.md",
    "category": "artifact",
    "name_en": "Tapered Iron Boring Rods, Braziers & Viralkadai-Calibrated Tuning Gauges",
    "name_ta": "கூம்பு இரும்புத் துளைக் கம்பிகள், கரி அடுப்புகள் மற்றும் விரற்கடை அளவுக்கோல் சுருதிக் கருவிகள்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 1950,
    "thinai": "kurinji",
    "summary_en": "The flute maker's workshop kit: a graded set of long tapered wrought-iron boring rods with wooden handles for burning through node diaphragms, short pointed hole-burning irons and round rat-tail files in stepped diameters, a clay or iron charcoal brazier (kumutti) with a goatskin bellows or blowpipe to keep the irons red-hot, tongs and a wet cloth for cooling, and the viralkadai-calibrated tuning gauge - a seasoned bamboo or wooden measuring strip notched at finger-breadth intervals marking the 2-viralkadai blowhole, 1-viralkadai pause and seven equal hole stations - together with a master reference flute, beeswax for narrowing holes and a drone or yazh string for checking pitch.",
    "summary_ta": "குழல் செய்யும் பட்டறைக் கருவிகள்: கணுக்களைச் சுட்டுத் துளைக்கும் மரக்கைப்பிடியுள்ள நீண்ட கூம்பு இரும்புக் கம்பிகள்; பல அளவுக் கூர் இரும்புகள், உருண்டை அரங்கள்; இரும்பைச் சிவக்க வைக்கும் கரி குமுட்டி அடுப்பும் தோல் துருத்தியும்; இடுக்கி; 2 விரற்கடை முத்திரை, 1 விரற்கடை இடைவெளி, ஏழு சீரான துளை இடங்களைக் குறித்த விரற்கடை அளவுக்கோல்; மாதிரிக் குழல், தேன்மெழுகு, சுருதி பார்க்கும் யாழ் நரம்பு.",
    "sources": [
      "Silappadikaram, Arangetru Kadai, Adiyarkunallar's commentary on kuzhal measurement",
      "Thurston, E., Castes and Tribes of Southern India (1909), entries on hill artisans and smiths",
      "Census of India 1961, Vol. IX Madras, Part VII-A: Handicrafts and Artisans (musical instrument makers)",
      "Deva, B.C., Musical Instruments of India (1978), flute making",
      "Ray, S., Musical Instruments of India (1973), workshop practice for bamboo aerophones"
    ],
    "content": "---\nslug: artifact-tapered-iron-boring-rods-braziers-and-viralkadai-calibrated-tuning-gauges\ncategory: artifact\nname_en: Tapered Iron Boring Rods, Braziers & Viralkadai-Calibrated Tuning Gauges\nname_ta: கூம்பு இரும்புத் துளைக் கம்பிகள், கரி அடுப்புகள் மற்றும் விரற்கடை அளவுக்கோல் சுருதிக் கருவிகள்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 1950\nthinai: kurinji\nsummary_en: The flute maker's workshop kit: a graded set of long tapered wrought-iron boring rods with wooden handles for burning through node diaphragms, short pointed hole-burning irons and round rat-tail files in stepped diameters, a clay or iron charcoal brazier (kumutti) with a goatskin bellows or blowpipe to keep the irons red-hot, tongs and a wet cloth for cooling, and the viralkadai-calibrated tuning gauge - a seasoned bamboo or wooden measuring strip notched at finger-breadth intervals marking the 2-viralkadai blowhole, 1-viralkadai pause and seven equal hole stations - together with a master reference flute, beeswax for narrowing holes and a drone or yazh string for checking pitch.\nsummary_ta: குழல் செய்யும் பட்டறைக் கருவிகள்: கணுக்களைச் சுட்டுத் துளைக்கும் மரக்கைப்பிடியுள்ள நீண்ட கூம்பு இரும்புக் கம்பிகள்; பல அளவுக் கூர் இரும்புகள், உருண்டை அரங்கள்; இரும்பைச் சிவக்க வைக்கும் கரி குமுட்டி அடுப்பும் தோல் துருத்தியும்; இடுக்கி; 2 விரற்கடை முத்திரை, 1 விரற்கடை இடைவெளி, ஏழு சீரான துளை இடங்களைக் குறித்த விரற்கடை அளவுக்கோல்; மாதிரிக் குழல், தேன்மெழுகு, சுருதி பார்க்கும் யாழ் நரம்பு.\nsources:\n  - Silappadikaram, Arangetru Kadai, Adiyarkunallar's commentary on kuzhal measurement\n  - Thurston, E., Castes and Tribes of Southern India (1909), entries on hill artisans and smiths\n  - Census of India 1961, Vol. IX Madras, Part VII-A: Handicrafts and Artisans (musical instrument makers)\n  - Deva, B.C., Musical Instruments of India (1978), flute making\n  - Ray, S., Musical Instruments of India (1973), workshop practice for bamboo aerophones\n---\n\n# Tapered Iron Boring Rods, Braziers & Viralkadai-Calibrated Tuning Gauges\n\nA kuzhal can be made with almost no machinery. Its accuracy comes from fire, a few well-forged irons and a measure that is part of the maker's hand.\n\n### 1. Tapered Iron Boring Rods\n- A **graded set of 3-6 wrought-iron rods**, 45-60 cm long, each **tapering to a blunt point**, with a wooden handle bound at the cold end.\n- Thin rods pierce the **node diaphragm**; thicker ones follow to open the passage to the full lumen. The taper lets the hot point enter easily while the shank seals and smooths the wall behind it.\n- Rods are forged by the village **kollan (smith)** and kept clean of scale; a rusty rod scores the bore.\n\n### 2. Hole-Burning Irons and Files\n- Short **pointed irons** with tips of **stepped diameters** (roughly 4, 6, 8 and 10 mm) burn the muthirai and finger holes in stages.\n- **Rat-tail and half-round files**, small knives and fine abrasive (river sand on cloth, or the rough leaf of the fig) finish and **undercut** the holes.\n\n### 3. Charcoal Brazier and Bellows\n- A clay or iron **kumutti / charcoal brazier**, often a pot with side vents, holds hardwood charcoal.\n- A small **goatskin bellows** or a **bamboo blowpipe** brings the irons to **dull red heat (about 600-800 C)**. Too hot and the iron scorches deep into the wall; too cool and it tears fibre instead of burning.\n- **Tongs**, a water pot and a wet cloth cool the culm around a fresh hole so the heat does not split it.\n\n### 4. The Viralkadai Tuning Gauge\n- A strip of seasoned bamboo or hardwood, the length of the flute, **notched at viralkadai (finger-breadth) intervals**.\n- Marks show the **2 viralkadai** from the stopper to the **muthirai**, the **1 viralkadai pause**, and **seven equal hole stations**, so every flute in a set keeps the canonical Silappadikaram proportions.\n- Masters keep gauges for several lengths, and a **master reference flute** whose pitches are trusted; new flutes are matched hole by hole against it.\n\n### 5. Pitch-Checking Aids\n- **Beeswax** to narrow a sharp hole, and a hot iron or file to enlarge a flat one.\n- A **yazh string, drone or the singer's voice** to set the kural (tonic). In the Tamil ensemble the flute is the reference, so a master's gauge and reference flute were valuable family property.\n"
  },
  {
    "slug": "concept-air-jet-edge-vortex-fluid-dynamics-and-helmholtz-embouchure-resonance",
    "file": "concept-air-jet-edge-vortex-fluid-dynamics-and-helmholtz-embouchure-resonance.md",
    "category": "concept",
    "name_en": "Air-Jet Edge Vortex Fluid Dynamics & Helmholtz Embouchure Resonance",
    "name_ta": "காற்றோட்ட விளிம்புச் சுழல் இயக்கவியல் மற்றும் ஊதுதுளை ஹெல்ம்ஹோல்ட்ஸ் ஒத்ததிர்வு",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "kurinji",
    "summary_en": "The aerodynamic sound source of the transverse flute: the player's lips form a thin planar air jet (about 1 mm thick, 10-40 m/s) that crosses the 4-8 mm gap to the sharp labium edge of the muthirai blowhole; sinuous jet instability waves grow and shed alternating vortices that flip the jet in and out of the hole, and the pipe's acoustic flow feeds back to lock this edge-tone oscillation to a resonance when the jet transit time is about half the period (Strouhal-number matching); the lip-covered blowhole acts as a short Helmholtz-type neck and the 2-viralkadai stopper cavity above it as a compliance that adds end correction, so lip coverage, jet length and jet speed shade pitch, timbre and register.",
    "summary_ta": "குறுக்குக் குழலின் ஒலி மூலம்: உதடுகள் உருவாக்கும் மெல்லிய தட்டையான காற்றோட்டம் (சுமார் 1 மி.மீ, வினாடிக்கு 10-40 மீ) முத்திரைத் துளையின் கூர் விளிம்பை நோக்கிச் செல்லும்; காற்றோட்டத்தில் வளரும் அலைவும் மாறி மாறி உதிரும் சுழல்களும் அதை துளைக்குள்ளும் வெளியிலும் திருப்பும்; குழலின் ஒத்ததிர்வு இந்த விளிம்பொலியைப் பூட்டும்; உதடு மூடிய ஊதுதுளை ஹெல்ம்ஹோல்ட்ஸ் கழுத்து போலவும் மேலுள்ள 2 விரற்கடை அடைப்பறை இணக்கம் போலவும் செயல்பட்டு சுருதியையும் நிறத்தையும் மாற்றும்.",
    "sources": [
      "Fletcher, N.H. & Rossing, T.D., The Physics of Musical Instruments, 2nd ed. (1998), ch. 16 Flutes and Flue Organ Pipes",
      "Coltman, J.W., Sounding Mechanism of the Flute and Organ Pipe, JASA 44 (1968)",
      "Verge, M.P., Fabre, B., Hirschberg, A. et al., Jet formation and jet velocity fluctuations in a flue organ pipe, JASA 95 (1994)",
      "Helmholtz, H. von, On the Sensations of Tone (1863; trans. Ellis 1875)",
      "Benade, A.H., Fundamentals of Musical Acoustics (1976), air reed and embouchure correction"
    ],
    "content": "---\nslug: concept-air-jet-edge-vortex-fluid-dynamics-and-helmholtz-embouchure-resonance\ncategory: concept\nname_en: Air-Jet Edge Vortex Fluid Dynamics & Helmholtz Embouchure Resonance\nname_ta: காற்றோட்ட விளிம்புச் சுழல் இயக்கவியல் மற்றும் ஊதுதுளை ஹெல்ம்ஹோல்ட்ஸ் ஒத்ததிர்வு\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2000\nthinai: kurinji\nsummary_en: The aerodynamic sound source of the transverse flute: the player's lips form a thin planar air jet (about 1 mm thick, 10-40 m/s) that crosses the 4-8 mm gap to the sharp labium edge of the muthirai blowhole; sinuous jet instability waves grow and shed alternating vortices that flip the jet in and out of the hole, and the pipe's acoustic flow feeds back to lock this edge-tone oscillation to a resonance when the jet transit time is about half the period (Strouhal-number matching); the lip-covered blowhole acts as a short Helmholtz-type neck and the 2-viralkadai stopper cavity above it as a compliance that adds end correction, so lip coverage, jet length and jet speed shade pitch, timbre and register.\nsummary_ta: குறுக்குக் குழலின் ஒலி மூலம்: உதடுகள் உருவாக்கும் மெல்லிய தட்டையான காற்றோட்டம் (சுமார் 1 மி.மீ, வினாடிக்கு 10-40 மீ) முத்திரைத் துளையின் கூர் விளிம்பை நோக்கிச் செல்லும்; காற்றோட்டத்தில் வளரும் அலைவும் மாறி மாறி உதிரும் சுழல்களும் அதை துளைக்குள்ளும் வெளியிலும் திருப்பும்; குழலின் ஒத்ததிர்வு இந்த விளிம்பொலியைப் பூட்டும்; உதடு மூடிய ஊதுதுளை ஹெல்ம்ஹோல்ட்ஸ் கழுத்து போலவும் மேலுள்ள 2 விரற்கடை அடைப்பறை இணக்கம் போலவும் செயல்பட்டு சுருதியையும் நிறத்தையும் மாற்றும்.\nsources:\n  - Fletcher, N.H. & Rossing, T.D., The Physics of Musical Instruments, 2nd ed. (1998), ch. 16 Flutes and Flue Organ Pipes\n  - Coltman, J.W., Sounding Mechanism of the Flute and Organ Pipe, JASA 44 (1968)\n  - Verge, M.P., Fabre, B., Hirschberg, A. et al., Jet formation and jet velocity fluctuations in a flue organ pipe, JASA 95 (1994)\n  - Helmholtz, H. von, On the Sensations of Tone (1863; trans. Ellis 1875)\n  - Benade, A.H., Fundamentals of Musical Acoustics (1976), air reed and embouchure correction\n---\n\n# Air-Jet Edge Vortex Fluid Dynamics & Helmholtz Embouchure Resonance\n\nA flute has no reed and no vibrating lip. Its \"reed\" is a sheet of air. Tamil players speak of **oothal** (blowing) and of controlling the **muthirai** with the lips; acoustics explains why tiny lip changes matter so much.\n\n### 1. The Planar Air Jet\n- The lips form a slit and blow a **thin planar jet**, about **1 mm thick**, at **10-40 m/s**, across the blowhole.\n- The jet travels a short **jet length of 4-8 mm** from the lips to the far, sharp **labium edge** of the muthirai.\n- A free jet is unstable. Small sideways disturbances grow as **sinuous (snake-like) waves** travelling at about **half the jet speed**, and roll up into **alternating vortices** at the edge.\n\n### 2. Edge Tone and Feedback Lock\n- Alone, a jet hitting an edge gives a whistling **edge tone**. In a flute the pipe takes over: acoustic flow in and out of the blowhole **deflects the jet at the lips**, and the jet in turn **injects air alternately into and out of the pipe** at the labium.\n- Oscillation is strongest when the jet disturbance takes about **half an acoustic period** to reach the edge. This is a **Strouhal-number** condition, roughly f x jet length / jet speed = constant.\n- Consequences for the player:\n  - **Faster jet or longer jet length** keeps the lower resonance; **faster, shorter jet** favours the next resonance - that is **overblowing** to a higher register (see the standing-wave dossier).\n  - A diffuse, slow jet sounds breathy; a jet aimed too far inside loses tone.\n- Vortex shedding at the edge produces the **breath noise** that colours the bamboo flute's timbre.\n\n### 3. The Embouchure as a Helmholtz-Type Element\n- The lower lip partly covers the muthirai. The small hole with air in it behaves like a **short neck of mass (inertance)**; the air in the tube head near it acts like a spring. Together they add a large **embouchure end correction** to the pipe.\n- Helmholtz's relation f = (c / 2 pi) x sqrt(A / (V x L)) shows the trend: **less open area A** (more lip cover) lowers frequency. Rolling the flute in **flattens**, rolling out **sharpens**, by up to a quarter tone.\n- The **2-viralkadai stopper cavity** above the blowhole is a closed volume that acts as an acoustic **compliance**. Its length sets how the embouchure correction changes with frequency, so it controls whether the **second and third registers stay in tune with the first**. The canonical Silappadikaram figure is in effect an empirical tuning of this cavity.\n\n### 4. What the Player Controls\n| Control | Physical change | Musical result |\n|---|---|---|\n| Breath pressure | jet speed | register, loudness |\n| Lip-to-edge distance | jet length | register, tone focus |\n| Lip coverage | blowhole area, end correction | pitch shading, timbre |\n| Jet angle | in/out flow balance | brightness, breathiness |\n"
  },
  {
    "slug": "concept-cylindrical-pipe-standing-wave-acoustics-and-overblowing-harmonic-physics",
    "file": "concept-cylindrical-pipe-standing-wave-acoustics-and-overblowing-harmonic-physics.md",
    "category": "concept",
    "name_en": "Cylindrical Pipe Standing Wave Acoustics & Overblowing Harmonic Physics",
    "name_ta": "உருளைக் குழல் நிலையலை ஒலியியல் மற்றும் மிகையூதல் இசைச்சுர இயற்பியல்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "kurinji",
    "summary_en": "Why a bamboo tube plays a scale and climbs registers: the transverse flute is acoustically an open-open cylinder (open at the blowhole and at the open foot or first open finger hole), with pressure nodes at both ends, so its resonances form a complete harmonic series f_n = n c / 2 L_eff including even harmonics, with end corrections of about 0.6 radius at the foot and a larger embouchure correction; opening finger holes shortens L_eff, and overblowing with a faster, shorter jet jumps the same fingering to the octave (2nd harmonic) and then the twelfth (3rd harmonic) and double octave, which Tamil practice names as the three tonal registers melivu (soft low), samam (even middle) and valivu (strong high), unlike a closed cylinder that overblows only to the twelfth.",
    "summary_ta": "மூங்கில் குழல் ஏன் சுரங்களையும் ஸ்தாயிகளையும் தருகிறது: குறுக்குக் குழல் இரு முனையும் திறந்த உருளை; இரு முனையிலும் அழுத்தக் கணு; ஆகவே f_n = n c / 2L எனும் முழு இசைச்சுர வரிசை, இரட்டை இசைச்சுரங்களும் உண்டு; விரல்துளை திறக்க செயல் நீளம் குறையும்; வேகமான குறுகிய காற்றோட்டத்தால் மிகையூதி அதே விரல்நிலையில் எண்மடி (2ஆம் இசைச்சுரம்), பன்னிரண்டாம் சுரம் (3ஆம்) பெறல்; மெலிவு, சமம், வலிவு என்னும் மூன்று இசை நிலைகள்.",
    "sources": [
      "Fletcher, N.H. & Rossing, T.D., The Physics of Musical Instruments, 2nd ed. (1998), ch. 8 Pipes and Horns, ch. 16 Flutes",
      "Benade, A.H., Fundamentals of Musical Acoustics (1976), tone-hole lattice and cutoff frequency",
      "Levine, H. & Schwinger, J., On the radiation of sound from an unflanged circular pipe, Physical Review 73 (1948), end correction 0.6a",
      "Wolfe, J., Smith, J. et al., Flute acoustics, University of New South Wales Music Acoustics pages (impedance spectra)",
      "Silappadikaram, Arangetru Kadai with Adiyarkunallar's commentary, on valivu, melivu and samam"
    ],
    "content": "---\nslug: concept-cylindrical-pipe-standing-wave-acoustics-and-overblowing-harmonic-physics\ncategory: concept\nname_en: Cylindrical Pipe Standing Wave Acoustics & Overblowing Harmonic Physics\nname_ta: உருளைக் குழல் நிலையலை ஒலியியல் மற்றும் மிகையூதல் இசைச்சுர இயற்பியல்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2000\nthinai: kurinji\nsummary_en: Why a bamboo tube plays a scale and climbs registers: the transverse flute is acoustically an open-open cylinder (open at the blowhole and at the open foot or first open finger hole), with pressure nodes at both ends, so its resonances form a complete harmonic series f_n = n c / 2 L_eff including even harmonics, with end corrections of about 0.6 radius at the foot and a larger embouchure correction; opening finger holes shortens L_eff, and overblowing with a faster, shorter jet jumps the same fingering to the octave (2nd harmonic) and then the twelfth (3rd harmonic) and double octave, which Tamil practice names as the three tonal registers melivu (soft low), samam (even middle) and valivu (strong high), unlike a closed cylinder that overblows only to the twelfth.\nsummary_ta: மூங்கில் குழல் ஏன் சுரங்களையும் ஸ்தாயிகளையும் தருகிறது: குறுக்குக் குழல் இரு முனையும் திறந்த உருளை; இரு முனையிலும் அழுத்தக் கணு; ஆகவே f_n = n c / 2L எனும் முழு இசைச்சுர வரிசை, இரட்டை இசைச்சுரங்களும் உண்டு; விரல்துளை திறக்க செயல் நீளம் குறையும்; வேகமான குறுகிய காற்றோட்டத்தால் மிகையூதி அதே விரல்நிலையில் எண்மடி (2ஆம் இசைச்சுரம்), பன்னிரண்டாம் சுரம் (3ஆம்) பெறல்; மெலிவு, சமம், வலிவு என்னும் மூன்று இசை நிலைகள்.\nsources:\n  - Fletcher, N.H. & Rossing, T.D., The Physics of Musical Instruments, 2nd ed. (1998), ch. 8 Pipes and Horns, ch. 16 Flutes\n  - Benade, A.H., Fundamentals of Musical Acoustics (1976), tone-hole lattice and cutoff frequency\n  - Levine, H. & Schwinger, J., On the radiation of sound from an unflanged circular pipe, Physical Review 73 (1948), end correction 0.6a\n  - Wolfe, J., Smith, J. et al., Flute acoustics, University of New South Wales Music Acoustics pages (impedance spectra)\n  - Silappadikaram, Arangetru Kadai with Adiyarkunallar's commentary, on valivu, melivu and samam\n---\n\n# Cylindrical Pipe Standing Wave Acoustics & Overblowing Harmonic Physics\n\nThe **kuzhal** works as a resonating column of air. Its **cylindrical** bore and its two open ends decide which notes are available and how the player climbs from one register to the next.\n\n### 1. Open-Open Cylinder\n- The air column has **two open ends**: the **blowhole (muthirai)**, open to the air through the jet, and the **foot**, or the **first open finger hole**, which acts as a new foot.\n- At an open end the acoustic **pressure is near zero (pressure node)** and air velocity is greatest (**velocity antinode**).\n- Standing waves that fit with nodes at both ends have wavelengths 2L, L, 2L/3 ... so the resonances are a **complete harmonic series**:\n\n  **f_n = n x c / (2 x L_eff)**, n = 1, 2, 3 ... with c ~ 343 m/s.\n\n- A **closed cylinder** (closed one end, like a stopped pipe or a clarinet) has only odd harmonics and overblows to the twelfth. The flute's even harmonics give it its round, octave-clean scale.\n\n### 2. Effective Length and End Corrections\n- The air vibrates a little beyond each open end. At the foot the **end correction is about 0.6 x radius** (for a 9 mm bore radius, about 5-6 mm).\n- At the embouchure the correction is **much larger** (several centimetres) because the hole is small and partly covered (see the air-jet dossier).\n- Example: a 20-viralkadai (~38 cm) tube with the blowhole 2 viralkadai from the stopper has about 34 cm of sounding column; with corrections the lowest note falls in the region of **420-470 Hz**.\n\n### 3. Finger Holes as Moving Feet\n- Opening a hole **shortens L_eff** and raises the pitch. A small hole in a thick wall acts as only a partial opening, so the effective foot lies **below** the hole; this is why hole size and wall thickness are tuning tools.\n- The row of open holes forms a **tone-hole lattice** that reflects low frequencies and lets high ones pass beyond a **cutoff frequency**, shaping the timbre and the ease of upper notes.\n- **Cross-fingering** (closing a hole below an open one) lowers a note slightly and helps reach the microtonal alagu steps.\n\n### 4. Overblowing and the Three Registers\n- With the **same fingering**, a faster and shorter jet selects a higher resonance of the column:\n  - **n = 1:** fundamental register.\n  - **n = 2:** **octave** (2:1). The first overblown register.\n  - **n = 3:** **twelfth** (octave plus fifth, 3:1), used in the top register with special fingerings.\n  - **n = 4:** double octave.\n- Tamil musical writing distinguishes three qualities of tone and register, preserved in the commentaries:\n  - **Melivu (மெலிவு):** soft, gentle low register, the fundamental.\n  - **Samam (சமம்):** even, balanced middle register, the first octave.\n  - **Valivu (வலிவு):** strong, forceful high register, the twelfth and above.\n- Because the bamboo bore is not perfectly cylindrical and the node is a stopper, the registers are slightly **stretched**; the maker's stopper distance and hole undercutting bring them back into line.\n\n### 5. Physics Behind Kuzhal Vazhi\n- A flute's pitch is set by its **fixed geometry**: once burned, the holes cannot move. A stringed yazh, by contrast, drifts with humidity and string tension. This physical fact underlies the Tamil rule that the yazh follows the flute.\n"
  },
  {
    "slug": "concept-sangam-kuzhal-vazhi-yazh-aerophone-melodic-primacy-and-modal-aesthetics",
    "file": "concept-sangam-kuzhal-vazhi-yazh-aerophone-melodic-primacy-and-modal-aesthetics.md",
    "category": "concept",
    "name_en": "Sangam Kuzhal Vazhi Yazh: Aerophone Melodic Primacy & Modal Aesthetics",
    "name_ta": "குழல்வழி நின்றது யாழே: சங்கத் தமிழ் இசையில் குழலின் முதன்மையும் பண் அழகியலும்",
    "era": "Sangam Era to Medieval Era",
    "year_start": -300,
    "year_end": 1300,
    "thinai": "mullai",
    "summary_en": "The Tamil ensemble axiom from the Silappadikaram Arangetru Kadai, 'kuzhal vazhi ninrathu yazhe, yazh vazhi ninrathu thannumai' - the stringed yazh tunes itself to the unalterable pitch of the bamboo flute, the thannumai drum follows the yazh, and the muzhavu and amanthirikai follow in turn - making the fixed-geometry aerophone the pitch and melodic reference of the orchestra; it ties the kuzhal to the landscape aesthetics of thinai (the herdsman's mullai flute at dusk, the kurinji hills of wind-sounded bamboo), to the palai modal rotation system (vattappalai) and the consonance relations inai, kilai, pagai and natpu, and to the ideal of a breath-sustained, unbroken, voice-like melodic line.",
    "summary_ta": "சிலப்பதிகார அரங்கேற்று காதையின் இசை விதி: 'குழல்வழி நின்றது யாழே, யாழ்வழித் தண்ணுமை நின்றது' - மாற்ற முடியாத மூங்கில் குழலின் சுருதிக்கு யாழ் தன்னைச் சேர்த்துக் கொள்ளும்; யாழை தண்ணுமை பின்பற்றும்; பின் முழவும் ஆமந்திரிகையும். குழலே இசைக்குழுவின் சுருதி ஆதாரம்; முல்லைக் கோவலர் மாலைக் குழல், குறிஞ்சி மூங்கில் காற்றிசை, வட்டப்பாலை பண் சுழற்சி, இணை, கிளை, பகை, நட்பு இசைத் தொடர்புகள்.",
    "sources": [
      "Silappadikaram, Arangetru Kadai (Canto 3), 'kuzhal vazhi ninrathu yazhe' passage, ed. U.V. Swaminatha Iyer with Adiyarkunallar's commentary",
      "Silappadikaram, Aaychiyar Kuravai (Canto 17), herdsmen's kuzhal and kuravai dance",
      "Ramanathan, S., Music in Cilappatikaaram (1979)",
      "Vipulananda, Swami, Yazh Nool (1947), palai system and vattappalai",
      "Zvelebil, K.V., The Smile of Murugan: On Tamil Literature of South India (1973), thinai landscape aesthetics"
    ],
    "content": "---\nslug: concept-sangam-kuzhal-vazhi-yazh-aerophone-melodic-primacy-and-modal-aesthetics\ncategory: concept\nname_en: Sangam Kuzhal Vazhi Yazh: Aerophone Melodic Primacy & Modal Aesthetics\nname_ta: குழல்வழி நின்றது யாழே: சங்கத் தமிழ் இசையில் குழலின் முதன்மையும் பண் அழகியலும்\nera: Sangam Era to Medieval Era\nyear_start: -300\nyear_end: 1300\nthinai: mullai\nsummary_en: The Tamil ensemble axiom from the Silappadikaram Arangetru Kadai, 'kuzhal vazhi ninrathu yazhe, yazh vazhi ninrathu thannumai' - the stringed yazh tunes itself to the unalterable pitch of the bamboo flute, the thannumai drum follows the yazh, and the muzhavu and amanthirikai follow in turn - making the fixed-geometry aerophone the pitch and melodic reference of the orchestra; it ties the kuzhal to the landscape aesthetics of thinai (the herdsman's mullai flute at dusk, the kurinji hills of wind-sounded bamboo), to the palai modal rotation system (vattappalai) and the consonance relations inai, kilai, pagai and natpu, and to the ideal of a breath-sustained, unbroken, voice-like melodic line.\nsummary_ta: சிலப்பதிகார அரங்கேற்று காதையின் இசை விதி: 'குழல்வழி நின்றது யாழே, யாழ்வழித் தண்ணுமை நின்றது' - மாற்ற முடியாத மூங்கில் குழலின் சுருதிக்கு யாழ் தன்னைச் சேர்த்துக் கொள்ளும்; யாழை தண்ணுமை பின்பற்றும்; பின் முழவும் ஆமந்திரிகையும். குழலே இசைக்குழுவின் சுருதி ஆதாரம்; முல்லைக் கோவலர் மாலைக் குழல், குறிஞ்சி மூங்கில் காற்றிசை, வட்டப்பாலை பண் சுழற்சி, இணை, கிளை, பகை, நட்பு இசைத் தொடர்புகள்.\nsources:\n  - Silappadikaram, Arangetru Kadai (Canto 3), 'kuzhal vazhi ninrathu yazhe' passage, ed. U.V. Swaminatha Iyer with Adiyarkunallar's commentary\n  - Silappadikaram, Aaychiyar Kuravai (Canto 17), herdsmen's kuzhal and kuravai dance\n  - Ramanathan, S., Music in Cilappatikaaram (1979)\n  - Vipulananda, Swami, Yazh Nool (1947), palai system and vattappalai\n  - Zvelebil, K.V., The Smile of Murugan: On Tamil Literature of South India (1973), thinai landscape aesthetics\n---\n\n# Sangam Kuzhal Vazhi Yazh: Aerophone Melodic Primacy & Modal Aesthetics\n\nIn the **Arangetru Kadai** of the **Silappadikaram**, after describing the masters of dance, song, drum, yazh and flute who trained Madhavi, Ilango Adigal states how the ensemble is held together:\n\n> **குழல்வழி நின்றது யாழே யாழ்வழித் தண்ணுமை நின்றது தகவே ...**\n> *kuzhal vazhi ninrathu yazhe, yazh vazhit thannumai ninrathu thakave ...*\n> \"The yazh stood following the flute; the thannumai drum fittingly stood following the yazh ...\" and so on to the muzhavu and amanthirikai.\n\n### 1. The Axiom: Kuzhal Vazhi\n- The **kuzhal (flute)** sets the pitch. The **yazh** (the arched or boat harp) is tuned **to the flute**. The **thannumai** drum's head is tuned to the yazh, and the **muzhavu** and the small **amanthirikai** drum follow.\n- This is a **chain of reference** from a fixed-pitch instrument to adjustable ones. It is the reverse of later practice in which the drone and voice lead.\n\n### 2. Why the Flute Leads\n- **Unalterable pitch:** once the bamboo is seasoned and its holes burned, the flute's pitches are **fixed by geometry** (see the standing-wave dossier). Gut or fibre yazh strings stretch and slip with heat, damp and play.\n- **Breath and voice:** the flute sustains an **unbroken, gliding, breath-shaped line** closest to the singing voice. Tamil aesthetics values this continuous melodic flow (isai ozhukku).\n- **Melodic primacy:** the flute carried the tune in dance accompaniment and the yazh supported it, so the flute was literally the \"way\" (**vazhi**) others followed.\n\n### 3. Flute and Landscape (Thinai)\n- **Mullai** (pastoral forest): the herdsman (kovalan / aayar) playing the kuzhal while grazing cattle and at dusk is a central Sangam image, linked with Mayon (Krishna); the Aaychiyar Kuravai of the Silappadikaram stages it.\n- **Kurinji** (hills): poets describe wind sounding through **bamboo bored by beetles** like a flute, the natural origin of the instrument.\n- Each thinai has its own **pann** and **yazh**; the flute could play them all by modal rotation.\n\n### 4. Modal Aesthetics\n- From the seven svaras (kural ... tharam) the Tamils derived **seven palai modes** by taking each svara in turn as tonic, arranged on a circle - **vattappalai**.\n- Svara relations were classed as **inai** (unison/octave), **kilai** (consonant fifth/fourth), **pagai** (dissonant) and **natpu** (friendly), guiding which notes may sustain against the flute's tonic.\n- A pann is thus not only a scale but a **mood joined to a landscape, a time of day and a theme**: the mullai evening of waiting, the kurinji night of union.\n\n### 5. Legacy\n- The principle survives in Tamil temple and folk practice where the wind instrument (flute, later **nagaswaram**) leads the ensemble and drums follow.\n"
  },
  {
    "slug": "institution-kuzhal-isai-guilds-temple-vadya-melam-and-pastoral-wind-musician-brotherhoods",
    "file": "institution-kuzhal-isai-guilds-temple-vadya-melam-and-pastoral-wind-musician-brotherhoods.md",
    "category": "institution",
    "name_en": "Kuzhal Isai Guilds, Temple Vadya Melam & Pastoral Wind Musician Brotherhoods",
    "name_ta": "குழலிசைக் குழுக்கள், கோயில் வாத்திய மேளம் மற்றும் முல்லைக் கோவலர் குழலிசைச் சகோதரத்துவம்",
    "era": "Sangam Era to Vijayanagara Era",
    "year_start": -300,
    "year_end": 1650,
    "thinai": "mullai",
    "summary_en": "The social institutions that made, taught and played the kuzhal: hereditary paanar and koothar bard troupes in which a kuzhalasiriyan flute master trained performers, Chola and Pandya temple vadya melam ensembles whose wind players received land grants and daily rice allowances recorded in inscriptions for playing at daily puja and festival processions, the pastoral aayar and kovalar herdsmen's brotherhoods of the mullai tract who passed on cattle-calling flute melodies and kuravai dance songs, and hill-dwelling bamboo-cutting and flute-making households who supplied seasoned culms and finished flutes along the Kongu forest trade routes, with master-to-disciple transmission (guru-sishya) of fingering, tuning and pann repertoire.",
    "summary_ta": "குழலைச் செய்து, கற்பித்து, வாசித்த சமூக அமைப்புகள்: குழலாசிரியன் பயிற்றுவித்த பாணர், கூத்தர் மரபுக் குழுக்கள்; நாள் பூசைக்கும் திருவிழா ஊர்வலத்துக்கும் வாசித்த குழல் இசைஞர்களுக்கு நிலக்கொடையும் நெல் படியும் அளித்த சோழ, பாண்டிய கோயில் வாத்திய மேளக் கல்வெட்டுகள்; மாடு மேய்க்கும் குழல் மெட்டுகளையும் குரவைப் பாடல்களையும் பரப்பிய முல்லை ஆயர், கோவலர் சகோதரத்துவம்; கொங்குக் காட்டுப் பாதைகளில் மூங்கிலும் குழலும் வழங்கிய மலைக் குடும்பங்கள்.",
    "sources": [
      "Silappadikaram, Arangetru Kadai (Canto 3) on the kuzhalasiriyan, and Aaychiyar Kuravai (Canto 17)",
      "South Indian Inscriptions, Vol. II (Hultzsch), Rajarajeswaram temple staff and musician allotments",
      "Nilakanta Sastri, K.A., The Colas (1955), temple establishments and musicians",
      "Kersenboom, S.C., Nityasumangali: Devadasi Tradition in South India (1987), temple ensemble organisation",
      "Kailasapathy, K., Tamil Heroic Poetry (1968), panar and kootar bards"
    ],
    "content": "---\nslug: institution-kuzhal-isai-guilds-temple-vadya-melam-and-pastoral-wind-musician-brotherhoods\ncategory: institution\nname_en: Kuzhal Isai Guilds, Temple Vadya Melam & Pastoral Wind Musician Brotherhoods\nname_ta: குழலிசைக் குழுக்கள், கோயில் வாத்திய மேளம் மற்றும் முல்லைக் கோவலர் குழலிசைச் சகோதரத்துவம்\nera: Sangam Era to Vijayanagara Era\nyear_start: -300\nyear_end: 1650\nthinai: mullai\nsummary_en: The social institutions that made, taught and played the kuzhal: hereditary paanar and koothar bard troupes in which a kuzhalasiriyan flute master trained performers, Chola and Pandya temple vadya melam ensembles whose wind players received land grants and daily rice allowances recorded in inscriptions for playing at daily puja and festival processions, the pastoral aayar and kovalar herdsmen's brotherhoods of the mullai tract who passed on cattle-calling flute melodies and kuravai dance songs, and hill-dwelling bamboo-cutting and flute-making households who supplied seasoned culms and finished flutes along the Kongu forest trade routes, with master-to-disciple transmission (guru-sishya) of fingering, tuning and pann repertoire.\nsummary_ta: குழலைச் செய்து, கற்பித்து, வாசித்த சமூக அமைப்புகள்: குழலாசிரியன் பயிற்றுவித்த பாணர், கூத்தர் மரபுக் குழுக்கள்; நாள் பூசைக்கும் திருவிழா ஊர்வலத்துக்கும் வாசித்த குழல் இசைஞர்களுக்கு நிலக்கொடையும் நெல் படியும் அளித்த சோழ, பாண்டிய கோயில் வாத்திய மேளக் கல்வெட்டுகள்; மாடு மேய்க்கும் குழல் மெட்டுகளையும் குரவைப் பாடல்களையும் பரப்பிய முல்லை ஆயர், கோவலர் சகோதரத்துவம்; கொங்குக் காட்டுப் பாதைகளில் மூங்கிலும் குழலும் வழங்கிய மலைக் குடும்பங்கள்.\nsources:\n  - Silappadikaram, Arangetru Kadai (Canto 3) on the kuzhalasiriyan, and Aaychiyar Kuravai (Canto 17)\n  - South Indian Inscriptions, Vol. II (Hultzsch), Rajarajeswaram temple staff and musician allotments\n  - Nilakanta Sastri, K.A., The Colas (1955), temple establishments and musicians\n  - Kersenboom, S.C., Nityasumangali: Devadasi Tradition in South India (1987), temple ensemble organisation\n  - Kailasapathy, K., Tamil Heroic Poetry (1968), panar and kootar bards\n---\n\n# Kuzhal Isai Guilds, Temple Vadya Melam & Pastoral Wind Musician Brotherhoods\n\nA flute tradition needs three things: players, teachers and makers. In the Tamil country each was held by an institution.\n\n### 1. Bard Troupes and the Kuzhalasiriyan\n- The Sangam **paanar** (bards) and **koothar** (dancer-actors) travelled as troupes with drums, yazh and flutes, performing at the courts of chieftains (the arruppadai poems describe their journeys).\n- The **Silappadikaram** names the **kuzhalasiriyan** (flute master) among Madhavi's teachers and describes his skill: playing the pann correctly, following the dance and the song, and keeping the ensemble in tune. The teacher was a recognised professional.\n- Knowledge of **fingering, tuning, pann and the 22 alagu** passed from **master to disciple** within these families.\n\n### 2. Temple Vadya Melam\n- From the Pallava and Chola periods temples maintained **vadya melam** (instrumental ensembles) to play at the daily **puja** times and at **festival processions** of the deity.\n- Inscriptions record **land grants (nilam), shares and daily rice allowances (nel)** for temple musicians, including drummers and wind players, and for the singers of Tevaram hymns. Rajaraja I's establishment at the Thanjavur Rajarajeswaram is the best documented.\n- Positions were **hereditary**, attached to a house and a share of temple land; the musician owed service on fixed days.\n- Over time the loud double-reed **nagaswaram** took the outdoor processional role, while the bamboo flute remained in the dance hall and chamber ensemble.\n\n### 3. Pastoral Wind Musician Brotherhoods\n- In the **mullai** pastoral tract the **aayar / kovalar** herdsmen played the kuzhal while grazing: tunes to call and move cattle, to pass time and to court.\n- Their **kuravai** circle dances, staged in the Aaychiyar Kuravai, combined song, flute and dance in worship of Mayon.\n- These melodies were learned in the cattle camp and village common, passed from elder herdsmen to boys - an informal but durable brotherhood.\n\n### 4. Makers and Suppliers\n- Flutes were made by **hill households** who cut and seasoned bamboo, often the same communities that worked bamboo for baskets and staffs, and by musicians themselves.\n- Seasoned culms and finished flutes moved along forest trade paths such as the **Kongu routes through Sathyamangalam** to the plains towns and temple cities.\n\n### 5. Continuity\n- Later Carnatic flute practice, and the revival of the bamboo flute in the twentieth century, drew on these lineages, while folk herdsmen's flute survives in village festivals.\n"
  },
  {
    "slug": "text-silappadikaram-arangetru-kadai-and-malaipadukadam-verses-on-vangiyam-flutes",
    "file": "text-silappadikaram-arangetru-kadai-and-malaipadukadam-verses-on-vangiyam-flutes.md",
    "category": "text",
    "name_en": "Silappadikaram Arangetru Kadai & Malaipadukadam Verses on Vangiyam Flutes",
    "name_ta": "சிலப்பதிகார அரங்கேற்று காதை மற்றும் மலைபடுகடாம் பாடல்களில் வங்கியக் குழல்",
    "era": "Sangam Era to Medieval Era",
    "year_start": -100,
    "year_end": 1300,
    "thinai": "kurinji",
    "summary_en": "The literary witnesses to the Tamil flute: the Silappadikaram Arangetru Kadai's portrait of Madhavi's debut and its kuzhalasiriyan flute master, with Adiyarkunallar's medieval commentary preserving the flute's measurements, materials and svara-hole rules from lost music treatises; and Perunkausikanar's Malaipadukadam in the Pattuppattu, the guide poem to chieftain Nannan of the hill country, whose catalogue of the koothar troupe's instruments slung in bags includes the vangiyam bamboo flute among drums and the yazh, and whose mountain soundscape of waterfalls, wind and bamboo forms the poetic ecology of the kurinji flute; together with Sangam images of beetle-bored bamboo sounding in the wind.",
    "summary_ta": "தமிழ்க் குழலுக்கான இலக்கியச் சான்றுகள்: மாதவியின் அரங்கேற்றமும் குழலாசிரியனும் விவரிக்கும் சிலப்பதிகார அரங்கேற்று காதை; மறைந்த இசை நூல்களிலிருந்து குழலின் அளவு, பொருள், சுர-துளை விதிகளைக் காத்த அடியார்க்குநல்லார் உரை; பத்துப்பாட்டில் பெருங்கௌசிகனாரின் மலைபடுகடாம் - நன்னனிடம் ஆற்றுப்படுத்தும் கூத்தர் பையில் முழவு, யாழுடன் வங்கியக் குழல்; மலையருவி, காற்று, மூங்கில் ஒலிகள்; வண்டு துளைத்த மூங்கில் காற்றில் இசைக்கும் சங்கப் படிமம்.",
    "sources": [
      "Silappadikaram of Ilango Adigal, Arangetru Kadai (Canto 3), ed. U.V. Swaminatha Iyer with Arumpadavurai and Adiyarkunallar's commentary",
      "Malaipadukadam of Perunkausikanar (Pattuppattu 10), ed. U.V. Swaminatha Iyer with Naccinarkkiniyar's commentary",
      "Chelliah, J.V., Pattupattu: Ten Tamil Idylls (1946), English translation of Malaipadukadam",
      "Parthasarathy, R., The Cilappatikaram: The Tale of an Anklet (1993), translation",
      "Kurunthogai and Akananuru poems on wind-sounded bamboo (Sangam anthologies)"
    ],
    "content": "---\nslug: text-silappadikaram-arangetru-kadai-and-malaipadukadam-verses-on-vangiyam-flutes\ncategory: text\nname_en: Silappadikaram Arangetru Kadai & Malaipadukadam Verses on Vangiyam Flutes\nname_ta: சிலப்பதிகார அரங்கேற்று காதை மற்றும் மலைபடுகடாம் பாடல்களில் வங்கியக் குழல்\nera: Sangam Era to Medieval Era\nyear_start: -100\nyear_end: 1300\nthinai: kurinji\nsummary_en: The literary witnesses to the Tamil flute: the Silappadikaram Arangetru Kadai's portrait of Madhavi's debut and its kuzhalasiriyan flute master, with Adiyarkunallar's medieval commentary preserving the flute's measurements, materials and svara-hole rules from lost music treatises; and Perunkausikanar's Malaipadukadam in the Pattuppattu, the guide poem to chieftain Nannan of the hill country, whose catalogue of the koothar troupe's instruments slung in bags includes the vangiyam bamboo flute among drums and the yazh, and whose mountain soundscape of waterfalls, wind and bamboo forms the poetic ecology of the kurinji flute; together with Sangam images of beetle-bored bamboo sounding in the wind.\nsummary_ta: தமிழ்க் குழலுக்கான இலக்கியச் சான்றுகள்: மாதவியின் அரங்கேற்றமும் குழலாசிரியனும் விவரிக்கும் சிலப்பதிகார அரங்கேற்று காதை; மறைந்த இசை நூல்களிலிருந்து குழலின் அளவு, பொருள், சுர-துளை விதிகளைக் காத்த அடியார்க்குநல்லார் உரை; பத்துப்பாட்டில் பெருங்கௌசிகனாரின் மலைபடுகடாம் - நன்னனிடம் ஆற்றுப்படுத்தும் கூத்தர் பையில் முழவு, யாழுடன் வங்கியக் குழல்; மலையருவி, காற்று, மூங்கில் ஒலிகள்; வண்டு துளைத்த மூங்கில் காற்றில் இசைக்கும் சங்கப் படிமம்.\nsources:\n  - Silappadikaram of Ilango Adigal, Arangetru Kadai (Canto 3), ed. U.V. Swaminatha Iyer with Arumpadavurai and Adiyarkunallar's commentary\n  - Malaipadukadam of Perunkausikanar (Pattuppattu 10), ed. U.V. Swaminatha Iyer with Naccinarkkiniyar's commentary\n  - Chelliah, J.V., Pattupattu: Ten Tamil Idylls (1946), English translation of Malaipadukadam\n  - Parthasarathy, R., The Cilappatikaram: The Tale of an Anklet (1993), translation\n  - Kurunthogai and Akananuru poems on wind-sounded bamboo (Sangam anthologies)\n---\n\n# Silappadikaram Arangetru Kadai & Malaipadukadam Verses on Vangiyam Flutes\n\nNo bamboo flute survives from the Sangam age; bamboo does not last. What survives is **text**: an epic, its commentary and the guide poems. They show the flute as a mature, theorised instrument.\n\n### 1. Silappadikaram: Arangetru Kadai (Canto 3)\n- The canto describes the debut (**arangetram**) of the dancer **Madhavi** before the Chola king at Puhar.\n- It lists her teachers: the dance master, the music composer, the poet, the **thannumai** drummer, the **yazh** player and the **kuzhalasiriyan** (flute master). Of the flute master it says he could play the pann as the song required, follow the drum and the dance, and keep the notes correct.\n- The canto gives the orchestral rule **\"kuzhal vazhi ninrathu yazhe\"** - the yazh follows the flute (see the kuzhal-vazhi concept dossier).\n- It also describes the stage, the screens and the measuring of the theatre, showing how much was measured by rule.\n\n### 2. Adiyarkunallar's Commentary\n- The medieval commentator **Adiyarkunallar** (c. 12th-13th century) explains the flute passage at length, quoting older treatises:\n  - materials: **bamboo, sandalwood, bronze, red catechu, ebony**;\n  - the length of **20 viralkadai**, the blowhole **2 viralkadai** from the end, a **1 viralkadai** gap and seven holes **1 viralkadai** apart;\n  - the seven svaras **kural, thutham, kaikkilai, uzhai, ili, vilari, tharam**, the 22 alagu and the qualities **valivu, melivu, samam**;\n  - faults of blowing and of tone that a good kuzhalasiriyan avoids.\n- Without this commentary the technical side of Tamil flute making would be lost.\n\n### 3. Malaipadukadam (Pattuppattu)\n- **Malaipadukadam** (\"the sound of the mountain\"), by **Perunkausikanar**, is an **arruppadai** guide poem: an experienced bard directs a koothar troupe to the generous hill chieftain **Nannan** of Pal Kundram (Navirmalai).\n- It catalogues the troupe's **instruments carried in bags**: the **muzhavu** drums, the **yazh**, the small drums and the **vangiyam (bamboo flute)**, with the cymbals and horns of travelling players.\n- Its title points to the **mountain soundscape**: roaring waterfalls, the cries of hill people, elephants, wind in bamboo. The poem frames the flute within the **kurinji** world of bamboo forests.\n\n### 4. Bamboo That Sings by Itself\n- Sangam anthology poems describe **bamboo bored by beetles (vandu)** through which the wind whistles like a flute, while the hills echo. Poets used it as the natural model of the kuzhal.\n\n### 5. Value as Evidence\n- Together these texts date the instrument's theory to at least the **early centuries CE** and its notated measurements to the medieval commentary, and connect it with **dance, bards and the hill landscape**.\n"
  },
  {
    "slug": "place-sathyamangalam-ancient-kongu-bamboo-flute-and-vangiyam-haven",
    "file": "place-sathyamangalam-ancient-kongu-bamboo-flute-and-vangiyam-haven.md",
    "category": "place",
    "name_en": "Sathyamangalam: Ancient Kongu Bamboo Flute & Vangiyam Haven",
    "name_ta": "சத்தியமங்கலம்: பண்டைய கொங்கு மூங்கில் குழல் மற்றும் வங்கியப் புகலிடம்",
    "era": "Sangam Era to Vijayanagara Era",
    "year_start": -300,
    "year_end": 1650,
    "thinai": "kurinji",
    "lat": 11.5033,
    "lng": 77.2444,
    "summary_en": "Sathyamangalam on the Bhavani river in the Kongu country (Erode district), where the Western and Eastern Ghats meet around the Thalavadi plateau and the Bannari foothills, a bamboo source for flutes: its dry deciduous and moist forests hold dense stands of Bambusa bambos and Dendrocalamus strictus on high slopes; Irula, Sholaga and other hill communities cut and seasoned culms, and the town sat on the Kongu trade route over the Gajalhatti and Dimbam passes to the Mysore plateau, carrying seasoned bamboo and finished flutes to plains temples and to Bhavani, Kodumanal and Karur; it lay at the edge of Kongu Chera, Ganga, Hoysala and Vijayanagara rule, and a Vijayanagara-era fort stood by the river.",
    "summary_ta": "ஈரோடு மாவட்டம் கொங்கு நாட்டில் பவானி ஆற்றங்கரையில் மேற்கு, கிழக்குத் தொடர்ச்சி மலைகள் தாளவாடி பீடபூமி, பண்ணாரி அடிவாரத்தில் சந்திக்கும் சத்தியமங்கலம்: உயர்ந்த சரிவுகளில் அடர்ந்த மூங்கில் காடுகள்; இருளர், சோளகர் மலைமக்கள் மூங்கில் வெட்டிப் பதப்படுத்தினர்; கஜல்ஹட்டி, திம்பம் கணவாய் வழி மைசூர் பீடபூமிக்குச் செல்லும் கொங்கு வணிகப் பாதையில் பதப்படுத்திய மூங்கிலும் குழல்களும் பவானி, கொடுமணல், கரூர் வரை சென்றன; விஜயநகரக் கால ஆற்றங்கரைக் கோட்டை.",
    "sources": [
      "Francis, W., Madras District Gazetteers: Coimbatore (1908), Satyamangalam taluk, forests and fort",
      "Gamble, J.S., The Bambuseae of British India (1896), Bambusa arundinacea (bambos) and Dendrocalamus strictus range",
      "Sathyamangalam Tiger Reserve Management Plan, Tamil Nadu Forest Department (2013), vegetation and bamboo",
      "Rajan, K., Kodumanal excavations reports, Kongu trade routes (Journal of Tamil Studies, 1990s)",
      "Arokiaswami, M., The Kongu Country (1956)"
    ],
    "content": "---\nslug: place-sathyamangalam-ancient-kongu-bamboo-flute-and-vangiyam-haven\ncategory: place\nname_en: Sathyamangalam: Ancient Kongu Bamboo Flute & Vangiyam Haven\nname_ta: சத்தியமங்கலம்: பண்டைய கொங்கு மூங்கில் குழல் மற்றும் வங்கியப் புகலிடம்\nera: Sangam Era to Vijayanagara Era\nyear_start: -300\nyear_end: 1650\nthinai: kurinji\nlat: 11.5033\nlng: 77.2444\nsummary_en: Sathyamangalam on the Bhavani river in the Kongu country (Erode district), where the Western and Eastern Ghats meet around the Thalavadi plateau and the Bannari foothills, a bamboo source for flutes: its dry deciduous and moist forests hold dense stands of Bambusa bambos and Dendrocalamus strictus on high slopes; Irula, Sholaga and other hill communities cut and seasoned culms, and the town sat on the Kongu trade route over the Gajalhatti and Dimbam passes to the Mysore plateau, carrying seasoned bamboo and finished flutes to plains temples and to Bhavani, Kodumanal and Karur; it lay at the edge of Kongu Chera, Ganga, Hoysala and Vijayanagara rule, and a Vijayanagara-era fort stood by the river.\nsummary_ta: ஈரோடு மாவட்டம் கொங்கு நாட்டில் பவானி ஆற்றங்கரையில் மேற்கு, கிழக்குத் தொடர்ச்சி மலைகள் தாளவாடி பீடபூமி, பண்ணாரி அடிவாரத்தில் சந்திக்கும் சத்தியமங்கலம்: உயர்ந்த சரிவுகளில் அடர்ந்த மூங்கில் காடுகள்; இருளர், சோளகர் மலைமக்கள் மூங்கில் வெட்டிப் பதப்படுத்தினர்; கஜல்ஹட்டி, திம்பம் கணவாய் வழி மைசூர் பீடபூமிக்குச் செல்லும் கொங்கு வணிகப் பாதையில் பதப்படுத்திய மூங்கிலும் குழல்களும் பவானி, கொடுமணல், கரூர் வரை சென்றன; விஜயநகரக் கால ஆற்றங்கரைக் கோட்டை.\nsources:\n  - Francis, W., Madras District Gazetteers: Coimbatore (1908), Satyamangalam taluk, forests and fort\n  - Gamble, J.S., The Bambuseae of British India (1896), Bambusa arundinacea (bambos) and Dendrocalamus strictus range\n  - Sathyamangalam Tiger Reserve Management Plan, Tamil Nadu Forest Department (2013), vegetation and bamboo\n  - Rajan, K., Kodumanal excavations reports, Kongu trade routes (Journal of Tamil Studies, 1990s)\n  - Arokiaswami, M., The Kongu Country (1956)\n---\n\n# Sathyamangalam: Ancient Kongu Bamboo Flute & Vangiyam Haven\n\n**Sathyamangalam** (சத்தியமங்கலம்) stands on the **Bhavani river** in the north of the Kongu country, today in **Erode district**. Behind it the **Western Ghats** (Nilgiri slopes) and the **Eastern Ghats** meet, enclosing the **Thalavadi plateau** and the forests now protected as the **Sathyamangalam Tiger Reserve**.\n\n### 1. A Bamboo Country\n- The foothills around **Bannari** and the slopes up to Thalavadi carry **dry and moist deciduous forest with dense bamboo**: *Bambusa bambos* (the thorny giant clump bamboo) along streams and *Dendrocalamus strictus* (kal moongil) on drier ridges.\n- **High-slope culms** grow slowly, with dense walls, the kind flute makers prefer (see the culm seasoning technology dossier).\n- Colonial forest records list Satyamangalam as a major bamboo coupe district supplying the plains.\n\n### 2. Hill Communities\n- **Irula, Sholaga (Soliga)** and other forest communities have long cut bamboo for houses, baskets, mats and instruments. Herdsmen's and hill people's flutes, blown at night camps and festivals, are part of their life.\n- The kurinji world of the Sangam poems - bamboo, elephants, hill millet, wind in the culms - is the everyday landscape here.\n\n### 3. Crossroads of the Kongu Trade\n- Sathyamangalam lies at the foot of the **Dimbam and Gajalhatti passes** onto the **Mysore plateau**, an old route from the Karnataka uplands to the Kaveri plains.\n- Down the Bhavani it connects to **Bhavani (Kooduthurai)** and the Kongu trade centres of **Kodumanal** and **Karur**, the Sangam-age Chera emporium. Forest goods - bamboo, honey, sandal, ivory - flowed down this route.\n- Seasoned culms and finished flutes travelled the same way to the temple towns.\n\n### 4. Political Frontier\n- The area changed hands between **Kongu Cheras, Western Gangas, Cholas, Hoysalas** and **Vijayanagara**. A **Vijayanagara-era fort** stood on the riverbank, and Madurai Nayaka and Mysore rulers later contested it.\n- Frontier temples and festivals such as **Bannari Amman** drew musicians and ensembles, sustaining demand for wind players and instruments.\n\n### 5. Why a Flute Haven\n- Here the three needs of the kuzhal met: **the right bamboo** on the slopes, **forest people skilled in cutting and seasoning** it, and **a trade road** to the musicians of the plains.\n"
  }
]

EDGES = [
  [
    "place-sathyamangalam-ancient-kongu-bamboo-flute-and-vangiyam-haven",
    "supplies_material_to",
    "technology-hill-bamboo-culm-seasoning-bore-piercing-and-hot-iron-hole-burning-technology",
    "material_culture",
    "Sangam Era to Vijayanagara Era",
    "High-slope Bambusa bambos stands of the Sathyamangalam-Thalavadi forests supply the dense-walled culms that are oil-cured and bored with hot iron.",
    "Francis, Coimbatore District Gazetteer (1908); Gamble, Bambuseae of British India (1896)"
  ],
  [
    "technology-hill-bamboo-culm-seasoning-bore-piercing-and-hot-iron-hole-burning-technology",
    "utilizes_artifact",
    "artifact-tapered-iron-boring-rods-braziers-and-viralkadai-calibrated-tuning-gauges",
    "material_culture",
    "Sangam Era to Modern Era",
    "Tapered red-hot iron rods from the charcoal brazier pierce the node diaphragms and pointed irons burn the muthirai and finger holes.",
    "Deva, Musical Instruments of India (1978)"
  ],
  [
    "technology-hill-bamboo-culm-seasoning-bore-piercing-and-hot-iron-hole-burning-technology",
    "produces_artifact",
    "artifact-seasoned-female-bamboo-pullanguzhal-embouchure-cork-and-cloth-travel-sheaths",
    "material_culture",
    "Sangam Era to Modern Era",
    "Seasoning, bore burning and hole burning yield the finished pullanguzhal with its node or cork stopper.",
    "Sambamoorthy, Dictionary of South Indian Music (1959)"
  ],
  [
    "technology-silappadikaram-viralkadai-hole-spacing-and-heptatonic-pann-tuning-technology",
    "depends_on",
    "technology-hill-bamboo-culm-seasoning-bore-piercing-and-hot-iron-hole-burning-technology",
    "material_culture",
    "Sangam Era to Medieval Era",
    "Viralkadai hole layout and pann tuning are applied to the seasoned, bored blank.",
    "Silappadikaram, Arangetru Kadai, Adiyarkunallar's commentary"
  ],
  [
    "technology-silappadikaram-viralkadai-hole-spacing-and-heptatonic-pann-tuning-technology",
    "applies_concept",
    "concept-cylindrical-pipe-standing-wave-acoustics-and-overblowing-harmonic-physics",
    "material_culture",
    "Sangam Era to Modern Era",
    "Each opened hole shortens the effective length of the open-open cylinder, and overblowing reuses the seven holes in the octave and twelfth registers.",
    "Fletcher & Rossing, The Physics of Musical Instruments (1998)"
  ],
  [
    "concept-air-jet-edge-vortex-fluid-dynamics-and-helmholtz-embouchure-resonance",
    "explains",
    "artifact-seasoned-female-bamboo-pullanguzhal-embouchure-cork-and-cloth-travel-sheaths",
    "material_culture",
    "Sangam Era to Modern Era",
    "Planar jet oscillation at the muthirai labium and the stopper-cavity end correction explain why the pullanguzhal sounds and how lip coverage shades its pitch.",
    "Coltman, JASA 44 (1968)"
  ],
  [
    "concept-sangam-kuzhal-vazhi-yazh-aerophone-melodic-primacy-and-modal-aesthetics",
    "derives_from",
    "concept-cylindrical-pipe-standing-wave-acoustics-and-overblowing-harmonic-physics",
    "material_culture",
    "Sangam Era to Medieval Era",
    "The flute's pitch is fixed by burned-hole geometry, so the drifting yazh must follow it: kuzhal vazhi ninrathu yazhe.",
    "Silappadikaram, Arangetru Kadai (Canto 3)"
  ],
  [
    "text-silappadikaram-arangetru-kadai-and-malaipadukadam-verses-on-vangiyam-flutes",
    "documents",
    "technology-silappadikaram-viralkadai-hole-spacing-and-heptatonic-pann-tuning-technology",
    "material_culture",
    "Sangam Era to Medieval Era",
    "The Arangetru Kadai and Adiyarkunallar's commentary record the 20-viralkadai length, 2-viralkadai muthirai, 1-viralkadai gap and seven equal holes.",
    "Silappadikaram, ed. U.V. Swaminatha Iyer"
  ],
  [
    "institution-kuzhal-isai-guilds-temple-vadya-melam-and-pastoral-wind-musician-brotherhoods",
    "perpetuates",
    "concept-sangam-kuzhal-vazhi-yazh-aerophone-melodic-primacy-and-modal-aesthetics",
    "material_culture",
    "Sangam Era to Vijayanagara Era",
    "Kuzhalasiriyan lineages, temple vadya melam and herdsmen's brotherhoods kept the flute as the ensemble's pitch reference and carried the pann repertoire.",
    "South Indian Inscriptions Vol. II; Silappadikaram Aaychiyar Kuravai"
  ],
  [
    "place-sathyamangalam-ancient-kongu-bamboo-flute-and-vangiyam-haven",
    "hosts_institution",
    "institution-kuzhal-isai-guilds-temple-vadya-melam-and-pastoral-wind-musician-brotherhoods",
    "material_culture",
    "Sangam Era to Vijayanagara Era",
    "Hill bamboo-cutting households and festival temples of the Kongu frontier sustained flute makers and wind players along the Bhavani trade route.",
    "Arokiaswami, The Kongu Country (1956)"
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
        props_dict = {"category": d["category"], "canonical_file": d["file"]}
        if "lat" in d and "lng" in d:
            props_dict["lat"] = d["lat"]
            props_dict["lng"] = d["lng"]
        props = json.dumps(props_dict)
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
