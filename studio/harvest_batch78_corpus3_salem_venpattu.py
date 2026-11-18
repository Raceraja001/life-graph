#!/usr/bin/env python3
"""
Harvester: Batch 78 Corpus 3 - Ancient Tamil Salem White Mulberry Silk (Venpattu) Reeling,
High-Twist Warp Tensioning & Ceremonial Dhoti Handloom Weaving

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


ORAL = "Oral Testimony of Salem Sengunthar, Devanga and Saurashtra Silk-Weaving Households"
GI = "Geographical Indications Registry: Salem Silk (Salem Venpattu)"
GAZETTEER = "F. J. Richards, Salem District Gazetteer (1918) and H. Le Fanu, A Manual of the Salem District (1883)"
CSB = "Central Silk Board and Tamil Nadu Sericulture Department Technical Literature (cocoon cooking, reeling, throwing, degumming)"
SCIENCE = "Silk Protein Science Literature (fibroin beta-sheet crystallinity, sericin chemistry, yarn twist mechanics)"

DOSSIERS = [
    {
        "slug": "technology-raw-white-mulberry-silk-reeling-and-high-twist-warp-preparation",
        "category": "technology",
        "name_en": "Raw White Mulberry Silk Reeling & High-Twist Warp Preparation (Salem Venpattu)",
        "name_ta": "சேலம் வெண்பட்டு: வெள்ளை மல்பெரி பட்டுக்கூடு நூல் இழுத்தல் மற்றும் அதிக முறுக்குப் பாவு நூல் தயாரிப்பு",
        "era": "Medieval Era to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Yarn stage of Salem venpattu: white bivoltine cocoons from the Salem-Dharmapuri-Krishnagiri belt sorted, stifled, cooked in near-boiling water and deflossed, reeled at 40-60 C basins on country charka, cottage-basin and multi-end reels with croissure into even 20/22 denier raw silk, thrown into a hard-twisted two-ply organzine paavu warp (singles S about 600-800 tpm, doubled Z about 500-700 tpm) and a soft low-twist oodai weft, degummed in yarn form in a soap-soda bath with 20-25 per cent sericin loss, peroxide-whitened and rinsed in soft water to milk-white, wound on swifts and pirns, street-warped (paavu oduthal) and lightly sized with Salem tapioca-sago (javvarisi) or rice starch.",
        "summary_ta": "சேலம் வெண்பட்டின் நூல் கட்டம்: சேலம், தருமபுரி, கிருஷ்ணகிரி பகுதியின் வெள்ளை இருமுறைப் பட்டுப்புழுக் கூடுகளைத் தரம் பிரித்து, கொதிநீரில் வேகவைத்து, சர்க்கா மற்றும் குடிசைத் தொட்டி இராட்டைகளில் 20/22 டெனியர் கச்சாப் பட்டாக இழுத்து, இரட்டை இழையாக அதிக முறுக்கேற்றிய பாவு நூலும் குறைந்த முறுக்கு ஊடை நூலும் தயாரித்து, சோப்பு சோடா நீரில் பட்டுப்பசை நீக்கி, மென்னீரில் அலசிப் பால் வெள்ளையாக்கி, தெருவில் பாவு ஓட்டி, சேலம் ஜவ்வரிசி அல்லது அரிசிக் கஞ்சி போடுதல்.",
        "sources": [CSB, ORAL, SCIENCE],
    },
    {
        "slug": "technology-pit-loom-jacquard-gold-zari-border-insertion-and-dhoti-weaving",
        "category": "technology",
        "name_en": "Pit-Loom Jacquard Gold Zari Border Insertion & Dhoti Weaving (Salem Venpattu)",
        "name_ta": "சேலம் வெண்பட்டு: குழித்தறியில் ஜக்கார்டு மூலம் தங்க ஜரிகைக் கரை சேர்த்து வேட்டி நெய்தல்",
        "era": "Medieval Era to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Weaving stage of Salem venpattu on the kuzhi thari pit loom in Ammapet, Gugai, Shevapet and Vennandur: a plain-woven white silk udal body of 80-120 ends per inch with a fly-shuttle sley, framed on both selvedges by a gold zari karai border of extra-warp zari ends from a separate tension beam lifted by a 100-240 hook border jacquard or peg-lag dobby from punched point-paper cards, in arai-inch to four-inch borders with gopuram, mayil, annam and rudraksham motifs and a coloured silk line, a mundhi extra-weft zari end band, pure, half-fine or tested zari, woven continuously as 4 muzham single veshti, 8 muzham pancha kacham or 9x5 dhotis with matching angavastrams, then cut, washed and calendered.",
        "summary_ta": "சேலம் அம்மாப்பேட்டை, குகை, செவ்வாய்ப்பேட்டை குழித்தறிகளில் வெண்பட்டு நெய்தல்: பறக்கும் நாடா அச்சுடன் வெள்ளைப் பட்டு உடல், இரு ஓரங்களிலும் தனிப் பாவு உருளையிலிருந்து ஜக்கார்டு அல்லது டாபி மூலம் தூக்கப்படும் தங்க ஜரிகைக் கரை; அரை அங்குலம் முதல் நான்கு அங்குலம் வரை கோபுரம், மயில், அன்னம், ருத்ராட்சம் வடிவங்கள், முந்தி ஜரிகைப் பட்டை; நான்கு முழம், எட்டு முழம், ஒன்பதுக்கு ஐந்து வேட்டிகளும் அங்கவஸ்திரமும் தொடர்ச்சியாக நெய்யப்படுகின்றன.",
        "sources": [ORAL, GI, CSB],
    },
    {
        "slug": "artifact-salem-lustrous-white-venpattu-dhotis-and-ceremonial-angavastrams",
        "category": "artifact",
        "name_en": "Salem Lustrous White Venpattu Dhotis & Ceremonial Angavastrams",
        "name_ta": "சேலம் பளபளக்கும் வெண்பட்டு வேட்டிகள் மற்றும் சடங்கு அங்கவஸ்திரங்கள்",
        "era": "Medieval Era to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Finished Salem Silk (Salem Venpattu) GI products: undyed paal vellai milk-white pure mulberry silk veshtis and angavastrams with pearly lustre and gold zari karai borders and mundhi end bands, as ottai veshti (4 muzham, about 2 m), irattai veshti (8 muzham, about 4 m), 9x5 priestly dhoti, angavastram thundu and veshti-thundu wedding sets and swami veshti temple vastram; worn by the mappillai groom at Tamil weddings, in pancha kacham drape by priests, at shashtiabdapoorthi and house-warmings, given as parivattam temple honour cloth and draped on guests' shoulders; washed cold, dried in shade, yellowing with age.",
        "summary_ta": "சேலம் பட்டு (சேலம் வெண்பட்டு) புவிசார் குறியீட்டுப் பொருட்கள்: சாயமிடாத பால் வெள்ளை மல்பெரி பட்டு வேட்டிகளும் அங்கவஸ்திரங்களும், தங்க ஜரிகைக் கரையும் முந்தியும்; ஒற்றை வேட்டி, இரட்டை வேட்டி, ஒன்பதுக்கு ஐந்து, துண்டு, வேட்டி-துண்டு திருமணத் தொகுப்பு, சுவாமி வேட்டி; மாப்பிள்ளை திருமண உடை, பஞ்சகச்சம், சஷ்டியப்தபூர்த்தி, கோயில் பரிவட்டம், விருந்தினருக்குப் போர்த்தும் மரியாதை.",
        "sources": [GI, ORAL, GAZETTEER],
    },
    {
        "slug": "artifact-traditional-wooden-silk-reeling-chararkhas-and-shuttle-pit-looms",
        "category": "artifact",
        "name_en": "Traditional Wooden Silk Reeling Charkhas & Fly-Shuttle Pit Looms (Salem)",
        "name_ta": "சேலம் பாரம்பரிய மரப் பட்டு நூல் இராட்டைகள் மற்றும் பறக்கும் நாடா குழித்தறிகள்",
        "era": "Medieval Era to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Toolkit of Salem venpattu: the wood-fired country silk-reeling charkha (charaka) with its mud oven, cooking pan and hand-cranked 1-1.5 m wooden reel, cottage basins with buttons, croissure pulleys and small reels, re-reeling frames, raattinam bamboo swifts, kandu bobbin and kuzhal pirn winders, paavu kambu street-warping sticks and pinnal lease rods, coir sizing brushes, and the kuzhi thari pit loom with teak or vaagai frame, vizhudhu string heddles, bamboo or steel achu reed, sley with shuttle boxes, hardwood naadaa fly shuttle, cloth beam, temple stretcher, and a 100-240 hook border jacquard with laced punched cards or a peg-lag dobby and weighted zari bobbins.",
        "summary_ta": "சேலம் வெண்பட்டுக் கருவிகள்: விறகு அடுப்பு, வேகவைக்கும் சட்டி, கையால் சுழற்றும் பெரிய மர உருளையுடன் நாட்டுச் சர்க்கா, குடிசைத் தொட்டி இராட்டைகள், மூங்கில் இராட்டினம், கண்டு மற்றும் குழல் சுற்றும் இராட்டைகள், பாவு கம்புகள், பின்னல் கம்புகள், கஞ்சி பிரஷ்; தேக்கு அல்லது வாகை மரச் சட்டத்துடன் குழித்தறி, விழுது, மூங்கில் அல்லது எஃகு அச்சு, பறக்கும் நாடா, துணி உருளை, ஜக்கார்டு அட்டைகள், டாபி, ஜரிகை எடைக் கண்டுகள்.",
        "sources": [ORAL, CSB, GAZETTEER],
    },
    {
        "slug": "concept-sericin-free-filament-tensile-strength-and-pure-white-fibroin-crystallinity",
        "category": "concept",
        "name_en": "Sericin-Free Filament Tensile Strength & Pure White Fibroin Crystallinity",
        "name_ta": "பட்டுப்பசை நீக்கிய இழையின் இழுவலிமை மற்றும் தூய வெள்ளை பைப்ரோயின் படிகத்தன்மை",
        "era": "Modern Era",
        "year_start": 1900,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Science behind white degummed venpattu: a Bombyx mori bave of two fibroin brins (heavy chain about 390 kDa, light chain 26 kDa, P25) in a 20-30 per cent serine-rich amorphous sericin sheath; Gly-Ala-Gly-Ala-Gly-Ser repeats stacking into antiparallel beta-sheet silk II crystallites making 40-60 per cent of the fibre, giving 300-600 MPa (3.5-5 g/denier) strength and 15-25 per cent elongation; over-degumming hydrolysis; organzine twist helix angle tan theta = pi d T, strength optimum and S/Z torque balance against snarling and heddle abrasion; whiteness from removing pigment-bearing sericin and peroxide, yellowing by tyrosine photo-oxidation, triangular prism cross-section lustre, and lime-soap dulling in hard water.",
        "summary_ta": "வெண்பட்டின் அறிவியல்: இரண்டு பைப்ரோயின் இழைகளும் அவற்றைச் சூழ்ந்த 20 முதல் 30 விழுக்காடு செரைன் நிறைந்த செரிசின் பசையும்; கிளைசின்-அலனின் தொடர்கள் பீட்டா தகடுப் படிகங்களாக அடுக்கி 40 முதல் 60 விழுக்காடு படிகத்தன்மையும் உயர் இழுவலிமையும் தருகின்றன; முறுக்குக் கோணம், S/Z சமநிலை; செரிசின் நீக்கம் மற்றும் ஹைட்ரஜன் பெராக்சைடால் வெண்மை, டைரோசின் ஒளி ஆக்சிஜனேற்றத்தால் மஞ்சளாதல், முக்கோண இழை வடிவத்தால் பளபளப்பு, கடின நீரில் சுண்ணச் சோப்பு மங்கல்.",
        "sources": [SCIENCE, CSB],
    },
    {
        "slug": "concept-salem-shevaroy-foothills-thirumanimutharu-basin-sericulture-terroir",
        "category": "concept",
        "name_en": "Salem Shevaroy Foothills & Thirumanimutharu Basin Sericulture Terroir",
        "name_ta": "சேலம் சேர்வராயன் மலையடிவாரம் மற்றும் திருமணிமுத்தாறு வடிநிலப் பட்டு வளர்ப்புச் சூழல்",
        "era": "Medieval Era to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Place-based conditions of Salem venpattu: the charnockite Shevaroy (Servarayan) hills and Yercaud plateau north of Salem, the Thirumanimutharu river draining them south past Sukavaneswarar temple to the Kaveri, soft low-mineral hill-fed water once prized for soap degumming and rinsing white silk (now degraded by urban effluent, replaced by softened borewell water) versus hard, fluoride- and iron-bearing plains groundwater, V1 and MR2 mulberry on red soils of the Salem-Dharmapuri-Krishnagiri belt, cool-season bivoltine rearing at 23-28 C and 70-85 per cent humidity, regulated cocoon markets, Mettur dam canals, and Salem tapioca-sago starch for warp sizing.",
        "summary_ta": "சேலம் வெண்பட்டின் இடச் சூழல்: சேலத்தின் வடக்கே சேர்வராயன் மலையும் ஏற்காடு பீடபூமியும், அவற்றிலிருந்து சுகவனேஸ்வரர் கோயில் வழியாகக் காவிரிக்குப் பாயும் திருமணிமுத்தாறு, பட்டுப்பசை நீக்கவும் அலசவும் போற்றப்பட்ட மலை மென்னீர், சமவெளியின் கடின நிலத்தடி நீர்; சேலம், தருமபுரி, கிருஷ்ணகிரி செம்மண்ணில் மல்பெரி, குளிர்காலத்தில் இருமுறைப் புழு வளர்ப்பு, பட்டுக்கூடு சந்தைகள், மேட்டூர் அணை, பாவுக் கஞ்சிக்கான சேலம் ஜவ்வரிசி.",
        "sources": [GAZETTEER, CSB, ORAL],
    },
    {
        "slug": "concept-sengunthar-kaikkolar-weaving-lineages-and-temple-ceremonial-pattu-lore",
        "category": "concept",
        "name_en": "Sengunthar Kaikkolar Weaving Lineages & Temple Ceremonial Pattu Lore (Salem)",
        "name_ta": "செங்குந்தர் கைக்கோளர் நெசவுப் பரம்பரைகள் மற்றும் கோயில் சடங்குப் பட்டு மரபுகள் (சேலம்)",
        "era": "Chola Era to Modern Era",
        "year_start": 1000,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Community lore of Salem's silk weavers: the Sengunthar (red lance) Kaikkolar Mudaliars' origin myth of the Navaveerar born from the nine gems of Parvati's anklet, led by Veerabahu as Murugan's commanders against Surapadman; Chola-era Kaikkola regiments, temple servants and idangai left-hand caste roles and loom taxes; Ottakkuttar and the Eetti Ezhupathu; Kongu nadu councils with nattanmai headmen; household lineages alongside Devanga, Saurashtra Pattunulkarar and Padmasaliyar weavers; and temple pattu customs: vowed silk vastram to Salem Kottai Mariamman, Sukavaneswarar and Murugan shrines, parivattam head-cloth honours, Kanthasashti Soorasamharam roles, wedding veshti gifts and Ayudha Pooja of the loom.",
        "summary_ta": "சேலம் பட்டு நெசவாளர் மரபு: பார்வதியின் சிலம்பின் ஒன்பது மணிகளில் பிறந்த நவவீரர், வீரபாகு தலைமையில் முருகனின் படைத்தலைவர்களாகச் சூரபத்மனை எதிர்த்த செங்குந்தர் கைக்கோள முதலியார் தோற்றக் கதை; சோழர் காலக் கைக்கோளப் படை, கோயில் பணி, இடங்கைச் சாதி, தறி இறை; ஒட்டக்கூத்தர் மற்றும் ஈட்டி எழுபது; கொங்கு நாட்டு நாட்டாண்மைச் சபைகள்; தேவாங்கர், சௌராஷ்டிரர், பத்மசாலியர்; கோட்டை மாரியம்மன், சுகவனேஸ்வரர், முருகன் கோயில்களுக்குப் பட்டு வஸ்திரம், பரிவட்டம், கந்தசஷ்டி சூரசம்காரம், திருமண வேட்டி, தறிக்கு ஆயுதபூஜை.",
        "sources": [ORAL, GAZETTEER, "South Indian Inscriptions and Annual Reports on Indian Epigraphy"],
    },
    {
        "slug": "institution-salem-traditional-silk-handloom-weavers-cooperatives-and-dhoti-mandis",
        "category": "institution",
        "name_en": "Salem Traditional Silk Handloom Weavers' Co-operatives & Dhoti Mandis",
        "name_ta": "சேலம் பாரம்பரியப் பட்டுக் கைத்தறி நெசவாளர் கூட்டுறவுச் சங்கங்கள் மற்றும் வேட்டிச் சந்தைகள்",
        "era": "Modern Era",
        "year_start": 1900,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Economic organisation of Salem venpattu: household pit-loom units in nesavu theru weaving streets; mudhalaali master weavers advancing degummed silk, zari and designs for kooli piece rates and holding stock for muhurtham wedding months; primary silk handloom weavers' co-operative societies selling through Co-optex (1935) with yarn subsidies, rebates and loom-upgrade schemes; IIHT Salem (1960) and Weavers' Service Centre designers and card-punchers; regulated cocoon markets, Karnataka raw silk, Salem twisting and degumming units, Surat zari and sago starch dealers; dhoti mandis of Ammapet, Gugai and Shevapet; the Salem Silk GI authorised-user register; power-loom competition.",
        "summary_ta": "சேலம் வெண்பட்டின் பொருளாதார அமைப்பு: நெசவுத் தெருக்களில் குடும்பக் குழித்தறிகள்; பட்டு, ஜரிகை முன்பணம் தந்து கூலி கொடுக்கும் முதலாளிகள்; கோ-ஆப்டெக்ஸ் வழியாக விற்கும் பட்டுக் கைத்தறி நெசவாளர் கூட்டுறவுச் சங்கங்கள், நூல் மானியம், தள்ளுபடி; சேலம் இந்தியக் கைத்தறித் தொழில்நுட்பக் கழகம்; பட்டுக்கூடு சந்தைகள், முறுக்கு மற்றும் பசை நீக்கும் அலகுகள், சூரத் ஜரிகை வணிகர்கள்; அம்மாப்பேட்டை, குகை, செவ்வாய்ப்பேட்டை வேட்டிச் சந்தைகள்; சேலம் பட்டு புவிசார் குறியீடு.",
        "sources": [GI, ORAL, GAZETTEER],
    },
    {
        "slug": "place-salem-ancient-kongunadu-venpattu-haven",
        "category": "place",
        "name_en": "Salem: Ancient Kongunadu Venpattu Haven of the Shevaroy Foothills",
        "name_ta": "சேலம்: சேர்வராயன் மலையடிவாரத்தின் பண்டைய கொங்குநாட்டு வெண்பட்டு நகரம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Salem city (lat 11.6600, lng 78.1400), headquarters of Salem district, in a bowl of hills at the southern foot of the Shevaroys and Yercaud with Jarugumalai, Kanjamalai and Nagaramalai around it and the Thirumanimutharu river through it, northern gateway of Kongunadu between Mullai and Marutham; Kongu Chola Sukavaneswarar and Kottai Mariamman temples; ceded with the Baramahal in 1792 under Read and Munro; Mettur dam to the west; weaving localities Ammapet, Gugai, Shevapet, Kondalampatti and Vennandur producing Salem Silk (Salem Venpattu) GI white silk dhotis, alongside steel, magnesite, sago, mangoes and Omalur steatite.",
        "summary_ta": "சேலம் நகரம் (அட்சரேகை 11.6600, தீர்க்கரேகை 78.1400): சேர்வராயன் மலை, ஏற்காடு அடிவாரத்தில், ஜருகுமலை, கஞ்சமலை, நகரமலை சூழ, திருமணிமுத்தாறு ஓடும் கொங்குநாட்டின் வடக்கு வாயில்; சுகவனேஸ்வரர், கோட்டை மாரியம்மன் கோயில்கள்; 1792இல் பாரமகாலுடன் கம்பெனிக்கு; அம்மாப்பேட்டை, குகை, செவ்வாய்ப்பேட்டை, வெண்ணந்தூர் நெசவுப் பகுதிகளில் சேலம் வெண்பட்டு வேட்டிகள்; எஃகு, மாக்னசைட், ஜவ்வரிசி, மாம்பழம்.",
        "sources": [GAZETTEER, GI, ORAL],
    },
    {
        "slug": "text-kongu-mandala-satakam-and-inscriptions-on-salem-silk-merchants-and-temple-robes",
        "category": "text",
        "name_en": "Kongu Mandala Satakam & Inscriptions on Salem Silk Merchants and Temple Robes",
        "name_ta": "கொங்கு மண்டல சதகம் மற்றும் சேலம் பட்டு வணிகர்கள், கோயில் வஸ்திரங்கள் குறித்த கல்வெட்டுகள்",
        "era": "Chola Era to Modern Era",
        "year_start": 1000,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Source survey for Salem silk: the Kongu Mandala Satakam, a hundred-verse praise poem of Kongu attributed to Karmegha Kavignar (date uncertain, 15th-18th c.) on Kongu rivers, towns, Vellalar kootams and patrons with no technical silk record; Kongu Chola inscriptions at Sukavaneswarar and Kongu temples on Kaikkolar donors, tari irai and pattadai nulayam loom taxes and thiru parivattam cloth gifts to deities, none describing Salem white silk dhotis; Mackenzie kaifiyats and Kongu Desa Rajakkal; Buchanan's Journey (1807) and the Baramahal Records; Le Fanu's Manual of the Salem District (1883) and Richards' Salem District Gazetteer (1918) on Sengunthar and Devanga silk weaving; census, handloom surveys and the GI dossier.",
        "summary_ta": "சேலம் பட்டுக்கான மூல ஆவண ஆய்வு: கார்மேகக் கவிஞர் இயற்றியதாகக் கருதப்படும் கொங்கு மண்டல சதகம், கொங்கின் ஆறுகள், ஊர்கள், வேளாளர் கூட்டங்கள், கொடையாளர்கள்; சுகவனேஸ்வரர் மற்றும் கொங்குக் கோயில் கல்வெட்டுகளில் கைக்கோளர் கொடைகள், தறி இறை, பட்டடை நூலாயம், இறைவனுக்குத் திருப்பரிவட்டம்; மெக்கன்சி கைபீதுகள், கொங்கு தேச இராஜாக்கள்; புக்கானன் பயணக் குறிப்பு (1807), பாரமகால் ஆவணங்கள்; லெ ஃபானுவின் சேலம் மாவட்டக் கையேடு (1883), ரிச்சர்ட்ஸின் சேலம் மாவட்ட அரசிதழ் (1918); புவிசார் குறியீட்டு ஆவணம்.",
        "sources": [GAZETTEER, "Kongu Mandala Satakam (attributed to Karmegha Kavignar)", "South Indian Inscriptions and Annual Reports on Indian Epigraphy", "Francis Buchanan, A Journey from Madras through the Countries of Mysore, Canara and Malabar (1807)"],
    },
]

T_REEL = "technology-raw-white-mulberry-silk-reeling-and-high-twist-warp-preparation"
T_WEAVE = "technology-pit-loom-jacquard-gold-zari-border-insertion-and-dhoti-weaving"
A_DHOTI = "artifact-salem-lustrous-white-venpattu-dhotis-and-ceremonial-angavastrams"
A_TOOLS = "artifact-traditional-wooden-silk-reeling-chararkhas-and-shuttle-pit-looms"
C_SCI = "concept-sericin-free-filament-tensile-strength-and-pure-white-fibroin-crystallinity"
C_TERROIR = "concept-salem-shevaroy-foothills-thirumanimutharu-basin-sericulture-terroir"
C_LORE = "concept-sengunthar-kaikkolar-weaving-lineages-and-temple-ceremonial-pattu-lore"
I_COOP = "institution-salem-traditional-silk-handloom-weavers-cooperatives-and-dhoti-mandis"
P_SLM = "place-salem-ancient-kongunadu-venpattu-haven"
X_TXT = "text-kongu-mandala-satakam-and-inscriptions-on-salem-silk-merchants-and-temple-robes"

EDGES = [
    [T_REEL, "precedes", T_WEAVE,
     "Degummed high-twist organzine warp and soft weft are beamed for the pit loom"],
    [T_REEL, "uses", A_TOOLS, "Cocoons are reeled on charkhas and cottage basins; yarn is wound on swifts and pirn winders"],
    [T_WEAVE, "uses", A_TOOLS, "Dhotis are woven on the fly-shuttle pit loom with a border jacquard or dobby"],
    [T_WEAVE, "produces", A_DHOTI, "Plain white silk bodies with gold zari karai borders become venpattu dhotis and angavastrams"],
    [T_REEL, "produces", A_DHOTI, "Peroxide-whitened degummed yarn gives the dhoti its undyed milk-white colour"],
    [C_SCI, "explains", T_REEL, "Sericin removal, fibroin crystallinity and twist mechanics explain degumming and warp throwing"],
    [C_SCI, "explains", A_DHOTI, "Prism cross-section lustre and tyrosine photo-oxidation explain the sheen and ageing of white silk"],
    [C_TERROIR, "shapes", T_REEL, "Soft hill-fed water, cool-season bivoltine cocoons and sago starch support white yarn preparation"],
    [C_TERROIR, "located_in", P_SLM, "The Shevaroy foothills and Thirumanimutharu basin form Salem's setting"],
    [C_LORE, "contextualizes", I_COOP, "Sengunthar Kaikkolar lineages and nadu councils frame the weaving community"],
    [C_LORE, "contextualizes", A_DHOTI, "Temple vastram, parivattam and wedding customs give white silk its ceremonial meaning"],
    [I_COOP, "practices", T_WEAVE, "Household weavers under master weavers and co-operatives work the pit looms"],
    [I_COOP, "trades", A_DHOTI, "Co-optex, master weavers and Ammapet dhoti mandis sell Salem venpattu"],
    [I_COOP, "located_in", P_SLM, "Weaving streets, co-operatives, IIHT Salem and dhoti shops stand in Salem"],
    [A_DHOTI, "located_in", P_SLM, "Salem Silk (Salem Venpattu) is a GI product of the Salem area"],
    [X_TXT, "informs", C_LORE, "Inscriptions on Kaikkolar donors and loom taxes inform the community's documented history"],
    [X_TXT, "informs", C_TERROIR, "Le Fanu's manual and Richards' gazetteer describe Salem's hills, rivers and industries"],
    [X_TXT, "mentions", P_SLM, "Sukavaneswarar inscriptions and the Salem District Gazetteer describe Salem town"],
]

EDGE_LAYER = "material_culture"
EDGE_ERA = "Medieval Era to Modern Era"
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
                            "lat": 11.6600, "lng": 78.1400,
                            "location": "place-salem-ancient-kongunadu-venpattu-haven",
                            "batch": "batch78-corpus3"})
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
