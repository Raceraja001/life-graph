#!/usr/bin/env python3
"""
Harvester: Batch 79 Corpus 1 - Ancient Tamil Avinashi / Tiruppur Rainfed Cotton (Paruthi)
Ginning, Roller Churka Seed Separation & Spindle Sliver Drafting.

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
        "slug": "technology-rainfed-karisal-cotton-boll-harvesting-and-roller-churka-ginning",
        "category": "technology",
        "name_en": "Avinashi Rainfed Karisal Cotton (Paruthi) Boll Harvesting & Two-Roller Churka Ginning",
        "name_ta": "அவிநாசி மானாவாரி கரிசல் பருத்திக் காய் பறித்தல் மற்றும் இரு உருளை சர்க்கா பருத்தி அரைத்தல்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "First links of the Avinashi cotton chain: rainfed maanaavaari indigenous tree-cotton Gossypium arboreum and herbaceum (naattu paruthi) sown in the Purattasi-Aippasi rains on karisal black soil with sorghum and pulses, hand-picked lock by lock by women in 4-6 rounds after the dew dries and sun-dried on the threshing floor; then ginned on the hand-cranked two-roller wooden churka whose counter-rotating worm-geared rollers pinch the lint and shear it from the seed, which is too thick to pass the nip, giving uncut full-staple lint at about 30-35% outturn and cotton seed for cattle; the ancestor of Tiruppur's double-roller ginning factories.",
        "summary_ta": "அவிநாசிப் பருத்திச் சங்கிலியின் முதல் கட்டங்கள்: கரிசல் மண்ணில் புரட்டாசி-ஐப்பசி மழையில் சோளம், பயறுகளுடன் விதைக்கப்படும் மானாவாரி நாட்டுப் பருத்தி; பனி காய்ந்த பின் பெண்கள் 4-6 சுற்றுகளில் காய்களிலிருந்து பஞ்சைப் பறித்து, களத்தில் வெயிலில் உலர்த்துதல்; பின்னர் கையால் சுழற்றும் இரு உருளை மரச் சர்க்காவில் எதிர் திசையில் சுழலும் உருளைகள் பஞ்சைக் கவ்வி இழுத்து, இடைவெளியைக் கடக்க முடியாத கொட்டையிலிருந்து பிரித்தல்; மாட்டுத் தீவனமாகப் பருத்திக் கொட்டை.",
        "sources": [
            "Oral Testimony of Avinashi and Tiruppur Cotton Farmers and Khadi Ginners",
            "F. A. Nicholson, Manual of the Coimbatore District (1887)",
            "Francis Buchanan, A Journey from Madras through Mysore, Canara and Malabar (1807)"
        ],
        "file": "technology-rainfed-karisal-cotton-boll-harvesting-and-roller-churka-ginning.md",
    },
    {
        "slug": "technology-bow-string-lint-carding-and-palm-leaf-sliver-drafting",
        "category": "technology",
        "name_en": "Avinashi Bow-String Lint Carding (Villadithal) & Palm-Leaf Punji Sliver Drafting",
        "name_ta": "அவிநாசி வில்லடித்தல் (பஞ்சு அடித்தல்) மற்றும் பனை ஓலையில் பூஞ்சி திரி உருட்டுதல்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Middle links of the Avinashi cotton chain: churka lint hand-cleaned and opened by the panjukaarar carder striking the taut gut string of a roof-hung wooden carding bow with a dumbbell mallet so it twangs into the heap and flings it into a cloud-like panuval; then a measured wad of carded cotton rolled on a plank around a palmyra-leaf midrib or palm-leaf tube to a hollow finger-thick punji sliver, which women spinners and widows draft by long-draw on the spindle or raattinam wheel into coarse to medium yarn; revived by the Gandhian Khadi movement in Tiruppur.",
        "summary_ta": "அவிநாசிப் பருத்திச் சங்கிலியின் இடைக் கட்டங்கள்: சர்க்கா பஞ்சைச் சுத்தம் செய்து, கூரையில் தொங்கும் மர வில்லின் இறுக்கமான நரம்பு நாணைக் கொட்டானால் அடித்து, அதிர்வால் பஞ்சை மேகம் போல் பனுவலாக விரித்தல் (வில்லடித்தல்); பின்னர் அடித்த பஞ்சைப் பலகையில் பனை ஓலை ஈர்க்கைச் சுற்றி உருட்டி, உள்ளீடற்ற விரல் தடிப்பான பூஞ்சித் திரியாக்குதல்; அதைப் பெண்கள், கைம்பெண்கள் கதிர் அல்லது ராட்டினத்தில் இழுத்து நூற்றல்; திருப்பூர் கதர் இயக்கம்.",
        "sources": [
            "Oral Testimony of Avinashi and Tiruppur Khadi Carders and Spinners",
            "All India Spinners' Association Khadi Manuals (1920s-1940s)",
            "Purananuru 125, 326; Narrinai 353"
        ],
        "file": "technology-bow-string-lint-carding-and-palm-leaf-sliver-drafting.md",
    },
    {
        "slug": "artifact-hand-ginned-fluffy-paruthi-cotton-lint-and-compact-punji-slivers",
        "category": "artifact",
        "name_en": "Hand-Ginned Fluffy Paruthi Cotton Lint & Compact Punji Slivers of Avinashi",
        "name_ta": "கையால் அரைத்த மென்மையான பருத்திப் பஞ்சு மற்றும் இறுக்கமான பூஞ்சித் திரிகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "The material products of Avinashi hand cotton processing: seed-cotton kappas; churka-ginned country cotton lint of 15-25 mm staple, coarse, strong, creamy white with intact convolutions and few neps, judged by pulling a tuft and squeezing for springback; airy cloud- and foam-white bow-carded panuval also used for mattresses, quilts and temple lamp wicks; hollow 15-25 cm finger-thick punji slivers of 5-10 g kept in palm-leaf boxes and issued by Khadi depots; and by-products cotton seed, paruthi kottai cattle feed, paruthi paal drink, short fibre and stalk fuel.",
        "summary_ta": "அவிநாசி கைப் பருத்தி வேலைகளின் பொருட்கள்: கொட்டையுடன் கூடிய பருத்தி; சர்க்காவில் அரைத்த 15-25 மி.மீ. நீள, கரடான, வலுவான, வெண்மையான நாட்டுப் பஞ்சு; மேகம், நுரை போன்ற வில்லடித்த பனுவல் (மெத்தை, தலையணை, கோயில் விளக்குத் திரி); 15-25 செ.மீ. நீள உள்ளீடற்ற பூஞ்சித் திரிகள்; பருத்திக் கொட்டை மாட்டுத் தீவனம், பருத்திப் பால், கழிவுப் பஞ்சு, பருத்தி மார் விறகு.",
        "sources": [
            "Oral Testimony of Avinashi Farmers, Carders and Khadi Depot Staff",
            "F. A. Nicholson, Manual of the Coimbatore District (1887)",
            "Textile Science Literature on Roller-Gin Fibre Quality"
        ],
        "file": "artifact-hand-ginned-fluffy-paruthi-cotton-lint-and-compact-punji-slivers.md",
    },
    {
        "slug": "artifact-two-roller-wooden-ginning-churkas-and-gut-string-carding-bows",
        "category": "artifact",
        "name_en": "Two-Roller Wooden Ginning Churkas & Gut-String Carding Bows of Avinashi",
        "name_ta": "இரு உருளை மரச் சர்க்கா மற்றும் நரம்பு நாண் பஞ்சு அடிக்கும் வில்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "The tools of the Avinashi cotton chain: the churka bench gin of a heavy plank, two slotted uprights, two hardwood teak, karungali or tamarind rollers geared by carved helical worm threads to turn in opposite directions, a crank handle and tension wedges, with foot-treadle and two-person variants and colonial leather-roller gins; the carding bow of a 1.2-1.8 m wooden staff, raised bridge head, taut waxed sheep-gut narambu string and dumbbell kottan mallet, hung from a roof beam and tuned by ear; and the palm-leaf sliver rod, terracotta-whorl spindle and raattinam wheel, all made by Kammalar village carpenters.",
        "summary_ta": "அவிநாசிப் பருத்திக் கருவிகள்: கனத்த பலகை, இரு கால்கள், திருகுப் பல்லால் எதிர் திசையில் சுழலும் தேக்கு, கருங்காலி, புளி மர உருளைகள், கைப்பிடி, ஆப்புகள் கொண்ட சர்க்கா; 1.2-1.8 மீ. மரக் கோல், உயர்ந்த தலை, மெழுகிட்ட ஆட்டு நரம்பு நாண், கொட்டான் அடிக்கட்டை கொண்ட பஞ்சு வில்; பனை ஈர்க்குத் திரிக்கோல், சுடுமண் சுழற்றுக் கதிர், ராட்டினம்; இவற்றைச் செய்த கம்மாளர் தச்சர்கள்.",
        "sources": [
            "Oral Testimony of Avinashi Carpenters, Carders and Khadi Instructors",
            "E. Thurston, Castes and Tribes of Southern India (1909)",
            "K. Rajan, Kodumanal Excavation Reports"
        ],
        "file": "artifact-two-roller-wooden-ginning-churkas-and-gut-string-carding-bows.md",
    },
    {
        "slug": "concept-cellulose-staple-length-lint-seed-shearing-friction-and-fiber-cohesion",
        "category": "concept",
        "name_en": "Cellulose Staple Length, Lint-Seed Shearing Friction & Fibre Cohesion in Hand Cotton Processing",
        "name_ta": "பருத்தி இழையின் செல்லுலோஸ் நீளம், விதையிலிருந்து இழை பிரியும் உராய்வு விசை மற்றும் இழை ஒட்டுத்தன்மை அறிவியல்",
        "era": "Modern Era",
        "year_start": 1900,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Fibre science of the hand cotton chain: the cotton fibre as a single seed-coat cell of 88-96% cellulose laid in spiral fibrils, collapsing to a convoluted ribbon; churka ginning as a size gate plus tensile peeling, where roller friction grips lint, the seed is held back at the nip and fibres detach at their base below breaking strength, unlike the fibre-breaking saw gin, at an optimum 6-8% moisture; bow carding as an impulsively struck vibrating string, f = (1/2L)sqrt(T/mu), separating fibres and trash aerodynamically; and sliver drafting by inter-fibre friction with twist locking fibres through the capstan effect, short coarse arboreum staple needing higher twist.",
        "summary_ta": "பருத்தி இழை அறிவியல்: 88-96% செல்லுலோஸ் கொண்ட ஒற்றை விதைத்தோல் செல், சுருள் இழைகள், உலர்ந்தவுடன் முறுக்கிய நாடா வடிவம்; சர்க்காவில் உருளை உராய்வு பஞ்சைக் கவ்வ, கொட்டை இடைவெளியில் தடுக்கப்பட, இழைகள் அடியில் பிரிதல்; ரம்ப அரவையுடன் ஒப்பீடு, 6-8% ஈரப்பதம்; வில் நாணின் அதிர்வு அதிர்வெண், காற்றில் இழைகள் பிரிதல்; திரியை இழுத்தலில் இழை உராய்வு, முறுக்கு இழைகளை இறுக்கி நூலுக்கு வலிமை தருதல்.",
        "sources": [
            "W. E. Morton and J. W. S. Hearle, Physical Properties of Textile Fibres",
            "P. J. Wakelyn et al., Cotton Fiber Chemistry and Technology (2007)",
            "CIRCOT Literature on Roller Ginning"
        ],
        "file": "concept-cellulose-staple-length-lint-seed-shearing-friction-and-fiber-cohesion.md",
    },
    {
        "slug": "concept-avinashi-noyyal-riverine-black-cotton-karisal-and-wind-corridor-terroir",
        "category": "concept",
        "name_en": "Avinashi-Noyyal Riverine Black Cotton Karisal Soil & Palghat Wind-Corridor Terroir",
        "name_ta": "அவிநாசி-நொய்யல் ஆற்றுப் படுகைக் கரிசல் மண் மற்றும் பாலக்காட்டுக் கணவாய்க் காற்று வழித் தட்பவெப்ப நிலச் சூழல்",
        "era": "Holocene to Modern Era",
        "year_start": -10000,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Terroir of Avinashi cotton on the Noyyal-Bhavani interfluve: smectite-rich karisal black cotton vertisol patches among red semmann loams that swell, crack and store monsoon water for deep-rooted rainfed arboreum cotton; a 600-750 mm rain-shadow climate fed mainly by the north-east monsoon; the strong dry Palghat Gap westerly wind of June-September that keeps boll-opening humidity low, cuts boll rot and dries seed-cotton for the churka; and mixed farming with sorghum, millet and pulse intercrops, sheep penning and Kangayam cattle; with later well and canal irrigated Cambodia cotton, Tiruppur dyeing effluent pollution of the Noyyal and the Athikadavu-Avinashi recharge scheme.",
        "summary_ta": "நொய்யல்-பவானி இடைப்பகுதியில் அவிநாசிப் பருத்தியின் நிலச் சூழல்: மழைநீரைத் தேக்கி வைக்கும், வெடிக்கும் கரிசல் மண், செம்மண்; வடகிழக்குப் பருவமழையை நம்பிய 600-750 மி.மீ. மழை நிழல் பகுதி; ஜூன்-செப்டம்பர் பாலக்காட்டுக் கணவாய் உலர்ந்த மேற்குக் காற்று காய் அழுகலைத் தடுத்து பருத்தியை உலர்த்துதல்; சோளம், கம்பு, பயறு ஊடுபயிர், கிடை மறித்தல், காங்கேயம் மாடுகள்; நொய்யல் சாய ஆலைக் கழிவு மாசு, அத்திக்கடவு-அவிநாசித் திட்டம்.",
        "sources": [
            "F. A. Nicholson, Manual of the Coimbatore District (1887)",
            "Soil Survey and Land Use Organisation, Tamil Nadu",
            "India Meteorological Department Climate Normals"
        ],
        "file": "concept-avinashi-noyyal-riverine-black-cotton-karisal-and-wind-corridor-terroir.md",
    },
    {
        "slug": "concept-sangam-paruthi-pendir-spinning-lore-and-kongu-cotton-cart-commerce",
        "category": "concept",
        "name_en": "Sangam Paruthi Pendir Spinning Lore & Kongu Cotton Bullock-Cart Commerce",
        "name_ta": "சங்ககாலப் பருத்திப் பெண்டிர் நூல் நூற்றல் மரபும் கொங்குப் பருத்தி மாட்டு வண்டி வணிகமும்",
        "era": "Sangam Era to Colonial Era",
        "year_start": -300,
        "year_end": 1947,
        "thinai": "Mullai",
        "summary_en": "Social and trade history of Kongu cotton: the Sangam paruthi pendir cotton women and aal il pendir widows who carded and spun panuval by small-lamp light at night, paid by yarn weight, an image continued when Gandhian Khadi organisers in Tiruppur recruited widows to the charkha; and the trans-peninsular trade of cotton and cloth along the Kongu Peruvazhi from the Palghat Gap to Muziris and east to Karur and Uraiyur, marked by Roman coins and Kodumanal spindle whorls, medieval Ainnurruvar merchant guilds, caravans of Kangayam bullock carts carrying cotton bales for salt and pepper, and the colonial cotton boom and railway to Madras and Cochin.",
        "summary_ta": "கொங்குப் பருத்தியின் சமூக, வணிக வரலாறு: சிறு தீ விளக்கொளியில் இரவில் பனுவல் நூற்ற சங்ககாலப் பருத்திப் பெண்டிர், ஆளில் பெண்டிர் (கைம்பெண்கள்); திருப்பூர் கதர் இயக்கம் கைம்பெண்களை ராட்டினத்துக்கு அழைத்தது; பாலக்காட்டுக் கணவாயிலிருந்து முசிறி, கரூர், உறையூர் வரை கொங்குப் பெருவழி வணிகம், ரோமானிய நாணயங்கள், கொடுமணல் கதிர்ச் சுழற்றிகள், ஐந்நூற்றுவர் வணிகக் குழு, காங்கேயம் மாட்டு வண்டித் தொடர்கள், குடியேற்றக் காலப் பருத்தி ஏற்றுமதி.",
        "sources": [
            "Purananuru 125, 326; Narrinai 353",
            "Francis Buchanan, A Journey from Madras through Mysore, Canara and Malabar (1807)",
            "K. Rajan, Kodumanal Excavation Reports"
        ],
        "file": "concept-sangam-paruthi-pendir-spinning-lore-and-kongu-cotton-cart-commerce.md",
    },
    {
        "slug": "institution-avinashi-traditional-cotton-ginners-guilds-and-noyyal-fiber-mandis",
        "category": "institution",
        "name_en": "Avinashi Traditional Cotton Ginners' Guilds & Noyyal Fibre Mandis",
        "name_ta": "அவிநாசி பாரம்பரியப் பருத்தி அரைப்போர் சங்கங்கள் மற்றும் நொய்யல் பருத்தி மண்டிகள்",
        "era": "Medieval Era to Modern Era",
        "year_start": 1000,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Organisation of the Avinashi-Tiruppur cotton trade: Kongu Vellalar farmers, women pickers and ginners, itinerant panjukaarar carders under headmen fixing rates per thulam of lint, widow spinners selling yarn at weekly santhai fairs, Kaikkolar, Devanga and Saliyar weavers and Chettiar, Gujarati and Marwari merchants; commission-agent cotton mandis weighing on beam scales; colonial double-roller ginning factories and bale presses that made Tiruppur a cotton town; regulated markets under the Madras Commercial Crops Markets Act 1933 and today's Avinashi and Tiruppur cotton e-auctions; Khadi centres, handloom cooperatives and the roots of the Tiruppur knitwear cluster.",
        "summary_ta": "அவிநாசி-திருப்பூர் பருத்தி வணிக அமைப்பு: கொங்கு வேளாளர் உழவர்கள், பஞ்சு பறிக்கும், அரைக்கும் பெண்கள், நாட்டாண்மையின் கீழ் துலாம் கணக்கில் கூலி பெற்ற பஞ்சுக்காரர்கள், சந்தையில் நூல் விற்ற கைம்பெண்கள், கைக்கோளர், தேவாங்கர் நெசவாளர்கள், செட்டியார் வணிகர்கள்; துலாக்கோலில் எடைபோடும் மண்டிகள்; ஜின்னிங் தொழிற்சாலைகள், பேல் அழுத்திகள்; 1933 ஒழுங்குமுறை விற்பனைக் கூடங்கள், இன்றைய பருத்தி ஏலம்; கதர் மையங்கள், கூட்டுறவுச் சங்கங்கள், திருப்பூர் பின்னலாடைத் தொழில்.",
        "sources": [
            "F. A. Nicholson, Manual of the Coimbatore District (1887)",
            "Madras District Gazetteers: Coimbatore",
            "Tamil Nadu Agricultural Produce Marketing Board Records"
        ],
        "file": "institution-avinashi-traditional-cotton-ginners-guilds-and-noyyal-fiber-mandis.md",
    },
    {
        "slug": "place-avinashi-ancient-kongunadu-paruthi-haven",
        "category": "place",
        "name_en": "Avinashi: Ancient Kongunadu Paruthi (Cotton) Haven",
        "name_ta": "அவிநாசி: பண்டைய கொங்குநாட்டுப் பருத்தி உறைவிடம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Avinashi, the imperishable, an old Kongunadu temple town on the Kongu Peruvazhi between Coimbatore and Tiruppur on the dry uplands north of the Noyyal: seat of the Avinashilingeswarar-Karunambikai temple, one of the seven Kongu Tevaram shrines (Tiruppukkoliyur), where Sundarar made the crocodile of the Thamarai tank return a swallowed boy alive; centre of a rainfed cotton, millet and Kangayam cattle landscape with household churka ginning, bow carding, handloom weaving, colonial ginning factories, the Khadi movement and today a satellite of the Tiruppur knitwear cluster.",
        "summary_ta": "அவிநாசி: கோயம்புத்தூர்-திருப்பூர் இடையே நொய்யலுக்கு வடக்கே கொங்குப் பெருவழியில் உள்ள பழமையான கோயில் நகரம்; ஏழு கொங்குத் தேவாரத் தலங்களுள் ஒன்றான திருப்புக்கொளியூர் அவிநாசிலிங்கேசுவரர்-கருணாம்பிகை கோயில்; சுந்தரர் தாமரைக் குளத்து முதலையிடமிருந்து சிறுவனை மீட்ட தலம்; மானாவாரிப் பருத்தி, சோளம், காங்கேயம் மாடுகள், சர்க்கா, வில்லடித்தல், கைத்தறி, ஜின்னிங் ஆலைகள், கதர் இயக்கம், திருப்பூர் பின்னலாடை.",
        "sources": [
            "Periya Puranam of Sekkizhar; Tevaram of Sundarar",
            "F. A. Nicholson, Manual of the Coimbatore District (1887)",
            "Annual Reports on Indian Epigraphy"
        ],
        "file": "place-avinashi-ancient-kongunadu-paruthi-haven.md",
    },
    {
        "slug": "text-sangam-purananuru-and-narrinai-on-paruthi-pendir-and-cloud-like-cotton-wool",
        "category": "text",
        "name_en": "Sangam Purananuru & Narrinai on Paruthi Pendir and Cloud-Like Cotton Wool (Panuval)",
        "name_ta": "பருத்திப் பெண்டிரும் மேகம் போன்ற பஞ்சுப் பனுவலும்: புறநானூறு, நற்றிணைப் பாடல்கள்",
        "era": "Sangam Era",
        "year_start": -300,
        "year_end": 300,
        "thinai": "Mullai",
        "summary_en": "Text node on classical Tamil passages about cotton and spinning women: Purananuru 125's simile paruthi pendir panuval anna, the carded cotton of the cotton women; Purananuru 326's women spinning by small-lamp light; Narrinai 353's fine yarn nunangu nun panuval of aal il pendir read as widows; garments fine as snake slough in Porunararruppadai and Perumpanarruppadai; the double sense of nool and panuval as yarn and text; and the imagery of carded cotton as white cloud, foam and grey hair, read alongside spindle whorls from Kodumanal and Keezhadi, with cautions on editions and readings.",
        "summary_ta": "பருத்தி, நூற்கும் பெண்கள் பற்றிய சங்கப் பாடல்கள்: புறநானூறு 125 'பருத்திப் பெண்டிர் பனுவல் அன்ன' உவமை; புறநானூறு 326 சிறு தீ விளக்கத்தில் நூற்கும் பெண்டிர்; நற்றிணை 353 ஆளில் பெண்டிர் நுணங்கு நுண் பனுவல்; பொருநராற்றுப்படை, பெரும்பாணாற்றுப்படையில் பாம்புத் தோல் போன்ற ஆடைகள்; நூல், பனுவல் என்ற இரு பொருள்; மேகம், நுரை போன்ற பஞ்சு உவமைகள்; கொடுமணல், கீழடிக் கதிர்ச் சுழற்றிகள்.",
        "sources": [
            "Purananuru, ed. U. V. Swaminatha Iyer",
            "Narrinai, with Pinnattur Narayanaswamy Iyer's Commentary",
            "G. L. Hart and H. Heifetz, The Four Hundred Songs of War and Wisdom (1999)"
        ],
        "file": "text-sangam-purananuru-and-narrinai-on-paruthi-pendir-and-cloud-like-cotton-wool.md",
    },
]

T1 = "technology-rainfed-karisal-cotton-boll-harvesting-and-roller-churka-ginning"
T2 = "technology-bow-string-lint-carding-and-palm-leaf-sliver-drafting"
A1 = "artifact-hand-ginned-fluffy-paruthi-cotton-lint-and-compact-punji-slivers"
A2 = "artifact-two-roller-wooden-ginning-churkas-and-gut-string-carding-bows"
C1 = "concept-cellulose-staple-length-lint-seed-shearing-friction-and-fiber-cohesion"
C2 = "concept-avinashi-noyyal-riverine-black-cotton-karisal-and-wind-corridor-terroir"
C3 = "concept-sangam-paruthi-pendir-spinning-lore-and-kongu-cotton-cart-commerce"
I1 = "institution-avinashi-traditional-cotton-ginners-guilds-and-noyyal-fiber-mandis"
P1 = "place-avinashi-ancient-kongunadu-paruthi-haven"
X1 = "text-sangam-purananuru-and-narrinai-on-paruthi-pendir-and-cloud-like-cotton-wool"

# (source, relation, target, layer, era, description, evidence)
EDGES = [
    (T1, "precedes", T2, "material_culture", "Sangam Era to Modern Era",
     "Churka-ginned lint goes to the carding bow and is rolled into punji slivers", "Field Documentation"),
    (T1, "produces", A1, "material_culture", "Sangam Era to Modern Era",
     "Hand-picking and roller ginning yield seed-free full-staple lint and cotton seed", "Field Documentation"),
    (T2, "produces", A1, "material_culture", "Sangam Era to Modern Era",
     "Bow carding gives cloud-like panuval, rolled into compact punji slivers", "Field Documentation"),
    (T1, "uses", A2, "material_culture", "Sangam Era to Modern Era",
     "Seed is separated on the two-roller wooden churka", "Ethnographic Survey"),
    (T2, "uses", A2, "material_culture", "Sangam Era to Modern Era",
     "Lint is opened with a gut-string carding bow and mallet; slivers rolled on a palm-leaf rod", "Ethnographic Survey"),
    (C1, "explains", T1, "knowledge", "Modern Era",
     "Nip size gate, roller friction and base detachment explain why the churka frees lint without cutting it", "Textile Science Literature"),
    (C1, "explains", T2, "knowledge", "Modern Era",
     "Vibrating-string mechanics, inter-fibre friction and twist cohesion explain carding and drafting", "Textile Science Literature"),
    (C1, "explains", A1, "knowledge", "Modern Era",
     "Staple length, convolutions and low nep content define churka lint quality", "Textile Science Literature"),
    (C2, "shapes", T1, "ecology", "Holocene to Modern Era",
     "Karisal water storage and the dry Palghat wind make rainfed cotton and sun-drying possible", "Soil and Climate Surveys"),
    (C2, "shapes", I1, "ecology", "Modern Era",
     "A dry cotton plateau underpins the ginning, mandi and textile economy of Tiruppur", "District Gazetteer"),
    (C2, "located_in", P1, "geography", "Holocene to Modern Era",
     "Avinashi lies on the Noyyal-Bhavani interfluve uplands", "District Gazetteer"),
    (I1, "located_in", P1, "geography", "Modern Era",
     "Avinashi regulated market, gins and Khadi centres", "Field Documentation"),
    (I1, "organizes", T1, "economy", "Medieval Era to Modern Era",
     "Mandis, gin owners and Khadi centres organise ginning and lint sale", "Field Documentation"),
    (I1, "trades", A1, "economy", "Medieval Era to Modern Era",
     "Lint, slivers, yarn and cotton seed are traded through santhais and mandis", "Field Documentation"),
    (C3, "contextualizes", T2, "culture", "Sangam Era to Modern Era",
     "Carding and spinning were the livelihood of the paruthi pendir and later Khadi spinners", "Literary Analysis"),
    (C3, "contextualizes", I1, "economy", "Sangam Era to Colonial Era",
     "Kongu bullock-cart caravans and merchant guilds are the antecedents of the fibre mandis", "Historical Analysis"),
    (C3, "associated_with", P1, "culture", "Sangam Era to Modern Era",
     "Avinashi lies on the Kongu Peruvazhi cotton route", "District Gazetteer"),
    (C3, "associated_with", "concept-kongu-peruvazhi", "economy", "Sangam Era",
     "The Kongu Peruvazhi carried cotton and cloth between the Palghat Gap and the Kaveri", "Historical Analysis"),
    (C3, "associated_with", "insc-kodumanal-graffiti-spindle-whorl-and-weaver-guild-marks", "archaeology", "Sangam Era",
     "Kodumanal spindle whorls attest Sangam-era cotton spinning in Kongunadu", "Archaeological Survey"),
    (C3, "associated_with", "concept-kongunadu-trans-ghats-trade-gap-cart-caravans-and-draft-cattle-terroir", "economy", "Sangam Era to Colonial Era",
     "Both describe Kongu cart caravans through the Palghat Gap", "Comparative Analysis"),
    (X1, "documents", C3, "literary", "Sangam Era",
     "Purananuru and Narrinai record the paruthi pendir spinning women", "Literary Analysis"),
    (X1, "documents", A1, "literary", "Sangam Era",
     "Panuval and cloud-like carded cotton imagery describe the carded lint", "Literary Analysis"),
    (X1, "associated_with", "book-purananuru", "literary", "Sangam Era",
     "Draws on Purananuru 125 and 326", "Literary Analysis"),
    (X1, "associated_with", "book-natrinai", "literary", "Sangam Era",
     "Draws on Narrinai 353", "Literary Analysis"),
    (X1, "associated_with", "text-perumpanarruppadai-fine-muslin-weaving-and-serpent-slough-poetry", "literary", "Sangam Era",
     "Both record Sangam fine cotton spinning and weaving", "Literary Analysis"),
    (T2, "associated_with", "concept-bow-string-vibrating-cotton-carding-villadithal-panchu", "material_culture", "Modern Era",
     "General concept of villadithal bow carding", "Comparative Analysis"),
    (T2, "associated_with", "concept-terracotta-spindle-whorl-rotational-inertia-and-fine-yarn-spinning", "material_culture", "Sangam Era",
     "Punji slivers are drafted onto whorl-weighted spindles", "Comparative Analysis"),
    (A2, "associated_with", "technology-narambu-gut-and-twisted-silk-string-spinning-and-wax-polishing", "material_culture", "Modern Era",
     "Gut string craft supplies the carding bow string", "Comparative Analysis"),
    (C2, "associated_with", "concept-vilathikulam-vaippar-basin-black-cotton-karisal-vertisol-terroir", "ecology", "Holocene to Modern Era",
     "Both describe rainfed karisal black cotton soil terroirs", "Comparative Analysis"),
    (P1, "associated_with", "place-kodumanal", "archaeology", "Sangam Era",
     "Kodumanal lies about 50 km east on the same Kongu route", "Archaeological Survey"),
    (P1, "associated_with", "place-kangayam-ancient-kongu-rotary-oil-press-haven", "geography", "Modern Era",
     "Kangayam cattle hauled Avinashi cotton carts", "District Gazetteer"),
    (I1, "associated_with", "institution-salem-traditional-silk-handloom-weavers-cooperatives-and-dhoti-mandis", "economy", "Modern Era",
     "Both are Kongu textile mandi and cooperative systems", "Comparative Analysis"),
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
                 "batch": 79, "corpus": 1}
        if d["category"] == "place":
            props.update({"lat": 11.1900, "lng": 77.2700,
                          "region": "Mullai, Noyyal Basin / Kongunadu, Tiruppur District"})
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
