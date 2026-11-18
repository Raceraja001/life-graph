#!/usr/bin/env python3
"""
Harvester: Batch 72 Corpus 3 - Ancient Tamil Dry Ginger Sukku Decoction, Panakam & Palm Jaggery Elixirs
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
        "slug": "technology-sun-dried-sukku-limestone-peeling-crushing-and-decoction-brewing",
        "file": "technology-sun-dried-sukku-limestone-peeling-crushing-and-decoction-brewing.md",
        "category": "technology",
        "name_en": "Dry Ginger Rhizome Alkaline Peeling, Coarse Stone Crushing & Controlled Water Decoction Simmering",
        "name_ta": "சுக்கு சுண்ணாம்புத் தோல்நீக்கம், உரல் இடிப்பு மற்றும் கட்டுப்படுத்தப்பட்ட குடிநீர் காய்ச்சும் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Hot-half brewing craft of the Valliyur and Nanguneri dry plains, which turns stone-hard sukku into sukku kudineer, the dry ginger decoction drunk beside the cold karuppatti panakam: rubbing the chalk-coated rhizome in slaked limestone chunnambu wash so the alkali lifts the last papery skin and the clinging grit without cutting into the oleoresin cortex, breaking the brittle sukku into coarse pea-sized grit under a short vertical lift of the granite kuzhavi pestle in the stone ural rather than milling it to flour, and then simmering that grit in a measured three-to-one water charge in a clay pot over an ember fire held just under a rolling boil until the liquor reduces by two thirds to one part, so that the water-soluble 6-shogaol, zingerone and gingerol fractions pass into the kudineer while the volatile zingiberene aroma is not driven off, the pot never allowed to gallop and never covered tight, and the finished decoction strained hot through muslin onto palm jaggery for the Valliyur panakam service.",
        "summary_ta": "வள்ளியூர்-நாங்குநேரி வறண்ட சமவெளியின் வெப்பப் பானமாகிய சுக்கு குடிநீரைக் காய்ச்சும் கைவினை: கல்லெனக் கெட்டியான சுக்கை சுண்ணாம்பு நீரில் தேய்த்துக் கழுவி, காரம் மேல்தோலையும் ஒட்டிய மண்ணையும் மட்டும் நீக்கி எண்ணெய்ச் சத்துள்ள பட்டையைச் சிதைக்காமல் காத்து; பின் கல் உரலில் கருங்கல் குழவியைக் குறுகிய உயரத்தில் தூக்கி இடித்து, மாவாக அரைக்காமல் பட்டாணி அளவு பரட்டையாக உடைத்து; அந்தப் பரட்டையை மூன்று பங்கு நீருடன் மண்பாத்திரத்தில் இட்டு, கொதி பொங்காமல் தணல் தீயில் மெதுவாகக் காய்ச்சி ஒரு பங்காகச் சுருக்கி — நீரில் கரையும் 6-ஷோகோல், ஜிஞ்சரோன், ஜிஞ்சரால் பகுதிகள் குடிநீருக்கு இறங்கவும், ஆவியாகும் ஜிஞ்சிபரீன் நறுமணம் பறந்துவிடாமலும் இருக்க; பாத்திரத்தை இறுக மூடாமல், சுருங்கிய குடிநீரை சூடாகவே மெல்லிய துணியில் வடித்து பனங்கருப்பட்டியின் மேல் வார்த்து வள்ளியூர்ப் பானகமாகப் பகிரும் முறை.",
        "sources": [
            "Siddha Pathartha Guna Chintamani on Sukku Kudineer and Kashayam Preparations",
            "Tamil Nadu Agricultural University, Post-Harvest Processing of Dry Ginger",
            "Oral Testimony of Valliyur and Nanguneri Nattu Marunthu Brewers"
        ],
        "content": "# Dry Ginger Rhizome Alkaline Peeling, Coarse Stone Crushing & Controlled Water Decoction Simmering\n\nAt **Valliyur** and **Nanguneri** the dry ginger (**சுக்கு**, *sukku*) is not merely cured, it is **brewed**. This craft makes **சுக்கு குடிநீர்** (*sukku kudineer*), the hot dry-ginger decoction that is drunk beside the cold **பனங்கருப்பட்டி பானகம்** (*karuppatti panakam*) of the same courtyard. The whole skill lies in three refusals: do not scrape too deep, do not grind to flour, and do not let the pot boil hard.\n\n### 1. Alkaline Limestone Wash (*சுண்ணாம்புத் தோல்நீக்கம்*)\n- Traded sukku arrives **chalk-coated and gritty** from its curing yards. The Valliyur brewer rubs it in a **slaked limestone (*சுண்ணாம்பு*, *chunnambu*) wash** with a coir wad, so the **alkali lifts the last papery epidermis** and the clinging field grit.\n- The lime does the work that a knife would do badly: a blade cuts into the **oleoresin-rich cortical layer** just under the skin, where the gingerols sit. Alkali only loosens what is already dead.\n- The rinsed rhizome is **sun-snapped dry** for a day so it breaks clean instead of bruising.\n\n### 2. Coarse Crushing in the Ural (*உரல் இடிப்பு*)\n- Dry sukku is **brittle, not tough**. It is dropped into the deep **stone ural** and broken with a **short vertical lift of the heavy granite kuzhavi** pestle: the pestle is bounced, not swung.\n- The target is **coarse pea-sized grit** (*பரட்டை*), never flour. Flour clouds the liquor, scorches on the pot wall, blocks the muslin and gives a flat bitter decoction; coarse grit gives **clear amber kudineer** and can be boiled twice.\n\n### 3. Controlled Water Decoction (*கட்டுப்படுத்தப்பட்ட காய்ச்சல்*)\n- The grit goes into an unglazed **clay pot** with a **measured three-to-one water charge** (three padi of water to one of crushed sukku) and sits over an **ember fire**, held at a **shiver just under a rolling boil**.\n- The liquor is reduced **by two thirds, to one part** (*மூன்றில் ஒன்று*). Reduction is read by eye on the pot wall and by the ring of the ladle, not by clock.\n- The pot is **never covered tight** and **never allowed to gallop**: a hard boil drives off the **volatile zingiberene and citral aroma** and strips the decoction to harsh heat alone.\n\n### 4. Straining and the Panakam Hand-Off\n- The decoction is **strained hot through fine muslin** (*வடிகட்டும் துணி*) and poured **directly onto broken palm jaggery** in the serving pot, so the karuppatti dissolves in the residual heat without a second boiling.\n- Spent grit is kept for a weak **second brew** given to children, and finally fed to the cattle.\n\n### 5. What the Craft Will Not Do\n- No iron vessel (it blackens the liquor), no tight lid, no powder, no sugar. **Karuppatti only**, added off the fire, which is the junction where this hot craft meets the cold **panakam** craft of the same household."
    },
    {
        "slug": "technology-palm-karuppatti-cardamom-syrup-blending-and-panakam-cooling-infusion",
        "file": "technology-palm-karuppatti-cardamom-syrup-blending-and-panakam-cooling-infusion.md",
        "category": "technology",
        "name_en": "Palm Karuppatti Dissolution, Pepper-Cardamom Clarification & Earthenware Panakam Maturation",
        "name_ta": "பனங்கருப்பட்டி கரைத்தல், மிளகு ஏலக்காய் நறுமணச் சேர்ப்பு மற்றும் மண்பானைப் பானகம் முதிர்வாக்கல் முறை",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Cold-half craft of the Valliyur panakam courtyards, the counterpart of the hot sukku kudineer: shaving dark palm karuppatti cakes off the coconut-shell mould and dissolving them in cold unboiled well water so the jaggery is never cooked and its palmyra aroma survives, settling the slurry an hour so grit, lime and cane fibre fall as a dark sludge, decanting and clarifying the liquor through doubled muslin again and again until it runs clear mahogany, then folding in the Valliyur panakam aromatics off the heat entirely, bruised green cardamom, a pinch of coarse pepper, dry ginger sukku powder, edible camphor pacha karpooram, crushed tulsi and lime juice, and finally maturing the drink two to six hours in a wide-bellied unglazed earthen panakam pitcher whose evaporating porous wall drops the liquid several degrees below air temperature while the spice oils infuse, the finished panakam always drunk the same day and never refrigerated or reheated.",
        "summary_ta": "வள்ளியூர்ப் பானக முற்றங்களின் குளிர்ப் பானக் கைவினை, சுக்கு குடிநீரின் இணைப் பாதி: சிரட்டை அச்சிலிருந்து கரும்பனங்கருப்பட்டியைச் சீவி எடுத்து, கொதிக்காத கிணற்று நீரில் குளிரவே கரைத்து — கருப்பட்டியை ஒருபோதும் காய்ச்சாமல் அதன் பனை நறுமணத்தைக் காப்பாற்றி; கரைசலை ஒரு மணி நேரம் அடைய விட்டு மண், சுண்ணாம்பு, நார்க் கசடுகள் அடியில் படியச் செய்து; தெளிந்த நீரை இரட்டை மெல்லிய துணியில் மீண்டும் மீண்டும் வடித்து செம்பழுப்பாகத் தெளிவாக்கி; பின் தீயில் வைக்காமலே நறுமணப் பொருட்களைச் சேர்த்து — நசுக்கிய பச்சை ஏலக்காய், சிறிது மிளகுத் தூள், சுக்குப் பொடி, பச்சைக் கற்பூரம், நசுக்கிய துளசி, எலுமிச்சைச் சாறு; இறுதியாக அகன்ற வயிறுள்ள மெருகிடாத மண் பானகப் பானையில் இரண்டு முதல் ஆறு மணி நேரம் முதிரவைத்து — நுண்துளைச் சுவர் ஆவியாதலால் பானகம் சுற்றுக் காற்றைவிடச் சில பாகை குளிர்ந்து நறுமண எண்ணெய்கள் ஊறும்; பானகம் அன்றே அருந்தப்படும், குளிர்சாதனமோ மறுசூடோ இல்லை.",
        "sources": [
            "Siddha Pathartha Guna Chintamani on Panaka Kalpa and Cooling Drinks",
            "Tamil Nadu Culinary Heritage Documentation Project, Festival Beverages",
            "Oral Testimony of Valliyur Panakam Pandal Keepers"
        ],
        "content": "# Palm Karuppatti Dissolution, Pepper-Cardamom Clarification & Earthenware Panakam Maturation\n\nIf the **sukku kudineer** is the hot half of the Valliyur courtyard, **பானகம்** (*panakam*) is the cold half. It is the one Tamil sweet drink that is **never cooked**: palm **கருப்பட்டி** (*karuppatti*) is dissolved in **cold well water**, cleared by settling and straining alone, spiced off the fire, and then **matured in a porous clay pitcher** that chills it by its own evaporation.\n\n### 1. Shaving the Karuppatti (*கருப்பட்டி சீவுதல்*)\n- Dark **palmyra jaggery cakes**, moulded in coconut shells (*சிரட்டை*), are **shaved thin** with a curved knife rather than broken, so they dissolve quickly without stirring up grit.\n- Grading matters: pale, hard, over-limed karuppatti gives a chalky panakam. The brewer wants the **soft, dark, slightly sticky cake** that smells of smoke and palm.\n\n### 2. Cold Dissolution (*குளிர் கரைசல்*)\n- Shavings are steeped in **cold unboiled well water** and worked by hand. **Heat is refused absolutely**: boiling would caramelise the sugars, darken the drink to a syrup note and destroy the fresh palmyra volatiles that are the whole point of panakam.\n\n### 3. Settling and Muslin Clarification (*தெளிவாக்கல்*)\n- The slurry **stands an hour**. Field grit, excess slaked lime from the boiling pans and palm fibre **settle out as a dark sludge**.\n- The clear liquor is **decanted off the sediment** and then passed through **doubled fine muslin**, twice or three times, until it runs a **clear mahogany** with no cloud. Clarification here is purely physical; no albumin, no bark mucilage, no clarifying boil.\n\n### 4. Aromatics Off the Fire (*நறுமணச் சேர்ப்பு*)\n- Into the cleared liquor go **bruised green cardamom**, a **pinch of coarse-cracked pepper**, **sukku (dry ginger) powder**, a grain of **edible camphor** (*பச்சைக் கற்பூரம்*), crushed **tulsi** leaf and **lime juice**.\n- Pepper and sukku are not for heat but for **balance**: they keep a cold sweet jaggery drink from sitting heavy and chilling the stomach, which is the Siddha reason the pairing is fixed.\n\n### 5. Earthenware Maturation (*மண்பானை முதிர்வு*)\n- The panakam rests **two to six hours** in a **wide-bellied unglazed earthen pitcher**. Water weeping through the porous wall **evaporates and pulls the drink several degrees below air temperature**, while the spice oils slowly infuse.\n- Panakam is drunk the **same day**. It is never refrigerated, never reheated, and never carried over: by the second day wild yeasts on the karuppatti begin a faint fermentation."
    },
    {
        "slug": "artifact-stone-crushed-sukku-kashayam-concentrates-and-earthen-panakam-pitchers",
        "file": "artifact-stone-crushed-sukku-kashayam-concentrates-and-earthen-panakam-pitchers.md",
        "category": "artifact",
        "name_en": "Clay-Simmered Sukku Kashayam Decoctions, Cold Jaggery Panakam Nectars & Herbal Confections",
        "name_ta": "மண்பானைச் சுக்குக் கஷாயங்கள், குளிர் பனங்கருப்பட்டி பானகங்கள் மற்றும் மூலிகை லேகியங்கள்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "The finished drinkable artifacts of the Valliyur and Nanguneri craft: the hot clay-simmered sukku kashayam reduced to a third, a clear amber bitter-sharp decoction poured over karuppatti and drunk at dawn or after a heavy meal for wind and cold; the cold karuppatti panakam nectar, dark mahogany, cardamom-and-pepper scented, camphor-cooled, carried in wide-bellied earthen panakam pitchers and ladled free to pilgrims at the roadside water pandal; the sukku malli coriander-ginger brew of the coffee-less afternoon; the thick black sukku-karuppatti lehyam confection taken by the spoon in the cold months and the pepper-sukku kaapi given to nursing mothers; and the small dried panakam cakes of karuppatti, sukku powder and cardamom pressed to be broken into water on the road, all of them made and drunk in the same day with no preservative, no refrigeration and no reheating.",
        "summary_ta": "வள்ளியூர்-நாங்குநேரி கைவினையின் நிறைவுப் பானங்கள்: மூன்றில் ஒன்றாகச் சுருக்கிய மண்பானைச் சுக்குக் கஷாயம் — தெளிந்த பொன்னிறக் காரக் குடிநீர், கருப்பட்டியின் மேல் வார்த்து விடியலிலும் கனமான உணவுக்குப் பின்னும் வாதத்திற்கும் குளிர்ச்சிக்கும் அருந்தப்படுவது; குளிர் பனங்கருப்பட்டிப் பானகம் — கருஞ்செம்பழுப்பு நிறம், ஏலக்காய் மிளகு நறுமணம், பச்சைக் கற்பூரக் குளிர்ச்சி, அகன்ற மண் பானகப் பானைகளில் சுமந்து வழிப்போக்கர் தண்ணீர்ப் பந்தலில் இலவசமாக அளக்கப்படுவது; காபி இல்லாத பிற்பகலின் சுக்கு மல்லி நீர்; குளிர் மாதங்களில் கரண்டியால் உண்ணப்படும் கரும் சுக்கு-கருப்பட்டி லேகியம் மற்றும் பாலூட்டும் தாய்மார்களுக்கு அளிக்கும் மிளகு-சுக்குக் காபி; வழியில் நீரில் கரைத்துக் கொள்ள கருப்பட்டி, சுக்குப் பொடி, ஏலத்தால் அழுத்தி உருவாக்கிய சிறு பானக வில்லைகள் — அனைத்தும் அன்றே செய்து அன்றே அருந்தப்படுவன, பதார்த்தமோ குளிர்சாதனமோ மறுசூடோ இன்றி.",
        "sources": [
            "Siddha Pathartha Guna Chintamani on Panaka Kalpa and Cooling Drinks",
            "Tamil Nadu Culinary Heritage Documentation Project, Festival Beverages",
            "Oral Testimony of Valliyur Panakam Pandal Keepers"
        ],
        "content": "# Clay-Simmered Sukku Kashayam Decoctions, Cold Jaggery Panakam Nectars & Herbal Confections\n\nOne rhizome and one palm cake, two opposite drinks: the **hot sukku kashayam** and the **cold karuppatti panakam**. The Valliyur household keeps both pots standing in the same corner of the kitchen.\n\n### 1. Sukku Kashayam (*சுக்குக் கஷாயம்*)\n- Reduced to **one third** in a clay pot, strained hot, it is a **clear amber liquor**, sharply pungent with a clean bitter finish, poured over broken **karuppatti** in the tumbler.\n- Drunk **at dawn on an empty stomach** or **after a heavy feast**, for *vaayu* (wind), cold, blocked chest and a stalled stomach. Half a tumbler is the adult dose.\n\n### 2. Karuppatti Panakam (*பனங்கருப்பட்டிப் பானகம்*)\n- The cold drink is **dark mahogany and perfectly clear**, scented with **cardamom and cracked pepper**, cooled by **edible camphor** and sharpened with lime.\n- It travels in **wide-bellied unglazed earthen panakam pitchers** and is ladled out **free to pilgrims and carters** at the roadside **தண்ணீர்ப் பந்தல்** (water pandal) through the Chithirai heat.\n\n### 3. Sukku Malli and Pepper Kaapi\n- **சுக்கு மல்லி** (*sukku malli*), coriander seed boiled with crushed sukku and jaggery, is the afternoon brew of houses that keep no coffee.\n- **Pepper-sukku kaapi**, thicker and darker, is the drink given to **nursing mothers** for forty days after childbirth.\n\n### 4. Sukku-Karuppatti Lehyam (*லேகியம்*)\n- Crushed sukku, karuppatti, pepper, long pepper and ghee are cooked down to a **thick almost black confection** taken **by the spoon** through the cold months, the household stand-in for a physician.\n\n### 5. Road Panakam Cakes\n- For travel, karuppatti is pressed with **sukku powder and cardamom** into **small dried panakam cakes** to be **broken into water on the road** — an instant panakam, centuries before the sachet.\n\n### 6. Keeping\n- None of these keep. The lehyam lasts a season; the kashayam and the panakam are made and finished **the same day**, with **no preservative, no refrigeration and no reheating**."
    },
    {
        "slug": "artifact-heavy-granite-sukku-kuzhavi-crushers-and-bell-metal-kashayam-vessels",
        "file": "artifact-heavy-granite-sukku-kuzhavi-crushers-and-bell-metal-kashayam-vessels.md",
        "category": "artifact",
        "name_en": "Heavy Granite Sukku Crushers, Fine Muslin Kashayam Strainers & Bronze Boiling Urulis",
        "name_ta": "கனத்த சுக்கு இடிக்கும் கருங்கல் குழவிகள், மெல்லிய வடிகட்டும் துணிகள் மற்றும் வெண்கலக் கஷாய உருளிகள்",
        "era": "Ancient to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Material toolkit of the Valliyur sukku kudineer and panakam household: the deep narrow-mouthed granite ural mortar sunk into the courtyard floor and its long heavy granite kuzhavi pestle, bounced in a short vertical lift to crack brittle sukku into coarse grit, with a smaller hand kuzhavi and a flat ammi slab for cardamom and pepper; squares of fine and doubled bleached muslin on a split-bamboo hoop for straining the hot kashayam and clarifying the cold panakam liquor; thick-walled bell metal and cast bronze kashayam urulis and narrow-necked unglazed clay decoction pots that take the ember heat evenly and are reserved for decoction alone; wide-bellied porous earthen panakam pitchers with a cloth tied over the mouth; coconut-shell and bamboo ladles, palm-leaf and brass measuring padi for the three-to-one water charge, and a curved karuppatti shaving knife, with iron vessels refused throughout because ginger and jaggery tannins blacken in iron.",
        "summary_ta": "வள்ளியூர்ச் சுக்குக் குடிநீர் மற்றும் பானக வீட்டின் பொருள் சாதனங்கள்: முற்றத்தின் தரையில் புதைத்த குறுகிய வாய் கொண்ட ஆழமான கருங்கல் உரலும், அதன் நீளமான கனத்த கருங்கல் குழவியும் — குறுகிய உயரத்தில் தூக்கி இடித்து கெட்டியான சுக்கைப் பரட்டையாக உடைக்கும்; ஏலம், மிளகுக்கு சிறிய கைக் குழவியும் தட்டையான அம்மிக் கல்லும்; சூடான கஷாயத்தை வடிக்கவும் குளிர்ந்த பானகக் கரைசலைத் தெளிவாக்கவும் மூங்கில் வட்டத்தில் கட்டிய மெல்லிய, இரட்டை வெள்ளைத் துணித் துண்டுகள்; தணல் வெப்பத்தைச் சமமாக ஏற்கும் தடித்த சுவர் வெண்கல, செம்பு-வெண்கலக் கஷாய உருளிகளும் குறுகிய கழுத்து மெருகிடாத மண் கஷாயப் பாத்திரங்களும் — குடிநீருக்கு மட்டுமே ஒதுக்கப்பட்டவை; வாயில் துணி கட்டிய அகன்ற வயிறுள்ள நுண்துளை மண் பானகப் பானைகள்; சிரட்டை, மூங்கில் கரண்டிகள்; மூன்றுக்கு ஒன்று நீர் அளக்கும் பனையோலை, பித்தளைப் படிகள்; கருப்பட்டி சீவும் வளைந்த கத்தி; இரும்புப் பாத்திரங்கள் முற்றிலும் விலக்கப்படுகின்றன — இஞ்சியும் கருப்பட்டியும் இரும்பில் கறுத்துவிடும்.",
        "sources": [
            "Government Museum Chennai, South Indian Bronze and Bell Metal Collection",
            "Tirunelveli District Craft, Stone and Pottery Survey",
            "Oral Testimony of Valliyur and Nanguneri Nattu Marunthu Brewers"
        ],
        "content": "# Heavy Granite Sukku Crushers, Fine Muslin Kashayam Strainers & Bronze Boiling Urulis\n\nThe Valliyur decoction kit is chosen against two enemies: **iron** and **fine powder**. Everything in it is stone, clay, cloth, bronze or palm.\n\n### 1. The Ural and the Kuzhavi (*உரல், குழவி*)\n- The crusher is a **deep, narrow-mouthed granite ural** mortar **sunk into the courtyard floor** so it cannot rock, worked with a **long heavy granite kuzhavi** pestle.\n- Technique is in the lift: the kuzhavi is **bounced in a short vertical drop**, letting its own weight **crack the brittle sukku into coarse grit**. A long swing powders it, and powder ruins the liquor.\n- Beside it stand a **small hand kuzhavi** and a flat **ammi** slab for bruising **cardamom and pepper** for the panakam.\n\n### 2. Muslin Strainers (*வடிகட்டும் துணி*)\n- Squares of **fine bleached muslin**, used single for the **hot kashayam** and **doubled** for clarifying the **cold panakam liquor**, are tied over a **split-bamboo hoop** that sits on the pot mouth.\n- Cloth is **boiled and sun-dried** after every use; a sour strainer will turn a day's panakam.\n\n### 3. Decoction Vessels (*கஷாயப் பாத்திரங்கள்*)\n- Decoction goes into **thick-walled bell metal and cast bronze urulis** whose mass holds **even ember heat without scorching**, or into **narrow-necked unglazed clay pots**, which are the Siddha preference and are **reserved for decoction alone** so no curry fat taints them.\n- **Iron is refused** everywhere: ginger and jaggery phenolics strike **blue-black in iron** and carry a metallic taste.\n\n### 4. The Panakam Pitcher (*பானகப் பானை*)\n- The cold drink lives in a **wide-bellied porous earthen pitcher**, mouth **tied with cloth**, standing on wet sand in the pandal so its weeping wall keeps the panakam cool all afternoon.\n\n### 5. Ladles and Measures\n- **Coconut-shell** (*சிரட்டை*) and **bamboo** ladles only, dry always; **palm-leaf and brass padi measures** set the **three-to-one water charge**; and a **curved shaving knife** takes thin flakes off the karuppatti cake."
    },
    {
        "slug": "concept-gingerol-to-shogaol-thermal-dehydration-and-digestive-thermodynamics",
        "file": "concept-gingerol-to-shogaol-thermal-dehydration-and-digestive-thermodynamics.md",
        "category": "concept",
        "name_en": "Gingerol to 6-Shogaol Thermal Conversion, Gastric Vasodilation & Anti-Flatulent Thermogenesis",
        "name_ta": "ஜிஞ்சரால்-ஷோகோல் வெப்ப வேதிமாற்றம், இரைப்பை இரத்தக்குழாய் விரிவடைதல் மற்றும் செரிமான வெப்பவியல்",
        "era": "Ancient to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "science",
        "summary_en": "Pharmacology of the Valliyur sukku kudineer and panakam pairing, read as a problem in heat transport rather than in flavour: the simmering decoction completes in the pot the dehydration of 6-gingerol to 6-shogaol, whose greater lipophilicity makes it the agonist that actually reaches the TRPV1 vanilloid receptors lining the gastric and duodenal mucosa, where receptor firing triggers reflex splanchnic vasodilation, a measurable rise in mucosal blood flow, warm perfusion of the gut wall and the sensation of inner warmth that Siddha calls ushna veeriyam; the same signalling accelerates gastric emptying and small-bowel transit and relaxes the lower oesophageal and pyloric sphincters so trapped gas is released, which is the carminative anti-flatulent action against vaayu; thermogenically, shogaol and zingerone raise brown-fat sympathetic tone and diet-induced thermogenesis for a small metabolic heat gain, while the karuppatti sucrose and the clay-pot evaporative chill of the panakam supply the opposing cold vector, so hot kudineer and cold panakam together hold the body in thermal balance across the Chithirai summer.",
        "summary_ta": "வள்ளியூர்ச் சுக்குக் குடிநீர்-பானக இணையின் மருந்தியல், சுவையின் கணக்காக அல்லாமல் வெப்பப் போக்குவரத்தின் கணக்காக: மெதுவாகக் கொதிக்கும் குடிநீரில் 6-ஜிஞ்சரால் நீர்நீக்கமாகி 6-ஷோகோலாக முழுமையாக மாறுகிறது; அதன் கூடிய கொழுப்பு-கரைதிறன் காரணமாகவே அது இரைப்பை, சிற்றுடல் சளிப்படலத்தின் TRPV1 வெனில்லாய்டு ஏற்பிகளை உண்மையில் சென்றடைகிறது; ஏற்பிகள் தூண்டப்படுவதால் பிளீகன இரத்தக்குழாய்கள் விரிந்து, சளிப்படல இரத்த ஓட்டம் அளக்கத்தக்க அளவில் உயர்ந்து, குடற்சுவர் சூடாகப் பாய்ந்து, சித்த மருத்துவம் 'உஷ்ண வீரியம்' எனும் உள்வெப்ப உணர்வு பிறக்கிறது; அதே சமிக்ஞை இரைப்பை காலியாதலையும் சிறுகுடல் நகர்வையும் விரைவாக்கி, உணவுக்குழாய்-பைலோரிக் தசைவளையங்களைத் தளர்த்தி அடைபட்ட வாயுவை வெளியேற்றுவதே வாதத்திற்கு எதிரான வாயு அகற்றும் செயல்; வெப்பவியல் அளவில் ஷோகோலும் ஜிஞ்சரோனும் பழுப்புக் கொழுப்பின் அனுதாப இயக்கத்தையும் உணவு சார்ந்த வெப்ப உற்பத்தியையும் சிறிது உயர்த்துகின்றன; மறுபுறம் கருப்பட்டிச் சுக்ரோஸும் மண்பானை ஆவியாதல் குளிர்ச்சியும் எதிர்த் திசை குளிர் வெக்டரை அளிக்கின்றன — சூடான குடிநீரும் குளிர்ந்த பானகமும் சேர்ந்து சித்திரைக் கோடையில் உடலை வெப்பச் சமநிலையில் நிறுத்துகின்றன.",
        "sources": [
            "Siddha Pathartha Guna Chintamani on Sukku Kudineer and Kashayam Preparations",
            "Journal of Ethnopharmacology, Zingiber officinale Gastrointestinal Motility Studies",
            "Central Food Technological Research Institute, Spice Oleoresin Thermochemistry"
        ],
        "content": "# Gingerol to 6-Shogaol Thermal Conversion, Gastric Vasodilation & Anti-Flatulent Thermogenesis\n\nWhy does a tumbler of **sukku kudineer** make the chest and belly go warm, and why must a cold **karuppatti panakam** stand beside it? The Valliyur pairing is best read as a **heat-transport problem in the gut wall**, not a question of taste.\n\n### 1. The Conversion Finishes in the Pot\n- Curing converts much of the rhizome's **6-gingerol** to **6-shogaol**; the **simmering decoction finishes the job**, since the dehydration is heat- and acid-catalysed and the pot sits acidic and hot for an hour.\n- What matters for this node is not the pungency but the **lipophilicity**: shogaol crosses the mucus layer and the enterocyte membrane far better than gingerol, so it is the molecule that **actually reaches the receptors**.\n\n### 2. Gastric and Duodenal Vasodilation (*இரைப்பை இரத்த ஓட்டம்*)\n- Shogaol and zingerone are agonists at **TRPV1 vanilloid receptors** on the sensory endings lining the **gastric and duodenal mucosa**.\n- Receptor firing releases **CGRP and substance P**, producing **reflex splanchnic vasodilation** and a measurable **rise in mucosal blood flow**. Warm blood perfusing the gut wall *is* the felt warmth — the **உஷ்ண வீரியம்** (*ushna veeriyam*, heating potency) of the Siddha materia medica, arriving by haemodynamics rather than by calories.\n\n### 3. The Carminative Action Against Vaayu (*வாயு அகற்றல்*)\n- The same signalling **accelerates gastric emptying** and shortens **small-bowel transit time**, and **relaxes the lower oesophageal and pyloric sphincters**.\n- Trapped gas held behind a tight sphincter is **released upward and onward**: this is the **anti-flatulent, carminative** effect for which sukku kudineer is given after a heavy feast, and the mechanism behind its classification as the chief drug for **வாதம்** (*vaatham*, wind).\n\n### 4. Thermogenesis (*வெப்ப உற்பத்தி*)\n- Beyond the local effect, shogaol raises **sympathetic tone to brown adipose tissue** and lifts **diet-induced thermogenesis** slightly, a small true gain in metabolic heat; it also **suppresses 5-HT3-mediated nausea**, which is why the same decoction settles a churning stomach.\n\n### 5. The Opposing Cold Vector\n- Against all this heat the **panakam** supplies the counter-term: **karuppatti sucrose and glucose** for fast cooling energy, **lime and tulsi** acids, **edible camphor** on the receptor side for an illusory coolness, and the real **evaporative chill of the porous clay pitcher**.\n- Hot **kudineer** and cold **panakam** are therefore a single prescription with two signs, and the household that keeps both pots is holding the body in **thermal balance across the Chithirai summer**."
    },
    {
        "slug": "concept-valliyur-nanguneri-dry-red-soil-plain-and-palmyra-jaggery-elixir-terroir",
        "file": "concept-valliyur-nanguneri-dry-red-soil-plain-and-palmyra-jaggery-elixir-terroir.md",
        "category": "concept",
        "name_en": "Valliyur Red Sandy Loam Microclimate, Palmyrah Karuppatti Terroir & Mountain Ginger Synergy",
        "name_ta": "வள்ளியூர் செம்மண் சமவெளி தட்பவெப்பம், பனங்கருப்பட்டி சூழலியல் மற்றும் மலை இஞ்சி கூட்டுத்தன்மை",
        "era": "Ancient to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Terroir argument for why the Valliyur and Nanguneri plain became the Tamil country's panakam and sukku kudineer bench: a dry red sandy loam and gravelly ferruginous regolith weathered off the Mahendragiri and Kalakkad flank of the Western Ghats, poor in organic carbon, fast-draining and hot, which will not grow a watery garden crop but suits the drought-hardy palmyra Borassus flabellifer that lines every field bund here and yields the dark smoky karuppatti the panakam needs; a Mullai-Palai rain-shadow microclimate of forty degree Chithirai and Vaikasi afternoons, very low May rainfall and a reversed north-east monsoon, which makes a cold jaggery drink a physiological necessity rather than a festival luxury and makes the evaporating porous clay pitcher work at its best in low humidity; and the complementary upland supply, since the high-fibre high-oleoresin mountain ginger cured as sukku comes down the Ghat passes from the Kalakkad, Papanasam and Courtallam hills to meet the plains karuppatti in one tumbler, a vertical pairing of hill rhizome and plain palm that no single ecological zone could have produced.",
        "summary_ta": "வள்ளியூர்-நாங்குநேரி சமவெளி எப்படி தமிழ்நாட்டின் பானக-சுக்குக் குடிநீர் தளமாயிற்று என்பதற்கான சூழலியல் விளக்கம்: மகேந்திரகிரி, களக்காடு மேற்குத் தொடர்ச்சி மலைச் சரிவில் சிதைந்து உருவான வறண்ட செம்மண், சரளைக் கலந்த இரும்புச்சத்து மண் — கரிமச்சத்து குறைந்து, விரைந்து வடிந்து, வெப்பமானது; நீர்த் தோட்டப் பயிருக்கு உதவாது, ஆனால் இங்குள்ள ஒவ்வொரு வரப்பிலும் நிற்கும் வறட்சி தாங்கும் பனைக்கு (Borassus flabellifer) ஏற்றது — பானகத்திற்கு வேண்டிய கரும் புகை நறுமணக் கருப்பட்டி இதனால் கிடைக்கிறது; முல்லை-பாலை மழை நிழல் தட்பவெப்பம் — சித்திரை, வைகாசிப் பிற்பகல் நாற்பது பாகை, மே மாத மழை மிகக் குறைவு, வடகிழக்குப் பருவமழை மட்டுமே — இதனால் குளிர்ந்த கருப்பட்டிப் பானகம் விழாச் சிறப்பு அல்ல, உடல் தேவை; ஈரப்பதம் குறைவானதால் நுண்துளை மண்பானையின் ஆவியாதல் குளிர்விப்பும் சிறப்பாக வேலை செய்கிறது; மேலும் நார்ச்சத்தும் எண்ணெய்ச் சத்தும் மிக்க மலை இஞ்சி சுக்காகக் காய்ந்து களக்காடு, பாபநாசம், குற்றாலக் கணவாய்கள் வழியே இறங்கி, சமவெளிக் கருப்பட்டியுடன் ஒரே டம்ளரில் சேர்கிறது — ஒரே சூழல் மண்டலத்தால் உருவாக்க முடியாத மலை-சமவெளி செங்குத்துக் கூட்டு.",
        "sources": [
            "Tirunelveli District Gazetteer and Kalakkad Mundanthurai Working Plan",
            "Tamil Nadu Department of Agriculture, Soil Survey of the Nanguneri Block",
            "India Meteorological Department, Tirunelveli Rain-Shadow Climatology"
        ],
        "content": "# Valliyur Red Sandy Loam Microclimate, Palmyrah Karuppatti Terroir & Mountain Ginger Synergy\n\nWhy **Valliyur** and **Nanguneri**, of all the Tamil country, became the bench for **panakam** and **sukku kudineer**: the soil gives the palm, the climate makes the drink necessary, and the Ghat passes above supply the ginger the plain cannot grow.\n\n### 1. Dry Red Sandy Loam (*செம்மண் சமவெளி*)\n- The plain carries **dry red sandy loam and gravelly ferruginous regolith**, weathered off the **Mahendragiri and Kalakkad flank** of the Western Ghats — **low in organic carbon, fast-draining, hot at the surface**.\n- Such ground **will not carry a watery garden crop** without irrigation, but it suits the **drought-hardy palmyra** (**பனை**, *Borassus flabellifer*), whose deep root finds the water table and whose rows line **every field bund and boundary** from Valliyur to Radhapuram.\n- Palmyra sap boiled down on this plain gives the **dark, smoky, slightly salty karuppatti** that the panakam wants; softer, paler cane jaggery makes a flatter drink.\n\n### 2. The Mullai-Palai Rain Shadow (*மழை நிழல்*)\n- Valliyur sits in the **rain shadow** of the Ghats for the south-west monsoon and takes most of its rain from the **reversed north-east monsoon**, with **very little May rainfall** and **Chithirai and Vaikasi afternoons near forty degrees**.\n- In that heat a **cold jaggery drink is physiology, not festivity**. The same **low afternoon humidity** is what makes the **porous earthen pitcher** chill its contents efficiently — the drier the air, the harder the clay wall evaporates.\n\n### 3. Mountain Ginger Down the Passes (*மலை இஞ்சி*)\n- The plain is too hot and too dry for ginger. The rhizome comes **down the Ghat passes** from the **Kalakkad, Papanasam and Courtallam hills**, where cool shade and leaf-mould red loam give **high-fibre, high-oleoresin hands** that cure into hard, resinous **sukku** rather than soft low-fibre pickling ginger.\n\n### 4. A Vertical Pairing\n- So the tumbler is **two ecological zones deep**: **hill rhizome** from above the Ghat line and **plain palm sugar** from the field bunds below, meeting at a **transit town on the pass road**. Neither zone alone could have produced the Valliyur **panakam** tradition."
    },
    {
        "slug": "concept-sangam-panakam-hospitality-feasts-and-siddha-seasonal-dosha-alleviation",
        "file": "concept-sangam-panakam-hospitality-feasts-and-siddha-seasonal-dosha-alleviation.md",
        "category": "concept",
        "name_en": "Sangam Panakam Thirst-Quenching Hospitality, Chithirai Summer Feasts & Siddha Vata-Kapha Balance",
        "name_ta": "சங்ககாலப் பானக விருந்தோம்பல் மரபு, சித்திரை கோடைத் திருவிழாக்கள் மற்றும் வாத-கப சமநிலை நெறிமுறை",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Cultural and pharmacological doctrine of the Valliyur panakam: in the Tamil ethic of virunthombal, giving water is the lowest-threshold and highest-merit charity, and sweetened spiced panakam is water raised to hospitality, so a jaggery drink ladled free from an earthen pitcher at a roadside pandal ranks as dharmam rather than as refreshment, the host taking no coin and asking no caste; the drink belongs to the hottest ritual calendar, the Chithirai and Vaikasi temple car festivals, the Panguni Uthiram and Rama Navami pandals, Tamil New Year and the Aadi pilgrimage roads, when panakam, neer mor and nungu are poured for whole walking crowds, and it is the first thing offered to a deity in the summer abhishekam before being distributed as prasadam; and in Siddha seasonal regimen the same drink is the Chithirai kaalam answer to the mukkuttram, where accumulated Kapha liquefies in early heat and Vata rises with dehydration, the cold karuppatti sweetness pacifying Vata while the pepper, dry ginger sukku and cardamom in it cut the Kapha that a plain sweet drink would aggravate, the hot sukku kudineer being the same prescription inverted for the cold Margazhi months.",
        "summary_ta": "வள்ளியூர்ப் பானகத்தின் பண்பாட்டு-மருத்துவ நெறிமுறை: தமிழ் விருந்தோம்பல் நெறியில் தண்ணீர் அளித்தல் மிக எளிதான, மிக உயர்ந்த பேரருள் தரும் அறம்; இனிப்பும் நறுமணமும் சேர்ந்த பானகம் தண்ணீரை விருந்தோம்பல் நிலைக்கு உயர்த்துகிறது — ஆகவே வழியோரப் பந்தலில் மண்பானையிலிருந்து இலவசமாக அளக்கப்படும் கருப்பட்டிப் பானகம் விருந்து அல்ல, 'அறம்'; காசும் வாங்கப்படாது, சாதியும் வினவப்படாது; இப்பானம் வெப்பமிகு சடங்கு நாட்காட்டிக்கு உரியது — சித்திரை, வைகாசித் தேர்த் திருவிழாக்கள், பங்குனி உத்திரம், ராம நவமிப் பந்தல்கள், தமிழ்ப் புத்தாண்டு, ஆடி மாதப் பாத யாத்திரை வழிகள் — அப்போது பானகம், நீர் மோர், நுங்கு நடந்து செல்லும் கூட்டத்திற்கே வார்க்கப்படுகின்றன; கோடை அபிஷேகத்தில் இறைவனுக்கு முதலில் படைக்கப்பட்டு பின் பிரசாதமாகப் பகிரப்படுகிறது; சித்த பருவகால ஒழுக்கத்தில் சித்திரைக் காலத்தின் முக்குற்ற விடை இதுவே — திரண்ட கபம் முதல் வெப்பத்தில் கரையும், நீரிழப்பால் வாதம் எழும்; குளிர்ந்த கருப்பட்டி இனிப்பு வாதத்தை அமைதிப்படுத்த, அதில் இடப்படும் மிளகு, சுக்கு, ஏலம் வெறும் இனிப்புப் பானம் பெருக்கிவிடும் கபத்தை வெட்டுகின்றன; மார்கழிக் குளிருக்கு இதே மருந்து தலைகீழாகச் சூடான சுக்குக் குடிநீராக அமைகிறது.",
        "sources": [
            "Purananuru and Pathitruppathu on Virunthombal Hospitality",
            "Siddha Pathartha Guna Chintamani on Panaka Kalpa and Cooling Drinks",
            "Tamil Nadu Hindu Religious and Charitable Endowments Pandal Records"
        ],
        "content": "# Sangam Panakam Thirst-Quenching Hospitality, Chithirai Summer Feasts & Siddha Vata-Kapha Balance\n\n**பானகம்** (*panakam*) is the only Tamil drink whose normal price is nothing. Understanding it means reading three things together: the ethic of **விருந்தோம்பல்** (*virunthombal*), the **Chithirai** festival calendar, and the Siddha **முக்குற்றம்** (*mukkuttram*) of the hot season.\n\n### 1. Giving Water as Dharmam (*தண்ணீர் தானம்*)\n- In the Tamil moral tradition, **giving water** is the charity with the **lowest threshold and the highest merit** — it costs the giver least and saves the taker most.\n- **Panakam is water raised to hospitality**: sweetened, spiced, cooled, and still given away. Ladled from an earthen pitcher at a roadside **pandal**, it is counted **dharmam, not refreshment**. The keeper **takes no coin and asks no caste**, and the ladle touches no lip.\n\n### 2. The Hot Calendar (*கோடை நாட்காட்டி*)\n- The drink belongs to the fiercest weeks of the year: the **Chithirai and Vaikasi temple car festivals**, **Panguni Uthiram**, the **Rama Navami panakam pandals**, **Tamil New Year** and the **Aadi pilgrimage roads**, when **panakam, neer mor and nungu** are poured out for whole walking crowds.\n- In the summer **abhishekam** the panakam is **offered to the deity first** and then distributed as **prasadam**, which is how a household recipe became a public institution.\n\n### 3. Chithirai Kaalam Regimen (*சித்திரைக் கால ஒழுக்கம்*)\n- Siddha seasonal regimen reads early summer as the time when **accumulated Kapha (ஐயம்) liquefies** in the rising heat while **Vata (வாதம்) rises with dehydration** and salt loss.\n- Cold **karuppatti sweetness pacifies Vata**; but a plain sweet cold drink would **aggravate the loosened Kapha**. Hence the fixed corrective: **pepper, sukku and cardamom** folded into the panakam — pungents that **cut Kapha** without heating the drink.\n\n### 4. The Inverted Prescription\n- The same logic run backwards gives the **Margazhi and Thai** winter drink: the **hot sukku kudineer**, where the pungents lead and the karuppatti merely rounds them. **One pharmacology, two seasons, two temperatures.**"
    },
    {
        "slug": "institution-valliyur-traditional-ayurvedic-herbal-merchants-and-panakam-cottages",
        "file": "institution-valliyur-traditional-ayurvedic-herbal-merchants-and-panakam-cottages.md",
        "category": "institution",
        "name_en": "Valliyur Traditional Nattu Marunthu Herbal Guilds and Pilgrim Road Water-Pandal Charities",
        "name_ta": "வள்ளியூர் பாரம்பரிய நாட்டு மருந்து வணிகர் குழுக்கள் மற்றும் வழிப்போக்கர் தண்ணீர்ப் பந்தல் அறக்கட்டளைகள்",
        "era": "Modern Era",
        "year_start": 1900,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Human institutions that keep the Valliyur sukku kudineer and karuppatti panakam crafts alive: the nattu marunthu kadai herbal shops strung along the Valliyur bazaar and the Nanguneri road, family firms holding gunny sacks of cured sukku, pepper, long pepper, coriander, cardamom and dried herbs, whose proprietors crush sukku to order on the shop ural, sell graded kashayam churnam mixes by the padi and advise on dose without charging for the advice; the Ghat-pass trade chain from the Kalakkad and Courtallam hill collectors through Valliyur commission agents down to the Tirunelveli and Nagercoil mandis; the panakam cottages and temple kitchens that press karuppatti cakes and panakam tablets for festival demand; and above all the hereditary thanneer pandal charities, trusts and village youth associations that raise palm-thatch pandals on the pilgrim and lorry roads each Chithirai, endow them with earthen pitchers, karuppatti and ladles by subscription or by temple grant, and serve free panakam and neer mor to every passer-by for the length of the hot season.",
        "summary_ta": "வள்ளியூர்ச் சுக்குக் குடிநீர் மற்றும் கருப்பட்டிப் பானகக் கைவினைகளை உயிர்ப்புடன் காக்கும் மனித அமைப்புகள்: வள்ளியூர் கடைவீதியிலும் நாங்குநேரிச் சாலையிலும் வரிசையாக நிற்கும் நாட்டு மருந்துக் கடைகள் — காய்ந்த சுக்கு, மிளகு, திப்பிலி, மல்லி, ஏலம், உலர் மூலிகைகள் நிறைந்த சாக்குப் பொதிகளைக் கொண்ட குடும்ப நிறுவனங்கள்; கடை உரலில் கேட்டவுடன் சுக்கை இடித்துத் தருகின்றனர், படி அளவில் தரம் பிரித்த கஷாயச் சூரணக் கலவைகளை விற்கின்றனர், அளவு முறையைச் சொல்லித் தருகின்றனர் — ஆலோசனைக்குக் கட்டணம் இல்லை; களக்காடு, குற்றாலம் மலைச் சேகரிப்பாளர்களிடமிருந்து வள்ளியூர்க் கமிஷன் முகவர்கள் வழியே திருநெல்வேலி, நாகர்கோவில் மண்டிகள் வரை நீளும் கணவாய் வணிகச் சங்கிலி; திருவிழாத் தேவைக்குக் கருப்பட்டி வில்லைகளையும் பானக வில்லைகளையும் அழுத்தித் தரும் பானகக் குடிசைத் தொழில்களும் கோயில் மடைப்பள்ளிகளும்; எல்லாவற்றிற்கும் மேலாக, ஒவ்வொரு சித்திரையிலும் யாத்திரை, லாரிச் சாலைகளில் பனையோலைப் பந்தல் அமைத்து, சந்தா அல்லது கோயில் மானியத்தால் மண்பானை, கருப்பட்டி, கரண்டி வாங்கி, கோடை முழுவதும் வழிப்போக்கர் அனைவருக்கும் இலவசப் பானகமும் நீர் மோரும் வார்க்கும் பரம்பரைத் தண்ணீர்ப் பந்தல் அறக்கட்டளைகளும் ஊர் இளைஞர் சங்கங்களும்.",
        "sources": [
            "Tirunelveli District Statistical Handbook and Bazaar Trade Returns",
            "Tamil Nadu Hindu Religious and Charitable Endowments Pandal Records",
            "Oral Testimony of Valliyur Panakam Pandal Keepers"
        ],
        "content": "# Valliyur Traditional Nattu Marunthu Herbal Guilds and Pilgrim Road Water-Pandal Charities\n\nThe Valliyur **sukku kudineer** and **karuppatti panakam** crafts survive because two very different institutions carry them: a **trade** that sells the ingredients and a **charity** that gives the drink away.\n\n### 1. The Nattu Marunthu Kadai (*நாட்டு மருந்துக் கடை*)\n- Along the **Valliyur bazaar** and the **Nanguneri road** stand the **nattu marunthu** herbal shops — family firms, often third generation, with **gunny sacks of cured sukku, pepper, long pepper, coriander, cardamom** and bundles of dried herbs open at the mouth.\n- The proprietor will **crush sukku to order on the shop ural**, sell **graded kashayam churnam mixes by the padi**, and **advise the dose** for a cough or a cold stomach **without charging for the advice** — the counter doubles as a clinic.\n\n### 2. The Ghat-Pass Trade Chain (*கணவாய் வணிகம்*)\n- Behind the shops runs a chain: **hill collectors** in the **Kalakkad and Courtallam** tracts, **Valliyur commission agents** on the pass road, and the wholesale **mandis of Tirunelveli and Nagercoil**. Valliyur's place on the Ghat road is why it became the grading point.\n\n### 3. Panakam Cottages and Temple Kitchens\n- Small **cottage units** press **karuppatti cakes and panakam tablets** against festival demand, and the **temple kitchens** mix panakam in bulk for **abhishekam and prasadam** distribution.\n\n### 4. The Thanneer Pandal Charities (*தண்ணீர்ப் பந்தல் அறக்கட்டளை*)\n- The institution proper is the **hereditary thanneer pandal**: trusts, merchant families and **village youth associations** who each **Chithirai** raise **palm-thatch pandals** on the pilgrim and lorry roads.\n- They are endowed by **subscription or temple grant** with **earthen pitchers, karuppatti, sukku, cardamom and ladles**, and serve **free panakam and neer mor to every passer-by** for the length of the hot season — no coin taken, no caste asked, the ladle never touching a lip."
    },
    {
        "slug": "place-valliyur-ancient-pandya-sukku-panakam-haven",
        "file": "place-valliyur-ancient-pandya-sukku-panakam-haven.md",
        "category": "place",
        "name_en": "Valliyur: Ancient Southern Pandya Dry Ginger Decoction, Panakam & Palm Elixir Haven",
        "name_ta": "வள்ளியூர் - பண்டைய தென் பாண்டிய சுக்குக் குடிநீர், பானகம் மற்றும் பனை மருந்தியல் தளம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Valliyur (lat 8.3800, lng 77.6100), an old Pandya pass-road town and temple settlement in the Radhapuram and Nanguneri tracts of Tirunelveli district in far southern Tamil Nadu, set in Mullai-Palai dry red plains country below the Mahendragiri and Kalakkad flank of the Western Ghats where the land falls away toward Tiruchendur and the Gulf of Mannar, a rain-shadow plain of gravelly red sandy loam and palmyra-lined field bunds crossed by the ancient Pandya highway from Madurai and Tirunelveli down to Nagercoil and the Kerala passes; long a grading and transit point where hill-cured sukku, pepper and cardamom coming down the Ghat passes met the plains palmyra karuppatti going up, and famous for the Valliyur Mariamman temple whose Chithirai and Aadi festival crowds are met by thanneer pandals on every approach road; its bazaar still holds the nattu marunthu herbal shops, the courtyard granite urals and the wide-bellied earthen panakam pitchers of the Tamil sukku kudineer and karuppatti panakam elixir craft.",
        "summary_ta": "வள்ளியூர் (அட்சரேகை 8.3800, தீர்க்கரேகை 77.6100), தமிழ்நாட்டின் தென் கோடியில் திருநெல்வேலி மாவட்டத்தின் இராதாபுரம்-நாங்குநேரி வட்டாரத்தில் அமைந்த பழைய பாண்டியக் கணவாய்ச் சாலை ஊரும் கோயில் நகரும்; மேற்குத் தொடர்ச்சி மலையின் மகேந்திரகிரி-களக்காடு சரிவுக்குக் கீழே, திருச்செந்தூர் மற்றும் மன்னார் வளைகுடா நோக்கிச் சரியும் முல்லை-பாலை வறண்ட செம்மண் சமவெளி; சரளைக் கலந்த செம்மண், வரப்புகளில் வரிசையாக நிற்கும் பனைகள், மழை நிழல் நிலம்; மதுரை-திருநெல்வேலியிலிருந்து நாகர்கோவில் மற்றும் கேரளக் கணவாய்கள் வரை செல்லும் தொன்மையான பாண்டிய நெடுஞ்சாலை இதைக் கடக்கிறது; கணவாய் வழியே இறங்கும் மலைச் சுக்கு, மிளகு, ஏலமும் மேலேறும் சமவெளிப் பனங்கருப்பட்டியும் சந்திக்கும் தரம் பிரிக்கும் போக்குவரத்துத் தளமாக நெடுங்காலம் இருந்தது; வள்ளியூர் மாரியம்மன் கோயிலுக்குப் புகழ்பெற்றது — சித்திரை, ஆடி திருவிழாக் கூட்டத்தை ஒவ்வொரு நுழைவுச் சாலையிலும் தண்ணீர்ப் பந்தல்கள் வரவேற்கின்றன; அதன் கடைவீதியில் இன்றும் நாட்டு மருந்துக் கடைகளும், முற்றத்துக் கருங்கல் உரல்களும், சுக்குக் குடிநீர்-கருப்பட்டிப் பானகக் கைவினையின் அகன்ற வயிறுள்ள மண் பானகப் பானைகளும் நிறைந்துள்ளன.",
        "sources": [
            "Tirunelveli District Gazetteer and Kalakkad Mundanthurai Working Plan",
            "Tirunelveli District Statistical Handbook and Bazaar Trade Returns",
            "Archaeological Survey of India, Pandya Highway and Temple Town Survey"
        ],
        "content": "# Valliyur: Ancient Southern Pandya Dry Ginger Decoction, Panakam & Palm Elixir Haven\n\n**Valliyur** (வள்ளியூர், `lat 8.3800, lng 77.6100`) stands on the **Pandya pass road** in the **Radhapuram and Nanguneri** tracts of **Tirunelveli district**, in the far south of Tamil Nadu — a **Mullai-Palai dry plains** town where the **sukku kudineer** of the hills and the **karuppatti panakam** of the plain meet in one tumbler.\n\n### 1. The Pass-Road Town (*கணவாய்ச் சாலை ஊர்*)\n- The settlement sits below the **Mahendragiri and Kalakkad flank** of the **Western Ghats**, where the land falls away east toward **Tiruchendur** and the **Gulf of Mannar**.\n- The **ancient Pandya highway** from **Madurai and Tirunelveli** down to **Nagercoil** and the Kerala passes runs through it, which is why Valliyur became a **grading and transit point**: **hill-cured sukku, pepper and cardamom** coming down the Ghat met **plains palmyra karuppatti** going up.\n\n### 2. Mullai-Palai Dry Country\n- The plain is **rain-shadowed** gravelly **red sandy loam**, hot and fast-draining, its field bunds **lined with palmyra**, its rain mostly from the **north-east monsoon**. **Chithirai and Vaikasi** afternoons run near forty degrees.\n\n### 3. The Mariamman Temple and the Pandals\n- Valliyur is best known for the **Valliyur Mariamman temple**, whose **Chithirai and Aadi** festival crowds walk in from every direction and are met by **thanneer pandals** on each approach road, **free panakam** ladled from earthen pitchers to every arrival.\n\n### 4. The Craft Courtyards\n- The bazaar still holds the **nattu marunthu herbal shops**; the courtyards behind them hold the **sunken granite urals**, the **bell metal kashayam urulis** and the **wide-bellied earthen panakam pitchers** of the Valliyur dry ginger decoction and palm jaggery elixir craft."
    },
    {
        "slug": "text-classical-tamil-tirumurugarruppadai-and-sangam-canons-on-panakam-ambrosia",
        "file": "text-classical-tamil-tirumurugarruppadai-and-sangam-canons-on-panakam-ambrosia.md",
        "category": "text",
        "name_en": "Classical Sangam Anthology Tirumurugarruppadai & Canons on Spiced Jaggery Panakam Hospitality",
        "name_ta": "நறுமணப் பானக அமுதம் மற்றும் விருந்தோம்பல் குறித்த சங்க இலக்கிய திருமுருகாற்றுப்படைப் பதிவுகள்",
        "era": "Sangam Era to Medieval Era",
        "year_start": -300,
        "year_end": 1300,
        "thinai": "texts",
        "summary_en": "Literary warrant for the Tamil panakam and sweet-decoction hospitality tradition: Nakkeerar's Tirumurugarruppadai, the guide-poem of the Pathupattu that sends the seeker along the six hill shrines of Murugan, which in its Tiruparankundram and Tirucheeralaivai passages sets out the offerings of honey, jaggery, tender coconut water, sweet fruit juice and aromatic mixtures poured for god and guest, and whose aatruppadai form is itself the poetry of directing a thirsty traveller onward to where he will be received; read beside the Porunararruppadai and Perumpanarruppadai accounts of bards given sweetened drink and cool water at every halt, the Purananuru and Pathitruppathu praise of virunthombal and of chieftains whose thanneer pandal and open gate never closed, the Silappadikaram and Manimekalai scenes of festival drink distribution, and the later Siddha panaka kalpa chapters that take the same honey-and-jaggery spiced beverage over into formal materia medica, together forming the textual chain behind the Valliyur karuppatti panakam ladled free in the Chithirai pandals.",
        "summary_ta": "தமிழ்ப் பானகம் மற்றும் இனிப்புக் குடிநீர் விருந்தோம்பல் மரபுக்கான இலக்கியச் சான்று: பத்துப்பாட்டில் இடம்பெறும் நக்கீரரின் திருமுருகாற்றுப்படை — அறுபடை வீடுகள் வழியே தேடுவோனை ஆற்றுப்படுத்தும் பாட்டு; திருப்பரங்குன்றம், திருச்சீரலைவாய்ப் பகுதிகளில் இறைவனுக்கும் விருந்தினருக்கும் வார்க்கப்படும் தேன், வெல்லம், இளநீர், கனிச்சாறு, நறுமணக் கலவைகளின் படையல்களைப் பட்டியலிடுகிறது; ஆற்றுப்படை வடிவமே தாகமுற்ற வழிப்போக்கனை ஏற்றுக்கொள்ளப்படும் இடத்திற்கு வழிநடத்தும் கவிதை; இதனோடு பொருநராற்றுப்படை, பெரும்பாணாற்றுப்படையில் ஒவ்வொரு தங்குமிடத்திலும் பாணருக்கு அளிக்கப்படும் இனிப்புப் பானமும் குளிர்ந்த நீரும், புறநானூறு-பதிற்றுப்பத்தின் விருந்தோம்பல் புகழும் தண்ணீர்ப் பந்தலும் திறந்த வாசலும் மூடாத வள்ளல்களும், சிலப்பதிகாரம்-மணிமேகலையின் திருவிழாப் பானப் பகிர்வுக் காட்சிகளும், பின்னர் அதே தேன்-வெல்ல நறுமணப் பானத்தை முறையான மருந்தியலாக ஏற்கும் சித்த 'பானக கல்ப' அதிகாரங்களும் சேர்ந்து — சித்திரைப் பந்தல்களில் இலவசமாக வார்க்கப்படும் வள்ளியூர்க் கருப்பட்டிப் பானகத்தின் பின்னுள்ள நூல் வழித்தொடராக அமைகின்றன.",
        "sources": [
            "Tirumurugarruppadai of Nakkeerar with Nachinarkkiniyar Commentary",
            "Pathupattu Corpus, Aatruppadai Guide-Poems",
            "Purananuru and Pathitruppathu on Virunthombal Hospitality"
        ],
        "content": "# Classical Sangam Anthology Tirumurugarruppadai & Canons on Spiced Jaggery Panakam Hospitality\n\nThe sweet spiced drink has no single Sangam song of its own. Its warrant is a **chain of texts** in which **giving drink** is the recurring act — and the chain begins with a poem whose very form is the **directing of a thirsty traveller onward**.\n\n### 1. Tirumurugarruppadai (*திருமுருகாற்றுப்படை*)\n- **Nakkeerar's** poem, first of the **Pathupattu** and the opening text of the **Pathinoram Tirumurai**, is an **ஆற்றுப்படை** (*aatruppadai*): one who has been received tells another **where to go to be received**.\n- In the **Tiruparankundram** and **Tirucheeralaivai** passages the offerings are set out — **honey, jaggery, tender coconut water, sweet fruit juice, aromatic mixtures and flowers** poured for the god and, by the same gesture, for the guest. The **panakam** of later centuries is this offering list, mixed in one pot.\n\n### 2. The Other Aatruppadai Poems\n- **Porunararruppadai** and **Perumpanarruppadai** follow bards from patron to patron, and at every halt the formula repeats: **cool water, sweetened drink, shade and food** before any question is asked of the traveller.\n\n### 3. Purananuru and Pathitruppathu (*விருந்தோம்பல்*)\n- The *puram* anthologies praise chieftains whose **gate never closed and whose water-shed never ran dry**. **விருந்தோம்பல்** (*virunthombal*) is measured there not by richness but by **never turning away the thirsty** — the ethic that puts a **thanneer pandal** on a hot road.\n\n### 4. Epic and Siddha Continuation\n- **Silappadikaram** and **Manimekalai** show **festival drink distributed to crowds**; and the later **Siddha பானக கல்பம்** (*panaka kalpa*) chapters take the same honey-and-jaggery spiced beverage over into **formal materia medica**, with dose, season and dosha indications.\n\n### 5. What the Chain Licenses\n- Taken together these texts are the literary authority behind the **Valliyur karuppatti panakam** ladled free from an earthen pitcher in the **Chithirai pandals**: a drink that is simultaneously **offering, medicine and hospitality**."
    }
]

EDGES = [
    [
        "technology-sun-dried-sukku-limestone-peeling-crushing-and-decoction-brewing",
        "produces",
        "artifact-stone-crushed-sukku-kashayam-concentrates-and-earthen-panakam-pitchers",
        "material_culture",
        "Classical to Modern Era",
        "Lime-washed, ural-crushed sukku simmered to one third yields the clear amber Valliyur sukku kashayam",
        "Culinary Field Documentation"
    ],
    [
        "technology-palm-karuppatti-cardamom-syrup-blending-and-panakam-cooling-infusion",
        "produces",
        "artifact-stone-crushed-sukku-kashayam-concentrates-and-earthen-panakam-pitchers",
        "material_culture",
        "Classical to Modern Era",
        "Cold karuppatti dissolution, muslin clarification and clay maturation yield the spiced panakam nectar",
        "Culinary Field Documentation"
    ],
    [
        "technology-sun-dried-sukku-limestone-peeling-crushing-and-decoction-brewing",
        "uses_tool",
        "artifact-heavy-granite-sukku-kuzhavi-crushers-and-bell-metal-kashayam-vessels",
        "material_culture",
        "Ancient to Modern Era",
        "Granite ural and kuzhavi crack the sukku, bell metal urulis and clay pots hold the kudineer simmer",
        "Craft and Pottery Survey"
    ],
    [
        "technology-palm-karuppatti-cardamom-syrup-blending-and-panakam-cooling-infusion",
        "uses_tool",
        "artifact-heavy-granite-sukku-kuzhavi-crushers-and-bell-metal-kashayam-vessels",
        "material_culture",
        "Ancient to Modern Era",
        "Doubled muslin clarifies the karuppatti liquor which then matures in porous earthen panakam pitchers",
        "Craft and Pottery Survey"
    ],
    [
        "technology-sun-dried-sukku-limestone-peeling-crushing-and-decoction-brewing",
        "applies_concept",
        "concept-gingerol-to-shogaol-thermal-dehydration-and-digestive-thermodynamics",
        "material_culture",
        "Ancient to Modern Era",
        "Sub-boil simmering completes gingerol dehydration to 6-shogaol without driving off the volatile aroma",
        "Pharmacological Analysis"
    ],
    [
        "technology-palm-karuppatti-cardamom-syrup-blending-and-panakam-cooling-infusion",
        "applies_concept",
        "concept-gingerol-to-shogaol-thermal-dehydration-and-digestive-thermodynamics",
        "material_culture",
        "Ancient to Modern Era",
        "Cold karuppatti sweetness and clay-pot evaporative chill supply the cooling vector against ginger heat",
        "Pharmacological Analysis"
    ],
    [
        "concept-valliyur-nanguneri-dry-red-soil-plain-and-palmyra-jaggery-elixir-terroir",
        "supplies",
        "technology-palm-karuppatti-cardamom-syrup-blending-and-panakam-cooling-infusion",
        "material_culture",
        "Ancient to Modern Era",
        "Valliyur red sandy loam bunds carry the palmyra whose dark karuppatti the cold panakam requires",
        "Soil Survey"
    ],
    [
        "institution-valliyur-traditional-ayurvedic-herbal-merchants-and-panakam-cottages",
        "located_in",
        "place-valliyur-ancient-pandya-sukku-panakam-haven",
        "material_culture",
        "Modern Era",
        "Nattu marunthu herbal shops and thanneer pandal charities line the Valliyur bazaar and pass roads",
        "Bazaar Trade Returns"
    ],
    [
        "technology-sun-dried-sukku-limestone-peeling-crushing-and-decoction-brewing",
        "located_in",
        "place-valliyur-ancient-pandya-sukku-panakam-haven",
        "material_culture",
        "Sangam Era to Modern Era",
        "Courtyard urals and kashayam pots of the sukku kudineer craft fill the Valliyur and Nanguneri plains",
        "Field Survey"
    ],
    [
        "text-classical-tamil-tirumurugarruppadai-and-sangam-canons-on-panakam-ambrosia",
        "documents",
        "concept-sangam-panakam-hospitality-feasts-and-siddha-seasonal-dosha-alleviation",
        "material_culture",
        "Sangam Era",
        "Tirumurugarruppadai and the virunthombal canons license panakam as offering, medicine and hospitality",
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
