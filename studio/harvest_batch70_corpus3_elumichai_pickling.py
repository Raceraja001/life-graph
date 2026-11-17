#!/usr/bin/env python3
"""
Harvester: Batch 70 Corpus 3 - Ancient Tamil Elumichai Pickling, Sun-Fermentation & Salt-Curing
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
        "slug": "technology-acid-lime-cross-incising-rock-salt-rubbing-and-ceramic-jar-packing",
        "file": "technology-acid-lime-cross-incising-rock-salt-rubbing-and-ceramic-jar-packing.md",
        "category": "technology",
        "name_en": "Acid-Lime Cross-Incising, Rock-Salt Rubbing & Ceramic Jar Packing Technology",
        "name_ta": "எலுமிச்சை குறுக்கு நறுக்குதல், கல் உப்பு தேய்த்தல் மற்றும் பீங்கான் ஜாடி அடைப்புத் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Primary salt-curing craft of Tamil lime pickling (elumichai oorkkai): selecting thin-skinned, heavy, juicy round acid limes (Citrus aurantiifolia, elumichai) at full yellow-green maturity, wiping them dry without washing, cross-quartering each fruit three-quarters deep with a knife while retaining the basal connection so the quarters stay joined at the stem end, rubbing coarse unrefined sea salt and rock salt (kal uppu) deep into the exposed pulp and albedo of every incision, tightly packing the salted fruit in layers into salt-seasoned ceramic stoneware crocks (uppu jaadi), and tying a clean cotton cloth over the jar mouth so that anaerobic brine osmosis draws the juice out to submerge the fruit in its own self-generated citric brine.",
        "summary_ta": "தமிழ் எலுமிச்சை ஊறுகாயின் அடிப்படை உப்புப் பதனக் கைவினை: மெல்லிய தோல், சாறு நிரம்பிய கனமான உருண்டை எலுமிச்சைப் பழங்களைத் தேர்ந்து, கழுவாமல் துடைத்து, அடிப்பகுதி இணைப்பு விடாமல் முக்கால் ஆழத்திற்குக் குறுக்கு வாக்கில் நான்கு பிளவாக நறுக்கி, ஒவ்வொரு பிளவின் சுளைகளிலும் வெண் பகுதியிலும் கரடுமுரடான கல் உப்பையும் கடல் உப்பையும் ஆழமாகத் தேய்த்து, உப்புப் பதப்படுத்திய பீங்கான் கல் ஜாடிகளில் (உப்பு ஜாடி) அடுக்கடுக்காக இறுக்கி அடைத்து, ஜாடி வாயைத் துணியால் கட்டி, காற்றில்லாச் சூழலில் சவ்வூடுபரவல் மூலம் பழத்தின் சாறே ஊறி உப்புக் கரைசலாகப் பழத்தை மூழ்கடிக்கும் தொழில்நுட்பம்.",
        "sources": [
            "Siddha Pathartha Guna Chintamani on Oorkkai Preparations",
            "Tamil Nadu Agricultural University, Post-Harvest Handling of Acid Lime",
            "Oral Testimony of Sankarankovil Pickling Cottage Matriarchs"
        ],
        "content": "# Acid-Lime Cross-Incising, Rock-Salt Rubbing & Ceramic Jar Packing Technology\n\nTamil lime pickle (**எலுமிச்சை ஊறுகாய்**, *elumichai oorkkai*) begins not with oil or chilli but with **salt, a knife and a jar**.\n\n### 1. Choosing the Fruit (*பழம் தேர்தல்*)\n- The pickler picks **round acid limes** (*Citrus aurantiifolia*, **elumichai**) that are **thin-skinned, heavy for their size and full of juice**, at the turn from green to yellow. Thick-rinded, light or bruised fruit is rejected.\n- Fruit is **wiped dry with cloth, never washed**, because surface moisture invites mould in the jar.\n\n### 2. Cross-Incising (*குறுக்கு நறுக்குதல்*)\n- Each lime is cut in a **cross, three-quarters deep**, so the fruit opens into four quarters that **remain joined at the basal stem end**. The quarters hold together through the long cure yet expose maximum pulp and **albedo** to salt.\n\n### 3. Rubbing Rock Salt (*கல் உப்பு தேய்த்தல்*)\n- **Unrefined coarse sea salt and rock salt** (*kal uppu*) is pressed and rubbed by hand into every incision until the pulp is grey with crystals. Roughly one part salt to four parts fruit by weight is the cottage rule.\n\n### 4. Packing the Jaadi (*ஜாடி அடைப்பு*)\n- The salted fruit is packed **tightly in layers** into a **salt-seasoned stoneware crock** (*uppu jaadi*), each layer dusted with more salt, and pressed down with a wooden ladle.\n- A **clean cotton cloth** is tied over the mouth. Within days **osmosis** draws juice from the fruit until the limes lie submerged in their **own citric brine**, anaerobic and self-preserving.\n"
    },
    {
        "slug": "technology-aerobic-solar-vathal-curing-and-spiced-gingelly-oil-tempering",
        "file": "technology-aerobic-solar-vathal-curing-and-spiced-gingelly-oil-tempering.md",
        "category": "technology",
        "name_en": "Aerobic Solar Vathal-Curing & Spiced Gingelly-Oil Tempering Technology",
        "name_ta": "திறந்தவெளி வெயில் வத்தல் பதனம் மற்றும் நறுமண நல்லெண்ணெய் தாளிப்புத் தொழில்நுட்பம்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Maturation and finishing stage of Tamil lime preservation: sun-basking the salted lime jars on terraces and courtyards for twenty to forty days while tossing and turning the fruit daily so the exuded acidic brine circulates over every quarter, either sun-drying the salted wedges on trays until they shrivel into black-brown leathery preserved lime vathal, or heating wood-pressed gingelly sesame oil (nallennai) to smoking and tempering it with roasted mustard seed, fenugreek (venthayam), asafoetida (perungayam) and sun-dried red chilli powder before pouring the cooled spiced oil over the cured fruit to seal it under a floating oil cap as a rich, shelf-stable pickle matrix.",
        "summary_ta": "தமிழ் எலுமிச்சைப் பதனத்தின் முதிர்வு மற்றும் நிறைவுப் படி: உப்பிட்ட ஜாடிகளை மொட்டை மாடியிலும் முற்றத்திலும் இருபது முதல் நாற்பது நாள் வெயிலில் வைத்து, நாள்தோறும் கலக்கி ஊறிய புளிப்புக் கரைசலை எல்லாப் பிளவுகளிலும் படரச் செய்தல்; உப்புப் பழப் பிளவுகளைத் தட்டுகளில் உலர்த்தி கருப்பு-பழுப்பு நிற தோல் போன்ற எலுமிச்சை வத்தலாக்குதல்; அல்லது மரச்செக்கு நல்லெண்ணெயைப் புகையும் வரை காய்ச்சி கடுகு, வெந்தயம், பெருங்காயம், வற்றல் மிளகாய்த் தூள் தாளித்து, குளிர்ந்த பின் ஊறிய பழத்தின் மேல் ஊற்றி எண்ணெய் படலத்தால் மூடி நெடுநாள் கெடாத ஊறுகாயாக்குதல்.",
        "sources": [
            "Siddha Pathartha Guna Chintamani on Oorkkai Preparations",
            "Central Food Technological Research Institute, Traditional Indian Pickles",
            "Oral Testimony of Puliyangudi Pickle Cottage Workers"
        ],
        "content": "# Aerobic Solar Vathal-Curing & Spiced Gingelly-Oil Tempering Technology\n\nSalt starts the cure; the **sun and the oil finish it**.\n\n### 1. Sun-Basking the Jar (*வெயில் காட்டுதல்*)\n- The tied **uppu jaadi** is carried out at dawn to the terrace and left in **full sun for twenty to forty days**, taken in at night and in rain.\n- Every day the jar is **tossed and turned with a dry wooden ladle**, never a wet or metal spoon, so the **exuded acidic brine circulates** over every quarter and no piece stays dry. The rind softens, darkens and goes translucent.\n\n### 2. Drying the Vathal (*எலுமிச்சை வத்தல்*)\n- Part of the salted fruit is lifted out and **spread on broad trays in the sun** for several days until the wedges **shrivel into black-brown leathery vathal**, dry, salt-crusted and keeping for years.\n\n### 3. Tempering the Oil (*நல்லெண்ணெய் தாளிப்பு*)\n- For the rich pickle, **wood-pressed gingelly sesame oil** (*nallennai*) is heated to smoking, then tempered with **mustard seed**, **fenugreek** (*venthayam*), **asafoetida** (*perungayam*) and **sun-dried red chilli powder**, often with a little turmeric.\n- The **cooled** spiced oil is poured over the cured fruit until a **floating oil cap** seals the surface from air. The pickle matures a further week and then keeps a year or more without refrigeration.\n"
    },
    {
        "slug": "artifact-glazed-stoneware-uppu-jaadi-crocks-and-sun-basking-wooden-trays",
        "file": "artifact-glazed-stoneware-uppu-jaadi-crocks-and-sun-basking-wooden-trays.md",
        "category": "artifact",
        "name_en": "Glazed Stoneware Uppu Jaadi Crocks & Sun-Basking Wooden Trays",
        "name_ta": "பீங்கான் கல் உப்பு ஜாடிகள் மற்றும் வெயில் உலர்த்தும் மரத் தட்டுகள்",
        "era": "Medieval to Modern Era",
        "year_start": 1000,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Material toolkit of the Tamil pickling household: wide-bellied narrow-necked lead-free high-fire glazed stoneware pottery jars (jaadi, bharani) whose vitrified salt glaze is impervious to corrosion by citric acid and concentrated brine and never leaches metal into the pickle, cloth and areca-sheath jar covers tied with twine, long-handled wooden ladles and stirring paddles (marakkarandi) that keep metal and moisture away from the cure, and broad teak and palmyra sun-drying platters and trays used to spread salted lime wedges for solar evaporation into vathal.",
        "summary_ta": "தமிழ் ஊறுகாய் வீட்டின் பொருள் சாதனங்கள்: அகன்ற வயிறும் குறுகிய கழுத்தும் கொண்ட, ஈயமில்லாத உயர் வெப்பப் பீங்கான் மெருகேற்றிய கல் ஜாடிகள் (ஜாடி, பரணி) — சிட்ரிக் அமிலமும் செறிந்த உப்புக் கரைசலும் அரிக்க முடியாத கண்ணாடி மெருகு, உலோகம் கலக்காத பாத்திரம்; கயிற்றால் கட்டப்படும் துணி மற்றும் பாக்குமட்டை மூடிகள்; ஈரமும் உலோகமும் தவிர்க்கும் நீள்கைப்பிடி மரக்கரண்டிகள்; உப்புப் பழப் பிளவுகளை வெயிலில் பரத்தி உலர்த்தும் அகன்ற தேக்கு மற்றும் பனை மரத் தட்டுகள்.",
        "sources": [
            "Government Museum Chennai, South Indian Ceramics Collection",
            "Karigiri and Villianur Glazed Stoneware Pottery Survey",
            "Oral Testimony of Sankarankovil Pickling Cottage Matriarchs"
        ],
        "content": "# Glazed Stoneware Uppu Jaadi Crocks & Sun-Basking Wooden Trays\n\nLime pickle is as much a **vessel craft** as a food craft: salt and citric acid will eat anything that is not inert.\n\n### 1. The Uppu Jaadi (*உப்பு ஜாடி, பரணி*)\n- The **jaadi** is a **wide-bellied, narrow-necked stoneware crock** fired at high temperature with a **lead-free vitrified salt glaze**. The glaze is **impervious to citric acid and strong brine** and leaches no metal or clay taste into the pickle.\n- New jars are **seasoned** with salt water and dried in the sun before first use; a good jaadi serves a family for generations.\n\n### 2. Covers (*ஜாடி மூடி*)\n- The mouth is tied with **clean cotton cloth** or capped with **areca sheath** and twine: it breathes out moisture but keeps flies and rain out.\n\n### 3. Wooden Ladles (*மரக்கரண்டி*)\n- Long-handled **wooden ladles and paddles** turn the fruit. **No iron or wet spoon** ever enters the jar, as metal reacts with acid and water seeds mould.\n\n### 4. Drying Platters (*உலர்த்தும் தட்டு*)\n- Broad **teak and palmyra trays and mats** are set on terraces to spread salted wedges for **solar evaporation** into **vathal**.\n"
    },
    {
        "slug": "artifact-glossy-amber-salt-cured-elumichai-pickles-and-dry-salted-lime-vathal",
        "file": "artifact-glossy-amber-salt-cured-elumichai-pickles-and-dry-salted-lime-vathal.md",
        "category": "artifact",
        "name_en": "Glossy-Amber Salt-Cured Elumichai Pickles & Dry-Salted Lime Vathal",
        "name_ta": "பளபளப்பான பொன்னிற எலுமிச்சை ஊறுகாய் மற்றும் உலர் உப்பு எலுமிச்சை வத்தல்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "The finished preserved culinary artifacts of the Tamil lime cure: soft, translucent amber-yellow pickled lime quarters still joined at the stem, their rind yielding and their albedo tender, suspended in a thick savoury citric brine glossy with red chilli and gingelly oil; and alongside them the shrivelled, salt-crusted black-brown lime vathal, sun-dried to leather, possessing an intense tart astringency and saline bite, which keeps for years in a corked jar without spoiling, refrigeration or any added preservative, and which is revived by a spoon of hot oil or crumbled over curd rice.",
        "summary_ta": "தமிழ் எலுமிச்சைப் பதனத்தின் நிறைவுப் பொருட்கள்: அடிப்பகுதியில் இணைந்தபடியே மென்மையாகி ஒளிகசியும் பொன்மஞ்சள் நிற ஊறுகாய்ப் பிளவுகள் — தோல் மெத்தென, வெண்சுளை கனியக் கரைந்து, மிளகாயும் நல்லெண்ணெயும் பளபளக்கும் கெட்டியான புளிப்பு-உப்புக் கரைசலில் மூழ்கியவை; அவற்றுடன் வெயிலில் உலர்ந்து சுருங்கிய, உப்புப் படிந்த கருப்பு-பழுப்பு நிற எலுமிச்சை வத்தல் — கூர்மையான புளிப்பும் துவர்ப்பும் உப்புக் காரமும் கொண்டது, குளிர்சாதனமோ பதனப்பொருளோ இன்றி ஆண்டுகள் கெடாமல் இருப்பது, சுடச்சுட எண்ணெயில் தாளித்தோ தயிர்சாதத்தில் பிசைந்தோ உண்ணப்படுவது.",
        "sources": [
            "Central Food Technological Research Institute, Traditional Indian Pickles",
            "Tamil Nadu Culinary Heritage Documentation Project",
            "Oral Testimony of Puliyangudi Pickle Cottage Workers"
        ],
        "content": "# Glossy-Amber Salt-Cured Elumichai Pickles & Dry-Salted Lime Vathal\n\nThe cure yields **two distinct artifacts** from one fruit.\n\n### 1. The Wet Pickle (*ஊறுகாய்*)\n- After weeks of sun and salt the quarters turn **soft, translucent and amber-yellow**, still joined at the stem, the rind yielding to the teeth and the white **albedo tender** instead of bitter.\n- They lie in a **thick savoury citric brine**, glossy with **red chilli** and **gingelly oil**, salt and sour balanced by the long cure. A spoonful beside rice is enough.\n\n### 2. The Dry Vathal (*வத்தல்*)\n- Wedges dried on trays become **shrivelled, salt-crusted, black-brown leather** with an **intense tart astringency** and a saline bite.\n- Sealed dry in a corked jar, **lime vathal keeps for years** with no refrigeration and no added preservative. It is revived in **hot tempered oil**, crumbled over **curd rice**, or sucked plain for nausea and thirst on a journey.\n\n### 3. Judging Quality\n- Good pickle is **clear-brined, never slimy or white-filmed**; the fruit holds shape; the smell is sharply citric, not fermented-musty.\n"
    },
    {
        "slug": "concept-citric-acid-pectin-hydrolysis-and-microbial-osmotic-plasmolysis",
        "file": "concept-citric-acid-pectin-hydrolysis-and-microbial-osmotic-plasmolysis.md",
        "category": "concept",
        "name_en": "Citric Acid Pectin Hydrolysis & Microbial Osmotic Plasmolysis",
        "name_ta": "சிட்ரிக் அமில பெக்டின் சிதைவு மற்றும் நுண்ணுயிர் சவ்வூடு பரவல் அழிவு வேதியியல்",
        "era": "Ancient to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "science",
        "summary_en": "Food biochemistry and preservation science of the lime cure: citric acid at six to eight percent of the juice drives the brine below pH 2.5, acid-hydrolysing the protopectin and pectic polysaccharides of the tough white albedo and rind cell walls into soluble pectins so the texture turns tender and translucent, while salt at above fifteen percent sodium chloride raises the water activity gradient into an extreme hypertonic field that draws juice osmotically out of the fruit and simultaneously plasmolyses, dehydrates and lyses the cells of bacterial, yeast and fungal spoilage organisms; the combined acid-plus-salt hurdle, under an anaerobic brine and oil seal, leaves no niche for Clostridium or mould growth and makes refrigeration unnecessary.",
        "summary_ta": "எலுமிச்சைப் பதனத்தின் உணவு உயிர்வேதியியல்: சாற்றில் ஆறு முதல் எட்டு விழுக்காடு உள்ள சிட்ரிக் அமிலம் கரைசலை pH 2.5-க்குக் கீழ் தாழ்த்தி, வெண்சுளை மற்றும் தோலின் உறுதியான செல்சுவர் புரோட்டோபெக்டின்களை நீராற்பகுத்து கரையும் பெக்டினாக மாற்றி மென்மையாக்குகிறது; பதினைந்து விழுக்காட்டுக்கு மேல் சோடியம் குளோரைடு உருவாக்கும் கடுமையான அதிசவ்வழுத்தம் பழத்தின் சாற்றை வெளியே இழுத்து, அதே நேரம் பாக்டீரியா, ஈஸ்ட், பூஞ்சை ஆகியவற்றின் செல்களை நீரிழக்கச் செய்து சுருக்கி (பிளாஸ்மாலிசிஸ்) அழிக்கிறது; அமிலம்-உப்பு இரட்டைத் தடை மற்றும் காற்றில்லாச் சூழல் கெடுதலை முற்றிலும் தடுக்கிறது.",
        "sources": [
            "Journal of Food Science and Technology, Acidified Salt Preservation Studies",
            "Central Food Technological Research Institute, Traditional Indian Pickles",
            "Fundamentals of Food Microbiology, Hurdle Technology Chapters"
        ],
        "content": "# Citric Acid Pectin Hydrolysis & Microbial Osmotic Plasmolysis\n\nThe lime cure works by stacking **two hurdles no spoilage organism can cross**: extreme acid and extreme salt.\n\n### 1. Acid and Pectin (*அமிலமும் பெக்டினும்*)\n- Lime juice carries **6-8% citric acid**, taking the jar brine **below pH 2.5**, far under the pH 4.6 floor for *Clostridium botulinum*.\n- That acid slowly **hydrolyses the protopectin and pectic polysaccharides** of the tough white **albedo** and rind cell walls into **soluble pectins**. The rind loses rigidity and bitterness and turns **tender and translucent**: the chemistry behind the softening the pickler watches for.\n\n### 2. Salt and Osmosis (*உப்பும் சவ்வூடுபரவலும்*)\n- At **>15% NaCl** the brine is an **extreme hypertonic** medium with low **water activity**. Water leaves the fruit by **osmosis**, which is how the jar fills with brine nobody poured in.\n- The same gradient **plasmolyses** bacteria, yeasts and moulds: their cytoplasm shrinks from the wall, they dehydrate and lyse.\n\n### 3. The Combined Hurdle\n- Acid, salt, **anaerobic submersion** and the **oil cap** together leave **no ecological niche** for spoilage, which is why an opened jaadi needs no refrigeration and keeps for years.\n"
    },
    {
        "slug": "concept-sankarankovil-black-red-soil-ecotone-and-acid-citrus-orchard-terroir",
        "file": "concept-sankarankovil-black-red-soil-ecotone-and-acid-citrus-orchard-terroir.md",
        "category": "concept",
        "name_en": "Sankarankovil Black-Red Soil Ecotone & Acid Citrus Orchard Terroir",
        "name_ta": "சங்கரன்கோவில் கரிசல்-செம்மண் நிலவியல் மற்றும் எலுமிச்சைத் தோட்ட புவியியல்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Agronomic and pedological terroir of the acid lime belt around Sankarankovil and Puliyangudi, the 'Lemon City' of Tenkasi and Tirunelveli districts: a transitional ecotone where black cotton karisal soils meet gravelly red laterite loams, giving well-drained, calcium-rich, slightly alkaline root zones that citrus prefers; bright semi-arid sunshine with high diurnal temperature range; dry desiccating western winds spilling through the Shencottah gap; and scant, well-spread rainfall under well and borewell irrigation, a combination that yields thin-skinned, heavy fruit with dense aromatic peel essential oil glands, high juice recovery and strong citric acid titre, which is exactly what the salt cure demands.",
        "summary_ta": "தென்காசி-திருநெல்வேலி மாவட்டங்களின் 'எலுமிச்சை நகரம்' புளியங்குடி மற்றும் சங்கரன்கோவில் எலுமிச்சை வளையத்தின் வேளாண்-மண்ணியல் தனித்தன்மை: கரிசல் கருமணும் சரளைக் கலந்த செம்மண்ணும் சந்திக்கும் இடைநிலை மண்டலம், நீர் வடியும் சுண்ணாம்புச் சத்துள்ள சற்றே காரத்தன்மை கொண்ட வேர்ப்பகுதி; கடுமையான வெயிலும் பெரிய பகல்-இரவு வெப்ப வேறுபாடும்; செங்கோட்டை வாயில் வழியே வீசும் வறண்ட மேல்காற்று; குறைந்த மழையும் கிணற்றுப் பாசனமும் — இவை மெல்லிய தோல், கனமான பழம், அடர்ந்த நறுமண எண்ணெய்ச் சுரப்பிகள், அதிக சாறு, உயர் சிட்ரிக் அமிலம் கொண்ட பழங்களைத் தருகின்றன.",
        "sources": [
            "Tamil Nadu Soil Survey and Land Use Organisation, Tenkasi District Memoir",
            "Tamil Nadu Agricultural University, Acid Lime Agro-Climatic Zonation",
            "Tirunelveli District Gazetteer"
        ],
        "content": "# Sankarankovil Black-Red Soil Ecotone & Acid Citrus Orchard Terroir\n\nThe lime that pickles best is not grown everywhere. Around **Sankarankovil** and **Puliyangudi**, the **'Lemon City'**, land and weather conspire.\n\n### 1. The Soil Ecotone (*கரிசல்-செம்மண் இடைநிலை*)\n- The belt is a **transition** where **black cotton karisal** soils meet **gravelly red laterite loams**. The mixed, **gravelly, well-drained** profile is **calcium-rich and slightly alkaline** - citrus roots rot in heavy wet clay but thrive here.\n\n### 2. Semi-Arid Sun and Wind (*வெயிலும் மேல்காற்றும்*)\n- **Bright semi-arid sunshine** and a wide **diurnal temperature range** concentrate sugars and acids; **dry western winds** spilling through the **Shencottah gap** keep the canopy free of fungal disease and thin the rind.\n\n### 3. Water Discipline (*நீர் முறை*)\n- Rain is scant and well spread; orchards run on **wells and borewells** with measured irrigation. Controlled water stress before flowering sets heavy fruiting.\n\n### 4. What the Terroir Yields\n- The result is fruit that is **thin-skinned and heavy**, with **dense aromatic peel oil glands**, **high juice recovery** and a **strong citric acid titre** - precisely the fruit the salt cure needs.\n"
    },
    {
        "slug": "concept-sangam-culinary-oorkkai-gastronomy-and-anti-nausea-digestive-therapeutics",
        "file": "concept-sangam-culinary-oorkkai-gastronomy-and-anti-nausea-digestive-therapeutics.md",
        "category": "concept",
        "name_en": "Sangam Culinary Oorkkai Gastronomy & Anti-Nausea Digestive Therapeutics",
        "name_ta": "சங்க கால ஊறுகாய் உணவுப் பண்பாடு மற்றும் பித்த வாந்தி தீர்க்கும் செரிமான மருத்துவம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Cultural gastronomy and Siddha therapeutics of oorkkai, the Tamil word literally meaning fruit steeped and soaked in salt brine: the salted lime quarter as the appetiser that triggers salivary and gastric secretion before a meal and as the indispensable palate-cleanser served at the edge of the classical banana-leaf feast between rich courses; its use in Siddha medicine to quell morning sickness in pregnancy, travel and sea nausea, bilious vomiting and loss of appetite; its role in balancing the kapha and pitta humours by countering phlegm with sourness and salt; and its place as the frugal traveller's and farmer's relish that makes plain millet or rice palatable.",
        "summary_ta": "'ஊறுகாய்' என்னும் சொல்லின் பொருளே உப்புக் கரைசலில் ஊறிய பழம்; அதன் உணவுப் பண்பாடும் சித்த மருத்துவப் பயனும்: உணவுக்கு முன் உமிழ்நீரையும் இரைப்பை நீரையும் சுரக்கத் தூண்டும் பசிதூண்டி, வாழையிலை விருந்தில் செழிப்பான படையல்களுக்கு நடுவே நாவைச் சுத்திகரிக்கும் இன்றியமையாத இணை; கர்ப்ப காலப் பித்த வாந்தி, பயண-கடற்பயண குமட்டல், பசியின்மை ஆகியவற்றைத் தீர்க்கும் சித்த மருந்து; புளிப்பும் உப்பும் கபத்தையும் பித்தத்தையும் சமன்படுத்தும் தத்துவம்; எளிய கேழ்வரகு, சோற்றுக்கு ருசி சேர்க்கும் பயணி-உழவன் தொட்டுக்கொள்ளி.",
        "sources": [
            "Siddha Pathartha Guna Chintamani on Oorkkai Preparations",
            "Gunapadam Mooligai Vagupu, Siddha Materia Medica",
            "Ethnographic Notes on Tamil Banana-Leaf Feast Order"
        ],
        "content": "# Sangam Culinary Oorkkai Gastronomy & Anti-Nausea Digestive Therapeutics\n\nThe Tamil word **ஊறுகாய்** (*oorkkai*) says what it is: **a fruit left to soak and steep** in salt brine.\n\n### 1. Place at the Feast (*விருந்து வரிசை*)\n- On the banana leaf the oorkkai is served at the **top edge**, a dab beside the salt. Taken first, its **sour-salt shock starts salivary and gastric secretion** and wakes appetite; taken between rich courses, it is the **palate-cleanser** that cuts ghee, coconut and fat.\n\n### 2. Siddha Therapeutics (*சித்த மருத்துவம்*)\n- Siddha texts give salted lime for **bilious vomiting**, **morning sickness in pregnancy**, **travel and sea nausea**, and **loss of appetite**; a wedge is sucked slowly or steeped in warm water.\n- In humoral terms, **sourness and salt counter kapha phlegm and settle aggravated pitta**, restoring digestive fire without heating medicines.\n\n### 3. The Frugal Relish (*பயணி உணவு*)\n- For traveller, soldier and farmer, a little oorkkai in a leaf packet made **plain millet gruel or cold rice** a meal; it needed no cooking, no vessel and never spoiled on the road.\n"
    },
    {
        "slug": "institution-sankarankovil-traditional-citrus-cultivators-and-pickling-cottages",
        "file": "institution-sankarankovil-traditional-citrus-cultivators-and-pickling-cottages.md",
        "category": "institution",
        "name_en": "Sankarankovil Traditional Citrus Cultivators & Pickling Cottages",
        "name_ta": "சங்கரன்கோவில் பாரம்பரிய எலுமிச்சை விவசாயிகள் மற்றும் ஊறுகாய்ப் பட்டறைகள்",
        "era": "Modern Era",
        "year_start": 1930,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Collective institutions of the Tenkasi acid lime economy: hereditary orchard farming families and registered horticultural cooperatives around Sankarankovil and Puliyangudi; the daily dawn wholesale citrus mandi auctions where commission agents bid for sack lots of lime by heap and count; women-run family pickling cottage clusters that cross-cut, salt, sun-cure and bottle oorkkai in courtyard jaadi lines as a household livelihood; lorry transport and cold-chain-free regional distribution networks that carry genuine brine-cured lime pickle and lime vathal to Madurai, Chennai, Kerala and across southern India; and the self-help groups and GI-style provenance claims that defend the Puliyangudi lime name.",
        "summary_ta": "தென்காசி எலுமிச்சைப் பொருளாதாரத்தின் கூட்டு அமைப்புகள்: சங்கரன்கோவில், புளியங்குடி சுற்றியுள்ள பரம்பரைத் தோட்டக் குடும்பங்களும் பதிவுபெற்ற தோட்டக்கலைக் கூட்டுறவுச் சங்கங்களும்; விடியற்காலை மொத்த விற்பனை எலுமிச்சை மண்டி ஏலங்கள்; முற்றத்து ஜாடி வரிசைகளில் பழத்தை நறுக்கி, உப்பிட்டு, வெயிலில் ஊறவைத்து, புட்டியில் அடைக்கும் பெண்கள் நடத்தும் குடும்ப ஊறுகாய்ப் பட்டறைக் கூட்டங்கள்; மதுரை, சென்னை, கேரளம் உள்ளிட்ட தென்னிந்தியா முழுதும் உப்புக் கரைசல் ஊறுகாயையும் வத்தலையும் கொண்டுசெல்லும் லாரி விநியோக வலையமைப்புகள்; புளியங்குடி எலுமிச்சைப் பெயரைக் காக்கும் சுயஉதவிக் குழுக்கள்.",
        "sources": [
            "Tamil Nadu Horticulture Department Records, Tenkasi District",
            "Tamil Nadu Cooperative Department Records, Sankarankovil",
            "Oral Testimony of Puliyangudi Lime Mandi Commission Agents"
        ],
        "content": "# Sankarankovil Traditional Citrus Cultivators & Pickling Cottages\n\nAround **Sankarankovil** the lime is grown, auctioned and cured by three linked sets of institutions.\n\n### 1. Orchard Families and Cooperatives (*தோட்டக் குடும்பங்கள்*)\n- **Hereditary orchard families** hold small irrigated lime gardens, grafted stock and well shares; **registered horticultural cooperatives** supply inputs, credit and advice.\n\n### 2. The Mandi (*எலுமிச்சை மண்டி*)\n- At dawn, **wholesale citrus mandis** at **Puliyangudi** and **Sankarankovil** auction the night's harvest. **Commission agents** bid for sack lots by heap and count and load lorries by mid-morning.\n\n### 3. Pickling Cottages (*ஊறுகாய்ப் பட்டறை*)\n- Clusters of **women-run family cottages** buy the small and off-grade fruit cheap, **cross-cut, salt, sun-cure and bottle** it in courtyard **jaadi** lines. The work is seasonal, household-based and a principal **women's livelihood**.\n\n### 4. Distribution and Name (*விநியோகமும் பெயரும்*)\n- Lorry networks carry **genuine brine-cured lime pickle and vathal** to Madurai, Chennai, Kerala and beyond with **no cold chain**; self-help groups and provenance claims defend the **Puliyangudi lime** name against outside fruit.\n"
    },
    {
        "slug": "place-sankarankovil-ancient-pandya-elumichai-haven",
        "file": "place-sankarankovil-ancient-pandya-elumichai-haven.md",
        "category": "place",
        "name_en": "Sankarankovil: Ancient Pandya Citrus & Salt-Cured Elumichai Haven",
        "name_ta": "சங்கரன்கோவில் - பண்டைய பாண்டியர் கால எலுமிச்சை மற்றும் ஊறுகாய்ப் பதனத் தளம்",
        "era": "Medieval to Modern Era",
        "year_start": 1000,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Sankarankovil (lat 9.1667, lng 77.5333), an ancient Pandya-country temple town in Tenkasi district of southern Tamil Nadu, built around the historic Sankaranarayanar Temple that joins Shiva and Vishnu in a single icon and draws the Aadi Thapasu festival crowds, set in dry semi-arid mullai scrub and karisal plains below the Western Ghats between Rajapalayam and Tirunelveli, and ringed by the most productive acid-lime citrus orchard tracts in Tamil Nadu together with neighbouring Puliyangudi, the 'Lemon City', making the town the trading and salt-curing capital of the Tamil lime pickle.",
        "summary_ta": "சங்கரன்கோவில் (அட்சரேகை 9.1667, தீர்க்கரேகை 77.5333), தென் தமிழகத் தென்காசி மாவட்டத்தில் அமைந்த பண்டைய பாண்டிய நாட்டுக் கோயில் நகரம்; சிவனையும் திருமாலையும் ஒரே திருமேனியில் இணைக்கும் வரலாற்றுச் சிறப்புமிக்க சங்கரநாராயணர் கோயிலும் ஆடித் தபசு விழாவும் சூழ்ந்தது; மேற்குத் தொடர்ச்சி மலையடிவாரத்தின் வறண்ட முல்லை நிலமும் கரிசல் சமவெளியும் கொண்டது; அடுத்துள்ள 'எலுமிச்சை நகரம்' புளியங்குடியுடன் சேர்ந்து தமிழ்நாட்டின் மிகச் செழிப்பான எலுமிச்சைத் தோட்டப் பகுதியாகவும், எலுமிச்சை ஊறுகாய் வணிகத் தலைநகராகவும் விளங்குகிறது.",
        "sources": [
            "Tirunelveli District Gazetteer",
            "Tenkasi District Statistical Handbook",
            "Epigraphical Reports on Sankaranarayanar Temple Inscriptions"
        ],
        "content": "# Sankarankovil: Ancient Pandya Citrus & Salt-Cured Elumichai Haven\n\n**Sankarankovil** (சங்கரன்கோவில், `lat 9.1667, lng 77.5333`) stands in **Tenkasi district**, old **Pandya country**, in the dry plains below the Western Ghats between Rajapalayam and Tirunelveli.\n\n### 1. The Temple Town (*கோயில் நகரம்*)\n- The town grew around the **Sankaranarayanar Temple**, where **Shiva and Vishnu share a single icon**, and fills each year for the **Aadi Thapasu** festival. Its inscriptions record medieval Pandya and Nayak endowments.\n\n### 2. Mullai Scrub and Karisal Plain\n- Around it lies **semi-arid mullai** scrub and **karisal** black-soil plain, hot and bright, watered by wells and the short north-east rains.\n\n### 3. The Lime Country (*எலுமிச்சை நாடு*)\n- Sankarankovil and neighbouring **Puliyangudi**, called the **'Lemon City'**, hold the **most productive acid-lime orchard tracts in Tamil Nadu**. Lime moves from orchard to mandi to courtyard **jaadi** within a day, making the town the **salt-curing and trading capital** of Tamil lime pickle.\n"
    },
    {
        "slug": "text-sangam-corpus-perumpanarruppadai-on-salted-sour-citrus-oorkkai",
        "file": "text-sangam-corpus-perumpanarruppadai-on-salted-sour-citrus-oorkkai.md",
        "category": "text",
        "name_en": "Sangam Corpus: Perumpanarruppadai on Salted Sour Citrus Oorkkai",
        "name_ta": "சங்க இலக்கியம் - பெரும்பாணாற்றுப்படையில் உப்பிட்ட புளிப்பு ஊறுகாய் பதிவுகள்",
        "era": "Sangam Era",
        "year_start": -300,
        "year_end": 300,
        "thinai": "texts",
        "summary_en": "Earliest Tamil literary attestation of pickling: Perumpanarruppadai of the Pattuppattu, in its lines on the hospitality of the herding and farming tracts around line 305 to 310, shows weary bards and travellers set down and fed steaming white millet and rice with salted, soured and cured fruit relishes (oorkkai) prepared with fragrant herbs and leaves beside curd and ghee; read with comparable passages in Purananuru, Akananuru and the later Perunkathai and Silappadikaram, and with Tolkappiyam-era words for salting and steeping, the poem establishes the antiquity of the Tamil salt-cure and pickling arts well before the common era.",
        "summary_ta": "தமிழில் ஊறுகாய்க்குக் கிடைக்கும் தொன்மையான இலக்கியச் சான்று: பத்துப்பாட்டில் ஒன்றான பெரும்பாணாற்றுப்படை, முல்லை-மருத நிலத்து விருந்தோம்பலைப் பாடும் 305-310 அடிகளில், களைத்த பாணரையும் வழிப்போக்கரையும் அமரவைத்து ஆவி பறக்கும் வெண்மையான வரகு-நெல் சோற்றுடன், நறுமண இலைகளும் மூலிகைகளும் சேர்த்து உப்பிட்டுப் புளிக்கவைத்த ஊறுகாயையும் தயிர், நெய்யையும் படைப்பதைச் சித்திரிக்கிறது; புறநானூறு, அகநானூறு, சிலப்பதிகாரப் பதிவுகளுடன் சேர்த்துப் படிக்கும்போது தமிழ் உப்புப் பதனக் கலையின் பழமை உறுதியாகிறது.",
        "sources": [
            "Perumpanarruppadai (Pattuppattu, Kadiyalur Uruththirangannanar)",
            "Purananuru and Akananuru Anthologies",
            "Nachinarkkiniyar Commentary on Pattuppattu"
        ],
        "content": "# Sangam Corpus: Perumpanarruppadai on Salted Sour Citrus Oorkkai\n\nTamil pickling is older than its recipes: it is **in the Sangam corpus**.\n\n### 1. The Passage (*பெரும்பாணாற்றுப்படை, அடி 305-310*)\n- **Perumpanarruppadai**, one of the **Pattuppattu** guide-poems, sends a bard from patron to patron through each landscape. In the lines around **305-310** on the hospitality of the herding and farming tracts, weary **bards and travellers** are seated, washed and fed **steaming white millet and rice**, served with **salted, soured and cured fruit relishes** (*oorkkai*) made with **fragrant leaves and herbs**, beside **curd and ghee**.\n- The poem's interest is **ordinary food**: what a poor household could set before a guest and keep through the dry months.\n\n### 2. Corroborating Texts (*ஒப்புநோக்கு*)\n- **Purananuru** and **Akananuru** speak of salt, sourness and preserved relishes in the traveller's meal; **Silappadikaram** and the later **Perunkathai** list pickles among city provisions; commentaries such as **Nachinarkkiniyar's** gloss the words for **salting and steeping**.\n\n### 3. Why It Matters\n- Together these attest that **salt-cured sour-fruit oorkkai was a settled Tamil domestic art before the common era**, not a medieval or colonial import.\n"
    }
]

EDGES = [
    [
        "technology-acid-lime-cross-incising-rock-salt-rubbing-and-ceramic-jar-packing",
        "produces",
        "artifact-glossy-amber-salt-cured-elumichai-pickles-and-dry-salted-lime-vathal",
        "material_culture",
        "Classical to Modern Era",
        "Cross-incised, rock-salt-rubbed limes cured in jaadi crocks become amber salt-cured oorkkai",
        "Culinary Field Documentation"
    ],
    [
        "technology-aerobic-solar-vathal-curing-and-spiced-gingelly-oil-tempering",
        "produces",
        "artifact-glossy-amber-salt-cured-elumichai-pickles-and-dry-salted-lime-vathal",
        "material_culture",
        "Classical to Modern Era",
        "Solar basking yields leathery lime vathal and oil tempering seals the shelf-stable pickle",
        "Culinary Field Documentation"
    ],
    [
        "technology-acid-lime-cross-incising-rock-salt-rubbing-and-ceramic-jar-packing",
        "uses_tool",
        "artifact-glazed-stoneware-uppu-jaadi-crocks-and-sun-basking-wooden-trays",
        "material_culture",
        "Medieval to Modern Era",
        "Salted limes are packed into acid-proof glazed stoneware uppu jaadi crocks and cloth-tied",
        "Ceramics Survey"
    ],
    [
        "technology-aerobic-solar-vathal-curing-and-spiced-gingelly-oil-tempering",
        "uses_tool",
        "artifact-glazed-stoneware-uppu-jaadi-crocks-and-sun-basking-wooden-trays",
        "material_culture",
        "Medieval to Modern Era",
        "Jars are sun-basked and turned with wooden marakkarandi ladles; wedges dry on teak trays",
        "Ceramics Survey"
    ],
    [
        "technology-acid-lime-cross-incising-rock-salt-rubbing-and-ceramic-jar-packing",
        "applies_concept",
        "concept-citric-acid-pectin-hydrolysis-and-microbial-osmotic-plasmolysis",
        "material_culture",
        "Ancient to Modern Era",
        "Rock-salt rubbing exploits hypertonic osmosis to draw self-generated citric brine from the fruit",
        "Food Science Analysis"
    ],
    [
        "technology-aerobic-solar-vathal-curing-and-spiced-gingelly-oil-tempering",
        "applies_concept",
        "concept-citric-acid-pectin-hydrolysis-and-microbial-osmotic-plasmolysis",
        "material_culture",
        "Ancient to Modern Era",
        "Solar maturation drives citric acid hydrolysis of albedo pectins into tender translucent rind",
        "Food Science Analysis"
    ],
    [
        "concept-sankarankovil-black-red-soil-ecotone-and-acid-citrus-orchard-terroir",
        "supplies",
        "technology-acid-lime-cross-incising-rock-salt-rubbing-and-ceramic-jar-packing",
        "material_culture",
        "Classical to Modern Era",
        "Karisal-red soil ecotone orchards yield the thin-skinned high-acid limes the salt cure requires",
        "Soil Survey"
    ],
    [
        "institution-sankarankovil-traditional-citrus-cultivators-and-pickling-cottages",
        "located_in",
        "place-sankarankovil-ancient-pandya-elumichai-haven",
        "material_culture",
        "Modern Era",
        "Orchard cooperatives, lime mandis and pickling cottages cluster in Sankarankovil and Puliyangudi",
        "Horticulture Department Records"
    ],
    [
        "technology-acid-lime-cross-incising-rock-salt-rubbing-and-ceramic-jar-packing",
        "located_in",
        "place-sankarankovil-ancient-pandya-elumichai-haven",
        "material_culture",
        "Medieval to Modern Era",
        "Courtyard jaadi lines of the salt cure fill the lime country around Sankarankovil",
        "Field Survey"
    ],
    [
        "text-sangam-corpus-perumpanarruppadai-on-salted-sour-citrus-oorkkai",
        "documents",
        "concept-sangam-culinary-oorkkai-gastronomy-and-anti-nausea-digestive-therapeutics",
        "material_culture",
        "Sangam Era",
        "Perumpanarruppadai records salted sour oorkkai served to travellers with millet rice",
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
