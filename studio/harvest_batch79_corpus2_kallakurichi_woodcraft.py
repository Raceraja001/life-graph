#!/usr/bin/env python3
"""
Harvester: Batch 79 Corpus 2 - Ancient Tamil Kallakurichi / Kalrayan Foothills Wild Teakwood & Rosewood
Hand-Carved Comb (Maraseepu) Tooth Slotting & Herbal Oil Seasoning.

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
        "slug": "technology-hardwood-billet-cleaving-fine-tooth-saw-slotting-and-spine-shaping",
        "category": "technology",
        "name_en": "Kallakurichi Hardwood Billet Cleaving, Fine-Tooth Saw Slotting & Spine Shaping (Maraseepu Pal-Arutthal)",
        "name_ta": "மரச்சீப்புக்கான வன்மரக் கட்டை பிளத்தல், நுண்பல் இரம்பத்தால் பல் அறுத்தல் மற்றும் முதுகுத்தண்டு வடிவமைத்தல்",
        "era": "Traditional Practice to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "Kurinji / Mullai",
        "summary_en": "How a Kallakurichi marathatchar carves a wooden maraseepu comb from one piece of hardwood: choosing veppalai (Wrightia tinctoria), rosewood, teak or ebony heartwood billets and air-seasoning them in shade; cleaving (riving) the billet along the grain with a froe and mallet so there is no grain run-out; planing a 4-9 mm blank; scribing the tooth-root line with a marking gauge and stepping the pitch with a spacing stick; hand-sawing parallel kerfs with a fine tenon back-saw kept parallel to the grain; cutting the double-edged eervali nit comb with a coarse row and a hair-fine 0.6-1 mm pitch row either side of a thick central spine; rounding tooth roots with needle files, bevelling tips, and shaping and relief-carving the spine with drawknife, rasp and scraper.",
        "summary_ta": "கள்ளக்குறிச்சி மரத்தச்சர் ஒரே வன்மரத் துண்டிலிருந்து மரச்சீப்பு செய்யும் முறை: வெப்பாலை, ஈட்டி, தேக்கு, கருங்காலி வைரமரக் கட்டைகளைத் தேர்ந்து நிழலில் உலர்த்துதல்; இழை திசையிலேயே பிளப்புக் கத்தியும் கொட்டாப்புளியும் கொண்டு கட்டையைப் பிளத்தல்; மெல்லிய பலகையாக இழைத்தல்; அளவுகோலால் பல் இடைவெளி குறித்தல்; நுண்பல் முதுகு இரம்பத்தால் இழைக்கு இணையாகப் பல் அறுத்தல்; நடு முதுகின் இருபுறமும் பெரும்பல்லும் நுண்பல்லும் கொண்ட ஈர்வலி வெட்டுதல்; பல் அடியை அரத்தால் உருட்டி, நுனியைச் சாய்த்து, முதுகைச் செதுக்கி வடிவமைத்தல்.",
        "sources": [
            "Office of the Development Commissioner (Handicrafts), Tamil Nadu wood-carving cluster notes",
            "Hoadley, Understanding Wood (2000)",
            "Field accounts of Tamil Nadu wooden-comb workshops"
        ],
        "file": "technology-hardwood-billet-cleaving-fine-tooth-saw-slotting-and-spine-shaping.md",
    },
    {
        "slug": "technology-neem-and-sesame-oil-immersion-curing-and-leaf-sandpaper-burnishing",
        "category": "technology",
        "name_en": "Neem & Sesame Oil Immersion Curing and Leaf-Sandpaper Burnishing of Wooden Combs (Ennai Ooral & Ilai Theyppu)",
        "name_ta": "வேப்பெண்ணெய்–நல்லெண்ணெய் சூடான ஊறல் பதப்படுத்தலும் உலக்கை இலந்தை இலைத் தேய்ப்பு மெருகேற்றலும்",
        "era": "Traditional Practice to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "Kurinji / Mullai",
        "summary_en": "Finishing of the sawn wooden comb: warming cold-pressed sesame oil (nallennai) with 10-30% neem seed oil (veppennai) and herbs such as karisalankanni, hibiscus, curry leaf and vetiver to 60-90 C; immersing the combs until air and moisture stop bubbling out, an optional overnight cold soak that draws oil deeper, wiping between the teeth and shade-curing for one to three weeks while the semi-drying sesame oil oxidises and cross-links; the oil slows moisture cycling so fine teeth do not check and splinter, binds loose fibres and its neem limonoids deter powder-post beetles and termites; then burnishing with rough silica-studded ulakkai-ilanthai sandpaper leaves (Ziziphus and sandpaper-fig Ficus hispida type leaves), leaf strips drawn through each gap, and a final rub with a smooth Gomukhi river pebble; hair-pull, ring and spring tests.",
        "summary_ta": "அறுத்த மரச்சீப்பைப் பதப்படுத்துதல்: செக்கு நல்லெண்ணெயுடன் வேப்பெண்ணெய், கரிசலாங்கண்ணி, செம்பருத்தி இலை, கறிவேப்பிலை, வெட்டிவேர் சேர்த்து மிதமாகச் சூடாக்குதல்; குமிழ்கள் நிற்கும் வரை சீப்புகளை எண்ணெயில் ஊறவைத்தல்; இரவு முழுதும் ஆறும் எண்ணெயில் வைத்தல்; பற்களிடையே துடைத்து, நிழலில் ஒன்று முதல் மூன்று வாரம் உலர்த்துதல்; எண்ணெய் ஈரப்பத மாற்றத்தைக் குறைத்து நுண்பற்கள் பிளவுபடாமல் காக்கும், வேப்பெண்ணெய் மரத்துளைப்பான் பூச்சிகளை விரட்டும்; பின் சொரசொரப்பான உலக்கை இலந்தை இலைகளால் தேய்த்து, கோமுகி ஆற்றுக் கூழாங்கல்லால் மெருகேற்றுதல்.",
        "sources": [
            "Hoadley, Understanding Wood, on oil finishes",
            "Schmutterer (ed.), The Neem Tree (1995)",
            "Tamil household and Siddha thailam preparation practice"
        ],
        "file": "technology-neem-and-sesame-oil-immersion-curing-and-leaf-sandpaper-burnishing.md",
    },
    {
        "slug": "artifact-kallakurichi-hand-carved-wooden-maraseepu-combs-and-nit-pickers",
        "category": "artifact",
        "name_en": "Kallakurichi Hand-Carved Wooden Maraseepu Combs & Eervali Nit-Pickers",
        "name_ta": "கள்ளக்குறிச்சி கைவேலை மரச்சீப்புகளும் ஈர்வலிகளும்",
        "era": "Traditional to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "Kurinji / Mullai",
        "summary_en": "The finished Kallakurichi wooden comb family in rosewood, veppalai, teak and ebony: the double-edged eervali nit comb with a coarse and a hair-fine row either side of a thick spine, the wide-tooth perum-pal detangler, the handled kai-seepu, the crescent pirai bun comb, the child's comb, and ebony nit-picker and parting sticks; anatomy of spine, teeth and thick shoulder teeth; spines carved with parrots, peacocks, annam swans, lotus and creepers; marks of a good comb - even pitch, straight grain down each tooth, smooth tips, sound fine side, dry cured oil; use on oiled hair, morning nit-combing of children, the bridal comb-mirror-kumkum toilette set of the seer varisai; care and the market at weekly sandhai, festivals, Poompuhar and online.",
        "summary_ta": "கள்ளக்குறிச்சி ஈட்டி, வெப்பாலை, தேக்கு, கருங்காலி மரச்சீப்பு வகைகள்: தடித்த நடு முதுகின் இருபுறமும் பெரும்பல்லும் நுண்பல்லும் கொண்ட ஈர்வலி, அகன்ற பல் கொண்ட பெரும்பல் சீப்பு, கைப்பிடிச் சீப்பு, கொண்டையில் செருகும் பிறைச் சீப்பு, குழந்தைச் சீப்பு, ஈர் குத்தி வகிடு குச்சி; கிளி, மயில், அன்னம், தாமரை, கொடி செதுக்கிய முதுகு; நல்ல சீப்பின் அடையாளங்கள்; எண்ணெய் தடவிய கூந்தலில் பயன்பாடு, குழந்தைகளுக்கு ஈர் வாருதல், சீர்வரிசையில் சீப்பு–கண்ணாடி–குங்குமச் சிமிழ் ஒப்பனைத் தொகுப்பு.",
        "sources": [
            "Office of the Development Commissioner (Handicrafts), Tamil Nadu wood-craft documentation",
            "Ethnographic accounts of Tamil hair care"
        ],
        "file": "artifact-kallakurichi-hand-carved-wooden-maraseepu-combs-and-nit-pickers.md",
    },
    {
        "slug": "artifact-slender-tenon-saws-iron-drawknives-and-hardwood-bench-clamps",
        "category": "artifact",
        "name_en": "Comb-Carver's Slender Tenon Saws, Iron Drawknives & Hardwood Bench Clamps",
        "name_ta": "மெல்லிய முதுகு இரம்பங்கள், இரும்பு இழுப்புக் கத்திகள் மற்றும் வன்மரப் பணிமேசைப் பிடிகள்",
        "era": "Traditional to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "Kurinji / Mullai",
        "summary_en": "The Kallakurichi comb carver's toolkit: slender back-saws (tenon saws) with folded brass or iron backs, 14-24 teeth per inch and almost no set; the thinnest eervali saw re-toothed from clock-spring or hacksaw steel cutting 0.3-0.5 mm kerfs; bow, fret and cross-cut saws; saw sharpening with a triangular file in a split-wood saw vice; froe or wedge-knife (pilappu-kathi) and tamarind or vaagai mallet (kottapuli) for riving; two-handled iron drawknife (izhuppu-kathi), spokeshave, wooden plane, rasps, needle files, card scraper, carving chisels and gouges; marking gauge, dividers and spacing stick; the low floor bench with bench stop, wedged hardwood jaw clamp (pidi-kattai), saw guide and depth-stop batten; tools forged by the village kollar and worshipped on Ayudha Puja.",
        "summary_ta": "கள்ளக்குறிச்சி சீப்புச் செதுக்குநரின் கருவிகள்: பித்தளை அல்லது இரும்பு முதுகு கொண்ட மெல்லிய முதுகு இரம்பங்கள்; கடிகாரச் சுருள் எஃகிலிருந்து செய்த மிக மெல்லிய ஈர்வலி இரம்பம்; வில் இரம்பம், துளை இரம்பம்; முக்கோண அரத்தால் இரம்பம் தீட்டுதல்; பிளப்புக் கத்தி, புளிய அல்லது வாகை மரக் கொட்டாப்புளி; இருகைப்பிடி இரும்பு இழுப்புக் கத்தி, இழைப்புளி, அரம், சுரண்டி, உளிகள்; அளவுகோல், கவராயம்; தரையில் அமரும் தாழ்ந்த பணிமேசை, ஆப்பு அடித்து இறுக்கும் வன்மரப் பிடிக்கட்டை; ஊர்க் கொல்லர் அடித்த கருவிகள், ஆயுத பூசை வழிபாடு.",
        "sources": [
            "Office of the Development Commissioner (Handicrafts), Tamil Nadu wood-craft tool kits",
            "Hand-tool woodworking literature on back-saw geometry and saw set"
        ],
        "file": "artifact-slender-tenon-saws-iron-drawknives-and-hardwood-bench-clamps.md",
    },
    {
        "slug": "concept-lignocellulosic-grain-orientation-anti-static-hair-tribology-and-tooth-deflection",
        "category": "concept",
        "name_en": "Lignocellulosic Grain Orientation, Anti-Static Wooden Comb Hair Tribology & Tooth Cantilever Deflection",
        "name_ta": "மர இழை திசை அமைப்பு, நிலைமின்னல் இல்லாத முடி உராய்வியல் மற்றும் சீப்புப் பல் வளைவு இயக்கவியல்",
        "era": "Modern Scientific Explanation",
        "year_start": 1900,
        "year_end": 2026,
        "thinai": "Kurinji / Mullai",
        "summary_en": "Physics of the wooden comb: wood as a cellulose microfibril, hemicellulose and lignin fibre composite whose longitudinal elastic modulus (10-20 GPa) and tensile strength are 10-20 times the radial and tangential values, so teeth must run along the grain; grain run-out and the Hankinson relation explain why billets are cleaved not sawn, and lower radial shrinkage favours quarter-sawn blanks; each tooth is a cantilever with deflection F L^3 / 3EI and root stress 6FL/bh^2, so halving thickness makes it eight times more flexible, which limits eervali fine teeth to short lengths in dense ebony and rosewood and makes rounded roots essential; triboelectric series - wood sits near hair while PVC and polyethylene plastic combs charge hair and cause flyaway, and the hygroscopic 8-12% moisture of oil-cured wood leaks charge away and lowers cuticle friction.",
        "summary_ta": "மரச்சீப்பின் இயற்பியல்: செல்லுலோஸ், ஹெமிசெல்லுலோஸ், லிக்னின் கொண்ட மரம் இழை திசையில் குறுக்குத் திசையைவிடப் பத்து முதல் இருபது மடங்கு உறுதியானது, ஆகவே பற்கள் இழை திசையில் இருக்க வேண்டும்; இழைச் சாய்வு வலிமையைக் குறைப்பதால் கட்டை அறுக்கப்படாமல் பிளக்கப்படுகிறது; ஒவ்வொரு பல்லும் ஒரு தொங்குவிட்டம், தடிமனைப் பாதியாக்கினால் எட்டு மடங்கு வளையும், ஆகவே ஈர்வலி நுண்பற்கள் குட்டையாகவும் அடர்ந்த மரத்திலும் செய்யப்படுகின்றன; உராய்வு மின்னூட்ட வரிசையில் மரம் முடிக்கு அருகில் உள்ளது, நெகிழிச் சீப்புகள் முடியில் நிலைமின்னல் உண்டாக்குகின்றன, ஈரப்பதம் கொண்ட எண்ணெய் மரம் மின்னூட்டத்தைக் கசியவிடுகிறது.",
        "sources": [
            "USDA Forest Products Laboratory, Wood Handbook",
            "Robbins, Chemical and Physical Behavior of Human Hair",
            "Gere and Timoshenko, Mechanics of Materials"
        ],
        "file": "concept-lignocellulosic-grain-orientation-anti-static-hair-tribology-and-tooth-deflection.md",
    },
    {
        "slug": "concept-kallakurichi-kalrayan-hills-deciduous-timber-and-gomukhi-basin-terroir",
        "category": "concept",
        "name_en": "Kallakurichi Kalrayan Hills Deciduous Timber & Gomukhi Basin Woodcraft Terroir",
        "name_ta": "கள்ளக்குறிச்சி கல்வராயன் மலை இலையுதிர் காட்டு மரவளமும் கோமுகி ஆற்றுப்படுகை நிலச்சூழலும்",
        "era": "Geological to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Kurinji / Mullai",
        "summary_en": "The terroir behind Kallakurichi woodcraft: the Kalrayan Hills Eastern Ghats massif up to about 1,000 m with Malayali hill villages, charnockite and gneiss geology, dry and moist deciduous forest and thorn scrub; the Gomukhi river dammed near Kachirayapalayam and the Manimukta river flowing east to the Vellar; the Kurinji-Mullai-Marutham gradient from hill forest to paddy and sugarcane plain; a north-east monsoon climate whose long dry season suits slow shade seasoning; the timber palette of veppalai Wrightia tinctoria, rosewood Dalbergia latifolia, teak, Diospyros ebony, sandalwood, vengai, vaagai, neem and tamarind, slow-grown and rich in extractives; supply, oil and market links; sandalwood and rosewood controls and forest conservation.",
        "summary_ta": "கள்ளக்குறிச்சி மரவேலையின் நிலச்சூழல்: சுமார் ஆயிரம் மீட்டர் உயரமுள்ள கல்வராயன் மலை, மலையாளி மலைக் கிராமங்கள், இலையுதிர் காடுகளும் முட்புதர்களும்; கச்சிராயபாளையம் அருகே அணை கட்டப்பட்ட கோமுகி ஆறு, மணிமுக்தா ஆறு; மலைக்காட்டிலிருந்து நெல், கரும்பு வயல் வரை குறிஞ்சி–முல்லை–மருதம் நில அமைப்பு; நீண்ட வறண்ட பருவம் மரத்தை நிழலில் மெதுவாக உலர்த்த உதவும்; வெப்பாலை, ஈட்டி, தேக்கு, கருங்காலி, சந்தனம், வேங்கை, வாகை, வேம்பு, புளி மரங்கள்; சந்தன, ஈட்டி மரக் கட்டுப்பாடுகள்.",
        "sources": [
            "Tamil Nadu Forest Department working plans",
            "South Arcot and Villupuram District Gazetteers",
            "Gamble, Flora of the Presidency of Madras"
        ],
        "file": "concept-kallakurichi-kalrayan-hills-deciduous-timber-and-gomukhi-basin-terroir.md",
    },
    {
        "slug": "concept-traditional-marathatchar-wood-turners-guilds-and-bridal-toilette-gift-lore",
        "category": "concept",
        "name_en": "Traditional Marathatchar Wood-Workers' Guilds & Bridal Toilette Seer Varisai Gift Lore",
        "name_ta": "மரத்தச்சர் மரவினைஞர் மரபுக் குழுக்களும் மணப்பெண் ஒப்பனைச் சீர்வரிசைப் பரிசு மரபுகளும்",
        "era": "Sangam Period to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Kurinji / Mullai",
        "summary_en": "The social world of the comb carvers: the marathatchar wood-workers as one of the five Kammalar Viswakarma crafts with kollar, kannar, kal-thachar and thattar, descent from Viswakarma, the Sangam tachchan chariot-maker, apprenticeship from sweeping and saw-sharpening to cutting the fine eervali side, temple cars, doors and combs from offcuts; Ayudha Puja tool worship and the Vijayadasami first kerf, tree-felling rites; the bride's seer varisai gift trays with a carved rosewood or ebony comb, mirror, kumkum chimizh and oil bottle, bridal hair oiling, braiding with jasmine and the valaikappu baby-shower hair dressing; folk beliefs that combs are not lent, that hair is not combed at dusk, that a broken comb is an ill omen, and the eervali proverb for thorough work.",
        "summary_ta": "சீப்புச் செதுக்குநரின் சமூக உலகம்: கொல்லர், கன்னார், கல்தச்சர், தட்டார் ஆகியோருடன் ஐந்தொழில் கம்மாளர் விஸ்வகர்மா மரபின் மரத்தச்சர்; சங்க காலத் தேர் செய்யும் தச்சன்; பயிற்சி முறை; தேர், கதவு, மீதி மரத்தில் சீப்பு; ஆயுத பூசை, விஜயதசமி முதல் அறுப்பு; மணப்பெண் வீட்டார் அனுப்பும் சீர்வரிசைத் தட்டுகளில் செதுக்கிய ஈட்டி மரச் சீப்பு, கண்ணாடி, குங்குமச் சிமிழ்; மணப்பெண்ணுக்கு எண்ணெய் தடவி மல்லிகையுடன் சடை பின்னுதல், வளைகாப்பு; சீப்பை இரவல் தரக்கூடாது, அந்தி நேரத்தில் தலை வாரக்கூடாது, உடைந்த சீப்பு அபசகுனம் என்ற நம்பிக்கைகள்.",
        "sources": [
            "Thurston and Rangachari, Castes and Tribes of Southern India (1909), Kammalan",
            "Puranaanuru references to the tachchan",
            "Ethnographic literature on Tamil wedding seer varisai"
        ],
        "file": "concept-traditional-marathatchar-wood-turners-guilds-and-bridal-toilette-gift-lore.md",
    },
    {
        "slug": "institution-kallakurichi-traditional-comb-carvers-guilds-and-forest-timber-mandis",
        "category": "institution",
        "name_en": "Kallakurichi Traditional Comb Carvers' Guilds & Forest Timber Mandis",
        "name_ta": "கள்ளக்குறிச்சி மரபுச் சீப்புச் செதுக்குநர் குழுக்களும் காட்டு மரச் சந்தைகளும்",
        "era": "Pre-colonial to Modern Era",
        "year_start": 1600,
        "year_end": 2026,
        "thinai": "Kurinji / Mullai",
        "summary_en": "How the Kallakurichi comb trade is organised: family pattarai workshops of marathatchar carvers with division of labour, a local Viswakarma caste council, and trader advances that tie carvers to fixed prices; timber supply from pre-colonial hill rights and the Kalrayan jagir (abolished in the 1970s) to Madras reserved forests, Tamil Nadu Forest Department timber depot auctions, licensed private mara mandi timber yards in Kallakurichi, Chinnasalem and Villupuram, transit passes for rosewood and state-auctioned sandalwood; selling through the weekly sandhai, temple festivals at Tirukoilur and Koovagam, wholesalers, Poompuhar, artisan identity cards, handicraft cooperative societies, the Kallakurichi wood carving GI effort and online shops; pressures from plastic and factory combs, timber costs, middlemen and young people leaving the craft.",
        "summary_ta": "கள்ளக்குறிச்சி சீப்புத் தொழிலின் அமைப்பு: மரத்தச்சர் குடும்பப் பட்டறைகள், உள்ளூர் விஸ்வகர்மா சாதிச் சங்கம், வணிகர் முன்பணம்; மலை உரிமைகள், கல்வராயன் ஜாகீர், காப்புக் காடுகள், வனத்துறை மரக் கிடங்கு ஏலங்கள், கள்ளக்குறிச்சி, சின்னசேலம், விழுப்புரம் மர மண்டிகள், ஈட்டி மரத்துக்கான அனுமதிச் சீட்டு; வாரச் சந்தை, திருக்கோவிலூர், கூவாகம் திருவிழாக்கள், பூம்புகார், கைவினைஞர் அடையாள அட்டை, கூட்டுறவுச் சங்கங்கள், இணைய விற்பனை; நெகிழிச் சீப்புகள், மர விலை, இடைத்தரகர் ஆகிய சவால்கள்.",
        "sources": [
            "Office of the Development Commissioner (Handicrafts), Tamil Nadu artisan documentation",
            "Poompuhar (TNHDC) wood-carving product descriptions",
            "Tamil Nadu Forest Department timber depot procedures"
        ],
        "file": "institution-kallakurichi-traditional-comb-carvers-guilds-and-forest-timber-mandis.md",
    },
    {
        "slug": "place-kallakurichi-ancient-nadunadu-woodcraft-haven",
        "category": "place",
        "name_en": "Kallakurichi - Ancient Nadunadu Woodcraft Haven",
        "name_ta": "கள்ளக்குறிச்சி — பண்டைய நடுநாட்டு மரவேலைக் கலைத்தலம்",
        "era": "Sangam Period to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Kurinji / Mullai",
        "summary_en": "Kallakurichi town (lat 11.73, lng 78.96), headquarters of Kallakurichi District formed from Villupuram in 2019, on the plain below the eastern face of the Kalrayan Hills near the Gomukhi dam and the Manimukta river, in historic Nadunadu between the Chola country and Tondaimandalam; Sangam-era Malaiyaman chiefs of nearby Tirukoilur including the patron Malaiyaman Thirumudi Kari praised by Kapilar, Pallava-Chola frontier, Vijayanagara, Gingee and Arcot rule, British South Arcot and the Kalrayan jagir; carvers' streets making temple cars (ther), doors, panels, figures and combs, timber yards and weekly markets; nearby Tirukoilur, Koovagam, Kalrayan waterfalls, Chinnasalem and Ulundurpet.",
        "summary_ta": "கள்ளக்குறிச்சி நகரம், 2019இல் விழுப்புரத்திலிருந்து பிரிக்கப்பட்ட மாவட்டத்தின் தலைநகர்; கல்வராயன் மலையின் கிழக்கு அடிவாரச் சமவெளியில், கோமுகி அணைக்கும் மணிமுக்தா ஆற்றுக்கும் அருகில், சோழ நாட்டுக்கும் தொண்டை மண்டலத்துக்கும் இடைப்பட்ட நடுநாட்டில் உள்ளது; அருகிலுள்ள திருக்கோவிலூரை ஆண்ட சங்க கால மலையமான் தலைவர்கள், கபிலர் பாடிய மலையமான் திருமுடிக்காரி; தேர், கதவு, சிற்பங்கள், சீப்புகள் செய்யும் மரத்தச்சர் தெருக்கள், மர மண்டிகள், வாரச் சந்தை; அருகில் திருக்கோவிலூர், கூவாகம், சின்னசேலம், உளுந்தூர்பேட்டை.",
        "sources": [
            "South Arcot and Villupuram District Gazetteers",
            "Government of Tamil Nadu, Kallakurichi District profile",
            "Puranaanuru poems on Malaiyaman Thirumudi Kari"
        ],
        "file": "place-kallakurichi-ancient-nadunadu-woodcraft-haven.md",
    },
    {
        "slug": "text-classical-tamil-corpus-and-folklore-on-maraseepu-hair-grooming-and-scented-oils",
        "category": "text",
        "name_en": "Classical Tamil Corpus & Folklore on Maraseepu Hair Grooming and Scented Hair Oils",
        "name_ta": "மரச்சீப்பு, கூந்தல் ஒப்பனை, நறுமண எண்ணெய் பற்றிய செவ்வியல் தமிழ் இலக்கியமும் நாட்டார் மரபும்",
        "era": "Sangam Period to Modern Folklore",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Kurinji / Mullai",
        "summary_en": "Literary and folk sources on Tamil hair care: Sangam akam poems praising dark, long, fragrant kuntal hair likened to rain clouds and peacock tails, Kapilar's Kurinjippattu list of hill flowers worn in the hair, drying washed hair over akil agarwood smoke and sandal paste, the five-part aimpal hair dressing explained by medieval commentators, unoiled hair as a sign of separation and Kannagi's grief; Madhavi's bath and toilette in the Cilappatikaram; Siddha thailam hair oils of karisalankanni, nellikkai, hibiscus, neem-camphor and vetiver in sesame or coconut, the Saturday and Deepavali ennai kuliyal oil bath with seeyakkai; folk proverbs on going over something with an eervali, lice and nit rhymes, lullabies and bridal hair-dressing songs.",
        "summary_ta": "தமிழ்க் கூந்தல் பராமரிப்பு பற்றிய இலக்கிய, நாட்டார் சான்றுகள்: கார்மேகம், மயில் தோகை போன்ற நீண்ட நறுமணக் கூந்தலைப் புகழும் சங்க அகப் பாடல்கள்; கபிலரின் குறிஞ்சிப்பாட்டில் கூந்தலில் சூடும் மலர்கள்; அகில் புகையில் கூந்தல் உலர்த்துதல்; ஐம்பால் கூந்தல் ஒப்பனை; சிலப்பதிகாரத்தில் மாதவியின் நீராடல், ஒப்பனை; கரிசலாங்கண்ணி, நெல்லிக்காய், செம்பருத்தி, வேப்பிலை கற்பூரத் தைலங்கள்; சனிக்கிழமை, தீபாவளி எண்ணெய்க் குளியல், சீயக்காய்; ஈர்வலி பழமொழிகள், பேன் ஈர் பாடல்கள், தாலாட்டுகள், மணப்பெண் தலை அலங்காரப் பாடல்கள்.",
        "sources": [
            "Kurinjippattu (Pattuppattu), Kapilar; U. V. Swaminatha Iyer edition",
            "Cilappatikaram, Ilango Adigal; trans. R. Parthasarathy (1993)",
            "Hart and Heifetz (trans.), Puranaanuru (1999)"
        ],
        "file": "text-classical-tamil-corpus-and-folklore-on-maraseepu-hair-grooming-and-scented-oils.md",
    },
]

T1 = "technology-hardwood-billet-cleaving-fine-tooth-saw-slotting-and-spine-shaping"
T2 = "technology-neem-and-sesame-oil-immersion-curing-and-leaf-sandpaper-burnishing"
A1 = "artifact-kallakurichi-hand-carved-wooden-maraseepu-combs-and-nit-pickers"
A2 = "artifact-slender-tenon-saws-iron-drawknives-and-hardwood-bench-clamps"
C1 = "concept-lignocellulosic-grain-orientation-anti-static-hair-tribology-and-tooth-deflection"
C2 = "concept-kallakurichi-kalrayan-hills-deciduous-timber-and-gomukhi-basin-terroir"
C3 = "concept-traditional-marathatchar-wood-turners-guilds-and-bridal-toilette-gift-lore"
I1 = "institution-kallakurichi-traditional-comb-carvers-guilds-and-forest-timber-mandis"
P1 = "place-kallakurichi-ancient-nadunadu-woodcraft-haven"
X1 = "text-classical-tamil-corpus-and-folklore-on-maraseepu-hair-grooming-and-scented-oils"

# (source, relation, target, layer, era, description, evidence)
EDGES = [
    (T1, "precedes", T2, "material_culture", "Traditional to Modern Era",
     "Sawn and shaped combs go on to hot oil curing and leaf burnishing", "Workshop Practice"),
    (T1, "uses", A2, "material_culture", "Traditional to Modern Era",
     "Froe, mallet, drawknife, tenon and eervali saws and the wedged bench clamp cleave, slot and shape the comb", "Workshop Practice"),
    (T2, "uses", A2, "material_culture", "Traditional to Modern Era",
     "Scrapers and the bench prepare surfaces before oil immersion and burnishing", "Workshop Practice"),
    (T1, "produces", A1, "material_culture", "Traditional to Modern Era",
     "Cloven, hand-slotted blanks become eervali, detangling, handled and crescent combs", "Craft Documentation"),
    (T2, "produces", A1, "material_culture", "Traditional to Modern Era",
     "Neem-sesame curing and leaf burnishing give the finished comb its splinter-free glide", "Craft Documentation"),
    (C1, "explains", T1, "knowledge", "Modern Era",
     "Wood anisotropy and grain run-out explain cleaving and along-grain tooth slotting", "Wood Science Literature"),
    (C1, "explains", A1, "knowledge", "Modern Era",
     "Cantilever deflection and triboelectric behaviour explain tooth sizes and static-free grooming", "Materials and Hair Science"),
    (C1, "explains", T2, "knowledge", "Modern Era",
     "Moisture exchange and fibre binding explain why oil curing stops fine teeth splintering", "Wood Science Literature"),
    (C2, "supplies", T1, "geography", "Traditional to Modern Era",
     "Kalrayan deciduous forests supply veppalai, rosewood, teak and ebony billets", "Forest Working Plans"),
    (C2, "shapes", I1, "economy", "Pre-colonial to Modern Era",
     "Hill forest rights, jagir and reserved forests shape the timber supply chain", "District Gazetteer"),
    (C2, "located_in", P1, "geography", "Geological to Modern Era",
     "The Kalrayan Hills and Gomukhi basin frame the town of Kallakurichi", "District Gazetteer"),
    (C3, "practices", T1, "social", "Traditional to Modern Era",
     "Marathatchar lineages pass down billet cleaving and eervali slotting by apprenticeship", "Ethnography"),
    (C3, "contextualizes", A1, "social", "Traditional to Modern Era",
     "Carved combs are gifted in the bridal seer varisai toilette set", "Ethnography"),
    (C3, "contextualizes", I1, "social", "Traditional to Modern Era",
     "Kammalar caste bodies and family pattarai underlie the comb carvers' guilds", "Ethnography"),
    (I1, "located_in", P1, "geography", "Pre-colonial to Modern Era",
     "Workshops, timber yards and weekly markets operate in and around Kallakurichi", "Handicrafts Documentation"),
    (I1, "trades", A1, "economy", "Traditional to Modern Era",
     "Combs are sold at the sandhai, festivals, Poompuhar and online", "Handicrafts Documentation"),
    (T1, "located_in", P1, "geography", "Traditional to Modern Era",
     "Comb slotting is practised in Kallakurichi carvers' workshops", "Field Documentation"),
    (A1, "located_in", P1, "geography", "Traditional to Modern Era",
     "Maraseepu combs are a product of the Kallakurichi woodcraft workshops", "Field Documentation"),
    (X1, "documents", C3, "literary", "Sangam Period to Modern Folklore",
     "Folk songs and proverbs record comb beliefs and bridal hair-dressing customs", "Folklore Collections"),
    (X1, "documents", T2, "literary", "Sangam Period to Modern Folklore",
     "Siddha thailam traditions parallel the herbal oils used to cure combs", "Siddha Texts"),
    (X1, "associated_with", P1, "literary", "Sangam Period",
     "Malaiyaman chiefs of nearby Tirukoilur are praised in Sangam poems by Kapilar", "Puranaanuru"),
    (A1, "associated_with", "artifact-eervali-pallari-keratin-grooming-combs-podimattai-snuff-boxes-and-mai-kudam", "material_culture", "Traditional to Modern Era",
     "Wooden and horn eervali combs are parallel Tamil grooming traditions", "Craft Comparison"),
    (T1, "associated_with", "technology-eervali-double-edged-comb-tooth-sawing-and-muthu-chippi-fretwork-inlay", "material_culture", "Traditional to Modern Era",
     "Shared double-edged fine-tooth sawing technique in wood and horn", "Craft Comparison"),
    (C1, "associated_with", "concept-anti-static-keratin-hair-tribology-and-eervali-fine-tooth-comb-biomechanics", "knowledge", "Modern Era",
     "Wood and keratin combs compared for static and tooth mechanics", "Materials Science"),
    (C2, "associated_with", "artifact-lacquered-veppalai-anjaraipetti-spice-boxes-marapachi-wooden-toys-and-choppu-ware", "material_culture", "Traditional to Modern Era",
     "Veppalai (Wrightia tinctoria) is shared by comb carvers and lacquer-ware turners", "Craft Comparison"),
    (X1, "associated_with", "text-periplus-and-sangam-corpus-on-aamai-odu-tortoiseshell-and-seeppu-combs", "literary", "Sangam Period",
     "Companion text node on tortoiseshell seeppu combs in the classical record", "Literary Comparison"),
    (X1, "associated_with", "artifact-keezhadi-carved-ivory-dice-combs-hairpins-and-ear-ornaments", "literary", "Early Historic Period",
     "Excavated Keezhadi ivory combs attest fine combs in the early Tamil country", "Archaeological Record"),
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
                 "batch": 79, "corpus": 2}
        if d["category"] == "place":
            props.update({"lat": 11.7300, "lng": 78.9600,
                          "region": "Kurinji / Mullai, Gomukhi River / Kalrayan Foothills, Kallakurichi District"})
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
