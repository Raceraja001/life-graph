#!/usr/bin/env python3
"""
Harvester: Batch 69 Corpus 3 - Kollamcode Nutmeg & Mace Spicery & Riverine Agroforestry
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
        "slug": "technology-dioecious-nutmeg-orchard-husbandry-and-riverine-microclimatic-shading",
        "file": "technology-dioecious-nutmeg-orchard-husbandry-and-riverine-microclimatic-shading.md",
        "category": "technology",
        "name_en": "Dioecious Nutmeg Orchard Husbandry & Riverine Microclimatic Shading Technology",
        "name_ta": "இருபால் ஜாதிக்காய் தோட்ட வேளாண்மை மற்றும் ஆற்றுப்படுகை நிழல் மேலாண்மைத் தொழில்நுட்பம்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "Cultivation of the evergreen dioecious nutmeg tree (Myristica fragrans) in high-humidity river valleys of the southern Western Ghats: planting grafted or sex-identified seedlings with a balanced ratio of one male pollinator tree to eight female bearing trees (1:8), intercropping the young nutmeg beneath the filtered canopy of areca and coconut palms for microclimatic shading, providing continuous rich alluvial moisture through riverside channels and mulch, and harvesting the dehisced yellow-peach fruits only when the fleshy pericarp splits open to reveal the shiny nut wrapped in its scarlet-webbed aril.",
        "summary_ta": "தென் மேற்குத் தொடர்ச்சி மலையின் அதிக ஈரப்பதம் கொண்ட ஆற்றுப் பள்ளத்தாக்குகளில் பசுமைமாறா இருபால் ஜாதிக்காய் மரத்தை (மிரிஸ்டிகா ஃப்ராக்ரன்ஸ்) வளர்த்தல்: ஒரு ஆண் மரத்துக்கு எட்டுப் பெண் மரங்கள் (1:8) என்ற சமநிலை விகிதத்தில் ஒட்டுக் கன்றுகளை நட்டு, பாக்கு, தென்னை மரங்களின் நிழல் விதானத்தின் கீழ் ஊடுபயிராக வளர்த்து, ஆற்று வண்டல் ஈரத்தைத் தொடர்ந்து வழங்கி, மஞ்சள்-பீச் நிறப் பழத்தோல் பிளந்து செந்நிற வலைப் பின்னல் கொண்ட கொட்டை தெரியும்போது அறுவடை செய்யும் தொழில்நுட்பம்.",
        "sources": [
            "Indian Institute of Spices Research (ICAR-IISR), Nutmeg Cultivation Practices",
            "Kerala Agricultural University, Package of Practices for Spices",
            "Oral Testimony of Kollamcode Nutmeg Growers"
        ],
        "content": "# Dioecious Nutmeg Orchard Husbandry & Riverine Microclimatic Shading Technology\n\nThe nutmeg tree (**ஜாதிக்காய்**, *Myristica fragrans*) is an evergreen of the humid tropics. In the river valleys around **Kollamcode** at the southern tip of the Western Ghats it is grown in shaded home gardens rather than open fields.\n\n### 1. Male and Female Trees (*ஆண் மரம், பெண் மரம்*)\n- Nutmeg is **dioecious**: male and female flowers grow on separate trees, and the sex of a seedling cannot be told until it flowers in the fifth to seventh year.\n- Growers therefore plant **grafted** or sex-identified seedlings and keep about **one male tree to eight female trees (1:8)**, enough to pollinate the orchard without wasting space on barren trees.\n\n### 2. Shade Under Palms (*நிழல் மேலாண்மை*)\n- Young nutmeg scorches in full sun. It is **intercropped beneath areca and coconut palms**, whose filtered canopy keeps leaf temperatures low and the air moist.\n- Riverside channels, leaf mulch and the alluvial water table keep the root zone **continuously moist** through the dry months.\n\n### 3. Harvesting the Split Fruit (*பழம் பிளத்தல்*)\n- The fruit ripens about nine months after flowering into a **yellow-peach** drupe like an apricot.\n- It is picked only when the fleshy **pericarp splits open** (dehisces) to show the glossy brown nut wrapped in a **scarlet web of aril**, which becomes mace.\n"
    },
    {
        "slug": "technology-scarlet-aril-mace-peeling-flattening-and-sun-curing-technology",
        "file": "technology-scarlet-aril-mace-peeling-flattening-and-sun-curing-technology.md",
        "category": "technology",
        "name_en": "Scarlet-Aril Mace Peeling, Flattening & Sun-Curing Technology",
        "name_ta": "செந்நிற ஜாதிபத்திரி பிரித்தெடுத்தல், தட்டையாக்கல் மற்றும் வெயில் பதனத் தொழில்நுட்பம்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "Post-harvest processing of nutmeg and mace: delicately detaching the laciniate scarlet aril (jathipathri, mace) from the inner woody shell by hand without tearing its lacy network, flattening the mace blades between wooden boards, shade-and-sun curing them for 10-15 days until they turn brittle and amber-yellow, and separately drying the hard brown nutmeg seeds in their shells until the kernel shrinks and rattles loosely inside, the sound that confirms complete curing.",
        "summary_ta": "ஜாதிக்காய், ஜாதிபத்திரி அறுவடைக்குப் பிந்தைய பதப்படுத்தல்: கொட்டையின் கடின ஓட்டிலிருந்து வலைப் பின்னலான செந்நிற ஜாதிபத்திரியைக் கிழியாமல் கையால் மெதுவாகப் பிரித்து, மரப் பலகைகளுக்கு இடையே தட்டையாக அழுத்தி, 10-15 நாட்கள் நிழலிலும் வெயிலிலும் மாறி மாறி உலர்த்தி மொறுமொறுப்பான பொன்-மஞ்சள் நிறமாக்கி, கடினமான பழுப்பு ஜாதிக்காய் விதைகளை உள்ளே பருப்பு கலகலவென ஒலிக்கும் வரை உலர்த்தும் தொழில்நுட்பம்.",
        "sources": [
            "Spices Board of India, Post-Harvest Handling of Nutmeg and Mace",
            "ICAR-IISR Technical Bulletin on Nutmeg Processing",
            "Oral Testimony of Kanyakumari Spice Curers"
        ],
        "content": "# Scarlet-Aril Mace Peeling, Flattening & Sun-Curing Technology\n\nEach split nutmeg fruit gives two spices: the **seed** (jathikkai) and the **aril** around it (**ஜாதிபத்திரி**, *jathipathri*, mace).\n\n### 1. Peeling the Aril (*பத்திரி பிரித்தல்*)\n- The **laciniate scarlet aril** grips the thin woody shell like a net. Workers lift it off **by hand**, easing it from the base so the lacy network stays in one or two pieces. Torn mace sells as lower-grade broken mace.\n\n### 2. Flattening (*தட்டையாக்கல்*)\n- The fresh crimson blades are pressed **flat between wooden boards** or by hand so they dry evenly and pack compactly.\n\n### 3. Curing the Mace (*பதனம்*)\n- The mace is cured in alternating **shade and sun for 10-15 days**. The scarlet fades to a brittle **amber-yellow / golden-orange**. Too much sun bleaches it and too little leaves it mouldy.\n\n### 4. Drying the Nut (*கொட்டை உலர்த்தல்*)\n- The nuts in their shells are dried slowly for several weeks. As the kernel loses water it shrinks from the shell, and when shaken it **rattles loosely**. That rattle tells the grower the nut is fully cured and ready for cracking.\n"
    },
    {
        "slug": "artifact-perforated-drying-trays-seed-cracking-hammers-and-woven-nutmeg-hampers",
        "file": "artifact-perforated-drying-trays-seed-cracking-hammers-and-woven-nutmeg-hampers.md",
        "category": "artifact",
        "name_en": "Perforated Drying Trays, Seed-Cracking Hammers & Woven Nutmeg Hampers",
        "name_ta": "துளையிடப்பட்ட உலர்த்தும் தட்டுகள், கொட்டை உடைக்கும் சுத்தியல்கள் மற்றும் பனை நார் கூடைகள்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "Traditional nutmeg processing implements of Kanyakumari spice homesteads: raised bamboo-slat perforated drying beds and trays that let air circulate beneath the curing nuts and mace, small wooden mallets and seed-cracking hammers used to gently crack the hard outer testa shell without bruising the oval volatile kernel inside, and porous woven palm-leaf hampers (kottan) lined with aromatic dry leaves for storing and transporting the spice to coastal markets.",
        "summary_ta": "கன்னியாகுமரி நறுமணத் தோட்ட வீடுகளின் பாரம்பரிய ஜாதிக்காய் பதப்படுத்தும் கருவிகள்: உலரும் கொட்டைகளுக்கும் பத்திரிக்கும் அடியில் காற்றோட்டம் தரும் உயர்த்தப்பட்ட மூங்கில் சட்டத் துளைத் தட்டுகள், உள்ளிருக்கும் நீள்வட்ட நறுமணப் பருப்பைச் சேதப்படுத்தாமல் கடின ஓட்டை மெதுவாக உடைக்கும் மரச் சுத்தியல்கள், மணமுள்ள உலர் இலைகள் விரித்த பனையோலைக் கொட்டான் கூடைகள்.",
        "sources": [
            "Travancore State Manual (Nagam Aiya, 1906)",
            "Spices Board of India, Post-Harvest Handling of Nutmeg and Mace",
            "Oral Testimony of Kollamcode Spice Homesteads"
        ],
        "content": "# Perforated Drying Trays, Seed-Cracking Hammers & Woven Nutmeg Hampers\n\nThe tools of a nutmeg homestead are simple, made from bamboo, wood and palm leaf.\n\n### 1. Raised Bamboo-Slat Drying Beds (*மூங்கில் உலர் தட்டு*)\n- Nuts and mace are spread on **raised perforated beds of split bamboo slats**, set above the ground on posts. Air moves under and through the slats so the spice dries evenly and does not sweat or mould. The trays can be carried under the eaves when rain comes.\n\n### 2. Seed-Cracking Mallets (*கொட்டை உடைக்கும் சுத்தியல்*)\n- Once the kernel rattles, the hard outer **testa shell** is cracked with a light **wooden mallet** or small hammer on a flat stone. The blow must break the shell without bruising or splitting the **oval volatile kernel**, which would let the oil escape.\n\n### 3. Woven Palm-Leaf Hampers (*கொட்டான்*)\n- Shelled nutmeg and cured mace are packed into porous **palmyra-leaf hampers (kottan)** lined with **aromatic dry leaves**. The weave lets the spice breathe while the leaves keep out damp and insects on the road to the coast.\n"
    },
    {
        "slug": "artifact-glossy-shelled-brown-nutmeg-kernels-and-translucent-crimson-mace-blades",
        "file": "artifact-glossy-shelled-brown-nutmeg-kernels-and-translucent-crimson-mace-blades.md",
        "category": "artifact",
        "name_en": "Glossy-Shelled Brown Nutmeg Kernels & Translucent Crimson Mace Blades",
        "name_ta": "பளபளப்பான பழுப்பு ஜாதிக்காய்கள் மற்றும் ஒளிபுகும் செந்நிற ஜாதிபத்திரி இதழ்கள்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "Export-quality whole nutmeg spices of the Kollamcode belt: dense, heavy oval kernels whose cut face shows a marbled brown endosperm veined with darker ruminate tissue, the outer surface etched with fine vermiform furrows, grated to release a warm, sweet, aromatic volatile fragrance; paired with delicate translucent mace blades, golden-orange and brittle when cured, that carry a sharper, pine-citrus and peppery undertone than the nut.",
        "summary_ta": "கொல்லங்கோடு பகுதியின் ஏற்றுமதித் தரமான முழு ஜாதிக்காய் நறுமணப் பொருட்கள்: வெட்டிய முகத்தில் கருநரம்புகள் ஓடும் பளிங்கு போன்ற பழுப்பு முளைசூழ்தசை கொண்ட அடர்த்தியான கனமான நீள்வட்டப் பருப்புகள், மேற்பரப்பில் புழு வடிவ நுண் கோடுகள், துருவும்போது இதமான இனிய நறுமணம்; கூர்மையான பைன்-எலுமிச்சை மணம் கொண்ட ஒளிபுகும் பொன்-ஆரஞ்சு நிற மொறுமொறுப்பான ஜாதிபத்திரி இதழ்கள்.",
        "sources": [
            "Spices Board of India, Quality Specifications for Nutmeg and Mace",
            "Bureau of Indian Standards, Whole and Ground Nutmeg Specification",
            "Oral Testimony of Kanyakumari Spice Graders"
        ],
        "content": "# Glossy-Shelled Brown Nutmeg Kernels & Translucent Crimson Mace Blades\n\nThe finished spice of the Kollamcode gardens is sold whole, as kernels and blades.\n\n### 1. Nutmeg Kernels (*ஜாதிக்காய்*)\n- Good kernels are **dense, heavy and oval**, sinking in water. The surface is etched with fine **vermiform (worm-like) furrows**, and a cut face shows **marbled brown endosperm** veined with darker ruminate tissue where the oil is stored.\n- Freshly grated, they give a **warm, sweet, aromatic** fragrance. Light, wormy or shrivelled nuts are graded out as 'BWP' (broken, wormy, punky).\n\n### 2. Mace Blades (*ஜாதிபத்திரி*)\n- Cured mace is **thin, translucent and brittle**, crimson when fresh and **golden-orange** when cured. Whole blades fetch more than broken pieces.\n- Its flavour is **sharper** than the nut, with **pine-citrus and peppery** notes, and it is prized in biryanis, sweets and perfumery.\n"
    },
    {
        "slug": "concept-myristicin-elemicin-volatile-phenylpropanoid-pharmacokinetics",
        "file": "concept-myristicin-elemicin-volatile-phenylpropanoid-pharmacokinetics.md",
        "category": "concept",
        "name_en": "Myristicin, Elemicin & Volatile Phenylpropanoid Pharmacokinetics",
        "name_ta": "மிரிஸ்டிசின், எலிமிசின் மற்றும் ஆவியாகும் ஃபீனைல்புரோபனாய்டு மருந்தியல்",
        "era": "Ancient to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "science",
        "summary_en": "Organic chemistry and neuro-pharmacology of Myristica secondary metabolites: the volatile oil of nutmeg and mace rich in the phenylpropanoids myristicin, elemicin and safrole alongside sabinene and pinene terpenes; myristicin and elemicin acting on the central nervous system as mild sedatives and, in large doses, as toxic psychoactive agents through monoamine oxidase inhibition and metabolic conversion; carminative relief of gas and spasm in the gut, and potent antimicrobial action, explaining their classical use in small measured doses in Siddha pediatric therapeutics, sleep remedies and digestives.",
        "summary_ta": "மிரிஸ்டிகா இரண்டாம்நிலை வளர்சிதைப் பொருட்களின் கரிம வேதியியல் மற்றும் நரம்பு மருந்தியல்: ஜாதிக்காய், ஜாதிபத்திரி எண்ணெயில் மிரிஸ்டிசின், எலிமிசின், சஃப்ரோல் போன்ற ஃபீனைல்புரோபனாய்டுகள்; இவை மைய நரம்பு மண்டலத்தில் மிதமான தூக்கமூட்டியாகவும், அதிக அளவில் நச்சுத்தன்மை கொண்டதாகவும் செயல்படுதல்; வாயு அகற்றும் தன்மை மற்றும் நுண்ணுயிர் எதிர்ப்புத் திறன், சித்த மருத்துவக் குழந்தை மருந்துகளிலும் செரிமான மருந்துகளிலும் சிறு அளவில் பயன்படுத்தப்படுவதற்கான அறிவியல் விளக்கம்.",
        "sources": [
            "Journal of Ethnopharmacology, Reviews on Myristica fragrans Phytochemistry",
            "Food and Chemical Toxicology, Myristicin Pharmacokinetics Studies",
            "Siddha Gunapadam Mooligai Vaguppu"
        ],
        "content": "# Myristicin, Elemicin & Volatile Phenylpropanoid Pharmacokinetics\n\nNutmeg owes both its flavour and its medicine to a **volatile oil** of terpenes and **phenylpropanoids**.\n\n### 1. The Molecules (*வேதிப் பொருட்கள்*)\n- **Myristicin**, **elemicin** and **safrole** are allyl-benzene phenylpropanoids. They sit in the oil with monoterpenes such as **sabinene, alpha-pinene and terpinen-4-ol**.\n\n### 2. Nervous System (*நரம்பு மண்டலம்*)\n- In small doses myristicin and elemicin act as **mild sedatives**, the basis of nutmeg as a sleep aid. Myristicin weakly **inhibits monoamine oxidase**, and the liver may convert these allyl-benzenes into amphetamine-like metabolites.\n- In large doses (several grams of nut) they cause **nutmeg intoxication**: dizziness, palpitations, hallucination. This is why Siddha texts insist on tiny, measured doses.\n\n### 3. Gut and Microbes (*செரிமானம், நுண்ணுயிர்*)\n- The oil is **carminative**, relaxing gut spasm and expelling gas, and **astringent**, checking diarrhoea.\n- It is a potent **antimicrobial** against food-borne bacteria and oral pathogens.\n\n### 4. Siddha Use (*சித்த மருத்துவம்*)\n- These actions explain nutmeg in **pediatric** gripe remedies, in remedies for **insomnia**, and in **digestive lehyams**.\n"
    },
    {
        "slug": "concept-western-ghats-riverine-alluvial-terroir-and-high-essential-oil-content",
        "file": "concept-western-ghats-riverine-alluvial-terroir-and-high-essential-oil-content.md",
        "category": "concept",
        "name_en": "Western Ghats Riverine Alluvial Terroir & High-Essential-Oil Content",
        "name_ta": "மேற்குத் தொடர்ச்சி மலை ஆற்றுப்படுகை வண்டல் புவியியல் மற்றும் உயர்தர நறுமண எண்ணெய் செறிவூட்டல்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "Edaphic and climatic harmony of the southern tip of the Western Ghats (Kollamcode, Thovalai, Neyyattinkara river basin): deep, well-drained alluvial loams constantly renewed by monsoon freshets from both the southwest and northeast monsoons, year-round high relative humidity above 80 percent, and mild, equable temperatures without frost or scorching heat, conditions that let nutmeg kernels accumulate up to 10-12 percent volatile essential oil fraction, among the richest in the world.",
        "summary_ta": "மேற்குத் தொடர்ச்சி மலையின் தென்முனையின் (கொல்லங்கோடு, தோவாளை, நெய்யாற்றின்கரை ஆற்றுப்படுகை) மண்-காலநிலை இணக்கம்: இரு பருவமழை வெள்ளங்களால் தொடர்ந்து புதுப்பிக்கப்படும் ஆழமான வடிகால் வசதியுள்ள வண்டல் மண், ஆண்டு முழுவதும் 80 சதவீதத்துக்கு மேல் ஈரப்பதம், மிதமான வெப்பநிலை, இவற்றால் ஜாதிக்காய்ப் பருப்புகள் 10-12 சதவீதம் வரை ஆவியாகும் நறுமண எண்ணெயைச் சேமித்தல்.",
        "sources": [
            "Kanyakumari District Gazetteer",
            "ICAR-IISR, Quality Evaluation of Indian Nutmeg Accessions",
            "Soil Survey of Kanyakumari District, Department of Agriculture"
        ],
        "content": "# Western Ghats Riverine Alluvial Terroir & High-Essential-Oil Content\n\nThe nutmeg of the far south owes its strength to soil, water and air together.\n\n### 1. Alluvial Loam (*வண்டல் மண்*)\n- The river basins around **Kollamcode, Thovalai and Neyyattinkara** hold **deep alluvial loams** washed down from the Ghats. **Monsoon freshets** from both the southwest and northeast monsoons renew the silt each year, while the slope keeps it well drained.\n\n### 2. Humidity and Mild Heat (*ஈரப்பதம், மிதவெப்பம்*)\n- Sea and hills together keep **relative humidity above 80 percent** for most of the year, and temperatures stay **mild and even**, rarely too hot and never cold. Nutmeg needs exactly this.\n\n### 3. Oil Content (*எண்ணெய்ச் செறிவு*)\n- Under these conditions kernels build up **10-12 percent volatile oil**, at the top of the world range, and the mace is correspondingly rich. Graders judge this by aroma and by the weight and gloss of the cut kernel.\n"
    },
    {
        "slug": "concept-chera-and-ay-spice-route-maritime-commerce-with-west-asian-traders",
        "file": "concept-chera-and-ay-spice-route-maritime-commerce-with-west-asian-traders.md",
        "category": "concept",
        "name_en": "Chera & Ay Spice-Route Maritime Commerce with West Asian Traders",
        "name_ta": "சேரர் மற்றும் ஆய் வேளிர் கடல்சார் நறுமணப் பண்டமாற்று மற்றும் மேற்கு ஆசிய வணிகம்",
        "era": "Sangam Era to Medieval Era",
        "year_start": -300,
        "year_end": 1400,
        "thinai": "kurinji",
        "summary_en": "Historical international spice commerce along the Malabar and Ay coastal ports of Muziris, Vizhinjam and Colachel under the Chera kings and the Ay Vel chieftains of the southern hills: West Asian, Persian, Arab and Roman maritime merchants sailing across the Arabian Sea on the monsoon winds to acquire pepper and rare aromatics such as cinnamon, cloves and nutmeg, exchanged for copper, glass, wine, coral and gold coinages, as recorded in the Periplus, the Muziris papyrus and Sangam poems.",
        "summary_ta": "சேர மன்னர்களும் தென் மலைகளின் ஆய் வேளிர்களும் ஆண்ட முசிறி, விழிஞம், குளச்சல் போன்ற மலபார், ஆய் கடற்கரைத் துறைமுகங்களில் நடந்த பன்னாட்டு நறுமண வணிகம்: மேற்கு ஆசிய, பாரசீக, அரேபிய, ரோமானிய வணிகர்கள் பருவக்காற்றில் அரபிக் கடலைக் கடந்து மிளகு, இலவங்கம், கிராம்பு, ஜாதிக்காய் போன்ற அரிய நறுமணப் பொருட்களைச் செம்பு, கண்ணாடி, பொன் நாணயங்களுக்குப் பண்டமாற்றம் செய்தல்.",
        "sources": [
            "Periplus of the Erythraean Sea",
            "Muziris Papyrus (Vienna, P. Vindob. G 40822)",
            "Akananuru 149 and Purananuru (Sangam Anthologies)"
        ],
        "content": "# Chera & Ay Spice-Route Maritime Commerce with West Asian Traders\n\nThe southwest coast of India was the far end of the ancient **spice route**.\n\n### 1. The Ports (*துறைமுகங்கள்*)\n- **Muziris** (முசிறி) was the great Chera port near the Periyar mouth. Further south, the **Ay Vel** chieftains held **Vizhinjam** (விழிஞம்), and **Colachel** (குளச்சல்) served the Kanyakumari coast.\n\n### 2. The Traders (*யவனர், அரேபியர்*)\n- **Roman (Yavana), Persian, Arab and other West Asian** merchants crossed the Arabian Sea on the **monsoon winds**. *Akananuru* 149 sings of Yavana ships arriving at Muziris with gold and leaving with pepper.\n\n### 3. The Exchange (*பண்டமாற்று*)\n- They sought **pepper** above all, along with rare aromatics such as **cinnamon, cloves and nutmeg** brought from the hills and from Southeast Asian relay trade.\n- In return came **copper, glass, wine, coral and gold coin**. Roman coin hoards across south India and the **Muziris papyrus** record the scale of this trade.\n"
    },
    {
        "slug": "institution-kollamcode-traditional-nutmeg-growers-cooperatives-and-spice-guilds",
        "file": "institution-kollamcode-traditional-nutmeg-growers-cooperatives-and-spice-guilds.md",
        "category": "institution",
        "name_en": "Kollamcode Traditional Nutmeg Growers Cooperatives & Spice Guilds",
        "name_ta": "கொல்லங்கோடு பாரம்பரிய ஜாதிக்காய் உற்பத்தியாளர் கூட்டுறவுச் சங்கங்கள் மற்றும் நறுமணக் கூட்டமைப்புகள்",
        "era": "Modern Era",
        "year_start": 1950,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "Agrarian cooperatives and spice guilds of smallholder nutmeg farmers along the Thamirabarani and Pazhayar riverine belt of southern Kanyakumari district: societies that pool and grade members' nutmeg and mace, quality certification councils setting standards for moisture content and essential oil, collective drying yards, and direct farm-gate spice export collectives that bypass middlemen and connect homesteads with the Spices Board and overseas buyers.",
        "summary_ta": "தெற்கு கன்னியாகுமரி மாவட்டத்தின் தாமிரபரணி, பழையாறு ஆற்றுப்படுகைச் சிறு ஜாதிக்காய் விவசாயிகளின் கூட்டுறவுச் சங்கங்கள் மற்றும் நறுமணக் கூட்டமைப்புகள்: உறுப்பினர்களின் ஜாதிக்காய், ஜாதிபத்திரியைத் திரட்டித் தரம் பிரித்தல், ஈரப்பதம் மற்றும் நறுமண எண்ணெய்த் தரச் சான்றளிப்பு மன்றங்கள், கூட்டு உலர்த்தும் களங்கள், இடைத்தரகர் இன்றி நேரடிப் பண்ணை வாயில் ஏற்றுமதிக் கூட்டமைப்புகள்.",
        "sources": [
            "Spices Board of India, Spice Producer Societies Programme",
            "Kanyakumari District Cooperative Department Records",
            "Oral Testimony of Kollamcode Cooperative Members"
        ],
        "content": "# Kollamcode Traditional Nutmeg Growers Cooperatives & Spice Guilds\n\nMost nutmeg in southern Kanyakumari comes from **smallholders** with a few dozen trees each. Since the 1950s they have organised to sell together.\n\n### 1. Growers' Societies (*கூட்டுறவுச் சங்கங்கள்*)\n- Village cooperatives along the **Thamirabarani (Kuzhithuraiyar) and Pazhayar** belt pool members' nutmeg and mace, grade them, and sell in bulk lots.\n\n### 2. Quality Councils (*தரச் சான்று*)\n- Societies and the **Spices Board** set standards for **moisture content** (nut below about 8-10 percent), freedom from mould and aflatoxin, and **essential oil** levels. Shared **drying yards** help members meet them.\n\n### 3. Farm-Gate Export (*நேரடி ஏற்றுமதி*)\n- **Export collectives** buy directly at the farm gate and ship to overseas buyers, cutting out middlemen and returning a larger share of the price to growers.\n"
    },
    {
        "slug": "place-kollamcode-ancient-kanyakumari-nutmeg-haven",
        "file": "place-kollamcode-ancient-kanyakumari-nutmeg-haven.md",
        "category": "place",
        "name_en": "Kollamcode: Ancient Kanyakumari Nutmeg & Western Ghats Riverine Spicery Haven",
        "name_ta": "கொல்லங்கோடு - பண்டைய கன்னியாகுமரி ஜாதிக்காய் மற்றும் மேற்குத் தொடர்ச்சி மலை நறுமணத் தளம்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "Kollamcode (lat 8.2833, lng 77.1667), a historic riverine border town on the southwestern tip of peninsular India in Kanyakumari district, Tamil Nadu, beside the Kerala frontier near Neyyattinkara and the Arabian Sea coast, world-renowned for its dense evergreen home gardens and multi-storey spice groves of coconut, areca, pepper, clove and nutmeg, and for top-tier nutmeg and mace production.",
        "summary_ta": "கொல்லங்கோடு (அட்சரேகை 8.2833, தீர்க்கரேகை 77.1667), தமிழ்நாட்டின் கன்னியாகுமரி மாவட்டத்தில் இந்தியத் தீபகற்பத்தின் தென்மேற்கு முனையில் கேரள எல்லையில் நெய்யாற்றின்கரை மற்றும் அரபிக் கடற்கரை அருகே அமைந்த வரலாற்றுச் சிறப்புமிக்க ஆற்றோர எல்லை நகரம்; அடர்ந்த பசுமைமாறா வீட்டுத் தோட்டங்கள், தென்னை, பாக்கு, மிளகு, கிராம்பு, ஜாதிக்காய் நறுமணத் தோப்புகள் மற்றும் உயர்தர ஜாதிக்காய், ஜாதிபத்திரி உற்பத்திக்காக உலகப் புகழ் பெற்றது.",
        "sources": [
            "Travancore State Manual (Nagam Aiya, 1906)",
            "Kanyakumari District Gazetteer",
            "Kanyakumari District Statistical Handbook"
        ],
        "content": "# Kollamcode: Ancient Kanyakumari Nutmeg & Western Ghats Riverine Spicery Haven\n\n**Kollamcode** (கொல்லங்கோடு, `lat 8.2833, lng 77.1667`) is a town in **Kanyakumari district** on the **Tamil Nadu-Kerala border**, close to **Neyyattinkara** and a few kilometres from the Arabian Sea.\n\n### 1. Setting (*அமைவிடம்*)\n- It lies on the southwestern tip of the peninsula where the last spurs of the **Western Ghats** fall to the coast, in a land of rivers, paddy and red laterite. Historically it was part of the **Ay** country and later of **Travancore**.\n\n### 2. Home Gardens (*வீட்டுத் தோட்டம்*)\n- Every compound is a multi-storey **evergreen home garden**: coconut and areca above, pepper vines on the trunks, and **nutmeg and clove** in the humid shade below.\n\n### 3. Nutmeg Fame (*ஜாதிக்காய்ப் புகழ்*)\n- The area is known for **top-tier nutmeg and mace**, dried on bamboo trays in household yards and sold through local cooperatives and spice traders.\n"
    },
    {
        "slug": "text-classical-tamil-siddha-materia-medica-gunapadam-on-jathikkai-and-jathipathri",
        "file": "text-classical-tamil-siddha-materia-medica-gunapadam-on-jathikkai-and-jathipathri.md",
        "category": "text",
        "name_en": "Classical Tamil Siddha Materia Medica Gunapadam on Jathikkai and Jathipathri",
        "name_ta": "சித்த மருத்துவ குணபாடம் மூலிகை வகுப்பில் ஜாதிக்காய் மற்றும் ஜாதிபத்திரி பண்புகள்",
        "era": "Classical Era",
        "year_start": -300,
        "year_end": 1500,
        "thinai": "texts",
        "summary_en": "Canonical verses of the Siddha Gunapadam Mooligai Vaguppu (materia medica of herbs) on nutmeg and mace: Jathikkai described as of heating potency (veppam), astringent and sweet in taste, and prized for controlling diarrhoea and dysentery, insomnia, flatulence and indigestion, and pediatric ailments such as infant colic and loose stools, prescribed in tiny doses rubbed on a stone with milk, and combined with Jathipathri in herbal lehyams and choornams.",
        "summary_ta": "சித்த குணபாடம் மூலிகை வகுப்பில் ஜாதிக்காய், ஜாதிபத்திரி பற்றிய பாடல்கள்: ஜாதிக்காய் வெப்ப வீரியம் கொண்டது, துவர்ப்பு-இனிப்புச் சுவை உடையது, கழிச்சல், தூக்கமின்மை, வயிற்றுப் பொருமல், செரியாமை மற்றும் குழந்தை நோய்களைக் கட்டுப்படுத்தும் என்று கூறப்படுகிறது; பாலில் உரைத்துச் சிறு அளவில் கொடுக்கப்பட்டு, ஜாதிபத்திரியுடன் சேர்த்து லேகியங்களிலும் சூரணங்களிலும் பயன்படுத்தப்படுகிறது.",
        "sources": [
            "Gunapadam Mooligai Vaguppu (Murugesa Mudaliar)",
            "Pathartha Guna Chintamani (Siddha Materia Medica)",
            "Siddha Formulary of India"
        ],
        "content": "# Classical Tamil Siddha Materia Medica Gunapadam on Jathikkai and Jathipathri\n\nThe **Gunapadam** (குணபாடம்) is the Siddha science of the properties of medicines. Its herbal volume, the **Mooligai Vaguppu**, gives verses on each drug.\n\n### 1. Properties (*சுவை, வீரியம்*)\n- **Jathikkai** (ஜாதிக்காய்) is described as **astringent and sweet** in taste (*thuvarppu, inippu*) and of **heating potency** (*veppam*).\n\n### 2. Actions (*செய்கை*)\n- It **checks diarrhoea and dysentery**, induces **sleep**, relieves **flatulence and indigestion**, and strengthens the stomach.\n- In **children** a pinch of nutmeg rubbed on a stone with milk (*urai*) is given for colic, loose stools and sleeplessness. The verses warn that excess causes giddiness.\n\n### 3. Formulations (*மருந்துகள்*)\n- **Jathipathri** (mace) shares these actions and is combined with the nut in **lehyams** and **choornams** for digestion, cough and general weakness.\n"
    }
]

EDGES = [
    [
        "technology-dioecious-nutmeg-orchard-husbandry-and-riverine-microclimatic-shading",
        "produces",
        "artifact-glossy-shelled-brown-nutmeg-kernels-and-translucent-crimson-mace-blades",
        "material_culture",
        "Classical to Modern Era",
        "Split ripe fruits from shaded 1:8 orchards yield the nut and scarlet aril graded as export spice",
        "Agronomic Survey"
    ],
    [
        "concept-western-ghats-riverine-alluvial-terroir-and-high-essential-oil-content",
        "supplies",
        "technology-dioecious-nutmeg-orchard-husbandry-and-riverine-microclimatic-shading",
        "material_culture",
        "Classical to Modern Era",
        "Alluvial loams and >80% humidity sustain the shaded riverine nutmeg orchards",
        "Soil Survey"
    ],
    [
        "technology-dioecious-nutmeg-orchard-husbandry-and-riverine-microclimatic-shading",
        "feeds",
        "technology-scarlet-aril-mace-peeling-flattening-and-sun-curing-technology",
        "material_culture",
        "Classical to Modern Era",
        "Dehisced fruits are passed on for aril peeling and nut drying",
        "Agronomic Survey"
    ],
    [
        "technology-scarlet-aril-mace-peeling-flattening-and-sun-curing-technology",
        "uses",
        "artifact-perforated-drying-trays-seed-cracking-hammers-and-woven-nutmeg-hampers",
        "material_culture",
        "Classical to Modern Era",
        "Mace and nuts are cured on bamboo-slat trays and cracked with wooden mallets",
        "Ethnographic Survey"
    ],
    [
        "technology-scarlet-aril-mace-peeling-flattening-and-sun-curing-technology",
        "produces",
        "artifact-glossy-shelled-brown-nutmeg-kernels-and-translucent-crimson-mace-blades",
        "material_culture",
        "Classical to Modern Era",
        "Curing turns scarlet aril into golden-orange mace blades and rattling nuts into kernels",
        "Spices Board Post-Harvest Guide"
    ],
    [
        "concept-western-ghats-riverine-alluvial-terroir-and-high-essential-oil-content",
        "explains",
        "concept-myristicin-elemicin-volatile-phenylpropanoid-pharmacokinetics",
        "material_culture",
        "Classical to Modern Era",
        "Terroir-driven 10-12% volatile oil carries the myristicin and elemicin fraction",
        "Phytochemical Analysis"
    ],
    [
        "concept-myristicin-elemicin-volatile-phenylpropanoid-pharmacokinetics",
        "explains",
        "text-classical-tamil-siddha-materia-medica-gunapadam-on-jathikkai-and-jathipathri",
        "material_culture",
        "Ancient to Modern Era",
        "Sedative, carminative and antimicrobial phenylpropanoids account for Gunapadam indications",
        "Journal of Ethnopharmacology"
    ],
    [
        "place-kollamcode-ancient-kanyakumari-nutmeg-haven",
        "hosts",
        "institution-kollamcode-traditional-nutmeg-growers-cooperatives-and-spice-guilds",
        "material_culture",
        "Modern Era",
        "Kollamcode smallholders organise grading and export through local cooperatives",
        "Cooperative Department Records"
    ],
    [
        "institution-kollamcode-traditional-nutmeg-growers-cooperatives-and-spice-guilds",
        "certifies",
        "artifact-glossy-shelled-brown-nutmeg-kernels-and-translucent-crimson-mace-blades",
        "material_culture",
        "Modern Era",
        "Quality councils certify moisture and essential oil standards of export nutmeg and mace",
        "Spices Board of India"
    ],
    [
        "place-kollamcode-ancient-kanyakumari-nutmeg-haven",
        "participates_in",
        "concept-chera-and-ay-spice-route-maritime-commerce-with-west-asian-traders",
        "material_culture",
        "Sangam Era to Medieval Era",
        "The Ay country hinterland of Kollamcode fed aromatics to Vizhinjam and Colachel",
        "Periplus and Sangam Anthologies"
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
