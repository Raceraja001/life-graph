#!/usr/bin/env python3
"""
Harvester: Batch 55 Corpus 3 - Ancient Tamil Palmyra Karuppatti & Panang-Kalkandu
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
        "slug": "technology-padaneer-seashell-lime-inhibition-open-iron-pan-boiling-and-scum-skimming",
        "file": "technology-padaneer-seashell-lime-inhibition-open-iron-pan-boiling-and-scum-skimming.md",
        "category": "technology",
        "name_en": "Padaneer Seashell-Lime Inhibition, Open Iron Pan Boiling & Scum-Skimming Technology",
        "name_ta": "பதநீர் கிளிஞ்சல் சுண்ணாம்பு நொதிப்புத் தடுப்பு, இரும்புக் கொப்பரை காய்ச்சல் மற்றும் கசடு நீக்கல் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "palai",
        "summary_en": "Palmyra sap processing craft of coating earthen tapping pots with slaked seashell lime (calcium hydroxide) to hold padaneer at pH 7.5-8.2 and inhibit wild yeast and bacterial invertase, filtering the sweet sap through palm-fibre sieves, and vigorously open-boiling it in shallow cast-iron koparai pans fired with dried palm fronds while skimming proteinaceous scum with perforated wooden ladles.",
        "summary_ta": "பனை பாளையில் கட்டப்படும் மண் கலயங்களின் உட்புறம் கிளிஞ்சல் சுண்ணாம்பு (கால்சியம் ஹைட்ராக்சைடு) பூசி பதநீரின் காரத்தன்மையை pH 7.5-8.2 அளவில் நிலைநிறுத்தி காட்டு ஈஸ்ட் மற்றும் இன்வர்டேஸ் நொதிப்பைத் தடுத்தல், பனை நார் சல்லடையில் வடிகட்டுதல், காய்ந்த பனை மட்டை எரிபொருளில் இரும்புக் கொப்பரையில் தீவிரமாகக் காய்ச்சி துளையிட்ட மரக் கரண்டியால் புரதக் கசடு நுரையை அகற்றும் பாரம்பரியத் தொழில்நுட்பம்.",
        "sources": [
            "Ahananuru (Palai verses on panai groves)",
            "Tamil Nadu Palmyra Products Development Board Technical Notes",
            "Borassus flabellifer Sap Processing Ethnography"
        ],
        "content": "# Padaneer Seashell-Lime Inhibition, Open Iron Pan Boiling & Scum-Skimming Technology\n\nSweet palmyra sap (**Padaneer**, *பதநீர்*) tapped from the bruised inflorescences of *Borassus flabellifer* begins to ferment into toddy (*kallu*) within two to three hours in tropical heat. The Teri-country boilers of southern Tamil Nadu solved this with a precise alkaline chemistry and a fast, open-fire evaporation line:\n\n### 1. Seashell-Lime Coating of Tapping Pots (*சுண்ணாம்பு தடவுதல்*)\n- Cockle and clam shells (*கிளிஞ்சல்*) gathered from the Gulf of Mannar shore are kiln-burnt to quicklime and slaked with water into a white paste of **calcium hydroxide, Ca(OH)2**.\n- Before the evening climb, the climber smears a thin film of this lime inside each earthen tapping pot (*முட்டி / கலயம்*) tied below the sliced spadix.\n- The lime buffers the dripping sap at **pH 7.5 to 8.2**, suppressing *Saccharomyces* wild yeasts, *Zymomonas* bacteria and their **invertase** enzymes, so the sucrose survives intact overnight instead of souring.\n\n### 2. Palm-Fibre Sieving (*வடிகட்டுதல்*)\n- At dawn the pots are lowered and the sap is poured through sieves woven from palmyra petiole fibre (*பனை நார் சல்லடை*), removing bees, pollen, bark flakes and excess lime sediment.\n\n### 3. Open Iron-Pan Boiling (*கொப்பரைக் காய்ச்சல்*)\n- The filtered padaneer is charged into broad, shallow **cast-iron koparai** pans set over long earthen trench hearths fuelled by dried palm fronds, leaf-stalks and husks, the tree supplying its own fuel.\n- Vigorous rolling boil drives off roughly 85% of the water in three to four hours.\n\n### 4. Scum Skimming (*கசடு நீக்கல்*)\n- As the sap heats, lime-coagulated proteins, gums and colloidal impurities rise as a grey-brown froth (*அழுக்கு நுரை*).\n- Boilers lift this scum continuously using **perforated wooden ladles**, clarifying the syrup and preventing off-flavours and dark burnt specks in the finished karuppatti.\n"
    },
    {
        "slug": "technology-karuppatti-chirattai-molding-and-clay-pot-panang-kalkandu-slow-crystallization",
        "file": "technology-karuppatti-chirattai-molding-and-clay-pot-panang-kalkandu-slow-crystallization.md",
        "category": "technology",
        "name_en": "Karuppatti Chirattai Molding & Clay-Pot Panang-Kalkandu Slow Crystallization Technology",
        "name_ta": "கருப்பட்டி சிரட்டை அச்சுக் கட்டல் மற்றும் மண்பானைப் பனங்கற்கண்டு மெதுப் படிகமாக்கல் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "palai",
        "summary_en": "Twin finishing technology for boiled palmyra syrup: pouring super-saturated syrup at the soft-ball candy stage into halved polished coconut shells (chirattai) to set dark brown karuppatti jaggery blocks, or transferring unboiled clarified syrup into unglazed porous earthenware pots buried underground for 90 days to nucleate giant crystalline Panang-Kalkandu rock sugar clusters.",
        "summary_ta": "காய்ச்சிய பனம்பாகை மென்உருண்டை நிலையில் மெருகூட்டிய தேங்காய் சிரட்டை அச்சுகளில் ஊற்றி கருமை-பழுப்பு கருப்பட்டிக் கட்டிகளாக உறையவைத்தல், அல்லது தெளிந்த பாகைச் சுடப்படாத நுண்துளை மண்பானைகளில் நிரப்பி 90 நாட்கள் நிலத்தடியில் புதைத்து பெரிய பனங்கற்கண்டுப் படிகத் திரள்களை உருவாக்கும் தொழில்நுட்பம்.",
        "sources": [
            "Porunararruppadai (verses on sweet palm produce)",
            "Udangudi Karuppatti Geographical Indication Dossier",
            "Traditional Panang-Kalkandu Crystallization Field Studies"
        ],
        "content": "# Karuppatti Chirattai Molding & Clay-Pot Panang-Kalkandu Slow Crystallization Technology\n\nOnce padaneer has been boiled down in the koparai, Teri artisans divert the syrup into one of two very different finishing paths: rapid shell-molding into **karuppatti** blocks, or a slow, three-month subterranean crystallization into **panang-kalkandu** rock candy.\n\n### 1. Soft-Ball Stage Recognition (*பாகு பதம்*)\n- The boiler tests the syrup by dropping a thread into cold water: when it forms a soft, pliable ball (about **112-118 degrees C**, near 88-90 Brix), the pan is pulled from the fire.\n- The super-saturated mass is beaten briefly with wooden oars to introduce fine seed grains.\n\n### 2. Chirattai Half-Shell Molding (*சிரட்டை அச்சு*)\n- Halved coconut shells (*சிரட்டை*), scraped and polished smooth, are set in rows on damp sand.\n- Hot syrup is ladled into each shell. Within 20-30 minutes it sets into a hard, hemispherical **dark brown jaggery block** bearing the shell's curved impression, then is knocked out and dried in shade.\n\n### 3. Clay-Pot Panang-Kalkandu Crystallization (*மண்பானைப் பனங்கற்கண்டு*)\n- For rock sugar, clarified syrup is concentrated only partly, never to the molding stage, so that it stays a clear liquid below the labile zone.\n- It is poured into **unglazed porous earthenware pots** strung inside with palm-leaf ribs (*ஈர்க்கு*) as crystal seed lattices.\n- The pots are sealed and **buried underground for about 90 days**, where steady cool earth temperatures and slow moisture loss through the terracotta walls grow large amber sucrose crystals on the ribs.\n- At harvest the pot is broken open, the mother liquor (*பனங்கற்கண்டுப் பாகு*) drained, and the crystal clusters washed and sun-dried.\n"
    },
    {
        "slug": "artifact-udangudi-karuppatti-coconut-shell-blocks-and-crystalline-panang-kalkandu-clusters",
        "file": "artifact-udangudi-karuppatti-coconut-shell-blocks-and-crystalline-panang-kalkandu-clusters.md",
        "category": "artifact",
        "name_en": "Udangudi Karuppatti Coconut-Shell Blocks & Crystalline Panang-Kalkandu Clusters",
        "name_ta": "உடன்குடி சிரட்டைக் கருப்பட்டிக் கட்டிகள் மற்றும் படிகப் பனங்கற்கண்டுத் திரள்கள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "palai",
        "summary_en": "Finished palmyra sweeteners of the Teri coast: hemispherical dark-amber karuppatti jaggery blocks bearing circular coconut-shell impressions, and sparkling amber rhomboid sucrose crystals of panang-kalkandu harvested from terracotta ripening pots, prized across Tamil civilization as natural mineral-rich sweeteners.",
        "summary_ta": "தேங்காய் சிரட்டையின் வட்ட அச்சுத் தடம் பதிந்த அரைக்கோள கருமை-அம்பர் நிற உடன்குடி கருப்பட்டிக் கட்டிகள் மற்றும் சுடுமண் பானைகளில் விளைந்த மின்னும் அம்பர் நிற சாய்சதுரப் பனங்கற்கண்டுப் படிகங்கள்; தமிழர் நாகரிகத்தில் தாது உப்புச் செறிந்த இயற்கை இனிப்புகளாகப் போற்றப்பட்டவை.",
        "sources": [
            "Udangudi Panangkarupatti GI Registry (Geographical Indications Journal)",
            "Siddha Materia Medica (Gunapadam)",
            "Thoothukudi District Gazetteer"
        ],
        "content": "# Udangudi Karuppatti Coconut-Shell Blocks & Crystalline Panang-Kalkandu Clusters\n\nThe two signature products of the Teri palmyra country are instantly recognisable by shape, colour and texture:\n\n### 1. Udangudi Karuppatti Blocks (*உடன்குடி கருப்பட்டி*)\n- **Form**: Hemispherical domes 6-9 cm across and 100-250 g in weight, the flat top marking the syrup surface and the rounded base carrying the **circular coconut-shell impression** and faint fibre ridges of the chirattai mould.\n- **Colour & Fracture**: Deep dark-amber to near-black brown, with a dull matte crust and a glassy, crumbly fracture revealing fine crystalline grain.\n- **Flavour**: Smoky, mineral, mildly salty-sweet with notes of caramel and tamarind, owed to iron-pan boiling and the brackish Teri groundwater feeding the palms.\n- **Authenticity**: True Udangudi karuppatti contains no added cane sugar; adulterated blocks look glossier and dissolve too quickly.\n\n### 2. Panang-Kalkandu Crystal Clusters (*பனங்கற்கண்டு*)\n- **Form**: Translucent, **amber rhomboid sucrose crystals** 0.5-2 cm long, fused in irregular druses that often still enclose the palm-leaf ribs on which they grew in the terracotta ripening pots.\n- **Sparkle**: Facets catch light like topaz; the faint golden tint comes from trace polyphenols and minerals retained from the palm sap.\n- **Uses**: Dissolved in warm milk with pepper for coughs and sore throats, given to children and nursing mothers, and offered in temple prasadam.\n\n### 3. Cultural Value\n- Both forms circulated as gifts, dowry sweets, ritual offerings and trade commodities, valued above cane sugar as wholesome, mineral-rich sweeteners.\n"
    },
    {
        "slug": "artifact-heavy-cast-iron-boiling-koparai-wooden-stirring-oars-and-palm-leaf-kudai-baskets",
        "file": "artifact-heavy-cast-iron-boiling-koparai-wooden-stirring-oars-and-palm-leaf-kudai-baskets.md",
        "category": "artifact",
        "name_en": "Heavy Cast-Iron Boiling Koparai, Wooden Stirring Oars & Palm-Leaf Kudai Baskets",
        "name_ta": "கனத்த வார்ப்பிரும்புக் கொப்பரை, மரத் துடுப்புகள் மற்றும் பனை ஓலைக் கூடைகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "palai",
        "summary_en": "Boiling-yard equipment of the palmyra jaggery makers: massive 200-litre wrought-iron and cast-iron koparai pans mounted over long flue hearths, broad teak stirring oars (thuduppu) used to prevent caramel scorching, and woven palm-frond baskets (kotti / kudai) used to package jaggery for maritime export.",
        "summary_ta": "நீண்ட புகைபோக்கி அடுப்புகளின் மேல் அமர்த்தப்பட்ட 200 லிட்டர் கொள்ளளவு கொண்ட கனத்த தேனிரும்பு மற்றும் வார்ப்பிரும்புக் கொப்பரைகள், கேரமல் கருகாமல் தடுக்கக் கிண்டும் அகலமான தேக்கு மரத் துடுப்புகள், கடல்வழி ஏற்றுமதிக்காகக் கருப்பட்டியைக் கட்டும் பனை ஓலைக் கொட்டான் / கூடைகள்.",
        "sources": [
            "Palmyra Jaggery Boiling-Yard Ethnoarchaeology Surveys",
            "Kulasekharapattinam Port Trade Records",
            "Tamil Nadu Khadi and Village Industries Board Reports"
        ],
        "content": "# Heavy Cast-Iron Boiling Koparai, Wooden Stirring Oars & Palm-Leaf Kudai Baskets\n\nThe palmyra boiling yard (*கருப்பட்டிக் காய்ச்சும் கொட்டகை*) is organised around three key tools:\n\n### 1. The Koparai Boiling Pan (*கொப்பரை*)\n- **Scale**: Massive shallow pans of hammered wrought iron or cast iron, 1-1.5 m across and holding up to **200 litres** of padaneer, with heavy ring handles for lifting off the fire by two men.\n- **Hearth**: Mounted over a long earthen **flue hearth** (*நீள் அடுப்பு*) dug into the sand, with the firebox at one end and a chimney at the other, so palm-frond flames sweep under a row of pans.\n- **Function**: Iron's thermal mass gives an even rolling boil and leaches trace dietary iron into the syrup, part of karuppatti's dark colour and mineral value.\n\n### 2. Teak Stirring Oars (*துடுப்பு*)\n- Broad, paddle-shaped oars of seasoned teak or palmyra heartwood, 1.2-1.5 m long.\n- As the syrup thickens, the boiler sweeps the pan floor continuously so the viscous mass never sticks and **scorches into bitter caramel**. The same oar beats the syrup at the setting stage to start graining.\n\n### 3. Palm-Leaf Kotti & Kudai Baskets (*கொட்டான் / குடை*)\n- Square and conical baskets plaited from young palmyra leaf strips, often double-walled and lined with dry leaves.\n- Karuppatti blocks are packed in layers, the breathable weave absorbing humidity and protecting the hygroscopic jaggery from sweating and mould on long **maritime export voyages** from Kulasekharapattinam.\n- Packed baskets also served as standard trade units for weighing and taxing.\n"
    },
    {
        "slug": "concept-sucrose-inversion-prevention-by-calcium-hydroxide-and-caramelization-kinetics",
        "file": "concept-sucrose-inversion-prevention-by-calcium-hydroxide-and-caramelization-kinetics.md",
        "category": "concept",
        "name_en": "Sucrose Inversion Prevention by Calcium Hydroxide & Caramelization Kinetics",
        "name_ta": "கால்சியம் ஹைட்ராக்சைடு சுக்ரோஸ் சிதைவுத் தடுப்பு மற்றும் கேரமல் வேதியியல் இயக்கவியல்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "palai",
        "summary_en": "Alkaline stabilization of the fragile alpha-1,2-glycosidic bond of sucrose against enzymatic and acid-catalysed hydrolysis into glucose and fructose, coupled with thermal Maillard reactions between trace amino acids and reducing sugars at 115-120 degrees C that generate complex maltol and furanone flavour notes in palm jaggery.",
        "summary_ta": "சுக்ரோஸின் மென்மையான ஆல்ஃபா-1,2-கிளைகோசிடிக் பிணைப்பை நொதி மற்றும் அமிலத்தால் குளுக்கோஸ், ஃப்ருக்டோஸாகச் சிதைவதிலிருந்து காரத்தன்மை மூலம் காத்தல்; 115-120 பாகை செல்சியஸில் அமினோ அமிலங்களும் ஒடுக்கும் சர்க்கரைகளும் இணையும் மையார்ட் வினையால் மால்டால் மற்றும் ஃபுரனோன் சுவை மணங்கள் உருவாகும் வேதியியல்.",
        "sources": [
            "Food Chemistry: Non-Centrifugal Sugar Studies",
            "Journal of Agricultural and Food Chemistry (Maillard Flavour Chemistry)",
            "Palmyra Sap Preservation Research"
        ],
        "content": "# Sucrose Inversion Prevention by Calcium Hydroxide & Caramelization Kinetics\n\nThe success of palm jaggery depends on two opposing chemical goals: keep sucrose intact while the sap waits, then deliberately brown a small fraction of it during boiling.\n\n### 1. The Fragile Glycosidic Bond\n- Sucrose links glucose and fructose through an **alpha-1,2-glycosidic bond** between their anomeric carbons. This bond is easily cleaved by **invertase** (beta-fructofuranosidase) from yeasts and bacteria, and by acid catalysis as fermentation drops the pH.\n- The resulting **invert sugar** (glucose + fructose) is hygroscopic, will not crystallize, and yields sticky, runny jaggery that never sets.\n\n### 2. Alkaline Stabilization by Calcium Hydroxide\n- Slaked seashell lime raises sap pH to **7.5-8.2**. Invertase activity collapses away from its acidic optimum (pH 4.5-5.5), and acid-catalysed hydrolysis is halted.\n- Calcium ions also precipitate phosphates, proteins and gums, which rise as scum and clarify the syrup.\n- Excess lime is avoided: too high a pH darkens the sugar by alkaline degradation and gives a bitter, soapy taste.\n\n### 3. Maillard & Caramelization Kinetics at 115-120 degrees C\n- As water leaves the syrup, temperature climbs to **115-120 degrees C**. Trace amino acids react with the small pool of reducing sugars (**Maillard reaction**), forming Amadori products and brown melanoidin pigments.\n- Further heating fragments sugars into **maltol**, **furanones** (such as furaneol) and hydroxymethylfurfural, giving karuppatti its caramel, toffee and smoky aroma.\n- Reaction rates roughly double with every 10 degrees C, so constant stirring and fast finishing prevent over-browning into burnt bitterness.\n"
    },
    {
        "slug": "concept-polyphenolic-antioxidant-dense-mineral-matrix-and-low-glycemic-nutritional-biochemistry",
        "file": "concept-polyphenolic-antioxidant-dense-mineral-matrix-and-low-glycemic-nutritional-biochemistry.md",
        "category": "concept",
        "name_en": "Polyphenolic Antioxidant-Dense Mineral Matrix & Low-Glycemic Nutritional Biochemistry",
        "name_ta": "பாலிபினால் ஆக்ஸிஜனேற்றத் தடுப்பு, தாது உப்பு கட்டமைப்பு மற்றும் குறைந்த கிளைசெமிக் ஊட்டச்சத்து வேதியியல்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "palai",
        "summary_en": "Nutritional biochemistry of unrefined palm jaggery: high retention of iron (5-11 mg/100g), potassium (about 1000 mg/100g), magnesium and polyphenols that slow intestinal glucose absorption, yielding a low glycemic index (GI 35-42) compared with refined cane sugar (GI 68), while supporting maternal postpartum hemoglobin synthesis.",
        "summary_ta": "சுத்திகரிக்கப்படாத பனை வெல்லத்தில் இரும்புச்சத்து (100 கிராமுக்கு 5-11 மி.கி), பொட்டாசியம் (சுமார் 1000 மி.கி), மெக்னீசியம் மற்றும் பாலிபினால்கள் நிறைந்து, குடலில் குளுக்கோஸ் உறிஞ்சுதலை மெதுவாக்கி, வெள்ளைச் சர்க்கரையின் (GI 68) ஒப்பிடுகையில் குறைந்த கிளைசெமிக் குறியீடு (GI 35-42) அளித்தல்; பிரசவத்திற்குப் பின் தாய்மார்களின் ஹீமோகுளோபின் உற்பத்திக்கு உதவும் ஊட்டச்சத்து வேதியியல்.",
        "sources": [
            "Indian Journal of Nutrition and Dietetics (Palm Jaggery Composition)",
            "Siddha Materia Medica (Gunapadam)",
            "National Institute of Nutrition Food Composition Tables"
        ],
        "content": "# Polyphenolic Antioxidant-Dense Mineral Matrix & Low-Glycemic Nutritional Biochemistry\n\nBecause karuppatti is a **non-centrifugal sugar**, nothing is spun off or bleached: the minerals, phenolics and proteins of the palm sap stay locked into the final block.\n\n### 1. Mineral Matrix (per 100 g, typical ranges)\n- **Iron**: 5-11 mg, much of it leached from iron koparai pans and native to the sap, against near zero in white sugar.\n- **Potassium**: about 1000 mg; **Magnesium**: 80-120 mg; **Calcium**: 80-200 mg (partly from the seashell lime); plus phosphorus, zinc and copper.\n- Total ash of 2-4% gives the faintly salty, mineral taste of Teri jaggery.\n\n### 2. Polyphenolic Antioxidants\n- Phenolic acids (gallic, ferulic, p-coumaric), flavonoids and Maillard melanoidins give measurable radical-scavenging activity in DPPH and FRAP assays, many times higher than refined sugar.\n- These compounds partially inhibit intestinal **alpha-glucosidase** and **alpha-amylase**, slowing the release and absorption of glucose.\n\n### 3. Low Glycemic Response\n- Reported glycemic index for palm jaggery falls around **GI 35-42**, versus about **GI 68** for refined cane sugar, reflecting the polyphenol-mineral matrix and slower sucrose digestion.\n- It is still a concentrated sugar: the benefit is a gentler blood glucose curve, not a licence for unlimited use by diabetics.\n\n### 4. Maternal & Siddha Nutrition\n- Tamil households give karuppatti with dry ginger, garlic and sesame (*கருப்பட்டி லேகியம்*) to new mothers, supplying absorbable iron for **postpartum hemoglobin synthesis** and recovery from blood loss.\n- Siddha texts class it as warming, blood-building and gentle on digestion.\n"
    },
    {
        "slug": "concept-supersaturated-pan-cooling-nucleation-and-crystal-lattice-growth-in-porous-earthenware",
        "file": "concept-supersaturated-pan-cooling-nucleation-and-crystal-lattice-growth-in-porous-earthenware.md",
        "category": "concept",
        "name_en": "Supersaturated Pan-Cooling Nucleation & Crystal Lattice Growth in Porous Earthenware",
        "name_ta": "மீநிறைவுக் கரைசலின் குளிர்தல் கருவாக்கம் மற்றும் நுண்துளை மண்பானைப் படிக வளர்ச்சி",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "palai",
        "summary_en": "Crystallization physics of panang-kalkandu: slow thermodynamic cooling in subterranean earthenware pots where capillary evaporation through micro-porous terracotta walls induces uniform metastable supersaturation, fostering steady monoclinic sucrose crystal growth along palm-leaf rib seed lattices over three months without secondary nucleation.",
        "summary_ta": "நிலத்தடியில் புதைக்கப்பட்ட மண்பானைகளில் மெதுவான வெப்பக் குளிர்வு; நுண்துளை சுடுமண் சுவர்களின் வழியே நுண்குழாய் ஆவியாதலால் சீரான நிலைப்புறு மீநிறைவு உருவாகி, மூன்று மாதங்களில் இரண்டாம் நிலைக் கருவாக்கம் இன்றி பனை ஈர்க்குகளின் மேல் ஒற்றைச்சாய்வு சுக்ரோஸ் படிகங்கள் சீராக வளரும் இயற்பியல்.",
        "sources": [
            "Crystal Growth & Design (Sucrose Crystallization Kinetics)",
            "Mullin, Crystallization (Metastable Zone Theory)",
            "Traditional Panang-Kalkandu Crystallization Field Studies"
        ],
        "content": "# Supersaturated Pan-Cooling Nucleation & Crystal Lattice Growth in Porous Earthenware\n\nWhy does a karuppatti block set as fine-grained brown solid in minutes, while the same syrup in a buried clay pot grows centimetre-sized clear crystals? The answer lies in where the syrup sits relative to its **supersaturation zones**.\n\n### 1. Labile vs Metastable Supersaturation\n- In the **labile zone**, sucrose concentration is so far above saturation that countless nuclei form spontaneously. Fast pan-cooling and beating of molding syrup push it there, giving many tiny crystals bound in amorphous glass: karuppatti.\n- In the **metastable zone**, supersaturation is mild. New nuclei rarely form, but existing crystal surfaces keep growing. Panang-kalkandu syrup is deliberately kept here.\n\n### 2. Capillary Evaporation Through Porous Terracotta\n- Unglazed earthenware has micro-pores of a few micrometres. Water wicks outward through the walls and evaporates at the outer surface, removing solvent **slowly and uniformly**.\n- Buried underground, the pot sits at a near-constant cool soil temperature, avoiding daily heat swings that would dissolve and re-nucleate crystals.\n- The result is a gentle, steady supersaturation that stays inside the metastable band for weeks.\n\n### 3. Seeded Lattice Growth on Palm-Leaf Ribs\n- Palm-leaf ribs (*ஈர்க்கு*) strung through the pot provide rough heterogeneous nucleation sites. Sucrose molecules deposit layer by layer onto these seeds in the **monoclinic (P2_1) lattice** of sucrose, building faceted, rhomboid-looking crystals.\n- Because supersaturation never spikes, **secondary nucleation** is suppressed: few new crystals start, so the existing ones grow large over **about 90 days**.\n- Impurities such as polyphenols are partly excluded from the growing lattice, which is why kalkandu is paler and clearer than karuppatti.\n"
    },
    {
        "slug": "institution-teri-sand-dune-nadar-palm-tappers-guilds-and-coastal-karuppatti-mercantile-trusts",
        "file": "institution-teri-sand-dune-nadar-palm-tappers-guilds-and-coastal-karuppatti-mercantile-trusts.md",
        "category": "institution",
        "name_en": "Teri Sand-Dune Palm-Tappers Guilds & Coastal Karuppatti Mercantile Trusts",
        "name_ta": "தேரி மணல்மேட்டுப் பனைத் தொழிலாளர் கூட்டமைப்புகள் மற்றும் கடற்கரைக் கருப்பட்டி வணிகக் குழுக்கள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "palai",
        "summary_en": "Hereditary guilds of palm climbers and boiler collectives (Panaiyerikal / Sanar) inhabiting the red Teri sand dunes of southern Tirunelveli and Thoothukudi, integrated with coastal mercantile associations exporting palm sugar via Kulasekharapatnam to Ceylon, Malacca and Arabia.",
        "summary_ta": "தென் திருநெல்வேலி மற்றும் தூத்துக்குடியின் செந்தேரி மணல்மேடுகளில் வாழ்ந்த பனையேறிகள் / சாணார் எனும் பரம்பரைப் பனையேறும் மற்றும் காய்ச்சும் கூட்டமைப்புகள்; குலசேகரப்பட்டினம் துறைமுகம் வழியாக இலங்கை, மலாக்கா மற்றும் அரேபியாவுக்குப் பனைவெல்லம் ஏற்றுமதி செய்த கடற்கரை வணிகக் குழுக்கள்.",
        "sources": [
            "Thoothukudi and Tirunelveli District Gazetteers",
            "Robert Caldwell, The Tinnevelly Shanars (1849)",
            "Kulasekharapattinam Port Trade Records"
        ],
        "content": "# Teri Sand-Dune Palm-Tappers Guilds & Coastal Karuppatti Mercantile Trusts\n\nThe karuppatti economy rested on two linked institutions: the climbing-and-boiling communities of the dunes and the merchant bodies of the coast.\n\n### 1. Panaiyerikal / Sanar Climber Guilds (*பனையேறிகள்*)\n- Hereditary communities of palm climbers settled across the **red Teri sand dunes** of southern Tirunelveli and Thoothukudi, where few crops other than palmyra could thrive.\n- A climber ascended 30-50 palms twice daily using a waist loop (*தளை*) and foot ring, slicing spadices and swapping lime-coated pots.\n- Groves were held by families or leased by season; customary rules fixed shares between grove owner, climber and boiler, and set the tapping calendar from roughly February to July.\n\n### 2. Boiler Collectives (*காய்ச்சும் குழுக்கள்*)\n- Women and elders of the household usually ran the boiling yards, sharing hearths, koparai pans and fuel between neighbouring families.\n- Collectives pooled their karuppatti into standard baskets for sale, building a reputation for consistent village quality.\n\n### 3. Coastal Karuppatti Mercantile Trusts\n- Merchant associations at weekly markets (*பேட்டை*) bought jaggery from the dunes, graded it and shipped it from **Kulasekharapatnam**, Tuticorin and Kayalpatnam.\n- Cargoes reached **Ceylon**, **Malacca** and the **Arabian** ports; jaggery also fed arrack distilleries and lime-mortar construction overseas.\n- Many trading towns levied a small voluntary cess (*மகிமை*) on each bag of palm sugar to fund schools, wells, rest houses and temples, building strong community institutions.\n"
    },
    {
        "slug": "place-udangudi-ancient-teri-panai-karuppatti-and-panang-kalkandu-haven",
        "file": "place-udangudi-ancient-teri-panai-karuppatti-and-panang-kalkandu-haven.md",
        "category": "place",
        "name_en": "Udangudi: Ancient Teri Red Sand Dune Panai Karuppatti & Panang-Kalkandu Haven",
        "name_ta": "உடன்குடி - பண்டைய தேரி செம்மணல் பனைக் கருப்பட்டி மற்றும் பனங்கற்கண்டுத் தளம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "palai",
        "summary_en": "The red sand dune (Teri) country of southern Tamil Nadu around Udangudi in Thoothukudi district, renowned for GI-tagged Udangudi Karuppatti, mineral-dense groundwater feeding millions of Borassus flabellifer palms, and subterranean clay-pot rock candy crystallization yards.",
        "summary_ta": "தூத்துக்குடி மாவட்டம் உடன்குடியைச் சுற்றிய தென் தமிழகத்தின் செந்தேரி மணல்மேட்டு நிலம்; புவிசார் குறியீடு பெற்ற உடன்குடி கருப்பட்டி, கோடிக்கணக்கான பனை மரங்களை வளர்க்கும் தாது உப்பு மிக்க நிலத்தடி நீர் மற்றும் நிலத்தடி மண்பானைப் பனங்கற்கண்டு படிகமாக்கும் தளங்களுக்குப் புகழ்பெற்ற இடம்.",
        "sources": [
            "Udangudi Panangkarupatti GI Registry (Geographical Indications Journal)",
            "Thoothukudi District Gazetteer",
            "Geological Survey of India: Teri Red Sand Formations"
        ],
        "content": "# Udangudi: Ancient Teri Red Sand Dune Panai Karuppatti & Panang-Kalkandu Haven\n\nCentred at `lat 8.4350, lng 78.0260` in Thoothukudi district, a few kilometres inland from the Gulf of Mannar coast near Tiruchendur and Kulasekharapatnam, **Udangudi** is the heart of the world's most celebrated palmyra jaggery country.\n\n### 1. The Teri Red Sand Dunes (*தேரி*)\n- The landscape is formed of **Teri**: ancient, iron-oxide-stained **red sand dunes** that rise in rolling ridges behind the coast. Their colour comes from weathered ilmenite and garnet-bearing sands coated in iron oxide.\n- The dry, sandy, sparsely vegetated terrain fits the classical *Palai* (arid) landscape, yet it is ideal for *Borassus flabellifer*, whose deep roots tap groundwater far below the dunes.\n\n### 2. Mineral-Dense Groundwater & Palm Forests\n- Rain percolates through the dunes into shallow aquifers rich in dissolved minerals. Palms drawing this water produce sap with a distinctive mineral and faintly saline profile.\n- Millions of palmyra trees stand across the Tiruchendur, Sattankulam and Udangudi blocks, many over a century old.\n\n### 3. GI-Tagged Udangudi Karuppatti\n- **Udangudi Panangkarupatti** holds a **Geographical Indication** tag for its taste, texture and hand-processing, made only from padaneer boiled in iron pans with no added sugar.\n\n### 4. Kalkandu Crystallization Yards\n- Village yards keep rows of **buried earthenware pots** where clarified syrup ripens for about three months into panang-kalkandu, a craft maintained by a handful of families.\n"
    },
    {
        "slug": "text-sangam-and-medieval-pandya-epigraphs-on-panai-padaneer-and-karuppatti-tributes",
        "file": "text-sangam-and-medieval-pandya-epigraphs-on-panai-padaneer-and-karuppatti-tributes.md",
        "category": "text",
        "name_en": "Sangam & Medieval Pandya Epigraphs on Panai, Padaneer & Karuppatti Tributes",
        "name_ta": "சங்க இலக்கியம் மற்றும் இடைக்காலப் பாண்டியக் கல்வெட்டுகளில் பனை, பதநீர் மற்றும் கருப்பட்டி இறை",
        "era": "Sangam Era to Medieval Era",
        "year_start": -300,
        "year_end": 1300,
        "thinai": "palai",
        "summary_en": "Sangam verses in Ahananuru and Kalithogai describing palmyra groves along desert sands, alongside medieval Pandya inscriptions at Tiruchendur and Tenkasi recording royal assessments and temple endowments of palm jaggery (panai-chira / karuppatti-kalan).",
        "summary_ta": "அகநானூறு மற்றும் கலித்தொகைப் பாடல்களில் பாலை மணல்வெளிகளில் நிற்கும் பனந்தோப்புகள் பற்றிய விவரிப்புகள்; திருச்செந்தூர் மற்றும் தென்காசி பாண்டியக் கல்வெட்டுகளில் பதிவான பனை வரி மற்றும் கோயில்களுக்கு அளிக்கப்பட்ட கருப்பட்டிக் கொடைகள்.",
        "sources": [
            "Ahananuru (Palai verses)",
            "Kalithogai (Palai Kali)",
            "South Indian Inscriptions (Pandya series: Tiruchendur and Tenkasi)"
        ],
        "content": "# Sangam & Medieval Pandya Epigraphs on Panai, Padaneer & Karuppatti Tributes\n\nThe palmyra (*பனை*) is among the oldest recorded trees in Tamil literature and inscriptions, appearing first as a poetic emblem of the arid tract and later as a taxed and endowed economic asset.\n\n### 1. Sangam Poetry: Palmyras of the Palai Tract\n- In **Ahananuru** and the **Palai Kali** section of **Kalithogai**, tall black-trunked palmyras stand along scorched desert sands and wayside paths, their rustling dry fronds and sparse shade marking the harsh journey of the hero who leaves his beloved.\n- The palm's fan leaves, nuts (*நுங்கு*) and sweet sap are mentioned as relief for weary travellers, and the palmyra flower (*போந்தை*) was the emblem garland of the Chera kings.\n\n### 2. Medieval Pandya Inscriptions: Assessments & Tributes\n- Pandya-era inscriptions at **Tiruchendur** (Subrahmanya temple) and **Tenkasi** (Kasi Viswanathar temple) and surrounding villages list palm-related dues, including levies on climbers and trees (*panai-chira*) and fixed measures of jaggery (*karuppatti-kalan*).\n- Endowment records assign palm groves to temples so that their sap and jaggery would supply daily sweet offerings (*நைவேத்தியம்*), festival rations and lamp-oil exchange.\n\n### 3. Historical Significance\n- Together the poems and epigraphs show a continuous line from ecological description to fiscal organisation: the palmyra moved from landscape symbol to a measured, taxed commodity that underwrote temples and royal revenues in the far south.\n"
    }
]

EDGES = [
    [
        "technology-padaneer-seashell-lime-inhibition-open-iron-pan-boiling-and-scum-skimming",
        "explained_by",
        "concept-sucrose-inversion-prevention-by-calcium-hydroxide-and-caramelization-kinetics",
        "material_culture",
        "Sangam Era to Modern Era",
        "Seashell-lime coating halts invertase inversion, and open-pan boiling drives Maillard caramel flavour",
        "Food Chemistry"
    ],
    [
        "technology-padaneer-seashell-lime-inhibition-open-iron-pan-boiling-and-scum-skimming",
        "utilizes",
        "artifact-heavy-cast-iron-boiling-koparai-wooden-stirring-oars-and-palm-leaf-kudai-baskets",
        "material_culture",
        "Sangam Era to Modern Era",
        "Padaneer is boiled in cast-iron koparai pans over flue hearths and stirred with teak oars",
        "Ethnoarchaeology"
    ],
    [
        "technology-padaneer-seashell-lime-inhibition-open-iron-pan-boiling-and-scum-skimming",
        "feeds_into",
        "technology-karuppatti-chirattai-molding-and-clay-pot-panang-kalkandu-slow-crystallization",
        "material_culture",
        "Sangam Era to Modern Era",
        "Clarified, concentrated syrup from the koparai is molded in chirattai shells or crystallized in clay pots",
        "Craft Observation"
    ],
    [
        "technology-karuppatti-chirattai-molding-and-clay-pot-panang-kalkandu-slow-crystallization",
        "produces",
        "artifact-udangudi-karuppatti-coconut-shell-blocks-and-crystalline-panang-kalkandu-clusters",
        "material_culture",
        "Sangam Era to Modern Era",
        "Shell molding yields hemispherical karuppatti blocks and buried pots yield panang-kalkandu clusters",
        "Craft Observation"
    ],
    [
        "technology-karuppatti-chirattai-molding-and-clay-pot-panang-kalkandu-slow-crystallization",
        "derives_from",
        "concept-supersaturated-pan-cooling-nucleation-and-crystal-lattice-growth-in-porous-earthenware",
        "material_culture",
        "Sangam Era to Modern Era",
        "Rock candy growth relies on metastable supersaturation and capillary evaporation through porous terracotta",
        "Crystallization Physics"
    ],
    [
        "artifact-udangudi-karuppatti-coconut-shell-blocks-and-crystalline-panang-kalkandu-clusters",
        "embodies",
        "concept-polyphenolic-antioxidant-dense-mineral-matrix-and-low-glycemic-nutritional-biochemistry",
        "material_culture",
        "Sangam Era to Modern Era",
        "Unrefined karuppatti retains iron, potassium and polyphenols that lower its glycemic index",
        "Nutritional Analysis"
    ],
    [
        "institution-teri-sand-dune-nadar-palm-tappers-guilds-and-coastal-karuppatti-mercantile-trusts",
        "administers",
        "technology-padaneer-seashell-lime-inhibition-open-iron-pan-boiling-and-scum-skimming",
        "material_culture",
        "Sangam Era to Modern Era",
        "Hereditary climber guilds and boiler collectives organized tapping, liming and boiling",
        "Ethnographic Records"
    ],
    [
        "institution-teri-sand-dune-nadar-palm-tappers-guilds-and-coastal-karuppatti-mercantile-trusts",
        "operates_in",
        "place-udangudi-ancient-teri-panai-karuppatti-and-panang-kalkandu-haven",
        "material_culture",
        "Sangam Era to Modern Era",
        "Palm tapper guilds and karuppatti merchants worked across the Udangudi Teri dune country",
        "Historical Geography"
    ],
    [
        "place-udangudi-ancient-teri-panai-karuppatti-and-panang-kalkandu-haven",
        "cultivates",
        "artifact-udangudi-karuppatti-coconut-shell-blocks-and-crystalline-panang-kalkandu-clusters",
        "material_culture",
        "Sangam Era to Modern Era",
        "Mineral-rich Teri groundwater palms supply the sap for GI-tagged Udangudi karuppatti and kalkandu",
        "Geographical Survey"
    ],
    [
        "text-sangam-and-medieval-pandya-epigraphs-on-panai-padaneer-and-karuppatti-tributes",
        "documents",
        "institution-teri-sand-dune-nadar-palm-tappers-guilds-and-coastal-karuppatti-mercantile-trusts",
        "material_culture",
        "Sangam Era to Medieval Era",
        "Sangam verses and Pandya epigraphs record palm groves, climber levies and karuppatti temple endowments",
        "Epigraphical Records"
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
