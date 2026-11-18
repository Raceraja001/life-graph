#!/usr/bin/env python3
"""
Harvester: Batch 78 Corpus 1 - Ancient Tamil Tirunelveli Fermented Wheat Milk (Gothumai Paal)
Halwa, Copper Cauldron (Uruli) Simmering & Pure Cow Ghee Reduction.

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
        "slug": "technology-whole-wheat-steeping-lactic-fermentation-and-milk-extraction",
        "category": "technology",
        "name_en": "Tirunelveli Whole Wheat Steeping, Lactic Fermentation & Wheat Milk (Gothumai Paal) Extraction",
        "name_ta": "திருநெல்வேலி முழு கோதுமை ஊறவைத்தல், புளிக்க வைத்தல் மற்றும் கோதுமைப் பால் எடுக்கும் முறை",
        "era": "Colonial Era to Modern Era",
        "year_start": 1800,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "First phase of Tirunelveli halwa making: whole hard samba godhumai (emmer, khapli) or bread wheat kernels, never flour, washed and steeped 8-24 hours or longer in Tamirabarani water until they crush under the fingernail; wet-milled slowly on a granite aattukkal stone grinder into a coarse slurry; squeezed through muslin cloth two or three times to extract white starch milk (gothumai paal) from bran and gluten; then settled and soured 12-24 hours by wild lactic acid bacteria to pH 4-5, with the sour top water decanted, giving clean white starch for the copper uruli.",
        "summary_ta": "திருநெல்வேலி அல்வாவின் முதல் கட்டம்: மாவு அல்லாத முழு சம்பா கோதுமையைக் கழுவி, தாமிரபரணி நீரில் 8-24 மணி நேரம் அல்லது அதற்கு மேல் ஊறவைத்து, கருங்கல் ஆட்டுக்கல்லில் மெதுவாக அரைத்து, மல் துணியில் இரண்டு மூன்று முறை பிழிந்து வெண்மையான கோதுமைப் பால் எடுத்து, தவிடு, பசையை நீக்கி, 12-24 மணி நேரம் புளிக்க வைத்து, மேலே தெளிந்த புளித்த நீரை வடித்து, அடியில் படிந்த மாவுச்சத்தை உருளிக்குத் தயார் செய்தல்.",
        "sources": [
            "Oral Testimony of Tirunelveli Halwa Masters",
            "H. R. Pate, Madras District Gazetteers: Tinnevelly (1917)",
            "K. T. Achaya, Indian Food: A Historical Companion (1994)"
        ],
        "file": "technology-whole-wheat-steeping-lactic-fermentation-and-milk-extraction.md",
    },
    {
        "slug": "technology-thick-copper-uruli-woodfire-stirring-and-pure-ghee-caramelization",
        "category": "technology",
        "name_en": "Tirunelveli Thick Copper Uruli Woodfire Stirring & Pure Cow Ghee Caramelization",
        "name_ta": "திருநெல்வேலி கனத்த செப்பு உருளியில் விறகுத் தீயில் கிண்டுதல் மற்றும் சுத்தமான பசு நெய் சேர்த்துக் கருமிய வைக்கும் முறை",
        "era": "Colonial Era to Modern Era",
        "year_start": 1800,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Second phase of Tirunelveli halwa, alva kindudhal: the settled wheat milk cooked with 2.5-4 kg cane sugar and 0.75-1.5 kg pure cow ghee per kg wheat in a tinned thick copper uruli over a tamarind and karuvelam wood-ember aduppu for two to four hours of continuous stirring with a long wooden thuzhavi; dark caramel water burnt separately for the amber colour; starch gelatinizing and turning translucent, ghee beaten in ladle by ladle, reduction and Maillard browning, until the mass leaves the pan as a glossy ball and ghee oozes out (nei kakkum), then served hot.",
        "summary_ta": "திருநெல்வேலி அல்வாவின் இரண்டாம் கட்டம், அல்வா கிண்டுதல்: ஈயம் பூசிய கனத்த செப்பு உருளியில் புளி, கருவேல விறகுக் கனலில், கோதுமைப் பாலுடன் சீனி, தனியாகக் கருக்கிய சர்க்கரைப் பாகு, சுத்தமான பசு நெய்யைச் சிறிது சிறிதாகச் சேர்த்து, நீண்ட மரத் துழாவியால் இரண்டு முதல் நான்கு மணி நேரம் இடைவிடாது கிண்டி, கண்ணாடி போல் ஒளி ஊடுருவும் பொன்னிறமாகி, உருளியை விட்டு உருண்டு வந்து நெய் கக்கும் பதத்தில் இறக்குதல்.",
        "sources": [
            "Oral Testimony of Tirunelveli Halwa Masters",
            "K. T. Achaya, Indian Food: A Historical Companion (1994)",
            "Food Science Literature on Starch Gelatinization in Sugar Systems"
        ],
        "file": "technology-thick-copper-uruli-woodfire-stirring-and-pure-ghee-caramelization.md",
    },
    {
        "slug": "artifact-translucent-amber-ghee-glossed-tirunelveli-halwa-and-leaf-wraps",
        "category": "artifact",
        "name_en": "Translucent Amber Ghee-Glossed Tirunelveli Halwa & Leaf Wraps",
        "name_ta": "ஒளி ஊடுருவும் பொன்னிற நெய் மினுமினுப்புடைய திருநெல்வேலி அல்வா மற்றும் இலைப் பொட்டலங்கள்",
        "era": "Colonial Era to Modern Era",
        "year_start": 1800,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "The finished Tirunelveli (Nellai) halwa: a soft, glassy, translucent deep-amber wheat confection with an elastic jelly-like chew and a wet cow-ghee gloss, about 15-20% moisture, 15-25% fat and 50-65% sugar, served hot by weight on a square of banana leaf, dried palm leaf or areca sheath, or packed in palm-leaf baskets, butter paper and boxes as the classic gift; compared with Karachi cornflour, Kozhikode, Kasi and atta halwas; with authenticity markers of translucency, cow-ghee aroma, elastic pull and no starch streaks, and the proverb Tirunelveli-kku alvaa kodukkiradhaa.",
        "summary_ta": "திருநெல்வேலி (நெல்லை) அல்வா: மென்மையான, கண்ணாடி போல் ஒளி ஊடுருவும், அடர் பொன்னிற, ஜெல்லி போன்ற இழுவைத் தன்மையும் பசு நெய்ப் பளபளப்பும் உடைய கோதுமை இனிப்பு; வாழை இலை, பனை ஓலை, பாக்கு மட்டையில் சூடாக எடைக்குப் பரிமாறப்படுவது; ஓலைக் கொட்டான், பெட்டிகளில் அன்பளிப்பு; கராச்சி, கோழிக்கோடு, காசி அல்வாக்களுடன் ஒப்பீடு; 'திருநெல்வேலிக்கு அல்வா கொடுக்கிறதா?' பழமொழி.",
        "sources": [
            "Oral Testimony of Tirunelveli Shopkeepers and Customers",
            "K. T. Achaya, Indian Food: A Historical Companion (1994)",
            "Tamil Press Features on Iruttukadai and Tirunelveli Halwa"
        ],
        "file": "artifact-translucent-amber-ghee-glossed-tirunelveli-halwa-and-leaf-wraps.md",
    },
    {
        "slug": "artifact-heavy-copper-uruli-cauldrons-and-long-wooden-stirring-thuzhavis",
        "category": "artifact",
        "name_en": "Heavy Copper Uruli Cauldrons & Long Wooden Stirring Thuzhavis",
        "name_ta": "கனத்த செப்பு உருளிகள் மற்றும் நீண்ட மரத் துழாவிகள்",
        "era": "Medieval Era to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "The tools of Tirunelveli halwa: wide shallow round-bowled copper urulis 45-120 cm across with 3-6 mm walls, thick rolled rims and ring handles, weighing 10-60 kg, chosen because copper conducts heat (about 390-400 W/m.K) far better than iron or brass and spreads wood-ember heat evenly; tinned inside by itinerant kalaiyar tinsmiths with navacharam flux every few months against the sour milk; hand-raised by kannar coppersmiths; and long 1-1.8 m flat-bladed tamarind, teak or jackfruit wood thuzhavi paddles that do not scratch the tin, seasoned with ghee and inherited by the shop.",
        "summary_ta": "திருநெல்வேலி அல்வாவின் கருவிகள்: 45-120 செ.மீ. அகலமும், கனத்த சுவரும், வளையக் கைப்பிடிகளும் உடைய, வெப்பத்தைச் சீராகப் பரப்பும் செப்பு உருளிகள்; நவச்சாரம் கொண்டு கலையர் உட்புறம் ஈயம் பூசுதல்; கன்னார் செம்புக் கொல்லர் அடித்து உருவாக்குதல்; ஈயத்தைக் கீறாத, நெய்யில் ஊறிய, 1-1.8 மீ. நீளமுள்ள புளி, தேக்கு, பலா மரத் துழாவிகள்; தலைமுறை தலைமுறையாகக் கடையின் சொத்தாகக் காக்கப்படுவது.",
        "sources": [
            "Field Documentation of Tirunelveli Halwa Kitchens",
            "Oral Testimony of Kalaiyar Tinsmiths and Kannar Coppersmiths",
            "Engineering Tables of Metal Thermal Conductivity"
        ],
        "file": "artifact-heavy-copper-uruli-cauldrons-and-long-wooden-stirring-thuzhavis.md",
    },
    {
        "slug": "concept-amylose-retrogradation-gelatinization-kinetics-and-lipid-sugar-emulsification",
        "category": "concept",
        "name_en": "Amylose Retrogradation, Gelatinization Kinetics & Lipid-Sugar Emulsification in Tirunelveli Halwa",
        "name_ta": "திருநெல்வேலி அல்வாவில் மாவுச்சத்து கூழாதல், அமைலோஸ் மீள்படிகமாதல் மற்றும் நெய்-சர்க்கரை பால்மமாதல் அறிவியல்",
        "era": "Modern Era",
        "year_start": 1900,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Food physics of halwa as a sugar-saturated starch gel with a dispersed fat phase: wheat A- and B-granule starch (25-28% amylose) gelatinizing at 52-65 C, raised 10-30 C by high sucrose lowering water activity; Arrhenius-like first-order gelatinization kinetics; translucency from refractive-index matching of hydrated starch and syrup; ghee emulsified by shear with V-type amylose-lipid inclusion complexes; nei kakkudhal ghee phase separation as end point; fast amylose and slow amylopectin retrogradation causing set and staling; sucrose inversion, caramelization and Maillard melanoidins; water activity 0.65-0.80.",
        "summary_ta": "அல்வாவின் உணவு அறிவியல்: கோதுமை மாவுச்சத்து (25-28% அமைலோஸ்) 52-65 °C-இல் கூழாதல், அதிகச் சர்க்கரையால் நீர்ச் செயல்பாடு குறைந்து அந்த வெப்பநிலை உயர்தல்; பாகு, மாவுச்சத்து ஒளிவிலகல் ஒத்திருப்பதால் கண்ணாடித் தன்மை; நெய் பால்மமாதல், அமைலோஸ்-கொழுப்புச் சேர்மங்கள்; நெய் கக்கும் பதம்; அமைலோஸ், அமைலோபெக்டின் மீள்படிகமாதலால் இறுகுதல்; சர்க்கரை மாற்றம், கருமிதல், மெய்லார்டு வினை.",
        "sources": [
            "Food Chemistry Literature on Wheat Starch Gelatinization and Retrogradation",
            "Literature on Amylose-Lipid Inclusion Complexes",
            "Literature on Sucrose Caramelization and Maillard Reactions"
        ],
        "file": "concept-amylose-retrogradation-gelatinization-kinetics-and-lipid-sugar-emulsification.md",
    },
    {
        "slug": "concept-tirunelveli-tamirabarani-water-mineral-composition-and-fermentation-terroir",
        "category": "concept",
        "name_en": "Tirunelveli Tamirabarani Water Mineral Composition & Halwa Fermentation Terroir",
        "name_ta": "திருநெல்வேலி தாமிரபரணி நீரின் கனிமத் தன்மை மற்றும் அல்வா புளிப்புச் சூழல்",
        "era": "Holocene to Modern Era",
        "year_start": -1000,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "The makers' claim that only Tamirabarani thanni makes true halwa, examined: the perennial Tan Porunai rising on Pothigai (Agasthyamalai), falling at Papanasam and flowing past Tirunelveli-Palayamkottai to the Gulf of Mannar over granite, gneiss and charnockite, giving soft low-mineral water (TDS about 50-200 mg/L, hardness 20-100 mg/L, pH 6.8-7.8); plausible effects of low calcium and magnesium on starch swelling, gel clarity and steady lactic fermentation; the popular copper-colour etymology; hot humid climate setting soaking and souring times; with wheat, cow ghee, firewood and sugar supply and skill as wider terroir.",
        "summary_ta": "'தாமிரபரணி தண்ணீரால்தான் உண்மையான அல்வா' என்ற நம்பிக்கை: பொதிகை மலையில் தோன்றி பாபநாசம் வழியாக நெல்லை, பாளையங்கோட்டையைக் கடந்து மன்னார் வளைகுடாவில் கலக்கும் தண் பொருநை; கருங்கல் பாறைகளில் ஓடுவதால் குறைந்த கனிம, மென்மையான நீர்; கால்சியம், மெக்னீசியம் குறைவு மாவுச்சத்து ஊறுதல், தெளிவு, புளித்தலைப் பாதிக்கும் விதம்; வெப்பமான காலநிலை; கோதுமை, பசு நெய், விறகு, சர்க்கரை வரத்து.",
        "sources": [
            "Water Quality Surveys of the Tamirabarani River",
            "H. R. Pate, Madras District Gazetteers: Tinnevelly (1917)",
            "R. Caldwell, A History of Tinnevelly (1881)"
        ],
        "file": "concept-tirunelveli-tamirabarani-water-mineral-composition-and-fermentation-terroir.md",
    },
    {
        "slug": "concept-maratha-rajput-culinary-migration-and-iruttukadai-evening-bazaar-lore",
        "category": "concept",
        "name_en": "Maratha-Rajput Culinary Migration & Iruttukadai Evening Bazaar Lore",
        "name_ta": "மராத்திய-ராஜபுத்திர சமையல் குடிபெயர்வு மற்றும் இருட்டுக்கடை மாலைச் சந்தை மரபுக் கதைகள்",
        "era": "Maratha and Colonial Era to Modern Era",
        "year_start": 1700,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Halwa as a migrant sweet: the word alvaa from Arabic halwa via Persian; oral traditions of a 19th-century Chokkampatti zamindar bringing a Rajput cook from Kasi whose Singh descendants became Tirunelveli's halwa makers, Lala sweet-shop families from the north, and a possible Thanjavur Maratha route; and the legend of Iruttukadai, the dark shop opposite the Nellaiappar temple, founded around 1900, opening only around 5 pm under a single dim bulb with no signboard until sold out, serving hot halwa on a leaf to queues of evening worshippers, whose owner Hari Singh died in June 2020; with the car-street bazaar, Aani car festival and proverbs.",
        "summary_ta": "குடிபெயர்ந்து வந்த இனிப்பு அல்வா: அரபு 'ஹல்வா' சொல்; காசியிலிருந்து ராஜபுத்திரச் சமையல்காரரை அழைத்து வந்த சொக்கம்பட்டி ஜமீன்தார் கதை, சிங் குடும்பங்கள், லாலா கடைகள், தஞ்சை மராத்தியர் வழி; நெல்லையப்பர் கோயில் எதிரே, மாலை ஐந்து மணிக்குத் திறந்து, ஒற்றை மங்கிய விளக்கில், பெயர்ப்பலகை இல்லாமல், விற்றுத் தீரும் வரை இலையில் சூடான அல்வா தரும் இருட்டுக்கடை; ரத வீதிச் சந்தை, ஆனித் தேரோட்டம்.",
        "sources": [
            "K. T. Achaya, A Historical Dictionary of Indian Food (1998)",
            "Tamil Press Features on Iruttukadai",
            "Oral Testimony of Tirunelveli Halwa Families"
        ],
        "file": "concept-maratha-rajput-culinary-migration-and-iruttukadai-evening-bazaar-lore.md",
    },
    {
        "slug": "institution-tirunelveli-traditional-halwa-bakers-guilds-and-porunai-sweetmeat-mandis",
        "category": "institution",
        "name_en": "Tirunelveli Traditional Halwa Makers' Guilds & Porunai Sweetmeat Mandis",
        "name_ta": "திருநெல்வேலி பாரம்பரிய அல்வா தயாரிப்பாளர் குழுமங்கள் மற்றும் பொருநை இனிப்புச் சந்தைகள்",
        "era": "Colonial Era to Modern Era",
        "year_start": 1850,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "The organization of Tirunelveli's halwa trade: hereditary family shops with owner-masters, shift stirrers and milk hands in Tirunelveli Town around the Nellaiappar temple car streets and in Tirunelveli Junction and Palayamkottai (Shanthi Sweets and newer brands); fixed daily production sold out each evening, no advertising, inherited urulis; wheat, sugar, cow ghee (Aavin cooperative and ghee merchants), firewood, copper and leaf markets; sales to pilgrims, train travellers, festival and migrant gift demand and couriers; traders' associations, FSSAI adulteration checks, GI protection efforts and labour shortages driving mechanization.",
        "summary_ta": "திருநெல்வேலி அல்வா வணிக அமைப்பு: நெல்லையப்பர் கோயில் ரத வீதிகள், சந்திப்பு, பாளையங்கோட்டையில் உள்ள பரம்பரைக் குடும்பக் கடைகள்; முதலாளி மேஸ்திரி, கிண்டுபவர், அரைப்பவர்; தினமும் அளவான உற்பத்தி, விளம்பரம் இல்லாமை; கோதுமை, சீனி, ஆவின் பசு நெய், விறகு, செப்பு, இலைச் சந்தைகள்; பக்தர்கள், ரயில் பயணிகள், திருவிழா, அன்பளிப்பு விற்பனை; வணிகர் சங்கங்கள், கலப்படச் சோதனை, புவிசார் குறியீட்டு முயற்சிகள்.",
        "sources": [
            "Field Documentation of Tirunelveli Sweet Shops",
            "Tamil Press Reports on the Tirunelveli Halwa Trade",
            "Aavin Tirunelveli Cooperative Records"
        ],
        "file": "institution-tirunelveli-traditional-halwa-bakers-guilds-and-porunai-sweetmeat-mandis.md",
    },
    {
        "slug": "place-tirunelveli-ancient-porunai-halwa-haven",
        "category": "place",
        "name_en": "Tirunelveli: Ancient Porunai Halwa Haven",
        "name_ta": "திருநெல்வேலி: பழம் பொருநைக் கரை அல்வா நகரம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Tirunelveli (Nellai, colonial Tinnevelly) at lat 8.73 lng 77.70 on the west bank of the Tamirabarani facing twin town Palayamkottai, in a Marutham paddy plain; named from thiru-nel-veli, the sacred paddy hedge of the Vedasarma legend; centred on the Nellaiappar-Kanthimathi twin temple sung in Sambandar's Tevaram, with the Aani car festival; near Adichanallur and Sivakalai Iron Age sites; Pandya, Nayak, poligar and British (district 1790) history; railway junction and the Tamil world's halwa capital.",
        "summary_ta": "தாமிரபரணியின் மேற்குக் கரையில், பாளையங்கோட்டைக்கு எதிரே, மருத நில வயல்களிடையே உள்ள திருநெல்வேலி (நெல்லை); வேதசர்மாவின் நெல்லுக்கு இறைவன் வேலியிட்ட கதையால் வந்த பெயர்; சம்பந்தர் தேவாரம் பாடிய நெல்லையப்பர்-காந்திமதி கோயில், ஆனித் தேரோட்டம்; ஆதிச்சநல்லூர், சிவகளை அருகே; பாண்டியர், நாயக்கர், பாளையக்காரர், ஆங்கிலேயர் வரலாறு; அல்வாவின் தலைநகரம்.",
        "sources": [
            "H. R. Pate, Madras District Gazetteers: Tinnevelly (1917)",
            "R. Caldwell, A History of Tinnevelly (1881)",
            "Tevaram of Thirugnana Sambandar"
        ],
        "file": "place-tirunelveli-ancient-porunai-halwa-haven.md",
    },
    {
        "slug": "text-regional-ballads-and-culinary-chronicles-on-porunai-wheat-milk-confections",
        "category": "text",
        "name_en": "Regional Ballads & Culinary Chronicles on Porunai Wheat Milk Confections",
        "name_ta": "பொருநைக் கோதுமைப் பால் இனிப்புகள் பற்றிய வட்டார நாட்டுப்புறப் பாடல்களும் சமையல் வரலாற்றுப் பதிவுகளும்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Text node on the record around Tirunelveli halwa, with the caution that no classical or medieval Tamil text mentions halwa: classical Tan Porunai river praise, Sambandar's Tevaram and the sthala purana; Mukkoodal Pallu and Thirukutrala Kuravanji for the agrarian world; Caldwell's History of Tinnevelly and Pate's gazetteer; K. T. Achaya's food histories and press features on Iruttukadai; and folk proverbs, vendor cries of Nellai alvaa soodaana alvaa, Nellai cheemai wedding songs and Tamil cinema, read as a two-stage history of an ancient river civilization and a modern migrant sweet.",
        "summary_ta": "திருநெல்வேலி அல்வா பற்றிய பதிவுகள் (சங்க, இடைக்கால நூல்களில் அல்வா இல்லை என்ற எச்சரிக்கையுடன்): தண் பொருநைப் புகழ், சம்பந்தர் தேவாரம், தல புராணம்; முக்கூடற் பள்ளு, திருக்குற்றாலக் குறவஞ்சி; கால்டுவெல், பேட் நூல்கள்; அச்சயாவின் உணவு வரலாறு, இருட்டுக்கடை பத்திரிகைச் செய்திகள்; பழமொழிகள், 'நெல்லை அல்வா, சூடான அல்வா' விற்பனைக் கூவல், நெல்லைச் சீமைத் திருமணப் பாடல்கள், தமிழ்த் திரைப்படங்கள்.",
        "sources": [
            "Tevaram of Thirugnana Sambandar",
            "Mukkoodal Pallu; Thirukutrala Kuravanji",
            "R. Caldwell, A History of Tinnevelly (1881)"
        ],
        "file": "text-regional-ballads-and-culinary-chronicles-on-porunai-wheat-milk-confections.md",
    },
]

T1 = "technology-whole-wheat-steeping-lactic-fermentation-and-milk-extraction"
T2 = "technology-thick-copper-uruli-woodfire-stirring-and-pure-ghee-caramelization"
A1 = "artifact-translucent-amber-ghee-glossed-tirunelveli-halwa-and-leaf-wraps"
A2 = "artifact-heavy-copper-uruli-cauldrons-and-long-wooden-stirring-thuzhavis"
C1 = "concept-amylose-retrogradation-gelatinization-kinetics-and-lipid-sugar-emulsification"
C2 = "concept-tirunelveli-tamirabarani-water-mineral-composition-and-fermentation-terroir"
C3 = "concept-maratha-rajput-culinary-migration-and-iruttukadai-evening-bazaar-lore"
I1 = "institution-tirunelveli-traditional-halwa-bakers-guilds-and-porunai-sweetmeat-mandis"
P1 = "place-tirunelveli-ancient-porunai-halwa-haven"
X1 = "text-regional-ballads-and-culinary-chronicles-on-porunai-wheat-milk-confections"

# (source, relation, target, layer, era, description, evidence)
EDGES = [
    (T1, "precedes", T2, "material_culture", "Modern Era",
     "Settled, decanted wheat starch milk goes into the copper uruli for sugar and ghee cooking", "Field Documentation"),
    (T1, "produces", A1, "material_culture", "Modern Era",
     "Fermented whole-wheat milk gives the halwa its clarity and elastic chew", "Field Documentation"),
    (T2, "produces", A1, "material_culture", "Modern Era",
     "Uruli stirring with caramel and cow ghee yields the translucent amber ghee-glossed halwa", "Field Documentation"),
    (T2, "uses", A2, "material_culture", "Modern Era",
     "Halwa is stirred for hours in a tinned copper uruli with a long wooden thuzhavi", "Ethnographic Survey"),
    (C1, "explains", T1, "knowledge", "Modern Era",
     "Intact hydrated granules freed of gluten and bran are the precondition for clear gelatinization", "Food Science Literature"),
    (C1, "explains", T2, "knowledge", "Modern Era",
     "Sugar-delayed gelatinization, emulsification and ghee phase separation explain the stirring stages and end point", "Food Science Literature"),
    (C1, "explains", A1, "knowledge", "Modern Era",
     "Refractive-index matching, amylose-lipid complexes and retrogradation account for translucency, gloss, chew and staling", "Food Science Literature"),
    (C1, "explains", A2, "knowledge", "Modern Era",
     "Copper conductivity and thermal mass spread ember heat and prevent scorching of the sugar-starch paste", "Engineering Data"),
    (C2, "shapes", T1, "ecology", "Modern Era",
     "Soft low-mineral Tamirabarani water and warm climate set steeping, souring and starch hydration", "Water Quality Surveys"),
    (C2, "shapes", I1, "ecology", "Modern Era",
     "The river-water claim underpins the town's halwa reputation and trade identity", "Oral Testimony"),
    (C2, "located_in", P1, "geography", "Holocene to Modern Era",
     "The Tamirabarani flows between Tirunelveli Town and Palayamkottai", "District Gazetteer"),
    (I1, "located_in", P1, "geography", "Modern Era",
     "Halwa shops cluster on the Nellaiappar temple car streets and at Tirunelveli Junction", "Field Documentation"),
    (I1, "organizes", T2, "economy", "Modern Era",
     "Family shops employ masters and stirrers and fix the daily batch", "Field Documentation"),
    (I1, "trades", A1, "economy", "Modern Era",
     "Shops sell halwa hot by weight on leaf and in gift boxes to pilgrims and travellers", "Field Documentation"),
    (C3, "contextualizes", A1, "culture", "Colonial Era to Modern Era",
     "Halwa came south with Rajput, Lala and Deccani cooks and took root in Tirunelveli", "Food History"),
    (C3, "contextualizes", I1, "economy", "Modern Era",
     "Iruttukadai's evening-only, sold-out custom set the model of the old family shops", "Press Archives"),
    (C3, "associated_with", P1, "culture", "Modern Era",
     "Iruttukadai stands opposite the Nellaiappar temple in Tirunelveli Town", "Field Documentation"),
    (C3, "associated_with", "insc-nellaiyappar-maravarman", "religion", "Pandya Era",
     "The Nellaiappar temple whose evening bazaar hosts the halwa shops bears Pandya inscriptions", "Epigraphy"),
    (X1, "documents", C3, "literary", "Modern Era",
     "Press features, proverbs and food histories record the Iruttukadai and migration lore", "Literary Analysis"),
    (X1, "documents", C2, "literary", "Sangam Era to Modern Era",
     "Tan Porunai praise and modern water claims are recorded in the corpus", "Literary Analysis"),
    (X1, "associated_with", P1, "literary", "Bhakti Era to Modern Era",
     "Sambandar's Tevaram and the sthala purana celebrate Tirunelveli", "Literary Analysis"),
    (X1, "associated_with", "text-classical-tamil-corpus-and-sangam-verses-on-ulundham-kali-and-porunai-foodways", "literary", "Sangam Era",
     "Both corpora document foodways of the Porunai basin", "Literary Analysis"),
    (A2, "associated_with", "artifact-resonant-acoustic-ceremonial-uruli-and-kinnam-culinary-vessel", "material_culture", "Modern Era",
     "Both are wide metal urulis of Tamil cooking", "Comparative Analysis"),
    (T2, "associated_with", "technology-slow-pot-nei-kaachuthal-drumstick-leaf-tempering-and-ghee-clarification-technology", "material_culture", "Modern Era",
     "Pure cow ghee from the nei kaachuthal craft is the key fat of halwa", "Comparative Analysis"),
    (C1, "associated_with", "concept-maillard-reaction-lactose-caramelization-and-fat-globule-coalescence-thermodynamics", "knowledge", "Modern Era",
     "Both explain browning and fat behaviour in long-cooked Tamil temple-town sweets", "Comparative Analysis"),
    (C2, "associated_with", "concept-kallidaikurichi-porunai-riverine-microclimate-and-tambraparani-water-softness-terroir", "ecology", "Modern Era",
     "Both rest on the soft-water claim of the Tamirabarani", "Comparative Analysis"),
    (P1, "associated_with", "place-tirunelveli-ancient-thamirabarani-olaimchuvadi-manuscript-haven", "geography", "Modern Era",
     "Same city, documented for its palm-leaf manuscript heritage", "District Gazetteer"),
    (P1, "associated_with", "place-kallidaikurichi-ancient-porunai-appalam-haven", "geography", "Modern Era",
     "Kallidaikurichi lies upstream on the same river, famed for appalam", "District Gazetteer"),
    (P1, "associated_with", "concept-porunai-river-basin-megalithic-metallurgical-ecology", "archaeology", "Iron Age",
     "Adichanallur and Sivakalai Iron Age sites lie downstream of Tirunelveli", "Archaeological Survey"),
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
                 "batch": 78, "corpus": 1}
        if d["category"] == "place":
            props.update({"lat": 8.7300, "lng": 77.7000,
                          "region": "Marutham, Tamirabarani / Porunai Basin, Tirunelveli District"})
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
