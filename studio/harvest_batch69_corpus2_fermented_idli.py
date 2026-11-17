#!/usr/bin/env python3
"""
Harvester: Batch 69 Corpus 2 - Ancient Tamil Black Gram & Fermented Rice Batter Thermodynamics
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
        "slug": "technology-wet-stone-mortar-grinding-and-ulundu-mucilage-emulsification",
        "file": "technology-wet-stone-mortar-grinding-and-ulundu-mucilage-emulsification.md",
        "category": "technology",
        "name_en": "Wet-Stone Mortar Grinding & Ulundu Mucilage Emulsification Technology",
        "name_ta": "ஈரக்கல் ஆட்டுக்கல் அரைப்பு மற்றும் உளுந்து பிசின் கூழ்மமாக்கல் தொழில்நுட்பம்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Manual grinding of soaked, dehulled black gram (Vigna mungo, ulundu) in a deep concave granite aattukal mortar: the grinder rotates the kulavi pestle stone with one hand while sprinkling small increments of chilled water with the other, folding and aerating the slurry with circular hand swirls until the soluble arabinogalactan mucilage is drawn out into a fluffy, glossy, voluminous white foam that floats in water and holds trapped air bubbles, before it is folded together with coarsely ground, rava-textured parboiled idli rice and salt.",
        "summary_ta": "ஊறவைத்துத் தோல் நீக்கிய உளுந்தை ஆழமான குழிவுடைய கருங்கல் ஆட்டுக்கல்லில் கையால் அரைத்தல்: ஒரு கையால் குழவியைச் சுழற்றி, மறு கையால் சிறிது சிறிதாகக் குளிர்ந்த நீர் தெளித்து, வட்டமாகக் கையால் புரட்டிக் காற்றூட்டி, உளுந்தின் கரையும் அரபினோகேலக்டன் பிசினை வெளிக்கொணர்ந்து, நீரில் மிதக்கும் அளவுக்குக் காற்றுக் குமிழ்களைத் தாங்கும் பஞ்சு போன்ற பளபளப்பான வெண்மை நுரை மாவாக்கி, பின்னர் ரவை போலக் கரகரப்பாக அரைத்த புழுங்கல் அரிசி மாவுடனும் உப்புடனும் சேர்த்துக் கலக்கும் தொழில்நுட்பம்.",
        "sources": [
            "Steinkraus, Handbook of Indigenous Fermented Foods (Idli chapter)",
            "Central Food Technological Research Institute (CFTRI) Mysore, Studies on Black Gram Batter Rheology",
            "Oral Testimony of Tamil Household Aattukal Grinders"
        ],
        "content": "# Wet-Stone Mortar Grinding & Ulundu Mucilage Emulsification Technology\n\nThe soul of an idli is made in the **aattukal** (ஆட்டுக்கல்), long before any steam touches it.\n\n### 1. Soaking and Dehulling (*ஊறவைத்தல்*)\n- Whole or split **ulundu** (*Vigna mungo*, black gram) is soaked four to six hours and rubbed free of its black skins, leaving creamy white cotyledons.\n\n### 2. Grinding with Chilled Water (*அரைத்தல்*)\n- The dal is fed into the hollow of the granite basin and the **kulavi** pestle is turned by hand. Small splashes of **chilled water** are added at intervals; cold water stops the friction heat that would kill the batter's lift.\n- With each turn the grinder **swirls and folds** the slurry back under the stone, beating air into it.\n\n### 3. Mucilage Foam (*பிசின் நுரை*)\n- As the cells break, the dal releases a slippery **arabinogalactan mucilage** with its globulin proteins. The paste swells into a **fluffy, glossy white foam**; a pinch dropped in water floats.\n\n### 4. Folding with Rice (*கலத்தல்*)\n- **Parboiled idli rice** is ground separately to a coarse, rava-like grit and folded into the ulundu foam with salt by hand, which also seeds the batter with the hand's own microflora.\n"
    },
    {
        "slug": "technology-lactic-heterofermentative-batter-leavening-and-cloth-steam-vaporization",
        "file": "technology-lactic-heterofermentative-batter-leavening-and-cloth-steam-vaporization.md",
        "category": "technology",
        "name_en": "Lactic Heterofermentative Batter Leavening & Cloth Steam-Vaporization Technology",
        "name_ta": "லாக்டிக் நொதித்தல் மாவுப் பொங்குதல் மற்றும் துணி நீராவியாக்கல் தொழில்நுட்பம்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Overnight ambient incubation of the rice and black gram batter at 28-32°C, letting indigenous microflora (Leuconostoc mesenteroides and wild yeasts) generate CO2 gas and lactic acid so that the batter doubles in volume and its pH falls to about 4.5, followed by ladling the risen batter onto wet unbleached muslin cloth lining multi-tiered perforated idli plates and steam-cooking for ten to twelve minutes inside an enclosed idli paanai vessel until starch gelatinization and protein coagulation set soft, spongy, easily digestible steamed cakes.",
        "summary_ta": "அரிசி-உளுந்து மாவை இரவு முழுவதும் 28-32°C சுற்றுப்புற வெப்பத்தில் வைத்து, இயற்கை நுண்ணுயிர்கள் (லியூகோநாஸ்டாக் மெசென்டிராய்டிஸ், காட்டு ஈஸ்ட்) கரியமில வாயுவையும் லாக்டிக் அமிலத்தையும் உருவாக்கி மாவை இருமடங்காகப் பொங்கச் செய்து pH-ஐ சுமார் 4.5 ஆகக் குறைத்து, பின்னர் பொங்கிய மாவைப் பல அடுக்குத் துளையிட்ட இட்லித் தட்டுகளில் விரித்த ஈரமான வெளுக்காத மஸ்லின் துணியில் ஊற்றி, மூடிய இட்லிப் பானையில் பத்துப் பன்னிரண்டு நிமிடம் நீராவியில் அவித்து, மாவுச்சத்து கூழ்மமாகி மென்மையான, பஞ்சு போன்ற, எளிதில் செரிக்கும் இட்லிகளாக்கும் தொழில்நுட்பம்.",
        "sources": [
            "Mukherjee et al., Role of Leuconostoc mesenteroides in Leavening of Idli Batter (Applied Microbiology)",
            "Steinkraus, Handbook of Indigenous Fermented Foods (Idli chapter)",
            "Oral Testimony of Tamil Household Idli Makers"
        ],
        "content": "# Lactic Heterofermentative Batter Leavening & Cloth Steam-Vaporization Technology\n\nAn idli is risen by microbes and set by steam.\n\n### 1. Overnight Rise (*புளித்தல், பொங்குதல்*)\n- The mixed batter is covered and left **overnight at 28-32°C**. No starter is added: microbes from the grain, the stone and the hand begin to grow.\n- **Leuconostoc mesenteroides**, a heterofermentative lactic acid bacterium, breaks sugars into **lactic acid and CO2**. The gas is caught in the ulundu foam and the batter **doubles in volume**, its pH falling to about **4.5**, giving the faint sour aroma of a ready maavu.\n\n### 2. Cloth-Lined Plates (*இட்லித் துணி*)\n- Wet **unbleached muslin** is spread over **multi-tiered perforated plates**. The risen batter is ladled into each hollow without knocking out the gas.\n\n### 3. Steam Vaporization (*நீராவியில் அவித்தல்*)\n- The stacked plates go into the **idli paanai**, a closed pot with boiling water below. Steam rises through the holes and cloth for ten to twelve minutes; **starch gelatinizes** and proteins set around the bubbles.\n- The cloth is lifted and inverted to release **soft, spongy, white cakes** that are easy to digest.\n"
    },
    {
        "slug": "artifact-monolithic-granite-aattukal-wet-grinders-and-earthen-steaming-kudams",
        "file": "artifact-monolithic-granite-aattukal-wet-grinders-and-earthen-steaming-kudams.md",
        "category": "artifact",
        "name_en": "Monolithic Granite Aattukal Wet-Grinders & Earthen Steaming Kudams",
        "name_ta": "ஒற்றைக்கல் கருங்கல் ஆட்டுக்கல் மற்றும் மண்பானை நீராவி அவிப்பான்கள்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Traditional culinary equipment of the Tamil idli kitchen: a heavy monolithic black granite aattukal, a circular basin chiselled from one block with a deep central cavity, paired with a spherical or egg-shaped kulavi pestle stone calibrated by stone-cutters for shear friction that tears the dal without scorching the batter, and porous earthenware steaming cauldrons (kudam, paanai) with a water reservoir below, fitted with stacked perforated clay or bronze plates and a tight clay lid that traps the steam.",
        "summary_ta": "தமிழ் இட்லிச் சமையலறையின் பாரம்பரியக் கருவிகள்: ஒரே கருங்கல் பாறையிலிருந்து செதுக்கிய நடுவில் ஆழமான குழியுடைய கனமான வட்ட ஆட்டுக்கல், மாவைச் சூடேற்றாமல் உளுந்தைக் கிழிக்கும் உராய்வுக்காகக் கல்தச்சர் அளவிட்டுச் செதுக்கிய உருண்டை அல்லது முட்டை வடிவக் குழவி, கீழே நீர்த்தேக்கமும் அடுக்கடுக்கான துளையிட்ட மண் அல்லது வெண்கலத் தட்டுகளும் நீராவியை அடைக்கும் இறுக்கமான மண் மூடியும் கொண்ட நுண்துளை மண்பானை அவிப்பான்கள் (குடம், பானை).",
        "sources": [
            "Thurston, Ethnographic Notes in Southern India (Stone-Cutter Castes)",
            "Government Museum Chennai, Domestic Implements Collection",
            "Oral Testimony of Kal Thachar Stone-Cutters of Tamil Nadu"
        ],
        "content": "# Monolithic Granite Aattukal Wet-Grinders & Earthen Steaming Kudams\n\nTwo objects stood in every Tamil kitchen yard: the **aattukal** and the **idli kudam**.\n\n### 1. The Aattukal (*ஆட்டுக்கல்*)\n- A single block of **black granite** is chiselled by the **kal thachar** stone-cutters into a round basin with a **deep central cavity**, heavy enough not to walk across the floor as it is used.\n- The **kulavi** (குழவி) is a spherical or egg-shaped pestle whose curve is matched to the cavity. The fit is close enough to **shear** soaked dal, but loose enough that friction never **scorches** the batter.\n- The roughened stone surface is re-pecked with a chisel when it wears smooth.\n\n### 2. Earthen Steaming Kudam (*நீராவிக் குடம்*)\n- The **kudam / paanai** is a fired clay pot with a **water reservoir** in its belly. **Perforated clay or bronze plates** rest one above another on a central rod or ledge.\n- A tight **clay lid** keeps the steam in; the porous clay wall holds heat and gives a gentle, even steam.\n"
    },
    {
        "slug": "artifact-woven-unbleached-cotton-idli-cloths-and-spiced-kovil-idli-steamer-moulds",
        "file": "artifact-woven-unbleached-cotton-idli-cloths-and-spiced-kovil-idli-steamer-moulds.md",
        "category": "artifact",
        "name_en": "Woven Unbleached Cotton Idli Cloths & Spiced Kovil Idli Steamer Moulds",
        "name_ta": "தறி நெய்த பருத்தி இட்லித் துணிகள் மற்றும் வாசனை கோவில் இட்லி அச்சுப் பாத்திரங்கள்",
        "era": "Medieval to Modern Era",
        "year_start": 1000,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Reusable handloom unbleached cotton idli cloths (idli thuni), loosely woven so that steam permeates upward and condensed water drains away, giving a non-stick release without oil, alongside the tall cylindrical brass tumbler moulds and dried palmyra-leaf or mandharai (Bauhinia) leaf-lined bamboo baskets used to steam the monumental Kanchipuram kovil idli, a single large log-shaped temple idli spiced with crushed black pepper, cumin, dry ginger and ghee and cut into slices for distribution.",
        "summary_ta": "மீண்டும் பயன்படுத்தும் தறியில் நெய்த வெளுக்காத பருத்தி இட்லித் துணிகள்: நீராவி மேல்நோக்கி ஊடுருவவும் சுருங்கிய நீர் வடியவும் தளர்வாக நெய்யப்பட்டு, எண்ணெய் இன்றி ஒட்டாமல் இட்லியைப் பிரித்தெடுக்க உதவுகின்றன; உடன் நொறுக்கிய மிளகு, சீரகம், சுக்கு, நெய் கலந்த பெரிய உருளை வடிவக் காஞ்சிபுரம் கோவில் இட்லியை அவிக்கப் பயன்படும் உயரமான பித்தளை உருளை அச்சுகளும் உலர்ந்த பனையோலை, மந்தாரை இலை விரித்த மூங்கில் கூடைகளும்.",
        "sources": [
            "Sri Varadaraja Perumal Temple Madapalli Records, Kanchipuram",
            "Handloom Weavers' Cooperative Records, Tamil Nadu",
            "Oral Testimony of Kanchipuram Temple Cooks"
        ],
        "content": "# Woven Unbleached Cotton Idli Cloths & Spiced Kovil Idli Steamer Moulds\n\n### 1. The Idli Thuni (*இட்லித் துணி*)\n- A square of **handloom unbleached cotton** is wetted and laid over each plate. Its loose weave lets **steam rise through** the batter and lets **condensed droplets drain** away instead of pooling and making the idli soggy.\n- The cloth needs no oil; the cooked idli peels away cleanly when the cloth is inverted and splashed with water. It is washed, sun-dried and reused for years.\n\n### 2. Kovil Idli Moulds (*கோவில் இட்லி அச்சு*)\n- The **Kanchipuram kovil idli** is not a small disc but a **single large cylinder**. Batter spiced with **crushed black pepper, cumin, dry ginger (sukku)** and **ghee** is poured into tall **brass tumbler moulds**, or into **bamboo baskets lined with dried palmyra or mandharai (Bauhinia) leaves**.\n- The leaf lining scents the idli and keeps the long steaming from sticking. The finished log is turned out and **cut into slices** for devotees.\n"
    },
    {
        "slug": "concept-arabinogalactan-protein-foam-stabilization-and-gas-retention-rheology",
        "file": "concept-arabinogalactan-protein-foam-stabilization-and-gas-retention-rheology.md",
        "category": "concept",
        "name_en": "Arabinogalactan-Protein Foam Stabilization & Gas Retention Rheology",
        "name_ta": "அரபினோகேலக்டன்-புரத நுரை நிலைப்புத்தன்மை மற்றும் வாயுத் தக்கவைப்பு இயற்பியல்",
        "era": "Ancient to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "science",
        "summary_en": "Surface colloid chemistry of Vigna mungo batter: high molecular weight arabinogalactan polysaccharides of black gram mucilage complexing with globulin storage proteins to form viscoelastic air-water interfacial films around each bubble, raising batter viscosity, slowing drainage, Ostwald ripening and bubble coalescence, so the leavened matrix retains fermentation CO2 and keeps its low density and open crumb even as the gas expands under boiling steam, which is why rice alone or other pulses cannot replace ulundu.",
        "summary_ta": "உளுந்து மாவின் மேற்பரப்புக் கூழ்ம வேதியியல்: உளுந்துப் பிசினின் அதிக மூலக்கூற்று எடையுடைய அரபினோகேலக்டன் பல்சர்க்கரைகள் குளோபுலின் புரதங்களுடன் இணைந்து ஒவ்வொரு குமிழையும் சுற்றி நெகிழ்-பாகு காற்று-நீர் இடைமுகப் படலத்தை உருவாக்கி, மாவின் பாகுத்தன்மையை உயர்த்தி, குமிழ்கள் இணைந்து உடைவதைத் தடுத்து, நொதித்தலின் கரியமில வாயுவைத் தக்கவைத்து, கொதிக்கும் நீராவியில் வாயு விரிவடையும் போதும் மாவின் குறைந்த அடர்த்தியையும் துளை அமைப்பையும் காக்கும் இயற்பியல்.",
        "sources": [
            "Susheelamma and Rao, Isolation and Characterization of Arabinogalactan from Black Gram (Journal of Agricultural and Food Chemistry)",
            "CFTRI Mysore, Studies on the Role of Black Gram Mucilage in Idli Batter",
            "Food Hydrocolloids Literature on Protein-Polysaccharide Foams"
        ],
        "content": "# Arabinogalactan-Protein Foam Stabilization & Gas Retention Rheology\n\nWhy must an idli contain **ulundu**? The answer is surface chemistry.\n\n### 1. The Mucilage (*பிசின்*)\n- Black gram cotyledons hold a water-soluble **arabinogalactan**, a large branched polysaccharide of arabinose and galactose, together with **globulin** storage proteins.\n\n### 2. Interfacial Films (*இடைமுகப் படலம்*)\n- During grinding, the proteins unfold at the **air-water interface** of each bubble and the arabinogalactan binds to them, forming a **viscoelastic film**. The film resists stretching and thinning.\n- The thick continuous phase slows liquid **drainage** between bubbles and holds back **coalescence and Ostwald ripening**, so small bubbles stay small and many.\n\n### 3. Gas Retention Under Steam (*வாயுத் தக்கவைப்பு*)\n- Fermentation CO2 diffuses into these stabilized bubbles. In the steamer the gas **expands with heat** but the films stretch instead of bursting until starch gelatinizes and fixes the open crumb.\n- Without ulundu, rice batter cannot hold its gas and the cake is dense; this is why other pulses cannot simply replace black gram.\n"
    },
    {
        "slug": "concept-leuconostoc-mesenteroides-symbiosis-and-ambient-temperature-kinetics",
        "file": "concept-leuconostoc-mesenteroides-symbiosis-and-ambient-temperature-kinetics.md",
        "category": "concept",
        "name_en": "Leuconostoc Mesenteroides Symbiosis & Ambient Temperature Kinetics",
        "name_ta": "லியூகோநாஸ்டாக் மெசென்டிராய்டிஸ் நுண்ணுயிர் கூட்டுவாழ்வு மற்றும் சுற்றுப்புற வெப்பநிலை இயக்கவியல்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "science",
        "summary_en": "Microbial ecology of spontaneous idli batter fermentation: the heterofermentative lactic acid bacterium Leuconostoc mesenteroides, carried on the black gram, starts acidification and vigorous CO2 evolution within hours, then hands over as pH falls to acid-tolerant Lactobacillus fermentum, Enterococcus and yeasts such as Candida and Saccharomyces; this succession, sped in hot Tamil summers and slowed in cool monsoon nights, synthesizes B-vitamins (thiamine, riboflavin), improves amino acid bioavailability, and degrades anti-nutritional phytic acid to free iron and zinc.",
        "summary_ta": "தானாக நிகழும் இட்லி மாவு நொதித்தலின் நுண்ணுயிர்ச் சூழலியல்: உளுந்தில் உள்ள பல்வகை நொதித்தல் லாக்டிக் அமிலப் பாக்டீரியா லியூகோநாஸ்டாக் மெசென்டிராய்டிஸ் சில மணி நேரத்தில் அமிலமாக்கலையும் கரியமில வாயு வெளியீட்டையும் தொடங்கி, pH குறைந்ததும் லாக்டோபாசில்லஸ் ஃபெர்மென்டம், என்டரோகாக்கஸ், கேண்டிடா, சாக்கரோமைசஸ் போன்ற ஈஸ்ட்களுக்கு வழிவிடுகிறது; வெப்பக் கோடையில் விரைவாகவும் குளிர் மழை இரவுகளில் மெதுவாகவும் நிகழும் இந்த வரிசை பி-வைட்டமின்களை உருவாக்கி, அமினோ அமிலச் செரிமானத்தை மேம்படுத்தி, இரும்பு, துத்தநாகத்தைத் தடுக்கும் பைட்டிக் அமிலத்தைச் சிதைக்கிறது.",
        "sources": [
            "Mukherjee et al., Role of Leuconostoc mesenteroides in Leavening of Idli Batter (Applied Microbiology)",
            "Soni and Sandhu, Indian Fermented Foods: Microbiological and Biochemical Aspects",
            "Reddy and Salunkhe, Changes in Phytate During Idli Fermentation"
        ],
        "content": "# Leuconostoc Mesenteroides Symbiosis & Ambient Temperature Kinetics\n\nIdli batter is a small ecosystem that changes hour by hour.\n\n### 1. The Pioneer (*முன்னோடி நுண்ணுயிர்*)\n- **Leuconostoc mesenteroides** arrives on the black gram itself. It is **heterofermentative**: each sugar becomes lactic acid, ethanol and **CO2**, so it both sours and **leavens** the batter in the first hours.\n\n### 2. Succession (*நுண்ணுயிர் வரிசை*)\n- As pH falls, acid-tolerant **Lactobacillus fermentum**, **Enterococcus** and yeasts such as **Candida** and **Saccharomyces** take over, adding more gas and the rounded aroma of mature batter.\n\n### 3. Temperature Kinetics (*வெப்பநிலை இயக்கவியல்*)\n- Growth rate rises steeply with warmth. In a **hot Tamil summer** the batter can over-sour in eight hours; on a **cool monsoon night** it may need sixteen or more, and cooks set it near the hearth or add a little extra salt control.\n\n### 4. Nutritional Gains (*ஊட்டச்சத்து*)\n- Fermentation raises **thiamine and riboflavin**, frees **amino acids** such as methionine, and breaks down **phytic acid**, releasing iron and zinc and making the idli kind to children and the sick.\n"
    },
    {
        "slug": "concept-kanchipuram-temple-prasadam-culinary-canons-and-spiced-steamed-idli",
        "file": "concept-kanchipuram-temple-prasadam-culinary-canons-and-spiced-steamed-idli.md",
        "category": "concept",
        "name_en": "Kanchipuram Temple Prasadam Culinary Canons & Spiced Steamed Idli",
        "name_ta": "காஞ்சிபுரம் கோவில் பிரசாத சமையல் மரபுகள் மற்றும் வாசனை இட்லி நெறிமுறைகள்",
        "era": "Medieval to Modern Era",
        "year_start": 1000,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Classical temple cuisine rituals at the Sri Varadaraja Perumal Temple in Kanchipuram: slow-steaming giant cylindrical spiced idlis for hours, seasoned with stone-crushed black peppercorns (milagu), jeera cumin, dried ginger (sukku), curry leaves, hing asafoetida and pure cow ghee, prepared in ritual purity without onion or garlic and offered as sacred naivedyam to Lord Varadaraja according to Vaikhanasa Agama canons before being distributed as prasadam to devotees.",
        "summary_ta": "காஞ்சிபுரம் ஸ்ரீ வரதராஜப் பெருமாள் கோவிலின் செவ்வியல் கோவில் சமையல் சடங்குகள்: கல்லில் நொறுக்கிய மிளகு, சீரகம், சுக்கு, கறிவேப்பிலை, பெருங்காயம், தூய பசு நெய் சேர்த்த பெரிய உருளை வடிவ வாசனை இட்லிகளைப் பல மணி நேரம் மெதுவாக அவித்து, வெங்காயம், பூண்டு இன்றித் தூய்மையுடன் தயாரித்து, வைகானச ஆகம நெறிப்படி வரதராஜருக்கு நைவேத்தியமாகப் படைத்துப் பின்னர் பக்தர்களுக்குப் பிரசாதமாக வழங்கும் மரபு.",
        "sources": [
            "Sri Varadaraja Perumal Temple Madapalli Records, Kanchipuram",
            "Vaikhanasa Agama Texts on Naivedya (Marichi Samhita)",
            "Oral Testimony of Kanchipuram Temple Archakas and Cooks"
        ],
        "content": "# Kanchipuram Temple Prasadam Culinary Canons & Spiced Steamed Idli\n\nThe **Kanchipuram idli** (காஞ்சிபுரம் இட்லி) is a temple food before it is a breakfast.\n\n### 1. The Offering (*நைவேத்தியம்*)\n- At the **Sri Varadaraja Perumal Temple**, the idli is prepared as **naivedyam** for the deity under the **Vaikhanasa Agama**, which governs what may be cooked, by whom, and in what state of purity.\n- No onion or garlic enters the madapalli; the cooks bathe and wear fresh cloth before work.\n\n### 2. The Spicing (*வாசனைப் பொருட்கள்*)\n- The batter is seasoned with **stone-crushed black peppercorns (milagu)**, **jeera**, **dried ginger (sukku)**, **curry leaves**, **hing** and generous **pure cow ghee**. Some traditions add cashew.\n\n### 3. Slow Steaming (*மெதுவான அவிப்பு*)\n- Poured into tall moulds or leaf-lined baskets, the giant idli is **steamed for hours** over wood fire until set through. It is offered, then cut and distributed as **prasadam**.\n"
    },
    {
        "slug": "institution-kanchipuram-temple-madapalli-cooks-guilds-and-traditional-caterers",
        "file": "institution-kanchipuram-temple-madapalli-cooks-guilds-and-traditional-caterers.md",
        "category": "institution",
        "name_en": "Kanchipuram Temple Madapalli Cooks Guilds & Traditional Caterers",
        "name_ta": "காஞ்சிபுரம் கோவில் மடப்பள்ளி சமையல் கலைஞர் கூட்டமைப்புகள் மற்றும் பாரம்பரிய உணவுப் பட்டறைகள்",
        "era": "Medieval to Modern Era",
        "year_start": 1100,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Hereditary temple kitchen guilds of Kanchipuram: the Madapalli Mirasidars who hold rights and duties to cook the deity's food, masters of wood-fired steam vaporization in the temple madapalli, grain selection cooperatives that choose Samba paddy and black gram from the Palar basin villages, temple endowments that fund the daily naivedyam, and the traditional caterers and family lineages who carry authentic Kanchipuram idli craftsmanship into weddings and town eateries.",
        "summary_ta": "காஞ்சிபுரத்தின் பரம்பரைக் கோவில் சமையல் கூட்டமைப்புகள்: இறைவனுக்கு உணவு சமைக்கும் உரிமையும் கடமையும் உடைய மடப்பள்ளி மிராசுதாரர்கள், கோவில் மடப்பள்ளியில் விறகு அடுப்பு நீராவி அவிப்பில் வல்லுநர்கள், பாலாற்றுப் படுகைக் கிராமங்களிலிருந்து சம்பா நெல்லையும் உளுந்தையும் தேர்ந்தெடுக்கும் தானியக் கூட்டுறவுகள், நாள் நைவேத்தியத்துக்கு நிதியளிக்கும் கோவில் அறக்கட்டளைகள், மற்றும் காஞ்சிபுரம் இட்லிக் கலையைத் திருமணங்களுக்கும் நகர உணவகங்களுக்கும் கொண்டு செல்லும் பாரம்பரியச் சமையல் குடும்பங்கள்.",
        "sources": [
            "South Indian Inscriptions, Varadaraja Perumal Temple Endowment Records (ASI)",
            "Hindu Religious and Charitable Endowments Department Records, Kanchipuram",
            "Oral Testimony of Kanchipuram Madapalli Families"
        ],
        "content": "# Kanchipuram Temple Madapalli Cooks Guilds & Traditional Caterers\n\nThe temple kitchen, the **madapalli** (மடப்பள்ளி), is run by families, not hired hands.\n\n### 1. Madapalli Mirasidars (*மடப்பள்ளி மிராசு*)\n- Cooking rights are **hereditary**: the **mirasidar** families hold the right and duty to prepare each day's offerings and pass the recipes, the measures and the fire-craft from father to son.\n- They are masters of **wood-fired steaming**, judging heat by the sound of the boiling pot.\n\n### 2. Grain Selection (*தானியத் தேர்வு*)\n- **Samba paddy** and **black gram** are selected from villages of the **Palar basin**; grain cooperatives and temple stores keep stocks for the year.\n\n### 3. Endowments (*அறக்கட்டளைகள்*)\n- Inscriptions record donors who gave land, rice, ghee and pepper so that a fixed number of offerings could be made daily.\n\n### 4. Traditional Caterers (*சமையல் குடும்பங்கள்*)\n- Descendants of madapalli lineages run **wedding catering** and town eateries, carrying the authentic Kanchipuram idli beyond the temple walls.\n"
    },
    {
        "slug": "place-kanchipuram-ancient-tondainadu-idli-steaming-haven",
        "file": "place-kanchipuram-ancient-tondainadu-idli-steaming-haven.md",
        "category": "place",
        "name_en": "Kanchipuram: Ancient Tondai-Nadu Idli Steaming & Temple Cuisine Haven",
        "name_ta": "காஞ்சிபுரம் - பண்டைய தொண்டைநாட்டு இட்லி அவிப்பு மற்றும் கோவில் உணவுத் தளம்",
        "era": "Medieval to Modern Era",
        "year_start": 1000,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Kanchipuram (lat 12.8342, lng 79.7036), the historic imperial silk and temple capital of Tondai-Nadu on the Vegavathi and Palar rivers in northern Tamil Nadu, celebrated as a city of a thousand temples with monumental granite gopurams, home to the Varadaraja Perumal temple madapalli, exquisite wet-milling and steaming culinary arts, and the iconic spiced Kanchipuram temple idli that has made the city's name synonymous with this food across South India.",
        "summary_ta": "காஞ்சிபுரம் (அட்சரேகை 12.8342, தீர்க்கரேகை 79.7036), வடதமிழகத்தில் வேகவதி, பாலாறு ஆறுகளின் கரையிலுள்ள தொண்டைநாட்டின் வரலாற்றுப் பட்டு மற்றும் கோவில் தலைநகரம்; பெரும் கருங்கல் கோபுரங்களுடன் ஆயிரம் கோவில்களின் நகரம் எனப் புகழ் பெற்று, வரதராஜப் பெருமாள் கோவில் மடப்பள்ளி, நுட்பமான ஈர அரைப்பு மற்றும் அவிப்புச் சமையல் கலைகள், தென்னிந்தியா முழுவதும் நகரின் பெயரையே உணவின் பெயராக்கிய வாசனைக் காஞ்சிபுரம் கோவில் இட்லி ஆகியவற்றின் தாயகம்.",
        "sources": [
            "Chingleput District Gazetteer (Crole, 1879)",
            "Kanchipuram District Statistical Handbook",
            "Sri Varadaraja Perumal Temple Madapalli Records, Kanchipuram"
        ],
        "content": "# Kanchipuram: Ancient Tondai-Nadu Idli Steaming & Temple Cuisine Haven\n\n**Kanchipuram** (காஞ்சிபுரம், `lat 12.8342, lng 79.7036`) lies on the **Vegavathi** near the **Palar** in the old country of **Tondai-Nadu**.\n\n### 1. City of Temples\n- Capital of the Pallavas and a great centre under the Cholas and Vijayanagara, it is called the **city of a thousand temples**, with towering granite gopurams at Ekambareswarar, Kailasanathar and **Varadaraja Perumal**.\n\n### 2. Temple Cuisine\n- The **Varadaraja Perumal madapalli** is the home of the spiced **Kanchipuram idli**. The paddy and black gram of the surrounding marutham villages feed its kitchens.\n\n### 3. A City's Name on a Plate\n- Across South India, restaurants serve **\"Kanchipuram idli\"**: pepper-, cumin- and ghee-laced, steamed in moulds, a culinary signature as famous as the city's silk.\n"
    },
    {
        "slug": "text-medieval-tamil-and-kannada-culinary-treatises-mansasollasa-on-iddalika",
        "file": "text-medieval-tamil-and-kannada-culinary-treatises-mansasollasa-on-iddalika.md",
        "category": "text",
        "name_en": "Medieval Tamil & Kannada Culinary Treatises: Manasollasa on Iddalika",
        "name_ta": "இடைக்காலத் தமிழ் மற்றும் கன்னட உணவு நூல்கள் - மானசோல்லாசாவில் இட்டலிகா பதிவுகள்",
        "era": "Medieval Era",
        "year_start": 900,
        "year_end": 1200,
        "thinai": "texts",
        "summary_en": "Literary history of fermented steamed dumplings in southern India: the Kannada Vaddaradhane of Shivakotiacharya (920 CE) mentioning iddalige, and the encyclopedic Sanskrit treatise Manasollasa composed around 1130 CE by the Western Chalukya King Someshvara III describing iddarika made from fine black gram flour soaked in curd water, spiced with pepper, cumin and asafoetida and steamed, matched by mentions in the Tamil Periyapuranam and Chola epigraphical lists of naivedyam foods endowed to temples.",
        "summary_ta": "தென்னிந்தியாவில் நொதித்த அவித்த உணவுகளின் இலக்கிய வரலாறு: சிவகோட்டியாச்சாரியாரின் கன்னட வட்டாராதனை (கி.பி. 920) இட்டலிகே பற்றிக் குறிப்பிடுகிறது; மேலைச் சாளுக்கிய மன்னன் மூன்றாம் சோமேஸ்வரன் கி.பி. 1130-இல் இயற்றிய மானசோல்லாசா என்ற சமஸ்கிருதக் கலைக்களஞ்சியம் தயிர் நீரில் ஊறவைத்த மெல்லிய உளுந்து மாவில் மிளகு, சீரகம், பெருங்காயம் சேர்த்து அவிக்கும் இட்டரிகாவை விவரிக்கிறது; தமிழ்ப் பெரியபுராணமும் கோவில்களுக்கு அளிக்கப்பட்ட நைவேத்திய உணவுகள் பற்றிய சோழர் கல்வெட்டுப் பட்டியல்களும் இதற்கு இணையான சான்றுகள்.",
        "sources": [
            "Manasollasa (Abhilashitartha Chintamani) of Someshvara III",
            "Vaddaradhane of Shivakotiacharya",
            "K.T. Achaya, Indian Food: A Historical Companion"
        ],
        "content": "# Medieval Tamil & Kannada Culinary Treatises: Manasollasa on Iddalika\n\nThe idli has a written history running back a thousand years.\n\n### 1. Vaddaradhane (*வட்டாராதனை*)\n- The Kannada prose work **Vaddaradhane** of **Shivakotiacharya** (c. 920 CE) lists **iddalige** among the foods served to a guest.\n\n### 2. Manasollasa (*மானசோல்லாசா*)\n- Around **1130 CE**, the Western Chalukya king **Someshvara III** compiled the **Manasollasa**, an encyclopedia of royal life. Its food chapter describes **iddarika**: fine **black gram flour** soaked in **curd water**, spiced with **pepper, cumin and asafoetida**, shaped and steamed.\n- The historian **K.T. Achaya** notes these early recipes mention no rice and no long fermentation; the rice-and-dal overnight batter appears later.\n\n### 3. Tamil Sources (*தமிழ்ச் சான்றுகள்*)\n- The **Periyapuranam** and **Chola inscriptions** listing foods endowed to temples as **naivedyam** speak of steamed cakes, the ancestors of the temple idli.\n"
    }
]

EDGES = [
    [
        "technology-wet-stone-mortar-grinding-and-ulundu-mucilage-emulsification",
        "uses_tool",
        "artifact-monolithic-granite-aattukal-wet-grinders-and-earthen-steaming-kudams",
        "material_culture",
        "Classical to Modern Era",
        "Ulundu is ground and aerated in the granite aattukal with the kulavi pestle",
        "Ethnographic Record"
    ],
    [
        "technology-wet-stone-mortar-grinding-and-ulundu-mucilage-emulsification",
        "applies_concept",
        "concept-arabinogalactan-protein-foam-stabilization-and-gas-retention-rheology",
        "material_culture",
        "Ancient to Modern Era",
        "Chilled-water grinding draws out the arabinogalactan mucilage that stabilizes the batter foam",
        "Food Science Analysis"
    ],
    [
        "technology-wet-stone-mortar-grinding-and-ulundu-mucilage-emulsification",
        "supplies",
        "technology-lactic-heterofermentative-batter-leavening-and-cloth-steam-vaporization",
        "material_culture",
        "Classical to Modern Era",
        "The aerated ulundu foam folded with rice is the batter that is fermented and steamed",
        "Culinary Practice"
    ],
    [
        "technology-lactic-heterofermentative-batter-leavening-and-cloth-steam-vaporization",
        "applies_concept",
        "concept-leuconostoc-mesenteroides-symbiosis-and-ambient-temperature-kinetics",
        "material_culture",
        "Classical to Modern Era",
        "Overnight leavening is driven by Leuconostoc mesenteroides and yeast succession",
        "Microbiological Study"
    ],
    [
        "technology-lactic-heterofermentative-batter-leavening-and-cloth-steam-vaporization",
        "uses_tool",
        "artifact-woven-unbleached-cotton-idli-cloths-and-spiced-kovil-idli-steamer-moulds",
        "material_culture",
        "Medieval to Modern Era",
        "Risen batter is steamed on wet unbleached cotton idli cloths",
        "Ethnographic Record"
    ],
    [
        "concept-kanchipuram-temple-prasadam-culinary-canons-and-spiced-steamed-idli",
        "uses_tool",
        "artifact-woven-unbleached-cotton-idli-cloths-and-spiced-kovil-idli-steamer-moulds",
        "material_culture",
        "Medieval to Modern Era",
        "Spiced kovil idli is slow-steamed in brass moulds and leaf-lined baskets",
        "Temple Records"
    ],
    [
        "institution-kanchipuram-temple-madapalli-cooks-guilds-and-traditional-caterers",
        "produces",
        "concept-kanchipuram-temple-prasadam-culinary-canons-and-spiced-steamed-idli",
        "material_culture",
        "Medieval to Modern Era",
        "Hereditary madapalli cooks prepare the spiced idli naivedyam under Agama canons",
        "Temple Records"
    ],
    [
        "institution-kanchipuram-temple-madapalli-cooks-guilds-and-traditional-caterers",
        "located_in",
        "place-kanchipuram-ancient-tondainadu-idli-steaming-haven",
        "material_culture",
        "Medieval to Modern Era",
        "The madapalli guilds serve the Varadaraja Perumal temple in Kanchipuram",
        "Epigraphical Survey"
    ],
    [
        "concept-kanchipuram-temple-prasadam-culinary-canons-and-spiced-steamed-idli",
        "located_in",
        "place-kanchipuram-ancient-tondainadu-idli-steaming-haven",
        "material_culture",
        "Medieval to Modern Era",
        "The spiced temple idli tradition is rooted in Kanchipuram's Varadaraja Perumal temple",
        "Field Survey"
    ],
    [
        "text-medieval-tamil-and-kannada-culinary-treatises-mansasollasa-on-iddalika",
        "documents",
        "technology-lactic-heterofermentative-batter-leavening-and-cloth-steam-vaporization",
        "material_culture",
        "Medieval Era",
        "Manasollasa and Vaddaradhane record early steamed black gram iddarika and iddalige",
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
