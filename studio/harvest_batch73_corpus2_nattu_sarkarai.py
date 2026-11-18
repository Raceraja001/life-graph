#!/usr/bin/env python3
"""
Harvester: Batch 73 Corpus 2 - Ancient Tamil Country Brown Sugar Nattu Sarkarai & Sugarcane Mill Hydraulics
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
        "slug": "technology-vertical-granite-roller-sugarcane-crushing-and-juice-expression",
        "file": "technology-vertical-granite-roller-sugarcane-crushing-and-juice-expression.md",
        "category": "technology",
        "name_en": "Vertical Granite Roller Sugarcane Crushing, Wooden Gearing & High-Extraction Juice Expression",
        "name_ta": "செங்குத்து கருங்கல் உருளை கரும்பு பிழிதல், மரப்பல் சக்கர இயக்கம் மற்றும் சாறு பிரித்தெடுக்கும் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The Mohanur Cauvery-riverfront crushing stage worked as an upright three-roller granite mill and not as a sunken mortar-and-pestle expeller: three standing rollers of local charnockite gneiss, each about ninety centimetres tall and fifty-five across, are chisel-dressed with shallow chevron picking so the stalk is gripped and drawn rather than merely squeezed, stood plumb in a sunken stone bed, and turned at two to three revolutions a minute by a four-metre bullock sweep beam acting through a hardwood crown wheel and lantern pinion whose mortised vengai and portia cogs are knocked out and replaced tooth by tooth as they wear; the roller journals run on vengai bearing blocks bedded in castor oil, a fixed bronze trash-plate scraper strips crushed fibre off the roller face before it can re-enter the nip, and the feeder sets trimmed billets in at a slight lean so the nip takes them end-on and cannot throw them back. The practice that distinguishes this riverfront belt is double-pass expression: first-mill bagasse is spread on the bed, sprayed with warm imbibition water and re-fed through the same nip, lifting recovery from the fifty-odd percent of a gyratory pestle mortar to between sixty-five and seventy-two percent of cane weight. The juice leaves the bed down a lime-rendered stone channel into a riverside settling tank strained through combed palmyra fibre, is drawn at eighteen to twenty-one degrees Brix, and must stand on the hearth within two hours of cutting before invertase and field acids convert the sucrose to invert.",
        "summary_ta": "மோகனூர் காவேரிக்கரையின் கரும்பு பிழியும் நிலை, தரையில் புதைத்த உரல்-உலக்கை ஆலையாக அன்றி, செங்குத்தாக நிற்கும் மூன்று கருங்கல் உருளை ஆலையாகவே இயங்கியது: சுமார் தொண்ணூறு சென்டிமீட்டர் உயரமும் ஐம்பத்தைந்து சென்டிமீட்டர் விட்டமும் கொண்ட மூன்று உள்ளூர்க் கருங்கல் உருளைகள், கரும்புத் தண்டு வெறுமனே நசுங்காமல் பிடித்து இழுக்கப்படும்படி மேற்பரப்பில் கொடிவரி வெட்டுகள் உளியால் செதுக்கப்பட்டு, தாழ்ந்த கல் மேடையில் செம்மையாக நிறுத்தப்பட்டு, நான்கு மீட்டர் மாட்டுச் சுற்றுத் தண்டின் வழியே நிமிடத்திற்கு இரண்டு மூன்று சுற்றுகளில் சுழற்றப்படுகின்றன; இந்தச் சுழற்சி வேங்கை மற்றும் பூவரச மரத்தால் செய்த கிரீட சக்கரத்தாலும் கூண்டுப் பல் சக்கரத்தாலும் மாற்றப்படுகிறது, தேய்ந்த மரப்பல்கள் ஒவ்வொன்றாகக் கழற்றி மாற்றப்படும்; உருளை அச்சுகள் விளக்கெண்ணெய் தோய்ந்த வேங்கை மரத் தாங்கு கட்டைகளில் சுழல்கின்றன, நிலையான வெண்கலச் சக்கை நீக்கும் தகடு நசுங்கிய நாரை உருளை முகத்திலிருந்து உரித்து விலக்குகிறது, ஆலைக்காரன் வெட்டிய கரும்புக் கணுக்களை சற்றே சரிவாகச் செலுத்துவதால் உருளை இடுக்கு அவற்றை நுனியாகவே இழுக்கிறது. இந்தக் கரையோரப் பட்டிக்கு உரிய தனிச் சிறப்பு இரட்டைச் சுற்றுப் பிழிதல்: முதல் பிழிதலின் சக்கை மேடையில் பரத்தப்பட்டு, வெதுவெதுப்பான நீர் தெளிக்கப்பட்டு, அதே இடுக்கில் மறுபடி செலுத்தப்படுவதால், உரல் ஆலையின் ஐம்பது விழுக்காட்டு மீட்பு அறுபத்தைந்து முதல் எழுபத்திரண்டு விழுக்காடு வரை உயர்கிறது. சாறு சுண்ணாம்புப் பூச்சுக் கல் வாய்க்கால் வழியே கரையோரத் தெளிவுத் தொட்டிக்குச் சென்று பனை நார் வடிகட்டியில் வடிகட்டப்பட்டு, பதினெட்டு முதல் இருபத்தொரு பிரிக்ஸ் அளவில் எடுக்கப்பட்டு, கரும்பு வெட்டிய இரண்டு மணி நேரத்திற்குள் அடுப்பில் ஏற வேண்டும்; தாமதித்தால் நொதியும் வயல் அமிலமும் சுக்ரோஸை உடைத்துவிடும்.",
        "sources": [
            "Salem District Gazetteer (Richards, 1918)",
            "Indian Institute of Sugarcane Research, Khandasari and Jaggery Processing Manual",
            "Oral Testimony of Mohanur Riverfront Granite Roller Mill Feeders and Sweep Drivers"
        ],
        "content": "# Vertical Granite Roller Sugarcane Crushing, Wooden Gearing & High-Extraction Juice Expression\n\nThe Mohanur riverfront crush is an **upright roller mill**, not a sunken pestle mortar — the stalk is **gripped and drawn**, never only squeezed.\n\n### 1. The Three Standing Charnockite Rollers (*செங்குத்து கருங்கல் உருளை*)\n- Three rollers of **local charnockite gneiss**, each about **ninety centimetres tall and fifty-five across**, are **chisel-dressed with shallow chevron picking** and stood **plumb in a sunken stone bed**.\n- Journals run on **vengai bearing blocks bedded in castor oil**; a **fixed bronze trash-plate scraper** strips crushed fibre off the roller face before it re-enters the nip.\n\n### 2. Crown Wheel and Lantern Pinion (*கிரீட சக்கரமும் கூண்டுப் பல்லும்*)\n- A **four-metre bullock sweep beam** turns the set at **two to three revolutions a minute** through a **hardwood crown wheel and lantern pinion**.\n- The **mortised vengai and portia cogs** are **knocked out and replaced tooth by tooth** as they wear, so the gearing is repaired rather than rebuilt.\n\n### 3. Double-Pass Imbibition Expression (*இரட்டைச் சுற்றுப் பிழிதல்*)\n- First-mill **bagasse is spread, sprayed with warm imbibition water and re-fed** through the same nip.\n- Recovery rises from the **fifty-odd percent of a gyratory pestle mortar to sixty-five and seventy-two percent** of cane weight.\n\n### 4. The Lime-Rendered Channel and Two-Hour Rule (*இரு மணி நேர விதி*)\n- Juice runs down a **lime-rendered stone channel** into a **riverside settling tank**, strained through **combed palmyra fibre** and drawn at **eighteen to twenty-one degrees Brix**.\n- It must reach the hearth **within two hours of cutting**, before **invertase and field acids** turn sucrose to invert.\n"
    },
    {
        "slug": "technology-multi-pan-open-hearth-juice-clarification-and-amorphous-nattu-sarkarai-granulation",
        "file": "technology-multi-pan-open-hearth-juice-clarification-and-amorphous-nattu-sarkarai-granulation.md",
        "category": "technology",
        "name_en": "Multi-Pan Open-Hearth Juice Clarification, Okra Mucilage Scum Skimming & Amorphous Sugar Rubbing",
        "name_ta": "அடுக்கு கொப்பரை சாறு காய்ச்சுதல், வெண்டை வழவழப்பு அழுக்கு நீக்கம் மற்றும் நாட்டுச் சர்க்கரை குருணை உரசல் முறை",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The Mohanur boiling shed runs a four-pan line, not a casting cascade: the kaaychal, thelivu, izhuppu and urasal pans sit in one clay-luted flue over a bagasse-fired tunnel hearth so the strained juice walks down a falling temperature gradient from the furnace mouth to the chimney end. Clarification here is okra-led and almost lime-free, which is the point of the whole trade: bruised okra stalks are steeped overnight to a slippery mucilage sap and ladled in cold at the first boil, so colloidal gums, chlorophyll, waxes and field soil knit into a grey floating raft that is lifted off with a perforated long-handled scum ladle in three successive skims, with no sulphur and no bleaching clay, because country brown sugar is wanted golden-amber and loose, not pale and block-cast. The syrup is struck deliberately low, at a hundred and eight to a hundred and twelve degrees Celsius against the hundred and sixteen to hundred and twenty of block jaggery, and the retained invert fraction is held at eight to twelve percent instead of being suppressed. The strike is lifted into a shallow granite rubbing trough, and as it passes the plastic stage two hands work it with hardwood scraping paddles in a continuous figure-of-eight rubbing stroke that shears the setting mass into discrete polycrystalline grains rather than letting it chill into one slab; the invert-rich molasses film round each grain keeps the grains from fusing. The warm granules are broken over a bamboo screen, sun-finished on mats to about two to three percent moisture, and graded through three bamboo sieves into fine, medium and coarse country sugar.",
        "summary_ta": "மோகனூர் காய்ச்சல் கொட்டகை வார்ப்பு அடுக்காக அன்றி நான்கு கொப்பரை வரிசையாக இயங்குகிறது: காய்ச்சல், தெளிவு, இழுப்பு, உரசல் எனும் நான்கு கொப்பரைகள் சக்கை எரியும் சுரங்க அடுப்பின் மேல் ஒரே களிமண் பூசிய புகைப்பாதையில் அமர்வதால், வடிகட்டிய சாறு அடுப்பு வாயிலிருந்து புகைபோக்கி முனை வரை இறங்கும் வெப்ப ஏற்றத்தாழ்வில் நடந்து செல்கிறது. இங்கே தெளிவாக்கல் வெண்டையை முதன்மையாகக் கொண்டது, சுண்ணாம்பு கிட்டத்தட்ட இல்லை - இதுவே இத்தொழிலின் மூலக்கரு: இடித்த வெண்டைத் தண்டுகள் இரவு முழுவதும் ஊறி வழவழப்பான பிசின் நீராக மாறி, முதல் கொதியில் குளிர்ந்த நிலையில் ஊற்றப்படுவதால், கூழ்மப் பிசின்கள், பச்சையம், மெழுகு, வயல் மண் அனைத்தும் பிணைந்து சாம்பல் நிற மிதக்கும் தட்டாகத் திரள்கிறது; அது நீண்ட கைப்பிடி துளைக்கரண்டியால் மூன்று முறை வாரி நீக்கப்படுகிறது; கந்தகமும் வெளுப்பு மண்ணும் இல்லை, ஏனெனில் நாட்டுச் சர்க்கரை வெளிரிய வார்ப்புக் கட்டியாக அன்றி பொன்னம்பர் நிறத்தில் உதிரியாகவே வேண்டப்படுகிறது. பாகு வேண்டுமென்றே தாழ்வாக, கட்டி வெல்லத்தின் நூற்றுப்பதினாறு - நூற்றிருபது பாகைக்கு எதிராக, நூற்றெட்டு முதல் நூற்றுப்பன்னிரண்டு பாகையில் இறக்கப்படுகிறது, தங்கியிருக்கும் குளுக்கோஸ்-பிரக்டோஸ் பகுதி அடக்கப்படாமல் எட்டு முதல் பன்னிரண்டு விழுக்காடாகத் தக்கவைக்கப்படுகிறது. இறக்கிய பாகு தாழ்ந்த கருங்கல் உரசல் தொட்டியில் ஊற்றப்பட்டு, பிசுபிசுப்பு நிலையைக் கடக்கும்போது இரு கைகள் மரத் துடுப்புகளால் இடைவிடாத எண் வடிவ உரசல் அசைவில் தேய்ப்பதால், இறுகும் திணிவு ஒரே கட்டியாக உறையாமல் தனித்தனிப் பல்படிகக் குருணைகளாக உடைகிறது; ஒவ்வொரு குருணையையும் சுற்றியுள்ள பாகுப் படலம் அவை ஒட்டிக்கொள்வதைத் தடுக்கிறது. சூடான குருணைகள் மூங்கில் சல்லடையில் உடைக்கப்பட்டு, பாயில் வெயிலில் இரண்டு மூன்று விழுக்காட்டு ஈரம் வரை உலர்த்தப்பட்டு, மூன்று மூங்கில் சல்லடைகளில் நுண், இடை, பருமன் என முப்பிரிவாகப் பிரிக்கப்படுகிறது.",
        "sources": [
            "Report of the Indian Sugar Committee (1920)",
            "Indian Institute of Sugarcane Research, Khandasari and Jaggery Processing Manual",
            "Oral Testimony of Mohanur Boiling Shed Skimmers and Sarkarai Rubbing Hands"
        ],
        "content": "# Multi-Pan Open-Hearth Juice Clarification, Okra Mucilage Scum Skimming & Amorphous Sugar Rubbing\n\nThe shed is built to make **loose grain**, not a cast block — every choice downstream of the strainer follows from that.\n\n### 1. The Four-Pan Falling Gradient (*காய்ச்சல், தெளிவு, இழுப்பு, உரசல்*)\n- The **kaaychal, thelivu, izhuppu and urasal pans** sit in **one clay-luted flue** over a **bagasse-fired tunnel hearth**.\n- Strained juice **walks down a falling temperature gradient** from the **furnace mouth to the chimney end**.\n\n### 2. Okra-Led, Almost Lime-Free Clarification (*வெண்டைப் பிசின் தெளிவு*)\n- **Bruised okra stalks** steeped overnight give a **slippery mucilage sap**, ladled in **cold at the first boil**.\n- Gums, chlorophyll, waxes and field soil knit into a **grey floating raft**, lifted in **three successive skims** with a **perforated long-handled scum ladle** — **no sulphur, no bleaching clay**.\n\n### 3. The Low Strike and Retained Invert (*தாழ்ந்த பாகுப் பதம்*)\n- The strike is **deliberately low — one hundred and eight to one hundred and twelve degrees Celsius** against **one hundred and sixteen to one hundred and twenty** for block jaggery.\n- The **invert fraction is held at eight to twelve percent** rather than suppressed.\n\n### 4. Figure-of-Eight Rubbing in the Granite Trough (*உரசல் தொட்டி*)\n- The strike is lifted into a **shallow granite rubbing trough**; past the **plastic stage**, two hands work **hardwood scraping paddles** in a **continuous figure-of-eight rubbing stroke**.\n- Shear breaks the setting mass into **discrete polycrystalline grains**; the **invert-rich molasses film** keeps them from fusing.\n- Grains are **broken over a bamboo screen**, **sun-finished to two or three percent moisture**, and **graded through three bamboo sieves**.\n"
    },
    {
        "slug": "artifact-golden-amber-loose-granulated-nattu-sarkarai-and-solid-crystallized-panamkandu",
        "file": "artifact-golden-amber-loose-granulated-nattu-sarkarai-and-solid-crystallized-panamkandu.md",
        "category": "artifact",
        "name_en": "Loose Non-Centrifugal Nattu Sarkarai Granules, Cane Syrup Crystals & Golden Khandasari Confections",
        "name_ta": "உதிரி நாட்டுச் சர்க்கரை குருணைகள், கரும்புச் சாற்றுப் படிகங்கள் மற்றும் நாட்டு வெல்லப் பாகுப் பதார்த்தங்கள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The saleable range of the Mohanur rubbing sheds is a graded family of loose non-centrifugal country sugars and their syrup kin, counted and priced by grain size and colour rather than by block weight. The staple is uthiri nattu sarkarai, free-flowing golden-amber granules at two to three percent moisture carrying their whole mother liquor, screened into a fine dusting grade for sweets, a medium table grade sold by the brass padi and the twenty-padi marakkal, and a coarse gritty grade bought by coffee shops; colour runs from pale honey through the prized deep amber to the dark ratoon-season grain, and because no centrifuge has stripped the molasses film the grain keeps its iron, potassium, calcium and cane polyphenols along with a faint mineral bitterness that refined white sugar lacks. Alongside it the sheds draw karumbu paagu, a thick cane syrup struck short of granulation and stored in glazed jars, and panamkandu, slow-grown translucent cane syrup crystals formed over ten to fourteen days on jute threads hung in cooling earthen crystallisers. The confection end of the trade turns the same grain into golden khandasari slabs, sarkarai urundai balls bound with grated coconut and cardamom, and the hot fresh nurukku crumble tasted straight off the trough on boiling nights. Because every grade is hygroscopic and cakes at above sixty-five percent relative humidity, the sugar is packed warm into palmyra-leaf kottan baskets lined with dry cane leaf, or into double gunny with a lime-dust sachet, and is never stored next to salt.",
        "summary_ta": "மோகனூர் உரசல் கொட்டகைகளின் விற்பனைப் பொருட்கள், கட்டி எடையால் அன்றி குருணை அளவாலும் நிறத்தாலும் தரம் பிரிக்கப்படும் உதிரி நாட்டுச் சர்க்கரை வகைகளும் அவற்றின் பாகு இனங்களும் ஆகும். முதன்மைப் பொருள் உதிரி நாட்டுச் சர்க்கரை - இரண்டு மூன்று விழுக்காட்டு ஈரத்தில், தன் தாய்ப் பாகு முழுவதையும் தன்னுள் கொண்டு உதிர்ந்து ஓடும் பொன்னம்பர் நிற குருணைகள்; இனிப்பு வகைகளுக்கான நுண் தூள் தரம், பித்தளைப் படியாலும் இருபது படி மரக்காலாலும் விற்கப்படும் இடைத்தரம், காபிக் கடைகள் வாங்கும் பருமன் தரம் என மூன்றாகச் சல்லடையிடப்படுகிறது; நிறம் வெளிரிய தேன் நிறத்திலிருந்து மதிப்புமிக்க அடர் அம்பர் வழியே கதிர்ப்பட்ட பழுப்பு வரை செல்கிறது; சுழற்றி பாகு பிரிக்கப்படாததால் குருணை தன் இரும்பு, பொட்டாசியம், சுண்ணாம்புச் சத்து, கரும்புப் பலபினோல்களையும் வெள்ளைச் சர்க்கரையில் இல்லாத மெல்லிய கனிமக் கசப்பையும் தக்கவைக்கிறது. இதனோடு கொட்டகைகள் குருணையாகும் பதத்திற்கு முன் இறக்கி மெருகுப் பாண்டங்களில் சேமிக்கும் அடர் கரும்புப் பாகையும், குளிரும் மண் படிகத் தொட்டிகளில் சணல் நூல்களில் பத்து முதல் பதினான்கு நாள் மெல்ல வளரும் ஒளிபுகும் கரும்புச் சாற்றுப் படிகங்களான நாட்டுக் கண்டையும் தயாரிக்கின்றன. அதே குருணை பொன்னிற நாட்டு வெல்லத் தட்டுகளாகவும், தேங்காய்த் துருவலும் ஏலமும் சேர்த்து பிடிக்கும் சர்க்கரை உருண்டைகளாகவும், காய்ச்சல் இரவுகளில் தொட்டியிலிருந்தே சுடச்சுட சுவைக்கும் நுறுக்காகவும் மாறுகிறது. எல்லாத் தரங்களும் நீரை உறிஞ்சுவதால், அறுபத்தைந்து விழுக்காட்டுக்கு மேல் ஈரப்பதத்தில் கட்டியாகிவிடும்; எனவே சர்க்கரை சூடாகவே உலர்ந்த கரும்பு இலை பதித்த பனை ஓலைக் கொட்டான் கூடைகளிலோ, சுண்ணாம்புத் தூள் பொட்டலத்துடன் இரட்டைச் சாக்கிலோ கட்டப்படுகிறது; உப்புக்கு அருகில் ஒருபோதும் சேமிக்கப்படுவதில்லை.",
        "sources": [
            "Report of the Indian Sugar Committee (1920)",
            "Namakkal District Statistical Handbook",
            "Oral Testimony of Mohanur Sarkarai Graders and Riverfront Mandi Dealers"
        ],
        "content": "# Loose Non-Centrifugal Nattu Sarkarai Granules, Cane Syrup Crystals & Golden Khandasari Confections\n\nThe shed sells **grain size and colour**, not block weight — every grade is **non-centrifugal**, so the **mother liquor stays in the sugar**.\n\n### 1. Uthiri Nattu Sarkarai, Three Screened Grades (*உதிரி நாட்டுச் சர்க்கரை*)\n- **Free-flowing golden-amber granules at two to three percent moisture**, screened into a **fine dusting grade** for sweets, a **medium table grade** sold by the **brass padi and twenty-padi marakkal**, and a **coarse gritty grade** for coffee shops.\n- Colour runs **pale honey → prized deep amber → dark ratoon-season grain**.\n- With **no centrifuge** to strip the molasses film, the grain keeps its **iron, potassium, calcium and cane polyphenols** and a **faint mineral bitterness**.\n\n### 2. Karumbu Paagu and Panamkandu (*கரும்புப் பாகும் நாட்டுக் கண்டும்*)\n- **Karumbu paagu**: thick cane syrup **struck short of granulation**, stored in **glazed jars**.\n- **Panamkandu**: **translucent cane syrup crystals** grown **ten to fourteen days on jute threads** in **cooling earthen crystallisers**.\n\n### 3. The Confection End (*சர்க்கரை உருண்டையும் நுறுக்கும்*)\n- **Golden khandasari slabs**, **sarkarai urundai** bound with grated coconut and cardamom, and the hot **nurukku crumble** tasted straight off the trough on boiling nights.\n\n### 4. Hygroscopic Packing (*ஈரம் உறிஞ்சும் பண்பு*)\n- Every grade **cakes above sixty-five percent relative humidity**.\n- Packed **warm** into **palmyra-leaf kottan baskets lined with dry cane leaf**, or **double gunny with a lime-dust sachet** — **never stored beside salt**.\n"
    },
    {
        "slug": "artifact-heavy-cast-iron-and-bronze-boiling-vats-and-wooden-aerating-paddles",
        "file": "artifact-heavy-cast-iron-and-bronze-boiling-vats-and-wooden-aerating-paddles.md",
        "category": "artifact",
        "name_en": "Heavy Bronze Boiling Vats, Perforated Scum Ladles & Hardwood Sugar-Aerating Scraping Paddles",
        "name_ta": "கனத்த வெண்கலக் கொப்பரைகள், துளைக்கரண்டிகள் மற்றும் நாட்டுச் சர்க்கரை தேய்க்கும் மரத் துடுப்புகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The hard plant of a Mohanur rubbing shed is bought from four other crafts and is distinguished from a block-jaggery yard by what it does not contain: there are no casting moulds at all. The finishing vats are heavy cast bell-metal bronze vessels of roughly seventy-eight parts copper to twenty-two parts tin, one and a half to two and a quarter metres across the mouth and forty to sixty millimetres thick at the base, cast with a rolled thickened rim and four lug ears for the lifting pole, chosen over thin wrought iron because bronze spreads heat evenly and will not pit and blacken the amber grain with iron tannate; the earlier roughing pans of the same line may be riveted wrought iron, but the izhuppu and urasal vats are always bronze. The skimming kit is a perforated scum ladle of hammered bronze, a disc of three hundred millimetres pierced with six-to-eight-millimetre holes on a two-metre bamboo-sheathed haft, worked with a flat-bladed raft-herding spatula. The signature tool, found in no jaggery yard, is the sugar-aerating scraping paddle: a hardwood blade of portia or tamarind about three hundred and fifty millimetres long and sixty wide, bevelled to a chisel edge on the leading face, hafted long enough for two men to stand off the hot granite rubbing trough and work the figure-of-eight stroke, the blade dressed with beeswax and never oiled. Round these stand the shallow granite rubbing trough, three nested bamboo grading sieves, the long-handled bagasse rake, the brass padi and marakkal measures, and the palmyra-fibre juice strainer.",
        "summary_ta": "மோகனூர் உரசல் கொட்டகையின் கனப் பொருட்கள் நான்கு வேறு கைவினைகளிலிருந்து வாங்கப்படுகின்றன; கட்டி வெல்லக் கொட்டகையிலிருந்து இதை வேறுபடுத்துவது இதில் இல்லாத ஒன்று - வார்ப்பு அச்சுகள் இங்கு எதுவும் இல்லை. இறுதி நிலைக் கொப்பரைகள், எழுபத்தெட்டு பங்கு செம்பும் இருபத்திரண்டு பங்கு தகரமும் கொண்ட கனத்த வார்ப்பு வெண்கலப் பாத்திரங்கள்; வாய் விட்டம் ஒன்றரை முதல் இரண்டே கால் மீட்டர், அடிப்பகுதித் தடிமன் நாற்பது முதல் அறுபது மில்லிமீட்டர்; மடித்த தடித்த விளிம்புடனும் தூக்குக் கழிக்கான நான்கு காதுகளுடனும் வார்க்கப்படுகின்றன; மெல்லிய இரும்புக்கு மாறாக வெண்கலம் தேர்வு செய்யப்படுவதற்குக் காரணம், அது வெப்பத்தைச் சமமாகப் பரப்புவதும், இரும்புத் தானேட்டால் அம்பர் நிற குருணையைக் கறுக்கவும் புள்ளியிடவும் செய்யாததும் ஆகும்; அதே வரிசையின் முன் நிலைக் கொப்பரைகள் ஆணியிட்ட இரும்பாக இருக்கலாம், ஆனால் இழுப்பு, உரசல் கொப்பரைகள் எப்போதும் வெண்கலமே. அழுக்கு நீக்கும் கருவி, இரண்டு மீட்டர் மூங்கில் உறையிட்ட கைப்பிடியில் அமர்ந்த, ஆறு முதல் எட்டு மில்லிமீட்டர் துளைகள் கொண்ட முந்நூறு மில்லிமீட்டர் தட்டையான அடித்த வெண்கல துளைக்கரண்டி; அதனோடு மிதக்கும் தட்டை ஓட்டும் தட்டைக் கரண்டியும் சேரும். எந்த வெல்லக் கொட்டகையிலும் காணாத தனித்துவக் கருவி சர்க்கரை தேய்க்கும் துடுப்பு: பூவரசு அல்லது புளிய மரத்தின் முந்நூற்று ஐம்பது மில்லிமீட்டர் நீளமும் அறுபது மில்லிமீட்டர் அகலமும் கொண்ட அலகு, முன் முகத்தில் உளிவிளிம்பாகச் சீவப்பட்டு, சூடான கருங்கல் தொட்டியிலிருந்து இரு பேர் விலகி நின்று எண் வடிவ அசைவில் தேய்க்கும் அளவுக்கு நீண்ட கைப்பிடியில் பொருத்தப்பட்டு, தேன்மெழுகால் பதப்படுத்தப்பட்டு எண்ணெய் தடவப்படாமல் வைக்கப்படுகிறது. இவற்றைச் சுற்றி தாழ்ந்த கருங்கல் உரசல் தொட்டி, ஒன்றினுள் ஒன்றாக அமரும் மூன்று மூங்கில் சல்லடைகள், நீள் கைப்பிடிச் சக்கை வாருகோல், பித்தளைப் படி மற்றும் மரக்கால் அளவைகள், பனை நார்ச் சாறு வடிகட்டி ஆகியவை நிற்கின்றன.",
        "sources": [
            "Castes and Tribes of Southern India (Thurston, 1909)",
            "Salem District Gazetteer (Richards, 1918)",
            "Oral Testimony of Mohanur Bell-Metal Vat Founders and Rubbing Paddle Carvers"
        ],
        "content": "# Heavy Bronze Boiling Vats, Perforated Scum Ladles & Hardwood Sugar-Aerating Scraping Paddles\n\nWhat marks this plant out from a block-jaggery yard is **what is missing: there are no casting moulds at all**.\n\n### 1. Cast Bell-Metal Finishing Vats (*வார்ப்பு வெண்கலக் கொப்பரை*)\n- **Seventy-eight parts copper to twenty-two parts tin**, **one and a half to two and a quarter metres** across the mouth, **forty to sixty millimetres thick at the base**.\n- Cast with a **rolled thickened rim and four lug ears** for the lifting pole.\n- Bronze is chosen over thin wrought iron because it **spreads heat evenly** and will not **pit and blacken the amber grain with iron tannate**; the **izhuppu and urasal vats are always bronze**.\n\n### 2. The Perforated Scum Ladle (*துளைக்கரண்டி*)\n- A hammered bronze disc of **three hundred millimetres pierced with six-to-eight-millimetre holes** on a **two-metre bamboo-sheathed haft**.\n- Worked with a **flat-bladed raft-herding spatula** during the three skims.\n\n### 3. The Sugar-Aerating Scraping Paddle (*தேய்க்கும் மரத் துடுப்பு*)\n- **Portia or tamarind hardwood**, blade about **three hundred and fifty by sixty millimetres**, **bevelled to a chisel edge on the leading face**.\n- Hafted long enough for **two men to stand off the hot granite trough** and work the **figure-of-eight stroke**; dressed with **beeswax and never oiled**.\n\n### 4. The Rest of the Bench (*மற்றைய கருவிகள்*)\n- The **shallow granite rubbing trough**, **three nested bamboo grading sieves**, the **long-handled bagasse rake**, the **brass padi and marakkal measures**, and the **palmyra-fibre juice strainer**.\n"
    },
    {
        "slug": "concept-sucrose-crystallization-kinetics-reducing-sugars-and-non-centrifugal-granulation",
        "file": "concept-sucrose-crystallization-kinetics-reducing-sugars-and-non-centrifugal-granulation.md",
        "category": "concept",
        "name_en": "Sucrose Supersaturation Kinetics, Invert Sugar Lubrication & Non-Centrifugal Polycrystalline Rubbing",
        "name_ta": "சுக்ரோஸ் மீசெறிவூட்டல் இயங்கியல், குளுக்கோஸ்-பிரக்டோஸ் உராய்வுத்தன்மை மற்றும் குருணைப் படிகமாக்கல் அறிவியல்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "science",
        "summary_en": "Why a rubbed strike yields loose grain where an undisturbed strike yields a block is a question of supersaturation kinetics and shear, not of recipe. Boiling drives the syrup across the metastable zone until the supersaturation coefficient sits near one point one five to one point two five, where sucrose will grow on an existing face but will not nucleate spontaneously; the boiling-point elevation read on the pan, about eight to twelve degrees above water at the strike, is in effect a Duhring-line reading of that concentration. Left alone, the mass passes into labile supersaturation, nucleates everywhere at once, and the interlocking dendrites cement into a single amorphous-to-microcrystalline slab. Rubbing changes the kinetics in two ways: the paddle stroke seeds the mass by abrading fines off already-formed grains, giving shear-induced secondary nucleation at a controlled rate, and it keeps breaking the growing crystals apart so each becomes an independent polycrystalline agglomerate rather than a node in a continuous lattice. The retained invert sugars do the rest. Glucose and fructose at eight to twelve percent raise the mother liquor viscosity and lower the diffusion rate of sucrose to the crystal face, deliberately slowing growth, suppress runaway nucleation by raising total solubility, and above all stay as a non-crystallising amorphous film round every grain whose glass transition is low enough to act as a lubricant, which is precisely what prevents fusion. Because no centrifuge removes that film, Ostwald ripening and caking are held off only by drying to two or three percent moisture, and the whole mother liquor, with its minerals and polyphenols, remains part of the product.",
        "summary_ta": "தேய்த்த பாகு உதிரி குருணையைத் தரும்போது தேய்க்காத பாகு கட்டியாக உறைவது சமையல் குறிப்பின் வேறுபாடு அன்று, மீசெறிவூட்டல் இயங்கியலும் வெட்டு விசையும் சார்ந்த வினா. கொதிக்கும்போது பாகு நிலைப்புறு மண்டலத்தைக் கடந்து, மீசெறிவுக் கெழு ஒன்று புள்ளி ஒன்று ஐந்து முதல் ஒன்று புள்ளி இரண்டு ஐந்து வரை வரும் நிலைக்கு உயர்கிறது; இந்நிலையில் சுக்ரோஸ் ஏற்கெனவே உள்ள படிக முகத்தில் வளரும், ஆனால் தானாகக் கருவுறாது; கொப்பரையில் பார்க்கும் கொதிநிலை உயர்வு - இறக்கும் பதத்தில் நீரைவிட எட்டு முதல் பன்னிரண்டு பாகை அதிகம் - அந்தச் செறிவின் டூரிங் கோட்டு வாசிப்பேயாகும். தொடாமல் விட்டால், திணிவு நிலையற்ற மீசெறிவுக்குச் சென்று எல்லா இடத்திலும் ஒருசேரக் கருவுற்று, பிணைந்த படிகக் கிளைகள் ஒரே கட்டியாக இறுகிவிடும். தேய்த்தல் இரு வழிகளில் இயங்கியலை மாற்றுகிறது: துடுப்பின் அசைவு ஏற்கெனவே உருவான குருணைகளிலிருந்து நுண் துகள்களை உரித்து விதையாக்கி, கட்டுப்பட்ட வேகத்தில் வெட்டுத் தூண்டிய இரண்டாம் நிலைக் கருவுறுதலைத் தருகிறது; மேலும் வளரும் படிகங்களை இடைவிடாமல் பிரிப்பதால், ஒவ்வொன்றும் தொடர் படிகக் கட்டமைப்பின் முடிச்சாக அன்றி தனித்த பல்படிகத் திரளாக மாறுகிறது. மீதமுள்ள குளுக்கோஸும் பிரக்டோஸும் எஞ்சிய வேலையைச் செய்கின்றன: எட்டு முதல் பன்னிரண்டு விழுக்காட்டில் அவை தாய்ப் பாகின் பிசுபிசுப்பை உயர்த்தி, படிக முகத்திற்கு சுக்ரோஸ் பரவும் வேகத்தைக் குறைத்து வளர்ச்சியை வேண்டுமென்றே தாமதிக்கின்றன; மொத்தக் கரைதிறனை உயர்த்திக் கட்டுக்கடங்காக் கருவுறுதலை அடக்குகின்றன; எல்லாவற்றிற்கும் மேலாக, ஒவ்வொரு குருணையையும் சுற்றி படிகமாகாத படலமாகத் தங்கி, அதன் கண்ணாடி மாறுநிலை தாழ்வாக இருப்பதால் உராய்வு நீக்கியாகச் செயல்பட்டு ஒட்டுதலைத் தடுக்கின்றன. சுழற்றி அந்தப் படலம் நீக்கப்படாததால், ஆஸ்வால்ட் முதிர்வும் கட்டியாதலும் இரண்டு மூன்று விழுக்காட்டு ஈரம் வரை உலர்த்துவதாலே தடுக்கப்படுகின்றன; தாய்ப் பாகு முழுவதும், அதன் கனிமங்களோடும் பலபினோல்களோடும், பொருளின் பகுதியாகவே நிலைக்கிறது.",
        "sources": [
            "Journal of Food Engineering, Crystallization Kinetics of Supersaturated Sucrose Solutions",
            "Indian Institute of Sugarcane Research, Studies in Non-Centrifugal Sugar Granulation",
            "National Sugar Institute Kanpur, Khandasari Boiling House Chemistry Bulletins"
        ],
        "content": "# Sucrose Supersaturation Kinetics, Invert Sugar Lubrication & Non-Centrifugal Polycrystalline Rubbing\n\nLoose grain versus one slab is a question of **supersaturation kinetics and shear**, not of recipe.\n\n### 1. The Metastable Zone and the Duhring Reading (*நிலைப்புறு மண்டலம்*)\n- Boiling carries the syrup to a **supersaturation coefficient near 1.15 to 1.25**, where sucrose **grows on an existing face but will not nucleate spontaneously**.\n- The **boiling-point elevation of eight to twelve degrees above water** at the strike is in effect a **Duhring-line reading** of that concentration.\n- Left alone, the mass enters **labile supersaturation**, **nucleates everywhere at once**, and the **interlocking dendrites cement into one slab**.\n\n### 2. What the Paddle Actually Does (*வெட்டுத் தூண்டிய கருவுறுதல்*)\n- The stroke **abrades fines off formed grains**, giving **shear-induced secondary nucleation at a controlled rate**.\n- It keeps **breaking growing crystals apart**, so each becomes an **independent polycrystalline agglomerate**.\n\n### 3. Invert Sugar as Lubricant (*குளுக்கோஸ்-பிரக்டோஸ் படலம்*)\n- Glucose and fructose at **eight to twelve percent** **raise mother-liquor viscosity**, **slow sucrose diffusion to the crystal face**, and **raise total solubility** to suppress runaway nucleation.\n- They remain a **non-crystallising amorphous film** of **low glass transition** round each grain — the **lubricant that prevents fusion**.\n\n### 4. The Price of No Centrifuge (*சுழற்றி இல்லாமை*)\n- **Ostwald ripening and caking** are held off **only by drying to two or three percent moisture**.\n- The **whole mother liquor**, with its **minerals and polyphenols**, stays part of the product.\n"
    },
    {
        "slug": "concept-mohanur-cauvery-riverine-alluvium-and-high-sucrose-riparian-sugarcane-terroir",
        "file": "concept-mohanur-cauvery-riverine-alluvium-and-high-sucrose-riparian-sugarcane-terroir.md",
        "category": "concept",
        "name_en": "Mohanur Cauvery Riverine Alluvium, Floodplain Hydrology & High-Brix Saccharum Terroir",
        "name_ta": "மோகனூர் காவேரி ஆற்றங்கரை வண்டல்மண், வெள்ளச் சமவெளி நீரியல் மற்றும் அதிக சர்க்கரைத்திறன் கரும்புச் சூழலியல்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The material case for a country-sugar belt at latitude 11.0500 north and longitude 78.1400 east rests on a floodplain that renews its own fertility and on a cane that ripens into a dry cold spell. The Mohanur reach lies on the middle Cauvery, where the river has cut through the Peninsular Gneissic Complex and laid down a deep stratified vandal loam of fine mica-bearing silt over coarse channel sand; each flood recession sheets fresh silt across the first terrace, so the cane ground is manured by hydrology rather than by cartage, while the sand bed below drains freely enough that twelve-month cane never waterlogs at the root crown. A perched water table standing two to four metres down, with its capillary fringe reaching into the rooting zone, lets the crop draw moisture between anicut-fed channel turns; the loam carries high base saturation with a mildly alkaline reaction of pH seven point four to eight point two and good exchangeable potassium, which favours sucrose storage over vegetative bulk. The decisive factor is the ripening calendar: cane standing through the dry Thai cold nights undergoes the sucrose-accumulating arrest that lifts juice from the fourteen to sixteen degrees Brix of a growing stalk to eighteen to twenty-one at harvest, with a purity coefficient of eighty-two to eighty-six and a bottom-to-top internode Brix gradient the cutter reads by thumbnail before committing the field. Thick-rinded hardy nattu karumbu of the Saccharum barberi and sinense lineages, rather than soft chewing cane, is grown here because it mills on granite rollers without shattering and tolerates propping against the river wind.",
        "summary_ta": "அட்ச ரேகை 11.0500 வடக்கிலும் தீர்க்க ரேகை 78.1400 கிழக்கிலும் ஒரு நாட்டுச் சர்க்கரைப் பட்டி நிலைபெற்றதற்கான பொருள்சார் காரணம், தன் வளத்தைத் தானே புதுப்பிக்கும் வெள்ளச் சமவெளியும், வறண்ட குளிர்ப் பருவத்தில் முதிரும் கரும்பும் ஆகும். மோகனூர் பகுதி நடு காவேரியில் அமைந்திருக்கிறது; இங்கு ஆறு தீபகற்பப் பட்டைக்கல் தொகுதியை அறுத்துச் சென்று, கரடுமுரடான ஆற்றுமணலின் மேல் நுண்ணிய மைக்கா கலந்த வண்டலின் ஆழமான அடுக்குமண்ணைப் படியவைத்திருக்கிறது; ஒவ்வொரு வெள்ள வடிவும் முதல் படுகையின்மேல் புதிய வண்டலைத் தாளாகப் பரப்புவதால், கரும்பு நிலம் வண்டி ஏற்றிக் கொண்டுவரும் எருவால் அன்றி நீரியலால் வளமூட்டப்படுகிறது; கீழே உள்ள மணல் படுகை தாராளமாக வடிகால் தருவதால் பன்னிரண்டு மாதக் கரும்பு வேர் முடியில் நீர் தேங்காது. இரண்டு முதல் நான்கு மீட்டர் ஆழத்தில் நிற்கும் தூக்கு நீர்மட்டமும், வேர்ப் பகுதி வரை எழும் அதன் நுண்புழை ஈரப் பட்டையும், அணைக்கட்டு வாய்க்கால் முறைகளுக்கு இடையே பயிர் ஈரம் எடுத்துக்கொள்ள உதவுகின்றன; மண் உயர் கார அடிப்படை நிறைவுடன் ஏழு புள்ளி நான்கு முதல் எட்டு புள்ளி இரண்டு கார அளவிலும் நல்ல பரிமாற்றப் பொட்டாசியத்திலும் இருப்பதால், தழைப் பெருக்கத்தைவிட சர்க்கரைச் சேமிப்புக்கே சாதகமாகிறது. தீர்மானிக்கும் காரணி முதிர்வுக் காலக்கணக்கு: வறண்ட தை மாதக் குளிர் இரவுகளில் நிற்கும் கரும்பு சர்க்கரை சேர்க்கும் தேக்க நிலைக்கு உள்ளாகி, வளரும் தண்டின் பதினான்கு - பதினாறு பிரிக்ஸிலிருந்து அறுவடையில் பதினெட்டு - இருபத்தொன்று வரை சாற்றை உயர்த்துகிறது; தூய்மைக் கெழு எண்பத்திரண்டு முதல் எண்பத்தாறு; அடியிலிருந்து நுனி வரை கணுவுக்குக் கணு மாறும் பிரிக்ஸ் ஏற்றத்தை வெட்டுபவன் கைவிரல் நகத்தால் சுவைத்தறிந்தே வயலை ஒப்புக்கொள்கிறான். மெல்லும் இனிப்புக் கரும்புக்கு மாறாக, சாக்கரம் பார்பெரி மற்றும் சினென்சே மரபைச் சேர்ந்த தடித்த தோல் கொண்ட திடமான நாட்டுக் கரும்பே இங்கு பயிராகிறது; அது கருங்கல் உருளைகளில் சிதறாமல் பிழியப்படுவதோடு ஆற்றுக் காற்றுக்கு எதிராகக் கட்டித் தாங்கவும் ஏற்றது.",
        "sources": [
            "Geological Survey of India, Alluvial Stratigraphy of the Middle Cauvery Valley",
            "Sugarcane Breeding Institute Coimbatore, Varietal and Juice Quality Bulletins",
            "Namakkal District Statistical Handbook"
        ],
        "content": "# Mohanur Cauvery Riverine Alluvium, Floodplain Hydrology & High-Brix Saccharum Terroir\n\nA country-sugar belt at **lat 11.0500 N, lng 78.1400 E** rests on a floodplain that **manures itself** and a cane that **ripens into a dry cold spell**.\n\n### 1. Vandal Loam over Channel Sand (*வண்டல் மண்*)\n- The middle Cauvery has cut the **Peninsular Gneissic Complex** and laid **deep stratified vandal loam of fine mica-bearing silt over coarse channel sand**.\n- Each **flood recession sheets fresh silt** across the first terrace — **manured by hydrology, not cartage** — while the **sand bed drains** so twelve-month cane **never waterlogs at the root crown**.\n\n### 2. The Perched Water Table (*தூக்கு நீர்மட்டம்*)\n- A table **two to four metres down**, its **capillary fringe reaching the rooting zone**, carries the crop **between anicut-fed channel turns**.\n- **High base saturation**, **pH 7.4 to 8.2** and good **exchangeable potassium** favour **sucrose storage over vegetative bulk**.\n\n### 3. The Thai Cold-Spell Ripening Calendar (*தை முதிர்வு*)\n- Dry **Thai cold nights** force the **sucrose-accumulating arrest** that lifts juice from **fourteen-to-sixteen Brix growing to eighteen-to-twenty-one at harvest**.\n- **Purity coefficient eighty-two to eighty-six**, with a **bottom-to-top internode Brix gradient** the cutter reads **by thumbnail**.\n\n### 4. Thick-Rinded Nattu Karumbu (*நாட்டுக் கரும்பு*)\n- Hardy **Saccharum barberi and sinense** lineages, not soft chewing cane.\n- They **mill on granite rollers without shattering** and **tolerate propping against the river wind**.\n"
    },
    {
        "slug": "concept-sangam-curing-canons-of-karumbu-pagu-confections-and-agronomic-feasts",
        "file": "concept-sangam-curing-canons-of-karumbu-pagu-confections-and-agronomic-feasts.md",
        "category": "concept",
        "name_en": "Sangam Agronomic Cane Harvest Lore, Karumbu Juice Feasts & Perumpanarruppadai Mill Mechanics",
        "name_ta": "சங்ககாலக் கரும்பு அறுவடை மரபு, கரும்புச் சாற்று விருந்தோம்பல் மற்றும் பெரும்பாணாற்றுப்படை ஆலையியல் பதிவுகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "A cane belt carries a body of custom that tells the cutter, the mill hand and the boiling master what may be done and when, and it is observed on the Mohanur reach as strictly as any measurement. The field opens with the aalai thirappu, the mill-opening day, when the first cut bundle is stood upright at the field edge, a pair of whole canes is tied at the house doorpost for Thai Pongal and offered with the first juice to Pillaiyar, and the very first ladle of syrup off the pan is poured back onto the hearth mouth before any of it is tasted. The shed then observes purity rules that are chemistry wearing ritual dress: no salt, no tamarind and no curd may be brought near the open pans, menstruating and mourning households stand out of the shed, and footwear stops at the trough line, because a trace of acid or chloride will invert a strike and a smear of fat will kill the rubbing. Labour custom fixes the shares: the crushing team is paid in juice measured by the paanai, the boiling master takes his share in the first fine grade, the cutter's children claim the sweet cane tops and the mill bullocks take the rest as fodder, and the aalai paattu work song is pitched to the bullock's round so that the sweep tempo and the song are one clock. The night of the strike is itself a feast, with hot nurukku crumble eaten off the paddle and thin paagu sipped from the cooling pan. Perumpanarruppadai's picture of the creaking cane press and the sugar-rich tract, and Purananuru's tall cane of the watered country, are the oldest written form of these same conventions.",
        "summary_ta": "ஒரு கரும்புப் பட்டிக்குத் தனக்கான மரபு நெறிகள் உண்டு; வெட்டுபவனுக்கும் ஆலைக்காரனுக்கும் காய்ச்சல் தலைவனுக்கும் எதை எப்போது செய்யலாம் என்பதை அவை சொல்கின்றன; மோகனூர்ப் பகுதியில் அவை எந்த அளவீட்டையும்போல் கறாராகக் கடைப்பிடிக்கப்படுகின்றன. ஆலைத் திறப்பு நாளில் வயல் தொடங்குகிறது: முதல் வெட்டுக் கட்டு வயல் ஓரத்தில் நிமிர்த்தி நிற்கவைக்கப்படுகிறது, தைப் பொங்கலுக்கு ஒரு சோடி முழுக் கரும்பு வீட்டு வாசல் நிலையில் கட்டப்பட்டு முதல் சாற்றோடு பிள்ளையாருக்குப் படைக்கப்படுகிறது, கொப்பரையிலிருந்து எடுக்கும் முதல் கரண்டிப் பாகு யாரும் சுவைப்பதற்கு முன் அடுப்பு வாயிலேயே மீண்டும் ஊற்றப்படுகிறது. பின் கொட்டகை தூய்மை நெறிகளைக் கடைப்பிடிக்கிறது - அவை சடங்கு உடை அணிந்த வேதியியலே: திறந்த கொப்பரைகளுக்கு அருகில் உப்பு, புளி, தயிர் கொண்டுவரக் கூடாது, தீட்டும் இழவும் உள்ள குடும்பங்கள் கொட்டகைக்கு வெளியே நிற்கின்றன, செருப்பு தொட்டி எல்லையில் நிற்கிறது; ஏனெனில் சிறிதளவு அமிலமோ குளோரைடோ ஒரு பாகை முழுதும் உடைத்துவிடும், கொழுப்புப் பூச்சு உரசலையே கெடுத்துவிடும். உழைப்புப் பங்குகளை மரபு நிர்ணயிக்கிறது: பிழியும் குழு பானையால் அளந்த சாற்றில் கூலி பெறுகிறது, காய்ச்சல் தலைவன் முதல் நுண் தரத்தில் பங்கெடுக்கிறான், வெட்டுபவனின் பிள்ளைகள் இனிய கரும்பு நுனிகளைக் கோருகின்றன, எஞ்சியது ஆலை மாடுகளின் தீவனம்; ஆலைப் பாட்டு மாட்டின் சுற்றுக்கு இசைவாகப் பாடப்படுவதால் சுற்றின் தாளமும் பாட்டும் ஒரே கடிகாரமாகின்றன. பாகு இறக்கும் இரவே ஒரு விருந்து - துடுப்பிலேயே சுடச்சுட நுறுக்கு, குளிரும் கொப்பரையிலிருந்து மெல்லிய பாகு. பெரும்பாணாற்றுப்படை காட்டும் கிறீச்சிடும் கரும்பாலையும் சர்க்கரை செழித்த நாடும், புறநானூறு பேசும் நீர்வளம் மிக்க நாட்டின் உயர்ந்த கரும்பும், இந்த மரபுகளின் தொன்மையான எழுத்து வடிவமே.",
        "sources": [
            "Perumpanarruppadai (Pattuppattu Anthology)",
            "Purananuru (Ettuthogai Anthology)",
            "Oral Testimony of Mohanur Mill-Opening Elders and Boiling Shed Masters"
        ],
        "content": "# Sangam Agronomic Cane Harvest Lore, Karumbu Juice Feasts & Perumpanarruppadai Mill Mechanics\n\nThe belt's custom tells the cutter, the mill hand and the boiling master **what may be done and when** — kept as strictly as any measurement.\n\n### 1. Aalai Thirappu, the Mill-Opening Day (*ஆலைத் திறப்பு*)\n- The **first cut bundle is stood upright at the field edge**; a **pair of whole canes is tied at the house doorpost for Thai Pongal** and offered with the **first juice to Pillaiyar**.\n- The **first ladle of syrup is poured back onto the hearth mouth** before anyone tastes it.\n\n### 2. Purity Rules as Chemistry in Ritual Dress (*கொட்டகைத் தூய்மை நெறி*)\n- **No salt, no tamarind, no curd** near the open pans; **footwear stops at the trough line**.\n- A trace of **acid or chloride inverts a strike**; a **smear of fat kills the rubbing**.\n\n### 3. Shares, Fodder and the Sweep-Tempo Song (*ஆலைப் பாட்டு*)\n- The crushing team is **paid in juice measured by the paanai**; the **boiling master takes the first fine grade**.\n- The **cutter's children claim the sweet cane tops**, the **mill bullocks take the rest as fodder**.\n- The **aalai paattu is pitched to the bullock's round**, so **sweep tempo and song are one clock**.\n\n### 4. The Night of the Strike (*பாகு இறக்கும் இரவு*)\n- Hot **nurukku crumble eaten off the paddle**, thin **paagu sipped from the cooling pan**.\n- **Perumpanarruppadai's creaking cane press** and **Purananuru's tall cane of the watered country** are the oldest written form of these conventions.\n"
    },
    {
        "slug": "institution-mohanur-traditional-sugarcane-crushing-guilds-and-jaggery-cooperative-mandis",
        "file": "institution-mohanur-traditional-sugarcane-crushing-guilds-and-jaggery-cooperative-mandis.md",
        "category": "institution",
        "name_en": "Mohanur Hereditary Sugarcane Crushing Guilds and Cauvery Belt Nattu Sarkarai Mandis",
        "name_ta": "மோகனூர் பாரம்பரிய கரும்பாலைத் தொழிலாளர் சங்கங்கள் மற்றும் காவேரிக்கரை நாட்டுச் சர்க்கரை மண்டிகள்",
        "era": "Medieval to Modern Era",
        "year_start": 900,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The organisation of the Mohanur country-sugar trade rests on two bodies: the hereditary crushing and boiling teams, and the riverfront commission mandi that finances and clears their output. A working shed is staffed by a named crew of about nine under a boiling master, with a sweep driver, two feeders, a bagasse raker and two rubbing hands, each post inherited in the household and each paid a customary share rather than a daily wage. Because a granite roller set and a bronze vat line cost more than any one family can carry, the sheds run on a varisai rotation in which neighbouring cultivators take the mill in a fixed order through the season, pay the crew in juice and grain, and leave the owner a share of the fine grade for plant and repair; the guild keeps the order, settles disputes over place in the rotation, and apprentices boys through the sweep and raking posts before letting them near a trough. Downstream the mandi advances credit against standing cane before the Thai cutting, takes a commission on the amber grain it clears, weighs by the brass padi and the twenty-padi marakkal, and grades on grain, colour and caking before setting price. Its trade moved out by cart along the Namakkal and Karur roads and later by rail, and in the twentieth century the same households were brought under cooperative sugar-mill procurement, which pulled cane away from the hand sheds and left country-sugar rubbing a shrinking seasonal craft alongside an industrial crystal-sugar economy.",
        "summary_ta": "மோகனூர் நாட்டுச் சர்க்கரை வணிகத்தின் அமைப்பு இரு நிறுவனங்களில் நிற்கிறது: பாரம்பரியமாகத் தொழில் செய்யும் பிழிதல் - காய்ச்சல் குழுக்கள், மற்றும் அவற்றின் விளைபொருளுக்கு முன்பணம் தந்து விற்பனை செய்யும் கரையோரக் கமிஷன் மண்டி. இயங்கும் ஒரு கொட்டகையில் காய்ச்சல் தலைவனின் கீழ் சுமார் ஒன்பது பேர் கொண்ட பெயரிடப்பட்ட குழு இருக்கும் - ஒரு சுற்றோட்டி, இரு கரும்பு செலுத்துபவர், ஒரு சக்கை வாருபவர், இரு உரசல் கைகள்; ஒவ்வொரு பதவியும் குடும்பத்துள் பரம்பரையாக வருகிறது, நாள் கூலிக்கு மாறாக மரபுப் பங்கே தரப்படுகிறது. கருங்கல் உருளைத் தொகுதியும் வெண்கலக் கொப்பரை வரிசையும் ஒரு குடும்பம் தாங்கும் விலைக்கு மேல் இருப்பதால், கொட்டகைகள் வரிசை முறையில் இயங்குகின்றன: அக்கம்பக்கத்து உழவர்கள் பருவம் முழுக்க நிர்ணயித்த வரிசையில் ஆலையை எடுத்து, குழுவுக்கு சாற்றிலும் குருணையிலும் கூலி தந்து, கருவி பழுதுக்காக உரிமையாளருக்கு நுண் தரத்தில் பங்கு விட்டுச் செல்கிறார்கள்; வரிசையைக் காப்பதும், இடம் பற்றிய தகராறுகளைத் தீர்ப்பதும், சிறுவர்களை சுற்றோட்டலிலும் சக்கை வாருதலிலும் பழக்கிய பின்பே தொட்டியருகே அனுமதிப்பதும் சங்கத்தின் பணி. கீழ்முனையில் மண்டி, தை அறுவடைக்கு முன்பே நிற்கும் கரும்பின்மேல் முன்பணம் தந்து, தான் விற்கும் அம்பர் குருணைக்கு கமிஷன் பெற்று, பித்தளைப் படியாலும் இருபது படி மரக்காலாலும் எடைபோட்டு, குருணை, நிறம், கட்டியாதல் பார்த்துத் தரம் பிரித்து விலை நிர்ணயிக்கிறது. இந்த வணிகம் நாமக்கல், கரூர் சாலைகளில் வண்டியாலும் பின்னர் இரயிலாலும் வெளியே சென்றது; இருபதாம் நூற்றாண்டில் அதே குடும்பங்கள் கூட்டுறவு சர்க்கரை ஆலைக் கொள்முதலின் கீழ் கொண்டுவரப்பட்டதால், கரும்பு கைக்கொட்டகைகளிலிருந்து விலகி, நாட்டுச் சர்க்கரை உரசல் தொழில் தொழிற்சாலைப் படிக சர்க்கரைப் பொருளாதாரத்தின் பக்கத்தில் சுருங்கும் பருவக் கைவினையாக எஞ்சியது.",
        "sources": [
            "Salem District Gazetteer (Richards, 1918)",
            "Report of the Indian Sugar Committee (1920)",
            "Oral Testimony of Mohanur Crushing Guild Elders and Riverfront Mandi Commission Agents"
        ],
        "content": "# Mohanur Hereditary Sugarcane Crushing Guilds and Cauvery Belt Nattu Sarkarai Mandis\n\nTwo bodies hold the trade together: the **hereditary crushing and boiling teams**, and the **riverfront commission mandi** that finances and clears their grain.\n\n### 1. The Named Crew of Nine (*ஒன்பது பேர் குழு*)\n- Under a **boiling master**: a **sweep driver, two feeders, a bagasse raker and two rubbing hands**.\n- Each post is **inherited in the household** and paid a **customary share, not a daily wage**.\n\n### 2. The Varisai Rotation (*வரிசை முறை*)\n- A **granite roller set and a bronze vat line** cost more than one family can carry, so neighbouring cultivators **take the mill in a fixed order** through the season.\n- They **pay the crew in juice and grain** and leave the owner a **share of the fine grade for plant and repair**; the guild **keeps the order and settles place disputes**.\n- Boys are **apprenticed through sweep and raking posts** before going near a trough.\n\n### 3. The Commission Mandi (*கமிஷன் மண்டி*)\n- **Advances credit against standing cane** before the **Thai cutting**, takes a **commission on the amber grain**, weighs by **brass padi and twenty-padi marakkal**.\n- **Grades on grain, colour and caking** before setting price.\n\n### 4. Cart, Rail and the Cooperative Mill (*கூட்டுறவு ஆலை*)\n- Trade moved by **cart along the Namakkal and Karur roads**, later by **rail**.\n- Twentieth-century **cooperative sugar-mill procurement** pulled cane from the hand sheds, leaving **country-sugar rubbing a shrinking seasonal craft**.\n"
    },
    {
        "slug": "place-mohanur-ancient-kongunadu-sugarcane-haven",
        "file": "place-mohanur-ancient-kongunadu-sugarcane-haven.md",
        "category": "place",
        "name_en": "Mohanur: Ancient Kongu-Nadu Cauvery Belt Sugarcane Crushing & Nattu Sarkarai Haven",
        "name_ta": "மோகனூர் - பண்டைய கொங்குநாட்டு காவேரிக்கரை கரும்பாலை மற்றும் நாட்டுச் சர்க்கரைத் தளம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Mohanur as a rubbing town: a marutham riverfront settlement at latitude 11.0500 north and longitude 78.1400 east on the middle Cauvery at the eastern march of ancient Kongu-Nadu, taken in this dossier not as a jaggery-casting village but as the hereditary seat of loose non-centrifugal country brown sugar, nattu sarkarai made by rubbing and never by moulding. Its working ground is the riverfront sand terrace, where upright charnockite roller mills stand in sunken stone beds under thatched sheds with their bullock sweeps circling, and the lime-rendered juice channels run from the mill bed down to the settling tanks; behind them the boiling lines of four pans sit in clay-luted tunnel flues fired on their own bagasse, and the shallow granite rubbing troughs where two hands work hardwood paddles in a figure-of-eight stroke are the one installation that defines the town. Its raw material is the twelve-month thick-rinded nattu karumbu of the flood-recession vandal loam on the first terrace, cut in the dry Thai cold spell at eighteen to twenty-one degrees Brix and milled within two hours; its fuel is sun-dried bagasse from the same mill; its vats come in from bell-metal founders and its paddles from portia and tamarind carvers. Its market is the riverfront commission mandi, weighing amber grain by the brass padi and the twenty-padi marakkal and sending it by cart on the Namakkal and Karur roads, and the town's later history is the story of that hand trade being drawn into cooperative crystal-sugar procurement.",
        "summary_ta": "மோகனூர் ஒரு உரசல் ஊராக: அட்ச ரேகை 11.0500 வடக்கிலும் தீர்க்க ரேகை 78.1400 கிழக்கிலும், பண்டைய கொங்குநாட்டின் கிழக்கு எல்லையில் நடு காவேரிக்கரையில் அமைந்த மருதநிலக் கரையோர ஊர்; இந்த ஆவணம் இதை வெல்லம் வார்க்கும் ஊராக அன்றி, வார்ப்பின்றி உரசலால் மட்டுமே செய்யப்படும் உதிரி நாட்டுச் சர்க்கரையின் பாரம்பரியத் தலமாகவே கொள்கிறது. இதன் தொழில் தளம் கரையோர மணல் படுகை - அங்கே செங்குத்துக் கருங்கல் உருளை ஆலைகள் கூரைக் கொட்டகைகளின் கீழ் தாழ்ந்த கல் மேடைகளில் நிற்கின்றன, மாட்டுச் சுற்றுத் தண்டுகள் சுழல்கின்றன, சுண்ணாம்புப் பூச்சுச் சாறு வாய்க்கால்கள் ஆலை மேடையிலிருந்து தெளிவுத் தொட்டிகள் வரை ஓடுகின்றன; அவற்றுக்குப் பின்னால் நான்கு கொப்பரை காய்ச்சல் வரிசைகள் களிமண் பூசிய சுரங்கப் புகைப்பாதைகளில் தம் சக்கையையே எரிபொருளாகக் கொண்டு அமர்கின்றன; இரு கைகள் மரத் துடுப்புகளால் எண் வடிவ அசைவில் தேய்க்கும் தாழ்ந்த கருங்கல் உரசல் தொட்டிகளே இந்த ஊரை வரையறுக்கும் ஒரே அமைப்பு. இதன் மூலப்பொருள், முதல் படுகையின் வெள்ள வண்டல் மண்ணில் வளரும் பன்னிரண்டு மாதத் தடித்த தோல் நாட்டுக் கரும்பு; வறண்ட தை குளிரில் பதினெட்டு முதல் இருபத்தொரு பிரிக்ஸில் வெட்டி இரு மணி நேரத்துக்குள் பிழியப்படுகிறது; எரிபொருள் அதே ஆலையின் வெயிலில் உலர்ந்த சக்கை; கொப்பரைகள் வெண்கலக் கன்னார்களிடமிருந்தும், துடுப்புகள் பூவரசு புளிய மரம் செதுக்குபவர்களிடமிருந்தும் வருகின்றன. இதன் சந்தை கரையோரக் கமிஷன் மண்டி - பித்தளைப் படியாலும் இருபது படி மரக்காலாலும் அம்பர் குருணையை எடைபோட்டு, நாமக்கல், கரூர் சாலைகளில் வண்டியில் அனுப்புகிறது; இந்த ஊரின் பின்னைய வரலாறு, அந்தக் கைத்தொழில் கூட்டுறவுப் படிக சர்க்கரைக் கொள்முதலுக்குள் இழுக்கப்பட்ட கதையே.",
        "sources": [
            "Salem District Gazetteer (Richards, 1918)",
            "Geological Survey of India, Alluvial Stratigraphy of the Middle Cauvery Valley",
            "Namakkal District Statistical Handbook"
        ],
        "content": "# Mohanur: Ancient Kongu-Nadu Cauvery Belt Sugarcane Crushing & Nattu Sarkarai Haven\n\nA **marutham riverfront settlement at lat 11.0500 N, lng 78.1400 E** on the **middle Cauvery** at the **eastern march of ancient Kongu-Nadu** — taken here **not as a jaggery-casting village** but as the seat of **loose non-centrifugal country brown sugar, rubbed and never moulded**.\n\n### 1. The Riverfront Sand Terrace as Workshop (*கரையோர மணல் படுகை*)\n- **Upright charnockite roller mills** in **sunken stone beds** under thatched sheds, **bullock sweeps circling**.\n- **Lime-rendered juice channels** run from the mill bed down to the **settling tanks**.\n\n### 2. The One Defining Installation (*உரசல் தொட்டி*)\n- **Four-pan boiling lines** in **clay-luted tunnel flues fired on their own bagasse**.\n- The **shallow granite rubbing troughs**, where **two hands work hardwood paddles in a figure-of-eight stroke**, are what define the town.\n\n### 3. Cane, Fuel and Bought-In Plant (*மூலப்பொருளும் கருவியும்*)\n- **Twelve-month thick-rinded nattu karumbu** off the **flood-recession vandal loam** of the first terrace, cut in the **dry Thai cold spell at eighteen to twenty-one Brix** and **milled within two hours**.\n- Fuel is **sun-dried bagasse from the same mill**; **vats from bell-metal founders**, **paddles from portia and tamarind carvers**.\n\n### 4. The Riverfront Mandi and What Came After (*மண்டியும் பின்னைய காலமும்*)\n- Amber grain weighed by **brass padi and twenty-padi marakkal**, sent by **cart on the Namakkal and Karur roads**.\n- The town's later history is that **hand trade drawn into cooperative crystal-sugar procurement**.\n"
    },
    {
        "slug": "text-sangam-corpus-purananuru-and-perumpanarruppadai-on-ancient-sugarcane-crushing-mills",
        "file": "text-sangam-corpus-purananuru-and-perumpanarruppadai-on-ancient-sugarcane-crushing-mills.md",
        "category": "text",
        "name_en": "Sangam Classical Epics Purananuru & Perumpanarruppadai on Sugarcane Mills and Sweet Cane Juice",
        "name_ta": "கரும்பாலை பிழிதல் மற்றும் சாற்றுப் பெருக்கம் குறித்த சங்க இலக்கிய புறநானூறு மற்றும் பெரும்பாணாற்றுப்படைப் பாடல்கள்",
        "era": "Sangam Era to Medieval Era",
        "year_start": -300,
        "year_end": 1600,
        "thinai": "texts",
        "sources": [
            "Purananuru (Ettuthogai Anthology)",
            "Perumpanarruppadai (Pattuppattu Anthology)",
            "Tolkappiyam Porulatikaram"
        ],
        "summary_en": "The literary warrant for a cane-crushing and country-sugar craft in the Tamil country is read here as a record of plant and process rather than as praise poetry. Perumpanarruppadai, the bard's guide through the Tondai country, supplies the mechanical detail: a cane press worked under load with its characteristic creak, the stacked crushed stalk and the sweet smell of the boiling yard set among watered marutham fields, which is the earliest Tamil description of a mill as a working installation with a sound, a residue and a fire rather than as a metaphor. Purananuru supplies the agronomic and political frame, with the tall cane of the irrigated tract standing as the standard image of a chieftain's watered prosperity, cane and its juice entering the catalogue of a patron's abundance beside paddy and toddy, and the pressed cane serving the poets as a figure for a body spent in service. Read together with Tolkappiyam's Porulatikaram, which fixes cane and the watered field inside the marutham thinai and so tells us the craft belonged to settled riverine agriculture and not to pastoral or hill tracts, the three texts let a Cauvery-belt rubbing shed be dated in outline: the press, the boiling yard and the sweet syrup are attested from the Sangam strata, while the loose granular country sugar that the rubbing paddle makes is the later refinement laid on top of that attested base.",
        "summary_ta": "தமிழ்நாட்டில் கரும்பு பிழிதலும் நாட்டுச் சர்க்கரைக் கைவினையும் இருந்ததற்கான இலக்கியச் சான்று, இங்கே புகழ்ப் பாடலாக அன்றி கருவி மற்றும் செயல்முறைப் பதிவாகவே வாசிக்கப்படுகிறது. தொண்டை நாட்டின் வழியே பாணனை வழிப்படுத்தும் பெரும்பாணாற்றுப்படை இயந்திரச் செய்திகளைத் தருகிறது: சுமையில் இயங்கும் கரும்பாலையின் தனித்த கிறீச்சொலி, அடுக்கிய நசுங்கிய தண்டு, நீர்வளம் மிக்க மருதநில வயல்களுக்கு நடுவே காய்ச்சல் களத்தின் இனிய மணம் - ஆலையை உருவகமாக அன்றி, ஒலியும் கழிவும் நெருப்பும் கொண்ட இயங்கும் அமைப்பாகக் காட்டும் தொன்மையான தமிழ் விவரிப்பு இதுவே. புறநானூறு உழவியல் மற்றும் அரசியல் சட்டகத்தைத் தருகிறது: நீர்ப்பாசன நாட்டின் உயர்ந்த கரும்பு தலைவனின் நீர்வளச் செழிப்பின் நிலையான படிமமாக நிற்கிறது, கரும்பும் அதன் சாறும் நெல்லோடும் கள்ளோடும் சேர்ந்து கொடையாளியின் வளப் பட்டியலில் இடம்பெறுகின்றன, பிழிந்த கரும்பு பணியில் தேய்ந்த உடலுக்கான உருவகமாகப் புலவர்களுக்குப் பயன்படுகிறது. கரும்பையும் நீர்வள வயலையும் மருதத் திணையினுள் நிறுத்தி, இக்கைவினை ஆயர் நிலத்துக்கோ குறிஞ்சிக்கோ அன்றி நிலைத்த ஆற்றங்கரை வேளாண்மைக்கே உரியது என்பதைச் சொல்லும் தொல்காப்பியப் பொருளதிகாரத்துடன் சேர்த்து வாசிக்கும்போது, இம்மூன்று நூல்களும் காவேரிக்கரை உரசல் கொட்டகைக்கு ஒரு வரைவுக் காலக்கணக்கைத் தருகின்றன: ஆலையும் காய்ச்சல் களமும் இனிய பாகும் சங்க அடுக்கிலிருந்தே சான்றுபெறுகின்றன, உரசல் துடுப்பு உருவாக்கும் உதிரிக் குருணை நாட்டுச் சர்க்கரை அந்தச் சான்றுபெற்ற அடித்தளத்தின்மேல் பின்னர் ஏற்றப்பட்ட நுட்பமாகும்.",
        "content": "# Sangam Classical Epics Purananuru & Perumpanarruppadai on Sugarcane Mills and Sweet Cane Juice\n\nThese texts are read here as a **record of plant and process**, not as praise poetry.\n\n### 1. Perumpanarruppadai: the Mill as Installation (*பெரும்பாணாற்றுப்படை*)\n- The bard's guide gives the **mechanical detail**: a **cane press worked under load with its characteristic creak**, the **stacked crushed stalk**, the **sweet smell of the boiling yard** among **watered marutham fields**.\n- It is the **earliest Tamil description of a mill as a working installation** — with a **sound, a residue and a fire** — rather than as a metaphor.\n\n### 2. Purananuru: the Agronomic and Political Frame (*புறநானூறு*)\n- The **tall cane of the irrigated tract** is the standard image of a **chieftain's watered prosperity**.\n- **Cane and its juice** enter the **catalogue of a patron's abundance** beside paddy and toddy; the **pressed cane** figures a **body spent in service**.\n\n### 3. Tolkappiyam Places the Craft (*தொல்காப்பியம்*)\n- **Porulatikaram** fixes **cane and the watered field inside the marutham thinai**, so the craft belongs to **settled riverine agriculture**, not pastoral or hill tracts.\n\n### 4. What the Three Texts Can and Cannot Date (*காலக்கணக்கு*)\n- **Press, boiling yard and sweet syrup** are **attested from the Sangam strata**.\n- The **loose granular country sugar of the rubbing paddle** is the **later refinement** laid on that attested base.\n"
    }
]

EDGES = [
    [
        "technology-vertical-granite-roller-sugarcane-crushing-and-juice-expression",
        "supplies",
        "technology-multi-pan-open-hearth-juice-clarification-and-amorphous-nattu-sarkarai-granulation",
        "material_culture",
        "Sangam Era to Modern Era",
        "Double-pass granite roller expression delivers the eighteen to twenty-one Brix strained juice the four-pan hearth must have on the fire within two hours",
        "Field Survey"
    ],
    [
        "technology-multi-pan-open-hearth-juice-clarification-and-amorphous-nattu-sarkarai-granulation",
        "produces",
        "artifact-golden-amber-loose-granulated-nattu-sarkarai-and-solid-crystallized-panamkandu",
        "material_culture",
        "Sangam Era to Modern Era",
        "The low strike, okra-clarified syrup and figure-of-eight rubbing stroke yield the three screened grain grades, the karumbu paagu syrup and the panamkandu crystals",
        "Field Survey"
    ],
    [
        "artifact-heavy-cast-iron-and-bronze-boiling-vats-and-wooden-aerating-paddles",
        "uses_tool",
        "technology-multi-pan-open-hearth-juice-clarification-and-amorphous-nattu-sarkarai-granulation",
        "material_culture",
        "Sangam Era to Modern Era",
        "Bell-metal vats, the perforated scum ladle and the bevelled hardwood rubbing paddle are the bought-in plant the clarifying and granulating stage depends on",
        "Field Survey"
    ],
    [
        "concept-sucrose-crystallization-kinetics-reducing-sugars-and-non-centrifugal-granulation",
        "explains",
        "technology-multi-pan-open-hearth-juice-clarification-and-amorphous-nattu-sarkarai-granulation",
        "material_culture",
        "Classical to Modern Era",
        "Metastable zone kinetics and shear-induced secondary nucleation are the reason the strike is held low and rubbed rather than left to set",
        "Scientific Analysis"
    ],
    [
        "concept-sucrose-crystallization-kinetics-reducing-sugars-and-non-centrifugal-granulation",
        "explains",
        "artifact-golden-amber-loose-granulated-nattu-sarkarai-and-solid-crystallized-panamkandu",
        "material_culture",
        "Classical to Modern Era",
        "The retained invert film, Ostwald ripening and equilibrium humidity account for the grain grades, the caking limit and the mineral-bearing amber colour",
        "Scientific Analysis"
    ],
    [
        "concept-mohanur-cauvery-riverine-alluvium-and-high-sucrose-riparian-sugarcane-terroir",
        "enables",
        "technology-vertical-granite-roller-sugarcane-crushing-and-juice-expression",
        "material_culture",
        "Classical to Modern Era",
        "Flood-recession vandal loam, a perched water table and Thai cold-spell ripening put thick-rinded high-Brix cane within a two-hour haul of the roller bed",
        "Scientific Analysis"
    ],
    [
        "place-mohanur-ancient-kongunadu-sugarcane-haven",
        "hosts",
        "institution-mohanur-traditional-sugarcane-crushing-guilds-and-jaggery-cooperative-mandis",
        "material_culture",
        "Medieval to Modern Era",
        "The riverfront sand terrace and its mill sheds house the hereditary crushing crews and the commission mandi that finances and clears their grain",
        "Field Survey"
    ],
    [
        "institution-mohanur-traditional-sugarcane-crushing-guilds-and-jaggery-cooperative-mandis",
        "practices",
        "technology-vertical-granite-roller-sugarcane-crushing-and-juice-expression",
        "material_culture",
        "Medieval to Modern Era",
        "The varisai rotation, customary shares and apprentice ladder govern who drives the sweep, who feeds the nip and when each field is milled",
        "Field Survey"
    ],
    [
        "concept-sangam-curing-canons-of-karumbu-pagu-confections-and-agronomic-feasts",
        "contextualizes",
        "artifact-golden-amber-loose-granulated-nattu-sarkarai-and-solid-crystallized-panamkandu",
        "material_culture",
        "Sangam Era to Modern Era",
        "Mill-opening offerings, boiling shed purity rules and the strike-night nurukku feast fix who takes which grade and how the grain may be handled",
        "Literary Evidence"
    ],
    [
        "text-sangam-corpus-purananuru-and-perumpanarruppadai-on-ancient-sugarcane-crushing-mills",
        "documents",
        "concept-sangam-curing-canons-of-karumbu-pagu-confections-and-agronomic-feasts",
        "material_culture",
        "Sangam Era to Medieval Era",
        "Perumpanarruppadai's creaking press and boiling yard and Purananuru's tall irrigated cane are the earliest written record of these harvest and feast conventions",
        "Literary Evidence"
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
