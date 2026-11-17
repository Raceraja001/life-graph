#!/usr/bin/env python3
"""
Harvester: Batch 67 Corpus 1 - Kovilpatti Kadalai Mittai, Groundnut Agronomy & Jaggery Crystallization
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
        "slug": "technology-groundnut-roasting-dehulling-and-split-selection-technology",
        "file": "technology-groundnut-roasting-dehulling-and-split-selection-technology.md",
        "category": "technology",
        "name_en": "Groundnut Roasting, Dehulling & Split-Selection Technology",
        "name_ta": "நிலக்கடலை வறுத்தல், தோல் நீக்கல் மற்றும் பருப்புப் பிரித்தெடுப்புத் தொழில்நுட்பம்",
        "era": "Medieval to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Kadalai mittai peanut preparation craft of Kovilpatti: selecting rainfed Karisal black-soil groundnuts (Arachis hypogaea, nilakkadalai), dry-roasting the shelled kernels in continuous firewood-fired rotary drums or heated sand-bed pans held at a controlled 130-140°C until crisp and nutty, cooling and rubbing them through abrasive roller dehullers to strip the papery red seed coats (pellicles), and winnowing with bamboo muram sieves to separate uniform pristine split kernel halves (kadalai paruppu) from skins, germs and scorched or burnt-edged pieces.",
        "summary_ta": "கோவில்பட்டி கடலை மிட்டாய்க்கான நிலக்கடலை தயாரிப்புக் கலை: கரிசல் மண் மானாவாரி நிலக்கடலையைத் தேர்ந்து, விறகடுப்பில் சுழலும் வறுவல் உருளைகளிலோ சூடான மணல் சட்டிகளிலோ 130-140°C வெப்பத்தில் வறுத்து, உருளை உரிப்பான்களில் தேய்த்துச் சிவப்புத் தோலை நீக்கி, முறத்தால் புடைத்துக் கருகாத சீரான இரண்டாகப் பிளந்த கடலைப் பருப்புகளைப் பிரித்தெடுக்கும் தொழில்நுட்பம்.",
        "sources": [
            "Tamil Nadu Agricultural University, Groundnut Post-Harvest Processing Manual",
            "Kovilpatti Kadalai Mittai GI Application Dossier (Geographical Indications Registry, Chennai)",
            "Oral Testimony of Kovilpatti Confectioner Families"
        ],
        "content": "# Groundnut Roasting, Dehulling & Split-Selection Technology\n\nThe first half of every **Kovilpatti kadalai mittai** is the peanut. Before any jaggery is melted, the confectioner must turn raw **nilakkadalai** (நிலக்கடலை, *Arachis hypogaea*) pods into clean, crisp, golden split kernels.\n\n### 1. Kernel Selection (*கடலைத் தேர்வு*)\n- Only **rainfed Karisal black-soil groundnuts** from the dry tracts around Kovilpatti are preferred: small, dense, oil-rich kernels with a sweet nutty taste. Pods are shelled, and shrivelled, mouldy or insect-bored kernels are hand-picked out.\n\n### 2. Controlled Dry-Roasting (*வறுத்தல்*)\n- Kernels are dry-roasted with no oil in **firewood-fired rotary drums** or in wide iron pans filled with **heated river sand**, which spreads heat evenly. The roaster holds the bed at about **130-140°C**, stirring constantly until the kernels crackle and turn pale gold inside.\n- Over-roasting gives bitter, scorched edges; under-roasting leaves a raw beany taste and soft texture that turns the slab soggy.\n\n### 3. Dehulling and Winnowing (*தோல் நீக்கல், புடைத்தல்*)\n- Warm kernels are rubbed through **abrasive roller dehullers** (or rubbed in gunny sacks) to strip the thin red **seed coat (pellicle)** and split each kernel into its two cotyledons.\n- Bamboo **muram** winnowing trays and sieves blow away skins and germs, leaving **uniform pristine split halves** (*kadalai paruppu*) ready to fold into the syrup.\n"
    },
    {
        "slug": "technology-jaggery-syrup-clarification-paagu-temperature-and-cooling-crystallization",
        "file": "technology-jaggery-syrup-clarification-paagu-temperature-and-cooling-crystallization.md",
        "category": "technology",
        "name_en": "Jaggery Syrup Clarification, Paagu Temperature & Cooling Crystallization Technology",
        "name_ta": "வெல்லப் பாகு தூய்மையாக்கல், பதம் பார்த்தல் மற்றும் குளிர்விப்புப் படிகமாக்கல் தொழில்நுட்பம்",
        "era": "Medieval to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Kadalai mittai syrup-making craft of Kovilpatti confectioners: dissolving sulfur-free organic sugarcane jaggery and palmyra karupatti in water, skimming the plant impurities and grey scum with natural vegetable clarificants, boiling the syrup in heavy bronze uruli pans to the exact hard-crack candy stage (kallu paagu, 145-150°C) tested by dropping threads into cold water until they snap, stirring in powdered dry ginger (sukku) and cardamom, folding in the hot roasted split groundnuts, and spreading and rolling the mass into wooden framing trays to cool into glassy peanut brittle slabs.",
        "summary_ta": "கோவில்பட்டி கடலை மிட்டாய்க்கான பாகுக் கலை: கந்தகம் சேர்க்காத கரும்பு வெல்லத்தையும் பனங்கருப்பட்டியையும் நீரில் கரைத்து, இயற்கைத் தாவரத் தெளிவிப்பான்களால் அழுக்கு நுரையை வடித்து, கனமான வெண்கல உருளியில் 145-150°C கல்லுப் பாகுப் பதம் வரும் வரை காய்ச்சி, குளிர்நீரில் இட்டுப் பதம் பார்த்து, சுக்கு ஏலக்காய் தூவி, வறுத்த கடலைப் பருப்பைக் கலந்து மரத் தட்டுகளில் பரப்பி உருட்டிக் குளிர்வித்துக் கண்ணாடி போன்ற மிட்டாய்ப் பாளங்களாக்கும் தொழில்நுட்பம்.",
        "sources": [
            "Kovilpatti Kadalai Mittai GI Application Dossier (Geographical Indications Registry, Chennai)",
            "Central Food Technological Research Institute, Jaggery-Based Confectionery Reports",
            "Oral Testimony of Kovilpatti Paagu Masters"
        ],
        "content": "# Jaggery Syrup Clarification, Paagu Temperature & Cooling Crystallization Technology\n\nThe second half of **kadalai mittai** is the **paagu** (பாகு), the jaggery syrup that binds the peanuts into a brittle. Reading the paagu correctly is the confectioner's most guarded skill.\n\n### 1. Dissolving and Clarifying (*வெல்லம் கரைத்தல், அழுக்கு நீக்கல்*)\n- Blocks of **sulfur-free organic sugarcane jaggery** (*vellam*), sometimes blended with **palmyra karupatti**, are dissolved in a little water. As it heats, plant fibre, soil and protein rise as a grey **scum**, coaxed up with natural **vegetable clarificants** (mucilage of bhindi or deola bark) and skimmed off with perforated ladles. The syrup may be strained through cloth.\n\n### 2. Boiling to Kallu Paagu (*பதம் பார்த்தல்*)\n- The clear syrup is boiled hard in a heavy **bronze uruli** over firewood. The master tests it by dropping a thread into cold water: soft ball, then thread, and finally the **hard-crack stage (kallu paagu, 145-150°C)** when the drop snaps like glass.\n\n### 3. Spicing, Folding and Rolling (*கலத்தல், உருட்டல்*)\n- Powdered **dry ginger (sukku)** and **cardamom** go in, then the hot roasted **split groundnuts** are folded through fast. The mass is tipped into greased **wooden framing trays**, rolled flat and scored into bars before it sets into a **glassy brittle slab**.\n"
    },
    {
        "slug": "artifact-traditional-brass-uruli-boiling-pans-and-wooden-framing-trays",
        "file": "artifact-traditional-brass-uruli-boiling-pans-and-wooden-framing-trays.md",
        "category": "artifact",
        "name_en": "Traditional Brass Uruli Boiling Pans & Wooden Framing Trays",
        "name_ta": "பாரம்பரிய வெண்கல உருளி கொதிப்பான்கள் மற்றும் மர அச்சுத் தட்டுகள்",
        "era": "Medieval to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "The kadalai mittai confectioner's toolkit at Kovilpatti: heavy thick-bottomed bell-metal and brass uruli pans whose mass gives uniform thermal retention without hot spots that would scorch the jaggery syrup, long hardwood paddles (thuzhavi) for vigorous manual churning of the boiling paagu, smooth oiled teakwood rolling trays and frames (marachattam) into which the peanut brittle is poured, and wooden circular rolling pins (kuzhavi) calibrated to press each slab to a uniform thickness before cutting.",
        "summary_ta": "கோவில்பட்டி கடலை மிட்டாய்க் கலைஞரின் கருவிகள்: பாகு கருகாமல் சீராக வெப்பத்தைத் தக்கவைக்கும் கனமான அடிப்பகுதி கொண்ட வெண்கல, பித்தளை உருளிகள்; கொதிக்கும் பாகைக் கிளற நீண்ட கடின மரத் துழாவிகள்; மிட்டாயை ஊற்றும் வழுவழுப்பான தேக்கு மரச் சட்டங்கள்; பாளத்தைச் சீரான தடிமனில் அழுத்தும் மர உருட்டுக் குழவிகள்.",
        "sources": [
            "Nachiarkoil and Kumbakonam Bell-Metal Craft Surveys",
            "Kovilpatti Kadalai Mittai GI Application Dossier (Geographical Indications Registry, Chennai)",
            "Ethnographic Field Notes, Kovilpatti Confectionery Workshops"
        ],
        "content": "# Traditional Brass Uruli Boiling Pans & Wooden Framing Trays\n\nA Kovilpatti kadalai mittai workshop is a room of **heavy metal and smooth wood**: the metal holds heat, the wood shapes the brittle.\n\n### 1. Bell-Metal and Brass Uruli (*உருளி*)\n- The **uruli** is a wide, shallow, round-bellied pan cast in **bell-metal (vengalam)** or **brass**, with a **thick bottom** several millimetres deep. Its large thermal mass gives **uniform heat retention without hot spots**, so the sugar-rich paagu does not burn at the base while it climbs to hard-crack temperature.\n- Two ring handles let two workers lift the full pan off the firewood hearth the instant the syrup is ready.\n\n### 2. Thuzhavi Paddles (*துழாவி*)\n- Long flat **hardwood paddles** (*thuzhavi*) are used for **vigorous manual churning**, scraping the pan floor and folding the groundnuts through the syrup in seconds.\n\n### 3. Marachattam Trays and Kuzhavi Pins (*மரச்சட்டம், குழவி*)\n- The hot mass is turned out onto smooth, lightly oiled **teakwood rolling trays** with raised **framing rails** (*marachattam*). A wooden **circular rolling pin** (*kuzhavi*) is pressed across the rails, which act as gauges so every **slab has uniform thickness**; a knife then scores it into bars.\n"
    },
    {
        "slug": "artifact-kadalai-mittai-brittle-slabs-spiced-with-dried-ginger-and-cardamom",
        "file": "artifact-kadalai-mittai-brittle-slabs-spiced-with-dried-ginger-and-cardamom.md",
        "category": "artifact",
        "name_en": "Kadalai Mittai Brittle Slabs Spiced with Dried Ginger & Cardamom",
        "name_ta": "சுக்கு-ஏலக்காய் மணம் கமழும் பாரம்பரியக் கோவில்பட்டி கடலை மிட்டாய் பாளங்கள்",
        "era": "Medieval to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "The finished Kovilpatti kadalai mittai: rectangular golden-amber peanut brittle slabs and bars studded with split roasted groundnuts suspended in a glossy, translucent matrix of solidified jaggery syrup, snapping cleanly without sticking to the teeth, delicately spiced with dried ginger (sukku) to balance the digestive heat of peanuts and fragrant green cardamom (elakkai), sold wrapped in paper at railway stations, bus stands and village shops as the iconic sweet of southern Tamil Nadu.",
        "summary_ta": "முடிந்த கோவில்பட்டி கடலை மிட்டாய்: பளபளக்கும் ஒளி ஊடுருவும் உறைந்த வெல்லப் பாகில் வறுத்த கடலைப் பருப்புகள் பதிந்த செவ்வக வடிவப் பொன்னிறப் பாளங்கள்; பல்லில் ஒட்டாமல் சுத்தமாக உடையும்; கடலையின் சூட்டைச் சமன் செய்யச் சுக்கும் மணத்துக்கு ஏலக்காயும் சேர்க்கப்படுகின்றன; தொடருந்து நிலையங்களிலும் பேருந்து நிலையங்களிலும் விற்கப்படும் தென் தமிழகத்தின் அடையாள இனிப்பு.",
        "sources": [
            "Kovilpatti Kadalai Mittai GI Registration (Geographical Indications Journal, 2020)",
            "Siddha Pathya Texts on Sukku and Elakkai",
            "Market Surveys of Southern Railway Station Vendors"
        ],
        "content": "# Kadalai Mittai Brittle Slabs Spiced with Dried Ginger & Cardamom\n\n**Kadalai mittai** (கடலை மிட்டாய், \"groundnut candy\") is Tamil Nadu's peanut brittle, and the **Kovilpatti** version is its benchmark.\n\n### 1. Form and Appearance (*வடிவம்*)\n- Sold as **rectangular slabs** or scored bars, a few millimetres thick, of a **golden-amber** colour. Held to the light, the jaggery matrix is **glossy and translucent**, with **split roasted groundnut halves** suspended densely throughout and only a thin film of candy between them.\n- A good piece **snaps cleanly** with a glassy crack and does not stick to the teeth or the wrapper.\n\n### 2. Spicing (*சுக்கு, ஏலக்காய்*)\n- A pinch of **dried ginger (sukku)** gives a warm bite and, in Siddha food lore, **balances the digestive heat** and heaviness of oily peanuts.\n- Crushed **green cardamom (elakkai)** perfumes the slab. No artificial colour, glucose or preservatives are used in the traditional recipe.\n\n### 3. Everyday Icon\n- Paper-wrapped bars are hawked on trains passing Kovilpatti and sold from glass jars in village shops: a cheap, energy-dense, protein-rich snack for workers and schoolchildren.\n"
    },
    {
        "slug": "concept-caramelization-sugar-inversion-and-glass-transition-rheology",
        "file": "concept-caramelization-sugar-inversion-and-glass-transition-rheology.md",
        "category": "concept",
        "name_en": "Caramelization, Sugar Inversion & Glass Transition Rheology",
        "name_ta": "சர்க்கரை மாறுதல், கேரமலைசேஷன் மற்றும் படிகக் கண்ணாடி நிலை மாற்ற இயற்பியல்",
        "era": "Ancient to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "science",
        "summary_en": "Food physics of peanut brittle and kadalai mittai: the thermodynamics of sucrose, glucose and fructose mixtures during prolonged jaggery heating, where controlled weak-acid inversion of sucrose into reducing sugars interferes with nucleation and prevents coarse grainy recrystallization; the boiled candy melt, cooled rapidly below its glass transition temperature (Tg), freezes into an amorphous supercooled glass rather than a crystal, whose rheology shifts from viscous flow to brittle fracture; and non-enzymatic Maillard browning with groundnut proteins plus caramelization yield the characteristic nutty roasted aromas.",
        "summary_ta": "கடலை மிட்டாயின் உணவு இயற்பியல்: நீண்ட நேரம் வெல்லம் காய்ச்சும்போது சுக்ரோஸ், குளுக்கோஸ், ஃப்ரக்டோஸ் கலவையின் வெப்ப இயக்கவியல்; மென்மையான அமில மாறுதல் கரடுமுரடான படிகமாதலைத் தடுத்தல்; விரைவாகக் குளிர்விக்கும்போது கண்ணாடி நிலை மாற்ற வெப்பநிலைக்குக் கீழே படிகமற்ற கண்ணாடி நிலையை அடைதல்; கடலைப் புரதத்துடன் மையார்டு பழுப்பாதலும் கேரமலைசேஷனும் தரும் வறுத்த நறுமணம்.",
        "sources": [
            "Hartel, R. W., Confectionery Science and Technology (2018)",
            "Roos, Y. H., Phase Transitions in Foods (1995)",
            "Journal of Food Science and Technology, Studies on Jaggery-Peanut Chikki"
        ],
        "content": "# Caramelization, Sugar Inversion & Glass Transition Rheology\n\nWhy does a peanut-jaggery brittle set into **clear glass** instead of a grainy fudge? The answer is in the **sugar physics** of the boiling paagu.\n\n### 1. Sucrose Inversion as Anti-Graining (*சர்க்கரை மாறுதல்*)\n- Jaggery is mostly **sucrose** with some **glucose and fructose**. Prolonged heating with the weak natural acids of jaggery **inverts** part of the sucrose into these reducing sugars. The mixed sugars disrupt the crystal lattice and **suppress nucleation**, so the candy does not grain into coarse crystals.\n\n### 2. Glass Transition (*கண்ணாடி நிலை மாற்றம்*)\n- At the hard-crack stage the melt holds only 1-2% water. When spread thin and **cooled rapidly**, it passes below its **glass transition temperature (Tg)** before crystals can form, becoming an **amorphous supercooled glass**. Its **rheology** shifts from viscous flow to **brittle fracture**: hence the snap.\n\n### 3. Non-Enzymatic Browning (*பழுப்பாதல்*)\n- **Caramelization** of sugars and **Maillard reactions** between reducing sugars and groundnut amino acids form pyrazines and furanones, giving amber colour and **nutty roasted aromas**.\n"
    },
    {
        "slug": "concept-black-soil-karisal-groundnut-terroir-and-rainfed-oil-rich-pod-agronomy",
        "file": "concept-black-soil-karisal-groundnut-terroir-and-rainfed-oil-rich-pod-agronomy.md",
        "category": "concept",
        "name_en": "Black-Soil Karisal Groundnut Terroir & Rainfed Oil-Rich Pod Agronomy",
        "name_ta": "கரிசல் மண் நிலக்கடலை நில அமைப்பியல் மற்றும் மானாவாரி எண்ணெய்ச்செறிவு பயிர்த்தொழில்",
        "era": "Medieval to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Groundnut agronomy and terroir of the Kovilpatti semi-arid rainfed rain-shadow tract (Karisal Kadu): mineral-dense montmorillonite black cotton vertisol soils that crack in summer and swell with the northeast monsoon, sown with groundnut (Arachis hypogaea) as a dryland manavari crop without irrigation, whose moisture stress during pegging and pod filling yields exceptionally dense, small-seeded, high-oil kernels with an intense nutty sweetness unmatched by irrigated wetland peanut cultivars, the raw material that gives Kovilpatti kadalai mittai its flavour.",
        "summary_ta": "கோவில்பட்டி மழைமறைவு மானாவாரிப் பகுதியின் (கரிசல் காடு) நிலக்கடலை வேளாண்மை: கோடையில் வெடித்து வடகிழக்குப் பருவமழையில் உப்பும் கனிமச்செறிவுள்ள மாண்ட்மொரில்லோனைட் கரிசல் மண்ணில் பாசனமின்றி விதைக்கப்படும் மானாவாரி நிலக்கடலை; நீர்ப் பற்றாக்குறையால் சிறிய, அடர்த்தியான, எண்ணெய்ச்செறிவுள்ள, இனிப்பான பருப்புகள் விளைகின்றன; இவையே கோவில்பட்டி கடலை மிட்டாய்க்குச் சுவை தருகின்றன.",
        "sources": [
            "Tamil Nadu Agricultural University, Agricultural Research Station Kovilpatti Groundnut Reports",
            "Ki. Rajanarayanan, Karisal Kaattu Kadudasi (Karisal Literature)",
            "Soil Survey of Thoothukudi District, Vertisol Mapping"
        ],
        "content": "# Black-Soil Karisal Groundnut Terroir & Rainfed Oil-Rich Pod Agronomy\n\nKovilpatti's sweet is made from Kovilpatti's soil. The town lies in the **Karisal Kadu** (கரிசல் காடு, \"black-soil country\") immortalised by the writer Ki. Rajanarayanan.\n\n### 1. Black Vertisol Soils (*கரிசல் மண்*)\n- The plain is covered by deep **black cotton soils** (vertisols) rich in **montmorillonite clay**, calcium, magnesium and potash. They **crack open** in the dry summer and **swell** when the **northeast monsoon** rains arrive, holding moisture for weeks.\n\n### 2. Rainfed Manavari Cropping (*மானாவாரி*)\n- The tract sits in the **rain shadow** of the Western Ghats with low, erratic rain. Groundnut is sown as a **manavari (rainfed) dryland crop** with no canal or well irrigation, often intercropped with millets and pulses.\n- Mild **moisture stress** during pegging and pod filling yields **small-seeded, dense kernels** with **high oil content** and concentrated sugars.\n\n### 3. Terroir of Flavour\n- Confectioners say Karisal nuts roast crisper and taste **sweeter and nuttier** than the larger, watery kernels of **irrigated wetland** cultivars, and hold their crunch inside the jaggery slab.\n"
    },
    {
        "slug": "concept-sweetmeat-preservation-shelf-life-and-hydroscopic-equilibrium-in-palai-climates",
        "file": "concept-sweetmeat-preservation-shelf-life-and-hydroscopic-equilibrium-in-palai-climates.md",
        "category": "concept",
        "name_en": "Sweetmeat Preservation, Shelf-Life & Hygroscopic Equilibrium in Semi-Arid Climates",
        "name_ta": "இனிப்புப் பதனம், இருப்புக்காலம் மற்றும் வறண்ட காலநிலையின் நீர் ஈர்ப்புச் சமநிலை",
        "era": "Medieval to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "science",
        "summary_en": "Shelf-life science of peanut-jaggery brittle: moisture sorption isotherms and very low water activity (aw below 0.40) in kadalai mittai that starve bacteria, yeasts and moulds and prevent microbial spoilage for months; natural antioxidants from groundnut polyphenols and resveratrol and from dry ginger gingerols that slow oxidative rancidity of peanut oils; and the climatic synergy of the dry, hot Kovilpatti atmosphere with low relative humidity that keeps the hygroscopic jaggery glass below its critical humidity, preventing sticky deliquescence and softening.",
        "summary_ta": "கடலை மிட்டாயின் இருப்புக்கால அறிவியல்: ஈரப்பத ஈர்ப்புச் சமவெப்ப வளைவுகள், 0.40-க்குக் குறைவான நீர்ச்செயல்பாடு நுண்ணுயிர்க் கெடுதலைத் தடுத்தல்; கடலை பாலிஃபீனால்களும் சுக்கின் ஜிஞ்சரால்களும் எண்ணெய் காறலைத் தாமதப்படுத்தல்; கோவில்பட்டியின் வறண்ட குறைந்த ஈரப்பதக் காற்று வெல்லக் கண்ணாடி ஈரம் உறிஞ்சிப் பிசுபிசுப்பாவதைத் தடுத்தல்.",
        "sources": [
            "Labuza, T. P., Moisture Sorption: Practical Aspects of Isotherm Measurement (1984)",
            "Indian Journal of Traditional Knowledge, Shelf-Life of Jaggery Confections",
            "India Meteorological Department, Kovilpatti Climatological Normals"
        ],
        "content": "# Sweetmeat Preservation, Shelf-Life & Hygroscopic Equilibrium in Semi-Arid Climates\n\nA bar of kadalai mittai keeps for **months without refrigeration or preservatives**. Three factors make this possible.\n\n### 1. Low Water Activity (*நீர்ச்செயல்பாடு*)\n- Boiled to hard-crack, the brittle has a **water activity (aw) below 0.40**, far below the 0.90 bacteria need or the 0.70 most moulds need. Its **moisture sorption isotherm** stays low as long as humidity is low, so **microbial spoilage** is impossible.\n\n### 2. Natural Antioxidants (*இயற்கை ஆக்ஸிஜனேற்றத் தடுப்பான்கள்*)\n- The real risk is **rancidity** of the unsaturated peanut oils. Groundnut **polyphenols** and resveratrol, jaggery's own phenolics and the **gingerols** of dry ginger act as natural antioxidants, slowing lipid oxidation.\n\n### 3. Hygroscopic Equilibrium in a Dry Climate (*ஈரப்பதச் சமநிலை*)\n- The amorphous jaggery glass is **hygroscopic**: in humid air it absorbs water, falls below its glass transition and turns **sticky** (deliquescence). Kovilpatti's **hot, dry, low-humidity** climate keeps the slab in equilibrium, so it stays crisp.\n"
    },
    {
        "slug": "institution-kovilpatti-kadalai-mittai-artisanal-manufactories-and-gi-guilds",
        "file": "institution-kovilpatti-kadalai-mittai-artisanal-manufactories-and-gi-guilds.md",
        "category": "institution",
        "name_en": "Kovilpatti Kadalai Mittai Artisanal Manufactories & GI Guilds",
        "name_ta": "கோவில்பட்டி கடலை மிட்டாய் கைவினைப் பட்டறைகள் மற்றும் புவிசார் குறியீட்டுக் கூட்டமைப்பு",
        "era": "Colonial to Modern Era",
        "year_start": 1940,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "The institutions of Kovilpatti's peanut candy trade: traditional confectioner family workshops dating from the 1940s, hereditary masters of firewood syrup-stirring (paagu aakkal), cottage clusters of retail shops along the southern railway arterial line where vendors sell to passing trains, and the Kovilpatti Regional Kadalai Mittai Manufacturers and Traders Welfare Association that applied for and secured the Geographical Indication (GI) registry tag for Kovilpatti kadalai mittai in 2020, fixing its ingredients and method.",
        "summary_ta": "கோவில்பட்டி கடலை மிட்டாய்த் தொழிலின் அமைப்புகள்: 1940களிலிருந்து இயங்கும் பாரம்பரியக் குடும்பப் பட்டறைகள், விறகடுப்பில் பாகு ஆக்கும் பரம்பரைக் கலைஞர்கள், தென்னக இருப்புப்பாதை வழியில் அமைந்த சில்லறை விற்பனைக் கடைத் தொகுதிகள், மற்றும் 2020இல் புவிசார் குறியீட்டைப் பெற்ற கோவில்பட்டி வட்டாரக் கடலை மிட்டாய் உற்பத்தியாளர் சங்கம்.",
        "sources": [
            "Geographical Indications Journal, Kovilpatti Kadalai Mittai (2020)",
            "Kovilpatti Regional Kadalai Mittai Manufacturers and Traders Welfare Association Records",
            "The Hindu, Reports on Kovilpatti Kadalai Mittai GI Tag (2020)"
        ],
        "content": "# Kovilpatti Kadalai Mittai Artisanal Manufactories & GI Guilds\n\nKadalai mittai became Kovilpatti's trade through a cluster of **family workshops** that grew up from the **1940s**.\n\n### 1. Family Workshops and Paagu Masters (*பாகு ஆக்கல்*)\n- Small manufactories, often in the owner's house compound, run a firewood hearth, a few urulis and rolling tables. The master who does **paagu aakkal** (syrup-making) judges the hard-crack stage by eye, smell and finger; the craft passes from father to son, while women and neighbours roast, dehull, roll and wrap.\n\n### 2. Railway Retail Clusters (*இருப்புப்பாதைச் சந்தை*)\n- Kovilpatti stands on the **Madurai-Tirunelveli southern railway trunk line** and the national highway. Rows of shops near the station and bus stand, and vendors boarding the trains, spread the sweet's fame across the subcontinent.\n\n### 3. GI Association (*புவிசார் குறியீடு*)\n- The **Kovilpatti Regional Kadalai Mittai Manufacturers and Traders Welfare Association** applied for and in **2020** secured the **Geographical Indication (GI) tag**, specifying Karisal groundnuts, Thamirabarani-region jaggery and the traditional method.\n"
    },
    {
        "slug": "place-kovilpatti-ancient-pandya-kadalai-mittai-haven",
        "file": "place-kovilpatti-ancient-pandya-kadalai-mittai-haven.md",
        "category": "place",
        "name_en": "Kovilpatti: Ancient Pandya Kadalai Mittai & Black-Soil Confectionery Haven",
        "name_ta": "கோவில்பட்டி - பண்டைய பாண்டியர் காலக் கடலை மிட்டாய் மற்றும் கரிசல் இனிப்புத் தளம்",
        "era": "Medieval to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Kovilpatti (lat 9.1700, lng 77.8700), a semi-arid market town of the old Pandya country in Thoothukudi district, southern Tamil Nadu, situated on the mineral-rich Karisal black soils, renowned across the subcontinent for its artisanal jaggery-groundnut kadalai mittai confectionery, its matchstick and safety-match making industry, and dryland agro-processing of groundnut, cotton, chillies and millets, with the Chenbagavalli Amman temple at its heart.",
        "summary_ta": "கோவில்பட்டி (அட்சரேகை 9.1700, தீர்க்கரேகை 77.8700), தென் தமிழகத் தூத்துக்குடி மாவட்டத்தில் கனிமச்செறிவுள்ள கரிசல் மண்ணில் அமைந்த பண்டைய பாண்டிய நாட்டு வறண்ட சந்தை நகரம்; வெல்ல-கடலை மிட்டாய், தீப்பெட்டித் தொழில், நிலக்கடலை, பருத்தி, மிளகாய், சிறுதானிய வறண்ட நில வேளாண் பதனத் தொழில்களுக்குப் புகழ்பெற்றது; செண்பகவல்லி அம்மன் கோவில் இதன் மையம்.",
        "sources": [
            "Tinnevelly District Gazetteer (Pate, 1917)",
            "Thoothukudi District Statistical Handbook",
            "Kovilpatti Kadalai Mittai GI Application Dossier (Geographical Indications Registry, Chennai)"
        ],
        "content": "# Kovilpatti: Ancient Pandya Kadalai Mittai & Black-Soil Confectionery Haven\n\n**Kovilpatti** (கோவில்பட்டி, `lat 9.1700, lng 77.8700`) is a market town in **Thoothukudi district** of southern Tamil Nadu, in the heart of the old **Pandya** country between Madurai and Tirunelveli.\n\n### 1. Temple Town on Black Soil\n- The town grew around the **Chenbagavalli Amman and Poovananatha Swamy temple**, whose patronage the name (\"temple village\") recalls. All around stretch the **Karisal black-soil** plains: semi-arid, rainfed, and dotted with palmyra and thorn scrub.\n\n### 2. Kadalai Mittai Capital\n- Kovilpatti is synonymous with **kadalai mittai**, the jaggery-groundnut brittle made in dozens of family workshops and carrying a **GI tag** since 2020.\n\n### 3. Matches and Dryland Industry\n- With nearby Sattur and Sivakasi, the town is a centre of **matchstick and safety-match making**, and of **dryland agro-processing**: groundnut decortication, cotton ginning, chilli and millet trade.\n"
    },
    {
        "slug": "text-tamil-culinary-canons-and-sangam-references-to-kadalai-and-paagu-confections",
        "file": "text-tamil-culinary-canons-and-sangam-references-to-kadalai-and-paagu-confections.md",
        "category": "text",
        "name_en": "Tamil Culinary Canons & Sangam References to Kadalai and Paagu Confections",
        "name_ta": "தமிழ் உணவு நூல்கள் மற்றும் சங்கப் பாடல்களில் கடலை, பாகு இனிப்பு மரபுகள்",
        "era": "Sangam Era to Medieval Era",
        "year_start": -300,
        "year_end": 1600,
        "thinai": "texts",
        "summary_en": "Literary and textual records of Tamil sweet-making: Sangam verses in Perumpanarruppadai and Malaipadukadam describing the boiling of thick sugarcane juice and jaggery syrup (paagu) and hospitality feasts of sweet cakes, roasted grains and oil-seeds such as mustard (kadugu), sesame (ellu) and pulses (kadalai), and medieval Siddha culinary and pathya treatises detailing therapeutic confectionery formulations of jaggery paagu bound with roasted seeds, dry ginger and cardamom as tonic sweetmeats.",
        "summary_ta": "தமிழ் இனிப்புக் கலையின் இலக்கியச் சான்றுகள்: பெரும்பாணாற்றுப்படை, மலைபடுகடாம் ஆகிய சங்கப் பாடல்களில் கரும்புச்சாறு காய்ச்சிப் பாகு எடுத்தல், விருந்தில் இனிப்புப் பண்டங்கள், வறுத்த கடுகு, எள், கடலை போன்ற எண்ணெய் வித்துகள்; இடைக்காலச் சித்த மருத்துவ உணவு நூல்களில் வெல்லப் பாகில் வறுத்த வித்துகள், சுக்கு, ஏலம் சேர்த்த மருத்துவ இனிப்புச் செய்முறைகள்.",
        "sources": [
            "Perumpanarruppadai (Kadiyalur Uruthirangannanar)",
            "Malaipadukadam (Perunkunrur Perunkausikanar)",
            "Pathartha Guna Chintamani (Siddha Materia Medica)"
        ],
        "content": "# Tamil Culinary Canons & Sangam References to Kadalai and Paagu Confections\n\nThe modern kadalai mittai stands at the end of a long Tamil textual tradition of **boiled-sugar sweets** and **roasted seeds**.\n\n### 1. Sangam Testimony (*சங்க இலக்கியம்*)\n- **Perumpanarruppadai** describes sugarcane presses groaning in the fields and the thick juice boiled in great vats, and hosts offering travelling bards sweet foods and roasted grains.\n- **Malaipadukadam** lists the bounty of the hill and dry country served to wayfarers: honey, jaggery syrup (*paagu*), roasted grains and **oil-seeds**.\n\n### 2. Seeds in Syrup (*கடுகு, எள், கடலை*)\n- Tamil kitchens bound roasted **sesame (ellu)**, **pulses and gram (kadalai)** and other seeds in boiled jaggery paagu as *urundai* balls and slabs long before the New World peanut arrived in the 16th century; the groundnut later took over the name *kadalai*.\n\n### 3. Siddha Culinary Treatises (*சித்த உணவு நூல்கள்*)\n- Medieval **Siddha** pathya texts such as the *Pathartha Guna Chintamani* prescribe **therapeutic confections**: jaggery paagu with roasted seeds, **dry ginger** and **cardamom** as tonics for strength and digestion.\n"
    }
]

EDGES = [
    [
        "technology-groundnut-roasting-dehulling-and-split-selection-technology",
        "supplies",
        "technology-jaggery-syrup-clarification-paagu-temperature-and-cooling-crystallization",
        "material_culture",
        "Medieval to Modern Era",
        "Roasted, dehulled split groundnuts are folded into the hard-crack jaggery paagu",
        "Craft Observation"
    ],
    [
        "technology-jaggery-syrup-clarification-paagu-temperature-and-cooling-crystallization",
        "uses_tool",
        "artifact-traditional-brass-uruli-boiling-pans-and-wooden-framing-trays",
        "material_culture",
        "Medieval to Modern Era",
        "Paagu is boiled in bell-metal urulis and rolled out on teakwood marachattam trays",
        "Craft Observation"
    ],
    [
        "technology-jaggery-syrup-clarification-paagu-temperature-and-cooling-crystallization",
        "produces",
        "artifact-kadalai-mittai-brittle-slabs-spiced-with-dried-ginger-and-cardamom",
        "material_culture",
        "Medieval to Modern Era",
        "Cooled jaggery-groundnut mass sets into sukku-cardamom kadalai mittai slabs",
        "Craft Observation"
    ],
    [
        "technology-jaggery-syrup-clarification-paagu-temperature-and-cooling-crystallization",
        "applies_concept",
        "concept-caramelization-sugar-inversion-and-glass-transition-rheology",
        "material_culture",
        "Ancient to Modern Era",
        "Hard-crack boiling and rapid cooling exploit sugar inversion and glass transition",
        "Food Science Analysis"
    ],
    [
        "concept-black-soil-karisal-groundnut-terroir-and-rainfed-oil-rich-pod-agronomy",
        "supplies",
        "technology-groundnut-roasting-dehulling-and-split-selection-technology",
        "material_culture",
        "Medieval to Modern Era",
        "Rainfed Karisal black-soil groundnuts are the preferred raw kernels for roasting",
        "Agronomic Survey"
    ],
    [
        "artifact-kadalai-mittai-brittle-slabs-spiced-with-dried-ginger-and-cardamom",
        "applies_concept",
        "concept-sweetmeat-preservation-shelf-life-and-hydroscopic-equilibrium-in-palai-climates",
        "material_culture",
        "Medieval to Modern Era",
        "Low water activity and dry climate give the brittle slabs months of shelf-life",
        "Food Science Analysis"
    ],
    [
        "institution-kovilpatti-kadalai-mittai-artisanal-manufactories-and-gi-guilds",
        "produces",
        "artifact-kadalai-mittai-brittle-slabs-spiced-with-dried-ginger-and-cardamom",
        "material_culture",
        "Colonial to Modern Era",
        "Family workshops and the GI association make and certify Kovilpatti kadalai mittai",
        "GI Registry Records"
    ],
    [
        "institution-kovilpatti-kadalai-mittai-artisanal-manufactories-and-gi-guilds",
        "located_in",
        "place-kovilpatti-ancient-pandya-kadalai-mittai-haven",
        "material_culture",
        "Colonial to Modern Era",
        "The confectionery manufactories cluster around Kovilpatti's railway and bus stand",
        "Field Survey"
    ],
    [
        "concept-black-soil-karisal-groundnut-terroir-and-rainfed-oil-rich-pod-agronomy",
        "located_in",
        "place-kovilpatti-ancient-pandya-kadalai-mittai-haven",
        "material_culture",
        "Medieval to Modern Era",
        "Kovilpatti lies at the heart of the Karisal black-soil rainfed groundnut tract",
        "Soil Survey"
    ],
    [
        "text-tamil-culinary-canons-and-sangam-references-to-kadalai-and-paagu-confections",
        "documents",
        "technology-jaggery-syrup-clarification-paagu-temperature-and-cooling-crystallization",
        "material_culture",
        "Sangam Era to Medieval Era",
        "Sangam and Siddha texts record jaggery paagu boiling and seed-in-syrup confections",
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
