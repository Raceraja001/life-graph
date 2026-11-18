#!/usr/bin/env python3
"""
Harvester: Batch 76 Corpus 1 - Ancient Tamil Thirubuvanam Heavy Filature Silk Saree Weaving
& Pure Silver-Gilt Zari Jacquard (Thirubuvanam Pattu)

Unlike earlier batches, the canonical Markdown dossiers are authored directly in the
knowledge tree; this script reads them from disk instead of carrying a second copy inline.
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
        "slug": "technology-high-twist-mulberry-filature-degumming-and-pit-loom-jacquard-weaving",
        "category": "technology",
        "name_en": "High-Twist Mulberry Filature Silk Degumming & Pit-Loom Jacquard Weaving of Thirubuvanam Pattu",
        "name_ta": "திருபுவனம் பட்டு: முறுக்கேற்றிய இருமடி மல்பெரி பட்டு நூல், பூவந்திக் கொட்டை காரக் கொதிப்பில் பசை நீக்கம், குழித்தறி ஜக்கார்டு நெசவு",
        "era": "Chola Era to Modern Era",
        "year_start": 1200,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Thirubuvanam pattu is woven from filature-reeled Bombyx mori mulberry silk of even 20/22 denier, bought from the Karnataka sericulture belt. The warp is built like organzine: each raw single is given a high twist of several hundred turns per metre and two singles are plied with a reverse twist, locking the fibroin filaments and giving strength for the pit loom. Hanks are degummed before dyeing in a near-boiling soapnut (poovanthi kottai) and soda-ash alkaline bath at about 90-95 C and pH 9.5-10.5, losing 20-25 percent of their weight as sericin, judged by the dyer's hand for rustle and gloss. The dyed warp is street-warped, rice-starch sized and drafted through a reed of 100-120 dents per inch, then woven on a sunken kuzhi-thari pit loom with a 120-480 hook punched-card jacquard for zari figures, a fly shuttle for the ground and two or three heavy sley beats per pick, with korvai hand interlocking at the borders.",
        "summary_ta": "திருபுவனம் பட்டுப் புடவை கர்நாடகப் பட்டுப்புழு வளர்ப்புப் பகுதியிலிருந்து வரும் சீரான 20/22 டெனியர் பில்லேச்சர் மல்பெரி பட்டு நூலால் நெய்யப்படுகிறது. பாவு நூலின் ஒவ்வொரு ஒற்றை இழைக்கும் மீட்டருக்குப் பல நூறு சுற்றுகள் என்ற கடும் முறுக்கு ஏற்றி, இரண்டு இழைகளை எதிர்த்திசையில் முறுக்கி இருமடி நூலாக்குகின்றனர்; இது பைப்ரோயின் இழைகளைப் பூட்டி குழித்தறிக்கு வலிமை தருகிறது. சாயமிடும் முன் நூல் கற்றைகள் பூவந்திக் கொட்டை, சோடா கலந்த காரக் கொதிநீரில் 90-95 பாகை வெப்பத்தில் கொதிக்கவைக்கப்பட்டு, 20-25 விழுக்காடு எடை செரிசின் பசையாக நீங்குகிறது; சாயக்காரர் கையால் தொட்டு மினுமினுப்பையும் சரசரப்பையும் கணிக்கிறார். சாயமிட்ட பாவு தெருவில் விரித்து, அரிசிக் கஞ்சி போட்டு, அச்சில் கோர்த்து, குழித்தறியில் துளையிட்ட அட்டை ஜக்கார்டு, பறக்கும் நாடா, ஓங்கிய அடிப்பலகை அடியுடன் நெய்யப்படுகிறது.",
        "sources": [
            "Field Documentation of Thirubuvanam Silk Weavers' Cooperative Dye-House and Pit-Loom Practice",
            "Central Silk Board Technical Literature on Filature Reeling, Twisting and Degumming of Mulberry Silk",
            "Oral Testimony of Saurashtra Master Weavers and Dyers, Thirubuvanam and Kumbakonam",
        ],
    },
    {
        "slug": "technology-double-sided-pallu-folding-and-solid-border-korvai-interlocking",
        "category": "technology",
        "name_en": "Double-Sided Pallu Finishing, Heavy Fold Memory & Solid-Border Korvai Interlocking of Thirubuvanam Sarees",
        "name_ta": "திருபுவனம் புடவையின் இருபக்க முந்தி, கனத்த மடிப்பு நினைவு, கோர்வை பின்னல் திடக் கரை நெசவு",
        "era": "Nayak Era to Modern Era",
        "year_start": 1550,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Thirubuvanam sarees carry a solid contrast border woven into the body by korvai: three shuttles, one body shuttle and two border shuttles, with two weavers hand-looping the body weft around the border weft at the colour boundary on every pick, so the border shows one colour on both faces with no floats. The zigzag koyil gopuram boundary shifts the interlock point each pick, and the rettai-pettu double border adds more shuttles. In pallu korvai a separate pallu-coloured warp is tied end by end onto the cut body warp, several thousand joins. The zari pallu of rudraksham, mayil, manga and annam motifs is woven as extra weft with tie-down ends binding the floats so the reverse is tidy, an irandu-pakkam two-sided pallu. Two-ply high-twist warp, heavy beating and thorough degumming give the heavy saree crisp lustrous pleats and fold memory; owners refold along new lines to stop pure zari cracking.",
        "summary_ta": "திருபுவனம் புடவையின் மாறுபட்ட நிறக் கரை கோர்வை முறையில் உடலுடன் ஒன்றாக நெய்யப்படுகிறது: உடல் நாடா ஒன்று, கரை நாடாக்கள் இரண்டு என மூன்று நாடாக்கள்; இரு நெசவாளர்கள் ஒவ்வொரு ஊடிழையிலும் நிற எல்லையில் உடல் ஊடிழையைக் கரை ஊடிழையுடன் கையால் கொக்கியிட்டுப் பின்னுகிறார்கள். இதனால் கரை இருபக்கமும் ஒரே நிறமாகத் திடமாகத் தெரிகிறது. கோயில் கோபுர முக்கோண எல்லை, இரட்டைப் பேட்டுக் கரை, தனிப் பாவு முடிச்சிட்டுச் சேர்க்கும் முந்திக் கோர்வை ஆகியவை கடினமான வகைகள். உருத்திராட்சம், மயில், மாங்காய், அன்னம் ஜரி உருவங்கள் கொண்ட முந்தி பின்புறமும் ஒழுங்காகத் தெரியும் இருபக்க முந்தியாக நெய்யப்படுகிறது. முறுக்கேற்றிய இருமடிப் பாவும் கனத்த அடிப்பும் புடவைக்கு கூரிய மினுமினுப்பான மடிப்பு நினைவைத் தருகின்றன.",
        "sources": [
            "Field Documentation of Korvai and Pallu Korvai Weaving on Thirubuvanam Pit Looms",
            "Handloom Export Promotion Council and Weavers' Service Centre Notes on Tamil Interlocked-Weft Silks",
            "Oral Testimony of Thirubuvanam Korvai Weaving Pairs",
        ],
    },
    {
        "slug": "artifact-thirubuvanam-heavy-luster-silk-sarees-and-pure-silver-gilt-zari-motifs",
        "category": "artifact",
        "name_en": "Thirubuvanam Heavy-Lustre Silk Sarees & Pure Silver-Gilt Zari Motifs",
        "name_ta": "திருபுவனம் கனத்த மினுமினுப்புப் பட்டுப் புடவைகளும் தூய வெள்ளி-தங்க முலாம் ஜரி உருவங்களும்",
        "era": "Nayak Era to Modern Era",
        "year_start": 1600,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The Thirubuvanam pattu pudavai is a GI-registered heavy pure mulberry silk saree of six or nine yards, commonly weighing 600-900 g and over a kilogram when brocaded, its weight coming from warp density, two-ply twist and real zari rather than loading. Pure zari is fine silver wire flattened into badla, wound on a red silk core and electroplated with gold, sourced from Surat and certified; buyers scrape it to see silver beneath the gold, and old sarees fade from bright gold to silver-gold and are melted for silver. Motifs come from Chola temple carving: rudraksham bead borders linked to the Saiva Kampaharesvara temple, mayil peacock, manga mango paisley, annam swan, yazhi, koyil gopuram triangles, kattam checks and malli mottu jasmine buds, in arakku red, peacock-neck blue, mango yellow and parrot green. It is a koorai wedding saree, temple parivattam and heirloom store of value.",
        "summary_ta": "திருபுவனம் பட்டுப் புடவை புவிசார் குறியீடு பெற்ற, ஆறு அல்லது ஒன்பது கஜ கனத்த தூய மல்பெரி பட்டுப் புடவை; பொதுவாக 600-900 கிராம், ஜரி நிறைந்த திருமணப் புடவை ஒரு கிலோவுக்கு மேல். தூய ஜரி என்பது மெல்லிய வெள்ளிக் கம்பியைத் தட்டையாக்கி சிவப்புப் பட்டு நூலின் மீது சுற்றி, தங்க முலாம் பூசியது; சூரத்திலிருந்து வருகிறது. சுரண்டினால் தங்கத்தின் கீழ் வெள்ளி தெரியும்; பழைய புடவைகளை உருக்கி வெள்ளி எடுப்பர். உருத்திராட்சக் கரை, மயில், மாங்காய், அன்னம், யாழி, கோயில் கோபுரம், கட்டம், மல்லிகை மொட்டு ஆகிய உருவங்கள் கம்பகரேஸ்வரர் கோயில் சிற்பங்களிலிருந்து வந்தவை; அரக்கு சிவப்பு, மயில்கழுத்து நீலம், மாம்பழ மஞ்சள், கிளிப்பச்சை நிறங்கள். இது கூறைப் புடவையாகவும் தெய்வப் பரிவட்டமாகவும் குடும்பச் சொத்தாகவும் விளங்குகிறது.",
        "sources": [
            "Geographical Indications Registry Record for Thirubuvanam Silk Sarees",
            "Tamil Nadu Handlooms and Textiles Department Pure Zari Specifications",
            "Museum and Collector Documentation of Thanjavur Delta Silk Saree Motifs",
        ],
    },
    {
        "slug": "artifact-hardwood-fly-shuttle-pit-looms-and-punched-card-jacquard-harnesses",
        "category": "artifact",
        "name_en": "Hardwood Fly-Shuttle Pit Looms & Punched-Card Jacquard Harnesses of Thirubuvanam",
        "name_ta": "திருபுவனத்தின் வைரமரக் குழித்தறிகள், பறக்கும் நாடா, துளையிட்ட அட்டை ஜக்கார்டு கயிற்றமைப்பு",
        "era": "Colonial Era to Modern Era",
        "year_start": 1900,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The Thirubuvanam kuzhi-thari is a pit loom sunk 0.6-0.9 m into the front-room floor of a weaver's terraced house, its frame of seasoned teak, vengai or jackwood, with a rope-braked warp beam, cloth beam and two to eight treadled heald shafts. A heavy hardwood sley carries a fine steel reed (achu) of 100-120 dents per inch and the steel-tipped boat-shaped fly shuttle (naadi) thrown by pickers on a picking stick. Above, on a timber gantry, a jacquard head of 120, 240 or 480 hooks with needles, griffe, card cylinder, harness cords through a comber board and lingo weights reads a laced chain of pasteboard punched cards, one card per pick, a hole lifting the warp end. A naksha designer draws the pattern on varaipadam graph paper and a card puncher punches it on a piano machine; families treasure card chains for rudraksham borders and peacock pallus. Looms last decades, oiled with gingelly oil and guarded from termites with neem.",
        "summary_ta": "திருபுவனக் குழித்தறி நெசவாளர் வீட்டு முன்னறைத் தரையில் 0.6-0.9 மீட்டர் ஆழக் குழியில் அமைக்கப்படுகிறது; தேக்கு, வேங்கை, பலா மரச் சட்டம், பாவு உருளை, துணி உருளை, மிதி இணைந்த விழுதுச் சட்டங்கள் கொண்டது. கனத்த அடிப்பலகையில் அங்குலத்துக்கு 100-120 பல் கொண்ட எஃகு அச்சும், எஃகு முனை படகு வடிவப் பறக்கும் நாடாவும் உள்ளன. மேலே மரச் சட்டத்தில் 120, 240, 480 கொக்கி ஜக்கார்டு இயந்திரம் கோர்த்த துளையிட்ட அட்டைச் சங்கிலியைப் படிக்கிறது; ஒவ்வொரு அட்டையும் ஒரு ஊடிழை, துளை பாவு இழையை உயர்த்தும். நக்ஷா வடிவமைப்பாளர் வரைபடத் தாளில் வரைந்து, அட்டை துளைப்பவர் அதைத் துளைக்கிறார்; உருத்திராட்சக் கரை, மயில் முந்தி அட்டைச் சங்கிலிகள் குடும்பச் செல்வமாகப் போற்றப்படுகின்றன.",
        "sources": [
            "Weavers' Service Centre Documentation of Tamil Nadu Pit-Loom and Jacquard Assemblies",
            "Field Survey of Loom Carpenters and Card Punchers in the Kumbakonam Weaving Belt",
            "History of Technology Literature on the Jacquard Mechanism and the Fly Shuttle in India",
        ],
    },
    {
        "slug": "concept-sericin-protein-removal-kinetics-and-high-density-warp-tensile-strength",
        "category": "concept",
        "name_en": "Sericin Protein Removal Kinetics & High-Density Warp Tensile Strength in Thirubuvanam Silk",
        "name_ta": "செரிசின் புரதம் நீங்கும் இயக்கவியலும் அடர்த்தியான பாவு நூலின் இழுவிசை வலிமையும்",
        "era": "Modern Era",
        "year_start": 1900,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Materials science of Thirubuvanam silk: a Bombyx mori bave is two fibroin brins of glycine-alanine-serine beta-sheet nanocrystals, 70-80 percent of raw silk, cased in 20-30 percent amorphous serine-rich sericin gum. Degumming is alkaline hydrolysis: hot water swells sericin, carbonate and plant ash cleave peptide bonds and ionise side chains, and soapnut saponins emulsify the gum and waxes. Removal follows a fast-then-plateau, roughly first-order curve, outer layers first and the inner layer last, governed by temperature, pH 9.5-10.5, time and water hardness, since calcium and magnesium lime soaps redeposit and dull the yarn; the target is the 20-25 percent weight-loss plateau, as over-degumming cuts fibroin and fibrillates the yarn. Degummed filaments are held only by twist, so two-ply high-twist plying raises tenacity, balances torque and resists heald and reed abrasion, while high ends-per-centimetre density gives mass, bending stiffness and tear strength to carry heavy zari.",
        "summary_ta": "திருபுவனப் பட்டின் பொருள் அறிவியல்: பட்டுப்புழு இழை இரண்டு பைப்ரோயின் இழைகளால் ஆனது; கிளைசின்-அலனைன்-செரின் பீட்டா தகட்டுப் படிகங்கள் 70-80 விழுக்காடு, அவற்றைச் சுற்றி 20-30 விழுக்காடு செரிசின் பசை. பசை நீக்கம் காரத்தால் நிகழும் நீராற்பகுப்பு: வெந்நீர் செரிசினை உப்பச் செய்கிறது, சோடா, சாம்பல் பெப்டைடு பிணைப்புகளை உடைக்கின்றன, பூவந்திக் கொட்டையின் சப்போனின் பசையைக் கரைத்து அகற்றுகிறது. முதலில் வேகமாகவும் பின் சமநிலையாகவும் நீங்கும்; வெப்பம், காரத்தன்மை, நேரம், நீரின் கடினத்தன்மை இதைத் தீர்மானிக்கின்றன. 20-25 விழுக்காடு எடை இழப்பே இலக்கு; அதிகம் கொதித்தால் பைப்ரோயின் சிதையும். பசை நீங்கிய இழைகளை முறுக்கு மட்டுமே பிணைப்பதால் இருமடி முறுக்கு வலிமை தருகிறது; அடர்த்தியான பாவு கனத்தையும் விறைப்பையும் ஜரி தாங்கும் வலிமையையும் தருகிறது.",
        "sources": [
            "Polymer and Textile Chemistry Literature on Fibroin and Sericin Structure",
            "Central Silk Board and Textile Research Studies on Degumming Kinetics and Weight Loss",
            "Yarn Mechanics Literature on Twist, Ply and Tenacity of Continuous Filament Yarns",
        ],
    },
    {
        "slug": "concept-thirubuvanam-cauvery-alluvial-belt-and-chola-courtly-temple-patronage-terroir",
        "category": "concept",
        "name_en": "The Thirubuvanam Cauvery Alluvial Belt & Chola Courtly Temple-Patronage Terroir",
        "name_ta": "திருபுவனக் காவிரி வண்டல் மண் மண்டலமும் சோழ அரசவை, கோயில் ஆதரவு மண்வாகும்",
        "era": "Chola Era to Modern Era",
        "year_start": 850,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Thirubuvanam grows no mulberry; its terroir is one of water, people and patronage. In the marutham Cauvery delta at 10.98 N 79.43 E, east of Kumbakonam, Kaveri distributaries such as the Arasalar and Veerasolanar recharge tanks over deep alluvial clay-loam paddy soil, under a humid north-east monsoon climate that keeps silk warps supple in earthen loom pits. Soft river and tank water mattered for even degumming and clear dyeing, since hard water forms lime soaps; the saying is that Kaveri water gives the colour. Within a short radius stood the Chola capitals and royal temples of Thanjavur, Gangaikonda Cholapuram, Darasuram, Pazhayarai and Kumbakonam, whose endowments demanded parivattam vestments, canopies and court pattadai. Thanjavur Nayak and Maratha courts continued this patronage as Saurashtra weavers settled, and today temple-town pilgrims, delta wedding wealth and the Kumbakonam yarn market sustain the craft.",
        "summary_ta": "திருபுவனத்தில் மல்பெரி வளர்வதில்லை; அதன் மண்வாகு நீர், மக்கள், ஆதரவு ஆகியவற்றால் ஆனது. கும்பகோணத்துக்குக் கிழக்கே மருதத் திணையான காவிரிப் படுகையில் அரசலாறு, வீரசோழனாறு போன்ற கிளையாறுகள் ஆழமான வண்டல் மண் வயல்களையும் குளங்களையும் நிரப்புகின்றன; வடகிழக்குப் பருவமழையின் ஈரப்பதம் குழித்தறியின் பட்டுப் பாவை மென்மையாக வைக்கிறது. ஆற்று, குள மென்னீர் சீரான பசை நீக்கத்துக்கும் தெளிவான சாயத்துக்கும் உதவியது; காவிரி நீரே நிறம் தருகிறது என்பது பழமொழி. தஞ்சாவூர், கங்கைகொண்ட சோழபுரம், தாராசுரம், பழையாறை, கும்பகோணம் ஆகிய சோழத் தலைநகர்களும் கோயில்களும் பரிவட்டம், விதானம், பட்டாடை தேவையை உருவாக்கின. தஞ்சை நாயக்கர், மராட்டியர் அவைகள் இந்த ஆதரவைத் தொடர்ந்தன.",
        "sources": [
            "Thanjavur District Gazetteer and Cauvery Delta Hydrology Studies",
            "Historical Studies of Chola Royal Temples and their Endowment Economies",
            "Oral Testimony of Kumbakonam Delta Silk Dyers on Water and Colour",
        ],
    },
    {
        "slug": "concept-kampaharesvara-temple-weavers-guilds-and-saurashtra-artisan-migration-lore",
        "category": "concept",
        "name_en": "Kampaharesvara Temple, Weavers' Guilds & Saurashtra Artisan Migration Lore of Thirubuvanam",
        "name_ta": "கம்பகரேஸ்வரர் கோயில், நெசவாளர் சங்கங்கள், சௌராஷ்டிர நெசவுக் கலைஞர்களின் குடிபெயர்வு மரபுக் கதைகள்",
        "era": "Chola Era to Modern Era",
        "year_start": 1178,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Thirubuvanam's weaving memory rests on Kulottunga Chola III's early thirteenth-century Kampaharesvara temple, named Tribhuvana-viresvaram after his title Tribhuvana Chakravartin, last of the four great Chola royal temples, with its Sarabha shrine where Siva as Kampa-hara removed the world's trembling. Chola temples drew Kaikkolar and Saliyar weavers and taxed looms, but a royal grant settling weavers at Thirubuvanam to weave the deity's silk vestments is community lore, as is the origin of the rudraksham border and Sarabha yazhi motifs in temple service. Most weavers today are Saurashtra Pattunulkarar silk-thread people who, by community history, migrated from Gujarat through Devagiri and Vijayanagara, settling in Madurai under the Nayaks, where Rani Mangammal's 1704 proclamation recognised them, and in Kumbakonam, Thirubuvanam and Ayyampettai under Nayak and Maratha kings, speaking Sourashtra at home. Street councils, mudalali putting-out and festival mandagappadi organised guild life.",
        "summary_ta": "திருபுவன நெசவு நினைவு, மூன்றாம் குலோத்துங்க சோழன் பதின்மூன்றாம் நூற்றாண்டின் தொடக்கத்தில் கட்டிய கம்பகரேஸ்வரர் கோயிலை மையமாகக் கொண்டது; திரிபுவனச் சக்கரவர்த்தி என்ற பட்டப்பெயரால் திரிபுவனவீரேச்சுரம் என அழைக்கப்பட்ட இது சோழப் பெருங்கோயில்களில் கடைசி; சரபேஸ்வரர் சன்னதி உண்டு. சோழர் கோயில்கள் கைக்கோளர், சாலியர் நெசவாளர்களை ஈர்த்தன; ஆனால் தெய்வப் பட்டு நெய்ய அரசன் நெசவாளர்களுக்கு மனை வழங்கியதாகக் கூறுவது சமூக மரபுக் கதையே. இன்றைய பெரும்பான்மை நெசவாளர்கள் சௌராஷ்டிரர் எனும் பட்டுநூல்காரர்; குஜராத்திலிருந்து தேவகிரி, விஜயநகர் வழியாக வந்து நாயக்கர் ஆட்சியில் மதுரையிலும், நாயக்கர், மராட்டியர் ஆட்சியில் கும்பகோணம், திருபுவனம், அய்யம்பேட்டையிலும் குடியேறினர்; 1704இல் ராணி மங்கம்மாள் அவர்களை அங்கீகரித்தார்.",
        "sources": [
            "South Indian Inscriptions and ASI Records of the Kampaharesvara Temple, Thirubuvanam",
            "Ethnographic and Linguistic Studies of the Sourashtra Community of Tamil Nadu",
            "Oral Traditions of Thirubuvanam Weaving Families on Temple Service",
        ],
    },
    {
        "slug": "institution-thirubuvanam-traditional-silk-handloom-weavers-cooperatives-and-societies",
        "category": "institution",
        "name_en": "Thirubuvanam Traditional Silk Handloom Weavers' Cooperatives & Societies",
        "name_ta": "திருபுவனம் பாரம்பரியப் பட்டுக் கைத்தறி நெசவாளர் கூட்டுறவுச் சங்கங்கள்",
        "era": "Modern Era",
        "year_start": 1951,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The Thirubuvanam Silk Handloom Weavers' Co-operative Production and Sale Society, known locally as Thirubuvanam Silks or the Society, was formed in the early post-Independence years, commonly dated to 1951, by Saurashtra and Tamil weavers to escape master-weaver debt, and grew into one of Tamil Nadu's largest primary silk cooperatives with thousands of member households. It buys filature silk, certified pure Surat zari and dyes in bulk, centralises degumming, dyeing, twisting, warping and punched-card design, issues warps to members who weave at home on their own pit looms, pays piece-rate wages with dearness allowance, inspects each saree for weight, length and zari content, and sells through its showrooms, Co-optex and exhibitions, with state rebates, pensions and housing schemes. It was the applicant for the Thirubuvanam silk saree Geographical Indication. Private mudalali master weavers work alongside. Challenges are silk and silver price swings, powerloom imitation-zari copies and young people leaving; adaptations include electronic jacquards, soft silks, online sales, Handloom Mark and Silk Mark.",
        "summary_ta": "திருபுவனம் பட்டுக் கைத்தறி நெசவாளர் கூட்டுறவு உற்பத்தி, விற்பனைச் சங்கம், உள்ளூரில் சொசைட்டி என அழைக்கப்படுவது, சுதந்திரத்துக்குப் பின் 1951 அளவில் சௌராஷ்டிர, தமிழ் நெசவாளர்களால் முதலாளி கடனிலிருந்து விடுபடத் தொடங்கப்பட்டது; ஆயிரக்கணக்கான உறுப்பினர் குடும்பங்களுடன் தமிழகத்தின் பெரிய பட்டுக் கூட்டுறவுகளில் ஒன்றானது. பில்லேச்சர் பட்டு, சூரத் தூய ஜரி, சாயம் மொத்தமாக வாங்கி, பசை நீக்கம், சாயம், முறுக்கு, பாவு, அட்டை வடிவமைப்பை மையமாகச் செய்து, உறுப்பினர்கள் வீட்டுக் குழித்தறியில் நெய்யப் பாவு வழங்குகிறது; புடவைக்குக் கூலி தருகிறது, எடை, நீளம், ஜரி அளவு சோதிக்கிறது; தன் விற்பனையகங்கள், கோ-ஆப்டெக்ஸ் வழியாக விற்கிறது. திருபுவனம் பட்டுப் புடவை புவிசார் குறியீட்டுக்கு விண்ணப்பித்தது இச்சங்கமே. விசைத்தறிப் போலிகள், வெள்ளி விலை ஏற்றம், இளைஞர் விலகல் சவால்கள்.",
        "sources": [
            "Tamil Nadu Handlooms and Textiles Department Records of Primary Silk Weavers' Cooperatives",
            "Geographical Indications Registry Application by the Thirubuvanam Silk Weavers' Society",
            "Field Interviews with Thirubuvanam Society Members and Master Weavers",
        ],
    },
    {
        "slug": "place-thirubuvanam-ancient-cholanadu-silk-haven",
        "category": "place",
        "name_en": "Thirubuvanam: Ancient Cholanadu Silk Haven",
        "name_ta": "திருபுவனம்: பண்டைய சோழநாட்டுப் பட்டு நெசவுத் தலம்",
        "era": "Chola Era to Modern Era",
        "year_start": 1178,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Thirubuvanam (Tribhuvanam, Tirubhuvanam), at lat 10.9800 lng 79.4300 in Thiruvidaimarudur taluk of Thanjavur district, is a Cholanadu temple-and-weaving town about 8 km east of Kumbakonam on the Kumbakonam-Mayiladuthurai road, in irrigated marutham paddy land near Thiruvidaimarudur, Thirunageswaram, Darasuram and Swamimalai. Its old core is laid around Kulottunga III's Kampaharesvara temple and its mada veedhis, with weavers' long narrow terraced houses beyond, each front room holding pit looms, dyed warps stretched along the lanes at dawn, the clack of fly-shuttle sleys and jacquard heads, and silk hanks drying on bamboo poles. The weaving population is largely Saurashtra with Tamil communities alongside. It is home to the GI-registered Thirubuvanam silk saree and the cooperative society showroom, and is a node in the delta silk network with Kumbakonam, Ayyampettai and Thanjavur; visitors come from Kumbakonam in the Deepavali, Pongal and Thai wedding seasons.",
        "summary_ta": "திருபுவனம், அட்சரேகை 10.9800, தீர்க்கரேகை 79.4300, தஞ்சாவூர் மாவட்டம் திருவிடைமருதூர் வட்டத்தில், கும்பகோணம்-மயிலாடுதுறை சாலையில் கும்பகோணத்துக்குக் கிழக்கே சுமார் 8 கி.மீ. தொலைவில் உள்ள சோழநாட்டுக் கோயில்-நெசவு ஊர்; திருவிடைமருதூர், திருநாகேஸ்வரம், தாராசுரம், சுவாமிமலை அருகில் உள்ளது. மூன்றாம் குலோத்துங்கனின் கம்பகரேஸ்வரர் கோயிலும் மாட வீதிகளும் ஊரின் பழைய மையம்; அதற்கு அப்பால் முன்னறையில் குழித்தறி கொண்ட நீண்ட நெசவாளர் வீடுகள், விடியலில் தெருவில் விரிக்கப்பட்ட பாவு, பறக்கும் நாடா ஒலி, மூங்கிலில் காயும் பட்டு நூல் கற்றைகள். நெசவாளர்கள் பெரும்பாலும் சௌராஷ்டிரர். புவிசார் குறியீடு பெற்ற திருபுவனம் பட்டுப் புடவையும் கூட்டுறவுச் சங்க விற்பனையகமும் இங்குள்ளன.",
        "sources": [
            "Thanjavur District Gazetteer and Census Town Records for Thirubuvanam",
            "ASI Monument Documentation of the Kampaharesvara Temple, Thirubuvanam",
            "Field Survey of the Thirubuvanam Weaving Streets",
        ],
    },
    {
        "slug": "text-epigraphical-records-and-chola-inscriptions-on-pattu-nool-kaikkolar-and-silk-tithes",
        "category": "text",
        "name_en": "Epigraphical Records & Chola Inscriptions on Pattu Nool, the Kaikkolar and Silk Tithes",
        "name_ta": "பட்டு நூல், கைக்கோளர், பட்டு வரிகள் பற்றிய சோழர் கல்வெட்டுகளும் சாசனப் பதிவுகளும்",
        "era": "Chola Era to Colonial Era",
        "year_start": 850,
        "year_end": 1947,
        "thinai": "marutham",
        "summary_en": "With no surviving pre-modern Tamil treatise on silk weaving, the Chola-era silk economy around Thirubuvanam is read from South Indian Inscriptions, the Annual Reports on Epigraphy, Epigraphia Indica editions of the Larger Leiden and Tiruvalangadu plates, and state archaeology surveys. Inscriptions name pattu, pattadai, pattu nool silk thread, parivattam deity vestments and vitanam canopies bought from endowed fields. The Kaikkolar appear first as Rajaraja and Rajendra's regiments and later as temple-linked weavers and donors, today Sengunthar; Rajaraja I's Thanjavur records place Saliyar weaving streets beside the temple. Loom dues such as tari-irai, pattadai-nulayam and saliya-tari, sometimes transferred to temples, form the 'silk tithe', though readings vary. Kulottunga III's Kampaharesvara vimana-base inscription dates the temple, but no published Thirubuvanam inscription names its weavers in a silk endowment; the documented weaving town begins with Maratha Modi records in the Saraswathi Mahal Library, Thanjavur gazetteer Patnulkaran entries and modern GI records.",
        "summary_ta": "பட்டு நெசவு பற்றிய பழந்தமிழ் நூல் எதுவும் கிடைக்காததால், திருபுவனப் பகுதியின் சோழர் காலப் பட்டுப் பொருளாதாரம் தென்னிந்தியக் கல்வெட்டுகள், கல்வெட்டு ஆண்டறிக்கைகள், பெரிய லெய்டன், திருவாலங்காட்டுச் செப்பேடுகள் மூலம் அறியப்படுகிறது. கல்வெட்டுகள் பட்டு, பட்டாடை, பட்டு நூல், தெய்வப் பரிவட்டம், விதானம் ஆகியவற்றைக் குறிப்பிடுகின்றன. கைக்கோளர் முதலில் ராஜராஜன், ராஜேந்திரன் படைப்பிரிவுகளாகவும் பின் கோயில் சார்ந்த நெசவாளர்களாகவும் தோன்றுகின்றனர்; இன்று செங்குந்தர். தறி இறை, பட்டடை நூலாயம், சாலிய தறி போன்ற தறி வரிகள் சில நேரம் கோயிலுக்கு வழங்கப்பட்டன. கம்பகரேஸ்வரர் விமான அடிக் கல்வெட்டு கோயிலின் காலத்தைத் தருகிறது; ஆனால் திருபுவன நெசவாளர்களைப் பெயரிடும் பட்டுக் கொடைக் கல்வெட்டு எதுவும் வெளியிடப்படவில்லை.",
        "sources": [
            "South Indian Inscriptions (SII) and Annual Reports on Indian Epigraphy, Chola Volumes",
            "Epigraphia Indica Editions of the Larger Leiden and Tiruvalangadu Copper Plates",
            "Thanjavur Maratha Modi Records, Saraswathi Mahal Library, and Thanjavur District Gazetteer",
        ],
    },
]

for _d in DOSSIERS:
    _d["file"] = _d["slug"] + ".md"

_ERA = "Chola Era to Modern Era"
_EV = "Thirubuvanam Weaving Practice and Cooperative Documentation"
_TECH1 = "technology-high-twist-mulberry-filature-degumming-and-pit-loom-jacquard-weaving"
_TECH2 = "technology-double-sided-pallu-folding-and-solid-border-korvai-interlocking"
_SAREE = "artifact-thirubuvanam-heavy-luster-silk-sarees-and-pure-silver-gilt-zari-motifs"
_LOOM = "artifact-hardwood-fly-shuttle-pit-looms-and-punched-card-jacquard-harnesses"
_SERICIN = "concept-sericin-protein-removal-kinetics-and-high-density-warp-tensile-strength"
_TERROIR = "concept-thirubuvanam-cauvery-alluvial-belt-and-chola-courtly-temple-patronage-terroir"
_LORE = "concept-kampaharesvara-temple-weavers-guilds-and-saurashtra-artisan-migration-lore"
_SOCIETY = "institution-thirubuvanam-traditional-silk-handloom-weavers-cooperatives-and-societies"
_PLACE = "place-thirubuvanam-ancient-cholanadu-silk-haven"
_TEXT = "text-epigraphical-records-and-chola-inscriptions-on-pattu-nool-kaikkolar-and-silk-tithes"

EDGES = [
    [_TECH1, "produces", _SAREE, "material_culture", _ERA,
     "Degummed two-ply high-twist warp woven densely on the pit loom produces the heavy Thirubuvanam saree", _EV],
    [_TECH1, "uses", _LOOM, "material_culture", _ERA,
     "Ground and zari figures are woven on the kuzhi-thari pit loom with fly shuttle and punched-card jacquard", _EV],
    [_TECH1, "precedes", _TECH2, "material_culture", _ERA,
     "Degumming, dyeing and warping come before korvai interlocking and pallu finishing at the loom", _EV],
    [_TECH2, "finishes", _SAREE, "material_culture", _ERA,
     "Korvai solid borders and the two-sided zari pallu give the saree its finish and fold", _EV],
    [_TECH2, "uses", _LOOM, "material_culture", _ERA,
     "Three-shuttle korvai and pallu korvai are worked by two weavers at the pit loom", _EV],
    [_SERICIN, "explains", _TECH1, "material_culture", "Modern Era",
     "Alkaline hydrolysis kinetics of sericin explain the 20-25 percent weight-loss end-point of the degumming bath", "Textile Chemistry Literature"],
    [_SERICIN, "explains", _TECH2, "material_culture", "Modern Era",
     "Twist, ply and warp density explain the crisp fold memory and ability to carry heavy zari", "Yarn Mechanics Literature"],
    [_TERROIR, "supplies", _TECH1, "material_culture", _ERA,
     "Soft Kaveri channel and tank water serves the degumming and dye vats", _EV],
    [_TERROIR, "located_in", _PLACE, "geography", _ERA,
     "The marutham Cauvery delta around Kumbakonam is Thirubuvanam's setting", _EV],
    [_LORE, "contextualizes", _SOCIETY, "social", _ERA,
     "Temple-linked weaving and the Saurashtra migration lie behind the cooperative's membership", "Comparative Historical Analysis"],
    [_LORE, "located_in", _PLACE, "geography", _ERA,
     "The Kampaharesvara temple is the core around which Thirubuvanam's weaving streets grew", _EV],
    [_LORE, "associated_with", _SAREE, "social", _ERA,
     "Rudraksham and Sarabha-yazhi motifs are tied in lore to the Saiva Kampaharesvara temple", "Oral Tradition"],
    [_SOCIETY, "practices", _TECH1, "social", "Modern Era",
     "The society centralises degumming, dyeing, twisting and warping and issues warps to members", _EV],
    [_SOCIETY, "produces", _SAREE, "material_culture", "Modern Era",
     "Society members weave GI-registered pure-zari Thirubuvanam sarees", _EV],
    [_SOCIETY, "located_in", _PLACE, "geography", "Modern Era",
     "The cooperative society and its showroom are based in Thirubuvanam", _EV],
    [_SOCIETY, "owns", _LOOM, "material_culture", "Modern Era",
     "Member households own their pit looms; the society holds design card chains", _EV],
    [_TEXT, "documents", _LORE, "textual", "Chola Era to Colonial Era",
     "Chola inscriptions on Kaikkolar, Saliyar and loom dues separate record from lore at Thirubuvanam", "Epigraphical Corpus"],
    [_TEXT, "documents", _PLACE, "textual", "Chola Era to Colonial Era",
     "The Kampaharesvara vimana-base inscription and later gazetteers document Thirubuvanam", "Epigraphical Corpus"],
    [_TEXT, "documents", _TERROIR, "textual", "Chola Era",
     "Temple endowments for parivattam and pattadai record Chola courtly demand for silk", "Epigraphical Corpus"],
    [_LOOM, "shapes", _SAREE, "material_culture", _ERA,
     "The jacquard harness figures the zari motifs and the heavy sley sets the cloth's density", _EV],
    [_PLACE, "associated_with", "place-tirubhuvanam-ancient-silk-weaving-and-zari-brocade-haven", "geography", _ERA,
     "Earlier overview node for the same weaving town", _EV],
    [_TEXT, "associated_with", "insc-tribhuvanam-kampaharesvara", "textual", "Chola Era",
     "The Kulottunga III foundation inscription of the Kampaharesvara temple", "Epigraphical Corpus"],
]


def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]


def main():
    print("=== Phase 1: Load Markdown Dossiers ===")
    for d in DOSSIERS:
        filepath = os.path.join(DOSSIER_DIR, category_dir(d["category"]), d["file"])
        with open(filepath, encoding="utf-8") as f:
            d["content"] = f.read()
        print(f"Loaded dossier: {filepath} ({len(d['content'].split())} words)")

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    print("=== Phase 2: Lore Nodes Upsert ===")
    for d in DOSSIERS:
        props = json.dumps({"category": d["category"], "canonical_file": d["file"],
                            "lat": 10.98, "lng": 79.43} if d["category"] == "place"
                           else {"category": d["category"], "canonical_file": d["file"]})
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
        source_ref = d["sources"][0] if d["sources"] else "Oral Tradition"
        cur.execute("DELETE FROM rag_chunks WHERE node_slug = %s", (slug,))
        text_en = title + ". " + d["summary_en"] + " " + d["content"][:800]
        emb_en = get_embedding(text_en)
        assert len(emb_en) == 1024, f"unexpected embedding dim {len(emb_en)}"
        cur.execute("""
            INSERT INTO rag_chunks (node_slug, shelf, language, title, content, source_ref, embedding)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (slug, d["category"], "en", title + " (Overview)", text_en, source_ref, emb_en))

        text_ta = d["summary_ta"] + " " + d["name_ta"]
        emb_ta = get_embedding(text_ta)
        assert len(emb_ta) == 1024, f"unexpected embedding dim {len(emb_ta)}"
        cur.execute("""
            INSERT INTO rag_chunks (node_slug, shelf, language, title, content, source_ref, embedding)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (slug, d["category"], "ta", d["name_ta"] + " (கண்ணோட்டம்)", text_ta, source_ref, emb_ta))
        print(f"Embedded 2 chunks for: {slug}")
    conn.commit()

    cur.close()
    conn.close()
    print("=== Harvester Complete! ===")


if __name__ == "__main__":
    main()
