#!/usr/bin/env python3
"""
Harvester: Batch 77 Corpus 3 - Ancient Tamil Dindigul Handmade Iron Lock (Poottu) Multi-Lever Tumbler
Mechanics, Hand-Filed Brass Keys & Case-Hardened Shackle Metallurgy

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


ORAL = "Oral Testimony of Dindigul Lock-Making Households"
GI = "Geographical Indications Registry: Dindigul Lock (registered 2019)"
GAZETTEER = "W. Francis, Madura District Gazetteer (1906) and Dindigul District Gazetteer"
NELSON = "J. H. Nelson, The Madura Country: A Manual (1868)"
METALLURGY = "Physical Metallurgy and Lock Mechanics Literature (carburising diffusion; lever-lock design)"

DOSSIERS = [
    {
        "slug": "technology-hand-forged-mild-steel-lock-casing-and-multi-lever-brass-tumbler-assembly",
        "category": "technology",
        "name_en": "Hand-Forged Mild-Steel Lock Casing & Multi-Lever Brass Tumbler Assembly (Dindigul Poottu)",
        "name_ta": "திண்டுக்கல் பூட்டு: கையால் அடித்த மென்னெஃகு பூட்டு உறை மற்றும் பல நாக்கு பித்தளைத் தடுப்புத் தகடு பொருத்தும் தொழில்நுட்பம்",
        "era": "Nayaka Era to Modern Era",
        "year_start": 1600,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Body and mechanism stage of the Dindigul lock: face plates and curved side walls of 1.5-4 mm mild-steel (earlier wrought iron) scribed from family achu templates, chisel-cut, hammered flat or around formers for mango and bell bodies, drilled and riveted cold; inside, a stack of two to twelve sheet-brass or phosphor-bronze levers on a common pivot pin, each with a filed gate at its own height, a belly lifted by the key bit and a flat spring, guarding the bolt stump so the bolt throws only when every gate aligns; better locks add false gates (poli vaasal), serrated slots, curtains, double throws and trick shutters against picking.",
        "summary_ta": "திண்டுக்கல் பூட்டின் உறை மற்றும் இயந்திரக் கட்டம்: குடும்ப அச்சு வார்ப்புருவில் குறித்து, உளியால் வெட்டி, பட்டறைக் கல்லில் அடித்து, மாங்காய் மற்றும் மணி வடிவ உடலுக்கு வளைத்து, துளையிட்டுக் குளிர் ஆணியடிக்கப்படும் 1.5 முதல் 4 மி.மீ. மென்னெஃகுத் தகடுகள்; உள்ளே பொது அச்சில் சுழலும் இரண்டு முதல் பன்னிரண்டு பித்தளை அல்லது பாஸ்பர் வெண்கல நாக்குகள், ஒவ்வொன்றிலும் தனி உயரத்தில் அரத்தால் தேய்த்த வாசல், சாவி தூக்கும் வயிறு, தட்டைச் சுருள்வில்; எல்லா வாசல்களும் ஒரே கோட்டில் வந்தால் மட்டுமே தாழ்ப்பாள் நகரும்; போலி வாசல்கள், பல் வெட்டிய துளைகள், மறைப்புத் தகடுகள் திருட்டுத் திறப்பைத் தடுக்கின்றன.",
        "sources": [ORAL, GI, METALLURGY],
    },
    {
        "slug": "technology-case-hardened-shackle-bending-and-hand-filed-warded-key-cutting",
        "category": "technology",
        "name_en": "Case-Hardened Shackle Bending & Hand-Filed Warded Key Cutting (Dindigul Poottu)",
        "name_ta": "திண்டுக்கல் பூட்டு: மேற்பரப்புக் கடினமாக்கிய கொண்டி வளைத்தல் மற்றும் கையால் அரம் தேய்த்த தடைவெட்டுத் திறவுகோல் செய்தல்",
        "era": "Nayaka Era to Modern Era",
        "year_start": 1600,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Shackle and key stage of the Dindigul lock: 5-12 mm cold-drawn mild-steel rod cut, heel and toe notches filed, bent into a parallel-legged U around a mandrel cold in the vise or red hot from the charcoal forge, then pack carburised in a sealed pot of charcoal with burnt leather, horn or bone at 850-950 C for hours and quenched in water or brine to give a saw-resistant martensite case over a tough core; keys (thiravukol, saavi) of brass bar with bow, round or pipe shank and bit, soot-blackened, scribed and cut with warding files and piercing saw into lever steps and ward slots, tried and filed until they turn, so each key fits only its own lock, with duplicate and master-keyed sets.",
        "summary_ta": "திண்டுக்கல் பூட்டின் கொண்டி மற்றும் சாவிக் கட்டம்: 5 முதல் 12 மி.மீ. மென்னெஃகுக் கம்பியை வெட்டி, குதி மற்றும் நுனிப் பள்ளங்களை அரத்தால் தேய்த்து, பிடியில் குளிராகவோ உலையில் சிவக்கக் காய்ச்சியோ இணைக் கால்கள் கொண்ட U வடிவில் வளைத்து, கரி, எரித்த தோல், கொம்பு, எலும்பு நிரம்பிய மூடிய பானையில் 850 முதல் 950 பாகையில் பல மணிநேரம் வைத்து நீரில் அமிழ்த்திக் கடினமாக்குதல்; பித்தளைக் கம்பியில் கைப்பிடி, குழல் மற்றும் பல்லுடன் செய்து, புகைக்கரி பூசி, அரமும் அறுப்பு ரம்பமும் கொண்டு படிகளும் தடைவெட்டுகளும் வெட்டி, தன் பூட்டில் மட்டுமே திரும்பும் வரை தேய்க்கப்படும் திறவுகோல்.",
        "sources": [ORAL, METALLURGY, GI],
    },
    {
        "slug": "artifact-dindigul-heavy-mankaatu-poottu-padlocks-and-hand-filed-brass-keys",
        "category": "artifact",
        "name_en": "Dindigul Heavy Mankaatu Poottu (Mango) Padlocks & Hand-Filed Brass Keys",
        "name_ta": "திண்டுக்கல் கனமான மாங்காய்ப் பூட்டுகள் மற்றும் கையால் தேய்த்த பித்தளைத் திறவுகோல்கள்",
        "era": "Nayaka Era to Modern Era",
        "year_start": 1600,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "The signature products of Dindigul, GI-registered in 2019: the mango-shaped maangaai (mankaatu) poottu padlock, from small box locks to 15-25 cm multi-kilogram temple strong-room locks, with hand-beaten mild-steel body, four to ten brass levers behind wards and a thick case-hardened shackle; alongside door locks, almirah locks, trick and puzzle locks with hidden keyholes, bell alarm locks, jail locks and two-keyhole temple bhandaram treasury locks enforcing joint custody, opened by long brass bit-stepped and ward-slotted hand-filed keys that fit no other lock and cannot be copied from standard blanks.",
        "summary_ta": "2019இல் புவிசார் குறியீடு பெற்ற திண்டுக்கல்லின் அடையாளப் பொருட்கள்: சிறு பெட்டிப் பூட்டு முதல் 15 முதல் 25 செ.மீ. உயரமும் பல கிலோ எடையும் கொண்ட கோயில் பண்டாரப் பூட்டு வரையிலான மாங்காய் வடிவப் பூட்டு, கையால் அடித்த மென்னெஃகு உடல், தடைகளுக்குப் பின் நான்கு முதல் பத்து பித்தளை நாக்குகள், தடித்த கடினமாக்கிய கொண்டி; கதவுப் பூட்டு, பீரோ பூட்டு, மறைவுத் துளை வித்தைப் பூட்டு, மணிப் பூட்டு, சிறைப் பூட்டு, இருவர் சேர்ந்தே திறக்கும் இரு சாவித்துளை கோயில் பண்டாரப் பூட்டு; வேறு எந்தப் பூட்டிலும் பொருந்தாத நீண்ட பித்தளைத் திறவுகோல்கள்.",
        "sources": [GI, ORAL, "Tamil Nadu Handicrafts Survey of Dindigul Locks"],
    },
    {
        "slug": "artifact-locksmith-bench-vises-curved-bastard-files-and-iron-piercing-saws",
        "category": "artifact",
        "name_en": "Locksmith Bench Vises, Curved Bastard Files & Iron Piercing Saws (Dindigul)",
        "name_ta": "திண்டுக்கல் பூட்டுத் தொழிலாளர் மேசைப் பிடி, வளைந்த கரடு அரங்கள் மற்றும் இரும்பு அறுப்பு ரம்பங்கள்",
        "era": "Nayaka Era to Modern Era",
        "year_start": 1600,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "The Dindigul locksmith's hand toolkit: a heavy hardwood bench with cast-iron parallel-jaw or long-legged leg vise (pidi) with brass jaw covers and a hand vise; files (aram) graded bastard, second cut and smooth in flat, half-round curved bastard, round rat-tail, square, triangular, warding and needle shapes, kept separately for brass and steel; a deep-frame piercing saw threaded through drilled holes for lever gates and keyhole escutcheons, and a hacksaw; bow drill, breast drill and brace; a charcoal ulai forge with bellows, anvil, cross-peen and ball-peen hammers, kurradu tongs, uli cold chisels, formers and mandrels; and inherited achu templates, gauge plates, scriber and dividers.",
        "summary_ta": "திண்டுக்கல் பூட்டுத் தொழிலாளியின் கைக்கருவிகள்: கனமான மர மேசை, பித்தளை மூடியுடன் வார்ப்பிரும்பு மேசைப் பிடி அல்லது நீண்ட கால் பிடி, கைப்பிடி; கரடு, இடைநிலை, மென்மை என வகைப்படுத்தப்பட்ட தட்டை, அரைவட்ட வளைந்த கரடு அரம், உருண்டை, சதுர, முக்கோண, தடைவெட்டு மற்றும் ஊசி அரங்கள்; நாக்கு வாசல்களும் சாவித்துளை அலங்காரங்களும் வெட்டும் ஆழ்சட்ட அறுப்பு ரம்பம், இரும்பு ரம்பம்; வில் துரப்பணம், கை துரப்பணம்; துருத்தியுடன் கரி உலை, பட்டறைக் கல், சுத்தியல்கள், குறடு, உளி; பரம்பரை அச்சு வார்ப்புருக்கள்.",
        "sources": [ORAL, "Tamil Nadu Handicrafts Survey of Dindigul Locks"],
    },
    {
        "slug": "concept-shear-line-combinatorial-keying-physics-and-case-hardened-interstitial-metallurgy",
        "category": "concept",
        "name_en": "Shear-Line Combinatorial Keying Physics & Case-Hardened Interstitial Metallurgy",
        "name_ta": "வெட்டுக்கோட்டுச் சேர்க்கைச் சாவி இயற்பியல் மற்றும் மேற்பரப்புக் கடினமாக்கலின் இடைநிலை கார்பன் உலோகவியல்",
        "era": "Nayaka Era to Modern Era",
        "year_start": 1600,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Science behind the Dindigul lock: the pin-tumbler shear line and its lever-lock equivalent, the gate line where every lever gate must meet the bolt stump; lever lift theta = h/r and gate clearance tolerance; theoretical combinations k to the power n (6 levers x 5 heights = 15,625; 10 x 6 = 60,466,176) reduced by maximum-adjacent-cut rules and multiplied by wards; why false gates trap a tensioned stump against picking; carbon as an interstitial solute in ferrite and austenite, quenched martensite hardness; pack carburising by CO and diffusion depth x = sqrt(Dt), case depth about 0.6 sqrt(hours) mm at 925 C, giving a hard skin over a tough low-carbon core; and why brass and phosphor bronze levers resist corrosion and galling on steel.",
        "summary_ta": "திண்டுக்கல் பூட்டின் அறிவியல்: முள் தடுப்புப் பூட்டின் வெட்டுக்கோடும், ஒவ்வொரு நாக்கு வாசலும் தாழ்ப்பாள் முளையைச் சந்திக்கும் நாக்குப் பூட்டின் வாசல் கோடும்; நாக்கு உயர்வு மற்றும் இடைவெளி அளவு; n நாக்குகளும் k உயரங்களும் கொண்டால் k இன் n அடுக்குச் சேர்க்கைகள்; போலி வாசல்கள் திருட்டுத் திறப்பைத் தடுக்கும் காரணம்; இரும்புப் படிக இடைவெளிகளில் கார்பன், மார்டென்சைட் கடினத்தன்மை; கார்பன் பரவல் ஆழம் நேரத்தின் வர்க்கமூலத்திற்கு விகிதம், கடின மேற்தோலும் உறுதியான உள்ளகமும்; பித்தளை நாக்குகள் துருப்பிடிக்காமை.",
        "sources": [METALLURGY, ORAL],
    },
    {
        "slug": "concept-dindigul-rock-fort-garrison-security-iron-ore-and-temple-treasury-terroir",
        "category": "concept",
        "name_en": "Dindigul Rock Fort Garrison Security, Iron Supply & Temple Treasury Terroir",
        "name_ta": "திண்டுக்கல் மலைக்கோட்டைப் படைக்காவல் பாதுகாப்பு, இரும்பு வளம் மற்றும் கோயில் பண்டாரச் சூழல்",
        "era": "Iron Age to Modern Era",
        "year_start": -500,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Why Dindigul became a lock town: the thindu-kal pillow rock on the pass linking Madurai, Tiruchirappalli, Kongu and the Palani hills in Mullai country grading into Kodaganar Marutham fields; the Malaikottai fort of the Madurai Nayaks (c. 1605), Hyder Ali's faujdari and Tipu's stronghold, ceded to the Company in 1792, whose magazines, granaries and pay chests needed iron hardware and locks; a regional iron heritage from Iron Age Porunthal and Kodumanal crucible steel to later bar and rolled mild steel bought from merchants; the treasuries and undiyal boxes of Palani, Madurai, Abirami Amman and Kottai Mariamman temples demanding joint-custody padlocks; a market town of merchants' godowns; and a dry climate kind to iron.",
        "summary_ta": "திண்டுக்கல் பூட்டு நகரமான காரணங்கள்: மதுரை, திருச்சி, கொங்கு, பழனி மலைகளை இணைக்கும் வழியில் திண்டு போன்ற பாறை; முல்லை நிலம் குடகனாறு மருத வயல்களுடன் கலக்கும் இடம்; மதுரை நாயக்கர் கட்டிய மலைக்கோட்டை, ஹைதர் அலி, திப்பு, 1792இல் கம்பெனி; வெடிமருந்துக் கிடங்குகள், களஞ்சியங்கள், பணப்பெட்டிகளுக்குப் பூட்டுத் தேவை; பொருந்தல், கொடுமணல் முதல் இரும்புப் பாரம்பரியம்; பழனி, மதுரை, அபிராமி அம்மன், கோட்டை மாரியம்மன் கோயில் பண்டாரங்களும் உண்டியல்களும்; வணிகக் கிடங்குகள்; வறண்ட காலநிலை.",
        "sources": [GAZETTEER, NELSON, "Porunthal Excavation Reports (K. Rajan)"],
    },
    {
        "slug": "concept-poligar-armory-smiths-and-traditional-sankaralingam-locksmith-lineage-lore",
        "category": "concept",
        "name_en": "Poligar Armoury Smiths & the Traditional Sankaralingam Achari Locksmith Lineage Lore",
        "name_ta": "பாளையக்காரர் படைக்கலக் கொல்லர்கள் மற்றும் சங்கரலிங்க ஆசாரி பூட்டுத் தொழில் பரம்பரை மரபுக் கதைகள்",
        "era": "Nayaka Era to Modern Era",
        "year_start": 1550,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Origin lore of the Dindigul lock: the five Vishwakarma (Kammalar) crafts of kollar blacksmith, thattar, kannar brazier, thachar and kal thachar with the Achari title, lock-making joining iron forging and brass fitting; the palayakarar (poligar) system of the Madurai Nayaks with Dindigul palayams such as Virupakshi, Ayakudi and Kannivadi whose forts kept weapon- and hardware-smiths; Gopala Nayak of Virupakshi and the Dindigul League of 1799-1801; oral tradition that fort and poligar armoury smiths turned to locks and safes after the Polygar Wars; and the remembered master lineage of Sankaralingam Achari, keeper of mango-lock and trick-lock achu templates and teacher of apprentices, treated as unverified lineage tradition.",
        "summary_ta": "திண்டுக்கல் பூட்டின் தோற்ற மரபுக் கதைகள்: கொல்லர், தட்டார், கன்னார், தச்சர், கல் தச்சர் என்ற விஸ்வகர்ம ஐந்தொழில்களும் ஆசாரி பட்டமும்; இரும்பு அடித்தலும் பித்தளை பொருத்தலும் இணையும் பூட்டுத் தொழில்; மதுரை நாயக்கர் பாளையக்காரர் முறை, விருப்பாட்சி, ஆயக்குடி, கன்னிவாடி பாளையங்கள்; விருப்பாட்சி கோபால நாயக்கரும் 1799 முதல் 1801 திண்டுக்கல் கூட்டணியும்; பாளையப் போர்களுக்குப் பின் படைக்கலக் கொல்லர்கள் பூட்டு, இரும்புப் பெட்டி செய்யத் திரும்பிய வாய்மொழி மரபு; மாங்காய்ப் பூட்டு மற்றும் வித்தைப் பூட்டு அச்சுகளைக் காத்த சங்கரலிங்க ஆசாரி பரம்பரை.",
        "sources": [ORAL, NELSON, "Mackenzie Manuscripts: Palayam Kaifiyats"],
    },
    {
        "slug": "institution-dindigul-traditional-lock-workers-guilds-and-iron-hardware-mandis",
        "category": "institution",
        "name_en": "Dindigul Traditional Lock Workers' Guilds, Co-operatives & Iron Hardware Mandis",
        "name_ta": "திண்டுக்கல் பாரம்பரியப் பூட்டுத் தொழிலாளர் சங்கங்கள், கூட்டுறவுச் சங்கம் மற்றும் இரும்புப் பொருள் சந்தைகள்",
        "era": "Colonial Era to Modern Era",
        "year_start": 1800,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "How the Dindigul lock trade is organised: household workshops of a master smith with sons and helpers at two or three vises, dividing plate forging, lever making, key fitting and finishing, apprentices advancing over years to trusted key fitting; guild functions carried by Vishwakarma lineage networks, master-apprentice lines, street clusters sharing forges and workers' associations bargaining piece rates; a mid-20th-century lock workers' industrial co-operative society buying mild steel and brass in bulk, taking orders from jails, banks, temples and HR&CE and applying for the 2019 GI; the iron and hardware bazaar of steel, brass, file, rivet and charcoal dealers; traders' putting-out system; and competition from Aligarh machine-made locks.",
        "summary_ta": "திண்டுக்கல் பூட்டுத் தொழிலின் அமைப்பு: மகன்களும் உதவியாளர்களும் இரண்டு மூன்று பிடிகளில் வேலை செய்யும் குடும்பப் பட்டறைகள், தகடு அடித்தல், நாக்கு செய்தல், சாவி பொருத்துதல் எனப் பிரிவு; விஸ்வகர்ம பரம்பரை வலைகள், குரு சீடர் வரிசைகள், தெருக் கூட்டங்கள், தொழிலாளர் சங்கங்கள்; மென்னெஃகும் பித்தளையும் மொத்தமாக வாங்கிச் சிறை, வங்கி, கோயில், அறநிலையத் துறை ஆணைகளைப் பெற்று 2019 புவிசார் குறியீட்டுக்கு விண்ணப்பித்த பூட்டுத் தொழிலாளர் தொழில் கூட்டுறவுச் சங்கம்; இரும்பு, பித்தளை, அரம், ஆணி, கரி வணிகர்களின் சந்தை; அலிகார் இயந்திரப் பூட்டுப் போட்டி.",
        "sources": [ORAL, GI, GAZETTEER],
    },
    {
        "slug": "place-dindigul-ancient-pandya-locksmith-haven",
        "category": "place",
        "name_en": "Dindigul: Ancient Pandya Country Locksmith Haven of the Rock Fort",
        "name_ta": "திண்டுக்கல்: மலைக்கோட்டையின் பழம்பெரும் பாண்டிய நாட்டுப் பூட்டுத் தொழில் நகரம்",
        "era": "Iron Age to Modern Era",
        "year_start": -500,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Dindigul (lat 10.3600, lng 77.9700), headquarters of Dindigul district (formed 1985 from Madurai), Tamil Nadu, between Madurai and Tiruchirappalli at the foot of the granitic thindu-kal rock crowned by the Malaikottai Rock Fort, in old Pandya country of Mullai scrub grading into Marutham fields of the Kodaganar basin, between the Sirumalai and Palani hills; home of Abirami Amman and Kottai Mariamman temples, near Palani and the Iron Age site of Porunthal; held by the Madurai Nayaks, Hyder Ali and Tipu, ceded in 1792; and famed across South India for hand-made GI-registered locks, the mango-shaped maangaai poottu, besides tanning, cheroots and spinning.",
        "summary_ta": "திண்டுக்கல் (அட்சரேகை 10.3600, தீர்க்கரேகை 77.9700), 1985இல் மதுரையிலிருந்து பிரிக்கப்பட்ட திண்டுக்கல் மாவட்டத் தலைநகரம்; மதுரைக்கும் திருச்சிக்கும் இடையே மலைக்கோட்டை கொண்ட திண்டுப் பாறையின் அடிவாரத்தில், சிறுமலைக்கும் பழனி மலைகளுக்கும் இடையே குடகனாறு படுகையில் முல்லை மருதத்துடன் கலக்கும் பழைய பாண்டிய நாடு; அபிராமி அம்மன், கோட்டை மாரியம்மன் கோயில்கள்; மதுரை நாயக்கர், ஹைதர் அலி, திப்பு, 1792இல் கம்பெனி; புவிசார் குறியீடு பெற்ற கைவினை மாங்காய்ப் பூட்டுகளுக்குத் தென்னிந்தியா முழுதும் புகழ்பெற்றது.",
        "sources": [GAZETTEER, NELSON, GI],
    },
    {
        "slug": "text-epigraphical-and-colonial-military-records-on-dindigul-fort-armories-and-iron-safes",
        "category": "text",
        "name_en": "Epigraphical & Colonial Military Records on Dindigul Fort, Armouries and Iron Safes",
        "name_ta": "திண்டுக்கல் கோட்டை, படைக்கலக் கொட்டில்கள் மற்றும் இரும்புப் பெட்டகங்கள் குறித்த கல்வெட்டு மற்றும் காலனிய இராணுவ ஆவணங்கள்",
        "era": "Pandya Era to Modern Era",
        "year_start": 900,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Source survey for Dindigul locks: Pandya-to-Nayaka temple inscriptions in South Indian Inscriptions and epigraphy reports on the bhandaram and sribhandaram treasuries, srikaryam officials and joint checking of jewels, which show the need for secure custody but describe no lock mechanisms or makers; Mackenzie Manuscripts and palayam kaifiyats on the Rock Fort; Madras Military Consultations, Board of Revenue and ordnance returns on the 1792 garrison and the 1799-1801 Dindigul League, which do not name local lock suppliers; Nelson's Madura Country Manual (1868) and Francis's Madura District Gazetteer (1906) with later gazetteers on tobacco, tanneries, metal industries, lock-making and iron safes and strong boxes; and the 2019 GI Registry records.",
        "summary_ta": "திண்டுக்கல் பூட்டுகளுக்கான மூல ஆவண ஆய்வு: பாண்டியர் முதல் நாயக்கர் வரையிலான கோயில் கல்வெட்டுகளில் பண்டாரம், ஸ்ரீபண்டாரம், ஸ்ரீகாரியம் அலுவலர்கள், அணிகலன்களைக் கூட்டாகச் சரிபார்த்தல்; மெக்கன்சி கையெழுத்துப் பிரதிகளும் பாளையக் கைபீதுகளும்; சென்னை இராணுவ ஆலோசனைகள், வருவாய் வாரிய ஆவணங்கள், 1792 படைக்காவல், 1799 முதல் 1801 திண்டுக்கல் கூட்டணி; நெல்சனின் மதுரை நாட்டுக் கையேடு (1868), பிரான்சிஸின் மதுரை மாவட்ட அரசிதழ் (1906) மற்றும் பின்னைய அரசிதழ்களில் பூட்டுத் தொழில், இரும்புப் பெட்டகங்கள்; 2019 புவிசார் குறியீட்டுப் பதிவேடு.",
        "sources": [GAZETTEER, NELSON, "South Indian Inscriptions and Annual Reports on Indian Epigraphy", "Madras Military Consultations"],
    },
]

T_CASE = "technology-hand-forged-mild-steel-lock-casing-and-multi-lever-brass-tumbler-assembly"
T_KEY = "technology-case-hardened-shackle-bending-and-hand-filed-warded-key-cutting"
A_LOCK = "artifact-dindigul-heavy-mankaatu-poottu-padlocks-and-hand-filed-brass-keys"
A_TOOLS = "artifact-locksmith-bench-vises-curved-bastard-files-and-iron-piercing-saws"
C_SCI = "concept-shear-line-combinatorial-keying-physics-and-case-hardened-interstitial-metallurgy"
C_TERROIR = "concept-dindigul-rock-fort-garrison-security-iron-ore-and-temple-treasury-terroir"
C_LORE = "concept-poligar-armory-smiths-and-traditional-sankaralingam-locksmith-lineage-lore"
I_GUILD = "institution-dindigul-traditional-lock-workers-guilds-and-iron-hardware-mandis"
P_DGL = "place-dindigul-ancient-pandya-locksmith-haven"
X_REC = "text-epigraphical-and-colonial-military-records-on-dindigul-fort-armories-and-iron-safes"

EDGES = [
    [T_CASE, "precedes", T_KEY,
     "The lever pack fixes the gate heights to which the key is filed and the bolt the shackle engages"],
    [T_CASE, "produces", A_LOCK, "Hand-beaten casings and brass lever packs form the body of every Dindigul padlock"],
    [T_KEY, "produces", A_LOCK, "Case-hardened shackles and hand-filed keys complete the padlock as a matched pair"],
    [T_CASE, "uses", A_TOOLS, "Plates are cut, beaten and riveted and levers sawn and filed at the vise"],
    [T_KEY, "uses", A_TOOLS, "Shackles are bent in the vise and forge; keys are cut with warding files and piercing saw"],
    [C_SCI, "explains", T_CASE, "Gate-line alignment, k^n combinations and false gates explain lever-lock security"],
    [C_SCI, "explains", T_KEY, "Interstitial carbon diffusion and martensite quenching explain the hard-skinned shackle"],
    [C_TERROIR, "shapes", A_LOCK, "Fort garrisons, temple treasuries and merchants created demand for heavy padlocks"],
    [C_TERROIR, "located_in", P_DGL, "The Rock Fort, Kodaganar basin and temple country form Dindigul's setting"],
    [C_LORE, "contextualizes", I_GUILD, "Armoury-smith origins and the Sankaralingam Achari lineage frame workshop identity"],
    [I_GUILD, "practices", T_CASE, "Household workshops forge casings and fit lever packs"],
    [I_GUILD, "practices", T_KEY, "Key fitting is the most trusted stage of workshop apprenticeship"],
    [I_GUILD, "trades", A_LOCK, "The co-operative society and traders sell Dindigul locks across South India"],
    [I_GUILD, "located_in", P_DGL, "Lock workshops, the co-operative and the hardware bazaar stand in Dindigul town"],
    [A_LOCK, "located_in", P_DGL, "The GI-registered Dindigul lock is made in the Dindigul area"],
    [X_REC, "informs", C_TERROIR, "Inscriptions, Company records and gazetteers document fort, treasuries and trade"],
    [X_REC, "informs", C_LORE, "The records show the limits of documentation for the armoury-smith origin lore"],
    [X_REC, "mentions", P_DGL, "Nelson's manual and Francis's gazetteer describe Dindigul fort and industries"],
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
                            "lat": 10.3600, "lng": 77.9700,
                            "location": "place-dindigul-ancient-pandya-locksmith-haven",
                            "batch": "batch77-corpus3"})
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
