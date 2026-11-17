#!/usr/bin/env python3
"""
Harvester: Batch 56 Corpus 1 - Ancient Tamil Elakkai Cardamom Spicery & Montane Agroforestry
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
        "slug": "technology-elettaria-cardamomum-shade-agroforestry-capsule-picking-and-flue-curing",
        "file": "technology-elettaria-cardamomum-shade-agroforestry-capsule-picking-and-flue-curing.md",
        "category": "technology",
        "name_en": "Elettaria Cardamomum Shade Agroforestry, Capsule Picking & Flue-Curing Technology",
        "name_ta": "ஏலக்காய் நிழல் மர வேளாண்மை, காய்ப் பறிப்பு மற்றும் வெப்பக் கூடம் பதனத் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "End-to-end craft of growing and curing small cardamom (Elettaria cardamomum) beneath dense evergreen rainforest canopies of the Western Ghats (Anaimalai, Cardamom Hills): picking only physiologically mature three-valved capsules by hand at 15 to 25 day intervals with the pedicel (stalk) left intact so the capsule does not split and shed seed, washing the picked capsules in a mild alkaline washing-soda bath (about 2 percent sodium carbonate) that fixes and retains the vivid green chlorophyll, and continuous low-temperature wood-fired flue-pipe curing at 45 to 50 degrees C for 24 to 30 hours until moisture falls from about 80 percent to 10 to 12 percent.",
        "summary_ta": "மேற்குத் தொடர்ச்சி மலையின் ஆனைமலை, ஏலமலைப் பகுதிகளின் அடர்ந்த பசுமை மாறாக் காட்டு மரங்களின் நிழலில் ஏலக்காய்ச் செடிகளை வளர்த்து, முற்றிய மூன்று அறைகொண்ட காய்களைக் காம்பு உடையாமல் கையால் பறித்து விதை சிந்தாமல் காத்து, மென்மையான காரச் சோடா நீரில் கழுவிப் பச்சை நிறத்தைத் தக்கவைத்து, விறகு எரியும் புகைக்குழாய் வெப்பக் கூடத்தில் 45 முதல் 50 பாகை வெப்பத்தில் 24 முதல் 30 மணி நேரம் தொடர்ந்து உலர்த்தும் பதனத் தொழில்நுட்பம்.",
        "sources": [
            "Spices Board of India, Cardamom Post-Harvest Technology Manual",
            "Indian Cardamom Research Institute, Myladumpara Bulletins",
            "Travancore Cardamom Rules and Settlement Records (1823 onward)"
        ],
        "content": "# Elettaria Cardamomum Shade Agroforestry, Capsule Picking & Flue-Curing Technology\n\nSmall cardamom (**Elettaria cardamomum**, Tamil: **ஏலக்காய் / Elakkai**, classical **ஏலம் / Elam**) is the \"Queen of Spices\", native to the moist evergreen forests of the southern Western Ghats. Its cultivation is not field farming but **forest-floor agroforestry**: the canopy is thinned, never cleared.\n\n### 1. Shade Agroforestry (*நிழல் மர வேளாண்மை*)\n- Plantations in the **Anaimalai**, the **Cardamom Hills** (Elamalai) of Idukki, and the Bodi-Kambam slopes are raised under retained native evergreen trees at 600 to 1500 m elevation. Planters practise the *Cardamom Hill Reserve* system: undergrowth is cleared, shade trees are thinned to let 50 to 60 percent of sunlight filter through, and clumps are planted in pits filled with forest humus.\n- Clumps flower on prostrate basal panicles that creep along the leaf litter; native bees (*Apis cerana*) are the main pollinators.\n\n### 2. Capsule Picking (*காய்ப் பறிப்பு*)\n- Capsules ripen unevenly over August to February, so picking rounds are repeated every **15 to 25 days**, eight to ten rounds a season.\n- Pickers, often women of hill communities, pluck only **physiologically mature three-valved capsules** (seeds turned black, capsule full-sized but still green). Immature capsules shrivel; over-ripe ones split.\n- The capsule is snapped off **with its pedicel (stalk) intact**: tearing the capsule from the stalk ruptures the base, the valves split open during curing, and the aromatic seeds are lost.\n\n### 3. Alkaline Chlorophyll Wash (*காரநீர்க் கழுவல்*)\n- Fresh capsules are washed to remove soil, then dipped for about 10 minutes in a mild **2 percent washing-soda (sodium carbonate) solution**. The alkaline bath neutralises leaf acids that would otherwise convert chlorophyll into olive-brown pheophytin during heating, so the cured capsule retains its **vivid parrot-green** colour; it also suppresses surface moulds.\n\n### 4. Flue-Pipe Curing (*புகைக்குழாய் வெப்பக் கூடம்*)\n- Washed capsules are spread on wire-mesh or bamboo trays stacked in a closed curing house. A wood-fired furnace outside the chamber feeds hot gases through **iron or terracotta flue pipes** running along the floor, so the capsules are heated by radiant warmth without any smoke contact.\n- Temperature is held at **45 to 50 degrees C for 24 to 30 hours** (an initial sweating phase near 50 degrees C with ventilators open to drive off moisture, then a gentler finish near 45 degrees C with ventilators closed). Overheating above 55 degrees C volatilises the oil and bleaches the green.\n- Moisture falls from about 80 percent to **10 to 12 percent**; dry recovery is roughly 20 percent. Cured capsules are rubbed over wire mesh to remove floral stalk remnants, then winnowed and graded by size and colour (AGEB, AGB, AGS grades).\n"
    },
    {
        "slug": "technology-cardamom-seed-hydrodistillation-and-pan-supari-thamboolam-infusion",
        "file": "technology-cardamom-seed-hydrodistillation-and-pan-supari-thamboolam-infusion.md",
        "category": "technology",
        "name_en": "Cardamom Seed Hydrodistillation & Pan-Supari Thamboolam Infusion Technology",
        "name_ta": "ஏலக்காய் விதை ஆவி வடித்தல் மற்றும் தாம்பூல நறுமண மூட்டல் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Twin aromatic crafts built on cardamom seed: traditional hydrodistillation of freshly crushed black seeds boiled with water in tinned copper stills (sembu kalam) fitted with a bamboo or copper vapour pipe and a water-cooled condenser pot, separating pure cardamom oil (4 to 8 percent yield) floating on the aromatic hydrosol; and the courtly Thamboolam (vetrilai-paakku) chew, micro-crushing cardamom seeds with thin areca nut slivers (paakku), edible seashell lime (kilinjal chunnambu) smeared on fresh Piper betle leaves (vetrilai), clove and camphor, folded into a royal after-dinner digestif.",
        "summary_ta": "நசுக்கிய ஏலக்காய் விதைகளை நீருடன் செம்புக் கலத்தில் கொதிக்கவைத்து, மூங்கில் அல்லது செம்புக் குழாய் வழியே ஆவியைக் குளிர்ந்த நீர்க்குடத்தில் குளிரவைத்து, மிதக்கும் தூய ஏல எண்ணெயைப் பிரித்தெடுக்கும் ஆவி வடிப்பு முறையும், ஏல விதைத் தூளைப் பாக்குச் சீவல், கிளிஞ்சல் சுண்ணாம்பு, வெற்றிலை, கிராம்பு, பச்சைக் கற்பூரத்துடன் மடித்து அரச விருந்துக்குப் பின் செரிமானத்துக்காக வழங்கும் தாம்பூலம் தயாரிக்கும் முறையும்.",
        "sources": [
            "Silappadikaram, Puhar Kandam (Thamboolam in Madhavi's chambers)",
            "Siddha Formulary of India, Part I",
            "ISO 4733: Oil of Cardamom Specification"
        ],
        "content": "# Cardamom Seed Hydrodistillation & Pan-Supari Thamboolam Infusion Technology\n\nTwo technologies turned cardamom seed into fragrance: the **copper still**, which captured its volatile oil, and the **Thamboolam** (தாம்பூலம், betel quid), which released that oil in the mouth at the end of every noble meal.\n\n### 1. Seed Preparation\n- Cured capsules are split and the sticky black seeds (*ela-arisi*) separated from the papery husk. Seeds are crushed coarsely **immediately before** distillation: the oil sits in a single layer of cells beneath the seed coat and evaporates within days once ruptured.\n\n### 2. Copper-Still Hydrodistillation (*செம்புக் கல ஆவி வடிப்பு*)\n- Crushed seeds are charged into a tinned **copper still** (*sembu kalam*) with about three to four times their weight of water and boiled over a steady wood fire.\n- Steam carries the volatile oil up a domed lid into a **bamboo or copper vapour pipe** leading to a condenser pot sitting in a running-water trough. The distillate collects in a narrow-necked receiver where the oil, lighter than water, floats on the milky **hydrosol** (*ela-neer*) and is decanted.\n- Distillation runs 4 to 6 hours; yield is **4 to 8 percent** of pale yellow oil rich in alpha-terpinyl acetate and 1,8-cineole. Tinning prevents copper catalysing oxidation of the terpenes. The hydrosol is used to flavour sweets, payasam and temple prasadam.\n\n### 3. Thamboolam Infusion (*தாம்பூலம்*)\n- **Vetrilai** (Piper betle) leaves are wiped, the midrib trimmed, and smeared thinly with **kilinjal chunnambu**, edible slaked lime burnt from seashells (cowrie and clam).\n- Thin slivers of boiled or sun-dried **areca nut** (*paakku*, Areca catechu) are laid on, with **micro-crushed cardamom seed**, clove, nutmeg mace, and a speck of edible camphor (*pachai karpooram*).\n- The quid is folded into a triangle and chewed after the meal. The alkaline lime liberates arecoline and accelerates release of cardamom volatiles; the chew sweetens breath and stimulates digestion, the royal **digestif** of Sangam courts.\n"
    },
    {
        "slug": "artifact-sun-dried-and-flue-cured-green-cardamom-capsules-and-terracotta-curing-kilns",
        "file": "artifact-sun-dried-and-flue-cured-green-cardamom-capsules-and-terracotta-curing-kilns.md",
        "category": "artifact",
        "name_en": "Sun-Dried & Flue-Cured Green Cardamom Capsules & Terracotta Curing Kilns",
        "name_ta": "வெயில் மற்றும் வெப்பக் கூடத்தில் பதப்படுத்திய பச்சைக் காய்கள் மற்றும் சுடுமண் புகைக் கூடங்கள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "The physical stock and infrastructure of the cardamom estate: vibrant green flue-cured capsules and paler straw-coloured sun-dried capsules packed into airtight, moisture-proof double-lined woven jute gunny sacks with inner polythene or tarred-paper liners to stop moisture regain, alongside traditional mud-brick and terracotta flue-curing houses whose fireboxes burn split jungle hardwood billets and whose fired-clay flue ducts carry smokeless heat beneath the drying racks.",
        "summary_ta": "வெப்பக் கூடத்தில் பதப்படுத்திய பளிச்சிடும் பச்சை ஏலக்காய்களும், வெயிலில் உலர்த்திய வெளிர் வைக்கோல் நிறக் காய்களும், ஈரம் புகாத இரட்டை உறையுள்ள சணல் கோணிப் பைகளில் அடைக்கப்படும் முறையும், காட்டு வன்மர விறகுக் கட்டைகளை எரித்து, சுட்ட களிமண் குழாய்கள் வழியே புகையில்லாத வெப்பத்தை அனுப்பும் மண் செங்கல் மற்றும் சுடுமண் புகைக் கூடங்களும்.",
        "sources": [
            "Spices Board of India, AGMARK Cardamom Grading Rules",
            "Pattanam (Muziris) Excavation Reports",
            "Idukki Estate Ethnography Surveys"
        ],
        "content": "# Sun-Dried & Flue-Cured Green Cardamom Capsules & Terracotta Curing Kilns\n\nThe cardamom estate leaves behind two kinds of material evidence: the **cured capsule** packed for the market, and the **curing house** in which it was made.\n\n### 1. Green and Sun-Dried Capsules\n- **Flue-cured capsules** keep a vibrant parrot-green colour, a plump three-ridged oval shape and a closed husk. They command the premium in Arab and Gulf markets, where green colour signals freshness for *gahwa* coffee.\n- **Sun-dried capsules**, spread on mats or rock outcrops for 5 to 7 days, fade to a pale **straw or khaki colour**; they were the older pre-kiln product and were further bleached with sulphur fumes or soapnut for a cream-white grade favoured in north India.\n\n### 2. Double-Lined Gunny Sacks (*இரட்டை உறைக் கோணி*)\n- Cured cardamom is hygroscopic: above 12 percent moisture it moulds and loses colour. It is packed in **airtight, moisture-proof double-lined woven jute gunny sacks**, the inner lining of polythene (earlier tarred paper or waxed cloth), mouth folded and stitched, and stored on raised wooden platforms in dark godowns.\n\n### 3. Mud-Brick & Terracotta Curing Kilns (*சுடுமண் புகைக் கூடம்*)\n- The traditional curing house is a squat windowless chamber of **mud-brick** walls plastered with clay and cow dung, with a thatched or tiled roof and small ventilators near the eaves.\n- An external **firebox** burns split **jungle hardwood billets** (dried estate prunings), whose hot gases run through **terracotta (fired-clay) flue ducts** laid along the floor or under the racks and exit by a chimney, so the capsules are heated without touching smoke.\n- Tiered racks of split bamboo or wire mesh hold the capsules one to two layers deep. Modern estates replaced the terracotta ducts with iron pipes and electric dryers, but mud-brick kilns survive in older holdings of the Cardamom Hills.\n"
    },
    {
        "slug": "artifact-carved-brass-cardamom-crushers-gold-leaf-elakkai-boxes-and-perfume-caskets",
        "file": "artifact-carved-brass-cardamom-crushers-gold-leaf-elakkai-boxes-and-perfume-caskets.md",
        "category": "artifact",
        "name_en": "Carved Brass Cardamom Crushers, Gold-Leaf Elakkai Boxes & Perfume Caskets",
        "name_ta": "செதுக்கிய பித்தளை ஏலக்காய் இடிப்பான்கள், தங்க இழை ஏலக்காய் பேழைகள் மற்றும் நறுமணப் பெட்டிகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Luxury cardamom objects of Tamil courts and merchant houses: heavy ornate cast-brass spice mortars (elakkai-ural) with lotus and yali-carved rims and pestles; hinged gold, silver and gold-leaf-chased betel and cardamom boxes (chellam / thamboola-chellam) carried by Sangam nobility and their attendants; and compartmentalized rosewood spice caskets with fitted lids and brass corner fittings used by travelling spice merchants to carry cardamom, cloves and attar phials.",
        "summary_ta": "தாமரை, யாளி உருவங்கள் செதுக்கிய விளிம்புடைய கனமான வார்ப்புப் பித்தளை ஏலக்காய் உரல்களும் உலக்கைகளும், சங்க கால உயர்குடியினர் ஏந்திச் சென்ற கீல்மூடியுடைய தங்க, வெள்ளி, தங்க இழைப் பூச்சுடைய வெற்றிலை ஏலக்காய்ச் செல்லப் பெட்டிகளும், நறுமண வணிகர் ஏலம், கிராம்பு, அத்தர் குப்பிகளைச் சுமந்த அறைகளாகப் பிரிக்கப்பட்ட ரோஸ்வுட் நறுமணப் பேழைகளும்.",
        "sources": [
            "Silappadikaram, Puhar Kandam",
            "Thanjavur Art Gallery and Government Museum Chennai Metalware Collections",
            "Chola Temple Inscriptions on Thamboolam Endowments"
        ],
        "content": "# Carved Brass Cardamom Crushers, Gold-Leaf Elakkai Boxes & Perfume Caskets\n\nCardamom was a status spice. Its tools were therefore not humble kitchen ware but **display objects** of brass, gold, silver and fine timber.\n\n### 1. Elakkai-Ural Brass Crushers (*ஏலக்காய் உரல்*)\n- Small, heavy **cast-brass mortars** 8 to 15 cm tall, with flared rims carved with lotus petals, *yali* heads or parrots, and a matching brass pestle (*ulakkai*) with a knobbed finial. The weight lets a single tap crack the husk and crush the seeds without heating them, preserving the oil.\n- Bell-metal (*vengalam*) versions were preferred by Siddha physicians because brass does not taint the aroma.\n\n### 2. Chellam Betel & Cardamom Boxes (*செல்லம்*)\n- The **chellam** (thamboola-chellam) is a hinged box, often oval or mango-shaped, with internal compartments for betel leaf, areca, shell lime, cardamom and clove. Royal examples were of **gold or silver**, or brass and copper chased and overlaid with **gold leaf**.\n- Sangam and later courtly poetry describes attendants (*adaippaiyar*, betel-bag bearers) carrying the noble's betel pouch and box; the office of *adaippam* (betel bearer) appears in Chola inscriptions.\n\n### 3. Rosewood Perfume & Spice Caskets (*நறுமணப் பேழை*)\n- Travelling spice merchants carried **compartmentalized rosewood** (*eetti*, Dalbergia latifolia) caskets with fitted sliding lids, brass corner plates and hasps. Each chamber held a different spice (cardamom, clove, nutmeg, mace) or small glass and metal phials of attar and cardamom oil, displayed to buyers at port and temple fairs.\n"
    },
    {
        "slug": "concept-1-8-cineole-and-alpha-terpinyl-acetate-volatile-ester-aroma-chemistry",
        "file": "concept-1-8-cineole-and-alpha-terpinyl-acetate-volatile-ester-aroma-chemistry.md",
        "category": "concept",
        "name_en": "1,8-Cineole & Alpha-Terpinyl Acetate Volatile Ester Aroma Chemistry",
        "name_ta": "1,8-சினிமியோல் மற்றும் ஆல்பா-டெர்பினைல் அசிட்டேட் நறுமண எஸ்டர் வேதியியல்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "Phytochemical profile of cardamom essential oil, dominated by the monoterpenoid ester alpha-terpinyl acetate (35 to 45 percent), which gives the sweet, floral, balsamic note, and the bicyclic ether 1,8-cineole (eucalyptol, 30 to 40 percent), which gives the refreshing, cooling camphoraceous pungency, with minor linalool, linalyl acetate, limonene, sabinene and geraniol; the ester-to-ether ratio defines aroma quality, and the volatiles act as sialagogues stimulating salivary secretion and reflex gastric pepsinogen release.",
        "summary_ta": "ஏல எண்ணெயின் இனிய மலர் மணம் தரும் ஆல்பா-டெர்பினைல் அசிட்டேட் எஸ்டர் (35 முதல் 45 விழுக்காடு), குளிர்ச்சியான கற்பூர மணம் தரும் 1,8-சினியோல் (யூகலிப்டால், 30 முதல் 40 விழுக்காடு) ஆகிய இரு முதன்மை வேதிப்பொருட்களின் சமநிலை, லினலூல், லிமோனீன் போன்ற துணைப்பொருட்கள், உமிழ்நீர்ச் சுரப்பையும் இரைப்பை பெப்சினோஜன் வெளியீட்டையும் தூண்டும் செயல்பாடு குறித்த வேதியியல் கருத்து.",
        "sources": [
            "ISO 4733: Oil of Cardamom Specification",
            "Journal of Essential Oil Research: GC-MS Profiles of Elettaria cardamomum",
            "Siddha Gunapadam: Mooligai Vaguppu"
        ],
        "content": "# 1,8-Cineole & Alpha-Terpinyl Acetate Volatile Ester Aroma Chemistry\n\nCardamom's aroma is a chemical duet. Two molecules make up about three quarters of its essential oil (4 to 8 percent of seed weight), and their ratio is the single best predictor of quality.\n\n### 1. Alpha-Terpinyl Acetate (35 to 45 percent)\n- An **ester** of the monoterpene alcohol alpha-terpineol with acetic acid (C12H20O2). It carries the **sweet, floral, balsamic, fruity** body of cardamom.\n- Being an ester, it is vulnerable to **hydrolysis**: moisture, heat above 55 degrees C during curing, or long storage of crushed seed converts it back to alpha-terpineol and acetic acid, flattening the bouquet. This is why seeds are crushed only before use.\n\n### 2. 1,8-Cineole (30 to 40 percent)\n- A **bicyclic monoterpenoid ether** (eucalyptol, C10H18O), the same molecule that dominates eucalyptus oil. It gives the **refreshing, cooling, camphoraceous** pungency and activates the TRPM8 cold receptor, the chemical basis of cardamom's \"cooling\" reputation.\n- Oils with a higher ester-to-cineole ratio (Alleppey Green, Indian Mysore and Malabar types) are judged finer than harsh, cineole-heavy oils (Guatemalan bulk, large cardamom).\n\n### 3. Minor Volatiles\n- **Linalool** and **linalyl acetate** (floral, 2 to 6 percent), **limonene** (citrus), **sabinene**, **alpha-terpineol**, **geraniol** and **nerol**. Together they round the profile.\n\n### 4. Physiological Action\n- The volatiles are **sialagogues**: on the tongue they stimulate a reflex surge of **salivary secretion** (salivary amylase), and through the cephalic phase of digestion trigger vagal release of gastric acid and **pepsinogen** from chief cells.\n- 1,8-Cineole is spasmolytic on gut smooth muscle and antimicrobial against oral bacteria, explaining carminative and breath-freshening use.\n"
    },
    {
        "slug": "concept-elettaria-rhizomatous-understory-canopy-symbiosis-and-montane-microclimate",
        "file": "concept-elettaria-rhizomatous-understory-canopy-symbiosis-and-montane-microclimate.md",
        "category": "concept",
        "name_en": "Elettaria Rhizomatous Understory-Canopy Symbiosis & Montane Microclimate",
        "name_ta": "ஏலக்காய் வேர்த்தண்டு மற்றும் மழைக்காட்டுக் கூரை மரங்களின் கூட்டுயிர் சூழலியல்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "Ecological concept of cardamom as an obligate shade-dwelling rhizomatous herb of the evergreen understory: it requires 50 to 60 percent filtered sunlight beneath native canopy trees such as Cullenia exarillata (vedipla) and Mesua ferrea (nangu / ironwood), ambient relative humidity above 80 percent, cool montane temperatures of 10 to 35 degrees C, 1500 to 4000 mm rainfall, and friable, humus-rich acidic forest-floor loams where arbuscular mycorrhizal fungi exchange phosphorus and nutrients with its shallow rhizomes in return for carbon.",
        "summary_ta": "ஏலக்காய் நிழலை மட்டுமே விரும்பும் வேர்த்தண்டுச் செடி; வெடிப்பிலா (கல்லேனியா), நாங்கு (மெசுவா ஃபெர்ரியா) போன்ற மழைக்காட்டு உயர் மரங்களின் கூரையின் கீழ் 50 முதல் 60 விழுக்காடு வடிகட்டிய சூரிய ஒளி, 80 விழுக்காட்டுக்கு மேல் காற்று ஈரப்பதம், குளிர்ந்த மலைக் காலநிலை, மட்கிய இலைச் சத்து நிறைந்த தளர்ந்த காட்டு மண், வேர்ப்பூஞ்சைகளுடன் சத்துப் பரிமாற்றம் ஆகியவற்றைச் சார்ந்து வாழும் கூட்டுயிர் சூழலியல் கருத்து.",
        "sources": [
            "Indian Cardamom Research Institute, Myladumpara Bulletins",
            "Pascal, J.-P., Wet Evergreen Forests of the Western Ghats of India (1988)",
            "Kurinjippattu (Kapilar)"
        ],
        "content": "# Elettaria Rhizomatous Understory-Canopy Symbiosis & Montane Microclimate\n\nCardamom cannot be grown in the open. It is an **obligate understory herb**, a member of the ginger family (Zingiberaceae) that evolved on the dim, wet floor of the southern Western Ghats evergreen forest, and its cultivation succeeds only by keeping that forest standing.\n\n### 1. Filtered Light (*வடிகட்டிய ஒளி*)\n- The plant needs **50 to 60 percent filtered sunlight**. Full sun scorches and yellows the leaves, closes stomata and aborts flowers; deep shade (below 30 percent light) produces lush leaves but few panicles.\n- The preferred shade canopy is native evergreen trees: **Cullenia exarillata** (*vedipla*, a dominant emergent of the Cardamom Hills), **Mesua ferrea** (*nangu*, Ceylon ironwood), *Palaquium ellipticum*, *Artocarpus heterophyllus* and *Vateria indica*. Their high, layered crowns diffuse light while deep roots draw water from below the cardamom root zone, avoiding competition.\n\n### 2. Montane Microclimate\n- Elevation 600 to 1500 m; temperature 10 to 35 degrees C; rainfall 1500 to 4000 mm, spread by both monsoons; and **relative humidity above 80 percent**. The canopy traps mist and cuts wind, keeping leaf temperature low and humidity high through the dry months.\n\n### 3. Rhizome and Soil Symbiosis\n- The plant grows from a **shallow, creeping rhizome** that sends up leafy pseudostems and prostrate flowering panicles. Its fine roots lie in the top 30 cm of **friable, humus-rich, slightly acidic (pH 5.0 to 6.5) forest loam** built from canopy leaf litter.\n- Roots are colonised by **arbuscular mycorrhizal fungi**, which extend hyphae into the litter, deliver phosphorus, zinc and water to the rhizome, and receive plant sugars in return. Clearing the canopy breaks the litter supply, dries the soil and collapses this exchange.\n"
    },
    {
        "slug": "concept-siddha-cardamom-pitta-cooling-carminative-gastronomy-and-anti-emetic-therapeutics",
        "file": "concept-siddha-cardamom-pitta-cooling-carminative-gastronomy-and-anti-emetic-therapeutics.md",
        "category": "concept",
        "name_en": "Siddha Cardamom Pitta-Cooling Carminative Gastronomy & Anti-Emetic Therapeutics",
        "name_ta": "சித்த மருத்துவ ஏலக்காய் பித்த சமன, வாயு அகற்று உணவியல் மற்றும் வாந்தி தடுப்பு மருத்துவம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Siddha Materia Medica concept classifying Elam (cardamom) as a premier Tridosha-harmonizing aromatic carminative: unusually among spices it cools excess metabolic Pitta (Pitham) while dispelling Vatham wind and drying Kabam, so it relieves dyspepsia, flatulence and burning acidity, stops nausea and vomiting (including morning sickness and travel sickness), quenches thirst, and sweetens foul oral breath; it is the cooling corrective (thiruthi) added to hot spice formulas and sweets.",
        "summary_ta": "சித்த குணபாடத்தில் ஏலம் முக்குற்றங்களையும் சமன்செய்யும் முதன்மை நறுமணச் சரக்கு; பிற காரச் சரக்குகளைப் போலன்றி மிகுந்த பித்தத்தைக் குளிர்வித்து, வாதக் காற்றை அகற்றி, கபத்தை உலர்த்தி, அசீரணம், வயிற்று உப்புசம், நெஞ்செரிச்சல், குமட்டல், வாந்தி, தாகம், வாய் துர்நாற்றம் ஆகியவற்றைப் போக்கும் குளிர்ச்சி தரும் மருந்தும் உணவு மணமூட்டியும் ஆகும்.",
        "sources": [
            "Pathartha Guna Chinthamani",
            "Agathiyar Gunavagadam",
            "Siddha Formulary of India, Part I (Elathi Chooranam)"
        ],
        "content": "# Siddha Cardamom Pitta-Cooling Carminative Gastronomy & Anti-Emetic Therapeutics\n\nIn Siddha *gunapadam* (materia medica), **Elam** (ஏலம்) occupies a special place: it is a spice that **cools**. Where pepper, ginger and long pepper inflame Pitta, cardamom calms it, which is why it is added to nearly every hot formula as a corrective.\n\n### 1. Classification\n- Taste (*suvai*): **kaarppu** (pungent) with a sweet aftertaste; potency (*veeriyam*): mildly **cooling** (*seetham*) in its overall action on Pitta; post-digestive effect (*pirivu*): sweet.\n- It is counted among the **Tridosha-harmonizing** drugs that balance all three humours (**mukkuttram**): it dispels **Vatham** (wind, flatulence), dries excess **Kabam** (phlegm), and cools excess metabolic **Pitham** (heat, acidity).\n\n### 2. Carminative Gastronomy\n- Cardamom is the classic finisher of Tamil sweets and rich dishes: *payasam*, *sakkarai pongal*, *kesari* and milk sweets, where it counters the heaviness of ghee and milk, and in spiced meat dishes, where it balances the heat of pepper and chilli.\n- It relieves **dyspepsia**, bloating, burning acidity and colic; cardamom-infused water and buttermilk are summer coolants.\n\n### 3. Anti-Emetic Therapeutics (*வாந்தி தடுப்பு*)\n- Siddha texts prescribe Elam above all to **stop nausea and vomiting**: chewing a pod or taking roasted cardamom powder with honey for travel sickness, bilious vomiting and **morning sickness** in pregnancy, and **Elathi Chooranam** (cardamom-led compound powder) for vomiting, hiccup, thirst and indigestion.\n- It **sweetens oral breath** (halitosis), freshens the mouth after betel, and soothes throat and voice; Siddha texts list it among remedies for *vaai naatram* (foul breath) and *thaagam* (excessive thirst).\n"
    },
    {
        "slug": "institution-cardamom-hills-foraging-tribes-and-bodinayakkanur-spice-auction-guilds",
        "file": "institution-cardamom-hills-foraging-tribes-and-bodinayakkanur-spice-auction-guilds.md",
        "category": "institution",
        "name_en": "Cardamom Hills Foraging Tribes & Bodinayakkanur Spice Auction Guilds",
        "name_ta": "ஏலக்காய் மலை பழங்குடி சேகரிப்போர் மற்றும் போடிநாயக்கனூர் ஏல வணிகக் கூட்டமைப்புகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "The two-tier institution of the cardamom trade: indigenous hill foraging collectives of the Cardamom Hills and High Ranges, chiefly the Mannan (with their own Mannan raja at Kozhimala) and the Muthuvan, who gathered wild cardamom under customary forest tenure and paid hill produce to the Travancore crown monopoly, linked to the historic Bodinayakkanur spice trade guild, the Cardamom City of India, whose licensed auctioneers, commission agents and dealers run massive weekly open-outcry and now Spices Board e-auctions.",
        "summary_ta": "ஏலமலை மற்றும் உயர்மலைத் தொடர்களில் மரபுவழிக் காட்டுரிமையின் கீழ் காட்டு ஏலக்காயைச் சேகரித்து வந்த மன்னான், முதுவர் பழங்குடிக் கூட்டங்களும், அவர்களின் விளைபொருளை வாங்கி, இந்தியாவின் ஏலக்காய் நகரமான போடிநாயக்கனூரில் வாராந்திரப் பெரும் ஏலச் சந்தைகளை நடத்தும் உரிமம் பெற்ற ஏல வணிகர், தரகர், வியாபாரிகள் கூட்டமைப்பும் இணைந்த இரு அடுக்கு வணிக அமைப்பு.",
        "sources": [
            "Travancore State Manual (Nagam Aiya, 1906)",
            "Spices Board of India, Cardamom (Licensing and Marketing) Rules, 1987",
            "Madurai District Gazetteer"
        ],
        "content": "# Cardamom Hills Foraging Tribes & Bodinayakkanur Spice Auction Guilds\n\nCardamom moved from forest to world market through two linked institutions: the **forest communities** who knew where it grew, and the **merchant guild town** that priced it.\n\n### 1. Mannan and Muthuvan Foragers (*மன்னான், முதுவர்*)\n- The **Mannan** of the Idukki high ranges are one of the few tribes in India with a living hereditary king, the **Mannan raja** (seat at Kozhimala), who presides over clan councils and forest tenure. Their oral tradition traces their migration from Madurai with the Pandyan court.\n- The **Muthuvan** (Muduvar) of the Anamalai and Munnar ranges, also tracing origins to Madurai (carrying their children on their backs, *mudhugu*, hence the name), practised shifting cultivation and collected wild cardamom, honey and medicinal roots.\n- Wild cardamom was gathered by clearing undergrowth around naturally regenerating clumps; harvest rights over each forest patch were held by clans under **customary tenure**.\n\n### 2. Crown Monopoly and Forest Contract\n- From the 1820s the Travancore state declared cardamom a **royal monopoly**; hill peoples delivered produce to state depots for fixed payment, and from the 1890s the **Cardamom Hill Reserve** leases opened forest land to settler planters, many of them Tamil cultivators from the Bodi and Kambam valleys.\n\n### 3. Bodinayakkanur Auction Guilds (*போடி ஏலச் சந்தை*)\n- **Bodinayakkanur**, at the foot of the Bodi Mettu ghat road, became the assembly mart where curing houses, commission mandis and dealers' warehouses converge: the **Cardamom City of India**.\n- Licensed **auctioneers** conduct the trade: estate lots are sampled, graded by size, colour and litre-weight, and sold by open bidding. The **Spices Board** now runs regular **e-auctions** at Bodinayakkanur and Puttady, the price-setting market for Indian small cardamom.\n"
    },
    {
        "slug": "place-bodinayakkanur-ancient-western-ghats-elakkai-cardamom-spicery-haven",
        "file": "place-bodinayakkanur-ancient-western-ghats-elakkai-cardamom-spicery-haven.md",
        "category": "place",
        "name_en": "Bodinayakkanur: Ancient Western Ghats Elakkai Cardamom Spicery Haven",
        "name_ta": "போடிநாயக்கனூர் - பண்டைய மேற்குத் தொடர்ச்சி மலை ஏலக்காய் மற்றும் நறுமணப் பெருநகரம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "kurinji",
        "summary_en": "Bodinayakkanur (lat 10.0104, lng 77.3486), the mountain-pass portal at the foot of the High Ranges and the Bodi Mettu ghat in Theni district, world capital of the green cardamom trade, funnelling capsules from the Anaimalai-Periyar rainforest estates of Idukki down the hairpin ghat road through the Theni-Kambam valley to Madurai and onward to the Coromandel ports of Thoothukudi and Nagapattinam, a hill-produce gateway since the Pandya era and a Nayak palayam seat.",
        "summary_ta": "தேனி மாவட்டத்தில் உயர்மலைத் தொடர் மற்றும் போடிமெட்டு மலைப்பாதையின் அடிவாரத்தில் அமைந்த போடிநாயக்கனூர் (அட்சரேகை 10.0104, தீர்க்கரேகை 77.3486), ஆனைமலை-பெரியார் மழைக்காட்டுத் தோட்டங்களின் பச்சை ஏலக்காயை மதுரை வழியாகக் கோரமண்டல் துறைமுகங்களுக்குக் கொண்டு சேர்க்கும் உலக ஏலக்காய் வணிகத் தலைநகரம்; பாண்டியர் காலம் முதல் மலைப்பொருள் வாயிலும் நாயக்கர் பாளையத் தலைநகருமாகும்.",
        "sources": [
            "Madurai District Gazetteer",
            "Spices Board of India Auction Records",
            "Bodinayakkanur Zamindari Records"
        ],
        "content": "# Bodinayakkanur: Ancient Western Ghats Elakkai Cardamom Spicery Haven\n\n**Bodinayakkanur** (போடிநாயக்கனூர், `lat 10.0104, lng 77.3486`), \"Bodi\" for short, lies in Theni district at the north-western head of the Kambam valley, directly beneath the wall of the **High Ranges** of the Western Ghats.\n\n### 1. The Mountain-Pass Portal\n- Above the town the **Bodi Mettu** (போடிமெட்டு) ghat road climbs some 1,600 m in a chain of hairpin bends to the crest of the range and down into Idukki, the shortest route between the Tamil plains and the **Anaimalai-Periyar** rainforest cardamom estates of Udumbanchola, Santhanpara and Munnar.\n- For centuries head-loads and pack-bullock caravans of cardamom, pepper, honey and forest produce descended this pass; today trucks carry estate lots to Bodi's curing houses and godowns.\n\n### 2. World Capital of Green Cardamom\n- Bodi is called the **Cardamom City of India**: the largest concentration of cardamom dealers, graders, auction houses and export packers in the country, hosting Spices Board e-auctions that set the price of Indian small cardamom.\n\n### 3. Route to Madurai and the Coromandel Coast\n- From Bodi the trade ran east through Theni and Andipatti to **Madurai**, the Pandya capital, and from there to the **Coromandel ports** (Korkai and later Thoothukudi on the Gulf of Mannar, and Nagapattinam), linking the western hills to the eastern sea trade, complementing the western outlet through Muziris.\n- The town grew as the seat of the **Bodinayakkanur palayam**, a Nayak-era zamindari whose chiefs controlled the pass and taxed hill produce.\n"
    },
    {
        "slug": "text-sangam-corpus-silappadikaram-and-periplus-on-elakkai-cardamom-tributes",
        "file": "text-sangam-corpus-silappadikaram-and-periplus-on-elakkai-cardamom-tributes.md",
        "category": "text",
        "name_en": "Sangam Corpus, Silappadikaram & Periplus on Elakkai Cardamom Tributes",
        "name_ta": "சங்க இலக்கியம், சிலப்பதிகாரம் மற்றும் பெரிப்ளூஸ் குறிப்புகளில் ஏலக்காய் நறுமண வணிகம்",
        "era": "Sangam Era to Early Medieval Era",
        "year_start": -300,
        "year_end": 800,
        "thinai": "kurinji",
        "summary_en": "Classical sources on cardamom: the Vanji Kandam (Kaatchi Kaathai) of Silappadikaram, where the hill-dwelling Kuravar bring King Cheran Senguttuvan mountain tributes of elephant ivory, sandalwood, agil, pepper and fragrant hill produce including elam (cardamom) during his royal sojourn in the Periyar hills; Sangam Kurinji poems naming elam among forest aromatics; and the Greco-Roman merchant record, in which the Periplus of the Erythraean Sea describes the Malabar pepper and malabathrum trade of Muziris while Pliny, Dioscorides and the Alexandrian Tariff name cardamomum and amomum as precious Indian spices.",
        "summary_ta": "சிலப்பதிகாரம் வஞ்சிக் காண்டம் காட்சிக் காதையில் பெரியாற்றங்கரை மலைச்சாரலில் தங்கிய சேரன் செங்குட்டுவனுக்குக் குன்றக் குறவர் யானைத் தந்தம், சந்தனம், அகில், மிளகு, ஏலம் உள்ளிட்ட மலைப்பொருட்களைத் திறையாகக் கொணர்ந்ததும், சங்கக் குறிஞ்சிப் பாடல்களில் ஏலம் காட்டு நறுமணப் பொருளாகக் குறிக்கப்படுவதும், பெரிப்ளூஸ், பிளினி, டயோஸ்கொரிடஸ் ஆகிய கிரேக்க-உரோமானியக் குறிப்புகளில் மலபார் நறுமண வணிகம் போற்றப்படுவதும்.",
        "sources": [
            "Silappadikaram, Vanji Kandam: Kaatchi Kaathai (Ilango Adigal)",
            "Periplus of the Erythraean Sea 54-56",
            "Pliny the Elder, Natural History XII"
        ],
        "content": "# Sangam Corpus, Silappadikaram & Periplus on Elakkai Cardamom Tributes\n\n### 1. Silappadikaram: The Hill Princes' Tribute\n- In the **Kaatchi Kaathai** (காட்சிக் காதை) of the **Vanji Kandam**, Ilango Adigal describes **Cheran Senguttuvan** camped with his queen on the sandy banks of the Periyar in the Western Ghats. The **Kuravar** (குறவர்) hill people and mountain chiefs come before him bearing **tributes of the hills**: elephant tusks (**ivory**), **sandalwood**, eaglewood (*agil*), pepper vines, honey, peacock feathers, hill fruits and fragrant produce, among which later commentators and Tamil scholars place **elam** (cardamom), the defining aromatic of those slopes.\n- They also bring news of a woman who ascended to heaven beneath a vengai tree, the episode that leads Senguttuvan to raise the Kannagi (Pattini) cult.\n\n### 2. Sangam Kurinji Poetry\n- Kurinji-tinai poems of the hill country (Kurinjippattu, Malaipadukadam, Akananuru) catalogue the aromatic plants of the slopes, naming **elam** among forest scents together with sandal, agil and pepper, and the *Elathi* of the post-Sangam minor classics is named after the cardamom-led six-spice compound.\n\n### 3. Greco-Roman Records\n- The **Periplus of the Erythraean Sea** (1st century CE, sections 54 to 56) praises the Chera port **Muziris** and Nelkynda, exporting pepper, **malabathrum** and fine goods to Roman ships. Cardamom itself (**cardamomum**, and the related **amomum**) is named among costly Indian aromatics by **Pliny** (Natural History XII), **Dioscorides** (De Materia Medica I) and the Alexandrian customs tariff of Roman law (*Digest* 39.4.16), which lists cardamomum as a dutiable eastern spice.\n"
    }
]

EDGES = [
    [
        "technology-elettaria-cardamomum-shade-agroforestry-capsule-picking-and-flue-curing",
        "produces",
        "artifact-sun-dried-and-flue-cured-green-cardamom-capsules-and-terracotta-curing-kilns",
        "material_culture",
        "Sangam Era to Modern Era",
        "Pedicel-intact picking, alkaline washing and flue-curing yield the green capsules cured in terracotta kilns",
        "Craft Observation"
    ],
    [
        "technology-elettaria-cardamomum-shade-agroforestry-capsule-picking-and-flue-curing",
        "applies_concept",
        "concept-elettaria-rhizomatous-understory-canopy-symbiosis-and-montane-microclimate",
        "material_culture",
        "Sangam Era to Modern Era",
        "Shade agroforestry thins but retains the evergreen canopy to keep 50-60 percent filtered light and high humidity",
        "Agronomic Studies"
    ],
    [
        "technology-cardamom-seed-hydrodistillation-and-pan-supari-thamboolam-infusion",
        "embodies",
        "concept-1-8-cineole-and-alpha-terpinyl-acetate-volatile-ester-aroma-chemistry",
        "material_culture",
        "Sangam Era to Modern Era",
        "Copper-still distillation captures the alpha-terpinyl acetate and 1,8-cineole volatile oil of the seed",
        "Chemical Analysis"
    ],
    [
        "technology-cardamom-seed-hydrodistillation-and-pan-supari-thamboolam-infusion",
        "utilizes",
        "artifact-carved-brass-cardamom-crushers-gold-leaf-elakkai-boxes-and-perfume-caskets",
        "material_culture",
        "Sangam Era to Modern Era",
        "Thamboolam seeds are crushed in brass elakkai-urals and served from chellam betel boxes",
        "Ethnoarchaeology"
    ],
    [
        "artifact-carved-brass-cardamom-crushers-gold-leaf-elakkai-boxes-and-perfume-caskets",
        "embodies",
        "concept-siddha-cardamom-pitta-cooling-carminative-gastronomy-and-anti-emetic-therapeutics",
        "material_culture",
        "Sangam Era to Modern Era",
        "The post-meal betel and cardamom box expresses the Siddha carminative, breath-sweetening use of Elam",
        "Culinary Ethnography"
    ],
    [
        "concept-1-8-cineole-and-alpha-terpinyl-acetate-volatile-ester-aroma-chemistry",
        "underpins",
        "concept-siddha-cardamom-pitta-cooling-carminative-gastronomy-and-anti-emetic-therapeutics",
        "material_culture",
        "Sangam Era to Modern Era",
        "Cooling cineole and sialagogue esters explain cardamom's Pitta-cooling, carminative and anti-emetic action",
        "Pharmacological Studies"
    ],
    [
        "institution-cardamom-hills-foraging-tribes-and-bodinayakkanur-spice-auction-guilds",
        "operates_in",
        "place-bodinayakkanur-ancient-western-ghats-elakkai-cardamom-spicery-haven",
        "material_culture",
        "Sangam Era to Modern Era",
        "Bodinayakkanur's licensed auctioneers and dealers price the cardamom brought down from the High Ranges",
        "Historical Geography"
    ],
    [
        "place-bodinayakkanur-ancient-western-ghats-elakkai-cardamom-spicery-haven",
        "cultivates",
        "technology-elettaria-cardamomum-shade-agroforestry-capsule-picking-and-flue-curing",
        "material_culture",
        "Sangam Era to Modern Era",
        "Bodi's curing houses and the estates above Bodi Mettu sustain shade cultivation and flue-curing",
        "Geographical Survey"
    ],
    [
        "institution-cardamom-hills-foraging-tribes-and-bodinayakkanur-spice-auction-guilds",
        "supplies",
        "artifact-sun-dried-and-flue-cured-green-cardamom-capsules-and-terracotta-curing-kilns",
        "material_culture",
        "Sangam Era to Modern Era",
        "Forest foragers and estate auctions move graded green capsules in double-lined gunny sacks to market",
        "Trade Records"
    ],
    [
        "text-sangam-corpus-silappadikaram-and-periplus-on-elakkai-cardamom-tributes",
        "documents",
        "institution-cardamom-hills-foraging-tribes-and-bodinayakkanur-spice-auction-guilds",
        "material_culture",
        "Sangam Era to Early Medieval Era",
        "Silappadikaram's Kuravar hill tributes to Senguttuvan record the forest-to-court cardamom supply chain",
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
