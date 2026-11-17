#!/usr/bin/env python3
"""
Harvester: Batch 68 Corpus 1 - Authoor Betel Vine Agronomy & Areca Nut Mastication Culture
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
        "slug": "technology-authoor-betel-vine-trench-cultivation-and-agathi-trellising",
        "file": "technology-authoor-betel-vine-trench-cultivation-and-agathi-trellising.md",
        "category": "technology",
        "name_en": "Authoor Betel Vine Trench Cultivation & Agathi Trellising Technology",
        "name_ta": "ஆத்தூர் வெற்றிலைக் கொடிக்கால் பாத்தி சாகுபடி மற்றும் அகத்தி மரப் பந்தல் தொழில்நுட்பம்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Kodi kaal trench cultivation of betel vine (Piper betle) at Authoor in the Tamirabarani river basin: digging long raised beds separated by parallel water trenches, first planting rows of fast-growing live trellis trees of Agathi (Sesbania grandiflora) as living standards, then setting betel vine cuttings at their feet and hand-training the trailing vines with banana-fibre ties to climb the living Agathi bark, lowering and re-coiling the aged vines, regulating micro-irrigation by hand-splashing silty canal water from the trenches with pots, and plucking the pristine heart-shaped betel leaves leaf by leaf in periodic harvest rounds every few weeks.",
        "summary_ta": "தாமிரபரணி ஆற்றுப் படுகையிலுள்ள ஆத்தூரில் வெற்றிலைக் கொடிக்கால் சாகுபடி: நீண்ட மேட்டுப் பாத்திகளுக்கு இடையே இணையான நீர் வாய்க்கால்களை வெட்டி, முதலில் விரைவாக வளரும் அகத்தி மரங்களை உயிருள்ள பந்தல் கம்பங்களாக நட்டு, அவற்றின் அடியில் வெற்றிலைக் கொடித் துண்டுகளை நட்டு, வாழை நாரால் கட்டி அகத்திப் பட்டையில் கொடியை ஏற்றிப் பழக்கி, முதிர்ந்த கொடிகளை இறக்கிச் சுருட்டி, வாய்க்கால் வண்டல் நீரைக் குடங்களால் தெளித்து நுண்பாசனம் செய்து, இதய வடிவ வெற்றிலைகளைச் சில வாரங்களுக்கு ஒருமுறை கிள்ளி அறுவடை செய்யும் தொழில்நுட்பம்.",
        "sources": [
            "Authoor Vetrilai GI Application Dossier (Geographical Indications Registry, Chennai)",
            "Tamil Nadu Agricultural University, Betelvine Cultivation Practices",
            "Oral Testimony of Authoor Kodikkal Farmers"
        ],
        "content": "# Authoor Betel Vine Trench Cultivation & Agathi Trellising Technology\n\nAt **Authoor** (ஆத்தூர்) on the Tamirabarani, betel is not grown in fields but in a **kodi kaal** (கொடிக்கால்), a walled garden of raised beds and water trenches.\n\n### 1. Beds and Trenches (*பாத்தி, வாய்க்கால்*)\n- The garden is cut into long **raised beds** separated by parallel **water trenches** fed from the river channels. The trenches drain the bed in floods and hold water in the dry months.\n\n### 2. Living Agathi Trellis (*அகத்தி மரப் பந்தல்*)\n- Months before the vine, the farmer plants close rows of **Agathi** (*Sesbania grandiflora*), a fast-growing nitrogen-fixing tree. Its rough living bark is the standard the vine climbs, and its canopy gives the vine the dappled shade it needs.\n- **Piper betle** cuttings are set at the foot of each Agathi and the trailing vines are **hand-trained** upward with **banana-fibre ties**; old vines are lowered, coiled and earthed up so they root afresh.\n\n### 3. Micro-Irrigation and Plucking (*நீர் தெளித்தல், கிள்ளுதல்*)\n- Workers splash **silty canal water** from the trenches onto the beds with pots, a regulated micro-irrigation that keeps the soil moist but never waterlogged.\n- Every few weeks the grower climbs a ladder and **plucks pristine heart-shaped leaves** one by one with the thumbnail, leaving the growing tip.\n"
    },
    {
        "slug": "technology-traditional-chunam-vetrilai-paaku-mastication-and-salivary-chemistry",
        "file": "technology-traditional-chunam-vetrilai-paaku-mastication-and-salivary-chemistry.md",
        "category": "technology",
        "name_en": "Traditional Chunam Vetrilai-Paaku Mastication & Salivary Chemistry Technology",
        "name_ta": "பாரம்பரியச் சுண்ணாம்பு-வெற்றிலை-பாக்கு தம்பூல மெல்லுதல் மற்றும் உமிழ்நீர் வேதியியல் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Preparing and chewing the classical thamboolam triad: smearing a thin film of purified slaked lime (chunam, calcium hydroxide) burnt from marine chank and mollusc shells on the back of a betel leaf, wrapping finely shaved areca nut (kamugu, paaku) and fragrant spices such as clove, cardamom and nutmeg into a folded quid, and chewing it so that the alkaline lime raises salivary pH, hydrolysing and freeing bioactive alkaloids and phenolic aromas from leaf and nut and turning the saliva brick-red.",
        "summary_ta": "செவ்வியல் தம்பூல மூவகைச் சேர்க்கையைத் தயாரித்து மெல்லுதல்: கடற் சங்கு, சிப்பி ஓடுகளை நீற்றிச் சுத்தம் செய்த சுண்ணாம்பை (கால்சியம் ஹைட்ராக்சைடு) வெற்றிலையின் பின்புறம் மெல்லியதாகத் தடவி, மெல்லியதாகச் சீவிய பாக்கு, கிராம்பு, ஏலம், சாதிக்காய் போன்ற வாசனைப் பொருட்களை மடித்துச் சுருட்டி மென்று, சுண்ணாம்பின் காரத்தன்மை உமிழ்நீரின் pH-ஐ உயர்த்தி இலையிலும் பாக்கிலும் உள்ள உயிர்வேதி ஆல்கலாய்டுகளையும் பீனாலிக் மணங்களையும் விடுவித்து உமிழ்நீரைச் செந்நிறமாக்கும் தொழில்நுட்பம்.",
        "sources": [
            "Pathartha Guna Chintamani (Siddha Materia Medica)",
            "Indian Journal of Traditional Knowledge, Studies on Betel Quid Chemistry",
            "Oral Testimony of Tamil Thamboolam Preparers"
        ],
        "content": "# Traditional Chunam Vetrilai-Paaku Mastication & Salivary Chemistry Technology\n\n**Thamboolam** (தம்பூலம்) is a three-part chew: **vetrilai** (betel leaf), **paaku** (areca nut) and **sunnambu / chunam** (slaked lime).\n\n### 1. Shell Lime (*சுண்ணாம்பு*)\n- Marine **chank and mollusc shells** are burnt in small kilns, slaked with water and sieved into a smooth white paste of **calcium hydroxide**, kept moist in a lime pot. Only a thin film is smeared on the back of the leaf.\n\n### 2. Folding the Quid (*மடித்தல்*)\n- **Finely shaved areca nut** (*kamugu*, *paaku*) is laid on the limed leaf with **clove, cardamom and nutmeg**, sometimes edible camphor, and the leaf is folded into a triangle or roll.\n\n### 3. Salivary Alkaline Chemistry (*உமிழ்நீர் வேதியியல்*)\n- In the mouth the lime makes the saliva **alkaline**. This frees **arecaidine and arecoline alkaloids** from the nut and **phenolic aromas** from the leaf, and polymerised phenols turn the saliva **brick-red**. The chewer feels warmth, alertness and a fresh mouth.\n"
    },
    {
        "slug": "artifact-brass-chellam-betel-boxes-nut-crackers-and-spittoons",
        "file": "artifact-brass-chellam-betel-boxes-nut-crackers-and-spittoons.md",
        "category": "artifact",
        "name_en": "Brass Chellam Betel Boxes, Nut-Crackers & Spittoons",
        "name_ta": "வெண்கலச் செல்லப் பெட்டிகள், பாக்கு வெட்டிகள் மற்றும் படிகங்கள்",
        "era": "Medieval to Modern Era",
        "year_start": 1000,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Household and royal brass betel paraphernalia of Tamil Nadu: the partitioned chellam box with compartments and lids for holding betel leaves, nut slices and spices, the small lidded lime pot (chunambu chimizh) with its spatula, ornate dragon-crested and yali-headed iron and brass areca nut-crackers (paakku vetti) with hinged scissor blades, and heavy ornate brass spittoons (padigam) placed beside the seat for receiving the red betel spittle.",
        "summary_ta": "தமிழகத்தின் வீட்டு மற்றும் அரச வெற்றிலைப் பித்தளைக் கருவிகள்: வெற்றிலை, பாக்குச் சீவல், வாசனைப் பொருட்களுக்கான அறைகளும் மூடிகளும் கொண்ட செல்லப் பெட்டி, கரண்டியுடன் கூடிய சிறிய சுண்ணாம்புச் சிமிழ், யாளி, டிராகன் தலை வேலைப்பாடுள்ள இரும்பு-பித்தளைப் பாக்கு வெட்டிகள், செந்நிற எச்சிலை ஏற்கும் அலங்காரப் பித்தளைப் படிகம் (எச்சில் கலம்).",
        "sources": [
            "Government Museum Chennai, Metalware Collections Catalogue",
            "Thanjavur Art Gallery, Nayak Period Brassware",
            "Oral Testimony of Kumbakonam Brass Smiths"
        ],
        "content": "# Brass Chellam Betel Boxes, Nut-Crackers & Spittoons\n\nA Tamil house of standing kept its betel in a set of **brass vessels** made for the purpose.\n\n### 1. Chellam Box (*செல்லப் பெட்டி*)\n- The **chellam** is a lidded brass box divided into **partitioned compartments**: one for betel leaves, others for nut slices, cloves, cardamom and camphor. Royal and dowry chellams are chased with floral and peacock designs.\n\n### 2. Lime Pot (*சுண்ணாம்புச் சிமிழ்*)\n- A small round **chunambu chimizh** with a tight lid keeps the shell lime moist; a tiny brass spatula spreads it on the leaf.\n\n### 3. Nut-Crackers (*பாக்கு வெட்டி*)\n- The **paakku vetti** is a hinged cutter like heavy scissors with a steel blade, its handles cast in brass as **dragon, yali, horse or dancing figures**, used to shave the hard nut into thin slices.\n\n### 4. Spittoon (*படிகம்*)\n- A heavy, wide-mouthed **brass padigam** stands beside the seat or bed to receive the red spittle, a mark of a cultivated household.\n"
    },
    {
        "slug": "artifact-bundled-authoor-vetrilai-leaves-and-scented-kamugu-areca-slices",
        "file": "artifact-bundled-authoor-vetrilai-leaves-and-scented-kamugu-areca-slices.md",
        "category": "artifact",
        "name_en": "Bundled Authoor Vetrilai Leaves & Scented Kamugu Areca Slices",
        "name_ta": "ஆத்தூர் வெற்றிலைக் கட்டுகள் மற்றும் வாசனை பாக்குச் சீவல்கள்",
        "era": "Medieval to Modern Era",
        "year_start": 1200,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The traded products of Authoor betel: freshly plucked leaves graded by maturity and size into kodi vetrilai and naadan vetrilai, counted and stacked into banana-fibre wrapped bundles (kavuli, adukku) moistened to preserve leaf turgor during transport, alongside cured areca nut that is boiled, sun-dried and shaved into thin slices (seeval) spiced with edible camphor (pachai karpooram) and rose water for scented chewing.",
        "summary_ta": "ஆத்தூர் வெற்றிலையின் வணிகப் பொருட்கள்: புதிதாகக் கிள்ளிய இலைகளை முதிர்வு, அளவு கொண்டு கொடி வெற்றிலை, நாடன் வெற்றிலை எனத் தரம் பிரித்து, எண்ணி அடுக்கி, ஈரமாக்கிய வாழை நாரில் கட்டி இலையின் விறைப்புத் தன்மை கெடாமல் கவுளி, அடுக்கு எனக் கட்டுகளாக்குதல்; வேகவைத்து வெயிலில் உலர்த்திச் சீவிய பாக்குச் சீவலைப் பச்சைக் கற்பூரம், பன்னீர் சேர்த்து வாசனையூட்டுதல்.",
        "sources": [
            "Authoor Vetrilai GI Application Dossier (Geographical Indications Registry, Chennai)",
            "Tinnevelly District Gazetteer (Pate, 1917)",
            "Oral Testimony of Authoor Vetrilai Commission Agents"
        ],
        "content": "# Bundled Authoor Vetrilai Leaves & Scented Kamugu Areca Slices\n\nWhat leaves Authoor for the markets of the south is the **leaf bundle**, and what meets it in the betel shop is the **scented nut slice**.\n\n### 1. Grading the Leaf (*தரம் பிரித்தல்*)\n- Plucked leaves are sorted by **maturity, size and colour**: tender **kodi vetrilai** from the young vine tops and the thicker, pungent **naadan vetrilai**. Torn or spotted leaves are culled.\n\n### 2. Kavuli Bundles (*கவுளி, அடுக்கு*)\n- Leaves are counted in hundreds, stacked face to face into an **adukku** and tied in moistened **banana-fibre** and leaf wrapping into a **kavuli** bundle. The damp wrap keeps the leaves turgid and green on the road to Madurai, Kerala and beyond.\n\n### 3. Scented Areca Slices (*வாசனைப் பாக்குச் சீவல்*)\n- **Kamugu** nuts are husked, **boiled**, **sun-dried** and shaved into thin **seeval** slices, then tossed with **edible camphor** (*pachai karpooram*) and **rose water** (*panneer*) to make the fragrant betel-shop nut.\n"
    },
    {
        "slug": "concept-eugenol-hydroxychavicol-phenolic-antimicrobial-biochemistry",
        "file": "concept-eugenol-hydroxychavicol-phenolic-antimicrobial-biochemistry.md",
        "category": "concept",
        "name_en": "Eugenol, Hydroxychavicol & Phenolic Antimicrobial Biochemistry",
        "name_ta": "யூஜினால், ஹைட்ராக்சிசாவிகால் மற்றும் பீனாலிக் நுண்ணுயிர் எதிர்ப்பு உயிரிவேதியியல்",
        "era": "Ancient to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "science",
        "summary_en": "Phytochemistry of the volatile essential oil of Authoor betel leaves (Piper betle): high concentrations of the phenylpropanoid phenols eugenol, hydroxychavicol and chavibetol, which disrupt bacterial cell membranes and give potent antibacterial and antifungal activity against oral pathogens such as Streptococcus mutans and Candida, stimulate salivary amylase and digestive enzyme secretion after meals, scavenge free radicals as antioxidants, and act as a natural breath freshener.",
        "summary_ta": "ஆத்தூர் வெற்றிலையின் ஆவியாகும் எண்ணெயின் தாவர வேதியியல்: யூஜினால், ஹைட்ராக்சிசாவிகால், சாவிபெட்டால் போன்ற பீனைல்புரொப்பனாய்டு பீனால்கள் அதிக அளவில் உள்ளன; இவை பாக்டீரியாச் சவ்வுகளைச் சிதைத்து வாய் நோய்க்கிருமிகளுக்கு எதிராக வலுவான நுண்ணுயிர் எதிர்ப்புச் செயலாற்றுகின்றன, உணவுக்குப் பின் செரிமான நொதிகளைத் தூண்டுகின்றன, ஆக்சிஜனேற்ற எதிர்ப்பியாகவும் வாய் நறுமணமூட்டியாகவும் செயல்படுகின்றன.",
        "sources": [
            "CSIR-CIMAP, Essential Oil Profiles of Piper betle Landraces",
            "Journal of Ethnopharmacology, Hydroxychavicol Antimicrobial Studies",
            "Pathartha Guna Chintamani (Siddha Materia Medica)"
        ],
        "content": "# Eugenol, Hydroxychavicol & Phenolic Antimicrobial Biochemistry\n\nThe sharp, clove-like bite of an Authoor leaf is chemistry: its **essential oil** is rich in **phenolic phenylpropanoids**.\n\n### 1. The Phenols (*பீனால்கள்*)\n- **Eugenol** (also the main oil of clove), **hydroxychavicol** and **chavibetol** dominate the leaf oil, with chavibetol acetate, allylpyrocatechol and terpenes. Pungent landraces such as Authoor carry them in high concentration.\n\n### 2. Antimicrobial Action (*நுண்ணுயிர் எதிர்ப்பு*)\n- These phenols **disrupt bacterial membranes** and inhibit biofilm, acting against oral pathogens like ***Streptococcus mutans***, gum-disease bacteria and ***Candida*** yeast; hence betel's old use against bad breath and sore gums.\n\n### 3. Digestion and Breath (*செரிமானம், வாய் நறுமணம்*)\n- Chewing a leaf after meals stimulates **saliva and digestive enzymes**; the phenols are also **antioxidants**, and the volatile oil leaves the breath fresh.\n"
    },
    {
        "slug": "concept-tamirabarani-alluvium-terroir-and-microclimatic-leaf-pungency",
        "file": "concept-tamirabarani-alluvium-terroir-and-microclimatic-leaf-pungency.md",
        "category": "concept",
        "name_en": "Tamirabarani Alluvium Terroir & Microclimatic Leaf Pungency",
        "name_ta": "தாமிரபரணி வண்டல் மண் புவியியல் மற்றும் ஆத்தூர் வெற்றிலையின் காரத்தன்மை",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Agronomic and geological terroir that makes Authoor betel unique: the perennial sweet-water Tamirabarani river, fed by both monsoons, lays rich alluvial loam with high soil organic matter on its southern bank; the humid, shaded riparian microclimate and mineral-laden irrigation water give the leaves their distinct aromatic spiciness and pungency, a thick fleshy petiole and leaf blade, and an exceptionally long shelf life of up to 10 days after plucking, longer than betel from other regions.",
        "summary_ta": "ஆத்தூர் வெற்றிலையைத் தனித்துவமாக்கும் வேளாண்-புவியியல் சூழல்: இரு பருவமழைகளாலும் நீர் பெறும் வற்றாத தாமிரபரணி ஆறு தென்கரையில் அதிக கரிமச்சத்துள்ள வளமான வண்டல் மண்ணைப் படியவைக்கிறது; ஈரப்பதமான நிழலான ஆற்றங்கரை நுண்காலநிலையும் கனிமச் செறிவுள்ள பாசன நீரும் இலைக்குத் தனிக் காரமும் மணமும், தடித்த காம்பும், பறித்த பின் 10 நாட்கள் வரை கெடாத நீண்ட ஆயுளும் தருகின்றன.",
        "sources": [
            "Authoor Vetrilai GI Application Dossier (Geographical Indications Registry, Chennai)",
            "Soil Survey of Thoothukudi District, Tamil Nadu Agriculture Department",
            "Tamil Nadu Agricultural University, Betelvine Research Station Reports"
        ],
        "content": "# Tamirabarani Alluvium Terroir & Microclimatic Leaf Pungency\n\nGrowers say the same vine planted elsewhere does not taste of **Authoor**. The difference is **terroir**.\n\n### 1. The Perennial River (*வற்றாத தாமிரபரணி*)\n- The **Tamirabarani** is the only perennial river of the far south, fed by both the south-west and north-east monsoons. Its sweet, **mineral-laden water** flows through Authoor's channels year-round.\n\n### 2. Alluvial Loam (*வண்டல் மண்*)\n- Floods have laid deep **alluvial loam** on the southern bank, high in **soil organic matter** and well drained, ideal for a shallow-rooted vine.\n\n### 3. Riparian Microclimate (*நுண்காலநிலை*)\n- River, trenches and Agathi canopy keep the gardens **humid and shaded**.\n\n### 4. The Result (*காரம், நீண்ட ஆயுள்*)\n- The leaves are **aromatic and spicy-pungent**, with a **thick petiole** and fleshy blade, and keep fresh for **up to 10 days** after plucking, which let Authoor leaf travel far.\n"
    },
    {
        "slug": "concept-sangam-thamboolam-hospitality-and-auspicious-ritual-culture",
        "file": "concept-sangam-thamboolam-hospitality-and-auspicious-ritual-culture.md",
        "category": "concept",
        "name_en": "Sangam Thamboolam Hospitality & Auspicious Ritual Culture",
        "name_ta": "சங்க காலத் தம்பூல விருந்தோம்பல் மற்றும் மங்கலச் சடங்கு மரபு",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Cultural anthropology of vetrilai-paaku in Tamil society: the betel and areca offering as the premier emblem of greeting and hospitality (virundhombal) to guests, the exchange of thamboolam trays to seal marriage alliances at the betrothal (nitchayathartham), the farewell gift of betel, coconut and turmeric to visiting women, offerings at temple rituals and auspicious ceremonies, and royal gifting of betel to honour poets and envoys, as described across Sangam poetry and medieval epigraphy.",
        "summary_ta": "தமிழ்ச் சமூகத்தில் வெற்றிலை-பாக்கின் பண்பாட்டு மானிடவியல்: விருந்தினரை வரவேற்று விருந்தோம்பலின் முதன்மைச் சின்னமாக வெற்றிலை பாக்கு வழங்குதல், நிச்சயதார்த்தத்தில் தம்பூலத் தட்டுகளை மாற்றித் திருமண உறவை உறுதி செய்தல், வந்த பெண்களுக்கு வெற்றிலை, தேங்காய், மஞ்சள் வழங்கி விடை கொடுத்தல், கோவில் மற்றும் மங்கலச் சடங்குகளில் படைத்தல், புலவர்களையும் தூதர்களையும் அரசர் வெற்றிலை கொடுத்துச் சிறப்பித்தல் — சங்க இலக்கியத்திலும் இடைக்காலக் கல்வெட்டுகளிலும் பதிவானவை.",
        "sources": [
            "Kalithogai (Marutham Kali)",
            "South Indian Inscriptions, Archaeological Survey of India",
            "Ethnographic Notes on Tamil Marriage Customs (Thurston, Castes and Tribes of Southern India)"
        ],
        "content": "# Sangam Thamboolam Hospitality & Auspicious Ritual Culture\n\nIn Tamil life, **vetrilai-paaku** is a social language before it is a chew.\n\n### 1. Greeting and Hospitality (*விருந்தோம்பல்*)\n- A guest is welcomed with a plate of **betel leaves and areca nut**; to offer it is to honour, to refuse it is a slight. **Virundhombal**, praised in the Kural, is completed by thamboolam after the meal.\n\n### 2. Sealing the Marriage (*நிச்சயதார்த்தம்*)\n- At the **nitchayathartham** betrothal the two families **exchange thamboolam trays** of betel, nut, fruit, turmeric and flowers; the exchange itself seals the alliance, and wedding invitations are delivered with betel.\n\n### 3. Auspicious Rites (*மங்கலச் சடங்கு*)\n- Married women leaving a house receive **betel, turmeric and coconut**; betel is offered to deities in pujas and festivals.\n\n### 4. Royal Gifting (*அரசக் கொடை*)\n- Kings honoured poets and envoys with betel from their own hands, and inscriptions record **betel endowments** to temples.\n"
    },
    {
        "slug": "institution-authoor-vetrilai-growers-cooperatives-and-gi-guilds",
        "file": "institution-authoor-vetrilai-growers-cooperatives-and-gi-guilds.md",
        "category": "institution",
        "name_en": "Authoor Vetrilai Growers Cooperatives & GI Guilds",
        "name_ta": "ஆத்தூர் வெற்றிலை உற்பத்தியாளர் கூட்டுறவுச் சங்கங்கள் மற்றும் புவிசார் குறியீட்டுக் கூட்டமைப்பு",
        "era": "Modern Era",
        "year_start": 1950,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Collective institutions of Authoor betel farming: traditional agrarian growers' sangams, water-sharing councils that schedule turns at the Tamirabarani river channel sluices, hereditary betel grower lineages who pass on kodi kaal gardens and vine-training skills, commission-agent leaf markets, and the legal growers' cooperative association that applied for and earned the Geographical Indication (GI) tag for Authoor Vetrilai.",
        "summary_ta": "ஆத்தூர் வெற்றிலை வேளாண்மையின் கூட்டு அமைப்புகள்: பாரம்பரிய விவசாயச் சங்கங்கள், தாமிரபரணி வாய்க்கால் மதகுகளில் முறை வைத்து நீர் பகிரும் குழுக்கள், கொடிக்கால் தோட்டங்களையும் கொடி பழக்கும் திறனையும் வழிவழியாகக் கைமாற்றும் பரம்பரை வெற்றிலை விவசாயக் குடும்பங்கள், கமிஷன் மண்டிகள், ஆத்தூர் வெற்றிலைக்குப் புவிசார் குறியீடு பெற்ற சட்டப்பூர்வ உற்பத்தியாளர் கூட்டுறவுச் சங்கம்.",
        "sources": [
            "Authoor Vetrilai GI Application Dossier (Geographical Indications Registry, Chennai)",
            "Tamil Nadu Cooperative Department Records, Thoothukudi",
            "Oral Testimony of Authoor Growers' Association Members"
        ],
        "content": "# Authoor Vetrilai Growers Cooperatives & GI Guilds\n\nBetel at Authoor is grown by families, but water, markets and the name are held **in common**.\n\n### 1. Growers' Sangams (*விவசாயச் சங்கம்*)\n- Village growers' **sangams** settle disputes, fix wages for pluckers and negotiate with traders. Many gardens belong to **hereditary grower lineages** who keep the kodi kaal and its vine-training skills in the family.\n\n### 2. Water-Sharing Councils (*நீர் முறை*)\n- Councils schedule each garden's turn at the **Tamirabarani channel sluices**, especially in the dry months.\n\n### 3. Leaf Markets (*மண்டி*)\n- Commission agents buy bundles at dawn and send them by road and rail to Madurai, Tirunelveli, Kerala and Mumbai.\n\n### 4. GI Tag (*புவிசார் குறியீடு*)\n- A registered **growers' cooperative association** applied for and won the **Geographical Indication (GI) tag** for **Authoor Vetrilai**, defining the growing area along the Tamirabarani and the traditional method.\n"
    },
    {
        "slug": "place-authoor-ancient-tamirabarani-vetrilai-haven",
        "file": "place-authoor-ancient-tamirabarani-vetrilai-haven.md",
        "category": "place",
        "name_en": "Authoor: Ancient Tamirabarani Betel Vine & Marutham Agronomy Haven",
        "name_ta": "ஆத்தூர் - பண்டைய தாமிரபரணி வெற்றிலைக் கொடிக்கால் மற்றும் மருத வேளாண் தளம்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Authoor (lat 8.6083, lng 78.0750), a lush riparian village nestled on the southern banks of the perennial Tamirabarani River near its delta in Thoothukudi district, southern Tamil Nadu, between Srivaikuntam and Tiruchendur, celebrated for centuries as the world capital of aromatic betel cultivation, with green kodi kaal betel gardens, paddy fields, banana and coconut groves forming a vibrant riverine marutham agro-ecosystem.",
        "summary_ta": "ஆத்தூர் (அட்சரேகை 8.6083, தீர்க்கரேகை 78.0750), தென் தமிழகத் தூத்துக்குடி மாவட்டத்தில் ஸ்ரீவைகுண்டத்துக்கும் திருச்செந்தூருக்கும் இடையே வற்றாத தாமிரபரணி ஆற்றின் தென்கரையில் அமைந்த பசுமையான ஆற்றங்கரைக் கிராமம்; நூற்றாண்டுகளாக மணமுள்ள வெற்றிலைச் சாகுபடியின் தலைநகராகப் புகழ்பெற்றது; பச்சைக் கொடிக்கால்கள், நெல்வயல்கள், வாழை, தென்னந்தோப்புகள் கொண்ட மருத நில வேளாண் சூழல்.",
        "sources": [
            "Tinnevelly District Gazetteer (Pate, 1917)",
            "Thoothukudi District Statistical Handbook",
            "Authoor Vetrilai GI Application Dossier (Geographical Indications Registry, Chennai)"
        ],
        "content": "# Authoor: Ancient Tamirabarani Betel Vine & Marutham Agronomy Haven\n\n**Authoor** (ஆத்தூர், `lat 8.6083, lng 78.0750`) is a village in **Thoothukudi district** on the **southern bank of the Tamirabarani**, a few kilometres before the river meets the Gulf of Mannar near Punnaikayal.\n\n### 1. Riverine Setting\n- Between **Srivaikuntam** and **Tiruchendur**, the village sits in the green lower Tamirabarani valley, watered by anicut channels: classic **marutham** country of paddy, banana, coconut and betel.\n\n### 2. Betel Capital\n- For centuries Authoor has been the byword for betel across South India; its **kodi kaal** gardens of Agathi trellis and vine line the riverbank, and its leaf is sold far beyond Tamil Nadu.\n\n### 3. Living Agro-Ecosystem\n- Trenches, trees, vines and river form a humid **riverine agro-ecosystem** rich in birds and fish, sustained by the perennial flow.\n"
    },
    {
        "slug": "text-classical-tamil-corpus-and-sangam-references-to-vetrilai-and-kamugu",
        "file": "text-classical-tamil-corpus-and-sangam-references-to-vetrilai-and-kamugu.md",
        "category": "text",
        "name_en": "Classical Tamil Corpus & Sangam References to Vetrilai and Kamugu",
        "name_ta": "சங்க இலக்கியம் மற்றும் செவ்வியல் தமிழ் நூல்களில் வெற்றிலை-கமுகு பதிவுகள்",
        "era": "Sangam Era to Medieval Era",
        "year_start": -300,
        "year_end": 1600,
        "thinai": "texts",
        "summary_en": "Classical literary depictions of betel and areca in Tamil: Silappadikaram and Manimekalai describing fragrant betel rolls with camphor presented on golden platters in Puhar and Madurai, Kalithogai and other Sangam anthologies evoking the tall waving areca palms (kamugu) of marutham villages, and the didactic Pathinenkilkanakku works mentioning the betel chew, together attesting the cultural antiquity of thamboolam.",
        "summary_ta": "தமிழ் இலக்கியத்தில் வெற்றிலை-கமுகுச் சித்திரிப்புகள்: சிலப்பதிகாரம், மணிமேகலையில் புகார், மதுரை நகரங்களில் பொற்தட்டில் வழங்கப்படும் கற்பூரம் கலந்த மணமுள்ள வெற்றிலைச் சுருள்கள், கலித்தொகை உள்ளிட்ட சங்கத் தொகை நூல்களில் மருத ஊர்களின் உயர்ந்து அசையும் கமுக மரங்கள், பதினெண்கீழ்க்கணக்கு நூல்களில் வெற்றிலை மெல்லுதல் — தம்பூலத்தின் பண்டைமைக்குச் சான்றுகள்.",
        "sources": [
            "Silappadikaram (Ilango Adigal)",
            "Manimekalai (Seethalai Saathanar)",
            "Kalithogai and Pathinenkilkanakku Anthologies"
        ],
        "content": "# Classical Tamil Corpus & Sangam References to Vetrilai and Kamugu\n\nBetel and areca run through classical Tamil literature.\n\n### 1. Epics (*காப்பியங்கள்*)\n- **Silappadikaram** describes the luxuries of **Puhar** and **Madurai**, where betel leaves rolled with camphor and areca are offered on **golden platters**, and betel sellers stand in the bazaars.\n- **Manimekalai** too lists betel among the comforts of city life.\n\n### 2. Sangam Anthologies (*சங்கத் தொகை நூல்கள்*)\n- **Kalithogai** and other anthologies paint **marutham** villages shaded by tall **kamugu** (areca) palms whose leaves wave above the paddy.\n\n### 3. Didactic Works (*பதினெண்கீழ்க்கணக்கு*)\n- The **Pathinenkilkanakku** works mention the betel chew in counsel on manners, showing how old **thamboolam** is in Tamil culture.\n"
    }
]

EDGES = [
    [
        "technology-authoor-betel-vine-trench-cultivation-and-agathi-trellising",
        "produces",
        "artifact-bundled-authoor-vetrilai-leaves-and-scented-kamugu-areca-slices",
        "material_culture",
        "Medieval to Modern Era",
        "Leaves plucked from Agathi-trellised kodi kaal gardens are graded and tied into kavuli bundles",
        "Agronomic Survey"
    ],
    [
        "concept-tamirabarani-alluvium-terroir-and-microclimatic-leaf-pungency",
        "supplies",
        "technology-authoor-betel-vine-trench-cultivation-and-agathi-trellising",
        "material_culture",
        "Classical to Modern Era",
        "Tamirabarani alluvium and silty channel water sustain the trench-grown betel vines",
        "Soil Survey"
    ],
    [
        "concept-tamirabarani-alluvium-terroir-and-microclimatic-leaf-pungency",
        "applies_concept",
        "concept-eugenol-hydroxychavicol-phenolic-antimicrobial-biochemistry",
        "material_culture",
        "Ancient to Modern Era",
        "Riparian terroir raises the phenolic essential oil content that gives Authoor leaf its pungency",
        "Phytochemical Analysis"
    ],
    [
        "artifact-bundled-authoor-vetrilai-leaves-and-scented-kamugu-areca-slices",
        "supplies",
        "technology-traditional-chunam-vetrilai-paaku-mastication-and-salivary-chemistry",
        "material_culture",
        "Medieval to Modern Era",
        "Bundled leaves and scented areca slices are the raw materials of the thamboolam quid",
        "Market Observation"
    ],
    [
        "technology-traditional-chunam-vetrilai-paaku-mastication-and-salivary-chemistry",
        "uses_tool",
        "artifact-brass-chellam-betel-boxes-nut-crackers-and-spittoons",
        "material_culture",
        "Medieval to Modern Era",
        "Leaves, lime and nut are kept in chellam boxes, sliced with paakku vetti and spat into padigam",
        "Museum Collections"
    ],
    [
        "technology-traditional-chunam-vetrilai-paaku-mastication-and-salivary-chemistry",
        "applies_concept",
        "concept-eugenol-hydroxychavicol-phenolic-antimicrobial-biochemistry",
        "material_culture",
        "Ancient to Modern Era",
        "Alkaline lime in saliva releases the leaf's eugenol and hydroxychavicol phenols",
        "Phytochemical Analysis"
    ],
    [
        "concept-sangam-thamboolam-hospitality-and-auspicious-ritual-culture",
        "uses_tool",
        "technology-traditional-chunam-vetrilai-paaku-mastication-and-salivary-chemistry",
        "material_culture",
        "Sangam Era to Modern Era",
        "Hospitality and betrothal rites centre on offering the prepared thamboolam",
        "Ethnographic Record"
    ],
    [
        "institution-authoor-vetrilai-growers-cooperatives-and-gi-guilds",
        "located_in",
        "place-authoor-ancient-tamirabarani-vetrilai-haven",
        "material_culture",
        "Modern Era",
        "The growers' cooperative and water-sharing councils are based in Authoor village",
        "GI Registry Records"
    ],
    [
        "technology-authoor-betel-vine-trench-cultivation-and-agathi-trellising",
        "located_in",
        "place-authoor-ancient-tamirabarani-vetrilai-haven",
        "material_culture",
        "Classical to Modern Era",
        "Kodi kaal betel gardens line the Tamirabarani's southern bank at Authoor",
        "Field Survey"
    ],
    [
        "text-classical-tamil-corpus-and-sangam-references-to-vetrilai-and-kamugu",
        "documents",
        "concept-sangam-thamboolam-hospitality-and-auspicious-ritual-culture",
        "material_culture",
        "Sangam Era to Medieval Era",
        "Silappadikaram and Sangam anthologies record betel offered on golden platters and kamugu groves",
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
