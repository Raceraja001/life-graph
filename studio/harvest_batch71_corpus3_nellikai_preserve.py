#!/usr/bin/env python3
"""
Harvester: Batch 71 Corpus 3 - Ancient Tamil Gooseberry Nellikai Honey-Soaking & Preserve Confectionery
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
        "slug": "technology-wild-amla-perforation-brining-tannin-leaching-and-honey-infusion",
        "file": "technology-wild-amla-perforation-brining-tannin-leaching-and-honey-infusion.md",
        "category": "technology",
        "name_en": "Wild Amla Micro-Needle Perforation, Brine Leaching & Forest Honey Slow-Infusion",
        "name_ta": "காட்டு நெல்லிக்காய் நுண் ஊசித் துளையிடல், உவர்நீர் துவர்ப்பு நீக்கம் மற்றும் காட்டுத்தேன் மெதுவான ஊறவைப்பு முறை",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "Primary honey-preserve craft of the Athoor and Sirumalai foothills: selecting small, hard, heavy wild gooseberries (Phyllanthus emblica, kaattu nellikai) with six vertical ribs at full greenish-yellow maturity, pricking every fruit all over with fine bone and bamboo micro-needles so that hundreds of capillary channels pierce the dense flesh down to the stone, steeping the perforated fruit for three to seven days in coarse rock-salt brine with turmeric to leach out the harsh hydrolysable tannins and puckering astringency (thuvarppu) while firming the pulp, draining and briefly steam-wilting the fruit on bamboo trays, and then layering it in an unglazed terracotta crock under full immersion in raw unheated Sirumalai cliff forest honey, cloth-tied and left in cool shade for forty to forty-eight days so that honey diffuses inward through every needle track until the saturated fruit sinks and turns translucent as thein nellikai.",
        "summary_ta": "ஆத்தூர் மற்றும் சிறுமலை அடிவாரத்தின் அடிப்படைத் தேன் பதப்படுத்தும் கைவினை: ஆறு வரிகள் கொண்ட சிறிய, கெட்டியான, கனமான காட்டு நெல்லிக்காய்களை (Phyllanthus emblica) பச்சை-மஞ்சள் பக்குவத்தில் தேர்ந்து, எலும்பு மற்றும் மூங்கில் நுண் ஊசிகளால் கொட்டை வரை நூற்றுக்கணக்கான நுண்குழாய்த் துளைகள் விழுமாறு முழுவதும் குத்தி, மூன்று முதல் ஏழு நாள் கல் உப்பு உவர்நீரிலும் மஞ்சள் நீரிலும் ஊறவைத்து கடுமையான டானின் துவர்ப்பை நீக்கி சுளையை இறுக்கி, வடித்து மூங்கில் தட்டில் ஆவியில் சற்றே வதக்கி, பின்னர் மெருகிடாத மண்பானையில் அடுக்கி சிறுமலைக் காட்டுத் தேனில் முழுமையாக மூழ்கவைத்து, துணி கட்டி நிழலில் நாற்பது முதல் நாற்பத்தெட்டு நாள் வைத்து, ஒவ்வொரு ஊசித் துளை வழியேயும் தேன் உள்நோக்கிப் பரவி காய் ஒளிபுகுந்து அடியில் அமிழும் 'தேன் நெல்லி' ஆகும் முறை.",
        "sources": [
            "Siddha Pathartha Guna Chintamani on Nellikai Kalpa Preparations",
            "Tamil Nadu Agricultural University, Post-Harvest Handling of Aonla",
            "Oral Testimony of Athoor and Sirumalai Honey-Preserve Matriarchs"
        ],
        "content": "# Wild Amla Micro-Needle Perforation, Brine Leaching & Forest Honey Slow-Infusion\n\nThe wild gooseberry (**காட்டு நெல்லிக்காய்**, *kaattu nellikai*, *Phyllanthus emblica*) will not take honey on its own: its flesh is **dense, fibrous and locked shut by tannin**. The Athoor craft opens the fruit with **needles**, strips its astringency with **salt water**, and then lets **raw forest honey walk in slowly**.\n\n### 1. Choosing the Fruit (*காய் தேர்தல்*)\n- The forager picks **small, hard, heavy wild fruit** with the **six vertical ribs** clearly marked, at the turn from green to greenish-yellow in **Thai and Maasi** (January to March). Large soft grafted fruit is passed over: it collapses in honey.\n- Fruit is **wiped, never scrubbed**, and sorted by size so one crock cures evenly.\n\n### 2. Micro-Needle Perforation (*ஊசித் துளையிடல்*)\n- Each gooseberry is **pricked all over** with a fine **bone or bamboo micro-needle**, or rolled on a **needle-studded board**, until **hundreds of capillary channels** run from skin to stone.\n- The holes do two things: they let **brine carry tannin out**, and later let **honey diffuse in**. Unperforated fruit floats and stays raw at the core forever.\n\n### 3. Brine Leaching of Tannin (*உவர்நீர் ஊறல்*)\n- The pricked fruit is steeped **three to seven days in coarse rock-salt brine** (*kal uppu*) tinted with **turmeric**, the water **changed daily** as it darkens with leached **hydrolysable tannins, gallic acid and ellagitannins**.\n- Salt simultaneously **firms the pulp** by partial plasmolysis, so the fruit holds its shape; the harsh **puckering astringency** (*துவர்ப்பு*) falls away and a clean sourness remains.\n\n### 4. Steam-Wilting and Draining\n- Fruit is drained, given a **brief steam-wilting** over boiling water on **bamboo trays** until the skin just loses its squeak, then **shade-dried** so no free surface water enters the honey and starts fermentation.\n\n### 5. Forest Honey Slow-Infusion (*காட்டுத்தேன் ஊறவைப்பு*)\n- The fruit is **layered into an unglazed terracotta crock** and **wholly immersed in raw, unheated Sirumalai cliff honey** gathered from *Apis dorsata* rock combs. Honey must stand **two fingers above** the topmost fruit.\n- The mouth is **cloth-tied** and the crock kept in **cool shade for forty to forty-eight days**, shaken gently every few days. Honey, being **hypertonic**, pulls fruit water out and pushes sugars in through the needle tracks.\n- The cure is read by **flotation**: fruit floats while light, and **sinks when saturated**. The sunk, **translucent amber** gooseberry is **தேன் நெல்லி** (*thein nellikai*), eaten one a morning, the thinned aromatic honey kept as a tonic syrup."
    },
    {
        "slug": "technology-solar-nellikai-murabba-candying-and-earthen-pot-syrup-aging",
        "file": "technology-solar-nellikai-murabba-candying-and-earthen-pot-syrup-aging.md",
        "category": "technology",
        "name_en": "Aerobic Solar Murabba Glazing, Jaggery Syrup Candying & Earthen Matka Anaerobic Aging",
        "name_ta": "சூரிய ஒளி நெல்லி முரப்பா மினுமினுப்பாக்கல், வெல்லப்பாகு பதப்படுத்தல் மற்றும் மண்பானை முதிர்வாக்கல் தொழில்நுட்பம்",
        "era": "Medieval to Modern Era",
        "year_start": 1000,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "Sugar-preserve and maturation stage of the Athoor gooseberry craft: candying the perforated, tannin-leached fruit by step-wise ascending syrup strength, simmering it in palm jaggery and cane jaggery syrup taken successively to half-string, one-string and two-string consistency (oru kambi pagu) over three to seven days so sucrose replaces cell water gradually without shrivelling the fruit, basking the open bronze uruli pans and trays in direct morning sun through the day to glaze the surface and cover them at night against dew, finishing with cardamom, dry ginger, pepper and saffron, and then sealing the candied fruit and its heavy syrup into a mud-luted earthen matka buried in paddy husk or ash for anaerobic aging over months while sucrose inverts, syrup darkens and the preserve deepens into medicinal nellikai lehyam.",
        "summary_ta": "ஆத்தூர் நெல்லிக் கைவினையின் சர்க்கரைப் பதனம் மற்றும் முதிர்வுப் படி: துளையிட்டு துவர்ப்பு நீக்கிய காயை, பனை வெல்லம் மற்றும் கரும்பு வெல்லப் பாகில் அரைக்கம்பி, ஒருகம்பி, இருகம்பி பதம் வரை படிப்படியாக உயர்த்தி மூன்று முதல் ஏழு நாள் கொதிக்கவிட்டு, காய் சுருங்காமல் சர்க்கரை செல் நீரை இடம்பெயர்த்து; திறந்த வெண்கல உருளியையும் தட்டுகளையும் நாள் முழுதும் காலை வெயிலில் காட்டி மேற்பரப்பை மினுமினுப்பாக்கி, இரவில் பனி விழாமல் மூடி; ஏலம், சுக்கு, மிளகு, குங்குமப்பூ சேர்த்து நிறைவு செய்து; பின் சுவறிய பாகுடன் மண்பானையில் இட்டு களிமண்ணால் வாய் அடைத்து நெல் உமி அல்லது சாம்பலில் புதைத்து மாதங்கள் காற்றில்லாமல் முதிர்விக்கும் முறை — சுக்ரோஸ் தலைகீழாகி பாகு கருத்து மருத்துவ நெல்லி லேகியமாகும்.",
        "sources": [
            "Siddha Pathartha Guna Chintamani on Nellikai Kalpa Preparations",
            "Central Food Technological Research Institute, Traditional Indian Preserves and Murabba",
            "Oral Testimony of Dindigul Traditional Confectionery Cottages"
        ],
        "content": "# Aerobic Solar Murabba Glazing, Jaggery Syrup Candying & Earthen Matka Anaerobic Aging\n\nHoney is one road; **jaggery syrup and the sun** are the other. The sugar road gives **நெல்லி முரப்பா** (*nellikai murabba*) and the dark medicinal **லேகியம்** (*lehyam*).\n\n### 1. Step-Wise Syrup Candying (*படிப்படி பாகு ஏற்றம்*)\n- The pricked, brine-leached fruit goes first into a **thin, weak syrup** of **palm jaggery** (*karuppatti*) or cane jaggery (*vellam*), strained of grit.\n- Over **three to seven days** the pan is taken to **half-string, then one-string, then two-string consistency** (*அரைக்கம்பி, ஒரு கம்பி, இரு கம்பி பதம்*), the fruit resting in the cooling syrup overnight each time.\n- The ascent must be **gradual**: dropped into heavy syrup at once, the fruit **shrivels and case-hardens**. Raised step by step, sucrose **replaces cell water** while the fruit stays plump.\n\n### 2. Aerobic Solar Glazing (*வெயில் மினுமினுப்பு*)\n- The open **bronze uruli** and the drying trays are set in **direct morning sun** and left through the day, so surface moisture evaporates and the fruit takes a **hard glossy glaze**. Pans are **covered at night** against dew, which would dilute the syrup and invite mould.\n- Candy sugar crystallises on the skin of the drier batches: the **sugar-crusted nellikai mittai** of village shops.\n\n### 3. Finishing Spices (*நறுமணம் சேர்த்தல்*)\n- At the last boil the maker folds in **cardamom, dry ginger (sukku), pepper, long pepper** and sometimes **saffron**, and for the medicinal grade **ghee and honey added only off the fire**.\n\n### 4. Anaerobic Matka Aging (*மண்பானை முதிர்வு*)\n- Fruit and heavy syrup are packed into an **earthen matka**, the mouth **luted shut with clay and cloth**, and the pot **buried in paddy husk or ash** in a cool store room for **three to twelve months**.\n- Sealed from air, **sucrose inverts** slowly to glucose and fructose, the syrup **darkens and thickens**, flavours marry, and the preserve matures into the thick black **nellikai lehyam** prescribed by the spoon in Siddha practice."
    },
    {
        "slug": "artifact-glazed-honey-soaked-translucent-nellikai-confections-and-syrups",
        "file": "artifact-glazed-honey-soaked-translucent-nellikai-confections-and-syrups.md",
        "category": "artifact",
        "name_en": "Translucent Honey-Impregnated Amla Confections, Thein Nellikai & Medicinal Tonics",
        "name_ta": "ஒளிபுகும் தேன் நெல்லிக்காய்ப் பதார்த்தங்கள், தேன் நெல்லி மிட்டாய்கள் மற்றும் மருத்துவ லேகியங்கள்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "The finished preserved artifacts of the Athoor gooseberry craft: whole translucent amber honey-impregnated gooseberries (thein nellikai) that have sunk in the crock, their six ribs still sharp, the flesh yielding and sweet-sour with the astringency gone and every needle track filled with honey, eaten one at dawn as a longevity rasayana; the glossy hard-glazed jaggery murabba and sugar-crusted nellikai mittai confections of village shops; the thinned aromatic infusion honey decanted as a tonic syrup for cough and throat; and the thick black spiced nellikai lehyam aged in earthen pots and taken by the spoon, all of them keeping for years in a corked jar without refrigeration or any added preservative.",
        "summary_ta": "ஆத்தூர் நெல்லிக் கைவினையின் நிறைவுப் பொருட்கள்: பானையின் அடியில் அமிழ்ந்த, ஆறு வரிகளும் தெளிவாகத் தெரியும், ஒளிபுகும் பொன்னிற தேன் ஊறிய முழு நெல்லிக்காய்கள் (தேன் நெல்லி) — துவர்ப்பு அகன்று, ஒவ்வொரு ஊசித் துளையும் தேனால் நிரம்பி, இனிப்பும் புளிப்பும் கலந்து மெத்தெனக் கனியும்; விடியலில் ஒன்று உண்ணப்படும் நீண்ட ஆயுள் ரசாயனம்; கடைகளில் விற்கும் பளபளக்கும் வெல்ல முரப்பா மற்றும் சர்க்கரைப் படிந்த நெல்லி மிட்டாய்கள்; இருமலுக்கும் தொண்டைக்கும் வடிகட்டி எடுக்கப்படும் நறுமண ஊறுதேன் சிரப்; மண்பானையில் முதிர்ந்த கரும்பச்சை நெல்லி லேகியம் — குளிர்சாதனமோ வேறு பதார்த்தமோ இன்றி ஆண்டுகள் கெடாமல் நிற்கும்.",
        "sources": [
            "Central Food Technological Research Institute, Traditional Indian Preserves and Murabba",
            "Tamil Nadu Culinary Heritage Documentation Project",
            "Oral Testimony of Athoor and Sirumalai Honey-Preserve Matriarchs"
        ],
        "content": "# Translucent Honey-Impregnated Amla Confections, Thein Nellikai & Medicinal Tonics\n\nOne fruit, four finished artifacts: **honey-soaked whole fruit, candied murabba, infusion syrup, and aged lehyam**.\n\n### 1. Thein Nellikai (*தேன் நெல்லி*)\n- After six or seven weeks in the crock the gooseberry has **sunk to the bottom**, gone **translucent amber**, and its **six ribs still stand sharp** on a yielding body.\n- Bitten, it is **sweet first, then sour, with the astringency entirely gone**; every **needle track is filled with honey** and the stone slips free clean. **One fruit at dawn on an empty stomach** is the household longevity dose.\n\n### 2. Murabba and Mittai (*முரப்பா, மிட்டாய்*)\n- The sugar road gives the **hard-glossy jaggery murabba**, dark and chewy, and the **sugar-crusted nellikai mittai** sold by the piece at temple fairs and bus stands — the sweet that children are given to make the sour fruit welcome.\n\n### 3. Infusion Honey Syrup (*ஊறுதேன் சிரப்*)\n- The honey left in the crock has **thinned with the drawn fruit water** and taken on a **sharp aromatic sourness**. Decanted, it is a **tonic syrup** given in a spoon for **cough, hoarseness and sore throat**, and stirred into warm water as a morning drink.\n\n### 4. Nellikai Lehyam (*நெல்லி லேகியம்*)\n- The matka-aged grade is a **thick, almost black spiced jam** of pounded cured fruit, inverted syrup, ghee, cardamom, pepper and dry ginger — the Tamil household's **kayakalpa confection**, taken by the spoon through the cold months.\n\n### 5. Keeping Quality\n- All four keep **years in a corked jar** in a dark shelf **without refrigeration or any added preservative**: the water activity is simply too low for spoilage organisms to live."
    },
    {
        "slug": "artifact-micro-perforating-bone-needles-and-porous-clay-infusion-crocks",
        "file": "artifact-micro-perforating-bone-needles-and-porous-clay-infusion-crocks.md",
        "category": "artifact",
        "name_en": "Bone & Bamboo Micro-Perforating Needles, Sunlight Drying Trays & Unglazed Terracotta Crocks",
        "name_ta": "எலும்பு மற்றும் மூங்கில் துளையிடும் ஊசிகள், வெயில் உலர்த்தும் தட்டுகள் மற்றும் களிமண் ஊறுகாய்ச் சாடிகள்",
        "era": "Ancient to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "Material toolkit of the Athoor gooseberry preserve household: sharpened deer and goat bone needles and split bamboo splinter needles set in wooden handles or driven as rows into a hardwood pricking board for rolling fruit, wide shallow palmyra-rib and bamboo-splint sun-drying trays and teak platters for steam-wilting and solar glazing, porous unglazed low-fired terracotta crocks and narrow-necked matka pots whose breathing clay wall keeps the honey cool by evaporation, cloth and areca-sheath covers tied with twine and sealed with clay luting, flat river stone weights that hold floating fruit under the honey, long wooden marakkarandi ladles and the heavy cast bronze uruli pan used for syrup boiling.",
        "summary_ta": "ஆத்தூர் நெல்லிப் பதப்படுத்தும் வீட்டின் பொருள் சாதனங்கள்: மான், ஆட்டு எலும்பில் கூர்தீட்டிய ஊசிகளும் பிளந்த மூங்கில் ஊசிகளும் — மரக் கைப்பிடியில் பொருத்தியோ, கெட்டி மரப் பலகையில் வரிசையாக அடித்து காயை உருட்டும் துளைப் பலகையாகவோ; ஆவியில் வதக்கவும் வெயிலில் மினுமினுப்பாக்கவும் பயன்படும் பனை ஈர்க்கு, மூங்கில் ஈர்க்குத் தட்டுகளும் தேக்கு தட்டுகளும்; மெருகிடாத, குறைவெப்பத்தில் சுட்ட நுண்துளை மண் சாடிகளும் குறுகிய கழுத்து மண்பானைகளும் — சுவர் 'மூச்சு விட்டு' ஆவியாதலால் தேனைக் குளிர்விக்கும்; துணி, பாக்கு மட்டை மூடிகள், கயிறு கட்டு, களிமண் அடைப்பு; மிதக்கும் காயை அமிழ்த்தும் தட்டையான ஆற்றுக் கற்கள்; நீள மரக்கரண்டிகள் மற்றும் பாகு காய்ச்சும் கனமான வெண்கல உருளி.",
        "sources": [
            "Government Museum Chennai, South Indian Terracotta and Bronze Collection",
            "Dindigul District Craft and Pottery Survey",
            "Oral Testimony of Athoor and Sirumalai Honey-Preserve Matriarchs"
        ],
        "content": "# Bone & Bamboo Micro-Perforating Needles, Sunlight Drying Trays & Unglazed Terracotta Crocks\n\nThe honey preserve is a **tool craft**: nothing in the kit may be iron, and nothing may be watertight glaze.\n\n### 1. The Needles and the Pricking Board (*ஊசிகள், துளைப் பலகை*)\n- The oldest perforator is a **sharpened deer or goat bone needle** rubbed to a point on stone; beside it the **split bamboo splinter needle**, cheap and replaced daily.\n- Needles are **set in a short wooden handle**, or driven in **close rows into a hardwood board** so a fruit **rolled under the palm** takes two hundred holes in one pass.\n- **Iron awls are refused**: iron with gooseberry tannin strikes an **inky blue-black stain** and a metallic taste.\n\n### 2. Trays and Platters (*தட்டுகள்*)\n- Wide, shallow trays woven of **palmyra rib and bamboo splint**, and flat **teak platters**, carry fruit for **steam-wilting, shade-drying and solar glazing**. Being open-woven they drain and let air move under the fruit.\n\n### 3. The Unglazed Crock (*மெருகிடாத மண் சாடி*)\n- The infusion vessel is a **porous, low-fired, unglazed terracotta crock** or narrow-necked **matka**. Its **breathing clay wall** seeps a film of moisture that **evaporates and holds the honey cool**, which is why glass and metal are thought to 'heat' the cure.\n- New pots are **seasoned** with rice water and honey rinse, then dried in shade.\n\n### 4. Covers, Luting and Weights\n- Mouths are closed with **cloth or areca sheath tied with twine**, and for the aged lehyam **luted shut with clay**. **Flat river stones**, washed and honey-rinsed, are laid on the fruit to **hold the floaters under** until they saturate and sink.\n\n### 5. Ladles and the Uruli\n- Stirring is done with long **wooden marakkarandi ladles**, dry always. Syrup for murabba boils in the **heavy cast bronze uruli**, whose thick wall holds even heat and will not scorch jaggery."
    },
    {
        "slug": "concept-ascorbic-acid-thermostability-and-osmotic-hypertonic-sugar-diffusion",
        "file": "concept-ascorbic-acid-thermostability-and-osmotic-hypertonic-sugar-diffusion.md",
        "category": "concept",
        "name_en": "Amla Ascorbic Acid Polyphenol Chelation Thermostability & Hypertonic Honey Osmotic Gradient",
        "name_ta": "நெல்லிக்காய் அஸ்கார்பிக் அமில பாலிபீனால் வெப்ப நிலைப்புத்தன்மை மற்றும் அதியடர்வுத் தேன் சவ்வூடுபரவல் கோட்பாடு",
        "era": "Ancient to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "science",
        "summary_en": "Food biochemistry of the gooseberry preserve: wild amla carries six hundred to seven hundred milligrams of ascorbic acid per hundred grams, and its hydrolysable tannin polyphenols, emblicanin A and B, punigluconin, pedunculagin and gallic acid, chelate and shield that ascorbate from metal-catalysed and enzymic oxidation, giving the vitamin an unusual thermostability that survives blanching, jaggery boiling and years of storage where free vitamin C would degrade; while raw honey at roughly eighty percent dissolved glucose and fructose and a water activity near zero point six forms an extreme hypertonic field, so osmotic pressure draws cell water out of the fruit and counter-current Fickian diffusion carries sugars inward through the needle channels until equilibrium, dropping water activity below the zero point eight five threshold at which bacteria, yeasts and moulds can grow, with honey gluconic acid, low pH and glucose-oxidase hydrogen peroxide as further hurdles.",
        "summary_ta": "நெல்லிப் பதனத்தின் உணவு உயிர்வேதியியல்: காட்டு நெல்லியில் நூறு கிராமுக்கு அறுநூறு முதல் எழுநூறு மில்லிகிராம் அஸ்கார்பிக் அமிலம் உள்ளது; அதன் நீராற்பகுக்கத்தக்க டானின் பாலிபீனால்களான எம்ப்ளிகானின் A, B, புனிகுளூகோனின், பெடுன்குலாஜின் மற்றும் காலிக் அமிலம் அந்த அஸ்கார்பேட்டை உலோக ஊக்கி மற்றும் நொதி ஆக்சிஜனேற்றத்திலிருந்து பிணைத்துக் காப்பதால், வேகவைத்தாலும் வெல்லப் பாகில் கொதித்தாலும் ஆண்டுகள் சேமித்தாலும் அழியாத அரிய வெப்ப நிலைப்புத்தன்மை கிடைக்கிறது; அதே நேரம், சுமார் எண்பது விழுக்காடு குளுக்கோஸ்-பிரக்டோஸ் கரைந்து நீர்ச் செயற்பாடு 0.6 ஆக உள்ள பச்சைத் தேன் அதியடர்வுப் புலம் உருவாக்கி, சவ்வூடு அழுத்தம் காயின் நீரை வெளியே இழுத்து, ஊசித் துளைகள் வழியே சர்க்கரையை எதிர்த்திசையில் பரவச் செய்து, நுண்ணுயிர், பூஞ்சை வளர முடியாத 0.85-க்குக் கீழே நீர்ச் செயற்பாட்டைத் தாழ்த்துகிறது; குளூகோனிக் அமிலம், தாழ் pH மற்றும் ஹைட்ரஜன் பெராக்சைடும் கூடுதல் தடைகள்.",
        "sources": [
            "Indian Journal of Food Science, Ascorbic Acid Retention in Emblica officinalis",
            "Central Food Technological Research Institute, Osmotic Dehydration of Fruits",
            "Gunapadam Mooligai Vagupu, Siddha Materia Medica"
        ],
        "content": "# Amla Ascorbic Acid Polyphenol Chelation Thermostability & Hypertonic Honey Osmotic Gradient\n\nTwo pieces of science hold this preserve up: **why the vitamin C survives**, and **why the sugar keeps the fruit**.\n\n### 1. The Vitamin Load (*உயிர்ச்சத்து அளவு*)\n- Wild **Phyllanthus emblica** carries **600 to 700 mg of ascorbic acid per 100 g** of fresh pulp — twenty times a citrus — alongside a heavy load of **hydrolysable tannins**.\n\n### 2. Polyphenol Chelation and Thermostability (*வெப்ப நிலைப்பு*)\n- Free vitamin C is fragile: **copper and iron ions, ascorbate oxidase and heat** destroy it quickly. In amla the **emblicanin A and B, punigluconin, pedunculagin and gallic acid** **chelate those metal ions** and act as sacrificial antioxidants, **shielding the ascorbate**.\n- The practical result is an **unusual thermostability**: the vitamin **survives blanching, jaggery syrup boiling and years in the crock**, which is why a candied or honey-soaked gooseberry is still potent where a boiled citrus is not.\n\n### 3. The Hypertonic Field (*அதியடர்வுச் சூழல்*)\n- Raw honey is roughly **eighty percent dissolved glucose and fructose** with a **water activity near 0.6** — an **extreme hypertonic** medium.\n- Across the fruit's cell membranes this sets up a steep **osmotic pressure gradient**: **water leaves the fruit**, and in **counter-current Fickian diffusion** the **sugars travel inward** through the needle channels until equilibrium. The fruit **loses buoyancy and sinks** — the craftsman's test of saturation.\n\n### 4. Hurdles Against Spoilage\n- The cure finally rests **below the water activity 0.85 threshold** at which bacteria, yeasts and moulds can grow. Honey adds further hurdles: **gluconic acid and low pH**, and **glucose oxidase generating hydrogen peroxide**. No refrigeration and no added preservative are needed."
    },
    {
        "slug": "concept-athoor-kamarajar-valley-red-loam-and-wild-sirumalai-nellikai-terroir",
        "file": "concept-athoor-kamarajar-valley-red-loam-and-wild-sirumalai-nellikai-terroir.md",
        "category": "concept",
        "name_en": "Athoor Valley Sirumalai Foothill Red Loams, Wild Phyllanthus Emblica Terroir & Forest Honey Flora",
        "name_ta": "ஆத்தூர் பள்ளத்தாக்கு சிறுமலை அடிவார செம்மண், காட்டு நெல்லித் தரம் மற்றும் வனத் தேன் மலர்ச்சூழலியல்",
        "era": "Ancient to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "Soil, climate and forest-flora terroir of the Athoor valley gooseberry: gravelly red loam and sandy clay regolith weathered from charnockite and hornblende gneiss on the Sirumalai foothill slopes above the Kamarajar Sagar and Manjalar reservoirs, free-draining and poor in nitrogen, which stresses the wild Phyllanthus emblica into setting small, hard, dense, thick-fleshed fruit of high tannin and very high ascorbic acid titre quite unlike the large watery grafted Banarasi, Krishna and Chakaiya orchard cultivars of the plains; combined with a Kurinji-Mullai ecotone of hot bright semi-arid days, cool hill nights, a short north-east monsoon and deciduous scrub whose iluppai, kurinji, tamarind and hill blossom give the Apis dorsata cliff combs their dark, resinous, slow-crystallising multifloral honey.",
        "summary_ta": "ஆத்தூர் பள்ளத்தாக்கு நெல்லியின் மண், காலநிலை மற்றும் வனத் தரக் கூறுகள்: கமராஜர் சாகர் மற்றும் மஞ்சளாறு நீர்த்தேக்கங்களுக்கு மேலே சிறுமலை அடிவாரச் சரிவுகளில் சார்னோக்கைட், ஹார்ன்பிளெண்ட் நைஸ் பாறை சிதைந்து உருவான சரளைக் கலந்த செம்மண் மற்றும் மணல் களிமண் — நீர் வடிந்தோடும், நைட்ரஜன் குறைந்தது; இந்த அழுத்தம் காட்டு நெல்லியை சிறிய, கெட்டியான, அடர்ந்த, தடித்த சுளையுடைய, அதிக டானினும் மிக உயர்ந்த அஸ்கார்பிக் அமிலமும் கொண்ட காயாகக் காய்க்கச் செய்கிறது — சமவெளியின் பெரிய, நீர்த்த ஒட்டுரக பனாரசி, கிருஷ்ணா, சகையா ரகங்களுக்கு மாறாக; வெப்பமான ஒளிமிக்க அரை வறண்ட பகலும் குளிர்ந்த மலை இரவும், குறுகிய வடகிழக்குப் பருவமழையும் கொண்ட குறிஞ்சி-முல்லை இடைநிலை; இலுப்பை, குறிஞ்சி, புளி, மலர்ச் சூழலால் பாறைத் தேனீக் கூடுகளுக்குக் கருமையான, பிசின் மணமுள்ள, மெதுவாகப் படிகமாகும் பல்மலர்த் தேன்.",
        "sources": [
            "Tamil Nadu Soil Survey and Land Use Organisation, Dindigul District Memoir",
            "Tamil Nadu Agricultural University, Aonla Agro-Climatic Zonation",
            "Dindigul District Gazetteer and Sirumalai Forest Working Plan"
        ],
        "content": "# Athoor Valley Sirumalai Foothill Red Loams, Wild Phyllanthus Emblica Terroir & Forest Honey Flora\n\nThe gooseberry that takes honey well is not grown; it is **gathered from a particular hillside**.\n\n### 1. The Soil (*செம்மண், சரளை*)\n- The **Athoor valley** slopes carry **gravelly red loam and sandy clay regolith** weathered in place from **charnockite and hornblende gneiss**, lying above the **Kamarajar Sagar** and **Manjalar** reservoirs.\n- The profile is **shallow, free-draining and poor in nitrogen**. That **stress is the point**: the tree cannot make a watery fruit on it.\n\n### 2. Why the Wild Fruit Differs (*காட்டுக் காயின் தரம்*)\n- Stressed wild **Phyllanthus emblica** sets **small, hard, dense, thick-fleshed** fruit with **high tannin** and a **very high ascorbic acid titre**.\n- The plains orchard cultivars — **Banarasi, Krishna, Chakaiya** grafted stock — give fruit two or three times the size, but **watery, loose-fleshed and lower in acid**; they **disintegrate in honey** and are kept for chutney and juice.\n\n### 3. Climate (*குறிஞ்சி-முல்லை இடைநிலை*)\n- The valley is a **Kurinji-Mullai ecotone**: **hot, bright, semi-arid days**, **cool hill nights** off Sirumalai, and a **short north-east monsoon**. Bright dry air is what makes the **solar glazing and tray drying** of the murabba possible at all.\n\n### 4. The Honey Flora (*தேன் மலர்ச்சூழல்*)\n- The deciduous scrub and hill forest flower in sequence — **iluppai (Madhuca longifolia), kurinji, tamarind, neem and hill blossom** — and *Apis dorsata* **cliff combs** on the Sirumalai escarpments store a **dark, resinous, slow-crystallising multifloral honey** whose thickness and low moisture are exactly what the long infusion needs."
    },
    {
        "slug": "concept-sangam-royal-avvaiyar-athiyaman-longevity-amla-and-siddha-kayakalpa",
        "file": "concept-sangam-royal-avvaiyar-athiyaman-longevity-amla-and-siddha-kayakalpa.md",
        "category": "concept",
        "name_en": "Sangam Avvaiyar-Athiyaman Immortal Nellikai Lore, Longevity Symbolism & Siddha Kayakalpa Science",
        "name_ta": "அதியமான் ஔவையாருக்கு ஈந்த சாகா மூவா நெல்லிக்கனி மரபு, நீண்ட ஆயுள் அடையாளம் மற்றும் சித்த காயகற்ப அறிவியல்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "Cultural and pharmacological meaning of the gooseberry in Tamil tradition: the Sangam story of the chieftain Athiyaman Neduman Anji, who kept a rare hill tree whose single fruit was said to confer deathlessness and who silently gave that saakaa moovaa nellikkani to the aged poet Avvaiyar rather than eat it himself, making the fruit the Tamil emblem of selfless patronage and of long life; and the Siddha reading behind the symbol, in which nellikai is the chief kayakalpa rasayana drug, the sour-astringent member of Triphala with kadukkai and thandrikkai, the base of amla lehyam and chyavana preparations, tridosha-balancing and especially pitta-cooling, prescribed as a rejuvenative for greying, failing eyesight, weak digestion, bleeding gums and loss of vigour.",
        "summary_ta": "தமிழ் மரபில் நெல்லிக்கனியின் பண்பாட்டு மற்றும் மருத்துவப் பொருள்: ஒரு கனி உண்டாலே சாவு இல்லை என்று சொல்லப்பட்ட அரிய மலை நெல்லி மரத்தைக் காத்து வந்த அதியமான் நெடுமான் அஞ்சி, அதனைத் தானே உண்ணாமல், முதுமையடைந்த ஔவையாருக்கு சொல்லாமல் ஈந்த சங்கக் கதை — அதனால் நெல்லிக்கனி தன்னலமற்ற கொடையின், நீண்ட ஆயுளின் தமிழ் அடையாளமாயிற்று; அடையாளத்தின் பின்னுள்ள சித்த விளக்கம்: நெல்லி தலைசிறந்த காயகற்ப ரசாயன மருந்து; கடுக்காய், தான்றிக்காயுடன் திரிபலையின் புளிப்பு-துவர்ப்பு உறுப்பு; நெல்லி லேகியம் மற்றும் சியவன பதார்த்தங்களின் அடிப்படை; முக்குற்றம் சமன்செய்து சிறப்பாகப் பித்தம் தணிக்கும்; நரை, மங்கும் பார்வை, மந்த அஜீரணம், பல்லீறு இரத்தப்போக்கு, வலுவிழப்பு ஆகியவற்றிற்கு இளமைப் பேணு மருந்தாக விதிக்கப்படுகிறது.",
        "sources": [
            "Purananuru Anthology with Old Commentary",
            "Gunapadam Mooligai Vagupu, Siddha Materia Medica",
            "Siddha Pathartha Guna Chintamani on Nellikai Kalpa Preparations"
        ],
        "content": "# Sangam Avvaiyar-Athiyaman Immortal Nellikai Lore, Longevity Symbolism & Siddha Kayakalpa Science\n\nNo other Tamil fruit carries a story this heavy: the gooseberry is the fruit a chieftain **gave away instead of living forever**.\n\n### 1. The Gift (*சாகா மூவா நெல்லிக்கனி*)\n- **Athiyaman Neduman Anji**, chieftain of Thagadur, is said to have guarded a **rare hill nellikai tree** whose **single fruit conferred deathlessness** — *saakaa moovaa nellikkani*, the fruit of **no dying and no ageing**.\n- When the aged poet **Avvaiyar** came to his court he **gave her that fruit in silence**, telling her nothing of its power, and only later did she learn what she had eaten. Her grief and praise became **Purananuru**.\n- From this the fruit became the Tamil emblem of **selfless patronage**, of a gift that costs the giver everything, and of **long life** itself.\n\n### 2. Nellikai in Kayakalpa (*காயகற்பம்*)\n- Siddha medicine reads the legend literally enough: **nellikai is the chief kayakalpa rasayana drug**, taken for **deerkaayus**, long life, and the arrest of bodily decay.\n- It is the **sour-astringent member of Triphala** with **kadukkai** (*Terminalia chebula*) and **thandrikkai** (*Terminalia bellirica*), and the base of **amla lehyam and the chyavana preparations**.\n\n### 3. Humoral Action (*முக்குற்ற சமநிலை*)\n- Nellikai is held to **balance all three humours** and is especially **pitta-cooling**, its five tastes led by sour and astringent.\n- It is prescribed as a **rejuvenative** for **premature greying, failing eyesight, weak digestion, bleeding gums, thirst and loss of vigour** — and the honey-soaked fruit, taken **one each dawn**, is the household form of that prescription."
    },
    {
        "slug": "institution-athoor-traditional-fruit-foragers-and-honey-preserve-cottages",
        "file": "institution-athoor-traditional-fruit-foragers-and-honey-preserve-cottages.md",
        "category": "institution",
        "name_en": "Athoor & Sirumalai Hill Tribe Honey Gatherers and Traditional Fruit Preserve Cottages",
        "name_ta": "ஆத்தூர் மற்றும் சிறுமலை மலைவாழ் தேன் சேகரிப்பாளர் குழுக்கள் மற்றும் பாரம்பரிய கனிப் பதப்படுத்தும் பட்டறைகள்",
        "era": "Modern Era",
        "year_start": 1930,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "Collective institutions of the Athoor valley preserve economy: hereditary Paliyar and hill Kaanavar honey-gatherer bands who work the Sirumalai cliff combs by smoke torch and rope under customary clan territory rights and sell through the tribal forest-produce cooperative and LAMP society depots; seasonal gooseberry foraging parties who lease forest collection rights and bring graded fruit down by headload in Thai and Maasi; women-run family preserve cottages in Athoor, Ambathurai and Sirumalai villages that prick, brine, candy, infuse and bottle honey nellikai and murabba for the Dindigul and Palani markets and the Palani temple pilgrim trade; and the state horticulture and forest department offices that regulate collection, run honey-processing and training centres and certify traditional preserve units.",
        "summary_ta": "ஆத்தூர் பள்ளத்தாக்குப் பதப்படுத்தல் பொருளாதாரத்தின் கூட்டு அமைப்புகள்: பரம்பரை பழியர் மற்றும் மலைவாழ் கானவர் தேன் சேகரிப்புக் குழுக்கள் — புகைச் சூட்டும் கயிறும் கொண்டு சிறுமலைப் பாறைக் கூடுகளை, குல வழக்கப்படி பகுக்கப்பட்ட எல்லைகளுக்குள் எடுத்து, பழங்குடி வனப் பொருள் கூட்டுறவு மற்றும் LAMP சங்கக் கிடங்குகள் வழியே விற்பவர்கள்; தை-மாசி மாதங்களில் வன சேகரிப்பு உரிமம் பெற்று நெல்லிக்காயைத் தரம் பிரித்து தலைச்சுமையாக இறக்கும் பறிப்புக் குழுக்கள்; ஆத்தூர், அம்பத்துறை, சிறுமலைக் கிராமங்களில் பெண்கள் நடத்தும் குடும்பப் பதப்படுத்தும் பட்டறைகள் — துளையிட்டு, உப்பிட்டு, பாகிட்டு, தேனில் ஊறவைத்து திண்டுக்கல், பழனி சந்தைகளுக்கும் கோயில் யாத்ரீகர் வணிகத்துக்கும் அடைப்பவர்கள்; சேகரிப்பை ஒழுங்குசெய்து, தேன் பிரித்தெடுக்கும் பயிற்சி நிலையங்களை நடத்தும் தோட்டக்கலை மற்றும் வனத்துறை அலுவலகங்கள்.",
        "sources": [
            "Tamil Nadu Hill Tribes Forest Produce Cooperative Records, Dindigul",
            "Tamil Nadu Horticulture Department Records, Dindigul District",
            "Oral Testimony of Sirumalai Paliyar Honey-Gatherer Elders"
        ],
        "content": "# Athoor & Sirumalai Hill Tribe Honey Gatherers and Traditional Fruit Preserve Cottages\n\nThe preserve needs **two harvests from two peoples**: honey off the cliffs, fruit off the scrub. Four sets of institutions link them.\n\n### 1. The Honey-Gatherer Bands (*தேன் சேகரிப்புக் குழுக்கள்*)\n- Hereditary **Paliyar** and hill **Kaanavar** bands work the **Sirumalai cliff combs** of *Apis dorsata* with **smoke torch, ladder and rope**, descending in pairs at dusk.\n- Comb cliffs are held as **customary clan territory**, allotted by elders season by season, and nothing is cut outside one's allotment.\n\n### 2. Cooperatives and Depots (*கூட்டுறவுச் சங்கங்கள்*)\n- Gathered honey and wax move through the **tribal forest-produce cooperative** and **LAMP society depots**, which weigh, grade for moisture and advance cash against the season.\n\n### 3. Gooseberry Foraging Parties (*நெல்லி பறிப்புக் குழுக்கள்*)\n- In **Thai and Maasi** (January to March) parties **lease forest collection rights**, shake and hand-pick the wild trees, **grade fruit by size** and bring it down by **headload** to the valley the same day, since a bruised gooseberry cannot be cured.\n\n### 4. The Preserve Cottages (*பதப்படுத்தும் பட்டறைகள்*)\n- **Women-run family cottages** in **Athoor, Ambathurai and the Sirumalai villages** do the whole craft: **prick, brine, candy, infuse and bottle**. Output goes to the **Dindigul and Palani markets** and especially to the **Palani temple pilgrim trade**, where honey nellikai sells as prasadam-adjacent medicine.\n\n### 5. The Departments (*அரசுத் துறைகள்*)\n- The **Forest Department** licenses and limits collection; the **Horticulture Department** runs **honey-processing and training centres** and certifies traditional preserve units for sale."
    },
    {
        "slug": "place-athoor-ancient-dindigul-nellikai-haven",
        "file": "place-athoor-ancient-dindigul-nellikai-haven.md",
        "category": "place",
        "name_en": "Athoor: Ancient Dindigul Foothills Sirumalai Nellikai & Forest Honey Preserve Haven",
        "name_ta": "ஆத்தூர் - பண்டைய திண்டுக்கல் சிறுமலை அடிவார நெல்லிக்காய் மற்றும் தேன் பதப்படுத்தல் தளம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "Athoor (lat 10.2900, lng 77.8500), an old taluk town and village cluster in Dindigul district of Tamil Nadu, set in the Kurinji-Mullai foothill country where the Sirumalai range falls to the Kamarajar Sagar and Manjalar reservoir valley on the Dindigul to Natham and Palani roads, watered by the Manjalar and the hill streams and ringed by gravelly red loam slopes carrying wild gooseberry scrub and Apis dorsata honey cliffs; a historic hill-produce transit point below the Nayak fort country of Dindigul whose courtyards hold the terracotta infusion crocks and solar drying trays of the Tamil honey-soaked nellikai and murabba preserve craft.",
        "summary_ta": "ஆத்தூர் (அட்சரேகை 10.2900, தீர்க்கரேகை 77.8500), தமிழ்நாட்டின் திண்டுக்கல் மாவட்டத்தில் அமைந்த பழைய வட்டத் தலைநகரும் கிராமத் தொகுதியும்; சிறுமலைத் தொடர் கமராஜர் சாகர் மற்றும் மஞ்சளாறு நீர்த்தேக்கப் பள்ளத்தாக்கில் இறங்கும் குறிஞ்சி-முல்லை அடிவார நிலம்; திண்டுக்கல்-நத்தம்-பழனி சாலைகளில் உள்ளது; மஞ்சளாறும் மலை ஓடைகளும் பாய்ந்து, சரளைச் செம்மண் சரிவுகளில் காட்டு நெல்லிப் புதர்களும் பாறைத் தேன் கூடுகளும் சூழ்ந்தது; திண்டுக்கல் நாயக்கர் கோட்டை நாட்டுக்குக் கீழுள்ள வரலாற்று மலைப் பொருள் போக்குவரத்துத் தளம்; அதன் முற்றங்களில் தேன் ஊறிய நெல்லிக்காய் மற்றும் முரப்பா பதப்படுத்தும் மண் சாடிகளும் வெயில் உலர்த்தும் தட்டுகளும் நிறைந்துள்ளன.",
        "sources": [
            "Dindigul District Gazetteer and Sirumalai Forest Working Plan",
            "Dindigul District Statistical Handbook",
            "Tamil Nadu Public Works Department, Manjalar and Kamarajar Sagar Reservoir Records"
        ],
        "content": "# Athoor: Ancient Dindigul Foothills Sirumalai Nellikai & Forest Honey Preserve Haven\n\n**Athoor** (ஆத்தூர், `lat 10.2900, lng 77.8500`) lies in **Dindigul district**, where the **Sirumalai range** steps down into the **Kamarajar Sagar** and **Manjalar** reservoir valley.\n\n### 1. The Foothill Town (*அடிவார ஊர்*)\n- Athoor is an **old taluk town and village cluster** on the roads from **Dindigul to Natham and Palani**, below the **Nayak fort country** of Dindigul rock. It has long been a **transit point for hill produce** — honey, wax, gooseberry, hill plantain and coffee — coming down off Sirumalai.\n\n### 2. Kurinji-Mullai Country\n- The land is a **Kurinji-Mullai foothill ecotone**: deciduous scrub and hill forest above, dry **mullai** pasture and garden land below, **gravelly red loam** on the slopes, watered by the **Manjalar** and seasonal hill streams and by the **Kamarajar Sagar** reservoir tanks.\n\n### 3. Gooseberry and Honey (*நெல்லியும் தேனும்*)\n- The slopes carry **wild gooseberry scrub** and the escarpments carry *Apis dorsata* **honey cliffs**, so both halves of the preserve come from within a day's walk.\n\n### 4. The Preserve Courtyards (*பதப்படுத்தும் முற்றங்கள்*)\n- Village courtyards here hold the **unglazed terracotta infusion crocks**, the **needle boards**, the **bronze uruli** and the **solar drying trays** of the Tamil **honey-soaked nellikai and murabba** craft, whose output goes down to **Dindigul and Palani**."
    },
    {
        "slug": "text-sangam-corpus-purananuru-91-on-athiyaman-giving-immortal-nellikai-to-avvaiyar",
        "file": "text-sangam-corpus-purananuru-91-on-athiyaman-giving-immortal-nellikai-to-avvaiyar.md",
        "category": "text",
        "name_en": "Sangam Classical Anthology Purananuru Song 91 on Chieftain Athiyaman Giving the Rare Nellikai to Avvaiyar",
        "name_ta": "அதியமான் நெடுமான் அஞ்சி ஔவையாருக்கு அரிய நெல்லிக்கனியை வழங்கியமை குறித்த புறநானூறு பாடல் 91",
        "era": "Sangam Era",
        "year_start": -300,
        "year_end": 300,
        "thinai": "texts",
        "summary_en": "Earliest and most celebrated Tamil literary attestation of the gooseberry: Purananuru song 91, sung by the poet Avvaiyar on her patron Athiyaman Neduman Anji, chieftain of Thagadur, in the puram anthology of the Ettuthokai, where she declares that had he known the worth of the rare hill nellikai he quietly gave her he would never have parted with it, and that the gift was made for her long life and not for his own; the old commentators gloss the fruit as the saakaa moovaa nellikkani of deathlessness guarded as a single tree, and the song with its companions in the Athiyaman decade fixes the gooseberry in Tamil memory as the emblem of selfless giving, longevity and the Kurinji hill harvest.",
        "summary_ta": "தமிழில் நெல்லிக்கனிக்குக் கிடைக்கும் தொன்மையான, மிகப் புகழ்பெற்ற இலக்கியச் சான்று: எட்டுத்தொகையின் புறநானூற்றில், தகடூர் அதியமான் நெடுமான் அஞ்சியைப் பற்றி ஔவையார் பாடிய 91-ஆம் பாடல் — தான் அமைதியாக ஈந்த அரிய மலை நெல்லிக்கனியின் பெருமையை அவன் அறிந்திருந்தால் அதனை ஒருபோதும் விட்டுக்கொடுத்திருக்க மாட்டான் என்றும், அந்தக் கொடை தன் ஆயுளுக்கு அன்றி அவள் நீடு வாழ்வுக்கே ஈந்தது என்றும் அவள் அறிவிக்கிறாள்; ஒற்றை மரமாகக் காக்கப்பட்ட 'சாகா மூவா நெல்லிக்கனி' என்று பழைய உரையாசிரியர்கள் விளக்குகின்றனர்; அதியமான் பதிகப் பாடல்களுடன் இது நெல்லியை தன்னலமற்ற கொடை, நீண்ட ஆயுள் மற்றும் குறிஞ்சி மலை அறுவடையின் அடையாளமாக நிலைநிறுத்துகிறது.",
        "sources": [
            "Purananuru Anthology with Old Commentary",
            "Ettuthokai Corpus, Puram Anthologies",
            "Avvaiyar Athiyaman Decade Commentarial Tradition"
        ],
        "content": "# Sangam Classical Anthology Purananuru Song 91 on Chieftain Athiyaman Giving the Rare Nellikai to Avvaiyar\n\nThe gooseberry enters Tamil letters not as food but as a **gift refused for oneself**.\n\n### 1. The Song (*புறநானூறு 91*)\n- **Purananuru**, the *puram* anthology of the **Ettuthokai**, carries at **song 91** a short verse by **Avvaiyar** on her patron **Athiyaman Neduman Anji**, chieftain of **Thagadur**.\n- In it the poet says that **had he known the worth of what he gave**, he would **never have parted with it**; the rare **nellikai** was given **for her long life, not his own**. The restraint of the poem — he said nothing, she found out later — is the whole of its force.\n\n### 2. The Commentators (*பழைய உரை*)\n- Old commentators gloss the fruit as the **சாகா மூவா நெல்லிக்கனி**, the gooseberry of **no dying and no ageing**, borne by a **single tree guarded in the hills** and yielding one fruit in a lifetime.\n\n### 3. The Athiyaman Decade (*அதியமான் பதிகம்*)\n- Song 91 stands among **Avvaiyar's cluster of songs on Athiyaman** — his hospitality, his battles, and her lament at his death — which together make him the best-remembered of the Sangam *velir* chieftains.\n\n### 4. What the Song Fixes\n- From this verse the **nellikai** holds its place in Tamil memory as the emblem of **selfless giving, longevity and the Kurinji hill harvest** — the literary warrant behind every later **kayakalpa** and honey-preserve use of the fruit."
    }
]

EDGES = [
    [
        "technology-wild-amla-perforation-brining-tannin-leaching-and-honey-infusion",
        "produces",
        "artifact-glazed-honey-soaked-translucent-nellikai-confections-and-syrups",
        "material_culture",
        "Classical to Modern Era",
        "Needle-pricked, brine-leached gooseberries immersed in forest honey become translucent thein nellikai",
        "Culinary Field Documentation"
    ],
    [
        "technology-solar-nellikai-murabba-candying-and-earthen-pot-syrup-aging",
        "produces",
        "artifact-glazed-honey-soaked-translucent-nellikai-confections-and-syrups",
        "material_culture",
        "Medieval to Modern Era",
        "Step-wise jaggery candying and matka aging yield glazed nellikai murabba, mittai and lehyam",
        "Culinary Field Documentation"
    ],
    [
        "technology-wild-amla-perforation-brining-tannin-leaching-and-honey-infusion",
        "uses_tool",
        "artifact-micro-perforating-bone-needles-and-porous-clay-infusion-crocks",
        "material_culture",
        "Ancient to Modern Era",
        "Bone and bamboo micro-needles perforate the fruit cured in porous unglazed terracotta honey crocks",
        "Terracotta and Craft Survey"
    ],
    [
        "technology-solar-nellikai-murabba-candying-and-earthen-pot-syrup-aging",
        "uses_tool",
        "artifact-micro-perforating-bone-needles-and-porous-clay-infusion-crocks",
        "material_culture",
        "Medieval to Modern Era",
        "Syrup boils in the bronze uruli, glazes on palmyra trays and ages in mud-luted earthen matkas",
        "Terracotta and Craft Survey"
    ],
    [
        "technology-wild-amla-perforation-brining-tannin-leaching-and-honey-infusion",
        "applies_concept",
        "concept-ascorbic-acid-thermostability-and-osmotic-hypertonic-sugar-diffusion",
        "material_culture",
        "Ancient to Modern Era",
        "Needle channels let hypertonic honey draw fruit water out and diffuse sugars inward until saturation",
        "Food Science Analysis"
    ],
    [
        "technology-solar-nellikai-murabba-candying-and-earthen-pot-syrup-aging",
        "applies_concept",
        "concept-ascorbic-acid-thermostability-and-osmotic-hypertonic-sugar-diffusion",
        "material_culture",
        "Ancient to Modern Era",
        "Ascending syrup brix dehydrates the fruit osmotically while tannin chelation preserves its ascorbic acid",
        "Food Science Analysis"
    ],
    [
        "concept-athoor-kamarajar-valley-red-loam-and-wild-sirumalai-nellikai-terroir",
        "supplies",
        "technology-wild-amla-perforation-brining-tannin-leaching-and-honey-infusion",
        "material_culture",
        "Ancient to Modern Era",
        "Sirumalai foothill red loams yield the small dense wild gooseberry and cliff honey the infusion needs",
        "Soil Survey"
    ],
    [
        "institution-athoor-traditional-fruit-foragers-and-honey-preserve-cottages",
        "located_in",
        "place-athoor-ancient-dindigul-nellikai-haven",
        "material_culture",
        "Modern Era",
        "Honey-gatherer bands, foraging parties and preserve cottages cluster in Athoor and the Sirumalai villages",
        "Forest Produce Cooperative Records"
    ],
    [
        "technology-wild-amla-perforation-brining-tannin-leaching-and-honey-infusion",
        "located_in",
        "place-athoor-ancient-dindigul-nellikai-haven",
        "material_culture",
        "Sangam Era to Modern Era",
        "Courtyard honey crocks and needle boards of the nellikai cure fill the Athoor foothill villages",
        "Field Survey"
    ],
    [
        "text-sangam-corpus-purananuru-91-on-athiyaman-giving-immortal-nellikai-to-avvaiyar",
        "documents",
        "concept-sangam-royal-avvaiyar-athiyaman-longevity-amla-and-siddha-kayakalpa",
        "material_culture",
        "Sangam Era",
        "Purananuru 91 records Athiyaman giving Avvaiyar the deathless nellikai for her long life",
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
