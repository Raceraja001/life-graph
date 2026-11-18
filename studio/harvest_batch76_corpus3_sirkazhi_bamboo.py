#!/usr/bin/env python3
"""
Harvester: Batch 76 Corpus 3 - Ancient Tamil Sirkazhi Lower Kollidam Riverine Split Bamboo Basketry,
Fish Traps (Pari) & Grain Storage (Nel Kuthir)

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


ORAL = "Oral Testimony of Sirkazhi Taluk Medhar Bamboo-Weaving Households"
LEXICON = "University of Madras Tamil Lexicon (entries pari, kuthir, koodu, oottha)"
GAZETTEER = "Tanjore District Gazetteer and Nagapattinam / Mayiladuthurai District Records on Sirkazhi Taluk"
BAMBOO_SCI = "Bamboo Anatomy and Mechanics Literature (Liese; Janssen; INBAR Technical Reports)"

DOSSIERS = [
    {
        "slug": "technology-riverbank-culm-curing-longitudinal-splitting-and-flexible-reed-paring",
        "category": "technology",
        "name_en": "Riverbank Culm Curing, Longitudinal Knife Splitting & Flexible Reed Paring (Sirkazhi Lower Kollidam)",
        "name_ta": "சீர்காழி கீழ்க் கொள்ளிடம் ஆற்றங்கரை மூங்கில் கழி நீர்ப் பதப்படுத்தல், நீளவாக்கில் அரிவாள் பிளப்பு மற்றும் மெல்லிய பட்டை சீவும் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "First stage of the Sirkazhi lower Kollidam bamboo craft: two-to-four-year-old thorny bamboo (Bambusa bambos / arundinacea, mul moongil) and solid male bamboo (Dendrocalamus strictus, kal moongil) felled in the dry post-monsoon months and the waning moon, water-seasoned (oora vaithal) for two to six weeks sunk in a Kollidam side channel, canal or village tank to leach starch against powder-post beetles, shade-dried, cleaved end to end with a curved iron knife into halves, quarters and tangential skin, middle and pith layers, and pared through hardwood strip gauges into paper-thin translucent flexible splints (thol pattai, ichal) graded for trap hoops, walls and funnel throats.",
        "summary_ta": "சீர்காழி கீழ்க் கொள்ளிடம் மூங்கில் தொழிலின் முதல் கட்டம்: இரண்டு முதல் நான்கு ஆண்டு வயதுடைய முள் மூங்கில் மற்றும் கல் மூங்கில் கழிகளை வறண்ட பருவத்திலும் தேய்பிறையிலும் வெட்டி, கொள்ளிடக் கிளை வாய்க்கால், கால்வாய் அல்லது ஊர்க் குளத்தில் இரண்டு முதல் ஆறு வாரம் ஊற வைத்து மாவுச்சத்தை நீக்கி, நிழலில் உலர்த்தி, வளைந்த இரும்பு அரிவாளால் நீளவாக்கில் இரண்டாக, நான்காகப் பிளந்து, தோல் பட்டை, நடுப்பட்டை, உள் சோறு என அடுக்குகளாகப் பிரித்து, கடின மர அளவுப் பலகை வழியே இழுத்துக் காகிதம் போல் மெல்லிய வளையும் பட்டைகளாகச் சீவும் முறை.",
        "sources": [ORAL, BAMBOO_SCI, "Tamil Nadu Handicrafts Development Corporation Bamboo Craft Survey"],
    },
    {
        "slug": "technology-funnel-throat-wicker-fish-trap-weaving-and-paddy-kuthir-granary-plaiting",
        "category": "technology",
        "name_en": "Funnel-Throat Wicker Fish Trap Weaving & Paddy Kuthir Granary Plaiting (Sirkazhi Lower Kollidam)",
        "name_ta": "சீர்காழி கீழ்க் கொள்ளிடம் புனல் வாய் மூங்கில் பறி மீன்கூடு பின்னல் மற்றும் நெல் குதிர் முடைதல் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Weaving stage of the Sirkazhi bamboo craft: non-return funnel fish traps (pari, koodu) built on an odd number of skin-side stakes with kal moongil hoops, open-twined walls and one or two inward cones of needle-pointed inner splints (vaai, naakku) that spring shut behind each fish, plus oottha plunge baskets and creels; and tall nel kuthir paddy granaries plaited tight in twill on a raised plinth, hooped outside, given a stoppered bottom draw hole, and daubed with cow dung and red earth or delta clay renewed every year before the Thai harvest, with neem or nochi leaves among the grain.",
        "summary_ta": "சீர்காழி மூங்கில் தொழிலின் பின்னல் கட்டம்: ஒற்றை எண்ணிக்கை தோல் பட்டைக் கால்கள், கல் மூங்கில் வளையங்கள், இடைவெளியுள்ள முறுக்குப் பின்னல், மீன் உள்ளே நுழைந்ததும் மீண்டும் மூடிக்கொள்ளும் கூர் முனை மெல்லிய பட்டைகளாலான உள்நோக்கிய புனல் வாய் கொண்ட பறி / கூடு மீன்பிடிக் கூடுகள், ஊத்தா மற்றும் கூடைகள்; உயர்ந்த மேடை மேல் இறுக்கமாக முடைந்து, வெளியே வளையமிட்டு, அடியில் அடைப்புத் துளையுடன், ஒவ்வொரு தை அறுவடைக்கு முன்பும் சாணமும் செம்மண்ணும் பூசப்படும் உயரமான நெல் குதிர்கள்.",
        "sources": [ORAL, LEXICON, "Fisheries Department Survey of Traditional Inland Fishing Gear of the Kaveri Delta"],
    },
    {
        "slug": "artifact-woven-split-bamboo-pari-fish-traps-and-cylindrical-paddy-kuthirs",
        "category": "artifact",
        "name_en": "Woven Split-Bamboo Pari Fish Traps & Cylindrical Paddy Kuthirs (Sirkazhi Lower Kollidam)",
        "name_ta": "சீர்காழி கீழ்க் கொள்ளிடப் பிளந்த மூங்கில் பறி மீன்கூடுகள் மற்றும் உருளை வடிவ நெல் குதிர்கள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "The two signature objects of Sirkazhi basketry: the pari, a one-to-two-metre tapering split-bamboo funnel trap with a 25-50 cm mouth, kal moongil hoops and a plugged tail, set mouth upstream in gaps of mud and brushwood barriers across drained samba field outlets and Kollidam side arms to take murrel, keluthi catfish, kendai carp, prawns and eels, alongside oottha plunge baskets and kudhuvai creels; and the nel kuthir, a 1.2-2.5 metre woven cylindrical paddy granary on a raised plinth coated with cow dung and clay, holding seed and food paddy layered with neem leaves, still valued for breathable seed storage.",
        "summary_ta": "சீர்காழி மூங்கில் கூடைத் தொழிலின் இரண்டு அடையாளப் பொருட்கள்: அறுவடைக்கு முன் வடிக்கப்படும் சம்பா வயல் மடைகளிலும் கொள்ளிடக் கிளைகளிலும் வாய் நீரோட்டத்துக்கு எதிராக வைக்கப்பட்டு விரால், கெளுத்தி, கெண்டை, இறால், விலாங்கு பிடிக்கும் ஒன்று முதல் இரண்டு மீட்டர் நீளப் பறி மீன்கூடு, ஊத்தா மற்றும் கூடுவை; உயர்ந்த மேடை மேல் சாணமும் மண்ணும் பூசப்பட்டு விதை நெல்லும் உணவு நெல்லும் வேப்பிலையுடன் சேமிக்கும் 1.2 முதல் 2.5 மீட்டர் உயர மூங்கில் நெல் குதிர்.",
        "sources": [ORAL, LEXICON, "Museum Collections of South Indian Fishing Gear and Granaries"],
    },
    {
        "slug": "artifact-curved-iron-bamboo-splitting-knives-and-hardwood-strip-gauges",
        "category": "artifact",
        "name_en": "Curved Iron Bamboo-Splitting Knives & Hardwood Strip Gauges (Sirkazhi Medhar Toolkit)",
        "name_ta": "சீர்காழி மேதர் கருவிகள்: வளைந்த இரும்பு மூங்கில் பிளக்கும் அரிவாள்கள் மற்றும் கடின மர அளவுப் பலகைகள்",
        "era": "Medieval Era to Modern Era",
        "year_start": 600,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "The Medhar weaver's toolkit: the heavy hooked koduval billhook for felling spiny mul moongil and cutting nodes, the thick-backed gently curved iron splitting knife whose curve acts as a rolling fulcrum to open the cleft along the fibres, the small seevu kathi paring knife for layering skin from pith and needle-pointing trap throat splints, hardwood alavu palagai strip gauges of tamarind, vaagai, neem or iluppai with paired blades, pins or slots for width and thickness, nail-board gauges, kottapuli mallet, oosi awl and wedges, forged by the village kollan smith.",
        "summary_ta": "மேதர் நெசவாளரின் கருவிகள்: முள் மூங்கில் வெட்டக் கனமான கொக்கி முனைக் கொடுவாள், இழைகள் வழியே பிளவைத் திறக்கும் தடித்த முதுகுடைய வளைந்த இரும்புப் பிளப்பு அரிவாள், தோலையும் சோற்றையும் பிரிக்கவும் கூடு வாய்ப் பட்டைகளைக் கூராக்கவும் சிறிய சீவுகத்தி, புளி, வாகை, வேம்பு, இலுப்பை மரத்தாலான அகலம் மற்றும் தடிமன் அளக்கும் அளவுப் பலகைகள், கொட்டாப்புளி, ஊசி, ஆப்புகள்; ஊர்க் கொல்லன் வடித்தவை.",
        "sources": [ORAL, "Tamil Nadu Village Blacksmithy and Artisan Tool Surveys"],
    },
    {
        "slug": "concept-bamboo-vascular-bundle-flexural-rigidity-and-silica-rich-culm-durability",
        "category": "concept",
        "name_en": "Bamboo Vascular-Bundle Anatomy, Flexural Rigidity of Thin Splints & Silica-Rich Culm Durability",
        "name_ta": "மூங்கில் நாளக் கற்றை அமைப்பு, மெல்லிய பட்டைகளின் வளைவு விறைப்பு மற்றும் சிலிக்கா நிறைந்த கழியின் நீடித்த உழைப்பு",
        "era": "Modern Era",
        "year_start": 1900,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "The science behind split bamboo basketry: parallel vascular bundles with lignified sclerenchyma fibre caps and no radial rays let a cleft run node to node; a functionally graded wall with 50-60 percent fibre volume at the skin and 15-25 percent at the pith makes outer strips stiffer; flexural rigidity EI = E b t^3 / 12 means halving thickness cuts stiffness eightfold and bending strain t/2R sets the tightest radius, so sub-millimetre splints wrap a fish trap throat as springy cantilevers; epidermal silica phytoliths give wear resistance and dull knives; starch leaching by water seasoning starves Dinoderus borers; and a cow dung clay daub acts as a hygroscopic breathing buffer for granaries.",
        "summary_ta": "பிளந்த மூங்கில் கூடைத் தொழிலின் அறிவியல்: குறுக்குக் கதிர்கள் இல்லாத இணையான நாளக் கற்றைகள் கணுவிலிருந்து கணு வரை பிளவை ஓட விடுகின்றன; தோல் பக்கம் அதிக நார் அடர்த்தி வெளிப் பட்டைகளை விறைப்பாக்குகிறது; வளைவு விறைப்பு தடிமனின் மும்மடிக்கு ஏற்ப மாறுவதால் மெல்லிய பட்டைகள் மீன்கூட்டின் புனல் வாயாக எளிதில் வளைந்து மீள்கின்றன; தோலிலுள்ள சிலிக்கா தேய்மானத்தைத் தடுக்கிறது; நீரில் ஊற வைப்பது மாவுச்சத்தை நீக்கி வண்டுகளைத் தடுக்கிறது; சாண மண் பூச்சு குதிருக்கு ஈரப்பதச் சமநிலை தருகிறது.",
        "sources": [BAMBOO_SCI, "Studies on Bamboo Silica, Starch and Dinoderus Infestation"],
    },
    {
        "slug": "concept-sirkazhi-lower-kollidam-alluvial-floodplain-and-wild-cane-brake-terroir",
        "category": "concept",
        "name_en": "The Sirkazhi Lower Kollidam Alluvial Floodplain & Riverbank Bamboo and Cane-Brake Terroir",
        "name_ta": "சீர்காழி கீழ்க் கொள்ளிட வண்டல் வெள்ளச் சமவெளி மற்றும் ஆற்றங்கரை மூங்கில், நாணல் புதர் நிலவியல்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "The landscape behind Sirkazhi bamboo craft: the Kollidam (Coleroon), the Kaveri's northern flood arm regulated by the Mukkombu Upper Anicut and Cotton's Lower Anicut, running a braided sandy bed to the sea near Pazhaiyar and Pichavaram; silty levees with thorny bamboo clumps kept as living fences and flood guards on canal bunds, naanal reed and elephant-grass cane brakes on the river bed, heavy clay loam samba paddy flats and saline coastal soils; canals and tanks for culm soaking; floodplain murrel, catfish, carp, prawn and crab fisheries; and a humid north-east monsoon climate demanding seasoned bamboo and sealed storage.",
        "summary_ta": "சீர்காழி மூங்கில் தொழிலின் நிலப்பின்னணி: முக்கொம்பு மேலணை மற்றும் கீழணையால் கட்டுப்படுத்தப்படும் காவிரியின் வடக்கு வெள்ளக் கிளையான கொள்ளிடம், பழையாறு மற்றும் பிச்சாவரம் அருகே கடலில் கலக்கிறது; கால்வாய்க் கரைகளில் உயிர் வேலியாகவும் வெள்ளத் தடுப்பாகவும் வளர்க்கப்படும் முள் மூங்கில் புதர்கள், ஆற்றுப் படுகையில் நாணல் புதர்கள், கனமான களிமண் சம்பா வயல்கள், உவர் கடற்கரை மண்; மூங்கில் ஊற வைக்கக் கால்வாய்களும் குளங்களும்; விரால், கெளுத்தி, கெண்டை, இறால், நண்டு மீன்வளம்; ஈரப்பதமான வடகிழக்குப் பருவமழைக் காலநிலை.",
        "sources": [GAZETTEER, "Public Works Department Records on the Kollidam and Lower Anicut", "Soil Survey of the Kaveri Delta"],
    },
    {
        "slug": "concept-sangam-riverine-fishing-lore-and-paddy-storage-basketry-traditions",
        "category": "concept",
        "name_en": "Sangam Riverine Fishing Lore & Paddy-Storage Basketry Traditions of the Chola Delta",
        "name_ta": "சோழ வளநாட்டுச் சங்க கால ஆற்று மீன்பிடி மரபுகள் மற்றும் நெல் சேமிப்புக் கூடை மரபுகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Cultural lore around delta fish traps and granaries: the Tolkappiyam thinai meeting of Marutham farmland and Neithal shore at Sirkazhi; Marutham images of carp and vaalai leaping in paddy water, fish bartered for paddy and egrets in the shallows; Chola praise of a veli yielding a thousand kalam, heaped paddy, temple kalanjiyam and kottaram granaries in inscriptions; bamboo as a Kurinji image linking hill and river; Sirkazhi's twelve Tevaram names including Venupuram the bamboo city; and folk customs such as turmeric-marked new traps, a separate seed-paddy kuthir, re-plastering with cow dung before Pongal and Aadi Perukku river-rise rites.",
        "summary_ta": "டெல்டா மீன்கூடுகளும் குதிர்களும் சார்ந்த பண்பாட்டு மரபுகள்: சீர்காழியில் மருதமும் நெய்தலும் சந்திக்கும் திணை; வயல் நீரில் துள்ளும் கெண்டை, வாளை, நெல்லுக்கு மீன் பண்டமாற்று, குருகுகள் போன்ற மருதப் படிமங்கள்; வேலிக்கு ஆயிரம் கலம் விளையும் சோழ நாடு, நெற்குவியல், கல்வெட்டுகளில் கோயில் களஞ்சியம்; வேணுபுரம் உள்ளிட்ட சீர்காழியின் பன்னிரு தேவாரப் பெயர்கள்; மஞ்சள் இட்ட புதுக் கூடு, தனி விதை நெல் குதிர், பொங்கலுக்கு முன் சாணம் பூசுதல், ஆடிப்பெருக்கு வழிபாடு.",
        "sources": ["Sangam Anthology (Ettuthogai and Pathupattu) Marutham and Neithal Poems", "South Indian Inscriptions: Chola Temple Paddy Endowments", "Tevaram of Thirugnana Sambandar on Sirkazhi"],
    },
    {
        "slug": "institution-sirkazhi-traditional-medhar-basket-weavers-guilds-and-delta-grain-mandis",
        "category": "institution",
        "name_en": "Sirkazhi Traditional Medhar Basket-Weaver Communities & Delta Grain Mandis",
        "name_ta": "சீர்காழி பாரம்பரிய மேதர் கூடை முடைவோர் சமூகங்கள் மற்றும் டெல்டா நெல் மண்டிகள்",
        "era": "Medieval Era to Modern Era",
        "year_start": 1000,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "The makers and markets of Sirkazhi bamboo craft: Medhar (Medara) bamboo-working households, a Backward Classes community of Tamil Nadu, Andhra and Karnataka, organised as family workshops where men fell, soak and split and women pare, plait and sell, in street clusters sharing soaking places under a headman and elders, once paid in harvest paddy by landlord and temple patrons; bamboo bought from bund groves and Forest Department depots; sales at weekly santhais, before fishing seasons, Thai harvest and Pongal, and at Vaitheeswaran Koil festivals; and the paddy trade of commission agents, rice mills, regulated markets and Direct Purchase Centres that reduced home granary storage.",
        "summary_ta": "சீர்காழி மூங்கில் தொழிலின் உருவாக்குநர்களும் சந்தைகளும்: தமிழ்நாடு, ஆந்திரா, கர்நாடகாவில் பிற்படுத்தப்பட்ட வகுப்பாகப் பதிவான மேதர் மூங்கில் தொழில் குடும்பங்கள்; ஆண்கள் வெட்டி ஊற வைத்துப் பிளக்க, பெண்கள் சீவி முடைந்து விற்கும் குடும்பப் பட்டறைகள்; ஊர்த் தலைவர் மற்றும் பெரியோர் கீழ் ஒரே தெருவில் ஊறல் இடங்களைப் பகிரும் குழுக்கள்; வாரச் சந்தைகள், மீன்பிடிப் பருவம், தை அறுவடை, பொங்கல், வைத்தீஸ்வரன் கோயில் திருவிழா விற்பனை; கமிஷன் மண்டி வியாபாரிகள், அரிசி ஆலைகள், ஒழுங்குமுறை விற்பனைக் கூடங்கள், நேரடி நெல் கொள்முதல் நிலையங்கள்.",
        "sources": [ORAL, "Thurston, Castes and Tribes of Southern India (entry Medara)", "Tamil Nadu Civil Supplies Corporation Direct Purchase Centre Records"],
    },
    {
        "slug": "place-sirkazhi-ancient-cholanadu-bamboo-haven",
        "category": "place",
        "name_en": "Sirkazhi: Ancient Cholanadu Bamboo Haven of the Lower Kollidam (Venupuram)",
        "name_ta": "சீர்காழி (வேணுபுரம்): கீழ்க் கொள்ளிடக் கரையின் பழம்பெரும் சோழநாட்டு மூங்கில் நகர்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Sirkazhi (lat 11.2300, lng 79.7300), a temple town and taluk headquarters of Mayiladuthurai district, Tamil Nadu, on the northern edge of the Kaveri delta a few kilometres south of the lower Kollidam and some 20 km from Poompuhar, in Marutham paddy country grading into Neithal coast; home of the Sattainathar Brahmapureeswarar temple and birthplace of Thirugnana Sambandar, known by twelve Tevaram names including Venupuram, the bamboo city; where Medhar weavers on the town's edge still make pari funnel fish traps and cow dung coated nel kuthir paddy granaries from riverbank bamboo.",
        "summary_ta": "சீர்காழி (அட்சரேகை 11.2300, தீர்க்கரேகை 79.7300), தமிழ்நாடு மயிலாடுதுறை மாவட்டத்தின் கோயில் நகரமும் வட்டத் தலைமையிடமும்; காவிரி டெல்டாவின் வடக்கு விளிம்பில் கீழ்க் கொள்ளிடத்திற்குச் சில கிலோமீட்டர் தெற்கே, பூம்புகாரிலிருந்து சுமார் 20 கி.மீ. தொலைவில், மருதம் நெய்தலுடன் கலக்கும் நிலம்; சட்டைநாதர் பிரமபுரீசுவரர் கோயிலும் திருஞானசம்பந்தர் பிறந்த ஊரும்; வேணுபுரம் உள்ளிட்ட பன்னிரு தேவாரப் பெயர்கள் கொண்டது; நகர விளிம்பில் மேதர் நெசவாளர்கள் இன்றும் ஆற்றங்கரை மூங்கிலில் பறி மீன்கூடுகளும் சாணம் பூசிய நெல் குதிர்களும் செய்கின்றனர்.",
        "sources": [GAZETTEER, "Tevaram of Thirugnana Sambandar on Sirkazhi", ORAL],
    },
    {
        "slug": "text-sangam-porunararruppadai-and-sirupanarruppadai-on-riverine-fish-traps-and-baskets",
        "category": "text",
        "name_en": "Sangam Porunararruppadai & Sirupanarruppadai on Riverine Fishing, Paddy Plenty and Baskets",
        "name_ta": "பொருநராற்றுப்படை மற்றும் சிறுபாணாற்றுப்படையில் ஆற்று மீன்பிடி, நெல் வளம் மற்றும் கூடைகள்",
        "era": "Sangam Era",
        "year_start": -300,
        "year_end": 300,
        "thinai": "Marutham",
        "summary_en": "Pathupattu idylls framing the Sirkazhi craft: Porunararruppadai by Mudathama Kanniyar on the Chola Karikal Valavan and the never-failing Kaveri's paddy, sugarcane and fish; Sirupanarruppadai by Nallur Nathathanar on Nalliyakodan of Oymanadu, moving through Neithal fishing towns, Marutham farm towns and Mullai pastures and naming the seven patrons including Pari of Parambu (பாரி, unrelated to the பறி fish trap); and Pattinappalai by Kadiyalur Uruthirangannanar on Puhar's fisherfolk, salt, drying grain and tiger-stamped warehouses; with the caution that the arruppadai poems describe landscapes, not trap-weaving technique, and that pari, kuthir, koodu and oottha are attested in the Tamil Lexicon.",
        "summary_ta": "சீர்காழி மூங்கில் தொழிலின் பின்னணியாகப் பத்துப்பாட்டு நூல்கள்: முடத்தாமக் கண்ணியாரின் பொருநராற்றுப்படை கரிகால் வளவனையும் பொய்யாக் காவிரியின் நெல், கரும்பு, மீன் வளத்தையும் பாடுகிறது; நல்லூர் நத்தத்தனாரின் சிறுபாணாற்றுப்படை ஓய்மானாட்டு நல்லியக்கோடனையும் நெய்தல், மருதம், முல்லை ஊர்களையும் கடையெழு வள்ளல்களையும் பாடுகிறது; கடியலூர் உருத்திரங்கண்ணனாரின் பட்டினப்பாலை புகார் பரதவர், உப்பு, புலிச் சின்னமிட்ட பண்டகசாலைகளை விவரிக்கிறது; பறி, குதிர், கூடு, ஊத்தா சொற்கள் தமிழ்ப் பேரகராதியில் உள்ளன.",
        "sources": ["Pathupattu with Nachchinarkkiniyar's Commentary (U. V. Swaminatha Iyer edition)", LEXICON, "Tolkappiyam Porulathikaram on Thinai"],
    },
]

EDGES = [
    ["technology-riverbank-culm-curing-longitudinal-splitting-and-flexible-reed-paring", "precedes",
     "technology-funnel-throat-wicker-fish-trap-weaving-and-paddy-kuthir-granary-plaiting",
     "Water-seasoned culms cleaved and gauged into graded splints feed the trap and granary weaving stage"],
    ["technology-funnel-throat-wicker-fish-trap-weaving-and-paddy-kuthir-granary-plaiting", "produces",
     "artifact-woven-split-bamboo-pari-fish-traps-and-cylindrical-paddy-kuthirs",
     "Open twining with non-return throats yields pari traps; tight twill plaiting and dung-clay daub yields nel kuthirs"],
    ["technology-riverbank-culm-curing-longitudinal-splitting-and-flexible-reed-paring", "uses",
     "artifact-curved-iron-bamboo-splitting-knives-and-hardwood-strip-gauges",
     "Culms are cleaved with the curved iron knife and pared through hardwood alavu palagai gauges"],
    ["artifact-curved-iron-bamboo-splitting-knives-and-hardwood-strip-gauges", "produces",
     "artifact-woven-split-bamboo-pari-fish-traps-and-cylindrical-paddy-kuthirs",
     "The Medhar toolkit sizes every hoop, wall weaver and throat splint of traps and granaries"],
    ["concept-bamboo-vascular-bundle-flexural-rigidity-and-silica-rich-culm-durability", "explains",
     "technology-riverbank-culm-curing-longitudinal-splitting-and-flexible-reed-paring",
     "Parallel vascular bundles explain straight cleaving; starch leaching explains water seasoning"],
    ["concept-bamboo-vascular-bundle-flexural-rigidity-and-silica-rich-culm-durability", "explains",
     "technology-funnel-throat-wicker-fish-trap-weaving-and-paddy-kuthir-granary-plaiting",
     "EI proportional to t cubed explains springy throat splints; hygroscopic daub explains breathing granaries"],
    ["concept-sirkazhi-lower-kollidam-alluvial-floodplain-and-wild-cane-brake-terroir", "supplies",
     "technology-riverbank-culm-curing-longitudinal-splitting-and-flexible-reed-paring",
     "Bund bamboo groves supply culms and Kollidam channels and tanks supply soaking water"],
    ["concept-sirkazhi-lower-kollidam-alluvial-floodplain-and-wild-cane-brake-terroir", "shapes",
     "artifact-woven-split-bamboo-pari-fish-traps-and-cylindrical-paddy-kuthirs",
     "Floodplain fisheries create demand for traps and the samba paddy economy for granaries"],
    ["concept-sirkazhi-lower-kollidam-alluvial-floodplain-and-wild-cane-brake-terroir", "located_in",
     "place-sirkazhi-ancient-cholanadu-bamboo-haven",
     "The lower Kollidam floodplain is the terroir surrounding Sirkazhi"],
    ["institution-sirkazhi-traditional-medhar-basket-weavers-guilds-and-delta-grain-mandis", "practices",
     "technology-funnel-throat-wicker-fish-trap-weaving-and-paddy-kuthir-granary-plaiting",
     "Medhar household workshops weave the large granaries and finely made funnel traps"],
    ["institution-sirkazhi-traditional-medhar-basket-weavers-guilds-and-delta-grain-mandis", "trades",
     "artifact-woven-split-bamboo-pari-fish-traps-and-cylindrical-paddy-kuthirs",
     "Traps and granaries are sold at santhais, before fishing seasons and the Thai harvest"],
    ["institution-sirkazhi-traditional-medhar-basket-weavers-guilds-and-delta-grain-mandis", "located_in",
     "place-sirkazhi-ancient-cholanadu-bamboo-haven",
     "Medhar weaving clusters stand on the edges of Sirkazhi town and its villages"],
    ["artifact-woven-split-bamboo-pari-fish-traps-and-cylindrical-paddy-kuthirs", "located_in",
     "place-sirkazhi-ancient-cholanadu-bamboo-haven",
     "Pari traps work the drains and side arms around Sirkazhi; kuthirs stand in its farmhouses"],
    ["concept-sangam-riverine-fishing-lore-and-paddy-storage-basketry-traditions", "contextualizes",
     "artifact-woven-split-bamboo-pari-fish-traps-and-cylindrical-paddy-kuthirs",
     "Marutham fish-in-field imagery and Chola paddy plenty frame the trap and granary"],
    ["text-sangam-porunararruppadai-and-sirupanarruppadai-on-riverine-fish-traps-and-baskets", "informs",
     "concept-sangam-riverine-fishing-lore-and-paddy-storage-basketry-traditions",
     "The arruppadai idylls and Pattinappalai supply the classical portrait of delta fishing and paddy"],
    ["text-sangam-porunararruppadai-and-sirupanarruppadai-on-riverine-fish-traps-and-baskets", "mentions",
     "place-sirkazhi-ancient-cholanadu-bamboo-haven",
     "Pattinappalai's Puhar lies some 20 km from Sirkazhi in the same Chola coastal delta"],
]

EDGE_LAYER = "material_culture"
EDGE_ERA = "Sangam Era to Modern Era"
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
                            "lat": 11.2300, "lng": 79.7300,
                            "location": "place-sirkazhi-ancient-cholanadu-bamboo-haven",
                            "batch": "batch76-corpus3"})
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
