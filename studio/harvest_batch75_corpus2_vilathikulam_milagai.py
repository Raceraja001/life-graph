#!/usr/bin/env python3
"""
Harvester: Batch 75 Corpus 2 - Ancient Tamil Vilathikulam Black Cotton Soil Round Chilli
(Gundu Milagai) Sun-Drying, Oleoresin Maturation & Podi Grinding.

Reads the 10 canonical dossiers already authored under moolam-chronicles/knowledge/,
upserts lore_nodes, inserts lore_edges, and embeds dual English + Tamil RAG chunks
(bge-m3, 1024-dim) into rag_chunks.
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
}


def category_dir(category: str) -> str:
    return CATEGORY_DIRS.get(category, category + "s")


DOSSIERS = [
    {
        "slug": "technology-karisal-rainfed-sowing-and-selective-pericarp-maturity-hand-picking",
        "category": "technology",
        "name_en": "Karisal Rainfed Gundu Milagai Sowing, Nursery Transplanting & Selective Pericarp-Maturity Hand Picking",
        "name_ta": "கரிசல் மானாவாரி குண்டு மிளகாய் விதைப்பு, நாற்று நடவு மற்றும் முழுச் சிவப்புப் பழுப்பு நிலை கைப் பறிப்பு முறை",
        "era": "Early Modern Era to Modern Era",
        "year_start": 1600,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Rainfed (maanaavaari) round chilli cultivation craft of the Vilathikulam black cotton karisal plain in the lower Vaippar basin, Thoothukudi district: summer ploughing of cracked vertisol, sheep penning, Purattasi nursery sowing of home-saved gundu milagai seed, Aippasi transplanting on north-east monsoon soil moisture, bullock-hoe dust mulching to hold water stored in the smectite clay, and five to seven dawn hand-picking rounds from Thai to Chithirai taking only fully reddened 'pazhutha sivappu' pods with stalk attached, culling scalded, borer-bored and half-ripe pods, with seed selected for round shape, thick pericarp and deep red colour.",
        "summary_ta": "தூத்துக்குடி மாவட்டம் வைப்பாறு வடிநிலத்தின் விளாத்திகுளம் கரிசல் மண்ணில் மானாவாரியாகக் குண்டு மிளகாய் பயிரிடும் முறை: கோடை உழவு, கிடை அமர்த்தல், புரட்டாசியில் வீட்டு விதையில் நாற்றங்கால், ஐப்பசி வடகிழக்குப் பருவமழை ஈரத்தில் நடவு, மாட்டுக் களைக்கொத்தால் புழுதி மூடாக்கு, தை முதல் சித்திரை வரை அதிகாலையில் ஐந்து முதல் ஏழு முறை முழுதும் பழுத்த சிவப்புப் பழங்களை மட்டும் காம்புடன் கையால் பறித்தல், உருண்டை வடிவம், தடித்த தோல், அடர் சிவப்பு நிறம் கொண்ட காய்களிலிருந்து விதைத் தேர்வு.",
        "sources": [
            "Tamil Nadu Agricultural University Crop Production Guide, Rainfed Chilli on Black Soils",
            "Oral Testimony of Vilathikulam and Ettayapuram Karisal Chilli Growers and Picking Gangs",
            "Ki. Rajanarayanan, Karisal Vattara Vazhakku Solagaradhi (Karisal Dialect Dictionary)"
        ],
        "file": "technology-karisal-rainfed-sowing-and-selective-pericarp-maturity-hand-picking.md",
    },
    {
        "slug": "technology-terrace-solar-dehydration-and-mortar-pestle-milagai-podi-pulverization",
        "category": "technology",
        "name_en": "Terrace Solar Dehydration of Gundu Milagai & Stone Kallural Mortar-Pestle Milagai Podi Pulverization",
        "name_ta": "குண்டு மிளகாய் மாடி வெயில் உலர்த்தல் மற்றும் கல்லுரல் உலக்கையால் மிளகாய்ப் பொடி இடித்தல் தொழில்நுட்பம்",
        "era": "Early Modern Era to Modern Era",
        "year_start": 1600,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Two-stage Vilathikulam household craft: ten to fifteen days of solar curing of fresh round chilli on woven palmyra-leaf mats over cow-dung-plastered threshing yards and flat lime-plastered maadi terraces, spread one pod deep, turned by hand, shaded on the first afternoon against white vellai sun-scald and heaped and covered at night against dew, until the pod rattles and snaps at 8-10% moisture as milagai vathal; then separate slow dry-roasting of chilli, urad dal, Bengal gram, sesame, curry leaf, asafoetida and salt, cooling, and pounding in a floor-sunk granite kallural with an iron-shod wooden ulakkai pestle to a gritty, low-temperature, aroma-retaining milagai podi stored brim-full in jaadi jars.",
        "summary_ta": "விளாத்திகுளம் வீட்டுத் தொழில்: புதிய குண்டு மிளகாயைச் சாணம் மெழுகிய களத்திலும் சுண்ணாம்பு மாடியிலும் பனை ஓலைப் பாயில் ஒற்றை அடுக்காகப் பரப்பி, கையால் திருப்பி, முதல் நாள் மதியம் வெள்ளை வெயில் கருகலைத் தவிர்க்க நிழலிட்டு, இரவில் பனியிலிருந்து குவித்து மூடி, பத்து முதல் பதினைந்து நாட்களில் விதை குலுங்கி ஒடியும் மிளகாய் வத்தலாக உலர்த்துதல்; பின்னர் மிளகாய், உளுந்து, கடலைப் பருப்பு, எள், கறிவேப்பிலை, பெருங்காயம், உப்பு ஆகியவற்றைத் தனித்தனியாக வறுத்து ஆறவைத்து, தரையில் பதித்த கல்லுரலில் பூண் போட்ட உலக்கையால் இடித்து மணம் மாறாத மிளகாய்ப் பொடியாக்கி ஜாடியில் நிரப்புதல்.",
        "sources": [
            "Spices Board of India, Post-Harvest Handling and Drying of Dry Chillies",
            "Tamil Nadu Culinary Heritage Documentation Project, Kallural Podi Traditions",
            "Oral Testimony of Vilathikulam Chilli-Drying Households"
        ],
        "file": "technology-terrace-solar-dehydration-and-mortar-pestle-milagai-podi-pulverization.md",
    },
    {
        "slug": "artifact-sun-cured-deep-red-round-gundu-milagai-pods-and-spiced-milagai-podi",
        "category": "artifact",
        "name_en": "Sun-Cured Deep-Red Round Gundu Milagai Pods & Spiced Milagai Podi",
        "name_ta": "வெயிலில் உலர்ந்த அடர் சிவப்பு குண்டு மிளகாய் வத்தல் மற்றும் மசாலா மிளகாய்ப் பொடி",
        "era": "Early Modern Era to Modern Era",
        "year_start": 1600,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "The finished products of the Vilathikulam round chilli craft: the whole sun-cured gundu milagai vathal, a round to oblate, blunt, stalk-on, 2-3 cm, glossy oxblood-red pod with a thick stiff wall and loose rattling seed, graded as mudhal tharam, rendaam tharam and kaasu milagai and used whole in kuzhambu, vatha kuzhambu, rasam and thaalippu tempering for colour and slow heat; and the kallural-pounded milagai podi family of idli milagai podi gunpowder, paruppu podi, kuzhambu-sambar podi, karuveppilai podi, ellu podi and plain milagai thool, brick-red, gritty and oil-tinting, carried with idli as travel food; plus ritual drishti and fumigant uses.",
        "summary_ta": "விளாத்திகுளம் குண்டு மிளகாய்த் தொழிலின் இறுதிப் பொருட்கள்: காம்புடன் உருண்டையான, பளபளப்பான அடர் சிவப்பு, தடித்த தோல், குலுங்கும் விதை கொண்ட குண்டு மிளகாய் வத்தல், முதல் தரம், இரண்டாம் தரம், காசு மிளகாய் எனத் தரம் பிரித்து குழம்பு, வத்தக் குழம்பு, ரசம், தாளிப்பில் நிறத்துக்கும் காரத்துக்கும் பயன்படுதல்; கல்லுரலில் இடித்த இட்லி மிளகாய்ப் பொடி, பருப்புப் பொடி, குழம்புப் பொடி, கறிவேப்பிலைப் பொடி, எள்ளுப் பொடி, மிளகாய்த் தூள்; திருஷ்டி கழித்தல், புகை மூட்டல் பயன்கள்.",
        "sources": [
            "Spices Board of India, Dry Chilli Grade Specifications",
            "Tamil Nadu Culinary Heritage Documentation Project, South Tamil Podi and Kuzhambu Traditions",
            "Oral Testimony of Vilathikulam and Virudhunagar Chilli Traders"
        ],
        "file": "artifact-sun-cured-deep-red-round-gundu-milagai-pods-and-spiced-milagai-podi.md",
    },
    {
        "slug": "artifact-woven-palm-drying-mats-and-stone-kallural-pulverizing-mortars",
        "category": "artifact",
        "name_en": "Woven Palmyra Drying Mats & Stone Kallural Pulverizing Mortars of the Vilathikulam Milagai Household",
        "name_ta": "விளாத்திகுளம் மிளகாய் வீட்டின் பனை ஓலை உலர்த்துப் பாய்கள் மற்றும் கல்லுரல் உலக்கை",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Material toolkit of the Vilathikulam chilli household: large diagonally twill-plaited panai olai paai mats of boiled young palmyra-leaf strips, whose open raised weave, low thermal mass and pale colour let cured pods breathe and resist scald and which roll up with the crop at dusk, with palmyra thattikal shade screens, a wooden rake, muram winnowing tray, koodai baskets and neem-lined gunny sacks; and the floor-sunk granite or charnockite kallural mortar with its polished kuzhi well, used with a five-to-six-foot tamarind or karungali ulakkai pestle shod with an iron poon ring, dropped in paired rhythm to ulakkai paattu pounding songs, contrasted with the ammi slab, aattukkal and electric pulverizer.",
        "summary_ta": "விளாத்திகுளம் மிளகாய் வீட்டின் கருவிகள்: வேகவைத்த இளம் பனை ஓலைக் கீற்றுகளால் சாய்வுப் பின்னலில் நெய்த பெரிய பனை ஓலைப் பாய்கள், அவற்றின் திறந்த பின்னல் காற்றோட்டமும் வெப்பம் தேக்காத தன்மையும், மாலையில் மிளகாயுடன் சுருட்டுதல், தட்டிகள், முறம், கூடை, வேப்பிலை இட்ட சாக்குகள்; தரையில் பதித்த கருங்கல் கல்லுரல், அதன் வழுவழுப்பான குழி, புளி அல்லது கருங்காலி மரத்தில் இரும்புப் பூண் போட்ட உலக்கை, உலக்கைப் பாட்டுடன் இருவர் மாறி மாறி இடித்தல்; அம்மி, ஆட்டுக்கல், மின் அரவை இயந்திரத்துடன் ஒப்பீடு.",
        "sources": [
            "Tamil Nadu Handicrafts Development Corporation, Palmyra Leaf Crafts Survey",
            "Ethnographic Survey of Tamil Household Grinding and Pounding Implements",
            "Oral Testimony of Vilathikulam Panaiyeri Mat Weavers and Podi-Pounding Households"
        ],
        "file": "artifact-woven-palm-drying-mats-and-stone-kallural-pulverizing-mortars.md",
    },
    {
        "slug": "concept-capsaicinoid-concentration-carotenoid-pigment-stability-and-hygroscopic-balance",
        "category": "concept",
        "name_en": "Capsaicinoid Concentration, Carotenoid Pigment Stability & Hygroscopic Balance in Sun-Cured Round Chilli",
        "name_ta": "வெயிலில் உலர்ந்த குண்டு மிளகாயில் கேப்சைசினாய்டு செறிவு, கரோட்டினாய்டு நிறமி நிலைப்பு மற்றும் ஈரப்பத சமநிலை",
        "era": "Early Modern Era to Modern Era",
        "year_start": 1600,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Food chemistry and physics of the round chilli craft: capsaicin and dihydrocapsaicin made in the placental epidermis and septa, acting on the TRPV1 receptor, boosted by rainfed water stress and high light, heat-stable and fat-soluble so they concentrate as water is lost and bloom into gingelly oil like a household capsicum oleoresin; esterified capsanthin and capsorubin red carotenoids measured in ASTA colour units, completed only on the plant and bleached by UV, heat, oxygen and lipoxygenase, explaining sun-scald and roasting rules; and water activity falling from 0.98 to about 0.5-0.6 at 8-10% moisture, below Aspergillus flavus aflatoxin thresholds, with hygroscopic equilibrium moisture rising in monsoon humidity.",
        "summary_ta": "குண்டு மிளகாய்த் தொழிலின் உணவு வேதியியல்: சூல்தட்டுத் திசுவில் உருவாகும் கேப்சைசின், TRPV1 ஏற்பியில் செயல்படுதல், மானாவாரி நீர் அழுத்தத்தில் கூடுதல், வெப்பத்தில் நிலைத்து எண்ணெயில் கரைதல், நல்லெண்ணெயில் கார ஒலியோரெசின் போல மலர்தல்; கேப்சாந்தின், கேப்சோரூபின் சிவப்பு நிறமிகள், ASTA நிற அலகு, புற ஊதா, வெப்பம், ஆக்சிஜனால் வெளுத்தல்; நீர்ச் செயல்பாடு 0.5-0.6 ஆகக் குறைந்து அஃப்லாடாக்சின் பூஞ்சை வளராமை, பருவமழை ஈரத்தில் ஈரம் உறிஞ்சும் சமநிலை.",
        "sources": [
            "Bosland & Votava, Peppers: Vegetable and Spice Capsicums",
            "Indian Institute of Spices Research, Chilli Quality: Capsaicin, Colour and Mycotoxin Studies",
            "Food Chemistry Literature on Capsanthin Oxidation and Water Activity in Dried Paprika"
        ],
        "file": "concept-capsaicinoid-concentration-carotenoid-pigment-stability-and-hygroscopic-balance.md",
    },
    {
        "slug": "concept-vilathikulam-vaippar-basin-black-cotton-karisal-vertisol-terroir",
        "category": "concept",
        "name_en": "Vilathikulam Vaippar Basin Black Cotton Karisal Vertisol Terroir",
        "name_ta": "விளாத்திகுளம் வைப்பாறு வடிநில கரிசல் கருமண் நிலச் சூழல்",
        "era": "Prehistoric Era to Modern Era",
        "year_start": -1000,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Terroir of the Vilathikulam round chilli: the karisal kaadu black-soil plain of the Kovilpatti, Ettayapuram and Vilathikulam taluks crossed by the seasonal flashy Vaippar river; deep smectite-rich montmorillonite Vertisols with 40-60% clay, polygonal shrink-swell cracks, self-mulching surface, kankar nodules, alkaline pH and low nitrogen, phosphorus and zinc; a semi-arid 600-750 mm north-east monsoon rainfall regime in the Western Ghats rain shadow with a cloudless Thai-Chithirai glare and dry westerlies; producing small, dense, thick-walled, pungent, deep-red Ramnad Mundu type pods through late water stress, grown and sun-cured in the same season within a cotton, sorghum, millet, coriander and pulse rotation.",
        "summary_ta": "விளாத்திகுளம் குண்டு மிளகாயின் நிலச் சூழல்: கோவில்பட்டி, எட்டயபுரம், விளாத்திகுளம் வட்டங்களின் கரிசல் காடு, பருவகால வைப்பாறு; மாண்ட்மொரில்லோனைட் களிமண் மிகுந்த ஆழமான கருமண், கோடையில் பலகோண வெடிப்புகள், சுக்கான் கல், காரத் தன்மை, குறைந்த தழைச்சத்து; மேற்குத் தொடர்ச்சி மலை மழைமறைவில் வடகிழக்குப் பருவமழையை நம்பிய வறண்ட காலநிலை, தை-சித்திரை கடும் வெயில்; பிந்தைய நீர் அழுத்தத்தால் சிறிய, அடர்த்தியான, தடித்த தோல், காரமான, அடர் சிவப்பு ராமநாதபுரம் முண்டு வகை மிளகாய்.",
        "sources": [
            "National Bureau of Soil Survey and Land Use Planning, Soils of Tamil Nadu",
            "Tamil Nadu Agricultural University Agro-Climatic Zone Reports, Southern Zone",
            "Ki. Rajanarayanan, Karisal Kattu Kaditham"
        ],
        "file": "concept-vilathikulam-vaippar-basin-black-cotton-karisal-vertisol-terroir.md",
    },
    {
        "slug": "concept-sangam-kari-and-milagu-pungency-transition-and-dryland-spice-cart-commerce",
        "category": "concept",
        "name_en": "From Kari and Milagu to Milagai: The Tamil Pungency Transition & Dryland Spice-Cart Commerce",
        "name_ta": "கறி, மிளகிலிருந்து மிளகாய்க்கு: தமிழ்க் காரச்சுவை மாற்றமும் வறள்நில மசாலா வண்டி வணிகமும்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Historical concept tracing how Tamil pungency moved from Sangam kari and milagu (black pepper), thippili and the thirikadugu triad under the kaarppu taste of the aru-suvai, to the American Capsicum chilli brought by Portuguese shipping in the sixteenth century and named milagai, milagu plus kaay, the pepper-fruit; why a cheap annual rainfed red-colouring chilli displaced costly Western Ghats pepper vine in dryland kitchens while both coexist; and how the old Ainnurruvar and Manigramam pepper cart roads were reversed as karisal plains became chilli exporters, carried by maattu vandi bullock-cart convoys through shandies to Virudhunagar merchants, Thoothukudi port and Sri Lanka.",
        "summary_ta": "சங்ககாலக் கறி, மிளகு, திப்பிலி, திரிகடுகு ஆகிய கார்ப்புச் சுவையிலிருந்து பதினாறாம் நூற்றாண்டில் போர்த்துகீசியர் கொண்டுவந்த அமெரிக்க மிளகாய்க்கு (மிளகு + காய்) தமிழ்க் காரச்சுவை மாறிய வரலாறு; விலை உயர்ந்த மலைநாட்டு மிளகுக்கொடியை மலிவான மானாவாரி சிவப்பு மிளகாய் வறள்நில சமையலில் இடம்பெயர்த்தது; ஐந்நூற்றுவர், மணிக்கிராமம் மிளகு வண்டிப் பாதைகள் தலைகீழாகி கரிசல் சமவெளி மிளகாய் ஏற்றுமதி செய்தது; மாட்டு வண்டிச் சாத்துகள், சந்தைகள், விருதுநகர் வணிகர்கள், தூத்துக்குடித் துறைமுகம்.",
        "sources": [
            "Akananuru 149 on Yavana Ships at Muciri Bearing Gold and Returning with Kari",
            "K. T. Achaya, Indian Food: A Historical Companion",
            "Noboru Karashima, South Indian Merchant Guild Inscriptions (Ainnurruvar and Manigramam)"
        ],
        "file": "concept-sangam-kari-and-milagu-pungency-transition-and-dryland-spice-cart-commerce.md",
    },
    {
        "slug": "institution-vilathikulam-traditional-karisal-farmers-guilds-and-vaippar-spice-mandis",
        "category": "institution",
        "name_en": "Vilathikulam Traditional Karisal Farmers' Collectives & Vaippar-Basin Spice Mandis",
        "name_ta": "விளாத்திகுளம் பாரம்பரியக் கரிசல் உழவர் கூட்டமைப்புகள் மற்றும் வைப்பாறு மிளகாய் மண்டிகள்",
        "era": "Early Modern Era to Modern Era",
        "year_start": 1700,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Institutions of the Vilathikulam chilli economy: village collectives of kai-maaru exchange labour, women's dawn picking gangs led by a mudhal-aal paid partly in pod shares, household seed custody of the round landrace, naattaanmai village headship setting the common calendar, kidai sheep-penning contracts with herders and shared kalam drying yards; and the spice mandi system of weekly santhai shandies, Kovilpatti and Virudhunagar commission agents advancing crop credit, open-heap auctions with hidden finger-signal towel bargaining, hand-and-eye grading, kamishan and the magamai merchants' fund for temples, schools and choultries, kidangu godowns, Thoothukudi dispatch and modern regulated markets and FPOs.",
        "summary_ta": "விளாத்திகுளம் மிளகாய்ப் பொருளாதார அமைப்புகள்: கைமாற்று உழைப்பு, முதல் ஆள் தலைமையில் அதிகாலைப் பெண்கள் பறிப்புக் குழு, காய்ப் பங்கு கூலி, வீட்டு விதைக் காப்பு, நாட்டாண்மை, கிடை ஒப்பந்தம், பொதுக் களம்; வாரச் சந்தை, கோவில்பட்டி, விருதுநகர் கமிஷன் மண்டிகள், பயிர்க் கடன், குவியல் ஏலம், துண்டுக்குள் கை விரல் பேரம், தரம் பிரித்தல், கமிஷன், கோயில், பள்ளி, சத்திரங்களுக்கான மகமை நிதி, கிடங்குகள், தூத்துக்குடி ஏற்றுமதி, ஒழுங்குமுறை விற்பனைக் கூடங்கள்.",
        "sources": [
            "Tamil Nadu State Agricultural Marketing Board, Regulated Markets of Thoothukudi and Virudhunagar Districts",
            "Studies of the Magamai System and Virudhunagar Merchant Communities",
            "Oral Testimony of Vilathikulam Commission Agents, Picking Gang Leaders and Growers"
        ],
        "file": "institution-vilathikulam-traditional-karisal-farmers-guilds-and-vaippar-spice-mandis.md",
    },
    {
        "slug": "place-vilathikulam-ancient-pandya-milagai-haven",
        "category": "place",
        "name_en": "Vilathikulam: Ancient Pandya Karisal Black-Soil Gundu Milagai Haven of the Vaippar Basin",
        "name_ta": "விளாத்திகுளம்: வைப்பாறு வடிநிலத்தின் பண்டைய பாண்டியக் கரிசல் குண்டு மிளகாய் உறைவிடம்",
        "era": "Prehistoric Era to Modern Era",
        "year_start": -1000,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Vilathikulam (lat 9.1500, lng 78.1700), town and taluk headquarters in northern Thoothukudi district on the flat black cotton soil plain of the lower Vaippar river between Kovilpatti and Ettayapuram and the Gulf of Mannar coast at Vembar, centre of the southern karisal dryland belt and a leading growing area of the Ramnad Mundu round red chilli; old Pandya country near Adichanallur and Korkai, later poligar country of Ettayapuram and Kattabomman's Panchalankurichi, setting of Ki. Rajanarayanan's karisal ilakkiyam, whose Thai-Chithirai threshing yards and terraces turn red with palm mats of drying gundu milagai sold through Kovilpatti and Virudhunagar.",
        "summary_ta": "விளாத்திகுளம் (அட்சரேகை 9.1500, தீர்க்கரேகை 78.1700): தூத்துக்குடி மாவட்ட வடபகுதியில் வைப்பாற்றின் கீழ் வடிநிலக் கரிசல் சமவெளியில், கோவில்பட்டி, எட்டயபுரம், வேம்பார் கடற்கரைக்கு இடையே அமைந்த வட்டத் தலைநகர்; ராமநாதபுரம் முண்டு குண்டு மிளகாயின் முதன்மை விளைநிலம்; பண்டைய பாண்டிய நாடு, எட்டயபுரம், கட்டபொம்மனின் பாஞ்சாலங்குறிச்சி பாளையக்காரர் நாடு, கி. ராஜநாராயணனின் கரிசல் இலக்கியக் களம்; தை-சித்திரையில் களங்களும் மாடிகளும் பனை ஓலைப் பாயில் உலரும் சிவப்பு மிளகாயால் சிவக்கும் ஊர்.",
        "sources": [
            "Thoothukudi District Gazetteer",
            "H. R. Pate, Madras District Gazetteers: Tinnevelly",
            "Ki. Rajanarayanan, Gopallapurathu Makkal and Karisal Kattu Kaditham"
        ],
        "file": "place-vilathikulam-ancient-pandya-milagai-haven.md",
    },
    {
        "slug": "text-classical-tamil-corpus-and-regional-folklore-on-spicy-dryland-pungency-and-milagai",
        "category": "text",
        "name_en": "Classical Tamil Corpus & Regional Folklore on Dryland Pungency and Milagai",
        "name_ta": "வறள்நிலக் காரச்சுவை மற்றும் மிளகாய் பற்றிய செவ்வியல் தமிழ் இலக்கியமும் வட்டார நாட்டுப்புறவியலும்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Source-critical text node separating two layers of evidence on pungency: the pre-chilli classical corpus of Akananuru 149 Yavana gold-for-kari at Muciri, Puranaanuru and Pathitruppathu pepper sacks, Pattinappaalai port goods, Thirukkural's Marunthu chapter and the aru-suvai kaarppu taste, and Siddha thirikadugu, with early modern Pathartha Guna Chinthamani gunapadam entries first describing milagai as heating and drying; and black-soil folklore of dawn chilli-picking songs, ulakkai paattu pounding songs, mazhai paattu and kummi, proverbs like 'thalaiyil milagai araithal', drishti kazhithal rites, and Ki. Rajanarayanan's karisal ilakkiyam and dialect dictionary.",
        "summary_ta": "காரச்சுவை பற்றிய இரு அடுக்குச் சான்றுகள்: மிளகாய்க்கு முந்தைய அகநானூறு 149 முசிறியில் பொன் கொடுத்துக் கறி கொண்ட யவனர் கப்பல்கள், புறநானூறு, பதிற்றுப்பத்து மிளகு மூட்டைகள், பட்டினப்பாலை, திருக்குறள் மருந்து அதிகாரம், அறுசுவைக் கார்ப்பு, சித்தர் திரிகடுகு, பதார்த்த குண சிந்தாமணியில் மிளகாய்; கரிசல் நாட்டுப்புறவியல்: மிளகாய்ப் பறிப்புப் பாட்டு, உலக்கைப் பாட்டு, மழைப் பாட்டு, கும்மி, 'தலையில் மிளகாய் அரைத்தல்' பழமொழி, திருஷ்டி கழித்தல், கி. ராஜநாராயணனின் கரிசல் இலக்கியமும் வட்டார அகராதியும்.",
        "sources": [
            "Akananuru 149 and Puranaanuru (Sangam Anthologies)",
            "Pathartha Guna Chinthamani (Siddha Materia Medica)",
            "Ki. Rajanarayanan, Karisal Vattara Vazhakku Solagaradhi and Collected Folktales"
        ],
        "file": "text-classical-tamil-corpus-and-regional-folklore-on-spicy-dryland-pungency-and-milagai.md",
    },
]

T1 = "technology-karisal-rainfed-sowing-and-selective-pericarp-maturity-hand-picking"
T2 = "technology-terrace-solar-dehydration-and-mortar-pestle-milagai-podi-pulverization"
A1 = "artifact-sun-cured-deep-red-round-gundu-milagai-pods-and-spiced-milagai-podi"
A2 = "artifact-woven-palm-drying-mats-and-stone-kallural-pulverizing-mortars"
C1 = "concept-capsaicinoid-concentration-carotenoid-pigment-stability-and-hygroscopic-balance"
C2 = "concept-vilathikulam-vaippar-basin-black-cotton-karisal-vertisol-terroir"
C3 = "concept-sangam-kari-and-milagu-pungency-transition-and-dryland-spice-cart-commerce"
I1 = "institution-vilathikulam-traditional-karisal-farmers-guilds-and-vaippar-spice-mandis"
P1 = "place-vilathikulam-ancient-pandya-milagai-haven"
X1 = "text-classical-tamil-corpus-and-regional-folklore-on-spicy-dryland-pungency-and-milagai"

# (source, relation, target, layer, era, description, evidence)
EDGES = [
    (T1, "precedes", T2, "material_culture", "Early Modern to Modern Era",
     "Dawn-picked fully red stalk-on pods go the same morning onto palm mats for terrace solar curing", "Field Documentation"),
    (T2, "produces", A1, "material_culture", "Early Modern to Modern Era",
     "Terrace curing yields gundu milagai vathal, and kallural pounding turns it into milagai podi", "Culinary Field Documentation"),
    (T1, "produces", A1, "material_culture", "Early Modern to Modern Era",
     "Seed selection and pazhutha sivappu picking set the roundness, wall thickness and colour of the cured pod", "Field Documentation"),
    (T2, "uses", A2, "material_culture", "Early Modern to Modern Era",
     "Solar curing uses woven palmyra mats and screens; podi pounding uses the granite kallural and iron-shod ulakkai", "Ethnographic Survey"),
    (C1, "explains", T2, "knowledge", "Modern Era",
     "Carotenoid photo-oxidation, capsaicin stability and water activity explain shading, night covering, low roasting and brim-full storage", "Food Chemistry Literature"),
    (C1, "explains", A1, "knowledge", "Modern Era",
     "Placental capsaicinoids and esterified capsanthin account for the heat and deep red colour of the cured round pod and its podi", "Food Chemistry Literature"),
    (C2, "shapes", T1, "ecology", "Early Modern to Modern Era",
     "Smectite vertisol water storage and one north-east monsoon make maanaavaari chilli and dust-mulch hoeing possible", "Soil Survey"),
    (C2, "shapes", C1, "ecology", "Modern Era",
     "Late-season water stress and high light on karisal raise capsaicinoid synthesis and pigment loading", "Agronomic Literature"),
    (T1, "located_in", P1, "geography", "Early Modern to Modern Era",
     "Rainfed round chilli cultivation is centred on the Vilathikulam black-soil plain", "District Gazetteer"),
    (C2, "located_in", P1, "geography", "Prehistoric to Modern Era",
     "The karisal vertisol terroir is that of the lower Vaippar basin around Vilathikulam", "Soil Survey"),
    (I1, "located_in", P1, "geography", "Early Modern to Modern Era",
     "Picking gangs, shared kalam yards and the Vilathikulam shandy and mandis operate in and around the town", "Oral Testimony"),
    (I1, "trades", A1, "economy", "Early Modern to Modern Era",
     "Commission mandis grade, auction, warehouse and dispatch cured gundu milagai vathal", "Market Documentation"),
    (I1, "organizes", T1, "economy", "Early Modern to Modern Era",
     "Exchange-labour picking gangs, seed custody and the village calendar organize cultivation and picking", "Oral Testimony"),
    (C3, "contextualizes", I1, "history", "Sangam to Modern Era",
     "Ancient pepper cart roads and guild trade were reversed as the karisal plains became chilli exporters through Virudhunagar mandis", "Historical Analysis"),
    (C3, "contextualizes", A1, "history", "Early Modern to Modern Era",
     "Milagai, the pepper-fruit, replaced kari and milagu as the main source of kaarppu in South Tamil cooking", "Historical Analysis"),
    (X1, "documents", C3, "literary", "Sangam to Modern Era",
     "Sangam kari verses, Siddha gunapadam and karisal folklore record the move from pepper to chilli pungency", "Literary Analysis"),
    (X1, "documents", A2, "literary", "Early Modern to Modern Era",
     "Ulakkai paattu pounding songs and chilli-picking songs preserve the oral life of the kallural and the drying yard", "Folklore Collection"),
    (X1, "associated_with", P1, "literary", "Modern Era",
     "Ki. Rajanarayanan's karisal ilakkiyam is set in the Kovilpatti-Vilathikulam black-soil country", "Literary Analysis"),
]


def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text}, timeout=120)
    resp.raise_for_status()
    emb = resp.json()["embedding"]
    if len(emb) != 1024:
        raise ValueError(f"Expected 1024-dim embedding, got {len(emb)}")
    return emb


def load_content(d: dict) -> str:
    path = os.path.join(DOSSIER_DIR, category_dir(d["category"]), d["file"])
    with open(path, encoding="utf-8") as f:
        return f.read()


def main():
    print("=== Phase 1: Load Markdown Dossiers ===")
    for d in DOSSIERS:
        d["content"] = load_content(d)
        print(f"Loaded dossier: {d['file']} ({len(d['content'])} chars)")

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    print("=== Phase 2: Lore Nodes Upsert ===")
    for d in DOSSIERS:
        props = {"category": d["category"], "canonical_file": d["file"],
                 "batch": 75, "corpus": 2}
        if d["category"] == "place":
            props.update({"lat": 9.1500, "lng": 78.1700,
                          "region": "Karisal / Mullai, Vaippar Basin, Thoothukudi District"})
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
            d["summary_ta"], d["sources"], "material_culture", json.dumps(props)
        ))
        print(f"Upserted node: {d['slug']}")
    conn.commit()

    print("=== Phase 3: Lore Edges Insert ===")
    for src, rel, tgt, layer, era, desc, ev in EDGES:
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
        slug = d["slug"]
        source_ref = d["sources"][0] if d["sources"] else "Oral Tradition"
        cur.execute("DELETE FROM rag_chunks WHERE node_slug = %s", (slug,))

        text_en = d["summary_en"] + " " + d["content"][:800]
        cur.execute("""
            INSERT INTO rag_chunks (node_slug, shelf, language, title, content, source_ref, embedding)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (slug, d["category"], "en", d["name_en"] + " (Overview)", text_en, source_ref, get_embedding(text_en)))

        text_ta = d["summary_ta"] + " " + d["name_ta"]
        cur.execute("""
            INSERT INTO rag_chunks (node_slug, shelf, language, title, content, source_ref, embedding)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (slug, d["category"], "ta", d["name_ta"] + " (கண்ணோட்டம்)", text_ta, source_ref, get_embedding(text_ta)))
        print(f"Embedded 2 chunks for: {slug}")
    conn.commit()

    cur.close()
    conn.close()
    print(f"=== Harvester Complete: {len(DOSSIERS)} nodes, {len(EDGES)} edges, {2 * len(DOSSIERS)} chunks ===")


if __name__ == "__main__":
    main()
