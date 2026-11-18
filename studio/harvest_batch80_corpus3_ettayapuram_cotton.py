#!/usr/bin/env python3
"""
Harvester: Batch 80 Corpus 3 - Ancient Tamil Ettayapuram Black Cotton Soil Handloom Cotton Saree
Weaving, Natural Indigo Dyeing & Poligar Textile Mandis

The Markdown dossiers in moolam-chronicles/knowledge are canonical; this script reads them
(it does not rewrite them), upserts lore nodes, connects edges and embeds dual EN/TA RAG chunks.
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


LAT, LNG = 9.1500, 77.9900
LOCATION = "place-ettayapuram-ancient-pandya-cotton-weaving-haven"
BATCH = "batch80-corpus3"

ORAL = "Oral Testimony of Ettayapuram, Kovilpatti and Vilathikulam Devanga and Kaikkolar Handloom Weaving and Dyeing Families"
GAZETTEER = "Tinnevelly District Manuals and Gazetteers (A. J. Stuart 1876/1879; R. Caldwell 1881; H. R. Pate 1917)"
HANDLOOM = "Madras Department of Industries Handloom Reports, Fact-Finding Committee (Handloom and Mills) 1942 and Co-optex Cooperative Records"
DYE = "Natural Dye and Indigo Fermentation Vat Chemistry Literature (indican hydrolysis, alkaliphilic reducing bacteria, leuco-indigo, alizarin-alum chelation)"
COURT = "Ettayapuram Court Records: Mackenzie Kaifiyats, Sangita Sampradaya Pradarsini (Subbarama Dikshitar, Ettayapuram 1904) and Poligar War Correspondence"
BHARATI = "Subramania Bharathiyar's Collected Poems and Prose (Bharata Desam, Suyasarithai, Swadesamitran and India articles)"

DOSSIERS = [
    {
        "slug": "technology-karisal-medium-staple-cotton-warping-and-fermented-natural-indigo-dyeing",
        "category": "technology",
        "name_en": "Karisal Medium-Staple Cotton Warping & Fermented Natural Indigo Dyeing (Ettayapuram)",
        "name_ta": "எட்டயபுரம் கரிசல் பருத்தி நூல் பாவு போடுதலும் புளிக்கவைத்த இயற்கை அவுரி நீலச் சாயமிடுதலும்",
        "era": "Nayaka Era to Modern Era",
        "year_start": 1550,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "From boll to dyed warp at Ettayapuram: rainfed Tinnevelly karisal cottons Karunganni (Gossypium arboreum) and Uppam of 20-25 mm staple, Kovilpatti research station selections, roller gin and bow carding, rattai wheel spinning of hard-twisted warp, later Harvey and Madura mill yarn; street warping on iron rods with a thread cross, rice-starch kanji sizing with korai-root brushes and sun drying; avuri Indigofera tinctoria leaf steeping, beating and neelakkatti cakes; ground-sunk earthen neeli thazhi fermentation vats with lime, wood-ash lye or uvar mann soda, palm jaggery and tamarind seed, the coppery flower, yellow-green leuco liquor, and fifteen to thirty dips for near-black karu neelam; decline after synthetic indigo.",
        "summary_ta": "எட்டயபுரத்தில் பருத்திக் காயிலிருந்து சாயமிட்ட பாவு வரை: மானாவாரி கரிசல் கருங்கண்ணி, உப்பம் பருத்தி, கோவில்பட்டி ஆராய்ச்சி நிலையம், ஒட்டு, பஞ்சு வில், ராட்டையில் முறுக்கான பாவு நூல் நூற்றல், பின்னர் ஆலை நூல்; தெருவில் இரும்புக் கம்பிகளில் பாவு போடுதல், அரிசிக் கஞ்சி போட்டுக் கோரை வேர் குஞ்சத்தால் தேய்த்தல்; அவுரி இலையை ஊறவைத்து அடித்து நீலக்கட்டி செய்தல்; தரையில் புதைத்த மண் நீலித் தாழியில் சுண்ணாம்பு, சாம்பல் நீர், உவர் மண், கருப்பட்டி, புளியங்கொட்டை சேர்த்துப் புளிக்கவைத்தல்; செம்பு நிறப் பூ, மஞ்சள் பச்சை நீர், பதினைந்து முதல் முப்பது முறை முக்கிக் கரு நீலம்.",
        "sources": [ORAL, GAZETTEER, DYE],
    },
    {
        "slug": "technology-pit-loom-shuttle-tappet-shedding-and-solid-korvai-cotton-border-weaving",
        "category": "technology",
        "name_en": "Pit-Loom Shuttle & Treadle (Tappet) Shedding and Solid Korvai Cotton Border Weaving (Ettayapuram)",
        "name_ta": "எட்டயபுரம் குழித் தறியில் நாடா, மிதி கொண்டு பாவு பிரித்தல் மற்றும் தனிக் கரை கோர்வைப் பருத்திக் கரை நெசவு",
        "era": "Nayaka Era to Modern Era",
        "year_start": 1550,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Weaving on the Ettayapuram kuzhi thari pit loom: the pit keeps cotton yarn damp in dry karisal heat; shedding by heddle shafts tied to treadles in the pit, called tappet shedding to distinguish it from dobby and jacquard; plain, twill and nellu rice-grain weaves; picking by hand throw shuttle and by the fly shuttle with shuttle race and pickers promoted by Madras weaving schools; beating with a split-bamboo or steel reed in the batten; striped and kattam checked bodies and mundhi pallu; and the solid korvai border, separate red border warps with three shuttles per pick, wefts looped at each junction into a zigzag seam, solid colour in warp and weft, finished with gopuram temple-tower teeth.",
        "summary_ta": "எட்டயபுரம் குழித் தறியில் நெசவு: வறண்ட கரிசல் வெப்பத்தில் குழி பருத்தி நூலை ஈரமாக வைக்கிறது; குழியில் உள்ள மிதிகளுடன் கட்டிய விழுதுகளால் பாவு பிரித்தல்; சாதா, சாய்வு, நெல்லு நெசவு; கையால் எறியும் நாடா, பறக்கும் நாடா; மூங்கில் அல்லது இரும்பு அச்சால் அடித்தல்; வரி, கட்டம், முந்தி; தனிக் கரை கோர்வை: தனி சிவப்புக் கரைப் பாவு, ஒவ்வொரு ஊடைக்கும் மூன்று நாடாக்கள், சந்திப்பில் ஊடைகளைக் கோர்த்தல், கோபுரக் கரை.",
        "sources": [ORAL, HANDLOOM],
    },
    {
        "slug": "artifact-ettayapuram-deep-indigo-and-madder-striped-cotton-sarees-and-dhotis",
        "category": "artifact",
        "name_en": "Ettayapuram Deep-Indigo & Madder-Striped Cotton Sarees and Dhotis",
        "name_ta": "எட்டயபுரம் கரு நீல மற்றும் சாய வேர் சிவப்பு வரிப் பருத்திப் புடவைகளும் வேட்டிகளும்",
        "era": "Nayaka Era to Modern Era",
        "year_start": 1550,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "The finished Ettayapuram handloom cloths: nine-yard and six-yard pudavai sarees, vetti dhotis, thundu upper cloths and checked lungis; near-black karu neelam fermented indigo working sarees; madder red that in Tamil country came from chay root saaya ver (Oldenlandia umbellata) and Morinda manjanathi on myrobalan and alum; green, purple and iron black; varai stripes, pulli and periya kattam checks, red korvai borders with gopura teeth on indigo bodies; heavy 20s-40s count cloth judged by weight, and the korvai zigzag check; koorai wedding sarees, temple and court honour cloths, Swadeshi wear, Co-optex and natural-dye revival today.",
        "summary_ta": "எட்டயபுரம் கைத்தறித் துணிகள்: ஒன்பது கஜம், ஆறு கஜம் புடவைகள், வேட்டி, துண்டு, கட்டம் போட்ட கைலி; புளிக்கவைத்த அவுரியின் கரு நீல வேலைப் புடவைகள்; கடுக்காய், படிகாரத்துடன் சாய வேர், மஞ்சணத்தி சிவப்பு; பச்சை, ஊதா, கருப்பு; வரி, புள்ளிக் கட்டம், பெரிய கட்டம், நீல உடலில் கோபுரக் கரை கொண்ட சிவப்புக் கோர்வைக் கரை; கனமான துணி; கூறைப் புடவை, கோயில், அரண்மனை மரியாதைத் துணி, சுதேசி உடை.",
        "sources": [ORAL, HANDLOOM, DYE],
    },
    {
        "slug": "artifact-hardwood-pit-looms-earthen-dye-vats-and-reed-sizing-brushes",
        "category": "artifact",
        "name_en": "Hardwood Pit Looms, Earthen Dye Vats & Reed Sizing Brushes (Ettayapuram Weaver's Kit)",
        "name_ta": "எட்டயபுரம் நெசவாளர் கருவிகள்: கடின மரக் குழித் தறிகள், மண் சாயத் தாழிகள், கோரை வேர் கஞ்சிக் குஞ்சங்கள்",
        "era": "Nayaka Era to Modern Era",
        "year_start": 1550,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "The Ettayapuram weaving household's equipment: a brick-lined loom pit about 1 m deep with a frame of neem, babul karuvelam or palmyra; paavu urulai warp beam, cloth beam, achu heddle shafts with string heddles, mithi treadles, pulleys, split-bamboo or steel reed in the kaiyidi batten, fly-shuttle race and boxes, rosewood naadaa shuttles, virippan temple and lease rods, extra kai naadaa korvai shuttles; 100-200 litre unglazed neeli thazhi indigo pots sunk to the neck in a dye shed for steady 25-35 degree warmth, with lids, stirring paddle, coconut-shell ladle and lime pits; street warping rods and bobbin frame, kanji kunjam sizing brushes of reed, korai root and palmyra fibre, starch pots, rattai, winding wheel and swift.",
        "summary_ta": "எட்டயபுரம் நெசவு வீட்டின் கருவிகள்: செங்கல் கட்டிய ஒரு மீட்டர் ஆழத் தறிக் குழி, வேம்பு, கருவேலம், பனை மரச் சட்டம்; பாவு உருளை, துணி உருளை, விழுது, மிதி, கப்பி, அச்சு, கையிடி, பறக்கும் நாடாப் பெட்டி, நாடா, விரிப்பான், கோர்வைக்கான கை நாடாக்கள்; சாயக் கொட்டகையில் கழுத்து வரை தரையில் புதைத்த நீலித் தாழிகள், மூடி, கலக்கி, சிரட்டை அகப்பை, சுண்ணாம்புக் குழி; தெருப் பாவுக் கம்பிகள், கோரை வேர், பனை நார்க் கஞ்சிக் குஞ்சம், ராட்டை.",
        "sources": [ORAL, HANDLOOM],
    },
    {
        "slug": "concept-indigo-reduction-leuco-vat-chemistry-and-cotton-cellulose-dye-fixation",
        "category": "concept",
        "name_en": "Indigo Reduction, Leuco-Vat Chemistry & Cotton Cellulose Dye Fixation",
        "name_ta": "அவுரி நீல ஒடுக்கம், லியூக்கோ நீலத் தாழி வேதியியல் மற்றும் பருத்தி செல்லுலோஸில் சாயம் நிலைத்தல்",
        "era": "Nayaka Era to Modern Era",
        "year_start": 1550,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Science of the fermented avuri vat: indican glucoside hydrolysed by leaf beta-glucosidase to indoxyl, oxidative coupling to insoluble hydrogen-bonded indigotin with some red indirubin; reduction to soluble yellow-green leuco-indigo dianion at pH 10-11.5 and about -600 to -800 mV; alkaliphilic anaerobic bacteria such as Alkalibacterium, Amphibacillus and Clostridium fed on jaggery and tamarind seed at 25-40 degrees, starters and vat balance; low substantivity on swollen cellulose so many dips, air oxidation trapping pigment physically without mordant, ring dyeing and crocking; versus anthraquinone alizarin and morindone fixed by myrobalan tannin and alum aluminium chelate lakes; synthetic indigo, sodium dithionite and synthetic alizarin.",
        "summary_ta": "புளிக்கவைத்த அவுரித் தாழியின் அறிவியல்: இலையின் இண்டிகன் நொதியால் இண்டாக்சில் ஆகி, காற்றில் கரையாத நீலமாகிறது; உயர் காரத்தன்மையில் ஒடுக்கப்பட்டுக் கரையும் மஞ்சள் பச்சை லியூக்கோ நீலம்; கருப்பட்டி, புளியங்கொட்டை உண்ணும் காரம் விரும்பும் காற்றில்லா பாக்டீரியாக்கள்; பருத்தி நாரில் குறைந்த ஈர்ப்பு, பல முறை முக்குதல், காற்றில் மீண்டும் நீலமாகி நாருக்குள் சிக்குதல்; கடுக்காய், படிகாரத்துடன் சாய வேர் அலிசரின் சிவப்பு நிலைத்தல்; செயற்கை நீலம்.",
        "sources": [DYE, ORAL],
    },
    {
        "slug": "concept-ettayapuram-rainshadow-black-soil-karisal-plains-and-poligar-court-terroir",
        "category": "concept",
        "name_en": "Ettayapuram Rainshadow Black-Soil Karisal Plains & Poligar Court Terroir",
        "name_ta": "எட்டயபுரம் மழை மறைவுக் கரிசல் கருமண் சமவெளியும் பாளையக்காரர் அரசவைச் சூழலும்",
        "era": "Nayaka Era to Modern Era",
        "year_start": 1550,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "The two-sided terroir of Ettayapuram cloth: a Western Ghats rainshadow plain in northern Thoothukudi with 550-750 mm of erratic north-east monsoon rain, hot dry westerly kaaththu winds and very low afternoon humidity; deep smectite karisal vertisols that crack, store subsoil moisture for rainfed cotton, carry lime kankar and uvar mann soda crusts, drained to the Vaippar; cotton, avuri, chay root, millets, pulses and palmyra in rotation; the Tinnevelly cotton export through Tuticorin; and the Ettappa Nayakkar palayam under the Madurai Nayakas, its role against Kattabomman of Panchalankurichi in the Poligar Wars, zamindari after 1803, loom and shandy dues, and court culture of Umaru Pulavar, Dikshitar and Bharathiyar.",
        "summary_ta": "எட்டயபுரம் துணியின் இருமுகச் சூழல்: மேற்குத் தொடர்ச்சி மலையின் மழை மறைவில் வடகிழக்குப் பருவமழை மட்டும் பெறும் வடக்குத் தூத்துக்குடி சமவெளி, வறண்ட மேற்குக் காற்று; வெடிக்கும், ஈரம் தாங்கும் கரிசல் கருமண், சுண்ணாம்புக் கற்கள், உவர் மண், வைப்பாறு; பருத்தி, அவுரி, சாய வேர், சிறுதானியம், பனை; தூத்துக்குடி வழி பருத்தி ஏற்றுமதி; மதுரை நாயக்கர் கீழ் எட்டப்ப நாயக்கர் பாளையம், கட்டபொம்மன் போர், ஜமீன், தறி வரி, உமறுப் புலவர், தீட்சிதர், பாரதியார்.",
        "sources": [GAZETTEER, COURT, ORAL],
    },
    {
        "slug": "concept-bharathiyar-freedom-poetry-patronage-and-devanga-kaikkolar-weaving-heritage",
        "category": "concept",
        "name_en": "Bharathiyar's Freedom Poetry, Court Patronage & the Devanga-Kaikkolar Weaving Heritage",
        "name_ta": "பாரதியாரின் விடுதலைக் கவிதை, எட்டயபுரம் அரசவை ஆதரவு மற்றும் தேவாங்கர் கைக்கோளர் நெசவு மரபு",
        "era": "Nayaka Era to Modern Era",
        "year_start": 1650,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Ettayapuram court patronage and its weavers: honour cloths and ponnadai given to poets such as Umaru Pulavar; Baluswami Dikshitar as court musician and Muthuswami Dikshitar's death at Ettayapuram on Deepavali 1835 singing Meenakshi Me Mudam Dehi, his samadhi; Subramania Bharathiyar born 11 December 1882 to Chinnaswami Iyer, titled Bharati by the court poets, court service, Swadeshi alliance with V. O. Chidambaram Pillai, and the Bharata Desam line on cloth of silk and cotton heaped like hills; Devanga weavers of Telugu-Kannada origin with Chowdeshwari Amman and Tamil Kaikkolar Sengunthar weavers with Murugan, their streets, khadi and Co-optex cooperatives.",
        "summary_ta": "எட்டயபுரம் அரசவை ஆதரவும் நெசவாளர்களும்: உமறுப் புலவர் போன்ற புலவர்களுக்கு மரியாதைத் துணி, பொன்னாடை; அரசவை இசைக் கலைஞர் பாலுசுவாமி தீட்சிதர்; 1835 தீபாவளியன்று மீனாட்சி மே முதம் தேஹி பாடக் கேட்டு எட்டயபுரத்தில் மறைந்த முத்துசுவாமி தீட்சிதர், சமாதி; 1882 டிசம்பர் 11 பிறந்த சுப்பிரமணிய பாரதியார், புலவர்கள் தந்த பாரதி பட்டம், வ.உ.சி.யுடன் சுதேசி, பட்டினில் ஆடையும் பஞ்சினில் உடையும் பாடல்; சௌடேஸ்வரி அம்மன் வழிபடும் தேவாங்கர், முருகனை வழிபடும் கைக்கோளர் செங்குந்தர் நெசவாளர்கள்.",
        "sources": [BHARATI, COURT, ORAL],
    },
    {
        "slug": "institution-ettayapuram-traditional-handloom-weavers-guilds-and-poligar-textile-mandis",
        "category": "institution",
        "name_en": "Ettayapuram Traditional Handloom Weavers' Guilds & Poligar Textile Mandis",
        "name_ta": "எட்டயபுரம் பாரம்பரிய கைத்தறி நெசவாளர் சங்கங்களும் பாளையக்காரர் காலத் துணி மண்டிகளும்",
        "era": "Nayaka Era to Modern Era",
        "year_start": 1550,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Organisation of Ettayapuram handloom: Devanga and Kaikkolar street councils under headmen settling debts, looms and warping lanes around caste temples; family loom labour; mudalali master weavers and yarn merchants putting out yarn for piece wages, Nadar and Chettiar traders; poligar thari irai loom tax and shandy dues; weekly vaara santhai cloth mandis at Ettayapuram, Kovilpatti, Vilathikulam, Kayathar and Sattur; court orders before Deepavali, Pongal and temple car festivals; Dutch and East India Company longcloth and checks from Tuticorin, raw cotton bales by rail after 1876, Harvey mill yarn; Co-optex 1935 primary weavers' cooperative societies, Janata cloth and free dhoti-saree schemes, powerloom decline.",
        "summary_ta": "எட்டயபுரம் கைத்தறி அமைப்பு: சாதிக் கோயிலைச் சுற்றித் தேவாங்கர், கைக்கோளர் தெருப் பஞ்சாயத்துகள், கடன், தறி, பாவுத் தெரு வழக்குகள்; குடும்பத் தறி உழைப்பு; நூல் கொடுத்துக் கூலி தரும் முதலாளிகள், நூல் வியாபாரிகள், நாடார், செட்டியார் வணிகர்கள்; பாளையக்காரர் தறி இறை, சந்தை வரி; எட்டயபுரம், கோவில்பட்டி, விளாத்திகுளம், கயத்தாறு, சாத்தூர் வாரச் சந்தைத் துணி மண்டிகள்; தீபாவளி, பொங்கல் ஆர்டர்கள்; டச்சு, கிழக்கிந்தியக் கம்பெனி வணிகம்; கோ-ஆப்டெக்ஸ் நெசவாளர் கூட்டுறவுச் சங்கங்கள், ஜனதா துணி, இலவச வேட்டி சேலைத் திட்டம்.",
        "sources": [HANDLOOM, GAZETTEER, ORAL],
    },
    {
        "slug": "place-ettayapuram-ancient-pandya-cotton-weaving-haven",
        "category": "place",
        "name_en": "Ettayapuram: Ancient Pandya Cotton Weaving Haven of the Karisal Plains",
        "name_ta": "எட்டயபுரம்: கரிசல் சமவெளியின் பண்டைய பாண்டிய நாட்டுப் பருத்தி நெசவுத் தலம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Ettayapuram town (lat 9.1500, lng 77.9900), Thoothukudi district, on the black-soil karisal plains of the Vaippar basin about 15 km east of Kovilpatti and 20 km west of Vilathikulam, 20 km north of Panchalankurichi; Pandya country, then seat of the Ettappa Nayakkar palayam and zamindari until 1950; birthplace of Subramania Bharathiyar with his memorial house and Mani Mandapam, samadhi of Muthuswami Dikshitar, court of Umaru Pulavar and Subbarama Dikshitar; Devanga and Kaikkolar weavers' streets with pit looms, rainfed Karunganni cotton and avuri indigo, deep indigo sarees and korvai cloths, weekly shandy and the Kovilpatti and Tuticorin markets.",
        "summary_ta": "எட்டயபுரம் (அட்சரேகை 9.1500, தீர்க்கரேகை 77.9900), தூத்துக்குடி மாவட்டம்: வைப்பாற்றுப் படுகையின் கரிசல் சமவெளியில் கோவில்பட்டிக்குக் கிழக்கே, விளாத்திகுளத்துக்கு மேற்கே, பாஞ்சாலங்குறிச்சிக்கு வடக்கே; பாண்டிய நாடு, எட்டப்ப நாயக்கர் பாளையம், ஜமீன்; சுப்பிரமணிய பாரதியார் பிறந்த இல்லம், மணிமண்டபம், முத்துசுவாமி தீட்சிதர் சமாதி, உமறுப் புலவர்; குழித் தறிகளுடன் தேவாங்கர், கைக்கோளர் நெசவுத் தெருக்கள், கருங்கண்ணி பருத்தி, அவுரி நீலம், கரு நீலப் புடவைகள், கோர்வைத் துணிகள், வாரச் சந்தை.",
        "sources": [GAZETTEER, COURT, ORAL],
    },
    {
        "slug": "text-poligar-chronicles-and-muthuswami-dikshitar-kriti-records-on-ettayapuram-weavers",
        "category": "text",
        "name_en": "Poligar Chronicles & Muthuswami Dikshitar Kriti Records on Ettayapuram Weavers",
        "name_ta": "எட்டயபுரம் நெசவாளர்கள் குறித்த பாளையக்காரர் வரலாற்றுக் குறிப்புகளும் முத்துசுவாமி தீட்சிதர் கீர்த்தனைப் பதிவுகளும்",
        "era": "Nayaka Era to Modern Era",
        "year_start": 1650,
        "year_end": 1950,
        "thinai": "Mullai",
        "summary_en": "Source survey for Ettayapuram and its weavers: Colin Mackenzie's kaifiyats and palayam genealogies, zamindari family histories and 1799-1801 Poligar War correspondence versus the Kattabomman ballad; Stuart's Tinnevelly Manual, Caldwell's History of Tinnevelly 1881 and Pate's Gazetteer 1917 on cotton, indigo, weaving castes and loom counts; Dikshitar's last kriti Meenakshi Me Mudam Dehi in Gamakakriya and Subbarama Dikshitar's Sangita Sampradaya Pradarsini printed at Ettayapuram in 1904 in Telugu script with notation and biographies; Bharathiyar's Suyasarithai, Bharata Desam and Swadeshi prose; and the limits: no text describes Ettayapuram weaving directly.",
        "summary_ta": "எட்டயபுரம் நெசவாளர்கள் குறித்த ஆவண ஆய்வு: மெக்கன்சி கைபீதுகள், பாளைய வம்சாவளி, ஜமீன் குடும்ப வரலாறு, பாளையக்காரர் போர்க் கடிதங்கள், கட்டபொம்மன் கதைப் பாடல்; ஸ்டூவர்ட், கால்டுவெல், பேட் திருநெல்வேலி மாவட்ட நூல்கள்; தீட்சிதரின் இறுதிக் கீர்த்தனை மீனாட்சி மே முதம் தேஹி, 1904 எட்டயபுரத்தில் அச்சான சுப்பராம தீட்சிதரின் சங்கீத சம்பிரதாய பிரதர்சினி; பாரதியாரின் சுயசரிதை, பாரத தேசம்; எந்த நூலும் எட்டயபுரம் நெசவை நேரடியாக விவரிக்கவில்லை.",
        "sources": [COURT, GAZETTEER, BHARATI, "Sangita Sampradaya Pradarsini (Subbarama Dikshitar, Ettayapuram 1904)"],
    },
]

T_INDIGO = "technology-karisal-medium-staple-cotton-warping-and-fermented-natural-indigo-dyeing"
T_LOOM = "technology-pit-loom-shuttle-tappet-shedding-and-solid-korvai-cotton-border-weaving"
A_CLOTH = "artifact-ettayapuram-deep-indigo-and-madder-striped-cotton-sarees-and-dhotis"
A_KIT = "artifact-hardwood-pit-looms-earthen-dye-vats-and-reed-sizing-brushes"
C_CHEM = "concept-indigo-reduction-leuco-vat-chemistry-and-cotton-cellulose-dye-fixation"
C_TERROIR = "concept-ettayapuram-rainshadow-black-soil-karisal-plains-and-poligar-court-terroir"
C_HERITAGE = "concept-bharathiyar-freedom-poetry-patronage-and-devanga-kaikkolar-weaving-heritage"
I_GUILD = "institution-ettayapuram-traditional-handloom-weavers-guilds-and-poligar-textile-mandis"
P_ETY = "place-ettayapuram-ancient-pandya-cotton-weaving-haven"
X_TXT = "text-poligar-chronicles-and-muthuswami-dikshitar-kriti-records-on-ettayapuram-weavers"
P_KVP = "place-kovilpatti-ancient-pandya-kadalai-mittai-haven"
P_VLK = "place-vilathikulam-ancient-pandya-milagai-haven"
C_VLK_SOIL = "concept-vilathikulam-vaippar-basin-black-cotton-karisal-vertisol-terroir"
CH_BHARATI = "char-bharathiyar"
B_BHARATI = "book-bharathiyar-works"

EDGES = [
    [T_INDIGO, "precedes", T_LOOM, "Spun, sized and indigo-dyed warps are beamed and drawn into the pit loom"],
    [T_INDIGO, "uses", A_KIT, "Street warping rods, sizing brushes and ground-sunk neeli thazhi vats prepare the yarn"],
    [T_LOOM, "uses", A_KIT, "The hardwood pit loom, reeds, shuttles and korvai hand shuttles weave the cloth"],
    [T_LOOM, "produces", A_CLOTH, "Pit-loom weaving with korvai borders makes the indigo and red cotton sarees and dhotis"],
    [T_INDIGO, "produces", A_CLOTH, "Fermented avuri dips give the near-black karu neelam of the sarees"],
    [C_CHEM, "explains", T_INDIGO, "Bacterial reduction to leuco-indigo explains the fermented vat and repeated dips"],
    [C_CHEM, "explains", A_CLOTH, "Physical trapping of indigo and alum chelation of chay-root red explain the cloth's fastness"],
    [C_TERROIR, "shapes", T_INDIGO, "Rainfed karisal cotton, avuri rotation and uvar mann soda come from the black-soil plains"],
    [C_TERROIR, "shapes", T_LOOM, "Dry rainshadow heat makes weavers work cotton in damp loom pits"],
    [C_TERROIR, "located_in", P_ETY, "The karisal plains and the poligar court surround Ettayapuram"],
    [C_HERITAGE, "contextualizes", I_GUILD, "Devanga and Kaikkolar heritage and court patronage frame the weavers' guilds"],
    [C_HERITAGE, "contextualizes", P_ETY, "Bharathiyar and Dikshitar tie Ettayapuram's court culture to its weavers' town"],
    [C_HERITAGE, "associated_with", CH_BHARATI, "Subramania Bharathiyar was born at Ettayapuram and named Bharati by its court poets"],
    [I_GUILD, "practices", T_LOOM, "Weavers' street households work the pit looms and korvai borders"],
    [I_GUILD, "practices", T_INDIGO, "Weaving and dyer households warp, size and dye yarn in indigo vats"],
    [I_GUILD, "trades", A_CLOTH, "Master weavers, shandy cloth mandis and cooperatives sell the sarees and dhotis"],
    [I_GUILD, "located_in", P_ETY, "Weavers' streets and the weekly cloth shandy are in Ettayapuram"],
    [A_CLOTH, "located_in", P_ETY, "Deep-indigo and red-striped cottons are woven in Ettayapuram's weavers' streets"],
    [X_TXT, "informs", C_HERITAGE, "Court records, the Sangita Sampradaya Pradarsini and Bharathiyar's poems document the patronage story"],
    [X_TXT, "informs", I_GUILD, "District manuals and poligar chronicles record loom dues, castes and markets"],
    [X_TXT, "mentions", P_ETY, "Poligar chronicles and the 1904 Ettayapuram imprint name the town and its court"],
    [X_TXT, "associated_with", B_BHARATI, "Bharathiyar's collected works are one of the sources surveyed"],
    [P_ETY, "associated_with", P_KVP, "Kovilpatti is the market and cotton research town just west of Ettayapuram"],
    [P_ETY, "associated_with", P_VLK, "Vilathikulam shares the same Vaippar-basin karisal black soil to the east"],
    [C_TERROIR, "associated_with", C_VLK_SOIL, "Both describe the black cotton vertisols of the Vaippar basin"],
]

EDGE_LAYER = "material_culture"
EDGE_ERA = "Nayaka Era to Modern Era"
EDGE_EVIDENCE = "Ethnographic and Literary Analysis"


def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    emb = resp.json()["embedding"]
    if len(emb) != 1024:
        raise ValueError(f"Expected 1024-dim embedding, got {len(emb)}")
    return emb


def load_dossier(d: dict) -> str:
    d["file"] = d["slug"] + ".md"
    path = os.path.join(DOSSIER_DIR, category_dir(d["category"]), d["file"])
    with open(path, encoding="utf-8") as f:
        return f.read()


def main():
    print("=== Phase 1: Load Canonical Markdown Dossiers ===")
    for d in DOSSIERS:
        d["content"] = load_dossier(d)
        print(f"Loaded dossier: {d['file']} ({len(d['content'])} chars)")

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    print("=== Phase 2: Lore Nodes Upsert ===")
    for d in DOSSIERS:
        props = json.dumps({"category": d["category"], "canonical_file": d["file"],
                            "lat": LAT, "lng": LNG,
                            "location": LOCATION,
                            "batch": BATCH})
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
    for src, rel, tgt, desc in EDGES:
        cur.execute("""
            SELECT 1 FROM lore_edges
            WHERE source_slug = %s AND relation_type = %s AND target_slug = %s
        """, (src, rel, tgt))
        if cur.fetchone() is None:
            cur.execute("""
                INSERT INTO lore_edges (source_slug, relation_type, target_slug, layer, era, description, evidence_source)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (src, rel, tgt, EDGE_LAYER, EDGE_ERA, desc, EDGE_EVIDENCE))
            print(f"Inserted edge: {src} -> {tgt} ({rel})")
        else:
            print(f"Edge exists: {src} -> {tgt} ({rel})")
    conn.commit()

    print("=== Phase 4: RAG Chunks Embedding ===")
    for d in DOSSIERS:
        slug = d["slug"]
        source_ref = d["sources"][0] if d["sources"] else "Oral Tradition"
        cur.execute("DELETE FROM rag_chunks WHERE node_slug = %s", (slug,))

        text_en = d["summary_en"] + " " + d["content"].strip()[:800]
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
    print(f"=== Harvester Complete! {len(DOSSIERS)} nodes, {len(EDGES)} edges, {2 * len(DOSSIERS)} chunks ===")


if __name__ == "__main__":
    main()
