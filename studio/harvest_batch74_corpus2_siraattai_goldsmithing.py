#!/usr/bin/env python3
"""
Harvester: Batch 74 Corpus 2 - Ancient Tamil Coconut Shell Charcoal Siraattai Kari & High-Heat Goldsmithing Metallurgy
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
        "slug": "technology-dense-coconut-endocarp-pyrolysis-and-low-ash-charcoal-quenching",
        "file": "technology-dense-coconut-endocarp-pyrolysis-and-low-ash-charcoal-quenching.md",
        "category": "technology",
        "name_en": "Dense Coconut Endocarp Pit Pyrolysis, Water Quenching & High-Calorific Charcoal Grading",
        "name_ta": "அடர்ந்த சிரட்டை மூடிய குழல் எரித்தல், நீரில் ஆற்றுதல் மற்றும் உயர் வெப்பக் கரி தரம் பிரிக்கும் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The Madurai South Avani Moola Street goldsmithing trade begins not at the crucible but at the fuel pit: siraattai kari, coconut shell charcoal, is manufactured and graded as a metallurgical fuel in its own right, and this dossier treats that burn as the first operation of the craft rather than as firewood gathering. Only the endocarp of fully mature thenga from the Vaigai grove belt is used, split in halves, sun-dried under ten percent moisture and scraped free of husk fibre and brown testa because any fibre carried into the pit raises the ash. The halves are stacked shell-down in a shallow earth pit of one and a quarter to one and a half metres across and about sixty centimetres deep and lit from the top, so the carbonization front travels downward against the draught and is starved rather than fanned; the burner progressively seals the rim with a wet earth and ash blanket and reads the pyrolysis window of four hundred to five hundred degrees Celsius purely by smoke colour, waiting for dense blue smoke to thin into a clear shimmering haze. The distinguishing step is what happens next: the whole pit is doused with Vaigai water from leather buckets, never smothered under earth, because smothering leaves tar-rich soft brown ends and bakes grit into the lumps, while quenching arrests ashing and freezes fixed carbon at seventy-five to eighty percent. The drenched kari is spread two days on a mat terrace to shed retained water, then graded, which is the step that makes it metallurgical fuel: every lump is rung by ear on a granite slab, a metallic ring passing as dense and a dull thud going back to the next pit, and the sound stock is screened over three bamboo sieves into kattai bench lumps of twenty to forty millimetres, nurukku crucible packing of five to twenty, and thool powder under five millimetres reserved for granulation beds and ash cupels, at a yield of twenty-eight to thirty-two percent of shell weight.",
        "summary_ta": "மதுரை தென் ஆவணி மூல வீதியின் பொற்கொல்லுத் தொழில் மூசையில் தொடங்குவதில்லை, கரிக் குழியில்தான் தொடங்குகிறது: தேங்காய்ச் சிரட்டைக் கரி எனும் சிரட்டை கரி, தனக்கே உரிய உலோகவியல் எரிபொருளாகச் செய்யப்பட்டுத் தரம் பிரிக்கப்படுகிறது; இந்த ஆவணம் அந்த எரிப்பை விறகு சேர்க்கும் வேலையாக அன்றி, கைவினையின் முதல் செயல்முறையாகவே கொள்கிறது. வைகைக் கரையோரத் தோப்புகளின் முற்றிலும் முதிர்ந்த தேங்காயின் உள்ளோடு மட்டுமே பயன்படுகிறது; அது இரண்டாகப் பிளக்கப்பட்டு, பத்து விழுக்காட்டுக்குக் கீழ் ஈரம் வரும்வரை வெயிலில் உலர்த்தப்பட்டு, நார்ச்சத்தும் பழுப்புத் தோலும் முழுமையாகச் சுரண்டப்படுகிறது - குழிக்குள் செல்லும் எந்த நாரும் சாம்பலைக் கூட்டுவதால். பிளவுகள் ஒன்றேகால் முதல் ஒன்றரை மீட்டர் விட்டமும் அறுபது சென்டிமீட்டர் ஆழமும் கொண்ட தாழ்ந்த மண் குழியில் குவிந்து மேலிருந்து பற்றவைக்கப்படுகிறது; எரி முனை காற்றுக்கு எதிராகக் கீழ்நோக்கிச் செல்வதால் தீ வீசாமல் அடங்கியே கரியாகிறது. எரிப்பவர் விளிம்பை ஈர மண்ணும் சாம்பலும் கொண்டு படிப்படியாக மூடி, நான்நூறு முதல் ஐநூறு பாகை வெப்ப எரிசிதைவு நிலையை புகையின் நிறத்தால் மட்டுமே கணிக்கிறார் - அடர் நீலப் புகை தெளிந்த ஒளிரும் மூட்டமாகும் தருணத்தைக் காத்திருக்கிறார். தனித்துவமான படி அதற்கு அடுத்தது: குழி முழுவதும் தோல் வாளிகளில் வைகை நீரால் நனைக்கப்படுகிறது, ஒருபோதும் மண்ணால் மூடி அணைக்கப்படுவதில்லை; மூடி அணைத்தால் தாரடர்ந்த மெத்தென்ற பழுப்பு விளிம்புகளும் கரியில் படிந்த மணலும் எஞ்சும், நீரில் ஆற்றினால் சாம்பலாதல் நின்று நிலைக்கார்பன் எழுபத்தைந்து முதல் எண்பது விழுக்காட்டில் உறைகிறது. நனைந்த கரி இரு நாள் பாய் மேடையில் பரத்தப்பட்டு ஈரம் போக்கப்பட்டு, பின் தரம் பிரிக்கப்படுகிறது: ஒவ்வொரு கட்டியும் கருங்கல் பாளத்தில் தட்டி ஒலியால் சோதிக்கப்படுகிறது, உலோக ஒலி தந்தது தேறும், மந்தமான தட்டொலி மறுபடி குழிக்குச் செல்லும்; தேறியவை மூன்று மூங்கில் சல்லடைகளில் இருபது-நாற்பது மில்லிமீட்டர் கட்டை, ஐந்து-இருபது நுறுக்கு, ஐந்துக்குக் கீழ் தூள் என வகைப்படுகிறது; விளைச்சல் சிரட்டை எடையில் இருபத்தெட்டு முதல் முப்பத்திரண்டு விழுக்காடு.",
        "sources": [
            "Madura District Gazetteer (Francis, 1906)",
            "Central Coir Research Institute and Coconut Development Board, Shell Charcoal and Pit Carbonization Manual",
            "Oral Testimony of Vaigai Grove Siraattai Kari Pit Burners and South Avani Moola Street Bench Smiths"
        ],
        "content": "# Dense Coconut Endocarp Pit Pyrolysis, Water Quenching & High-Calorific Charcoal Grading\n\nThe South Avani Moola Street craft begins at the **fuel pit**, not the crucible — **siraattai kari is manufactured and graded as metallurgical fuel**, never gathered as firewood.\n\n### 1. Mature Endocarp Only (*முதிர்ந்த சிரட்டை*)\n- Only the **endocarp of fully mature thenga** from the **Vaigai grove belt** — split in halves, **sun-dried under ten percent moisture**.\n- **Husk fibre and brown testa scraped off**, because any fibre carried into the pit **raises the ash**.\n\n### 2. The Downward-Starved Pit Burn (*குழிக் கரி*)\n- Stacked **shell-down in an earth pit 1.25 to 1.5 m across and 0.6 m deep**, **lit from the top** so the front travels **downward against the draught** — **starved, never fanned**.\n- The rim is **progressively sealed with wet earth and ash**; the **400 to 500 °C pyrolysis window** is read **by smoke colour alone**, waiting for **dense blue smoke to thin to a clear shimmering haze**.\n\n### 3. Water Quenching, Not Earth Smothering (*நீரில் ஆற்றுதல்*)\n- The pit is **doused with Vaigai water from leather buckets** at the moment the haze clears.\n- **Smothering leaves tar-rich soft brown ends and bakes grit in**; **quenching arrests ashing and freezes fixed carbon at 75 to 80 percent**.\n\n### 4. Ring-Testing and the Three Sieves (*ஒலிச் சோதனையும் தரமும்*)\n- Every lump is **rung by ear on a granite slab** — a **metallic ring passes**, a **dull thud returns to the next pit** as an under-burnt tar core.\n- Screened into **kattai 20–40 mm bench lumps**, **nurukku 5–20 mm crucible packing** and **thool under 5 mm** for **granulation beds and ash cupels**; yield **28 to 32 percent of shell weight**.\n"
    },
    {
        "slug": "technology-charcoal-bed-crucible-blowpipe-smelting-and-micro-granulation-soldering",
        "file": "technology-charcoal-bed-crucible-blowpipe-smelting-and-micro-granulation-soldering.md",
        "category": "technology",
        "name_en": "Siraattai Charcoal Bed Crucible Smelting, Brass Blowpipe Forging & Pure Gold Granulation",
        "name_ta": "சிரட்டைக் கரி அடுப்பு மூசை உருக்குதல், ஊதுகுழல் தட்டல் மற்றும் தூய தங்க குறுமணிக் கூட்டு நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The South Avani Moola Street bench hearth is a static bed of graded siraattai kari and a pair of human lungs, and not a bellows-blast furnace: a shallow clay-lined tray is packed with kattai lumps and nurukku chips, lit from a coal, and worked thereafter only through a tapered brass pithalai blowpipe, the smith holding air in his cheeks so that he can keep an unbroken jet going while breathing in through his nose. He works three flame zones deliberately, the ragged luminous reducing envelope, the short pale blue neutral cone whose tip runs near twelve hundred degrees Celsius, and the oxidizing outer fringe, and he seats the gold moosai in a nest of nurukku so that the charge of thirty to eighty grammes is heated mostly by radiation from the glowing bed while the cone only tips it; a float of thool charcoal powder on the melt with a pinch of venkaaram borax keeps a carbon monoxide blanket over the metal so that no cuprous oxide skin forms and the colour comes up clean. Granulation here is a charcoal-bed operation rather than a droplet cast into water: filings are laid in alternating beds of thool powder inside a closed crucible and taken just past the thousand and sixty-four degree melting point, the powder holding each droplet apart so it balls up in place by surface tension into granules of three tenths to eight tenths of a millimetre, and the whole mass is then washed out of the charcoal. Those granules are set on the sheet with a thin paste of flour and copper salt and joined by walking the neutral cone across the work, the copper reducing to metal in the monoxide atmosphere and forming a gold copper eutectic at eight hundred and eighty-nine degrees, well below the sheet, so the bond is a fusion joint with no visible solder seam; forging, raising and annealing cycles then follow on the granite pattadai anvil.",
        "summary_ta": "தென் ஆவணி மூல வீதியின் பட்டறை அடுப்பு, துருத்தி ஊதும் உலையாக அன்றி, தரம் பிரித்த சிரட்டைக் கரியின் அசையாப் படுக்கையும் மனித நுரையீரலும் ஆகவே இயங்குகிறது: களிமண் பூசிய தாழ்ந்த தட்டில் கட்டைக் கரியும் நுறுக்கும் அடுக்கப்பட்டு ஒரு தணலால் பற்றவைக்கப்படுகிறது; அதன் பின் வேலை முழுவதும் கூம்பு வடிவ பித்தளை ஊதுகுழல் வழியாகவே நடக்கிறது - கொல்லன் கன்னங்களில் காற்றைத் தேக்கி வைத்துக்கொண்டு, மூக்கால் உள்ளிழுக்கும் போதும் தடையற்ற காற்றுக் கீற்றைத் தொடர்கிறார். அவர் மூன்று சுடர் மண்டலங்களை அறிந்து பயன்படுத்துகிறார்: சிதறிய ஒளிரும் ஒடுக்கும் உறை, சுமார் ஆயிரத்திருநூறு பாகை வெப்பம் கொண்ட குறுகிய வெளிர் நீல நடுநிலைக் கூம்பு, மற்றும் வெளிப்புற ஆக்சிஜனேற்றும் விளிம்பு. தங்க மூசையை நுறுக்குக் கரிக் கூட்டில் அமர்த்துவதால், முப்பது முதல் எண்பது கிராம் சரக்கு பெரும்பாலும் ஒளிரும் படுக்கையின் கதிர்வீச்சால் சூடாகிறது, கூம்பு அதன் நுனியைத் தொடுவதே. உருகலின் மேல் மிதக்கும் தூள் கரியும் ஒரு பிடி வெண்காரமும் கார்பன் மோனாக்சைடு போர்வையைத் தக்கவைப்பதால் செம்பு ஆக்சைடுப் படலம் தோன்றாமல் நிறம் தெளிவாக எழுகிறது. இங்கு குறுமணியாக்கம் நீரில் துளி வார்ப்பதாக அன்றி கரிப் படுக்கைச் செயல்முறையாகும்: அரித்த தங்கத் துகள்கள் மூடிய மூசைக்குள் தூள் கரிப் படுக்கைகளுக்கு இடையே அடுக்கப்பட்டு, ஆயிரத்து அறுபத்து நான்கு பாகை உருகுநிலையைச் சற்றே கடக்கும்வரை சூடாக்கப்படுகிறது; கரித் தூள் ஒவ்வொரு துளியையும் தனித்து வைப்பதால் அவை அவ்விடத்திலேயே பரப்பிழுவிசையால் மூன்று பத்தில் முதல் எட்டு பத்தில் மில்லிமீட்டர் குறுமணிகளாகத் திரள்கின்றன; பின் முழுக் கலவையும் கரியிலிருந்து கழுவி எடுக்கப்படுகிறது. அக்குறுமணிகள் மாவும் செப்பு உப்பும் கலந்த மெல்லிய பசையால் தகட்டில் நிறுத்தப்பட்டு, நடுநிலைக் கூம்பை வேலையின் மேல் நடத்துவதால் இணைகின்றன: மோனாக்சைடு சூழலில் செம்பு உலோகமாகக் குறைந்து எண்ணூற்று எண்பத்தொன்பது பாகையில் தங்கம்-செம்பு ஈடுருகு கலவையாகி, தகட்டின் உருகுநிலைக்குக் கீழே இணைப்பை உருவாக்குவதால் பற்றாசுத் தையல் தெரியாத உருகு இணைப்பு கிடைக்கிறது; தொடர்ந்து கருங்கல் பட்டடையில் தட்டல், எழுப்புதல், பழுக்கக் காய்ச்சி ஆற்றுதல் சுழற்சிகள் நடக்கின்றன.",
        "sources": [
            "Madura District Gazetteer (Francis, 1906)",
            "Indian Bureau of Mines, Traditional Goldsmithing and Granulation Practices of South India",
            "Oral Testimony of South Avani Moola Street Viswakarma Thattar Blowpipe Smiths"
        ],
        "content": "# Siraattai Charcoal Bed Crucible Smelting, Brass Blowpipe Forging & Pure Gold Granulation\n\nThe bench hearth is a **static bed of graded siraattai kari plus a pair of lungs** — **no bellows, no blast, no ore**.\n\n### 1. The Bed and the Brass Pipe (*கரிப் படுக்கையும் ஊதுகுழலும்*)\n- A **shallow clay-lined tray packed with kattai lumps and nurukku chips**, lit from a coal and worked **only through a tapered brass pithalai blowpipe**.\n- The smith **holds air in his cheeks**, keeping an **unbroken jet** while **breathing in through the nose**.\n\n### 2. Three Flame Zones (*மூன்று சுடர் மண்டலம்*)\n- The **ragged luminous reducing envelope**, the **short pale blue neutral cone near 1200 °C**, and the **oxidizing outer fringe**.\n- The **gold moosai is nested in nurukku** so a **30 to 80 g charge** heats **mostly by radiation from the glowing bed**, the cone only **tipping** it.\n- A **float of thool powder plus a pinch of venkaaram borax** holds a **carbon monoxide blanket**, so **no cuprous oxide skin** forms and the **colour comes up clean**.\n\n### 3. Charcoal-Bed Granulation (*கரிப் படுக்கைக் குறுமணி*)\n- Filings are laid in **alternating beds of thool powder in a closed crucible**, taken **just past 1064 °C**.\n- The powder **holds each droplet apart** so it **balls up in place by surface tension** into **0.3 to 0.8 mm granules** — **bed-granulation, not a droplet cast into water**.\n\n### 4. Seamless Eutectic Fusion (*ஈடுருகு இணைப்பு*)\n- Granules are set with a **thin flour-and-copper-salt paste**; the **neutral cone is walked across** the work.\n- Copper **reduces to metal in the monoxide** and forms a **gold-copper eutectic at 889 °C**, below the sheet — a **fusion joint with no solder seam**, then **forging and annealing on the granite pattadai**.\n"
    },
    {
        "slug": "artifact-purified-low-ash-siraattai-charcoal-briquettes-and-refractory-clay-crucibles",
        "file": "artifact-purified-low-ash-siraattai-charcoal-briquettes-and-refractory-clay-crucibles.md",
        "category": "artifact",
        "name_en": "Hard Low-Ash Coconut Charcoal Lumps, Graphite-Lined Clay Crucibles & Cupellation Ash Beds",
        "name_ta": "கடின சாம்பல் குறைந்த சிரட்டைக் கரிக் கட்டிகள், கிராபைட் பூசிய களிமண் மூசைகள் மற்றும் சுண்ண சாம்பல் மேடைகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The consumable stock of a South Avani Moola Street bench is a graded fuel and the vessels that sit in it, and a thattar store is marked off from a founder's yard by containing no casting moulds at all. The fuel is sold in the three pit grades: kattai bench lumps of twenty to forty millimetres, nurukku crucible packing of five to twenty, and thool powder under five, all of them ring-hard with an apparent density of fifty-five to seventy hundredths of a gramme per cubic centimetre against the twenty-five to thirty-five of wood charcoal, and all of them breaking with a glossy black conchoidal fracture rather than the fibrous splintering face of a wood coal. The crucibles, moosai, are thrown from Vaigai blue clay cut about evenly with a grog of ground spent crucibles and rice husk ash, forty to a hundred and twenty millilitres in capacity with walls of eight to twelve millimetres, slow-fired, and rubbed inside with a slurry of thool charcoal and rice gruel so that a graphitic carbon film strikes on the first firing; molten gold will not wet that film, so a whole button lifts out clean and no metal is lost to the wall. Each has a loose lid with a lifting pip, and a lipped pouring moosai is kept aside for rods. Parting work is done over shallow ash beds pressed from sieved siraattai ash bound with a little clay in a wooden former, and the choice of siraattai ash over bone ash is deliberate: it is high in potash and silica, takes up the litharge of a lead parting readily, and does not drink the gold the way a soft bone cupel will. The store also holds a stone bar mould, a sweep-box for bench sweepings and a tray of spent crucibles waiting to be ground back into grog.",
        "summary_ta": "தென் ஆவணி மூல வீதிப் பட்டறையின் செலவுப் பொருட்கள் தரம் பிரித்த எரிபொருளும் அதில் அமரும் பாத்திரங்களுமே; வார்ப்பு அச்சுகள் எதுவும் இல்லாததே தட்டார் கிடங்கை வார்ப்புக் கொட்டகையிலிருந்து வேறுபடுத்துகிறது. எரிபொருள் மூன்று குழித் தரங்களில் விற்கிறது: இருபது முதல் நாற்பது மில்லிமீட்டர் கட்டை, ஐந்து முதல் இருபது நுறுக்கு, ஐந்துக்குக் கீழ் தூள். மூன்றுமே தட்டினால் ஒலிக்கும் கடினம், கன சென்டிமீட்டருக்கு ஐம்பத்தைந்து முதல் எழுபது நூறில் கிராம் தோற்ற அடர்த்தி கொண்டவை - மர விறகுக் கரியின் இருபத்தைந்து முதல் முப்பத்தைந்துக்கு எதிராக; மேலும் மரக் கரியின் நார்ச் சிதறல் முகத்துக்கு மாறாக, இவை பளபளப்பான கரிய சங்கு வடிவ உடைமுகத்துடன் உடைகின்றன. மூசைகள் வைகை நீல களிமண்ணுடன் அரைத்த பழ மூசைத் தூளும் உமி சாம்பலும் கிட்டத்தட்ட சமமாகக் கலந்து சக்கரத்தில் செய்யப்படுகின்றன - நாற்பது முதல் நூற்றிருபது மில்லிலிட்டர் கொள்ளளவு, எட்டு முதல் பன்னிரண்டு மில்லிமீட்டர் சுவர், மெல்ல சுடப்பட்டு, உள்ளே தூள் கரியும் கஞ்சியும் கலந்த கலவையால் தேய்க்கப்படுகின்றன; முதல் சுடலிலேயே கிராபைட் கார்பன் படலம் படிகிறது. உருகிய தங்கம் அப்படலத்தில் ஒட்டாததால் முழு உருண்டையும் சுத்தமாக எழும்புகிறது, சுவரில் உலோகம் வீணாவதில்லை. ஒவ்வொன்றுக்கும் தூக்கும் முடிச்சுடைய தனி மூடி உண்டு; கம்பிகளுக்காக வாய்ப் பட்டையுடைய ஊற்று மூசை தனியே வைக்கப்படுகிறது. பிரித்தெடுக்கும் வேலை, சல்லடையிட்ட சிரட்டை சாம்பலைக் கொஞ்சம் களிமண்ணுடன் பிணைத்து மரச் சட்டத்தில் அழுத்திச் செய்த தாழ்ந்த சாம்பல் மேடைகளில் நடக்கிறது; எலும்புச் சாம்பலுக்கு மாறாகச் சிரட்டை சாம்பலைத் தேர்வது வேண்டுமென்றே: அதில் சாம்பல் உப்பும் சிலிக்காவும் மிகுதி, ஈயம் பிரிக்கும் போதைய ஈய ஆக்சைடை எளிதில் உள்வாங்கும், மெத்தென்ற எலும்புக் கோப்பை போல் தங்கத்தைக் குடிக்காது. கிடங்கில் கல் கட்டி அச்சு, பட்டறைக் கூளத்துக்கான பெட்டி, மறுபடி தூளாக அரைக்கக் காத்திருக்கும் பழ மூசைத் தட்டும் உள்ளன.",
        "sources": [
            "Madura District Gazetteer (Francis, 1906)",
            "Archaeological Survey of India, Crucible and Refractory Studies from Keeladi and the Vaigai Valley",
            "Oral Testimony of Madurai Thattar Street Moosai Potters and Charcoal Godown Keepers"
        ],
        "content": "# Hard Low-Ash Coconut Charcoal Lumps, Graphite-Lined Clay Crucibles & Cupellation Ash Beds\n\nA **thattar store** is marked off from a founder's yard by holding **no casting moulds at all** — only **graded fuel** and the **vessels that sit in it**.\n\n### 1. The Three Pit Grades as Stock (*கட்டை, நுறுக்கு, தூள்*)\n- **Kattai 20–40 mm bench lumps**, **nurukku 5–20 mm crucible packing**, **thool under 5 mm**.\n- **Ring-hard** at an **apparent density of 0.55 to 0.70 g/cc** against **0.25 to 0.35 for wood charcoal**, breaking with a **glossy black conchoidal fracture**, never a **fibrous splintering face**.\n\n### 2. The Graphite-Struck Moosai (*கிராபைட் மூசை*)\n- Thrown from **Vaigai blue clay cut about evenly with grog of ground spent crucibles and rice husk ash** — **40 to 120 ml**, **walls 8 to 12 mm**, slow-fired.\n- Rubbed inside with a **slurry of thool charcoal and rice gruel** so a **graphitic carbon film strikes on the first firing**: **molten gold will not wet it**, so the **whole button lifts out clean**.\n\n### 3. Siraattai Ash Beds, Not Bone Cupels (*சிரட்டை சாம்பல் மேடை*)\n- Shallow beds **pressed from sieved siraattai ash bound with a little clay in a wooden former**.\n- Chosen over **bone ash** deliberately: **high in potash and silica**, it **takes up the litharge of a lead parting** and **does not drink the gold** as a soft bone cupel will.\n\n### 4. The Rest of the Store (*மிஞ்சிய கிடங்கு*)\n- A **lipped pouring moosai** for rods, a **stone bar mould**, a **sweep-box** for bench sweepings.\n- A tray of **spent crucibles waiting to be ground back into grog** — the refractory cycle closes on itself.\n"
    },
    {
        "slug": "artifact-tapered-brass-blowpipes-iron-tongs-and-granite-thattar-anvil-blocks",
        "file": "artifact-tapered-brass-blowpipes-iron-tongs-and-granite-thattar-anvil-blocks.md",
        "category": "artifact",
        "name_en": "Tapered Brass Goldsmith Blowpipes, Spring Tongs, Touchstones & Granite Anvil Blocks",
        "name_ta": "கூம்பு வடிவ பித்தளை ஊதுகுழல்கள், இரும்பு இடுக்குகிகள், உரைக்கற்கள் மற்றும் கருங்கல் பட்டறைப் பட்டடைகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The hard plant of a South Avani Moola Street bench is a small kit bought in from four other crafts, and its signature piece is a drawn brass blowpipe rather than the clay tube of an assayer's hearth. The pipe is four hundred and fifty to six hundred millimetres long with the bore tapering from about eight millimetres at the mouthpiece to one and two tenths to one and eight tenths at the nozzle, and the last eighty millimetres are set over at fifteen to twenty degrees so that the smith can sight along his work while blowing; brass is chosen over clay because it can be re-drawn when the orifice burns open, a dent can be worked out, and the metal carries heat away from the lip, and a second finer pipe of about one millimetre is kept for granule work alone. Spring tongs, idukki, are forged from a single rod doubled back on itself so the limbs hold themselves open, in three patterns, flat-jawed for sheet, box-jawed for wire and hollow-nosed for lifting a hot moosai. The pattadai is a block of Madurai charnockite about three hundred by two hundred and fifty by two hundred millimetres bedded down in a sand box so that it rings dead, since a ringing anvil marks and stretches thin gold sheet, and its face carries shallow dressed stakes and a lead-filled hollow for repousse. Alongside sit a velvety black basanite uraikkal with its graded needle set, a bowl of beeswax and brick-dust chasing pitch, small brass hand-scales with manjadi seed weights of about twelve hundredths of a gramme, bone and agate burnishers, hair-fine iron drawplates and bamboo-handled files; there are no coin dies, no die punches and no sledgehammers in the kit at all.",
        "summary_ta": "தென் ஆவணி மூல வீதிப் பட்டறையின் கருவிக் கூறு, வேறு நான்கு கைவினைகளிலிருந்து வாங்கப்படும் சிறிய தொகுப்பே; அதன் தனிச்சிறப்புப் பொருள், உரைப்பவரின் அடுப்பில் காணும் களிமண் குழாய் அன்றி, இழுத்த பித்தளை ஊதுகுழல். அக்குழல் நாநூற்று ஐம்பது முதல் அறுநூறு மில்லிமீட்டர் நீளம்; துளை வாய்ப்பகுதியில் சுமார் எட்டு மில்லிமீட்டரிலிருந்து நுனியில் ஒன்றேகால் முதல் ஒன்று எட்டு வரை குறுகுகிறது; இறுதி எண்பது மில்லிமீட்டர் பதினைந்து முதல் இருபது பாகை வளைக்கப்பட்டிருப்பதால் ஊதும்போதே வேலையை நோக்கிப் பார்க்க முடிகிறது. களிமண்ணுக்கு மாறாகப் பித்தளை தேர்வது ஏனெனில் துளை எரிந்து விரிந்தால் மறுபடி இழுக்கலாம், பொத்தலைத் தட்டி நீக்கலாம், மேலும் உலோகம் உதட்டிலிருந்து வெப்பத்தை எடுத்துச் செல்லும்; குறுமணி வேலைக்கே தனியாக ஒரு மில்லிமீட்டர் நுனியுடைய நுண் குழல் வைக்கப்படுகிறது. இடுக்கிகள் ஒரே கம்பியை மடக்கி வில் போல் விரிந்து நிற்கும்படி அடிக்கப்படுகின்றன - தகட்டுக்குத் தட்டை வாய், கம்பிக்குப் பெட்டி வாய், சூடான மூசையைத் தூக்கக் குழி வாய் என மூன்று வகை. பட்டடை, மதுரைக் கருங்கல்லின் சுமார் முந்நூறு - இருநூற்று ஐம்பது - இருநூறு மில்லிமீட்டர் கட்டி; அது ஒலிக்காமல் அடங்கும்படி மணல் பெட்டியில் பதிக்கப்படுகிறது, ஏனெனில் ஒலிக்கும் பட்டடை மெல்லிய தங்கத் தகட்டில் தடமிட்டு இழுத்துவிடும்; அதன் முகத்தில் தாழ்ந்த செதுக்கு வடிவங்களும் பின்னிருந்து எழுப்பும் வேலைக்கு ஈயம் நிரப்பிய குழியும் உள்ளன. அருகே மென்மையான கரு கல்லின் உரைக்கல்லும் அதன் தரப்படுத்திய ஊசித் தொகுப்பும், தேன்மெழுகும் செங்கல் தூளும் கலந்த மெட்டுதல் பசை கிண்ணமும், சுமார் பன்னிரண்டு நூறில் கிராம் மஞ்சாடி விதை எடைகளுடைய சிறு பித்தளைக் கைத்தராசும், எலும்பு மற்றும் அகேட் மெருகுக் கற்களும், மயிரிழை நுண் இரும்பு இழுப்புத் தகடுகளும், மூங்கில் பிடி அரங்களும் இடம்பெறுகின்றன; இத்தொகுப்பில் நாணய அச்சுகளோ, அச்சுக் குத்திகளோ, பெருஞ்சம்மட்டிகளோ அறவே இல்லை.",
        "sources": [
            "Madura District Gazetteer (Francis, 1906)",
            "Government Museum Chennai, Catalogue of South Indian Goldsmith and Assay Implements",
            "Oral Testimony of Madurai Thattar Sangam Bench Elders and Brass Blowpipe Drawers"
        ],
        "content": "# Tapered Brass Goldsmith Blowpipes, Spring Tongs, Touchstones & Granite Anvil Blocks\n\nA small kit **bought in from four other crafts**, whose signature piece is a **drawn brass blowpipe**, not the **clay tube of an assayer's hearth**.\n\n### 1. The Tapered Pithalai Pipe (*பித்தளை ஊதுகுழல்*)\n- **450 to 600 mm long**, the bore tapering from about **8 mm at the mouthpiece to 1.2–1.8 mm at the nozzle**.\n- The **last 80 mm set over at 15 to 20 degrees** so the smith can **sight along the work while blowing**.\n- **Brass over clay**: it can be **re-drawn when the orifice burns open**, a **dent works out**, and the metal **carries heat off the lip**; a **finer 1 mm pipe** is kept for **granule work alone**.\n\n### 2. Spring Tongs in Three Patterns (*இடுக்கி*)\n- Forged from a **single rod doubled back** so the limbs **hold themselves open**.\n- **Flat-jawed for sheet**, **box-jawed for wire**, **hollow-nosed for lifting a hot moosai**.\n\n### 3. The Dead-Rung Granite Pattadai (*கருங்கல் பட்டடை*)\n- A **Madurai charnockite block about 300 × 250 × 200 mm**, **bedded in a sand box so it rings dead** — a **ringing anvil marks and stretches thin gold sheet**.\n- Its face carries **shallow dressed stakes** and a **lead-filled hollow for repousse**.\n\n### 4. Bench Metrology and What Is Absent (*உரைக்கல்லும் தராசும்*)\n- A **velvety black basanite uraikkal** with its **graded needle set**, **beeswax-and-brick-dust chasing pitch**, **brass hand-scales with manjadi seed weights of about 0.12 g**.\n- **Bone and agate burnishers**, **hair-fine drawplates**, bamboo-handled files — and **no coin dies, no die punches, no sledgehammers**.\n"
    },
    {
        "slug": "concept-fixed-carbon-density-low-sulfur-metallurgical-combustion-and-flame-temperature",
        "file": "concept-fixed-carbon-density-low-sulfur-metallurgical-combustion-and-flame-temperature.md",
        "category": "concept",
        "name_en": "High Fixed-Carbon Lignocellulose Density, Low Sulfur Volatilization & 1200°C Neutral Micro-Flame",
        "name_ta": "உயர் நிலைக்கார்பன் லிக்னோசெல்லுலோஸ் அடர்த்தி, குறைந்த கந்தக ஆவியாதல் மற்றும் 1200°C நடுநிலைச் சுடர் வெப்பவியல்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Why a goldsmith will pay for coconut shell charcoal when firewood coal is cheaper is a question of carbon per unit of bed volume, of mineral matter and above all of sulfur, and not of heat alone. The coconut endocarp is a sclerenchymatous shell of thirty to thirty-six percent lignin against the twenty to twenty-five of timber, and it has no vessels, rays or growth rings, so the carbon skeleton that survives pyrolysis is a continuous isotropic glassy network rather than a bundle of collapsed tubes: apparent density runs fifty-five to seventy hundredths of a gramme per cubic centimetre against twenty-five to thirty-five for wood charcoal, which is near twice the carbon in the same handful of bed, and that is precisely what lets a static unblown bed hold its heat under nothing but lung pressure. Mineral matter of half to one and a half percent against three to eight for wood, with almost no silica phytoliths or calcium oxalate, means no fusible slag crust glazes over the lumps to blanket the bed and no grit beds itself into soft gold. The decisive property is sulfur under five hundredths of a percent, because at red heat sulfur attacks silver in preference to gold and leaves argentite films that grey the colour of an alloy and embrittle a fusion seam, and gold work is sold on colour. Combustion follows the Boudouard equilibrium: above about nine hundred degrees carbon dioxide and carbon give two of carbon monoxide, so a deep static bed is self-reducing and its surface flame is the fuel-rich envelope the bench wants, while the blowpipe only drives a thin jet through it to raise a short pale neutral cone near twelve hundred degrees Celsius. That is working headroom over gold at one thousand and sixty-four and silver at nine hundred and sixty-one, and deliberately far below an iron furnace, so no ore reduction and no carburization is sought or possible; calorific value runs twenty-nine to thirty-one megajoules a kilogramme and the glowing bed does most of the heating by radiation.",
        "summary_ta": "விறகுக் கரி மலிவாக இருக்கும்போதும் பொற்கொல்லன் சிரட்டைக் கரிக்கு விலை கொடுப்பது ஏன் என்பது, வெப்பம் மட்டுமல்ல - படுக்கைக் கன அளவுக்கான கார்பன், கனிமச் சத்து, எல்லாவற்றுக்கும் மேலாகக் கந்தகம் பற்றிய கேள்வி. தேங்காயின் உள்ளோடு முப்பது முதல் முப்பத்தாறு விழுக்காடு லிக்னின் கொண்ட திண்ணிய செல் ஓடு - மரத்தின் இருபது முதல் இருபத்தைந்துக்கு எதிராக; அதில் குழல்களோ, கதிர்களோ, வளர் வட்டங்களோ இல்லை. எனவே எரிசிதைவுக்குப் பின் எஞ்சும் கார்பன் சட்டகம், நசுங்கிய குழல்களின் கட்டாக அன்றி, தொடர்ச்சியான சமச்சீர் கண்ணாடி போன்ற வலையமாகவே நிற்கிறது: தோற்ற அடர்த்தி கன சென்டிமீட்டருக்கு ஐம்பத்தைந்து முதல் எழுபது நூறில் கிராம், மரக் கரியின் இருபத்தைந்து முதல் முப்பத்தைந்துக்கு எதிராக - அதே ஒரு கைப்பிடி படுக்கையில் கிட்டத்தட்ட இரு மடங்கு கார்பன்; நுரையீரல் அழுத்தத்தைத் தவிர வேறெதுவும் இல்லாத அசையாப் படுக்கை தன் வெப்பத்தைத் தக்கவைப்பது இதனால்தான். கனிமச் சத்து அரை முதல் ஒன்றரை விழுக்காடு மட்டுமே - மரத்தின் மூன்று முதல் எட்டுக்கு எதிராக - அதிலும் சிலிக்கா படிகங்களும் கால்சியம் ஆக்சலேட்டும் கிட்டத்தட்ட இல்லை; எனவே கட்டிகளின் மேல் உருகும் கசடுப் படலம் படிந்து படுக்கையை மூடுவதில்லை, மெத்தென்ற தங்கத்தில் மணல் பதிவதில்லை. தீர்மானிக்கும் பண்பு ஐந்து நூறில் விழுக்காட்டுக்குக் கீழான கந்தகம்: செம்மை வெப்பத்தில் கந்தகம் தங்கத்தைவிடச் சாந்தியை விரும்பித் தாக்கி, கலவையின் நிறத்தைச் சாம்பலாக்கும் வெள்ளிச் சல்பைடுப் படலங்களை விட்டுச் செல்லும், உருகு இணைப்பை நொறுங்கச் செய்யும்; தங்க வேலை நிறத்தால்தான் விற்கிறது. எரிதல் பூதூவார் சமநிலையைப் பின்தொடர்கிறது: சுமார் ஒன்பதுநூறு பாகைக்கு மேல் கார்பன் டை ஆக்சைடும் கார்பனும் இரு கார்பன் மோனாக்சைடைத் தருவதால், ஆழமான அசையாப் படுக்கை தானே ஒடுக்கும் தன்மை பெறுகிறது; அதன் மேற்பரப்புச் சுடரே பட்டறை விரும்பும் எரிபொருள் மிகுந்த உறை. ஊதுகுழல் அதன் வழியே ஒரு மெல்லிய கீற்றை மட்டுமே செலுத்தி, சுமார் ஆயிரத்திருநூறு பாகையில் குறுகிய வெளிர் நடுநிலைக் கூம்பை எழுப்புகிறது: ஆயிரத்து அறுபத்து நான்கில் உருகும் தங்கத்துக்கும் தொள்ளாயிரத்து அறுபத்தொன்றில் உருகும் வெள்ளிக்கும் போதிய இடைவெளி, ஆனால் இரும்பு உலையின் வெப்பத்துக்கு வேண்டுமென்றே மிகக் கீழ் - எனவே தாது ஒடுக்கமும் கார்பன் ஏற்றமும் இங்கு தேவையுமில்லை, இயலவும் இல்லை; வெப்ப மதிப்பு கிலோவுக்கு இருபத்தொன்பது முதல் முப்பத்தொன்று மெகா ஜூல், ஒளிரும் படுக்கையே கதிர்வீச்சால் பெரும்பாலான சூட்டைத் தருகிறது.",
        "sources": [
            "Indian Institute of Science Bangalore, Proximate Analysis of Coconut Shell Charcoal and Biomass Fuels",
            "Journal of Archaeological Science, Fuel Selection and Flame Chemistry in Precious Metal Workshops",
            "Oral Testimony of Madurai Viswakarma Thattar Smiths on Flame Colour and Metal Staining"
        ],
        "content": "# High Fixed-Carbon Lignocellulose Density, Low Sulfur Volatilization & 1200°C Neutral Micro-Flame\n\nWhy a goldsmith **pays for shell charcoal when firewood coal is cheaper** is a question of **carbon per unit of bed volume, mineral matter and above all sulfur** — not of heat.\n\n### 1. A Glassy Isotropic Carbon Skeleton (*அடர்த்தியே காரணம்*)\n- The endocarp is **sclerenchyma at 30 to 36 percent lignin** against **20 to 25 for timber**, with **no vessels, rays or growth rings**.\n- What survives pyrolysis is a **continuous isotropic glassy network**, not a **bundle of collapsed tubes**: **0.55–0.70 g/cc** against **0.25–0.35** — **near twice the carbon in the same handful of bed**, which is what lets a **static unblown bed hold heat under lung pressure alone**.\n\n### 2. Low Ash, No Slag Glaze (*சாம்பலின்மை*)\n- **0.5 to 1.5 percent mineral matter** against **3 to 8 for wood**, with **almost no silica phytoliths or calcium oxalate**.\n- So **no fusible slag crust blankets the bed** and **no grit beds into soft gold**.\n\n### 3. Sulfur Under 0.05 Percent Is Decisive (*கந்தகமின்மை*)\n- At red heat **sulfur attacks silver in preference to gold**, leaving **argentite films that grey an alloy's colour and embrittle a fusion seam**.\n- **Gold work is sold on colour**, so this, not calorific value, settles the fuel.\n\n### 4. Boudouard Self-Reduction and the Neutral Cone (*நடுநிலைக் கூம்பு*)\n- Above about **900 °C, CO2 plus C gives 2 CO**: a **deep static bed is self-reducing** and its **surface flame is the fuel-rich envelope** the bench wants.\n- The blowpipe drives **only a thin jet** through it for a **short pale neutral cone near 1200 °C** — headroom over **gold at 1064** and **silver at 961**, deliberately **far below an iron furnace**, so **no ore reduction and no carburization** is sought or possible; **29 to 31 MJ/kg**, heating mostly **by radiation**.\n"
    },
    {
        "slug": "concept-madurai-vaigai-riverine-coconut-groves-and-temple-metropolitan-goldsmithing-terroir",
        "file": "concept-madurai-vaigai-riverine-coconut-groves-and-temple-metropolitan-goldsmithing-terroir.md",
        "category": "concept",
        "name_en": "Madurai Vaigai Riverine Coconut Belts, Temple Regalia Patronage & Urban Thattar Street Ecology",
        "name_ta": "மதுரை வைகை கரையோரத் தென்னந்தோப்புகள், கோவில் திருவாபரண ஆதரவு மற்றும் தட்டார் தெரு நகர்ப்புறச் சூழலியல்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "A charcoal-fuelled fine gold trade can only settle where three things fall inside one cart day of each other, and at latitude 9.9200 north and longitude 78.1200 east they do: a steady surplus of thick-shelled mature coconut, a metropolitan appetite for fine work rather than bulk metal, and a street dense enough for the two to meet. The Vaigai lays sandy loam terraces through Othakadai, Sholavandan, Vadipatti, Thiruvedagam and Melur, and the thenga grown on them is left to full maturity for copra rather than cut tender for drinking water, which matters because only a fully mature nut carries the three to five millimetre completely lignified endocarp worth carbonizing, a tender shell being thin and burning to friable kari. The decisive economics is that the shell arrives as a by-product and not as a crop: the copra yards and oil mills crack and discard it, so the fuel costs only carting and pit labour, a structure no inland hardwood-charcoal hearth could ever match, and it is why a fuel-hungry craft is affordable in a city with no forest and no ore. Demand is equally particular, being temple and household rather than royal bullion: the thiruvabharanam of the Meenakshi Sundareswarar and Koodal Azhagar temples, the ornament commissions of the Chithirai Thiruvizha, and the everyday gold of a market city, all of which are judged on colour and fineness of work. The ecology that binds them is the Veli street grid of the old city, with the thattar bench cottages concentrated along South Avani Moola street where charcoal godowns, assay mandis, oil mills and bench workshops stand within a few hundred metres of one another in a marutham urban landscape, a quarter organised around fuel and flame rather than around a mint.",
        "summary_ta": "கரியால் இயங்கும் நுண் தங்கத் தொழில், மூன்று விஷயங்கள் ஒரே வண்டிப் பயண தூரத்துக்குள் அமைந்த இடத்தில்தான் நிலைக்கும்; அட்ச ரேகை 9.9200 வடக்கிலும் தீர்க்க ரேகை 78.1200 கிழக்கிலும் அவை அமைகின்றன: தடித்த ஓடுடைய முதிர்ந்த தேங்காயின் நிலையான உபரி, பருமனான உலோகத்துக்கு அன்றி நுட்பமான வேலைக்கான நகர்ப்புற விருப்பம், அவ்விரண்டும் சந்திக்கும் அளவு நெருக்கமான தெரு. வைகை ஒத்தக்கடை, சோழவந்தான், வாடிப்பட்டி, திருவேடகம், மேலூர் வழியே மணல் கலந்த வண்டல் படுகைகளை அமைக்கிறது; அவற்றில் வளரும் தென்னை, இளநீருக்காக இளமையில் வெட்டப்படாமல் கொப்பரைக்காக முழுமுதிர்வு வரை விடப்படுகிறது. இது முக்கியம், ஏனெனில் முற்றிலும் முதிர்ந்த காயே கரியாக்கத் தகுந்த மூன்று முதல் ஐந்து மில்லிமீட்டர் முழுமையாகக் கட்டிப்பட்ட உள்ளோட்டைத் தருகிறது; இளங்காயின் ஓடு மெல்லியது, நொறுங்கும் கரியாகவே எரியும். தீர்மானிக்கும் பொருளாதாரம் இதுவே: சிரட்டை ஒரு பயிராக அன்றி ஒரு துணை விளைவாகவே வருகிறது - கொப்பரைக் களங்களும் எண்ணெய் ஆலைகளும் அதை உடைத்துத் தூக்கி எறிவதால், எரிபொருளுக்கு வண்டிக் கூலியும் குழித் தொழிலாளர் கூலியும் மட்டுமே செலவு; உள்நாட்டு மரக் கரி அடுப்பு எட்டவே முடியாத அமைப்பு இது, காடும் தாதும் இல்லாத ஒரு நகரில் எரிபொருள் விழுங்கும் கைவினை மலிவாக இருப்பதன் காரணமும் இதுவே. தேவையும் அதேபோல் தனித்தன்மையானது - அரச பொன் கட்டிகளுக்கு அன்றி கோவிலுக்கும் இல்லத்துக்கும்: மீனாட்சி சுந்தரேசுவரர் மற்றும் கூடல் அழகர் கோவில்களின் திருவாபரணம், சித்திரைத் திருவிழாவின் நகைப் பணிகள், சந்தை நகரத்தின் அன்றாட நகை - இவை யாவும் நிறத்தாலும் வேலையின் நுட்பத்தாலும் மதிப்பிடப்படுகின்றன. இவற்றைப் பிணைக்கும் சூழலியல் பழைய நகரின் வேலி வீதி வடிவமைப்பு: தட்டார் பட்டறைக் குடில்கள் தென் ஆவணி மூல வீதியில் குவிந்திருக்கின்றன, அங்கே கரிக் கிடங்குகளும், மாற்று உரைப்பகங்களும், எண்ணெய் ஆலைகளும், பட்டறைகளும் சில நூறு மீட்டருக்குள் நிற்கின்றன - நாணயச் சாலையை அன்றி எரிபொருளையும் சுடரையும் மையமாகக் கொண்டு அமைந்த மருதநில நகர்ப்புறப் பகுதி.",
        "sources": [
            "Madura District Gazetteer (Francis, 1906)",
            "Coconut Development Board, Vaigai Basin Coconut Cultivation and Copra Processing Statistics",
            "Madurai Meenakshi Sundareswarar Temple Devasthanam Thiruvabharanam Records"
        ],
        "content": "# Madurai Vaigai Riverine Coconut Belts, Temple Regalia Patronage & Urban Thattar Street Ecology\n\nAt **lat 9.9200 N, lng 78.1200 E** three things fall inside **one cart day** of each other — **thick-shelled mature coconut**, a **metropolitan appetite for fine work**, and a **street dense enough for the two to meet**.\n\n### 1. Mature Nuts, Not Tender Ones (*முதிர்ந்த காய்*)\n- The **Vaigai sandy loam terraces** through **Othakadai, Sholavandan, Vadipatti, Thiruvedagam and Melur** carry thenga **left to full maturity for copra**, not **cut tender for drinking water**.\n- Only a mature nut carries the **3 to 5 mm fully lignified endocarp** worth carbonizing; a **tender shell is thin and burns to friable kari**.\n\n### 2. Fuel as a By-Product (*துணை விளைவே எரிபொருள்*)\n- The **copra yards and oil mills crack and discard the shell**, so the fuel costs **only carting and pit labour**.\n- No **inland hardwood-charcoal hearth** could match that structure — it is why a **fuel-hungry craft is affordable in a city with no forest and no ore**.\n\n### 3. Temple and Household Demand (*திருவாபரணமும் இல்ல நகையும்*)\n- The **thiruvabharanam of Meenakshi Sundareswarar and Koodal Azhagar**, the **Chithirai Thiruvizha commissions**, and the **everyday gold of a market city**.\n- All of it judged on **colour and fineness of work**, never on **bullion weight**.\n\n### 4. The Veli Street Ecology (*ஆவணி மூல வீதி*)\n- Thattar bench cottages concentrate on **South Avani Moola street**, with **charcoal godowns, assay mandis, oil mills and bench workshops within a few hundred metres**.\n- A **marutham urban quarter organised around fuel and flame**, not around a **mint**.\n"
    },
    {
        "slug": "concept-sangam-maduraikkanji-night-bazaars-and-silappadikaram-goldsmith-quarter-lore",
        "file": "concept-sangam-maduraikkanji-night-bazaars-and-silappadikaram-goldsmith-quarter-lore.md",
        "category": "concept",
        "name_en": "Sangam Maduraikkanji Night Metallurgy Bazaars, Silappadikaram Thattar Quarters & Royal Assay Lore",
        "name_ta": "சங்ககால மதுரைக் காஞ்சி இரவுப் பொற்கொல்லர் சந்தைகள், சிலப்பதிகார தட்டார் வீதி மற்றும் அரச உரைகல் நெறிமுறை",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The custom that tells a South Avani Moola street smith what may be done and when turns on a plain physical fact, that a charcoal bench is a night craft. Maduraikkanji sets out the two markets of the Pandya capital, the nalangadi that trades by day and the allangadi that opens at dusk, and the thattar benches belong to the second, because a smith reads his neutral cone, the first dull red of an annealing, and the colour coming up on a melt entirely by eye, and none of those can be judged against daylight; so the lamps and the charcoal glow of the goldsmiths quarter are lit when the allangadi lights up. Shed custom follows the fire and the metal: the bed is laid and lit before the day's gold is weighed out, the first lump of a new pit's kari is set on the hearth edge for Viswakarma, and the bench is never swept into the street but into a sweep-box, since the sweepings carry gold dust and the year's accumulation of thattan thool is burnt and panned as the apprentice's portion. A man does not blow into the flame straight after eating or with a stained lip, and lead, tin and iron filings are barred from the bench entirely because a trace of any of them will make gold short and crumbling under the hammer. The assay lore is stricter still: a customer's metal is weighed in before the smith's hand touches it and weighed out against an agreed sethaaram wastage allowance, and a dispute over maattu fineness goes to the guild panchayat with a touchstone streak witnessed by three elders. Behind all of it stands the quarter's own cautionary charter, the Silappadikaram goldsmith who in the Kolaikkalan Kaathai lies to the Pandya king about the queen's anklet and has Kovalan killed, an episode the benches read not as tragedy but as the reason their assay discipline is public.",
        "summary_ta": "தென் ஆவணி மூல வீதிக் கொல்லனுக்கு எதை எப்போது செய்யலாம் என்று சொல்லும் வழக்கம், ஒரு தெளிவான இயற்பியல் உண்மையில் நிற்கிறது: கரிப் பட்டறை ஒரு இரவுக் கைவினை. மதுரைக் காஞ்சி பாண்டிய தலைநகரின் இரு சந்தைகளை வகுத்துக் காட்டுகிறது - பகலில் வணிகம் நடக்கும் நாளங்காடி, அந்திச் சாய்வில் திறக்கும் அல்லங்காடி; தட்டார் பட்டறைகள் இரண்டாவதற்கே சொந்தம். ஏனெனில் கொல்லன் தன் நடுநிலைக் கூம்பையும், பழுக்கக் காய்ச்சலின் முதல் மந்தச் செம்மையையும், உருகலில் எழும் நிறத்தையும் முழுக்கக் கண்ணால்தான் படிக்கிறார்; பகல் வெளிச்சத்தில் அவை எதையும் நிர்ணயிக்க முடியாது. எனவே அல்லங்காடி விளக்கேற்றும் வேளையிலேயே பொற்கொல்லர் வீதியின் விளக்குகளும் கரிச் சுடரும் ஏற்றப்படுகின்றன. கொட்டகை வழக்கம் நெருப்பையும் உலோகத்தையும் பின்தொடர்கிறது: அன்றைய தங்கம் எடை போடப்படுவதற்கு முன்பே படுக்கை அமைத்துப் பற்றவைக்கப்படுகிறது; புதிய குழியின் முதல் கரிக் கட்டி விஸ்வகர்மாவுக்காக அடுப்பு விளிம்பில் வைக்கப்படுகிறது; பட்டறை ஒருபோதும் தெருவுக்குப் பெருக்கப்படுவதில்லை, கூளப் பெட்டிக்கே - ஏனெனில் கூளத்தில் தங்கத் தூள் கலந்திருக்கும், ஆண்டுக்கணக்கில் சேர்ந்த தட்டான் தூள் எரித்துக் கழுவப்பட்டு பணியாளரின் பங்காகிறது. சாப்பிட்ட உடனேயோ, கறைபட்ட உதட்டுடனோ ஒருவர் சுடரில் ஊதுவதில்லை; ஈயம், தகரம், இரும்புத் தூள் ஆகியவை பட்டறையில் அறவே தடை - ஏனெனில் அவற்றின் சிறு தடயமும் தங்கத்தைச் சம்மட்டியின் கீழ் நொறுங்கும் குறையுடையதாக்கும். மாற்று உரை நெறி இன்னும் கறாரானது: கொல்லனின் கை தொடுவதற்கு முன்பே வாடிக்கையாளரின் உலோகம் எடை போடப்படுகிறது, ஒப்புக்கொண்ட சேதாரக் கழிவுத் தொகையை வைத்தே திரும்பக் கொடுக்கப்படுகிறது; மாற்றுத் தகராறு, மூன்று பெரியோர் முன்னிலையில் உரைக்கல் கோடுடன் சங்கப் பஞ்சாயத்துக்குச் செல்கிறது. இவை அனைத்தின் பின்னணியில் வீதியின் சொந்த எச்சரிக்கைச் சாசனம் நிற்கிறது: கொலைக்களக் காதையில் பாண்டிய மன்னனிடம் அரசியின் சிலம்பு குறித்துப் பொய் சொல்லிக் கோவலனைக் கொல்லச் செய்த சிலப்பதிகாரப் பொற்கொல்லன் - அந்த நிகழ்வைப் பட்டறைகள் சோகமாக அன்றி, தங்கள் உரை நெறி பொதுவில் நிற்பதற்கான காரணமாகவே வாசிக்கின்றன.",
        "sources": [
            "Maduraikkanji (Pattuppattu Anthology)",
            "Silappadikaram Kolaikkalan Kaathai (Ilango Adigal)",
            "Oral Testimony of Madurai Thattar Sangam Elders on Bench Custom and Sethaaram Arbitration"
        ],
        "content": "# Sangam Maduraikkanji Night Metallurgy Bazaars, Silappadikaram Thattar Quarters & Royal Assay Lore\n\nThe custom of the quarter turns on a plain physical fact: **a charcoal bench is a night craft**.\n\n### 1. Nalangadi by Day, Allangadi by Night (*நாளங்காடியும் அல்லங்காடியும்*)\n- Maduraikkanji sets out the capital's **two markets**; the **thattar benches belong to the second**.\n- A smith reads his **neutral cone**, the **first dull red of an annealing** and the **colour coming up on a melt entirely by eye** — **none of it judgeable against daylight**, so the quarter lights up **when the allangadi does**.\n\n### 2. Shed Custom Follows Fire and Metal (*கொட்டகை நெறி*)\n- The **bed is laid and lit before the day's gold is weighed out**; the **first lump of a new pit's kari goes on the hearth edge for Viswakarma**.\n- The bench is **never swept into the street but into a sweep-box** — the sweepings carry **gold dust**, and the year's **thattan thool is burnt and panned as the apprentice's portion**.\n- **No blowing after eating or with a stained lip**; **lead, tin and iron filings barred outright**, since a trace makes gold **short and crumbling under the hammer**.\n\n### 3. Assay Lore (*மாற்றும் சேதாரமும்*)\n- Customer metal is **weighed in before the smith's hand touches it** and **weighed out against an agreed sethaaram wastage allowance**.\n- A **maattu dispute** goes to the **guild panchayat with a touchstone streak witnessed by three elders**.\n\n### 4. The Quarter's Cautionary Charter (*கொலைக்களக் காதை*)\n- The **Silappadikaram goldsmith** who **lies to the Pandya king about the queen's anklet and has Kovalan killed**.\n- The benches read it **not as tragedy but as the reason their assay discipline is public**.\n"
    },
    {
        "slug": "institution-madurai-traditional-viswakarma-thattar-goldsmiths-guilds-and-assay-mandis",
        "file": "institution-madurai-traditional-viswakarma-thattar-goldsmiths-guilds-and-assay-mandis.md",
        "category": "institution",
        "name_en": "Madurai Traditional Viswakarma Goldsmith Guilds, Gold Assay Mandis & Temple Jeweller Cottages",
        "name_ta": "மதுரை பாரம்பரிய விஸ்வகர்மா தட்டார் பொற்கொல்லர் சங்கங்கள், தங்க மாற்று உரைப்பகங்கள் மற்றும் பட்டறைகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The Thattar Sangam of South Avani Moola street is a street-level body of Viswakarma goldsmith households and not a crown corporation, holding no mint, no coin dies and no hallmarking authority: each member is a one or two bench cottage with the bench on the street side and the pit-charcoal store at the back, and membership runs by hereditary bench and by a seven to nine year apprenticeship that climbs from fire-tending, which means laying and ring-testing the kari, through filing and annealing, and only then to the blowpipe. Four functions make the body real. The first is the assay mandi, a shared room holding a common touchstone set, needle standards and a sealed brass scale, where both incoming customer metal and finished work are weighed and streaked before witnesses. The second is the sethaaram schedule, a published wastage allowance per class of work, sheet, wire, granulation and repair, which is by far the commonest source of dispute and is arbitrated by a panchayat of three elders on the mandi bench rather than by any royal officer. The third is collective fuel purchase, the guild contracting whole pit-burns from the Vaigai grove burners at Othakadai and Sholavandan and splitting the graded kattai, nurukku and thool by bench share, which is the only way a single-bench cottage obtains metallurgical-grade charcoal at all. The fourth is commissions, the thiruvabharanam repairs of the Meenakshi Sundareswarar and Koodal Azhagar temples and the Chithirai Thiruvizha ornament work, taken as a street contract and sub-divided across benches. Viswakarma Jayanti and Ayudha Puja close every bench in the quarter; the modern successors are registered cooperative societies, bureau hallmarking centres, and the liquefied gas and electric melting units whose arrival has broken the pit-charcoal chain outright.",
        "summary_ta": "தென் ஆவணி மூல வீதியின் தட்டார் சங்கம், அரச நிறுவனமாக அன்றி விஸ்வகர்மா பொற்கொல்லர் குடும்பங்களின் தெரு மட்ட அமைப்பே; அதற்கு நாணயச் சாலையும் இல்லை, நாணய அச்சும் இல்லை, தரமுத்திரை அதிகாரமும் இல்லை. ஒவ்வொரு உறுப்பினரும் ஒன்று அல்லது இரண்டு பட்டறை கொண்ட குடில் - பட்டறை தெரு ஓரத்தில், குழிக் கரிக் கிடங்கு பின்புறத்தில். உறுப்புரிமை பரம்பரைப் பட்டறையாலும், ஏழு முதல் ஒன்பது ஆண்டு பணிப் பயிற்சியாலும் அமைகிறது; அப்பயிற்சி நெருப்புக் காவலில் - அதாவது கரியை அடுக்கி ஒலியால் சோதிப்பதில் - தொடங்கி, அரம் வைத்தல் மற்றும் பழுக்கக் காய்ச்சி ஆற்றுதல் வழியே ஏறி, அதன் பின்னரே ஊதுகுழலுக்கு வருகிறது. நான்கு பணிகள் இந்த அமைப்பை உண்மையானதாக்குகின்றன. முதலாவது மாற்று உரைப்பகம்: பொதுவான உரைக்கல் தொகுப்பு, ஊசித் தரநிலைகள், முத்திரையிட்ட பித்தளைத் தராசு கொண்ட பொது அறை; வரும் வாடிக்கையாளர் உலோகமும் முடிந்த வேலையும் சாட்சிகள் முன் எடை போடப்பட்டு உரைக்கல்லில் கோடிடப்படுகின்றன. இரண்டாவது சேதாரப் பட்டியல்: தகடு, கம்பி, குறுமணி, திருத்தம் என ஒவ்வொரு வேலை வகைக்கும் வெளியிடப்பட்ட கழிவு அனுமதி; இதுவே மிகப் பெரும்பாலான தகராறுகளின் மூலம், இது எந்த அரச அதிகாரியாலும் அன்றி உரைப்பக இருக்கையில் மூன்று பெரியோர் பஞ்சாயத்தாலேயே தீர்க்கப்படுகிறது. மூன்றாவது கூட்டு எரிபொருள் கொள்முதல்: ஒத்தக்கடை, சோழவந்தான் வைகைத் தோப்புக் கரி எரிப்பாளர்களிடம் சங்கம் முழுக் குழி எரிப்புகளை ஒப்பந்தம் செய்து, தரம் பிரித்த கட்டை, நுறுக்கு, தூள் ஆகியவற்றைப் பட்டறைப் பங்குப்படி பிரிக்கிறது; ஒற்றைப் பட்டறைக் குடில் உலோகவியல் தரக் கரியைப் பெறுவதற்கான ஒரே வழி இதுவே. நான்காவது பணி ஒப்பந்தங்கள்: மீனாட்சி சுந்தரேசுவரர் மற்றும் கூடல் அழகர் கோவில்களின் திருவாபரணத் திருத்தங்கள், சித்திரைத் திருவிழா நகைப் பணிகள் - தெரு ஒப்பந்தமாக ஏற்கப்பட்டு பட்டறைகளுக்குப் பிரித்துத் தரப்படுகின்றன. விஸ்வகர்மா ஜயந்தியும் ஆயுத பூஜையும் வீதியின் எல்லாப் பட்டறைகளையும் மூடுகின்றன; நவீன வாரிசுகள் பதிவுசெய்த கூட்டுறவுச் சங்கங்கள், தரமுத்திரை மையங்கள், மற்றும் குழிக் கரிச் சங்கிலியை முற்றிலும் அறுத்த திரவ எரிவாயு மற்றும் மின் உருக்கு அலகுகள்.",
        "sources": [
            "Madura District Gazetteer (Francis, 1906)",
            "Census of India Report on Castes and Tribes of South India, Thattar and Kammalar Monographs",
            "Oral Testimony of South Avani Moola Street Thattar Sangam Office Bearers"
        ],
        "content": "# Madurai Traditional Viswakarma Goldsmith Guilds, Gold Assay Mandis & Temple Jeweller Cottages\n\nThe **Thattar Sangam of South Avani Moola street** is a **street-level body of Viswakarma goldsmith households**, not a crown corporation — **no mint, no coin dies, no hallmarking authority**.\n\n### 1. The Bench Cottage and the Ladder (*பட்டறைக் குடிலும் பயிற்சியும்*)\n- Each member is a **one or two bench cottage**, bench on the **street side**, **pit-charcoal store at the back**.\n- Membership by **hereditary bench** and a **seven to nine year apprenticeship**: from **fire-tending — laying and ring-testing the kari —** through **filing and annealing**, and **only then the blowpipe**.\n\n### 2. The Assay Mandi (*மாற்று உரைப்பகம்*)\n- A shared room with a **common touchstone set, needle standards and a sealed brass scale**.\n- **Incoming customer metal and finished work both weighed and streaked before witnesses**.\n\n### 3. The Sethaaram Schedule (*சேதாரப் பட்டியல்*)\n- A **published wastage allowance per class of work** — **sheet, wire, granulation, repair**.\n- By far the **commonest dispute**, arbitrated by a **panchayat of three elders on the mandi bench**, never by a royal officer.\n\n### 4. Collective Fuel and Temple Commissions (*கூட்டுக் கரியும் ஒப்பந்தமும்*)\n- The guild **contracts whole pit-burns from the Vaigai grove burners at Othakadai and Sholavandan** and **splits graded kattai, nurukku and thool by bench share** — the only way a single-bench cottage gets **metallurgical-grade charcoal** at all.\n- **Thiruvabharanam repairs for Meenakshi Sundareswarar and Koodal Azhagar** and **Chithirai Thiruvizha** work, taken as a **street contract and sub-divided**; **Viswakarma Jayanti and Ayudha Puja** close every bench.\n"
    },
    {
        "slug": "place-madurai-ancient-pandya-thattar-goldsmith-haven",
        "file": "place-madurai-ancient-pandya-thattar-goldsmith-haven.md",
        "category": "place",
        "name_en": "Madurai: Ancient Pandya Metropolitan Goldsmithing, Siraattai Charcoal & Fine Zari Metallurgy Haven",
        "name_ta": "மதுரை - பண்டைய பாண்டிய தலைநகர பொற்கொல்லுக் கலை, சிரட்டைக் கரி மற்றும் தங்க நகை உலோகவியல் தளம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Madurai as a fuel town: a marutham metropolitan settlement at latitude 9.9200 north and longitude 78.1200 east on the Vaigai, the Pandya capital, taken in this dossier not as a mint quarter and not as the pon-sei-seri of royal bullion but as the hereditary seat of a bench craft whose defining input is siraattai kari, the graded charcoal burnt from mature coconut endocarp. Its working ground is South Avani Moola street inside the Veli grid around the Meenakshi Sundareswarar temple, where one and two bench thattar cottages, charcoal godowns, oil mills and the guild assay mandi stand within a few hundred metres of each other, and where the quarter lights its lamps at dusk with the allangadi because every judgement in the craft, the neutral cone, the first dull red, the colour rising on a melt, is made by eye in the dark. Its one defining installation is not a furnace at all but the shallow clay-lined charcoal bed worked by a tapered brass blowpipe and human lungs, with no bellows, no blast and no ore anywhere in the quarter. Its raw material is gold brought in by customer and temple rather than mined, and its fuel is a by-product carted in from the copra yards of Othakadai, Sholavandan, Vadipatti and Melur and burnt in Vaigai bank pits at twenty-eight to thirty-two percent yield; its crucibles come from street potters, its blowpipes from brass drawers, its tongs from blacksmiths and its granite pattadai from stone dressers. Its market is temple thiruvabharanam, Chithirai Thiruvizha commissions, household ornament and fine gold wire for zari, and the town's later history is the story of that pit-charcoal chain being cut by liquefied gas and electric melting while the benches themselves survive.",
        "summary_ta": "மதுரை ஒரு எரிபொருள் நகரமாக: வைகைக் கரையில் அட்ச ரேகை 9.9200 வடக்கிலும் தீர்க்க ரேகை 78.1200 கிழக்கிலும் அமைந்த மருதநில நகர்ப்புற ஊர், பாண்டியர் தலைநகர்; இந்த ஆவணம் இதை நாணயச் சாலைப் பகுதியாகவோ, அரச பொன் கட்டிகளின் பொன்செய்சேரியாகவோ அன்றி, முதிர்ந்த தேங்காய் உள்ளோட்டிலிருந்து எரிக்கப்பட்ட தரம் பிரித்த சிரட்டைக் கரியையே தன் தீர்மானிக்கும் உள்ளீடாகக் கொண்ட பட்டறைக் கைவினையின் பாரம்பரியத் தலமாகவே கொள்கிறது. இதன் தொழில் தளம், மீனாட்சி சுந்தரேசுவரர் கோவிலைச் சுற்றிய வேலி வீதி வடிவத்துக்குள் அமைந்த தென் ஆவணி மூல வீதி: அங்கே ஒன்று, இரண்டு பட்டறைக் கொண்ட தட்டார் குடில்களும், கரிக் கிடங்குகளும், எண்ணெய் ஆலைகளும், சங்க மாற்று உரைப்பகமும் சில நூறு மீட்டருக்குள் நிற்கின்றன; அல்லங்காடியுடன் அந்தியில் வீதி விளக்கேற்றுகிறது, ஏனெனில் இக்கைவினையின் ஒவ்வொரு தீர்ப்பும் - நடுநிலைக் கூம்பு, முதல் மந்தச் செம்மை, உருகலில் எழும் நிறம் - இருட்டில் கண்ணால்தான் செய்யப்படுகிறது. இதன் தனித்த நிறுவல் ஒரு உலையே அல்ல: களிமண் பூசிய தாழ்ந்த கரிப் படுக்கை, கூம்பு வடிவ பித்தளை ஊதுகுழல், மனித நுரையீரல் - வீதியில் எங்கும் துருத்தியும் இல்லை, வீச்சுக் காற்றும் இல்லை, தாதும் இல்லை. இதன் மூலப்பொருள் சுரங்கத்தில் எடுத்ததன்று, வாடிக்கையாளரும் கோவிலும் கொண்டுவரும் தங்கம்; எரிபொருள் ஒத்தக்கடை, சோழவந்தான், வாடிப்பட்டி, மேலூர் கொப்பரைக் களங்களிலிருந்து வண்டியில் வரும் துணை விளைவு, வைகைக் கரைக் குழிகளில் இருபத்தெட்டு முதல் முப்பத்திரண்டு விழுக்காடு விளைச்சலில் எரிக்கப்படுகிறது; மூசைகள் தெருக் குயவரிடமிருந்து, ஊதுகுழல்கள் பித்தளை இழுப்பாளரிடமிருந்து, இடுக்கிகள் கொல்லரிடமிருந்து, கருங்கல் பட்டடை கல் தச்சரிடமிருந்து வருகின்றன. இதன் சந்தை கோவில் திருவாபரணம், சித்திரைத் திருவிழா ஒப்பந்தங்கள், இல்ல நகை, மற்றும் ஜரிகைக்கான நுண் தங்கக் கம்பி; ஊரின் பின்னைய வரலாறு, பட்டறைகள் தாக்குப்பிடித்தும் அந்தக் குழிக் கரிச் சங்கிலி திரவ எரிவாயுவாலும் மின் உருக்காலும் அறுபட்ட கதையே.",
        "sources": [
            "Madura District Gazetteer (Francis, 1906)",
            "Maduraikkanji (Pattuppattu Anthology)",
            "Oral Testimony of South Avani Moola Street Thattar Bench Households and Vaigai Pit Burners"
        ],
        "content": "# Madurai: Ancient Pandya Metropolitan Goldsmithing, Siraattai Charcoal & Fine Zari Metallurgy Haven\n\nA **marutham metropolitan settlement at lat 9.9200 N, lng 78.1200 E** on the **Vaigai** — taken here **not as a mint quarter** and **not as the pon-sei-seri of royal bullion**, but as the seat of a **bench craft defined by its fuel, siraattai kari**.\n\n### 1. South Avani Moola Street as Workshop (*தென் ஆவணி மூல வீதி*)\n- **One and two bench thattar cottages, charcoal godowns, oil mills and the guild assay mandi** within a **few hundred metres**, inside the **Veli grid around Meenakshi Sundareswarar**.\n- The quarter **lights its lamps at dusk with the allangadi**, because the **neutral cone, the first dull red and the colour rising on a melt are judged by eye in the dark**.\n\n### 2. The One Defining Installation (*கரிப் படுக்கை*)\n- **Not a furnace at all** — a **shallow clay-lined charcoal bed worked by a tapered brass blowpipe and human lungs**.\n- **No bellows, no blast and no ore** anywhere in the quarter.\n\n### 3. Gold In, Fuel In (*வரும் பொன்னும் வரும் கரியும்*)\n- **Gold brought in by customer and temple**, never mined; fuel a **by-product carted from the copra yards of Othakadai, Sholavandan, Vadipatti and Melur** and burnt in **Vaigai bank pits at 28 to 32 percent yield**.\n- **Crucibles from street potters, blowpipes from brass drawers, tongs from blacksmiths, the granite pattadai from stone dressers**.\n\n### 4. The Market and What Came After (*சந்தையும் பின்னைய காலமும்*)\n- **Temple thiruvabharanam, Chithirai Thiruvizha commissions, household ornament and fine gold wire for zari**.\n- The later history is that **pit-charcoal chain cut by liquefied gas and electric melting**, while the **benches themselves survive**.\n"
    },
    {
        "slug": "text-classical-tamil-silappadikaram-kolaikkalan-kaathai-on-goldsmithing-and-royal-ornaments",
        "file": "text-classical-tamil-silappadikaram-kolaikkalan-kaathai-on-goldsmithing-and-royal-ornaments.md",
        "category": "text",
        "name_en": "Classical Epic Silappadikaram Kolaikkalan Kaathai on Master Goldsmithing Craft and Anklet Metallurgy",
        "name_ta": "பொற்கொல்லர் பணி மற்றும் சிலம்பு உலோகவியல் குறித்த சிலப்பதிகார கொலைக்களக் காதைப் பதிவுகள்",
        "era": "Sangam Era to Medieval Era",
        "year_start": -300,
        "year_end": 1600,
        "thinai": "texts",
        "summary_en": "The Kolaikkalan Kaathai of Silappadikaram is read here as a technical and commercial document of the Madurai bench trade rather than as the hinge of a tragedy, and it is the only extended passage in ancient Tamil where a working goldsmith appears as a character with a bench, a trade practice and a motive rather than as an ornament of a court. Four things in it are evidence. First, the goldsmith's opening act on being brought Kannagi's kaalchilambu for sale is the trade's own act, to take the piece in hand, read its make, and judge from the workmanship whose shop it came from, which attests a quarter where a piece's execution identified its bench. Second, the whole plot turns on a point of construction: the queen's anklet is filled with pearls and Kannagi's with gem-stones, so that two anklets of the same weight and the same make are distinguishable only by what rattles inside, which records a real class of hollow cast and chased gold anklet made in halves, filled, and closed with a hinge pin, and records that weight and fineness together were not an identification. Third, the goldsmith reports to the Pandya king as the court's own authority on the piece, which attests that the royal jeweller held a certifying office and that his word on an ornament stood as evidence. Fourth, the resolution is a destructive assay: the anklet is broken open before the king in Kannagi's presence and spills gem-stones where pearls were sworn, the plainest description in classical Tamil of proof by opening when a non-destructive judgement is contested. Alongside it the craft-street lines of Maduraikkanji supply the setting, and the passage is deliberately distinguished here from the canto fourteen street description of the goldsmith quarter, which praises the trade where this canto indicts it.",
        "summary_ta": "சிலப்பதிகாரத்தின் கொலைக்களக் காதை, இங்கே ஒரு சோகக் கதையின் திருப்புமுனையாக அன்றி, மதுரைப் பட்டறைத் தொழிலின் தொழில்நுட்ப மற்றும் வணிக ஆவணமாகவே வாசிக்கப்படுகிறது; பணியாற்றும் பொற்கொல்லன் ஒருவன் அரசவையின் அலங்காரமாக அன்றி, பட்டறையும் தொழில் வழக்கமும் நோக்கமும் கொண்ட பாத்திரமாகத் தோன்றும் ஒரே விரிவான பழந்தமிழ்ப் பகுதி இதுவே. அதில் நான்கு செய்திகள் சான்றாகின்றன. முதலாவது: கண்ணகியின் காற்சிலம்பு விற்பனைக்குக் கொண்டுவரப்பட்டபோது பொற்கொல்லன் செய்யும் முதல் செயலே தொழிலின் சொந்தச் செயல் - பொருளைக் கையில் எடுத்து, அதன் செய்நேர்த்தியைப் படித்து, எந்தப் பட்டறையிலிருந்து வந்தது என்று வேலைப்பாட்டால் தீர்மானிப்பது; ஒரு பொருளின் வேலைப்பாடே அதன் பட்டறையை அடையாளம் காட்டிய வீதி இருந்ததை இது உறுதிப்படுத்துகிறது. இரண்டாவது: கதை முழுவதும் ஒரு கட்டுமானக் கூறில் திரும்புகிறது - அரசியின் சிலம்பில் முத்து நிரப்பப்பட்டது, கண்ணகியின் சிலம்பில் மாணிக்கக் கற்கள்; எனவே ஒரே எடையும் ஒரே செய்முறையும் கொண்ட இரு சிலம்புகளை, உள்ளே குலுங்குவது எதுவோ அதனால் மட்டுமே வேறுபடுத்த முடியும். இது உள்ளே வெற்றிடமுள்ள, இரு பாதியாக வார்த்துச் செதுக்கி, நிரப்பி, கீல் ஆணியால் மூடப்பட்ட உண்மையான சிலம்பு வகையைப் பதிவு செய்கிறது; எடையும் மாற்றும் சேர்ந்தும் அடையாளமாகாது என்பதையும் பதிவு செய்கிறது. மூன்றாவது: பொற்கொல்லன் அரசவையின் சொந்த அதிகாரியாகவே பாண்டிய மன்னனிடம் அறிவிக்கிறான்; அரச நகைக் கொல்லன் சான்றளிக்கும் பதவி வகித்ததையும், ஒரு நகை குறித்த அவன் சொல் சாட்சியாக நின்றதையும் இது உறுதிப்படுத்துகிறது. நான்காவது: தீர்வே ஒரு அழிவுறு உரைச் சோதனை - கண்ணகி முன்னிலையில் மன்னன் முன் சிலம்பு உடைக்கப்பட்டு, முத்து என்று சத்தியம் செய்யப்பட்ட இடத்தில் மாணிக்கக் கற்கள் சிதறுகின்றன; அழிவில்லாத தீர்ப்பு மறுக்கப்படும்போது உடைத்துக் காட்டி நிரூபிக்கும் முறையின் தெளிவான செந்தமிழ் விவரிப்பு இதுவே. இதனுடன் மதுரைக் காஞ்சியின் கைவினை வீதி அடிகள் களத்தைத் தருகின்றன; பொற்கொல்லர் வீதியைப் புகழும் பதினான்காம் காதையின் வீதி வருணனையிலிருந்து, தொழிலைக் குற்றம் சாட்டும் இந்தக் காதை இங்கே வேண்டுமென்றே வேறுபடுத்தப்படுகிறது.",
        "sources": [
            "Silappadikaram Kolaikkalan Kaathai (Ilango Adigal)",
            "Adiyarkkunallar Commentary on Silappadikaram",
            "Maduraikkanji (Pattuppattu Anthology)"
        ],
        "content": "# Classical Epic Silappadikaram Kolaikkalan Kaathai on Master Goldsmithing Craft and Anklet Metallurgy\n\nRead here as a **technical and commercial document of the Madurai bench trade**, not as the hinge of a tragedy — the **only extended passage in ancient Tamil where a working goldsmith is a character with a bench, a practice and a motive**.\n\n### 1. Workmanship as a Maker's Mark (*வேலைப்பாடே அடையாளம்*)\n- The goldsmith's **first act on being brought Kannagi's kaalchilambu for sale** is the **trade's own act**: take it in hand, **read its make**, judge **whose shop it came from**.\n- It attests a quarter where **a piece's execution identified its bench**.\n\n### 2. The Fill, Not the Weight (*முத்தும் மாணிக்கமும்*)\n- The **queen's anklet is filled with pearls, Kannagi's with gem-stones**: two anklets of the **same weight and same make**, separable **only by what rattles inside**.\n- This records a real class of **hollow cast and chased gold anklet, made in halves, filled, and closed with a hinge pin** — and records that **weight and fineness together were not an identification**.\n\n### 3. The Royal Jeweller as a Certifying Office (*அரச உரை அதிகாரம்*)\n- He **reports to the Pandya king as the court's own authority on the piece**.\n- His **word on an ornament stood as evidence** — a certifying office, not a courtier's flourish.\n\n### 4. Proof by Opening (*அழிவுறு உரைச் சோதனை*)\n- The anklet is **broken open before the king in Kannagi's presence** and **spills gem-stones where pearls were sworn**.\n- The **plainest description in classical Tamil of destructive assay** when a non-destructive judgement is contested — and deliberately distinguished from the **canto fourteen street description that praises the trade where this canto indicts it**.\n"
    }
]

EDGES = [
    [
        "technology-dense-coconut-endocarp-pyrolysis-and-low-ash-charcoal-quenching",
        "supplies",
        "technology-charcoal-bed-crucible-blowpipe-smelting-and-micro-granulation-soldering",
        "material_culture",
        "Sangam Era to Modern Era",
        "Graded siraattai kari from the Vaigai bank pit burn is the only fuel the South Avani Moola street bench hearth runs on, kattai to the bed, nurukku to the crucible nest and thool to the granulation beds",
        "Field Survey"
    ],
    [
        "technology-dense-coconut-endocarp-pyrolysis-and-low-ash-charcoal-quenching",
        "produces",
        "artifact-purified-low-ash-siraattai-charcoal-briquettes-and-refractory-clay-crucibles",
        "material_culture",
        "Sangam Era to Modern Era",
        "Water quenching and ring-test grading of the pit burn yield the three saleable kari grades and the sieved siraattai ash that is pressed into parting cupels",
        "Field Survey"
    ],
    [
        "technology-charcoal-bed-crucible-blowpipe-smelting-and-micro-granulation-soldering",
        "employs",
        "artifact-tapered-brass-blowpipes-iron-tongs-and-granite-thattar-anvil-blocks",
        "material_culture",
        "Sangam Era to Modern Era",
        "The tapered brass pithalai blowpipe, the three patterns of spring idukki and the dead-rung granite pattadai are the hard plant through which the charcoal bed is actually worked",
        "Field Survey"
    ],
    [
        "concept-fixed-carbon-density-low-sulfur-metallurgical-combustion-and-flame-temperature",
        "explains",
        "technology-dense-coconut-endocarp-pyrolysis-and-low-ash-charcoal-quenching",
        "material_culture",
        "Sangam Era to Modern Era",
        "Lignin density, fixed carbon and ash chemistry are why the pit is starved, sealed by smoke colour and quenched with water rather than smothered under earth",
        "Scientific Analysis"
    ],
    [
        "concept-fixed-carbon-density-low-sulfur-metallurgical-combustion-and-flame-temperature",
        "underpins",
        "technology-charcoal-bed-crucible-blowpipe-smelting-and-micro-granulation-soldering",
        "material_culture",
        "Sangam Era to Modern Era",
        "Boudouard self-reduction in a dense static bed and sulfur under five hundredths of a percent are what make a lung-blown neutral cone of twelve hundred degrees a usable gold-melting flame",
        "Scientific Analysis"
    ],
    [
        "concept-madurai-vaigai-riverine-coconut-groves-and-temple-metropolitan-goldsmithing-terroir",
        "situates",
        "technology-dense-coconut-endocarp-pyrolysis-and-low-ash-charcoal-quenching",
        "material_culture",
        "Sangam Era to Modern Era",
        "Mature copra-grade thenga from the Vaigai terraces at Othakadai and Sholavandan arrives as a discarded by-product, which is the cost structure that puts the pit burns on the river bank at all",
        "Field Survey"
    ],
    [
        "institution-madurai-traditional-viswakarma-thattar-goldsmiths-guilds-and-assay-mandis",
        "practices",
        "technology-charcoal-bed-crucible-blowpipe-smelting-and-micro-granulation-soldering",
        "material_culture",
        "Medieval to Modern Era",
        "The Thattar Sangam apprenticeship ladder climbs from laying and ring-testing the kari through filing and annealing to the blowpipe, and its bench shares allocate the graded fuel the work consumes",
        "Field Survey"
    ],
    [
        "place-madurai-ancient-pandya-thattar-goldsmith-haven",
        "hosts",
        "institution-madurai-traditional-viswakarma-thattar-goldsmiths-guilds-and-assay-mandis",
        "material_culture",
        "Medieval to Modern Era",
        "South Avani Moola street inside the Veli grid holds the bench cottages, the charcoal godowns and the shared assay mandi within a few hundred metres of each other",
        "Field Survey"
    ],
    [
        "concept-sangam-maduraikkanji-night-bazaars-and-silappadikaram-goldsmith-quarter-lore",
        "contextualizes",
        "institution-madurai-traditional-viswakarma-thattar-goldsmiths-guilds-and-assay-mandis",
        "material_culture",
        "Sangam Era to Modern Era",
        "Allangadi night working, the sweep-box custom and the sethaaram wastage allowance fix who may handle customer metal and how a maattu dispute reaches the three-elder panchayat",
        "Literary Evidence"
    ],
    [
        "text-classical-tamil-silappadikaram-kolaikkalan-kaathai-on-goldsmithing-and-royal-ornaments",
        "documents",
        "concept-sangam-maduraikkanji-night-bazaars-and-silappadikaram-goldsmith-quarter-lore",
        "material_culture",
        "Sangam Era to Medieval Era",
        "The Kolaikkalan Kaathai goldsmith who lies to the Pandya king about the queen's anklet is the earliest written charter of the quarter's public assay discipline and of proof by opening",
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
