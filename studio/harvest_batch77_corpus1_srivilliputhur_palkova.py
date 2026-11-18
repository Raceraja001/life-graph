#!/usr/bin/env python3
"""
Harvester: Batch 77 Corpus 1 - Ancient Tamil Srivilliputhur Buffalo Milk Caramelization
(Palkova), Open-Hearth Brass Pan Scraping & Dairy Pyrotechnics.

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
        "slug": "technology-high-fat-buffalo-milk-reduction-and-open-hearth-woodfire-simmering",
        "category": "technology",
        "name_en": "Srivilliputhur High-Fat Buffalo Milk Reduction & Open-Hearth Woodfire Simmering",
        "name_ta": "ஸ்ரீவில்லிபுத்தூர் அதிகக் கொழுப்பு எருமைப் பால் சுண்டக் காய்ச்சுதல் மற்றும் திறந்த அடுப்பு விறகுத் தீயில் மெதுவாகக் கொதிக்க வைக்கும் முறை",
        "era": "Medieval Era to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "First phase of Srivilliputhur palkova making (paal sundak kaaichuthal): same-morning high-fat Murrah and country buffalo milk (6.5-8% fat, khoa yield 21-24%) or cow milk, test-boiled for acidity, filtered into a heavy brass vaanali and reduced in 10-20 litre batches over a clay U-shaped aduppu hearth fired with seasoned cashew-wood, tamarind and karuvelam logs; a brisk boil with foam control, a rolling reduction with figure-of-eight stirring and wall scraping, then ember-only heat at the thick basundi stage of large plopping bubbles and first ghee sheen at 35-45% moisture, over 1.5-2 hours for 10 litres.",
        "summary_ta": "ஸ்ரீவில்லிபுத்தூர் பால்கோவாவின் முதல் கட்டம் (பால் சுண்டக் காய்ச்சுதல்): காலையில் கறந்த 6.5-8% கொழுப்புள்ள முர்ரா, நாட்டு எருமைப் பால் அல்லது பசும்பாலைத் திரியும் தன்மைக்குச் சோதித்து, துணியில் வடிகட்டி, கனத்த பித்தளை வாணலியில் 10-20 லிட்டர் அளவில், முந்திரி, புளி, கருவேல விறகு எரியும் களிமண் அடுப்பில் கொதிக்க வைத்து, நுரையை அடக்கி, இடைவிடாது கிளறி, பாசுந்தி போல் கெட்டியாகி நெய் பிரியத் தொடங்கும் வரை கனலில் மெதுவாகச் சுண்டக் காய்ச்சுதல்.",
        "sources": [
            "Oral Testimony of Srivilliputhur Palkova Makers",
            "Geographical Indications Registry, Srivilliputtur Palkova (2019)",
            "Aneja et al., Technology of Indian Milk Products (2002)"
        ],
        "file": "technology-high-fat-buffalo-milk-reduction-and-open-hearth-woodfire-simmering.md",
    },
    {
        "slug": "technology-continuous-brass-kadai-scraping-and-granular-sugar-crystallization",
        "category": "technology",
        "name_en": "Srivilliputhur Continuous Brass Kadai Scraping & Granular Sugar Crystallization",
        "name_ta": "ஸ்ரீவில்லிபுத்தூர் பித்தளை வாணலியில் இடைவிடாது சுரண்டிக் கிளறுதல் மற்றும் சர்க்கரை குருணைப் படிகமாதல் முறை",
        "era": "Medieval Era to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Finishing phase of Srivilliputhur palkova: continuous sarak-sarak scraping of the brass vaanali bottom with a flat iron thuzhavi held at 10-20 degrees, 15-30 strokes a minute for 40-60 minutes, peeling and folding the hot film for even caramel-tan Maillard browning; late addition of sifted fine-crystal white cane sugar (seeni) at 5-8% of milk weight in two or three lots to the thick mass, which loosens then re-thickens, rapid supersaturation giving fine sucrose and lactose granules; end point by pan-leaving (vaanaliyai vittu varudhu), finger-ball test and returning ghee sheen at 15-22% moisture, off-fire scraping and spreading on trays or banana leaf.",
        "summary_ta": "ஸ்ரீவில்லிபுத்தூர் பால்கோவாவின் இறுதிக் கட்டம்: தட்டையான இரும்புத் துழாவியால் பித்தளை வாணலியின் அடியை 'சரக் சரக்' என்று இடைவிடாது சுரண்டி, அடிப்பிடிக்காமல் சீரான பொன்னிறமாக்கி, கெட்டியான பாலில் கடைசியாக நைசான வெள்ளைச் சீனியை இரண்டு மூன்று முறை தூவி, குருணைப் பதம் வர வைத்து, வாணலியை விட்டு உருண்டு வரும் பதத்திலும் நெய் பிரியும் போதும் இறக்கி, தட்டில் அல்லது வாழை இலையில் பரப்பி ஆறவிடுதல்.",
        "sources": [
            "Oral Testimony of Srivilliputhur Kova Masters",
            "Geographical Indications Registry, Srivilliputtur Palkova (2019)",
            "Aneja et al., Technology of Indian Milk Products (2002)"
        ],
        "file": "technology-continuous-brass-kadai-scraping-and-granular-sugar-crystallization.md",
    },
    {
        "slug": "artifact-srivilliputhur-granular-caramelized-palkova-and-butter-sheened-confections",
        "category": "artifact",
        "name_en": "Srivilliputhur Granular Caramelized Palkova & Butter-Sheened Confections",
        "name_ta": "ஸ்ரீவில்லிபுத்தூர் குருணைப் பதக் கருமிய பால்கோவா மற்றும் வெண்ணெய்ப் பளபளப்புடைய பால் இனிப்புகள்",
        "era": "Modern Era",
        "year_start": 1900,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "The finished GI-tagged Srivilliputtur Palkova (registered 2019): milk and sugar only, sold loose by weight in soft irregular caramel-tan granular lumps with a light butterfat gloss, 15-22% moisture, 18-28% fat and 20-30% sugar, keeping 3-5 days; compared with plain khoa, doodh peda, kalakand, thirattu paal and Dharwad pedha; with white palkova, badam kova and milk halwa variants, banana-leaf and gift-box packing, sale to pilgrims on the Andal temple car streets and by vendors on Madurai-Sengottai buses and trains, and authenticity markers against starch and milk-powder adulteration.",
        "summary_ta": "புவிசார் குறியீடு (2019) பெற்ற ஸ்ரீவில்லிபுத்தூர் பால்கோவா: பாலும் சர்க்கரையும் மட்டும் கொண்டு செய்யப்பட்ட, மென்மையான, குருணைப் பதமுள்ள, இளம் பழுப்பு நிற, நெய்ப் பளபளப்புடைய, எடைக்கு விற்கப்படும் இனிப்பு; கோவா, பேடா, கலாகந்த், திரட்டுப்பால் ஆகியவற்றுடன் ஒப்பீடு; வெள்ளைப் பால்கோவா, பாதாம் கோவா, பால் அல்வா; ஆண்டாள் கோயில் ரத வீதிக் கடைகள், பேருந்து, ரயில் விற்பனை; கலப்படம் கண்டறியும் அடையாளங்கள்.",
        "sources": [
            "Geographical Indications Registry, Srivilliputtur Palkova (2019)",
            "Field Documentation of Srivilliputhur Car-Street Sweet Shops",
            "Aneja et al., Technology of Indian Milk Products (2002)"
        ],
        "file": "artifact-srivilliputhur-granular-caramelized-palkova-and-butter-sheened-confections.md",
    },
    {
        "slug": "artifact-thick-heavy-bottomed-brass-vanali-pans-and-flat-iron-scraping-thuzhavis",
        "category": "artifact",
        "name_en": "Thick Heavy-Bottomed Brass Vaanali Pans & Flat Iron Scraping Thuzhavis",
        "name_ta": "கனத்த அடிப்பாகம் கொண்ட பித்தளை வாணலிகள் மற்றும் தட்டையான இரும்புச் சுரண்டும் துழாவிகள்",
        "era": "Medieval Era to Modern Era",
        "year_start": 1000,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "The palkova toolkit: wide shallow round-bottomed hammered or cast brass vaanali pans 55-80 cm across with 3-6 mm thick bottoms, 10-20 kg, ring handles and rolled rims, chosen because brass conducts heat about twice as well as cast iron and its thermal mass evens out a wood fire; bright-scoured with tamarind and ash, sometimes tinned by kalaiyar, made at Kumbakonam and Nachiarkoil and inherited across generations; flat iron or mild-steel thuzhavi scrapers with square-dressed edges on 60-100 cm handles made by kollar blacksmiths, with agappai ladles, kurdu pan grippers, sand rings, straining cloth and cooling trays.",
        "summary_ta": "பால்கோவா கருவிகள்: 55-80 செ.மீ. அகலம், 3-6 மி.மீ. கனத்த அடிப்பாகம், காதுகள் கொண்ட அடித்த அல்லது வார்த்த பித்தளை வாணலி; விறகுத் தீயின் வெப்பத்தைச் சீராகப் பரப்பும் தன்மை; புளி, சாம்பலால் துலக்குதல், ஈயம் பூசுதல்; கும்பகோணம், நாச்சியார்கோயில் பாத்திரத் தொழில்; தலைமுறை தலைமுறையாகக் கைமாறும் சொத்து; கொல்லர் செய்யும் நீண்ட கைப்பிடியுள்ள தட்டையான இரும்புத் துழாவி, அகப்பை, குறடு, மணல் வளையம், வடிகட்டும் துணி, தட்டுகள்.",
        "sources": [
            "Field Documentation of Srivilliputhur Palkova Shops",
            "Oral Testimony of Kova Masters and Blacksmiths",
            "Studies of Tamil Nadu Brass Vessel Crafts (Nachiarkoil, Kumbakonam)"
        ],
        "file": "artifact-thick-heavy-bottomed-brass-vanali-pans-and-flat-iron-scraping-thuzhavis.md",
    },
    {
        "slug": "concept-maillard-reaction-lactose-caramelization-and-fat-globule-coalescence-thermodynamics",
        "category": "concept",
        "name_en": "Maillard Reaction, Lactose Caramelization & Fat-Globule Coalescence Thermodynamics in Palkova",
        "name_ta": "பால்கோவாவில் மையார்டு வினை, லாக்டோஸ் கருமியல் மற்றும் கொழுப்புத் துகள் இணைவின் வெப்ப இயக்கவியல்",
        "era": "Modern Era",
        "year_start": 1912,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Dairy chemistry of palkova: evaporating about 7.7 kg water per 10 kg buffalo milk (about 17 MJ latent heat, 6-12 kg hardwood); pan-bottom films reaching 120-140 C while the bulk stays near 100 C as viscosity rises and convection stops; lactose-lysine Maillard browning through Amadori lactulosyl-lysine, furosine, HMF, Strecker pyrazines and melanoidins, fastest at water activity 0.6-0.8; furanones, lactones and methyl ketones of cooked-butter flavour; limited true caramelization; heat and shear rupturing the milk-fat globule membrane so globules coalesce into free fat (the ghee sheen); whey protein-casein network granules, sucrose and alpha-lactose monohydrate crystallization, and aw 0.80-0.88 keeping quality.",
        "summary_ta": "பால்கோவாவின் பால் வேதியியல்: 10 கிலோ எருமைப் பாலிலிருந்து சுமார் 7.7 கிலோ நீர் ஆவியாதல்; வாணலி அடியில் 120-140 டிகிரி வெப்பம்; லாக்டோஸ் சர்க்கரையும் கேசின் புரதத்தின் லைசினும் இணையும் மையார்டு வினையால் பழுப்பு நிறமும் மணமும்; கொழுப்புத் துகள்களின் சவ்வு உடைந்து ஒன்றிணைந்து நெய் பிரிதல்; புரத வலை, சீனி மற்றும் லாக்டோஸ் படிகமாதலால் குருணைப் பதம்; நீர்ச் செயல்பாடும் கெடாமல் இருக்கும் காலமும்.",
        "sources": [
            "Fox and McSweeney, Advanced Dairy Chemistry",
            "Walstra, Wouters and Geurts, Dairy Science and Technology (2006)",
            "NDRI Karnal Studies on Khoa Browning, HMF and Furosine"
        ],
        "file": "concept-maillard-reaction-lactose-caramelization-and-fat-globule-coalescence-thermodynamics.md",
    },
    {
        "slug": "concept-srivilliputhur-western-ghats-rainshadow-pastoral-dairy-terroir",
        "category": "concept",
        "name_en": "Srivilliputhur Western Ghats Rainshadow Pastoral Dairy Terroir",
        "name_ta": "ஸ்ரீவில்லிபுத்தூர் மேற்குத் தொடர்ச்சி மலை மழைமறைவு முல்லை மேய்ச்சல் பால்வள நிலச்சூழல்",
        "era": "Holocene to Modern Era",
        "year_start": -3000,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Dairy terroir of Srivilliputhur on the eastern piedmont of the Western Ghats below the Srivilliputhur-Megamalai Tiger Reserve: Kurinji forest, Mullai foothill pasture and Marutham tank-fed plain; lee side of the south-west monsoon with dry aadi kaathu westerlies through the Shencottah gap and 800-1000 mm of mainly north-east monsoon rain; spear grass and Themeda grazing, paddy straw, cumbu and cholam stover, Napier grass and gingelly and cottonseed cake; Murrah and country buffalo, Pulikulam and crossbred cattle; post-monsoon Margazhi-Thai high-fat milk flush, Ghats-fed tanks and orchard firewood, and the limits of the GI terroir claim.",
        "summary_ta": "மேற்குத் தொடர்ச்சி மலையடிவாரத்தில் ஸ்ரீவில்லிபுத்தூர்-மேகமலை புலிகள் காப்பகத்தின் கீழே குறிஞ்சி, முல்லை, மருதம் என மூன்று நிலப்பகுதிகள்; தென்மேற்குப் பருவமழை மழைமறைவு, ஆடிக் காற்று, வடகிழக்குப் பருவமழை; ஊசிப்புல் மேய்ச்சல், வைக்கோல், கம்பு, சோளத் தட்டை, எள்ளுப் புண்ணாக்கு; முர்ரா, நாட்டு எருமை, புளிக்குளம் மாடுகள்; மார்கழி-தை மாதங்களில் கொழுப்பு மிகுந்த பால்; மலை ஓடைகள் நிரப்பும் கண்மாய்கள்.",
        "sources": [
            "Virudhunagar District Gazetteer",
            "Srivilliputhur-Megamalai Tiger Reserve Management Plan",
            "Tamil Nadu Animal Husbandry and Dairy Development Records"
        ],
        "file": "concept-srivilliputhur-western-ghats-rainshadow-pastoral-dairy-terroir.md",
    },
    {
        "slug": "concept-andal-nachiyar-thirumozhi-dairy-offerings-and-temple-prasadam-culinary-lore",
        "category": "concept",
        "name_en": "Andal's Nachiyar Thirumozhi Vow of Butter & Akkaravadisil and Srivilliputhur Temple Prasadam Lore",
        "name_ta": "ஆண்டாள் நாச்சியார் திருமொழியின் நூறு தடா வெண்ணெய், அக்கார அடிசில் நேர்த்திக்கடன் மற்றும் ஸ்ரீவில்லிபுத்தூர் கோயில் பிரசாத மரபு",
        "era": "Bhakti Era to Modern Era",
        "year_start": 750,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Devotional dairy lore of Srivilliputhur: Andal (Kodhai, Soodikodutha Sudarkodi), foster-daughter of Periyalvar, and the cowherd world of her Thiruppavai, with the milk-streaming buffalo of verse 12 and the milk-rice drenched in ghee to the elbow of verse 27 that founds the Koodaravalli festival on Margazhi 27; the Nachiyar Thirumozhi 9.6 vow of a hundred vessels of butter and a hundred vessels of akkaravadisil to the Lord of Thirumaliruncholai, fulfilled by Ramanuja whom Andal called Kovil Annan; the temple madappalli's akkaravadisil, sakkarai pongal and butter offerings, the Thiruvaadipooram car festival, and how pilgrim palkova shops grew from this milk-and-ghee idiom.",
        "summary_ta": "ஸ்ரீவில்லிபுத்தூர் பக்திப் பால் மரபு: பெரியாழ்வாரின் வளர்ப்பு மகள் ஆண்டாள் (கோதை, சூடிக்கொடுத்த சுடர்க்கொடி); திருப்பாவையில் 'கனைத்து இளங்கற்று எருமை', 'பாற்சோறு மூட நெய் பெய்து முழங்கை வழிவார' எனும் கூடாரவல்லி; நாச்சியார் திருமொழி 9.6-இல் மாலிருஞ்சோலை நம்பிக்கு நூறு தடா வெண்ணெயும் நூறு தடா அக்கார அடிசிலும் நேர்ந்தது; அதை நிறைவேற்றிய இராமானுசர் 'கோயில் அண்ணன்'; கோயில் மடப்பள்ளியின் அக்கார அடிசில், சர்க்கரைப் பொங்கல், ஆடிப்பூரத் தேர்த் திருவிழா.",
        "sources": [
            "Andal, Thiruppavai and Nachiyar Thirumozhi, Nalayira Divya Prabandham",
            "Guruparamparai Prabhavam (Ramanuja as Kovil Annan)",
            "Vidya Dehejia, Antal and Her Path of Love (1990)"
        ],
        "file": "concept-andal-nachiyar-thirumozhi-dairy-offerings-and-temple-prasadam-culinary-lore.md",
    },
    {
        "slug": "institution-srivilliputhur-traditional-dairy-pastoralists-cooperatives-and-sweetmeat-mandis",
        "category": "institution",
        "name_en": "Srivilliputhur Traditional Dairy Pastoralists, Milk Cooperatives & Sweetmeat Mandis",
        "name_ta": "ஸ்ரீவில்லிபுத்தூர் பாரம்பரிய கால்நடை மேய்ப்போர், பால் உற்பத்தியாளர் கூட்டுறவுச் சங்கங்கள் மற்றும் இனிப்புச் சந்தைகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "The palkova supply chain: Konar (Idaiyar, Yadava) pastoralists and smallholder women milking one to five buffalo and cows; the Srivilliputhur Milk Producers' Cooperative Society under the Virudhunagar district union and Aavin, with twice-daily collection, Gerber fat and SNF testing and fat-SNF pricing, which made and sold its own palkova and applied for the 2019 GI; multigenerational car-street family shops with rows of brass vaanalis and a kova master; an informal sweetmeat mandi of wholesale vendors on Madurai-Rajapalayam-Sengottai buses and trains, bulk wedding orders and milk brokers; seasonal demand peaks at Margazhi, Thiruvaadipooram and Deepavali; apprenticeship, mechanization and FSSAI regulation.",
        "summary_ta": "பால்கோவா விநியோகச் சங்கிலி: கோனார் (இடையர், யாதவர்) மேய்ப்போரும் ஒன்று முதல் ஐந்து கறவை மாடுகள், எருமைகள் வைத்திருக்கும் சிறு விவசாயிகளும்; ஆவின், விருதுநகர் மாவட்ட ஒன்றியத்தின் கீழ் இயங்கும் ஸ்ரீவில்லிபுத்தூர் பால் உற்பத்தியாளர் கூட்டுறவுச் சங்கம், கொழுப்பு மற்றும் கொழுப்பல்லாத திடப்பொருள் சோதனை, புவிசார் குறியீடு விண்ணப்பம்; ரத வீதி குடும்பக் கடைகள், கோவா மாஸ்டர்; பேருந்து, ரயில் விற்பனையாளர்கள், திருமண மொத்த ஆர்டர்கள்.",
        "sources": [
            "Geographical Indications Registry, Srivilliputtur Palkova GI Application (2019)",
            "Aavin and Virudhunagar District Cooperative Milk Producers' Union Records",
            "Oral Testimony of Shop Owners and Konar Milk Producers"
        ],
        "file": "institution-srivilliputhur-traditional-dairy-pastoralists-cooperatives-and-sweetmeat-mandis.md",
    },
    {
        "slug": "place-srivilliputhur-ancient-pandya-palkova-haven",
        "category": "place",
        "name_en": "Srivilliputhur: Ancient Pandya Temple Town and Palkova Haven",
        "name_ta": "ஸ்ரீவில்லிபுத்தூர்: பண்டைய பாண்டிய நாட்டுக் கோயில் நகரமும் பால்கோவாவின் உறைவிடமும்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Srivilliputhur (Srivilliputtur, Villiputtur), lat 9.51 lng 77.63, a temple town in Virudhunagar district 75 km south-west of Madurai and 12 km north of Rajapalayam at the foot of the Western Ghats, named after the hunter Villi; the Andal temple Divya Desam with the 59 m Vatapatrasayee rajagopuram that is the Tamil Nadu state emblem, birthplace of Periyalvar and Andal, the Nandavanam tulasi garden and the great Thiruvaadipooram car; a Pandya heartland town on the Madurai-Sengottai road and railway with Nayaka patronage, gateway to the Grizzled Giant Squirrel Sanctuary and Shenbagathoppu, and home of GI-tagged Srivilliputtur Palkova sold on its car streets.",
        "summary_ta": "ஸ்ரீவில்லிபுத்தூர் (அட்சரேகை 9.51, தீர்க்கரேகை 77.63), விருதுநகர் மாவட்டத்தில் மதுரைக்குத் தென்மேற்கே 75 கி.மீ., ராஜபாளையத்திற்கு வடக்கே 12 கி.மீ. தொலைவில் மேற்குத் தொடர்ச்சி மலையடிவாரத்தில் உள்ள கோயில் நகரம்; வில்லி எனும் வேடன் பெயர் தாங்கியது; தமிழ்நாடு அரசு முத்திரையாக உள்ள வடபத்ரசாயி ராஜகோபுரம், ஆண்டாள் கோயில், பெரியாழ்வார் மற்றும் ஆண்டாள் அவதாரத் தலம், நந்தவனம், ஆடிப்பூரத் தேர்; புவிசார் குறியீடு பெற்ற பால்கோவாவின் ஊர்.",
        "sources": [
            "Virudhunagar District Gazetteer",
            "Srivilliputhur Temple Sthala Purana and HR&CE Records",
            "Geographical Indications Registry, Srivilliputtur Palkova (2019)"
        ],
        "file": "place-srivilliputhur-ancient-pandya-palkova-haven.md",
    },
    {
        "slug": "text-sangam-mullai-pastoral-corpus-and-bhakti-hymns-on-milk-reduction-and-confections",
        "category": "text",
        "name_en": "Sangam Mullai Pastoral Corpus & Bhakti Hymns on Milk, Butter, Reduction and Confections",
        "name_ta": "முல்லைத் திணைச் சங்க இலக்கியமும் பக்திப் பாசுரங்களும்: பால், தயிர், வெண்ணெய், பால் சுண்டுதல் மற்றும் இனிப்புகள்",
        "era": "Sangam Era to Bhakti Era",
        "year_start": -300,
        "year_end": 900,
        "thinai": "Mullai",
        "summary_en": "Text node on the Tamil literary record of pastoral dairying: the Tolkappiyam Mullai frame of Maayon, the rainy season, patient waiting and the aayar and aaychiyar with their milk, curd and ghee; Napputhanar's Mullaippattu with crying calves, the Kalithokai Mullaikkali bull-embracing and buttermilk-selling cowherd girls, the Kuruntokai 167 bride kneading thick curd, and Perumpanarruppadai churning; then Periyalvar Thirumozhi on child Krishna stealing butter from uri pots in Aayarpadi, and Andal's Thiruppavai and Nachiyar Thirumozhi, read as the cultural ancestry of milk boiling, butter, ghee and milk-rice sweets behind palkova, with cautions on anachronism.",
        "summary_ta": "தமிழ் இலக்கியத்தில் முல்லை மேய்ச்சல் பால்வளம்: தொல்காப்பிய முல்லைத் திணையில் மாயோன், கார்காலம், இருத்தல், ஆயர், ஆய்ச்சியர், பால், தயிர், நெய்; நப்பூதனாரின் முல்லைப்பாட்டு, கலித்தொகை முல்லைக்கலியின் ஏறு தழுவுதல், மோர் விற்கும் ஆய்ச்சியர், குறுந்தொகை 167-இல் 'முளி தயிர் பிசைந்த காந்தள் மெல் விரல்'; பெரியாழ்வார் திருமொழியில் உறியில் வெண்ணெய் திருடும் கண்ணன்; ஆண்டாளின் திருப்பாவை, நாச்சியார் திருமொழி.",
        "sources": [
            "Tolkappiyam Porulathikaram with Ilampuranar Commentary",
            "Pathuppattu (Mullaippattu, Perumpanarruppadai), ed. U. V. Swaminatha Iyer",
            "Kalithokai Mullaikkali; Kuruntokai 167; Nalayira Divya Prabandham"
        ],
        "file": "text-sangam-mullai-pastoral-corpus-and-bhakti-hymns-on-milk-reduction-and-confections.md",
    },
]

T1 = "technology-high-fat-buffalo-milk-reduction-and-open-hearth-woodfire-simmering"
T2 = "technology-continuous-brass-kadai-scraping-and-granular-sugar-crystallization"
A1 = "artifact-srivilliputhur-granular-caramelized-palkova-and-butter-sheened-confections"
A2 = "artifact-thick-heavy-bottomed-brass-vanali-pans-and-flat-iron-scraping-thuzhavis"
C1 = "concept-maillard-reaction-lactose-caramelization-and-fat-globule-coalescence-thermodynamics"
C2 = "concept-srivilliputhur-western-ghats-rainshadow-pastoral-dairy-terroir"
C3 = "concept-andal-nachiyar-thirumozhi-dairy-offerings-and-temple-prasadam-culinary-lore"
I1 = "institution-srivilliputhur-traditional-dairy-pastoralists-cooperatives-and-sweetmeat-mandis"
P1 = "place-srivilliputhur-ancient-pandya-palkova-haven"
X1 = "text-sangam-mullai-pastoral-corpus-and-bhakti-hymns-on-milk-reduction-and-confections"

# (source, relation, target, layer, era, description, evidence)
EDGES = [
    (T1, "precedes", T2, "material_culture", "Modern Era",
     "Milk reduced to the thick basundi stage on the woodfire passes to continuous scraping and late sugar addition", "Field Documentation"),
    (T1, "produces", A1, "material_culture", "Modern Era",
     "Open-hearth reduction of high-fat milk yields the base mass and yield of palkova", "Field Documentation"),
    (T2, "produces", A1, "material_culture", "Modern Era",
     "Scraping, late fine sugar and pan-leaving end point give the granular caramel-tan butter-sheened kova", "Field Documentation"),
    (T1, "uses", A2, "material_culture", "Modern Era",
     "Reduction takes place in a thick brass vaanali set on a clay aduppu hearth", "Ethnographic Survey"),
    (T2, "uses", A2, "material_culture", "Modern Era",
     "The flat iron thuzhavi scrapes the brass pan bottom for 40-60 minutes", "Ethnographic Survey"),
    (C1, "explains", T1, "knowledge", "Modern Era",
     "Evaporation thermodynamics and viscosity rise explain fire staging and the switch to scraping", "Dairy Science Literature"),
    (C1, "explains", T2, "knowledge", "Modern Era",
     "Pan-film Maillard browning and sucrose-lactose supersaturation explain scraping and late sugar", "Dairy Science Literature"),
    (C1, "explains", A1, "knowledge", "Modern Era",
     "Melanoidins, lactones, free-fat coalescence and crystal grain account for colour, flavour, sheen and texture", "Dairy Science Literature"),
    (C1, "explains", A2, "knowledge", "Modern Era",
     "Brass conductivity and thermal mass buffer wood-fire heat flux and limit scorching", "Engineering Data"),
    (C2, "shapes", T1, "ecology", "Holocene to Modern Era",
     "Foothill fodder, buffalo herds and orchard firewood supply fresh high-fat milk and hearth fuel", "District Gazetteer"),
    (C2, "shapes", I1, "ecology", "Modern Era",
     "Seasonal milk flush after the north-east monsoon structures cooperative supply and shop demand", "Dairy Department Records"),
    (C2, "located_in", P1, "geography", "Holocene to Modern Era",
     "The rainshadow Mullai pasture belt surrounds Srivilliputhur below the Ghats", "District Gazetteer"),
    (I1, "located_in", P1, "geography", "Modern Era",
     "The milk cooperative and car-street palkova shops operate in Srivilliputhur", "Field Documentation"),
    (I1, "organizes", T1, "economy", "Modern Era",
     "Cooperative collection and fat-SNF testing supply same-morning milk to the hearths", "Cooperative Records"),
    (I1, "trades", A1, "economy", "Modern Era",
     "Shops, the cooperative and travelling vendors sell GI-tagged palkova by weight and in gift boxes", "GI Registry"),
    (C3, "contextualizes", A1, "religion", "Bhakti Era to Modern Era",
     "Andal's milk-and-ghee devotional idiom and pilgrim traffic frame palkova as the temple-town gift sweet", "Temple Records"),
    (C3, "contextualizes", I1, "religion", "Modern Era",
     "Margazhi, Koodaravalli and Thiruvaadipooram set the festival demand peaks of the sweet trade", "Temple Records"),
    (C3, "associated_with", P1, "religion", "Bhakti Era to Modern Era",
     "Andal and Periyalvar were born at Srivilliputhur and the Andal temple stands at its centre", "Sthala Purana"),
    (C3, "associated_with", "char-andal", "religion", "Bhakti Era",
     "The Nachiyar Thirumozhi vow of butter and akkaravadisil is Andal's", "Nalayira Divya Prabandham"),
    (X1, "documents", C3, "literary", "Bhakti Era",
     "Thiruppavai 12 and 27 and Nachiyar Thirumozhi 9.6 record the buffalo, ghee-rich milk-rice and the butter vow", "Literary Analysis"),
    (X1, "documents", C2, "literary", "Sangam Era",
     "Tolkappiyam and Mullai poems define the pastoral thinai of cowherds, milk and the rainy season", "Literary Analysis"),
    (X1, "associated_with", P1, "literary", "Bhakti Era",
     "Periyalvar and Andal composed their dairy-saturated hymns at Srivilliputhur", "Literary Analysis"),
    (X1, "associated_with", "text-sangam-perumpanarruppadai-and-porunararruppadai-verses-on-churning-and-aychiyar-dairy", "literary", "Sangam Era",
     "Perumpanarruppadai churning and aaychiyar dairywomen extend the Mullai dairy corpus", "Literary Analysis"),
    (T1, "associated_with", "technology-slow-pot-nei-kaachuthal-drumstick-leaf-tempering-and-ghee-clarification-technology", "material_culture", "Modern Era",
     "Both crafts transform milk fat by open-fire heating; overcooked palkova releases ghee", "Comparative Analysis"),
    (P1, "associated_with", "place-rajapalayam-ancient-pandya-nelli-haven", "geography", "Modern Era",
     "Rajapalayam lies 12 km south of Srivilliputhur on the same Ghats foothill belt", "District Gazetteer"),
    (P1, "associated_with", "place-thirukkovilur-ancient-mullai-dairy-and-ghee-haven", "geography", "Modern Era",
     "Both are Mullai dairy towns of Tamil Nadu known for milk-fat products", "Comparative Analysis"),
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
                 "batch": 77, "corpus": 2}
        if d["category"] == "place":
            props.update({"lat": 8.5700, "lng": 78.1300,
                          "region": "Neithal, Gulf of Mannar / Tamirabarani Estuary, Thoothukudi District"})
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
