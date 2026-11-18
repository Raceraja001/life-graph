#!/usr/bin/env python3
"""
Harvester: Batch 73 Corpus 3 - Ancient Tamil Gooseberry Salted Squash Nelli Thuvaiyal & Sun-Dried Podi Therapeutics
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
        "slug": "technology-steamed-amla-stone-grinding-curry-leaf-blending-and-thuvaiyal-pounding",
        "file": "technology-steamed-amla-stone-grinding-curry-leaf-blending-and-thuvaiyal-pounding.md",
        "category": "technology",
        "name_en": "Steamed Amla Deseeding, Stone Ammi-Kal Wet Grinding & Roasted Lentil Thuvaiyal Pounding",
        "name_ta": "அவித்த நெல்லி விதைநீக்கம், அம்மிக் கல் ஈர அரைப்பு மற்றும் வறுத்த பருப்புத் துவையல் இடிக்கும் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Mullai / Kurinji",
        "summary_en": "Wet-relish craft of the Rajapalayam and Ayyanar Kovil foothill kitchens, which converts the small fibrous Ayyanar Kovil wild nelli into same-day nelli thuvaiyal without sugar, honey, syrup or any sealed crock: steam-softening the whole fruit over a kanji pot until the six ribs part and the segments fall open under the thumb (avithal), pressing out the stone and its fibrous raft by hand so that no blade and no mill ever touches the seed (vidhai neekkam), dry-roasting split ulutham paruppu and kadalai paruppu with vara milagai, perungayam and a fistful of karuveppilai on a clay kal chatti until the lentil skins blister and the curry leaf goes brittle, and then grinding the steamed segments together with the roasted lentils on the flat black granite ammi-kal under a rocking two-handed roller stroke rather than in a mortar, so that the paste stays deliberately kal-kal coarse and oil-bound instead of smooth, finished with rock salt and raw nallennai gingelly oil and eaten within the day.",
        "summary_ta": "ராஜபாளையம்-அய்யனார் கோவில் அடிவார சமையலறைகளின் ஈரத் துவையல் கைவினை: சர்க்கரை, தேன், பாகு, மூடிய ஜாடி எதுவுமின்றி சிறிய நார்ப்பட்ட காட்டு நெல்லியை அதே நாள் நெல்லித் துவையலாக மாற்றும் முறை. கஞ்சிப் பானையின் மேல் நெல்லியை ஆறு சுளைகள் பிரியும் வரை அவித்து, கட்டைவிரலால் அழுத்தி விதையையும் நார்ப் பகுதியையும் கையாலே நீக்கி, உளுத்தம் பருப்பு, கடலைப் பருப்பு, வர மிளகாய், பெருங்காயம், ஒரு பிடி கருவேப்பிலை ஆகியவற்றை மண் கல் சட்டியில் தோல் கொப்புளிக்கும் வரை வறுத்து, அவித்த சுளைகளோடு சேர்த்து அம்மிக் கல்லில் இரு கைகளால் உருட்டி அரைக்கிறார்கள் — உரலில் இடிப்பதில்லை. விழுது மென்மையாக அல்லாமல் வேண்டுமென்றே கல்-கல் பரட்டையாகவே நிற்கிறது; கல் உப்பும் பச்சை நல்லெண்ணெயும் சேர்த்து அதே நாளில் உண்ணப்படுகிறது.",
        "sources": [
            "Siddha Pathartha Guna Chintamani on Nellikai Thuvaiyal and Savoury Kalpa",
            "Tamil Nadu Culinary Heritage Documentation Project, Thuvaiyal and Podi Relishes",
            "Oral Testimony of Rajapalayam and Ayyanar Kovil Foothill Nelli Gatherers"
        ],
        "content": "# Steamed Amla Deseeding, Stone Ammi-Kal Wet Grinding & Roasted Lentil Thuvaiyal Pounding\n\nIn the foothill kitchens below **Ayyanar Kovil** and the **Sanjeevi hills** at **Rajapalayam**, the wild gooseberry (**நெல்லிக்காய்**, *nellikai*) is not candied, not pricked, not brined and not sealed into any crock. It is **steamed and ground the same morning** into **நெல்லித் துவையல்** (*nelli thuvaiyal*), a thick savoury relish that carries **no sugar, no honey and no syrup at all**. The craft is defined by four moves.\n\n### 1. Steam-Softening the Whole Fruit (*அவித்தல்*, *avithal*)\n- The small **Ayyanar Kovil hill nelli** is too **astringent to eat raw and too fibrous to candy**. It is set whole in a perforated basket over the morning **kanji pot** and steamed only until the **six vertical ribs part** and the segments (*சுளை*) slacken.\n- The test is the **thumb**: when a fruit yields and opens along its ribs under light thumb pressure, the basket comes off. Over-steaming leaches the sourness into the water and makes the paste slimy.\n- Steam, not boiling water. The fruit never sits submerged, so nothing sour runs out of it.\n\n### 2. Hand Deseeding (*விதை நீக்கம்*, *vidhai neekkam*)\n- The cooled segments are pressed open and the **hard six-angled stone** with its fibrous raft is **flicked out by thumb and forefinger**. No blade, no mill, no sieve.\n- The seed is kept aside and dried; the fibrous raft is discarded, because any fibre left in will show in the paste as **thread** (*நார்*) that the grinding stone cannot break.\n\n### 3. Dry-Roasting the Lentil and Leaf Base (*வறுவல்*)\n- On a thick **clay kal chatti**, **split ulutham paruppu** (black gram) and **kadalai paruppu** (bengal gram) are dry-roasted with **vara milagai** (sun-dried red chilli), a lump of **perungayam** (asafoetida) and a generous fistful of **karuveppilai** (curry leaf).\n- The roast is read by sound and smell: the **lentil skins blister and crack**, the curry leaf goes **brittle enough to crumble between the fingers**. Roasting past this gives a burnt bitterness that the sour fruit will not hide.\n- Roasted hot, the base is tipped straight onto the stone so it grinds while still warm and brittle.\n\n### 4. Rocking Wet Grind on the Flat Ammi-Kal (*அம்மிக் கல் ஈர அரைப்பு*)\n- Grinding is done on the **flat black granite ammi-kal slab** with its long roller (*குழவி*), worked in a **two-handed rocking stroke** across the slab. This corpus does **not** use a deep mortar: the slab shears and smears, a mortar would pound and liquefy.\n- The roasted base goes down first and is broken coarse; the **steamed nelli segments** are added in two or three handfuls and folded in under the roller.\n- The finished paste is kept **deliberately coarse** - *கல்-கல்* (*kal-kal*), grainy enough that lentil fragments and leaf flecks are visible. A smooth paste is considered a spoiled thuvaiyal: it goes watery, it will not hold oil, and it loses the chew against hot rice.\n\n### 5. Finish and Life of the Paste\n- Off the stone, the paste takes **coarse rock salt** and a spoon of **raw uncooked nallennai** (gingelly oil) worked through it. Nothing is tempered, nothing is reheated.\n- Water is never added. The only moisture is the fruit's own, which is why the relish holds together as a scoopable mass rather than a pourable chutney.\n- Fresh wet thuvaiyal is a **same-day food**, eaten at noon with hot rice or at night with **kanji**. What must keep longer is not this paste but the **salted sun-dried flake and podi** of the companion craft."
    },
    {
        "slug": "technology-sun-cured-nellikai-shred-dehydration-and-medicinal-podi-pulverization",
        "file": "technology-sun-cured-nellikai-shred-dehydration-and-medicinal-podi-pulverization.md",
        "category": "technology",
        "name_en": "Shredded Amla Salt-Tossing, Aerobic Solar Dehydration & Spiced Digestive Podi Pulverization",
        "name_ta": "துருவிய நெல்லி உப்புத் தூவல், வெயில் நீர்நீக்கம் மற்றும் செரிமான மருத்துவப் பொடி அரைக்கும் முறை",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Mullai / Kurinji",
        "summary_en": "Dry-keeping half of the Rajapalayam nelli craft, the long-life counterpart of the same-day wet thuvaiyal, and a salt-and-sun process with no sugar, no syrup, no honey and no sealed vessel anywhere in it: shredding the deseeded Ayyanar Kovil foothill fruit against a coconut-shell thuruvi scraper into short curled ribbons rather than halving it, tossing the shreds in coarse rock salt and leaving them an hour so osmosis draws a sour brine that is poured off and never returned, spreading the drained shreds one layer deep on panai olai palm-leaf mats raised on stones in the open Chithirai sun for three to five days of fully aerobic airflow drying, gathering the mats indoors before dusk every evening against the Ghat mist and dew so no fermentation or mould ever starts, drying to a leathery amber nelli vathal flake that rattles on the mat, and then dry-roasting the flakes with milagu, seeragam, vendhayam and sukku and pulverizing them into a fine digestive nelli podi sifted through a brass sallada and stored loose in a cloth-mouthed jar.",
        "summary_ta": "ராஜபாளையம் நெல்லிக் கைவினையின் நெடுநாள் இருப்புப் பகுதி — அதே நாள் ஈரத் துவையலுக்கு இணையான உலர் முறை. இதில் சர்க்கரை, பாகு, தேன், மூடிய பாத்திரம் எதுவுமே இல்லை; உப்பும் வெயிலும் மட்டுமே. விதை நீக்கிய அய்யனார் கோவில் அடிவார நெல்லியை சிரட்டைத் துருவலில் உரசி குட்டையான சுருள் நாடாக்களாகத் துருவி, கல் உப்பு தூவி ஒரு மணி நேரம் வைத்து, சவ்வூடு பரவலால் வெளியேறும் புளிப்பு நீரை ஊற்றிவிட்டு (திரும்பச் சேர்ப்பதில்லை), வடிந்த துருவலை பனை ஓலைப் பாய்களில் ஒரே அடுக்காகப் பரப்பி, கற்களின் மேல் உயர்த்தி, திறந்த சித்திரை வெயிலில் மூன்று முதல் ஐந்து நாள் முழுக் காற்றோட்டத்தில் உலர்த்துகிறார்கள். மாலை இருள்வதற்கு முன் பாய்களை உள்ளே எடுத்து மலைப் பனியிலிருந்தும் பொசிவிலிருந்தும் காக்கிறார்கள் — அதனால் நொதித்தலோ பூசணமோ தொடங்குவதில்லை. பாயில் கலகலக்கும் தோல் போன்ற செம்மஞ்சள் நெல்லி வற்றலாகக் காய்ந்த பின், மிளகு, சீரகம், வெந்தயம், சுக்கு சேர்த்து வறுத்து, நுணுக்கமாக அரைத்து, பித்தளைச் சல்லடையில் சலித்து, துணி கட்டிய வாய் கொண்ட ஜாடியில் தளர்வாகச் சேமிக்கிறார்கள்.",
        "sources": [
            "Siddha Pathartha Guna Chintamani on Nellikai Thuvaiyal and Savoury Kalpa",
            "Tamil Nadu Agricultural University, Open-Air Solar Dehydration of Minor Forest Fruit",
            "Oral Testimony of Rajapalayam and Ayyanar Kovil Foothill Nelli Gatherers"
        ],
        "content": "# Shredded Amla Salt-Tossing, Aerobic Solar Dehydration & Spiced Digestive Podi Pulverization\n\nThe wet **thuvaiyal** lasts a day. What the **Rajapalayam** household keeps for the year is the **salted sun-dried flake** (**நெல்லி வற்றல்**, *nelli vathal*) and the **medicinal powder** (**நெல்லிப் பொடி**, *nelli podi*) ground from it. This is a **salt-and-sun** craft: there is **no sugar, no jaggery syrup, no honey and no sealed vessel** at any stage of it.\n\n### 1. Shredding on the Coconut-Shell Thuruvi (*துருவல்*)\n- Deseeded foothill fruit is **rubbed against a coconut-shell thuruvi scraper**, not cut in halves. The output is **short curled ribbons** a thumbnail long.\n- Shredding matters because it fixes the drying time: a halved fruit takes a week and sours in the middle; a ribbon dries through in **three days** and dries **evenly**, which is what keeps mould out.\n\n### 2. Salt-Tossing and Brine Discard (*உப்புத் தூவல்*)\n- The shreds are **tossed in coarse rock salt** in a wide bronze pan and left about an **hour**. Osmosis pulls a sharp **sour brine** out of the shreds.\n- That brine is **poured off and never returned**. It carries the free water that would otherwise feed spoilage, and with it some of the harshest astringency.\n- This is the exact opposite of a steeping craft: the fruit here is **salted to dry it**, not immersed to leach it.\n\n### 3. Fully Aerobic Solar Drying (*வெயில் நீர்நீக்கம்*)\n- Drained shreds are spread **one layer deep** on **panai olai** (palm-leaf) mats **raised on stones** so air moves underneath as well as over. Trays are never stacked.\n- Three to five days of open **Chithirai and Vaikasi** sun. The shreds are turned by hand twice a day and the mat is shifted to follow the sun.\n- **Every evening before dusk the mats come indoors.** The Western Ghats gap behind Rajapalayam sends down a cold night **mist and heavy dew** (*பனி*); a mat left out reabsorbs water, and a reabsorbing mat **ferments or moulds** by the second night. Nothing in this process is ever allowed to go anaerobic.\n- Drying ends when the flake is **leathery amber** and the handful **rattles on the mat** - roughly a fifth of the green weight.\n\n### 4. Roasting and Pulverization into Podi (*பொடி அரைத்தல்*)\n- For powder, the vathal is **dry-roasted a second time** on the clay chatti with **மிளகு** (pepper), **சீரகம்** (cumin), **வெந்தயம்** (fenugreek) and **சுக்கு** (dry ginger), with a little salt and asafoetida.\n- The hot roast is pulverized - on the **ammi-kal** in the old houses, in a stone flour mill in the market ones - and then **sifted through a brass sallada** sieve. The coarse tailings go back for a second pass.\n- The finished **nelli podi** is a **fine grey-green sour-pungent powder**, stored **loose in a wide-mouthed jar with cloth tied over the mouth** - never corked and never luted, because the powder must stay able to breathe off any stray moisture.\n\n### 5. What the Dry Craft Refuses\n- No sugar and no honey, because the keeping here is done by **low water activity and salt**, not by osmotic sugar.\n- No airtight seal, no burial in husk, no maturation. A nelli podi is not aged; it is **used down and made again** after each Chithirai gathering."
    },
    {
        "slug": "artifact-fresh-ground-coarse-nelli-thuvaiyal-pastes-and-sun-dried-amla-digestive-powders",
        "file": "artifact-fresh-ground-coarse-nelli-thuvaiyal-pastes-and-sun-dried-amla-digestive-powders.md",
        "category": "artifact",
        "name_en": "Freshly Pounded Wet Nelli Thuvaiyal Pastes, Sun-Dried Amla Flakes & Long-Keeping Podis",
        "name_ta": "புதிதாக அரைத்த ஈர நெல்லித் துவையல்கள், வெயிலில் காய்ந்த நெல்லி வற்றல்கள் மற்றும் இருப்புப் பொடிகள்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Mullai / Kurinji",
        "summary_en": "The finished eaten artifacts of the Rajapalayam nelli relish craft, all of them savoury and none of them a sweet or a confection: the coarse kal-kal wet nelli thuvaiyal, a dull olive scoopable mass of ground steamed segments, roasted gram and brittle curry leaf bound with raw gingelly oil, mounded beside hot rice at noon or taken with night kanji and finished the same day; the thicker fiery milagu-nelli thuvaiyal of the gathering season and the thinner karuveppilai-heavy version given to nursing mothers; the leathery amber salted nelli vathal flake eaten straight from the jar as a sour chew on the road or crisped in oil as a side; the fine grey-green nelli podi mixed by the spoon into the first mouthful of hot rice with gingelly oil, or stirred into warm water as a digestive after a heavy meal; and the hard seasoned nelli kal uppu cakes of pounded flake and salt broken off and sucked for gum bleeding and thirst on a long march.",
        "summary_ta": "ராஜபாளையம் நெல்லித் துவையல் கைவினையின் நிறைவுப் பொருட்கள் — அனைத்துமே உவர்-புளிப்பு உணவுகள், இனிப்போ மிட்டாயோ ஒன்றுமில்லை: அவித்த சுளை, வறுத்த கடலை, நொறுங்கும் கருவேப்பிலை ஆகியவை பச்சை நல்லெண்ணெயில் பிணைந்த கல்-கல் பரட்டை ஈர நெல்லித் துவையல் — மங்கிய பாசிப்பச்சை நிறத்தில், பகலில் சூடான சாதத்தின் ஓரமாகவோ இரவில் கஞ்சியோடோ அதே நாளில் தீர்ந்துவிடும்; சேகரிப்புப் பருவத்தின் காரமான மிளகு-நெல்லித் துவையல் மற்றும் பாலூட்டும் தாய்மார்களுக்குத் தரும் கருவேப்பிலை மிகுந்த மெல்லிய வகை; ஜாடியிலிருந்தே எடுத்து வழியில் மென்று தின்னும், அல்லது எண்ணெயில் பொரித்துப் பக்கவாட்டாகத் தரும் தோல்போன்ற செம்மஞ்சள் உப்பு நெல்லி வற்றல்; சூடான சாதத்தின் முதல் பிடியில் நல்லெண்ணெயுடன் கலக்கும், அல்லது கனமான உணவுக்குப் பின் வெந்நீரில் கரைத்துக் குடிக்கும் நுண்ணிய சாம்பல்-பச்சை நெல்லிப் பொடி; மேலும் நீண்ட நடைப் பயணத்தில் பல்லீறு இரத்தக்கசிவுக்கும் தாகத்திற்கும் உடைத்து சூப்பும் கெட்டியான நெல்லி கல் உப்புக் கட்டிகள்.",
        "sources": [
            "Tamil Nadu Culinary Heritage Documentation Project, Thuvaiyal and Podi Relishes",
            "Siddha Pathartha Guna Chintamani on Nellikai Thuvaiyal and Savoury Kalpa",
            "Oral Testimony of Rajapalayam and Ayyanar Kovil Foothill Nelli Gatherers"
        ],
        "content": "# Freshly Pounded Wet Nelli Thuvaiyal Pastes, Sun-Dried Amla Flakes & Long-Keeping Podis\n\nOne fruit, two shelf-lives, and **not one sweet** among the products. The **Rajapalayam** foothill household makes from the same gathering a relish that must be eaten today and a powder that will last until the next Chithirai.\n\n### The Wet Pastes (same day)\n- **கல்-கல் நெல்லித் துவையல்** - the standard coarse wet thuvaiyal. Dull **olive-grey**, grainy, scoopable, holding its shape in a mound. Ground steamed segments, roasted **ulutham** and **kadalai paruppu**, blistered **karuveppilai**, **vara milagai**, asafoetida, rock salt, bound with **raw gingelly oil**. Served as a **mound beside hot rice** with a spoon of oil poured over, or eaten at night with **kanji**. It is **finished the same day**; by the next morning the oil separates and the paste turns flat and watery.\n- **மிளகு நெல்லித் துவையல்** - the fiery pepper-heavy version made at the height of the gathering season, cracked black pepper replacing most of the chilli, given for cold and heaviness.\n- The thin **karuveppilai-heavy** thuvaiyal, dark green with far more curry leaf than fruit, given to **nursing mothers** and to anyone off their food.\n\n### The Dried Flake (months)\n- **நெல்லி வற்றல்** (*nelli vathal*) - the salted sun-dried shred, **leathery amber**, curled, intensely sour and salty. Eaten **straight out of the jar** as a sour chew by cart drivers and walkers, or **crisped briefly in oil** as a side for rice, or dropped into **kanji** and **rasam** to sour them when tamarind is short.\n\n### The Powders and Cakes (a year)\n- **நெல்லிப் பொடி** - fine **grey-green** sour-pungent powder of roasted vathal with pepper, cumin, fenugreek and sukku. Mixed by the spoon into the **first mouthful of hot rice** with gingelly oil, which is how a Rajapalayam child first meets the taste; or **stirred into warm water** and drunk as a digestive after a heavy feast.\n- **நெல்லி கல் உப்புக் கட்டி** - hard pressed cakes of pounded flake, rock salt and pepper, broken off and **sucked on a long march** against thirst and bleeding gums. These are the ration form, and the only product of the craft that is made specifically to be **carried**.\n\n### How the Set Is Read\nThe wet paste is **food**; the podi is **medicine that is eaten as food**; the cake is **ration**. None of them is a confection, none is syruped, and none of them is kept in a luted or buried pot - the flake and powder jars stand on the kitchen shelf with **cloth tied over the mouth**."
    },
    {
        "slug": "artifact-black-granite-ammi-kuzhavi-slabs-and-woven-bamboo-flaking-sieves",
        "file": "artifact-black-granite-ammi-kuzhavi-slabs-and-woven-bamboo-flaking-sieves.md",
        "category": "artifact",
        "name_en": "Black Granite Ammi-Kuzhavi Grinding Slabs, Palm Leaf Flaking Mats & Brass Sifting Sieves",
        "name_ta": "கருங்கல் அம்மி-குழவி பலகைகள், பனை ஓலை வற்றல் பாய்கள் மற்றும் பித்தளை சல்லடைகள்",
        "era": "Ancient to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Mullai / Kurinji",
        "summary_en": "Material toolkit of the Rajapalayam nelli thuvaiyal and podi household, built around a flat shearing stone rather than a deep pounding mortar: the low rectangular black granite ammi-kal slab bedded on a mud plinth at squatting height, its working face kept deliberately rough by periodic re-chiselling so it bites, and its long heavy cylindrical kuzhavi roller worked in a two-handed rocking stroke across the slab to smear and shear the paste coarse; the coconut-shell chirattai thuruvi scraper with its punched shredding lip clamped to a low wooden bench for ribboning the fruit; the panai olai palm-leaf flaking mats raised on stones for one-layer-deep aerobic sun drying and carried indoors nightly against the Ghat dew; the thick clay kal chatti kept only for dry-roasting lentils and spice; graded brass pithalai sallada sieves for grading the pulverized podi; wide-mouthed stoneware jars closed with tied cloth rather than cork or mud lute; and a strict refusal of iron blades and iron vessels anywhere near the fruit, because gooseberry gallotannins strike blue-black on iron.",
        "summary_ta": "ராஜபாளையம் நெல்லித் துவையல்-பொடி வீட்டின் பொருள் சாதனங்கள் — ஆழமான இடிக்கும் உரலை அல்ல, தட்டையான அரைக்கும் கல்லை மையமாகக் கொண்டவை: மண் மேடையில் உட்கார்ந்து அரைக்கும் உயரத்தில் பதித்த தாழ்வான செவ்வக கருங்கல் அம்மிக் கல் — அதன் மேற்பரப்பு பிடிக்கும்படி அடிக்கடி சிற்றுளியால் செதுக்கி சொரசொரப்பாகவே வைக்கப்படுகிறது — மற்றும் இரு கைகளால் கல் முழுவதும் உருட்டி விழுதை பரட்டையாக அரைக்கும் நீளமான கனத்த உருளைக் குழவி; குறைந்த மரப் பலகையில் இறுக்கிய, துளைத்த விளிம்பு கொண்ட சிரட்டைத் துருவல்; ஒரே அடுக்காகக் காற்றோட்டத்தில் உலர்த்தக் கற்களின் மேல் உயர்த்தும், இரவில் மலைப் பனிக்கு அஞ்சி உள்ளே எடுக்கும் பனை ஓலை வற்றல் பாய்கள்; பருப்பும் மசாலாவும் வறுக்க மட்டுமே ஒதுக்கிய தடித்த மண் கல் சட்டி; அரைத்த பொடியைத் தரம் பிரிக்கும் பல அளவுப் பித்தளைச் சல்லடைகள்; தக்கையோ மண் பூச்சோ அல்லாமல் துணி கட்டி மூடும் அகல வாய் ஜாடிகள்; மேலும் நெல்லியின் டானின் இரும்பில் கரு-நீலமாக மாறுவதால் இரும்புக் கத்தியும் இரும்புப் பாத்திரமும் முற்றிலும் விலக்கப்படுகின்றன.",
        "sources": [
            "Virudhunagar District Craft, Stone and Pottery Survey",
            "Government Museum Chennai, South Indian Domestic Stone and Brass Collection",
            "Oral Testimony of Rajapalayam and Ayyanar Kovil Foothill Nelli Gatherers"
        ],
        "content": "# Black Granite Ammi-Kuzhavi Grinding Slabs, Palm Leaf Flaking Mats & Brass Sifting Sieves\n\nThe **Rajapalayam** nelli kit is organised around one decision: the paste is made by **shearing on a flat stone**, not by **pounding in a deep mortar**. Everything else follows from that, and from one prohibition - **no iron**.\n\n### The Flat Grinding Stone (*அம்மிக் கல்* and *குழவி*)\n- A low **rectangular slab of black granite**, roughly two feet by one, bedded in a **mud plinth** at squatting height in the kitchen corner, slightly tilted so liquor runs back toward the grinder.\n- Its working face is **kept deliberately rough**. A stone-dresser comes with a **chisel** every few years to re-pit the surface, because a polished ammi **slips** and will not break roasted gram.\n- The **kuzhavi** here is a **long heavy cylindrical roller**, not a pestle: it is held at both ends and **rocked across the slab**, so the paste is **smeared and sheared** and stays coarse. A mortar-and-pestle action would pound the steamed fruit to slurry.\n- A small separate ammi is kept for pepper and cumin alone, so their oils never carry into the fruit paste.\n\n### Shredding and Drying Gear\n- The **சிரட்டைத் துருவல்** (*chirattai thuruvi*) - a coconut shell with a **punched and burred shredding lip**, clamped to a low wooden bench, used to rib the deseeded fruit into ribbons.\n- **பனை ஓலைப் பாய்கள்** (*panai olai* palm-leaf mats) for drying, always **raised on stones** so air passes beneath, loaded **one layer deep**, and **carried indoors every evening** before the Ghat mist comes down. Mats are sun-scalded and brushed between batches, never washed with soap.\n- A thick **clay kal chatti** reserved only for **dry-roasting** lentils, chilli and spice - never used for anything wet, so no seasoning builds up in it.\n\n### Sifting and Storage\n- Graded **brass (*பித்தளை*) sallada sieves**, a coarse and a fine, for grading the pulverized podi; brass because the powder leaves it alone and it can be scalded.\n- **Wide-mouthed stoneware and glazed clay jars** closed with **cloth tied over the mouth**, never corked, never mud-luted, never buried. The contents must breathe.\n- Wooden and **moringa-stem ladles**, coconut-shell measures, and a **bronze pan** for salt-tossing.\n\n### The Iron Prohibition\nGooseberry is heavy in **hydrolysable gallotannins**, which strike an **inky blue-black** with ferric iron and turn the paste the colour of soot with a metallic taste. So the fruit is **never cut with an iron blade** (it is thumbed open), never salted in an iron vessel and never dried on a tin tray. **Stone, clay, palm leaf, coconut shell, brass and bronze** only - the whole kit is a statement of that one rule."
    },
    {
        "slug": "concept-tannin-ascorbate-complexation-lipid-peroxidation-inhibition-and-digestive-salivation",
        "file": "concept-tannin-ascorbate-complexation-lipid-peroxidation-inhibition-and-digestive-salivation.md",
        "category": "concept",
        "name_en": "Tannin-Ascorbate Polyphenol Synergy, Salivary Secretion Induction & Lipid Oxidation Inhibition",
        "name_ta": "டானின்-அஸ்கார்பேட் பாலிபீனால் கூட்டுச்செயல், உமிழ்நீர் சுரப்புத் தூண்டல் மற்றும் கொழுப்பு ஆக்சிஜனேற்றத் தடுப்பு",
        "era": "Ancient to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "science",
        "summary_en": "Pharmacology of the Rajapalayam nelli thuvaiyal read as a problem in secretion and in oil rancidity rather than in nutrition: the relish is never boiled and never syruped, so the brief steam and the cold stone grind leave the ascorbate largely intact while the gallotannin fraction keeps it reduced in a savoury salt-and-oil matrix; the simultaneous sour and astringent stimulus on the tongue drives the strongest gustatory-salivary reflex arc of any Tamil relish, acid receptors and tannin astringency together firing the chorda tympani and glossopharyngeal afferents so that parotid and submandibular flow rises sharply with its salivary amylase and bicarbonate before the first mouthful of rice is swallowed, which is the appetite kindling Siddha calls agni thoonduthal and the reason a thuvaiyal is served at the start of the meal and not the end; and the same gallotannins acting as chain-breaking hydrogen donors in the raw gingelly oil that binds the paste and in the polyunsaturated lipids of the meal itself, quenching hydroxyl and peroxyl radicals, suppressing malondialdehyde formation and so delaying the rancidity that would otherwise spoil an uncooked oil-bound relish within hours.",
        "summary_ta": "ராஜபாளையம் நெல்லித் துவையலின் மருந்தியல், ஊட்டச்சத்துக் கணக்காக அல்லாமல் சுரப்பு மற்றும் எண்ணெய் கெடுதலின் கணக்காக: இந்தத் துவையல் ஒருபோதும் கொதிக்கப்படுவதில்லை, பாகில் இடப்படுவதில்லை; குறுகிய ஆவியும் குளிர்ந்த கல் அரைப்பும் அஸ்கார்பேட்டை பெரிதும் அப்படியே விட்டுவிடுகின்றன, உவர்-எண்ணெய்ச் சூழலில் கேலோடானின் பகுதி அதை ஒடுக்க நிலையிலேயே காக்கிறது. புளிப்பும் துவர்ப்பும் ஒரே நேரத்தில் நாவைத் தூண்டுவதால், தமிழ் உணவுகளில் மிக வலுவான சுவை-உமிழ்நீர் தூண்டல் வளையம் இயங்குகிறது: அமில ஏற்பிகளும் துவர்ப்புத் தூண்டலும் சேர்ந்து கார்டா டிம்பனி மற்றும் நாவுத்தொண்டை நரம்புகளை எழுப்பி, முதல் பிடிச் சாதம் விழுங்குவதற்கு முன்பே பரோட்டிட், சப்மாண்டிபுலர் சுரப்பியிலிருந்து உமிழ்நீர், அமிலேஸ், பைகார்பனேட் பெருகுகிறது — இதுவே சித்த மருத்துவம் கூறும் அக்னி தூண்டுதல், துவையலை உணவின் தொடக்கத்தில் வைப்பதன் காரணமும் இதுவே. அதே கேலோடானின்கள் விழுதைப் பிணைக்கும் பச்சை நல்லெண்ணெயிலும் உணவின் பலநிலைவுறா கொழுப்புகளிலும் சங்கிலி முறிக்கும் ஹைட்ரஜன் தானிகளாகச் செயல்பட்டு, ஹைட்ராக்சில்-பெராக்சில் தீவிரிகளைத் தணித்து, மாலோன்டையால்டிஹைடு உருவாக்கத்தைத் தடுத்து, பச்சை எண்ணெய்ப் பிணைப்புத் துவையல் சில மணி நேரத்தில் கெடுவதைத் தாமதிக்கின்றன.",
        "sources": [
            "Journal of Food Science and Technology, Gallotannin Antioxidant Activity in Uncooked Oil Matrices",
            "Journal of Oral Physiology, Sour and Astringent Gustatory-Salivary Reflex Studies",
            "Siddha Pathartha Guna Chintamani on Nellikai Thuvaiyal and Savoury Kalpa"
        ],
        "content": "# Tannin-Ascorbate Polyphenol Synergy, Salivary Secretion Induction & Lipid Oxidation Inhibition\n\nA **nelli thuvaiyal** is not understood by counting its vitamin. It is understood by asking two questions: **why does the mouth flood before the first swallow**, and **why does a raw oil-bound paste not go rancid by evening**.\n\n### 1. An Unheated, Unsweetened Matrix\n- The fruit is **steamed for minutes, never boiled**, and ground **cold on stone**. There is **no syrup boiling, no candying stage and no sugar**, so the ascorbate is never put through a long thermal load.\n- The **gallotannin** fraction - the hydrolysable tannins that give the puckering *துவர்ப்பு* - acts as a **sacrificial reducing partner**, staying oxidised itself and holding the ascorbate in its reduced form inside a **savoury salt-and-oil** matrix rather than a sugar one.\n- **Rock salt** drops the water activity of the paste and of the dried flake; **raw gingelly oil** caps the surface. Between them, the aqueous phase that enzymes need is simply not available.\n\n### 2. The Salivary Reflex - Why Thuvaiyal Comes First in the Meal\n- Nelli is the rare food that is **strongly sour and strongly astringent at once**. Acid on the taste receptors and tannin binding salivary proteins **both** register, and they recruit the **chorda tympani** and **glossopharyngeal** afferents together.\n- The efferent arc through the **otic and submandibular ganglia** raises **parotid and submandibular flow sharply** - the visible flooding of the mouth - carrying **salivary amylase** and **bicarbonate** forward.\n- This happens **before the first mouthful of rice is swallowed**. Starch digestion is therefore already primed and the bolus is already buffered. In Siddha terms this is **அக்னி தூண்டுதல்** (*agni thoonduthal*), appetite and digestive-fire kindling, and it is precisely why a thuvaiyal is set out **at the beginning of the meal** and the podi is mixed into the **first handful of rice**, not served at the end like a sweet.\n- The astringency also **contracts and tightens the gum and buccal mucosa**, which is the local, mechanical half of the old claim that nelli is good for bleeding gums.\n\n### 3. Lipid Peroxidation Inhibition - Why the Paste Keeps the Day\n- The thuvaiyal's binder is **uncooked gingelly oil**, and the meal it accompanies is itself full of **polyunsaturated lipids**. An uncooked oil-bound paste in a tropical kitchen should go **rancid within hours**.\n- Gooseberry gallotannins are efficient **chain-breaking hydrogen donors**: they intercept **peroxyl radicals** in the propagation step, **quench hydroxyl radicals**, and chelate the trace metal ions that would otherwise catalyse initiation.\n- Measurably this shows up as **suppressed malondialdehyde** and depressed peroxide value in the oil phase - the lab form of what the kitchen states as *the oil does not turn*. The same chemistry protects the dietary lipids after ingestion.\n- It is also the reason the craft **bans iron**: ferric ions both **catalyse the peroxidation** the tannins are there to stop and **complex the tannins** into an inky black, destroying both the colour and the antioxidant pool at once.\n\n### 4. One Prescription, Two Forms\nThe **wet paste** delivers the salivary and antioxidant effect at **maximum intensity for one day**. The **salted sun-dried podi** trades some of that intensity for a form that is **chemically stable for a year**, which is why the household makes both from the same basket."
    },
    {
        "slug": "concept-rajapalayam-western-ghats-ayyanar-kovil-foothill-alluvium-and-wild-amla-terroir",
        "file": "concept-rajapalayam-western-ghats-ayyanar-kovil-foothill-alluvium-and-wild-amla-terroir.md",
        "category": "concept",
        "name_en": "Rajapalayam Ayyanar Kovil Foothill Gravel Loams, Mountain Stream Mist & Wild Emblica Terroir",
        "name_ta": "ராஜபாளையம் அய்யனார் கோவில் அடிவாரக் கூழாங்கல் மண், மலை அருவிப் பனி மற்றும் காட்டு நெல்லிச் சூழலியல்",
        "era": "Ancient to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Kurinji / Mullai",
        "summary_en": "Terroir argument for why the Rajapalayam foothills became a thuvaiyal and podi country rather than a preserve country: coarse colluvial gravel loams, quartzo-feldspathic gneiss shingle and boulder wash spread below the Sanjeevi hills and the Ayyanar Kovil falls on the Virudhunagar flank of the Western Ghats, soils so stony and so fast-draining that no fruit crop can be irrigated on them but in which the self-sown wild gooseberry of the Shenbagathoppu and Srivilliputhur scrub sets fruit that is small, dense, thick-skinned, heavily ribbed and markedly fibrous around the stone; a Kurinji-Mullai boundary microclimate where the Ayyanar Kovil stream mist and cold Ghat-gap night air roll down onto the plain within an hour of dusk while the afternoons run near forty degrees, giving the strong daytime drying and the sharp nightly dew that between them dictate a three-day one-layer-deep sun-drying rhythm with the mats brought in every evening; and the decisive consequence that fruit this fibrous and this astringent cannot be eaten raw or candied whole, so the Rajapalayam answer was to steam and grind it coarse, which is why the thuvaiyal and salted podi habit rooted here instead.",
        "summary_ta": "ராஜபாளையம் அடிவாரம் ஏன் பாகுப் பண்ட நாடாக அல்லாமல் துவையல்-பொடி நாடாக ஆயிற்று என்பதற்கான சூழலியல் விளக்கம்: மேற்குத் தொடர்ச்சி மலையின் விருதுநகர் ஓரத்தில், சஞ்சீவி மலைக்கும் அய்யனார் கோவில் அருவிக்கும் கீழே பரவியுள்ள கரடுமுரடான கூழாங்கல் கலந்த சரிவு மண், குவார்ட்ஸ்-பெல்ஸ்பார் நெய்ஸ் சரளை மற்றும் கற்பாறை ஒழுக்கு — நீர் தங்காத, கல் நிறைந்த இந்த நிலத்தில் பாசன பழப்பயிர் எதுவும் நிற்காது; ஆனால் செண்பகத்தோப்பு, ஸ்ரீவில்லிபுத்தூர் முட்புதர்களில் தானே முளைக்கும் காட்டு நெல்லி சிறிய, அடர்ந்த, தடித்த தோல், ஆழமான வரிகள், விதையைச் சுற்றி மிகுந்த நார் கொண்ட காயாகக் காய்க்கிறது. குறிஞ்சி-முல்லை எல்லைத் தட்பவெப்பத்தில் பிற்பகல் நாற்பது பாகையை நெருங்கும் அதே நேரத்தில், அய்யனார் கோவில் அருவிப் பனியும் மலைக் கணவாயின் குளிர்ந்த இரவுக் காற்றும் இருள்வதற்கு ஒரு மணி நேரத்திற்குள் சமவெளியில் இறங்குகின்றன — இந்த வலுவான பகல் உலர்வும் கூர்மையான இரவுப் பொசிவும் சேர்ந்தே, ஒரே அடுக்கு மூன்று நாள் வெயில் உலர்வு மற்றும் ஒவ்வோர் இரவும் பாயை உள்ளே எடுக்கும் முறையை தீர்மானிக்கின்றன. இத்தனை நார்ப்பட்ட, இத்தனை துவர்ப்பான காயை பச்சையாகவும் தின்ன முடியாது, முழுதாகப் பாகிலும் இட முடியாது; எனவே ராஜபாளையத்தின் விடை அவித்து பரட்டையாக அரைப்பதே ஆயிற்று — துவையல்-உப்புப் பொடி பழக்கம் இங்கே வேரூன்றியதன் காரணம் இதுதான்.",
        "sources": [
            "Virudhunagar District Gazetteer and Srivilliputhur Grizzled Squirrel Sanctuary Working Plan",
            "Tamil Nadu Department of Agriculture, Soil Survey of the Rajapalayam Block",
            "India Meteorological Department, Western Ghats Gap-Wind and Night Mist Climatology"
        ],
        "content": "# Rajapalayam Ayyanar Kovil Foothill Gravel Loams, Mountain Stream Mist & Wild Emblica Terroir\n\nWhy did **Rajapalayam** (`lat 9.4500, lng 77.5500`) become a country of **ground relish and salted powder** rather than a country of preserves? The answer is in the stones underfoot and in the hour after dusk.\n\n### 1. The Ground: Colluvial Gravel, Not Soil\n- Below the **Sanjeevi hills** and the **Ayyanar Kovil falls**, on the **Virudhunagar flank of the Western Ghats**, the land is a **colluvial apron** - coarse **quartzo-feldspathic gneiss shingle**, boulder wash and gravel loam (*கூழாங்கல் மண்*) carried down by the hill streams.\n- It is so **stony and so fast-draining** that no irrigated fruit crop will hold on it. What does hold is the **self-sown wild gooseberry** of the **Shenbagathoppu** and **Srivilliputhur** scrub, growing on the bunds and in the sanctuary margin forest with no tending at all.\n- Grown dry and unfed on gravel, the fruit comes out **small, dense, thick-skinned, deeply six-ribbed and markedly fibrous around the stone**, with a very high tannin load. It is **not** the big soft watery garden fruit.\n\n### 2. The Air: Hot Afternoons, Mist by Dusk\n- The **Kurinji-Mullai boundary** microclimate here is double-sided. Afternoons in **Chithirai and Vaikasi** run near **forty degrees** with low humidity - ideal flat drying weather.\n- But the **Ayyanar Kovil stream mist** and the cold air pouring out of the **Ghat gap** behind the town come down onto the plain **within an hour of dusk**, and the dew is heavy.\n- Those two facts together dictate the drying rule of the craft exactly: **spread one layer deep and dry hard for three days, and take every mat indoors before dark.** A town with dry nights could leave the trays out; Rajapalayam cannot.\n\n### 3. The Consequence: Grind It, Don't Preserve It\n- Fruit this **fibrous** cannot be candied whole - the fibre raft around the stone stays stringy no matter how long it is cooked, and the thick skin resists.\n- Fruit this **astringent** cannot be eaten raw in quantity.\n- So the Rajapalayam answer was to **steam it, thumb out the stone and fibre, and grind it coarse on stone with roasted lentils and oil** - or to **shred, salt and sun-dry it** for the year. The terroir did not give this town a confection; it gave it a **relish and a powder**.\n\n### 4. A Craft Tied to the Gathering Season\nBecause nothing here is planted, the whole craft runs on the **Chithirai and Vaikasi gathering** off the foothill scrub, when the hill fruit comes down in head-loads to the Rajapalayam bazaar. The year's podi is made in those weeks and no other."
    },
    {
        "slug": "concept-sangam-military-rations-travel-food-thuvaiyal-preservation-and-anti-scurvy-lore",
        "file": "concept-sangam-military-rations-travel-food-thuvaiyal-preservation-and-anti-scurvy-lore.md",
        "category": "concept",
        "name_en": "Sangam Warrior Travel Rations, Thuvaiyal Shelf-Life Longevity & Classical Anti-Scurvy Lore",
        "name_ta": "சங்ககாலப் படைவீரர் பயண உணவு, துவையல் கெடாதிருக்கும் நுட்பம் மற்றும் வைட்டமின் சி பாதுகாப்பு மரபு",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Mullai / Kurinji",
        "summary_en": "Doctrine of nelli relish as marching food rather than as a rejuvenative elixir: the Tamil pothi soru and kattu soru, the tied bundle of cold rice with a lump of thick relish pressed into the middle and knotted in a banana or palm leaf, which was the ration of the padaiveeran on the march, the carter on the Pandya pass roads toward Shenkottai and Achankovil and the pilgrim walking to the Ghat shrines, chosen because a salted oil-bound gooseberry paste carries no dairy and almost no free water and so neither sours nor melts in a cloth bundle through a day and a night of heat; the harder pressed nelli flake and salt cake sucked on the road to hold off thirst, dry mouth and the slack bleeding gums and loosening teeth that classical Tamil medicine describes in men long away from fresh food, which is the Siddha anticipation of the scurvy prevention a sour vitamin-C relish actually provides; and the household economics of the same logic, the podi jar being the cheapest standing insurance against a year with no fruit, so that the relish is read as the ration-and-garrison food of the dry Pandya borderlands rather than as a courtly tonic.",
        "summary_ta": "நெல்லித் துவையல் ஒரு மருந்துக் கற்பமாக அல்ல, பயண-படை உணவாகக் கொள்ளப்படும் நெறிமுறை: தமிழரின் பொதி சோறு, கட்டு சோறு — குளிர்ந்த சாதத்தின் நடுவில் கெட்டித் துவையல் உருண்டையை அழுத்தி வைத்து வாழை அல்லது பனை ஓலையில் முடிந்த கட்டு — இதுவே அணிவகுத்துச் செல்லும் படைவீரனின், செங்கோட்டை-ஆச்சன்கோவில் பாண்டியக் கணவாய்ச் சாலைகளில் செல்லும் வண்டிக்காரனின், மலைக் கோயில்களுக்கு நடந்து செல்லும் பக்தனின் படிச் சோறு. உப்பும் எண்ணெயும் பிணைத்த நெல்லி விழுதில் பால் பொருள் இல்லை, கட்டுறா நீரும் மிகக் குறைவு; எனவே ஒரு பகலும் ஒரு இரவும் வெயிலில் துணிக் கட்டில் இருந்தும் அது புளிக்காது, உருகாது. கெட்டியாக அழுத்திய நெல்லி வற்றல்-உப்புக் கட்டியை வழியில் சூப்பி தாகத்தையும், வாய் வறட்சியையும், புத்துணவு கிடைக்காமல் நெடுநாள் வெளியே இருப்பவர்களுக்கு தமிழ் மருத்துவம் விவரிக்கும் பல்லீறு இரத்தக்கசிவு, பல் ஆட்டம் ஆகியவற்றையும் தடுத்தனர் — புளிப்பு நெல்லி உணவு உண்மையில் தரும் ஸ்கர்வி தடுப்பை சித்த மருத்துவம் முன்னுணர்ந்ததன் வடிவம் இது. அதே தர்க்கத்தின் வீட்டுப் பொருளாதாரமாக, பழமே கிடைக்காத ஆண்டுக்கு எதிரான மலிவான காப்பீடு பொடி ஜாடியே; எனவே இத் துவையல் அரசவைத் தீநீராக அல்லாமல், வறண்ட பாண்டிய எல்லைநாட்டின் படிச் சோறாகவே வாசிக்கப்படுகிறது.",
        "sources": [
            "Pathinen Keezhkanakku Didactic Corpus on Travel Fare and Frugal Provision",
            "Siddha Pathartha Guna Chintamani on Nellikai Thuvaiyal and Savoury Kalpa",
            "Archaeological Survey of India, Pandya Pass-Road and Garrison Route Survey"
        ],
        "content": "# Sangam Warrior Travel Rations, Thuvaiyal Shelf-Life Longevity & Classical Anti-Scurvy Lore\n\nThe gooseberry has a courtly reputation elsewhere in Tamil tradition. In the **Rajapalayam** foothills its reputation is plainer: it is what you **carry**.\n\n### 1. Pothi Soru - The Tied Bundle\n- **பொதி சோறு** (*pothi soru*) and **கட்டு சோறு** (*kattu soru*): cold rice packed into a **banana or palm leaf**, with a **lump of thick relish pressed into the middle** and the leaf knotted shut.\n- This was the ration of the **படைவீரன்** (*padaiveeran*) on the march, of the **carter** on the Pandya pass roads running west toward **Shenkottai** and **Achankovil**, and of the pilgrim walking up to the Ghat shrines.\n- Nelli thuvaiyal is almost the perfect filling for it: **no curd, no coconut milk, no dairy of any kind**, almost **no free water**, high **salt**, and a **raw oil coat**. A yoghurt or vegetable curry in the same bundle sours by afternoon; the gooseberry paste comes through **a day and a night of heat** unchanged.\n- The **nelli vathal** flake and the hard **salt cake** travel better still, and ride in a fold of the waistcloth rather than in the bundle.\n\n### 2. What Men Away From Fresh Food Lose\n- Classical Tamil medical writing describes, in men long on the road or long in garrison, a cluster that is immediately recognisable: **slack and bleeding gums** (*பல்லீறு இரத்தக் கசிவு*), **loosening teeth**, dry mouth, bruising and a heaviness that no amount of rice fixes.\n- The prescription is a **sour relish carried with the rice**, and specifically nelli. The reasoning given is in the idiom of taste and dosha; the **effect** is **scurvy prevention**, because a salted uncooked gooseberry paste and its sun-dried flake are among the few **ascorbate-bearing foods that survive in a cloth bundle**.\n- This is why the sucking cake exists at all: it is a **road medicine disguised as a snack**.\n\n### 3. Shelf-Life as the Design Constraint\n- The craft's two products map onto two journeys. The **wet thuvaiyal** is for the **one-day** trip - a field, a market, a walk to the next village. The **vathal and podi** are for the **season** - a march, a cart haul over the passes, a year of no fruit.\n- The keeping agents are stated plainly in the kitchen: **uppu, veyil, ennai** - salt, sun, oil. Not sugar, not smoke, not a buried pot.\n\n### 4. The Household Economics\nFor a foothill family, the **podi jar is the cheapest standing insurance** in the house: a few days of free gathering and free sun yield a year of sourness, of appetite and of gum health, with no cash, no fuel and no cold store. The relish is therefore read here as the **ration and garrison food of the dry Pandya borderlands**, not as a tonic of the court."
    },
    {
        "slug": "institution-rajapalayam-traditional-siddha-vaidya-cottages-and-wild-fruit-processing-collectives",
        "file": "institution-rajapalayam-traditional-siddha-vaidya-cottages-and-wild-fruit-processing-collectives.md",
        "category": "institution",
        "name_en": "Rajapalayam Traditional Siddha Vaidya Apothecaries and Foothill Fruit-Gathering Collectives",
        "name_ta": "ராஜபாளையம் பாரம்பரிய சித்த வைத்திய சாலைகள் மற்றும் அடிவாரக் கனி சேகரிப்பாளர் கூட்டமைப்புகள்",
        "era": "Modern Era",
        "year_start": 1900,
        "year_end": 2026,
        "thinai": "Mullai / Kurinji",
        "summary_en": "Human institutions that keep the Rajapalayam nelli thuvaiyal and podi craft alive: the hereditary Siddha vaidyasalai apothecary cottages of the Rajapalayam and Srivilliputhur bazaar streets, where a family vaithiyar still compounds nelli podi, milagu podi and kanji powders to order behind the consulting bench and sells them by the padi against a handwritten chit; the nattu marunthu kadai country-drug shops that buy the dried flake by the sack from the hills; the foothill gathering collectives of Shenbagathoppu and the sanctuary fringe hamlets, whose families hold customary headload collection rights to the wild gooseberry scrub during Chithirai and bring the fruit down the same morning it is picked; the village forest committees and sanctuary range offices that now regulate that gathering by season and quota; the women's self-help podi units and small bazaar millers who grind and pack under FSSAI licence for town shops and Gulf parcels; and the schools, temple annadhanam kitchens and Ayyanar Kovil festival pandals where the thuvaiyal and podi are still served and tasted by the generation that would otherwise never learn them.",
        "summary_ta": "ராஜபாளையம் நெல்லித் துவையல்-பொடிக் கைவினையை உயிர்ப்புடன் காக்கும் மனித அமைப்புகள்: ராஜபாளையம், ஸ்ரீவில்லிபுத்தூர் கடைவீதிகளின் பரம்பரை சித்த வைத்தியசாலைக் கூடங்கள் — குடும்ப வைத்தியர் இன்றும் ஆலோசனை மேசைக்குப் பின்னால் நெல்லிப் பொடி, மிளகுப் பொடி, கஞ்சிப் பொடிகளை கேட்டபடி தயாரித்து, கையெழுத்துச் சீட்டுக்கு எதிராகப் படி அளவில் விற்கிறார்; மலையிலிருந்து மூட்டை மூட்டையாக வற்றலை வாங்கும் நாட்டு மருந்துக் கடைகள்; செண்பகத்தோப்பு மற்றும் சரணாலய ஓர குடியிருப்புகளின் சேகரிப்புக் கூட்டமைப்புகள் — சித்திரையில் காட்டு நெல்லி முட்புதரில் தலைச்சுமைச் சேகரிப்பு வழக்காற்று உரிமை கொண்ட குடும்பங்கள், பறித்த அதே காலையில் காயைச் சமவெளிக்குக் கொண்டுவருகின்றனர்; அச் சேகரிப்பை பருவ அளவு ஒதுக்கீட்டால் ஒழுங்குபடுத்தும் ஊர் வன நலக் குழுக்களும் சரணாலய வட்டார அலுவலகங்களும்; நகரக் கடைகளுக்கும் வளைகுடா பார்சல்களுக்கும் FSSAI உரிமத்தின் கீழ் அரைத்துப் பொதியிடும் மகளிர் சுயஉதவிக் குழு பொடி அலகுகளும் சிறு ஆட்டு மில்களும்; மேலும் துவையலும் பொடியும் இன்னும் பரிமாறப்பட்டு, இல்லையெனில் அவற்றை அறியவே வாய்ப்பில்லாத தலைமுறை சுவைக்கும் பாடசாலைகள், கோயில் அன்னதானச் சமையல்கூடங்கள், அய்யனார் கோவில் திருவிழாப் பந்தல்கள்.",
        "sources": [
            "Virudhunagar District Statistical Handbook and Bazaar Trade Returns",
            "Tamil Nadu Siddha Medical Council and Registered Vaidyasalai Returns",
            "Virudhunagar District Craft, Stone and Pottery Survey"
        ],
        "content": "# Rajapalayam Traditional Siddha Vaidya Apothecaries and Foothill Fruit-Gathering Collectives\n\nThe Rajapalayam nelli craft survives because three different kinds of institution each hold one part of it: the **apothecary** holds the recipe, the **gatherer** holds the fruit, and the **festival kitchen** holds the taste.\n\n### 1. The Hereditary Siddha Vaidyasalai Cottages\n- Along the **Rajapalayam** and **Srivilliputhur** bazaar streets stand the old **சித்த வைத்தியசாலை** cottages, usually a single long room with a consulting bench at the front and a grinding corner behind it.\n- The family **வைத்தியர்** (*vaithiyar*) compounds **nelli podi**, milagu podi and kanji powders **to order**, sells them **by the padi measure** against a **handwritten chit**, and keeps the proportions in a palm-leaf or notebook hand that is not published.\n- These cottages are the reason the **medicinal** version of the podi - heavier on sukku, pepper and fenugreek - still exists alongside the kitchen version.\n\n### 2. The Country-Drug Shops\n- The **நாட்டு மருந்துக் கடை** shops buy **dried nelli vathal by the sack** from the hill hamlets, grade it, and resell to households, vaidyasalais and town traders. They are the price-setters for the whole flake trade.\n\n### 3. The Foothill Gathering Collectives\n- In **Shenbagathoppu** and the hamlets on the **Srivilliputhur sanctuary fringe**, families hold **customary headload collection rights** over the wild gooseberry scrub during **Chithirai**.\n- The discipline that matters is speed: fruit is **brought down the same morning it is picked**, because a day in a sack bruises and begins to ferment, and bruised fruit will not steam clean.\n- **Village forest committees** and the **sanctuary range offices** now regulate that gathering by **season and quota**, which has made the craft smaller and more careful than it was.\n\n### 4. The New Grinders\n- **Women's self-help podi units** and small bazaar **stone millers** now grind, sift and pack under **FSSAI licence**, supplying town provision shops and the **Gulf parcel** trade of migrant Rajapalayam families. They produce the podi well, and are the weakest link in the **wet thuvaiyal**, which cannot be packaged at all.\n\n### 5. Where the Taste Is Transmitted\n- **School noon-meal kitchens**, temple **annadhanam** halls and the **Ayyanar Kovil festival pandals** still serve thuvaiyal and podi with rice. For most children of the town this is now the **only** place the taste is met - which makes a festival pandal, unexpectedly, a teaching institution."
    },
    {
        "slug": "place-rajapalayam-ancient-pandya-nelli-haven",
        "file": "place-rajapalayam-ancient-pandya-nelli-haven.md",
        "category": "place",
        "name_en": "Rajapalayam: Ancient Pandya Western Ghats Foothills Wild Nelli & Thuvaiyal Haven",
        "name_ta": "ராஜபாளையம் - பண்டைய பாண்டிய மேற்குத் தொடர்ச்சி மலை அடிவார காட்டு நெல்லி மற்றும் துவையல் தளம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Mullai / Kurinji",
        "summary_en": "Rajapalayam (lat 9.4500, lng 77.5500), the gooseberry-relish seat of the old Pandya western borderlands, a foothill town in Virudhunagar district of southern Tamil Nadu lying on the Kurinji-Mullai boundary directly under the Sanjeevi hills and the Ayyanar Kovil falls where the Western Ghats wall breaks into a gap; a settlement standing on a stony colluvial apron of gneiss shingle and gravel loam watered by the Gundar and the hill streams, with the Srivilliputhur grizzled giant squirrel sanctuary scrub and the Shenbagathoppu fringe forest rising behind it carrying the self-sown wild Phyllanthus emblica whose small dense fibrous fruit comes down in Chithirai head-loads to the bazaar; long a staging point on the Pandya pass road running west over Shenkottai and Achankovil toward the Kerala coast, and still the town whose foothill kitchens hold the squat black granite ammi-kal slabs, the coconut-shell thuruvi scrapers, the raised panai olai drying mats and the cloth-mouthed podi jars of the steamed nelli thuvaiyal and salted sun-dried nelli podi craft.",
        "summary_ta": "ராஜபாளையம் (அட்சரேகை 9.4500, தீர்க்கரேகை 77.5500) — பழைய பாண்டிய மேற்கு எல்லைநாட்டின் நெல்லித் துவையல் தலைநகர்; தமிழ்நாட்டின் தென்பகுதி விருதுநகர் மாவட்டத்தில், குறிஞ்சி-முல்லை எல்லையில், மேற்குத் தொடர்ச்சி மலைச் சுவர் கணவாயாகப் பிளக்கும் இடத்தில் சஞ்சீவி மலைக்கும் அய்யனார் கோவில் அருவிக்கும் நேர் கீழே அமைந்த அடிவார நகரம். நெய்ஸ் சரளையும் கூழாங்கல் மண்ணும் கொண்ட கல் நிறைந்த சரிவு மேட்டில் நிற்கும் இந்த ஊர் கௌசிக-கூடலாற்று மலை ஓடைகளாலும் கூண்டாற்றாலும் நனைக்கப்படுகிறது; பின்புறம் உயரும் ஸ்ரீவில்லிபுத்தூர் சிறுத்தை அணில் சரணாலய முட்புதரும் செண்பகத்தோப்பு ஓரக் காடும் தானே முளைத்த காட்டு நெல்லியைத் தாங்கி நிற்கின்றன — அதன் சிறிய அடர்ந்த நார்ப்பட்ட காய் சித்திரையில் தலைச்சுமையாகக் கடைவீதிக்கு இறங்குகிறது. செங்கோட்டை, ஆச்சன்கோவில் வழியாக மேற்கே கேரளக் கரையை நோக்கிச் செல்லும் பாண்டியக் கணவாய்ச் சாலையின் தங்கு தளமாக நெடுங்காலம் இருந்த இந்நகரின் அடிவார சமையலறைகளில் இன்றும் குந்தியிருக்கும் கருங்கல் அம்மிக் கற்கள், சிரட்டைத் துருவல்கள், கற்களின் மேல் உயர்த்திய பனை ஓலை உலர் பாய்கள், துணி கட்டிய வாய் கொண்ட பொடி ஜாடிகள் — அவித்த நெல்லித் துவையல் மற்றும் உப்பு வெயில் நெல்லிப் பொடிக் கைவினையின் சாதனங்கள் — நிற்கின்றன.",
        "sources": [
            "Virudhunagar District Gazetteer and Srivilliputhur Grizzled Squirrel Sanctuary Working Plan",
            "Virudhunagar District Statistical Handbook and Bazaar Trade Returns",
            "Archaeological Survey of India, Pandya Pass-Road and Garrison Route Survey"
        ],
        "content": "# Rajapalayam: Ancient Pandya Western Ghats Foothills Wild Nelli & Thuvaiyal Haven\n\n**Rajapalayam** (ராஜபாளையம், `lat 9.4500, lng 77.5500`) sits in **Virudhunagar district**, far southern Tamil Nadu, on the **Kurinji-Mullai boundary** at the exact point where the **Western Ghats wall breaks into a gap** behind the **Sanjeevi hills** and the **Ayyanar Kovil falls**. For the nelli craft, that gap is the whole story: it lets hot plain air up by day and cold mist down by night.\n\n### Ground and Water\n- The town stands on a **stony colluvial apron** - **gneiss shingle and gravel loam** washed off the Ghat face - too stony for garden fruit, exactly right for self-sown scrub.\n- Watered by the **Gundar** and the short hill streams that come off the Ayyanar Kovil and Sanjeevi slopes, which run hard in the north-east monsoon and thin out in the hot months.\n\n### The Fruit Country Behind the Town\n- Rising immediately behind are the scrub and fringe forest of the **Srivilliputhur grizzled giant squirrel sanctuary** and **Shenbagathoppu**, carrying **self-sown wild Phyllanthus emblica**.\n- The fruit is **small, dense, thick-skinned and fibrous**, and it comes down in **Chithirai head-loads** to the Rajapalayam bazaar, picked and delivered the same morning.\n\n### The Road\n- Rajapalayam was long a **staging point on the Pandya pass road** running west over **Shenkottai** and **Achankovil** toward the Kerala coast - a road walked by carters, soldiers and pilgrims carrying **pothi soru** with a lump of thuvaiyal in the middle.\n\n### What the Courtyards Still Hold\nIn the foothill kitchens and the bazaar-street vaidyasalai cottages stand the working gear of the craft: the **squat black granite ammi-kal slabs** bedded in mud plinths, the **coconut-shell thuruvi scrapers** on their low benches, the **panai olai drying mats raised on stones** in every open yard through Chithirai, the **brass sallada sieves**, and the **cloth-mouthed podi jars** on the shelf. Rajapalayam is where the wild gooseberry is not candied but **steamed, stone-ground and salted into the sun**."
    },
    {
        "slug": "text-classical-tamil-pathinen-keezhkanakku-and-siddha-maruthuva-canons-on-nelli-food",
        "file": "text-classical-tamil-pathinen-keezhkanakku-and-siddha-maruthuva-canons-on-nelli-food.md",
        "category": "text",
        "name_en": "Classical Pathinen Keezhkanakku & Siddha Culinary Canons on Nelli Thuvaiyal for Daily Health",
        "name_ta": "நெல்லி உணவு முறை மற்றும் உடல்நலப் பாதுகாப்பு குறித்த பதினெண்கீழ்க்கணக்கு மற்றும் சித்த மருத்துவப் பதிவுகள்",
        "era": "Sangam Era to Medieval Era",
        "year_start": -300,
        "year_end": 1300,
        "thinai": "texts",
        "summary_en": "Literary and canonical warrant for nelli as everyday relish rather than as a royal elixir: the Pathinen Keezhkanakku, the Eighteen Lesser Classics of post-Sangam didactic Tamil, which take frugal daily provision as their subject and in which the aphoristic works on measure and moderation set the frame for a relish made of gathered fruit, salt and oil, and in which the short spice-reckoning poem Elathi names the very pungents - cardamom, pepper, dry ginger, long pepper, cinnamon - that the nelli podi is roasted with; the proverb corpus Pazhamozhi Nanuru and Naladiyar on carrying one's own fare and on sour fare whetting a dull appetite; and on the medical side the Siddha dietetic canons, Pathartha Guna Chintamani with its guna reckoning of nellikai as sour-astringent, cooling and appetite-kindling, Agathiyar Gunavagadam and the Theraiyar venba verses on pathiya unavu, the regulated daily diet, which prescribe a sour ground relish at the start of the meal and a spiced sour powder mixed into the first handful of rice, so that the Rajapalayam thuvaiyal and podi stand inside a documented textual tradition of daily dietary discipline.",
        "summary_ta": "நெல்லி அரசவைத் தீநீராக அல்லாமல் அன்றாட உணவுத் தொடுகறியாக இருப்பதற்கான இலக்கிய-நூல் சான்று: சங்கம் மருவிய கால அறநூல் தொகுதியான பதினெண்கீழ்க்கணக்கு — சிக்கனமான நாளாந்த வாழ்வையே பொருளாகக் கொண்ட இத் தொகுதியின் அளவும் நடுவுநிலையும் பேசும் நூல்கள், சேகரித்த காய், உப்பு, எண்ணெய் கொண்ட தொடுகறிக்கு நெறி வகுக்கின்றன; அதில் இடம்பெறும் சிறு நூலான ஏலாதி, நெல்லிப் பொடியோடு வறுக்கப்படும் ஏலம், மிளகு, சுக்கு, திப்பிலி, இலவங்கம் ஆகிய அதே கார மருந்துகளையே பெயரிட்டுச் சொல்கிறது; தன் உணவைத் தானே கட்டிக்கொண்டு செல்வது பற்றியும், மந்தமான பசியை புளிப்பு உணவு தூண்டுவது பற்றியும் பழமொழி நானூறு, நாலடியார் முதலிய பழமொழி நூல்கள் பேசுகின்றன. மருத்துவப் பக்கத்தில், நெல்லிக்காயை புளிப்பு-துவர்ப்பு, தட்பம் தரும், பசி தூண்டும் பொருளாகக் குணம் வகுக்கும் பதார்த்த குண சிந்தாமணி, அகத்தியர் குணவாகடம், பத்திய உணவு குறித்த தேரையர் வெண்பாக்கள் ஆகிய சித்த உணவு நூல்கள் — உணவின் தொடக்கத்தில் புளிப்பு அரைத்த தொடுகறியையும், முதல் பிடிச் சாதத்தில் கலக்கும் கார-புளிப்புப் பொடியையும் பரிந்துரைக்கின்றன. எனவே ராஜபாளையத் துவையலும் பொடியும் ஆவணப்பட்ட நாளாந்த உணவு நெறி மரபுக்குள்ளேயே நிற்கின்றன.",
        "sources": [
            "Pathinen Keezhkanakku Didactic Corpus on Travel Fare and Frugal Provision",
            "Elathi and Pazhamozhi Nanuru with Medieval Commentaries",
            "Agathiyar Gunavagadam and Theraiyar Venba on Pathiya Unavu Dietetics"
        ],
        "content": "# Classical Pathinen Keezhkanakku & Siddha Culinary Canons on Nelli Thuvaiyal for Daily Health\n\nThe gooseberry's famous Tamil literary moment belongs to kings and poets. The **thuvaiyal** belongs somewhere else entirely - to the body of Tamil writing about **ordinary daily provision**, which is the **பதினெண்கீழ்க்கணக்கு** (*Pathinen Keezhkanakku*), the Eighteen Lesser Classics of the post-Sangam didactic age.\n\n### 1. The Didactic Frame\n- The Keezhkanakku works take as their subject **measure, moderation, frugality and the conduct of an ordinary household** - not courtly gift-giving. A relish built from **gathered fruit, salt and raw oil**, costing nothing and keeping without fuel, sits exactly inside that frame.\n- **நாலடியார்** (*Naladiyar*) and the proverb collection **பழமொழி நானூறு** (*Pazhamozhi Nanuru*) speak of **carrying one's own fare** on a journey and of **sour fare whetting a dull appetite** - the two claims the thuvaiyal craft rests on.\n\n### 2. Elathi and the Spice Reckoning\n- **ஏலாதி** (*Elathi*), one of the shortest works of the Eighteen, is named for and built around a **reckoning of pungent drugs** - **cardamom (*ஏலம்*), pepper (*மிளகு*), dry ginger (*சுக்கு*), long pepper (*திப்பிலி*) and cinnamon** - set out in fixed proportion as both medicine and ethical figure.\n- These are, almost item for item, the **pungents the nelli podi is roasted with**. The podi is in effect an **Elathi reckoning applied to a sour fruit**, which is why the vaidyasalai and the kitchen give nearly the same recipe.\n\n### 3. The Siddha Dietetic Canons\n- **பதார்த்த குண சிந்தாமணி** (*Pathartha Guna Chintamani*) gives the **guna reckoning** of nellikai: **sour and astringent in taste, cooling in potency, appetite-kindling, tridosha-settling**, and specifically good for the gums and the mouth.\n- **அகத்தியர் குணவாகடம்** (*Agathiyar Gunavagadam*) and the **தேரையர் வெண்பா** verses on **பத்திய உணவு** (*pathiya unavu*, the regulated daily diet) go further and say **where in the meal it belongs**: a **sour ground relish at the start**, and a **spiced sour powder mixed into the first handful of rice** - never at the close of the meal, where a sweet goes.\n\n### 4. Why the Textual Warrant Matters\nThese canons do not describe a tonic or a rejuvenative course. They describe a **daily discipline of the plate**, with the sour relish occupying a fixed structural position in it. The Rajapalayam steamed thuvaiyal and salted podi are the **field form of that instruction**, carried out with gravel-grown wild fruit, a flat granite stone and three days of Chithirai sun."
    }
]

EDGES = [
    [
        "technology-steamed-amla-stone-grinding-curry-leaf-blending-and-thuvaiyal-pounding",
        "produces",
        "artifact-fresh-ground-coarse-nelli-thuvaiyal-pastes-and-sun-dried-amla-digestive-powders",
        "material_culture",
        "Classical to Modern Era",
        "Steamed segments ground coarse with roasted gram and curry leaf yield the same-day kal-kal nelli thuvaiyal",
        "Culinary Field Documentation"
    ],
    [
        "technology-sun-cured-nellikai-shred-dehydration-and-medicinal-podi-pulverization",
        "produces",
        "artifact-fresh-ground-coarse-nelli-thuvaiyal-pastes-and-sun-dried-amla-digestive-powders",
        "material_culture",
        "Classical to Modern Era",
        "Salt-tossed sun-dried shreds roasted and pulverized yield the leathery nelli vathal flake and the keeping podi",
        "Culinary Field Documentation"
    ],
    [
        "technology-steamed-amla-stone-grinding-curry-leaf-blending-and-thuvaiyal-pounding",
        "uses_tool",
        "artifact-black-granite-ammi-kuzhavi-slabs-and-woven-bamboo-flaking-sieves",
        "material_culture",
        "Ancient to Modern Era",
        "The flat granite ammi-kal and its rocking roller shear the paste coarse where a mortar would liquefy it",
        "Craft and Pottery Survey"
    ],
    [
        "technology-sun-cured-nellikai-shred-dehydration-and-medicinal-podi-pulverization",
        "uses_tool",
        "artifact-black-granite-ammi-kuzhavi-slabs-and-woven-bamboo-flaking-sieves",
        "material_culture",
        "Ancient to Modern Era",
        "Coconut-shell thuruvi, raised palm-leaf drying mats and graded brass sallada sieves carry the dry-keeping line",
        "Craft and Pottery Survey"
    ],
    [
        "technology-steamed-amla-stone-grinding-curry-leaf-blending-and-thuvaiyal-pounding",
        "applies_concept",
        "concept-tannin-ascorbate-complexation-lipid-peroxidation-inhibition-and-digestive-salivation",
        "material_culture",
        "Ancient to Modern Era",
        "Brief steaming and a cold stone grind spare the ascorbate while gallotannins guard the raw gingelly oil",
        "Pharmacological Analysis"
    ],
    [
        "technology-sun-cured-nellikai-shred-dehydration-and-medicinal-podi-pulverization",
        "applies_concept",
        "concept-tannin-ascorbate-complexation-lipid-peroxidation-inhibition-and-digestive-salivation",
        "material_culture",
        "Ancient to Modern Era",
        "Salt and sun drop water activity so the podi holds its sour-astringent salivary action for a year",
        "Pharmacological Analysis"
    ],
    [
        "concept-rajapalayam-western-ghats-ayyanar-kovil-foothill-alluvium-and-wild-amla-terroir",
        "supplies",
        "technology-steamed-amla-stone-grinding-curry-leaf-blending-and-thuvaiyal-pounding",
        "material_culture",
        "Ancient to Modern Era",
        "Ayyanar Kovil gravel loams grow the small fibrous wild fruit that must be steamed and ground rather than candied",
        "Soil Survey"
    ],
    [
        "institution-rajapalayam-traditional-siddha-vaidya-cottages-and-wild-fruit-processing-collectives",
        "located_in",
        "place-rajapalayam-ancient-pandya-nelli-haven",
        "material_culture",
        "Modern Era",
        "Siddha vaidyasalai cottages and foothill gathering collectives line the Rajapalayam bazaar and sanctuary fringe",
        "Bazaar Trade Returns"
    ],
    [
        "technology-steamed-amla-stone-grinding-curry-leaf-blending-and-thuvaiyal-pounding",
        "located_in",
        "place-rajapalayam-ancient-pandya-nelli-haven",
        "material_culture",
        "Sangam Era to Modern Era",
        "Ammi-kal slabs and raised drying mats of the nelli relish craft fill the Rajapalayam foothill courtyards",
        "Field Survey"
    ],
    [
        "text-classical-tamil-pathinen-keezhkanakku-and-siddha-maruthuva-canons-on-nelli-food",
        "documents",
        "concept-sangam-military-rations-travel-food-thuvaiyal-preservation-and-anti-scurvy-lore",
        "material_culture",
        "Sangam Era to Medieval Era",
        "Keezhkanakku frugal-provision verse and Siddha pathiya canons license nelli as carried fare and daily relish",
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
