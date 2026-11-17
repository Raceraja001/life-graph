#!/usr/bin/env python3
"""
Harvester: Batch 68 Corpus 3 - Kollimalai Black Pepper & Wild Malabar Spicery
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
        "slug": "technology-montane-black-pepper-vine-propagation-and-shade-tree-lopping",
        "file": "technology-montane-black-pepper-vine-propagation-and-shade-tree-lopping.md",
        "category": "technology",
        "name_en": "Montane Black Pepper Vine Propagation & Shade-Tree Lopping Technology",
        "name_ta": "மலைத் தோட்ட மிளகுக் கொடி நடவு மற்றும் நிழல் மரக் கவாத்துத் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "Kollimalai montane pepper-garden craft: selecting rooted runner cuttings (kodi thandu) from wild high-altitude black pepper vines (Piper nigrum), rooting them in shaded nursery beds before the southwest monsoon, planting two or three cuttings at the north-facing base of living shade-tree standards such as Silver Oak (Grevillea robusta), jackfruit (pala) and murungai, climbing bamboo ladders to tie and train the trailing vines up the trunks, and lopping and pollarding the shade canopy each pre-monsoon season to admit filtered sunlight that triggers spike flowering and berry set.",
        "summary_ta": "கொல்லிமலை மலைத் தோட்ட மிளகுக் கலை: காட்டு உயர்மலை மிளகுக் கொடியிலிருந்து வேர்விட்ட ஓடுகொடித் துண்டுகளைத் தேர்ந்து, நிழல் நாற்றங்காலில் வேர்விடச் செய்து, சில்வர் ஓக், பலா, முருங்கை போன்ற உயிருள்ள நிழல் மரங்களின் அடியில் நட்டு, மூங்கில் ஏணியில் ஏறிக் கொடிகளை மரத்தண்டில் கட்டிப் படரவிட்டு, பருவமழைக்கு முன் நிழல் மரக் கிளைகளைக் கவாத்து செய்து சூரிய ஒளியை உள்ளே விடும் தொழில்நுட்பம்.",
        "sources": [
            "Indian Institute of Spices Research (Kozhikode), Black Pepper Cultivation Package of Practices",
            "Tamil Nadu Agricultural University, Kolli Hills Agroforestry Surveys",
            "Oral Testimony of Kollimalai Malayali Pepper Growers"
        ],
        "content": "# Montane Black Pepper Vine Propagation & Shade-Tree Lopping Technology\n\nOn the terraced slopes of **Kollimalai**, black pepper (மிளகு, *Piper nigrum*) is not grown on dead poles but on **living shade trees**, in a forest-garden system older than written records.\n\n### 1. Runner Cuttings (*ஓடுகொடி நடவு*)\n- Growers select **runner shoots** that creep along the ground from vigorous, high-yielding wild vines, cut them into two- or three-node pieces and root them in shaded nursery beds of forest humus before the **southwest monsoon**.\n\n### 2. Living Standards (*நிழல் மரத் தாங்கிகள்*)\n- Rooted cuttings are planted at the base of **Silver Oak** (*Grevillea robusta*), **jackfruit** (*pala*), **murungai** and native forest trees, which serve as climbing standards. Growers climb **bamboo ladders** to tie the young vines to the trunk with banana fibre and train them upward.\n\n### 3. Canopy Lopping (*கவாத்து*)\n- Before the rains, the shade trees are **lopped and pollarded**. Opening the canopy admits filtered monsoon sunlight that triggers **spike flowering and berry set**, while the loppings are spread as green mulch around the vine base.\n"
    },
    {
        "slug": "technology-pepper-drupe-fermentation-sun-curing-and-black-wrinkle-desiccation",
        "file": "technology-pepper-drupe-fermentation-sun-curing-and-black-wrinkle-desiccation.md",
        "category": "technology",
        "name_en": "Pepper Drupe Fermentation, Sun-Curing & Black-Wrinkle Desiccation Technology",
        "name_ta": "மிளகுக் காய் நொதித்தல், வெயில் பதனம் மற்றும் சுருக்கக் கறுப்பு உலர்த்தல் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "Kollimalai pepper curing craft: hand-harvesting mature green berry spikes once one or two drupes per spike show initial red coloration, threshing the berries off by trampling, brief blanching in hot water for about one minute to rupture cell walls and activate polyphenol oxidase enzymes, heap-sweating the wet berries under jute sacks for 24-48 hours to accelerate enzymatic browning of phenolic substrates, and spreading them on woven bamboo mats in intense tropical sunshine for five to seven days until they dry to 10-12% moisture as hard, corrugated, wrinkled black peppercorns.",
        "summary_ta": "கொல்லிமலை மிளகுப் பதனக் கலை: ஒரு கதிரில் ஓரிரு காய்கள் சிவக்கத் தொடங்கியதும் முற்றிய பச்சை மிளகுக் கதிர்களைக் கையால் பறித்து, மிதித்து மணிகளைப் பிரித்து, சுடுநீரில் சுமார் ஒரு நிமிடம் முக்கி பாலிஃபீனால் ஆக்சிடேஸ் நொதிகளைத் தூண்டி, சாக்குகளால் மூடிக் குவியலாக 24-48 மணி நேரம் வியர்க்கவிட்டுக் கறுக்கச் செய்து, மூங்கில் பாய்களில் கடும் வெயிலில் ஐந்து முதல் ஏழு நாள் பரப்பி 10-12% ஈரப்பதத்திற்கு உலர்த்திச் சுருங்கிய கறுப்பு மிளகாக்கும் தொழில்நுட்பம்.",
        "sources": [
            "Spices Board of India, Post-Harvest Quality Improvement of Black Pepper",
            "Journal of Food Science and Technology, Enzymatic Browning in Piper nigrum Berries",
            "Oral Testimony of Kollimalai Pepper Curers"
        ],
        "content": "# Pepper Drupe Fermentation, Sun-Curing & Black-Wrinkle Desiccation Technology\n\nA pepper berry is green when picked; it becomes **black pepper** only through a controlled browning and drying process.\n\n### 1. Harvest at First Blush (*அறுவடை*)\n- Spikes are picked by hand when one or two **drupes turn red**, the sign that the berries are fully mature but not yet soft. The berries are threshed off the spikes by trampling or rubbing.\n\n### 2. Blanching and Heap Sweating (*சுடுநீர் முக்கல், வியர்த்தல்*)\n- Berries are dipped in **hot water for about a minute**. Blanching ruptures the cell walls and activates **polyphenol oxidase (PPO)**, which oxidises phenolic compounds in the skin.\n- The wet berries are heaped and covered with jute sacks for **24-48 hours**. This **sweating** stage speeds the **enzymatic blackening** and gives an even dark colour.\n\n### 3. Sun-Curing (*வெயில் உலர்த்தல்*)\n- The berries are spread thinly on **woven bamboo mats** in strong sun for five to seven days and raked often. As the pericarp loses water it shrinks into the **corrugated, wrinkled black skin** of the peppercorn, dried to a safe **10-12% moisture** that resists mould.\n"
    },
    {
        "slug": "artifact-coir-woven-pepper-drying-mats-bamboo-climbing-ladders-and-granite-mortars",
        "file": "artifact-coir-woven-pepper-drying-mats-bamboo-climbing-ladders-and-granite-mortars.md",
        "category": "artifact",
        "name_en": "Coir-Woven Pepper Drying Mats, Bamboo Climbing Ladders & Granite Mortars",
        "name_ta": "தென்னை நார்க் களப் பாய்கள், மூங்கில் ஏணிகள் மற்றும் கருங்கல் மிளகு உரல்கள்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "Indigenous Kollimalai pepper hill-gear: lightweight jointed single-pole bamboo ladders (kothu eni) with alternating side pegs, carried between shade trees to reach canopy vines up to 10 metres high; porous coir-woven and split-bamboo drying mats that let air circulate under spreading peppercorns; and heavy hand-dressed granite grinding stones and mortars (ammi and ural) with wooden pestles for cracking and pounding pungent peppercorns into coarse milagu podi.",
        "summary_ta": "கொல்லிமலை மிளகுக் கருவிகள்: பக்கவாட்டுக் கால்பிடிகளுடன் கூடிய இலேசான ஒற்றைக் கம்பு மூங்கில் கொத்து ஏணிகள் மூலம் 10 மீட்டர் உயரக் கொடிகளை எட்டுதல், காற்றோட்டம் தரும் தென்னை நார் மற்றும் மூங்கில் பிளாச்சுப் பாய்கள், மிளகை உடைத்து இடிக்கும் கனமான கருங்கல் அம்மி, உரல் மற்றும் மர உலக்கைகள்.",
        "sources": [
            "Madras Government Museum, Ethnographic Collections of the Eastern Ghats Hill Tribes",
            "Edgar Thurston, Castes and Tribes of Southern India (1909)",
            "Field Documentation of Kollimalai Pepper Gardens"
        ],
        "content": "# Coir-Woven Pepper Drying Mats, Bamboo Climbing Ladders & Granite Mortars\n\nThe Kollimalai pepper grower's tool-kit is made of **bamboo, coir and granite**, all gathered from the hill and its villages.\n\n### 1. Kothu Eni: Single-Pole Bamboo Ladder (*கொத்து ஏணி*)\n- A single tall bamboo pole with **short pegs lashed alternately** on either side. It is light enough to carry from tree to tree and is leaned against the shade standard so the picker can reach vines **up to 10 metres** high.\n\n### 2. Drying Mats (*களப் பாய்*)\n- **Split-bamboo and coir-woven mats** are laid on raised floors or courtyard yards. Their open weave lets air move under the berries so they dry evenly without sweating on the ground.\n\n### 3. Ammi and Ural (*அம்மி, உரல்*)\n- The flat **ammi** grinding slab with its cylindrical roller, and the deep **ural** mortar pounded with a wooden **ulakkai** pestle, crack and grind pepper into coarse **milagu podi** for kitchen and medicine.\n"
    },
    {
        "slug": "artifact-cured-tellicherry-black-peppercorns-and-white-macerated-pepper",
        "file": "artifact-cured-tellicherry-black-peppercorns-and-white-macerated-pepper.md",
        "category": "artifact",
        "name_en": "Cured Tellicherry Black Peppercorns & White Macerated Pepper",
        "name_ta": "பதனிடப்பட்ட கறுப்பு மிளகு மணிகள் மற்றும் வெள்ளை மிளகுத் தானியங்கள்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "The finished pepper products: premium Tellicherry-style bold black peppercorns (TGSEB grade, above 4.25 mm diameter) with high bulk density above 550 g per litre and a pungent aroma of volatile terpenes such as beta-caryophyllene, limonene and pinene; and creamy white pepper (vellai milagu) made by retting fully ripe red berries in sacks steeped in running mountain streams for one to two weeks until the outer pericarp pulp softens, then rubbing off the skin to leave the smooth pale inner seed.",
        "summary_ta": "முடிந்த மிளகுப் பண்டங்கள்: 4.25 மி.மீ.க்கும் மேல் விட்டமும் லிட்டருக்கு 550 கிராமுக்கு மேல் அடர்த்தியும் பீட்டா-கேரியோஃபிலீன், லிமோனீன் போன்ற நறுமண டெர்ப்பீன்களும் கொண்ட பருமனான கறுப்பு மிளகு மணிகள்; முழுதும் பழுத்த சிவப்பு மிளகைச் சாக்கில் கட்டி ஓடும் மலை ஓடைகளில் ஒன்று இரண்டு வாரம் ஊறவைத்து மேல்தோல் சதையை உரித்துப் பெறும் வெள்ளை மிளகு.",
        "sources": [
            "Spices Board of India, Grade Specifications for Black and White Pepper (AGMARK)",
            "International Pepper Community, Pepper Quality Standards",
            "ISO 959-1 and 959-2, Black and White Pepper Specifications"
        ],
        "content": "# Cured Tellicherry Black Peppercorns & White Macerated Pepper\n\nThe hill produces two classic forms of the same berry: **black** and **white** pepper.\n\n### 1. Bold Black Peppercorns (*கறுப்பு மிளகு*)\n- The finest lots match the **Tellicherry Garbled Special Extra Bold (TGSEB)** grade: peppercorns larger than **4.25 mm**, deeply wrinkled, dark brown-black, with **bulk density above 550 g/L**, meaning the berries are heavy and fully filled, not hollow 'light berries'.\n- Crushing releases **volatile terpenes** (beta-caryophyllene, limonene, sabinene, pinene) that give the sharp, woody aroma, with **piperine** supplying the bite.\n\n### 2. White Pepper by Water Retting (*வெள்ளை மிளகு*)\n- Fully **ripe red berries** are packed in sacks and steeped in **running mountain streams** for one to two weeks. The soft **outer pericarp** rots away and is rubbed off, leaving the smooth, cream-coloured seed: **vellai milagu**, milder in aroma and prized in Siddha medicine and pale sauces.\n"
    },
    {
        "slug": "concept-piperine-alkaloid-pharmacokinetics-and-thermogenic-bioavailability",
        "file": "concept-piperine-alkaloid-pharmacokinetics-and-thermogenic-bioavailability.md",
        "category": "concept",
        "name_en": "Piperine Alkaloid Pharmacokinetics & Thermogenic Bioavailability",
        "name_ta": "பைப்பரின் ஆல்கலாய்டு மருந்தியல் மற்றும் வெப்ப ஊட்டச்சத்து உறிஞ்சுதல் இயற்பியல்",
        "era": "Ancient to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "science",
        "summary_en": "Pharmacognosy and pharmacokinetics of piperine (1-piperoylpiperidine), the pungent amide alkaloid of black pepper: stimulating intestinal brush-border enzymes and digestive secretions, increasing gut absorptive surface, inhibiting hepatic UDP-glucuronyltransferase glucuronidation and CYP3A4 drug metabolism and P-glycoprotein efflux so that curcumin, nutrients and co-administered drugs reach much higher blood levels (the scientific basis of the Ayurvedic and Siddha Trikatu formula of pepper, long pepper and dry ginger), and exerting thermogenic and systemic anti-inflammatory actions.",
        "summary_ta": "மிளகின் காரச்சுவை ஆல்கலாய்டு பைப்பரினின் (1-பைப்பரோயில்பைப்பெரிடின்) மருந்தியல்: குடல் உறிஞ்சு மேற்பரப்பு நொதிகளைத் தூண்டுதல், கல்லீரலில் குளுக்குரோனிடேஷன் மற்றும் CYP3A4 மருந்து வளர்சிதை மாற்றத்தைத் தடுத்து, மஞ்சள் குர்குமின், ஊட்டச்சத்துகள், மருந்துகளின் இரத்த அளவை உயர்த்துதல் (திரிகடுகம் சூத்திரத்தின் அறிவியல் அடிப்படை), உடல் வெப்பமூட்டல் மற்றும் அழற்சி எதிர்ப்புச் செயல்கள்.",
        "sources": [
            "Shoba et al., Influence of Piperine on the Pharmacokinetics of Curcumin, Planta Medica (1998)",
            "Atal et al., Biochemical Basis of Enhanced Drug Bioavailability by Piperine, J. Pharmacol. Exp. Ther. (1985)",
            "Siddha Formulary of India, Thirikadugu Chooranam"
        ],
        "content": "# Piperine Alkaloid Pharmacokinetics & Thermogenic Bioavailability\n\nThe heat of pepper comes from **piperine**, *1-piperoylpiperidine*, an amide alkaloid making up several percent of the dried berry.\n\n### 1. Digestive Stimulation (*செரிமானத் தூண்டல்*)\n- Piperine stimulates **intestinal brush-border enzymes**, pancreatic enzymes and bile secretion, and appears to increase the absorptive surface of the gut lining.\n\n### 2. The Bioenhancer Effect (*உறிஞ்சுதல் மேம்பாடு*)\n- It **inhibits hepatic glucuronidation** (UDP-glucuronyltransferase), **CYP3A4** and the **P-glycoprotein** efflux pump. Less of a co-administered compound is broken down or pumped back into the gut, so its **bioavailability rises**: in a classic 1998 study, piperine raised curcumin blood levels about **2,000%**.\n- This is the modern explanation for **Trikatu / Thirikadugu** (pepper, long pepper and dry ginger), added to many Siddha and Ayurvedic medicines as a carrier.\n\n### 3. Thermogenic and Anti-inflammatory Action\n- Piperine activates the **TRPV1** heat receptor, raising thermogenesis, and suppresses inflammatory mediators.\n"
    },
    {
        "slug": "concept-kolli-hills-montane-evergreen-microclimate-and-high-piperine-terroir",
        "file": "concept-kolli-hills-montane-evergreen-microclimate-and-high-piperine-terroir.md",
        "category": "concept",
        "name_en": "Kolli Hills Montane Evergreen Microclimate & High-Piperine Terroir",
        "name_ta": "கொல்லிமலை பசுமைமாறாக் காடுகளின் தட்பவெப்பம் மற்றும் உயர் பைப்பரின் புவியியல்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "Geomorphology and terroir of the Kolli Hills massif, an isolated Eastern Ghats plateau rising to 1,000-1,300 m: charnockite and gneiss bedrock, continuous winter mist and cloud cover, two monsoons, cool equable temperatures, rich humic red-loam forest soils under semi-evergreen shola canopy, and intense high-elevation ultraviolet radiation that stresses the vines into producing elevated defensive piperine content (5.5-7.5%) and oleoresin, far exceeding the 3-4% typical of low-elevation plains cultivars.",
        "summary_ta": "கிழக்குத் தொடர்ச்சி மலையில் 1,000-1,300 மீ உயரத்தில் தனித்து எழும் கொல்லிமலைப் பீடபூமியின் புவியியல்: சார்னோகைட் பாறை அடித்தளம், தொடர்ந்த பனிமூட்டம், இரு பருவமழைகள், சோலைக் காடுகளின் கீழ் மட்கிய செம்மண், உயர்மலைப் புற ஊதாக் கதிர்வீச்சால் கொடிகளில் தற்காப்பு பைப்பரின் 5.5-7.5% வரை உயர்தல் - சமவெளி வகைகளின் 3-4%ஐ விட மிக அதிகம்.",
        "sources": [
            "Geological Survey of India, Eastern Ghats Charnockite Province Memoirs",
            "Tamil Nadu Forest Department, Kolli Hills Working Plan",
            "Studies on Altitudinal Variation of Piperine and Oleoresin in Piper nigrum"
        ],
        "content": "# Kolli Hills Montane Evergreen Microclimate & High-Piperine Terroir\n\nThe **Kolli Hills** (கொல்லிமலை) rise abruptly from the Namakkal plains as an isolated block of the **Eastern Ghats**, a plateau at about **1,000-1,300 m**.\n\n### 1. Rock, Soil and Forest\n- The massif is built of **charnockite and gneiss**. Weathering under **semi-evergreen and shola forest** gives deep **humic red-loam soils**, rich in organic matter and well drained, ideal for pepper roots.\n\n### 2. Mist and Monsoons (*பனிமூட்டம்*)\n- The plateau catches both the **southwest and northeast monsoons**, and is wrapped in **mist** for much of the winter. Temperatures stay cool and even, sparing the vines the heat stress of the plains.\n\n### 3. UV Stress and Piperine (*உயர் பைப்பரின்*)\n- At altitude the vines receive stronger **ultraviolet radiation**. Piperine is partly a **defensive compound**, and hill pepper responds with **5.5-7.5% piperine** and high oleoresin, against roughly **3-4%** in low-elevation plains cultivars, giving Kollimalai pepper its fierce pungency.\n"
    },
    {
        "slug": "concept-yavana-maritime-spice-trade-and-roman-denarii-drain-in-sangam-era",
        "file": "concept-yavana-maritime-spice-trade-and-roman-denarii-drain-in-sangam-era.md",
        "category": "concept",
        "name_en": "Yavana Maritime Spice Trade & Roman Denarii Drain in Sangam Era",
        "name_ta": "யவனர் கடல்சார் நறுமணப் பண்டமாற்று மற்றும் உரோமானிய தங்க வடிகால்",
        "era": "Sangam Era",
        "year_start": -300,
        "year_end": 300,
        "thinai": "kurinji",
        "summary_en": "International commerce of the Sangam age: Roman and Greco-Egyptian merchant fleets sailing from Alexandria down the Nile and through the Red Sea ports of Berenike and Myos Hormos, crossing the Arabian Sea on the southwestern monsoon winds (Hippalus) to Malabar and Tamil ports such as Muziris, trading pure gold aurei and silver denarii for black pepper ('black gold') that flowed down from the hill country, and prompting Pliny the Elder's famous lamentation in Natural History that India, China and Arabia drained the Roman Empire of 100 million sesterces a year for luxury spices.",
        "summary_ta": "சங்க காலப் பன்னாட்டு வணிகம்: அலெக்சாந்திரியாவிலிருந்து நைல் வழியாகச் செங்கடல் துறைமுகங்களான பெரனிகே, மையோஸ் ஹோர்மோஸ் சென்று, தென்மேற்குப் பருவக்காற்றில் அரபிக் கடலைக் கடந்து முசிறி போன்ற துறைமுகங்களுக்கு வந்த யவனக் கப்பல்கள், மலைநாட்டிலிருந்து இறங்கிய 'கறுப்புத் தங்கம்' மிளகுக்குத் தங்க, வெள்ளி நாணயங்களைக் கொடுத்தன; உரோமின் செல்வம் ஆண்டுக்கு 10 கோடி செஸ்டர்ஸ் வடிவதாக மூத்த பிளினி புலம்பினார்.",
        "sources": [
            "Pliny the Elder, Naturalis Historia 6.101 and 12.84",
            "Periplus Maris Erythraei (1st century CE)",
            "Muziris Papyrus (P. Vindob. G 40822)"
        ],
        "content": "# Yavana Maritime Spice Trade & Roman Denarii Drain in Sangam Era\n\nThe Tamil word **Yavana** (யவனர்) came to mean any Greek, Roman or Western merchant who arrived by sea.\n\n### 1. The Monsoon Route\n- Ships left **Alexandria**, went up the Nile and overland to the Red Sea ports of **Berenike** and **Myos Hormos**, then rode the **southwest monsoon** (the 'Hippalus' wind) straight across the Arabian Sea to **Muziris** and other Tamil ports, returning on the northeast monsoon.\n\n### 2. Gold for Black Gold (*பொன்னொடு வந்து கறியொடு பெயரும்*)\n- Cargoes of **gold aurei and silver denarii**, wine and glass were exchanged for **black pepper**, gathered from hill gardens like Kollimalai. Hoards of Roman coins across Tamil Nadu record this inflow.\n\n### 3. Pliny's Lament\n- **Pliny the Elder** complained that India, China and Arabia took **100 million sesterces** a year from the Empire, a 'drain' of bullion spent on luxuries such as pepper.\n"
    },
    {
        "slug": "institution-kollimalai-tribal-spice-foragers-lineages-and-hill-councils",
        "file": "institution-kollimalai-tribal-spice-foragers-lineages-and-hill-councils.md",
        "category": "institution",
        "name_en": "Kollimalai Tribal Spice-Foragers Lineages & Hill Councils",
        "name_ta": "கொல்லிமலை மலையாளி பழங்குடி மிளகு சேகரிப்பாளர் கூட்டமைப்புகள் மற்றும் ஊர்ப் பஞ்சாயத்துகள்",
        "era": "Medieval to Modern Era",
        "year_start": 1000,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "The institutions of Kollimalai pepper: hereditary Malayali tribal communities settled across the 14 nadus of the plateau reached by the famous 70 hairpin-bend ghat road, custodial forest foragers preserving wild pepper genetic germplasm and landraces, traditional territorial harvesting boundaries and village councils (ur panchayat) headed by hereditary pattakarar headmen that settle disputes over pepper gardens, and modern organic farmer producer organisations and cooperatives marketing Kolli Hills pepper.",
        "summary_ta": "கொல்லிமலை மிளகின் அமைப்புகள்: 70 கொண்டை ஊசி வளைவுகள் கொண்ட மலைப்பாதை வழியே அடையும் பீடபூமியின் 14 நாடுகளில் வாழும் பரம்பரை மலையாளி பழங்குடிகள், காட்டு மிளகு மரபணு வளத்தைக் காக்கும் காவலர்கள், பாரம்பரிய எல்லைப் பிரிவுகள், பட்டக்காரர் தலைமையிலான ஊர்ப் பஞ்சாயத்துகள், நவீன இயற்கை வேளாண் உழவர் உற்பத்தியாளர் கூட்டுறவுகள்.",
        "sources": [
            "Edgar Thurston, Castes and Tribes of Southern India (1909), entry on Malayali",
            "M. S. Swaminathan Research Foundation, Kolli Hills Agrobiodiversity Programme Reports",
            "Salem District Gazetteer"
        ],
        "content": "# Kollimalai Tribal Spice-Foragers Lineages & Hill Councils\n\nThe Kolli Hills are home to the **Malayali** (மலையாளி, 'hill people') tribal community, distinct from the Malayalis of Kerala.\n\n### 1. Hill Lineages and Nadus\n- Malayali tradition traces their arrival on the plateau to the **medieval period**. Their villages are grouped into **14 nadus** (territorial units) on the plateau, reached from the plains by the famous **70 hairpin-bend** ghat road.\n\n### 2. Custodians of Wild Germplasm\n- Families forage and tend **wild and semi-wild pepper vines**, along with jackfruit, coffee and millets. They keep old **landraces** that agronomists now study as genetic resources.\n\n### 3. Councils and Boundaries (*ஊர்ப் பஞ்சாயத்து*)\n- Each nadu has hereditary headmen (**pattakarar**) and **ur panchayat** councils that recognise **family harvesting boundaries** and settle disputes over gardens and trees.\n- Today, **farmer producer organisations** and cooperatives market certified organic Kolli Hills pepper.\n"
    },
    {
        "slug": "place-kollimalai-ancient-malai-nadu-black-pepper-haven",
        "file": "place-kollimalai-ancient-malai-nadu-black-pepper-haven.md",
        "category": "place",
        "name_en": "Kollimalai: Ancient Malai-Nadu Black Pepper & Montane Spicery Haven",
        "name_ta": "கொல்லிமலை - பண்டைய மலைநாட்டு மிளகு மற்றும் குறிஞ்சி நறுமணத் தளம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "Kollimalai (lat 11.2500, lng 78.3500), an ancient mist-clad mountain range in Namakkal district of Tamil Nadu, ruled in the Sangam epoch by the legendary archer chieftain Valvil Ori, one of the seven great patrons (kadai ezhu vallalgal), celebrated for the Arapaleeswarar temple, the Agaya Gangai waterfall, Siddha medicinal herbs, wild black pepper vines, and deep montane tropical biodiversity.",
        "summary_ta": "கொல்லிமலை (அட்சரேகை 11.2500, தீர்க்கரேகை 78.3500), நாமக்கல் மாவட்டத்தில் பனிமூட்டம் சூழ்ந்த பண்டைய மலைத்தொடர்; சங்க காலத்தில் கடையெழு வள்ளல்களில் ஒருவரான வில்லாளி வல்வில் ஓரி ஆண்ட மலை; அறப்பளீஸ்வரர் கோயில், ஆகாய கங்கை அருவி, சித்த மூலிகைகள், காட்டு மிளகுக் கொடிகள், செழிப்பான மலை உயிர்ப் பன்மைக்குப் புகழ் பெற்றது.",
        "sources": [
            "Purananooru 152 (Vanparanar on Valvil Ori)",
            "Namakkal District Gazetteer",
            "Tamil Nadu Tourism, Kolli Hills Heritage Records"
        ],
        "content": "# Kollimalai: Ancient Malai-Nadu Black Pepper & Montane Spicery Haven\n\n**Kollimalai** (கொல்லிமலை, `lat 11.2500, lng 78.3500`) is a mountain range in **Namakkal district**, Tamil Nadu.\n\n### 1. Valvil Ori's Hill\n- In the Sangam age it was the domain of **Valvil Ori**, the archer chieftain counted among the **seven great patrons** (*kadai ezhu vallalgal*). Purananooru praises his single arrow that passed through an elephant, a tiger, a deer, a boar and an iguana.\n- His victory festival, **Valvil Ori Vizha**, is still held each year.\n\n### 2. Temple, Waterfall and Herbs\n- The **Arapaleeswarar** temple and the **Agaya Gangai** waterfall draw pilgrims, and the forests are famous for **Siddha medicinal herbs**.\n\n### 3. A Pepper Haven (*மிளகுத் தளம்*)\n- Shaded gardens of **wild black pepper**, jackfruit, coffee and millets cover the plateau, making Kollimalai the major black-pepper hill of the Tamil east.\n"
    },
    {
        "slug": "text-sangam-corpus-ahananooru-and-purananooru-on-kari-and-yavana-ships",
        "file": "text-sangam-corpus-ahananooru-and-purananooru-on-kari-and-yavana-ships.md",
        "category": "text",
        "name_en": "Sangam Corpus: Ahananooru & Purananooru on Kari and Yavana Ships",
        "name_ta": "சங்க இலக்கியம் - அகநானூறு மற்றும் புறநானூற்றில் கறி மிளகு மற்றும் யவனக் கப்பல்கள்",
        "era": "Sangam Era",
        "year_start": -300,
        "year_end": 300,
        "thinai": "texts",
        "summary_en": "Classical Sangam poetry on pepper (kari) and foreign ships: Ahananooru 149 by Erukkattur Thayankannanar, 'யவனர் தந்த வினைமாண் நன்கலம் பொன்னொடு வந்து கறியொடு பெயரும்' (the well-crafted ships of the Yavanas arrived bearing gold and departed laden with pepper) at the Chera port of Muziris, Purananooru 343 describing sacks of pepper (kari moodai) unloaded from boats in exchange for paddy and gold, and Purananooru verses celebrating pepper-garlanded hill fortresses of the kurinji chieftains.",
        "summary_ta": "மிளகு (கறி) மற்றும் யவனக் கப்பல்கள் பற்றிய சங்கப் பாடல்கள்: எருக்காட்டூர் தாயங்கண்ணனாரின் அகநானூறு 149 'யவனர் தந்த வினைமாண் நன்கலம் பொன்னொடு வந்து கறியொடு பெயரும்' என முசிறித் துறைமுகத்தைப் பாடுகிறது; புறநானூறு 343 'கறிமூடை' மிளகு மூட்டைகளைப் பாடுகிறது; புறநானூற்றுப் பாடல்கள் மிளகுக் கொடி சூழ்ந்த குறிஞ்சி மலைக் கோட்டைகளைப் போற்றுகின்றன.",
        "sources": [
            "Ahananooru 149 (Erukkattur Thayankannanar)",
            "Purananooru 343 (Paranar)",
            "Kamil Zvelebil, The Smile of Murugan: On Tamil Literature of South India (1973)"
        ],
        "content": "# Sangam Corpus: Ahananooru & Purananooru on Kari and Yavana Ships\n\nIn Sangam Tamil, pepper is **kari** (கறி), and the poems remember it as the cargo that brought foreign gold.\n\n### 1. Ahananooru 149\n- *யவனர் தந்த வினைமாண் நன்கலம் / பொன்னொடு வந்து கறியொடு பெயரும்*: 'the well-crafted ships of the **Yavanas** come bearing **gold** and return laden with **pepper**', at the Chera port of **Muciri** (Muziris), where the Periyar river churns white foam.\n\n### 2. Purananooru 343\n- Describes **sacks of pepper** (*kari moodai*) stacked on the shore and boats carrying gold to the beach, a scene of busy barter.\n\n### 3. Pepper-Garlanded Hills\n- Puram verses praising hill chieftains describe fortresses on slopes **wreathed in pepper vines**, linking the kurinji hill country to the coastal trade.\n"
    }
]

EDGES = [
    [
        "technology-montane-black-pepper-vine-propagation-and-shade-tree-lopping",
        "supplies",
        "technology-pepper-drupe-fermentation-sun-curing-and-black-wrinkle-desiccation",
        "material_culture",
        "Sangam Era to Modern Era",
        "Shade-tree trained vines yield the mature berry spikes that are blanched, sweated and sun-cured",
        "Craft Observation"
    ],
    [
        "technology-montane-black-pepper-vine-propagation-and-shade-tree-lopping",
        "uses_tool",
        "artifact-coir-woven-pepper-drying-mats-bamboo-climbing-ladders-and-granite-mortars",
        "material_culture",
        "Sangam Era to Modern Era",
        "Growers climb kothu eni bamboo ladders to train vines and pick canopy spikes",
        "Ethnographic Survey"
    ],
    [
        "technology-pepper-drupe-fermentation-sun-curing-and-black-wrinkle-desiccation",
        "uses_tool",
        "artifact-coir-woven-pepper-drying-mats-bamboo-climbing-ladders-and-granite-mortars",
        "material_culture",
        "Sangam Era to Modern Era",
        "Sweated berries are spread on coir and split-bamboo mats for sun-curing",
        "Craft Observation"
    ],
    [
        "technology-pepper-drupe-fermentation-sun-curing-and-black-wrinkle-desiccation",
        "produces",
        "artifact-cured-tellicherry-black-peppercorns-and-white-macerated-pepper",
        "material_culture",
        "Sangam Era to Modern Era",
        "Blanching, sweating and sun-curing turn green drupes into wrinkled black peppercorns",
        "Spices Board Standards"
    ],
    [
        "artifact-cured-tellicherry-black-peppercorns-and-white-macerated-pepper",
        "contains",
        "concept-piperine-alkaloid-pharmacokinetics-and-thermogenic-bioavailability",
        "material_culture",
        "Ancient to Modern Era",
        "Bold peppercorns carry the piperine alkaloid that drives pungency and bioavailability enhancement",
        "Pharmacognosy Literature"
    ],
    [
        "concept-kolli-hills-montane-evergreen-microclimate-and-high-piperine-terroir",
        "influences",
        "concept-piperine-alkaloid-pharmacokinetics-and-thermogenic-bioavailability",
        "material_culture",
        "Sangam Era to Modern Era",
        "High-altitude UV stress raises piperine content of Kolli Hills pepper to 5.5-7.5%",
        "Agronomic Studies"
    ],
    [
        "concept-kolli-hills-montane-evergreen-microclimate-and-high-piperine-terroir",
        "located_in",
        "place-kollimalai-ancient-malai-nadu-black-pepper-haven",
        "material_culture",
        "Sangam Era to Modern Era",
        "The mist-clad 1,000-1,300 m plateau microclimate defines Kollimalai's pepper terroir",
        "Geological Survey"
    ],
    [
        "institution-kollimalai-tribal-spice-foragers-lineages-and-hill-councils",
        "based_in",
        "place-kollimalai-ancient-malai-nadu-black-pepper-haven",
        "material_culture",
        "Medieval to Modern Era",
        "Malayali tribal lineages and ur panchayats govern pepper gardens across the 14 nadus of Kollimalai",
        "Ethnographic Survey"
    ],
    [
        "place-kollimalai-ancient-malai-nadu-black-pepper-haven",
        "supplies",
        "concept-yavana-maritime-spice-trade-and-roman-denarii-drain-in-sangam-era",
        "material_culture",
        "Sangam Era",
        "Hill-country pepper flowed down to the ports where Yavana ships paid in Roman gold",
        "Historical Analysis"
    ],
    [
        "text-sangam-corpus-ahananooru-and-purananooru-on-kari-and-yavana-ships",
        "documents",
        "concept-yavana-maritime-spice-trade-and-roman-denarii-drain-in-sangam-era",
        "material_culture",
        "Sangam Era",
        "Ahananooru 149 records Yavana ships arriving with gold and leaving with pepper",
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
