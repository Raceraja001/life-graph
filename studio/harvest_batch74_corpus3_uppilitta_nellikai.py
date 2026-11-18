#!/usr/bin/env python3
"""
Harvester: Batch 74 Corpus 3 - Ancient Tamil Whole Gooseberry Brine Pickling Uppilitta Nellikai & Ceramic Jar Sun-Maturation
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
        "slug": "technology-whole-amla-blanching-rock-salt-brine-immersion-and-jaadi-anaerobic-curing",
        "file": "technology-whole-amla-blanching-rock-salt-brine-immersion-and-jaadi-anaerobic-curing.md",
        "category": "technology",
        "name_en": "Whole Amla Micro-Pricking, Rock-Salt Saturated Brine Immersion & Glazed Jaadi Anaerobic Pickling",
        "name_ta": "முழு நெல்லிக்காய் நுண் துளையிடல், கல் உப்புச் செறிவூட்டிய உவர்நீர் ஊறவைப்பு மற்றும் சீனாச் சாடி பதப்படுத்தல் முறை",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Whole-fruit salt-pickling craft of the Sedapatti red loam valleys below the Nagamalai and Saptur ridges in Madurai district, which holds the native high-acid nellikai whole, round and unbroken for a full year on nothing but rock salt, saturated brine and a sealed glazed jaadi, with no honey, no sugar, no syrup, no candying, no vinegar and no sun-drying anywhere in the curing stage: sorting hard greenish-yellow six-ribbed fruit of one thumb size, scalding it in a sixty-count blanch of rolling water until the surface wax crazes and the ribs go glassy, quenching it at once in cold well water so the flesh stays crisp and never cooks, pricking every cooled berry three dozen times with a palmyra-thorn comb (panai mulli sattuvam) so capillary channels run clean down to the stone, bedding the pricked fruit in alternating layers of coarse kal uppu inside a brine-seasoned high-fire glazed uppu jaadi, flooding it with a saturated twenty-two percent brine boiled, cooled and strained until a test berry floats shoulder-high, pinning every fruit below the brine line with a scalded granite press stone (kal eedu), and tying the neck shut under doubled muslin and an earthen plate so the crock cures anaerobically through forty days of Chithirai and Vaikasi as uppilitta nellikai, its liquor darkening as gallotannin leaches out and its pH falling to about 3.4 under wild Lactobacillus.",
        "summary_ta": "மதுரை மாவட்டத்தின் நாகமலை மற்றும் சாப்டூர் மேடுகளுக்குக் கீழே அமைந்த சேடபட்டி செம்மண் பள்ளத்தாக்குகளின் முழுக்காய் உப்புப் பதப்படுத்தும் கைவினை: தேன், சர்க்கரை, பாகு, புளித்த காடி எதுவுமின்றி கல் உப்பு, செறிவூட்டிய உவர்நீர் மற்றும் மூடிய பீங்கான் சாடி மூன்றை மட்டுமே கொண்டு நாட்டு அமில நெல்லிக்காயை ஓராண்டு முழுமையாகக் காக்கும் முறை. கட்டியான பசும்மஞ்சள் ஆறு வரிக் காய்களைத் தரம் பிரித்து, கொதிநீரில் அறுபது எண்ணிக்கை அளவு சுரண்டி, உடனே கிணற்று நீரில் ஆற்றி, பனை முள்ளுச் சட்டுவத்தால் ஒவ்வொரு காயையும் முப்பது முறை நுண் துளையிட்டு, உப்பில் ஊறிப் பழகிய சாடியில் கல் உப்பு அடுக்குகளுடன் அடுக்கி, இருபத்திரண்டு விழுக்காடு செறிவுள்ள உவர்நீரை ஊற்றி, சுடுநீரில் கழுவிய கல் எடை வைத்து அழுத்தி, இரட்டை மல் துணியும் மண் தட்டும் கொண்டு வாயைக் கட்டி, சித்திரை-வைகாசி நாற்பது நாள் காற்றில்லாமல் ஊறவைத்து உப்பிலிட்ட நெல்லிக்காயாக முதிர்விக்கும் தொழில்நுட்பம். டானின் கரைவதால் உவர்நீர் கருக்கும், லாக்டோபேசில்லஸ் நொதிப்பால் அமிலத்தன்மை 3.4 ஆகத் தாழும்.",
        "sources": [
            "Siddha Pathartha Guna Chintamani on Uppilitta Nellikai and Uvar Kalpa",
            "Tamil Nadu Culinary Heritage Documentation Project, Whole-Fruit Oorugai and Jaadi Curing",
            "Oral Testimony of Sedapatti and Usilampatti Salt-Curing Households"
        ],
        "content": "# Whole Amla Micro-Pricking, Rock-Salt Saturated Brine Immersion & Glazed Jaadi Anaerobic Pickling\n\nIn the red loam valleys of **Sedapatti**, below the **Nagamalai** and **Saptur** ridges of Madurai district, the native gooseberry (**நெல்லிக்காய்**, *nellikai*) is neither candied in honey nor stone-ground into a relish. It is kept **whole, round and unbroken** for a full year as **உப்பிலிட்ட நெல்லிக்காய்** (*uppilitta nellikai*) on nothing but **coarse rock salt** (கல் உப்பு, *kal uppu*), **saturated brine** (உவர்நீர், *uvar neer*) and a **sealed high-fire glazed jaadi**. There is no sugar, no honey, no syrup, no jaggery, no vinegar, no candying and no sun-drying at any point in the curing stage. The craft runs in five fixed moves.\n\n### 1. Thiratthal - sorting to one thumb size\n\nOnly hard, heavy, greenish-yellow fruit with six clean vertical ribs and no bruise or borer hole is taken, and a batch is graded to a single thumb size so that brine penetrates every berry at the same rate. A soft or over-ripe fruit is set aside for the kitchen, because one pulpy berry will cloud a whole jaadi.\n\n### 2. Suralthal - the sixty-count blanch\n\nThe graded fruit is lowered in a wicker scoop into rolling water and held for a slow count of sixty, no longer, until the glossy surface wax crazes into a fine net and the ribs turn briefly glassy. It is then **quenched at once in cold well water**. This is a scald, not a cooking: the blanch kills surface yeasts and the wax bloom that would shed brine, while the quench locks the flesh crisp. Fruit boiled past the count goes mealy and collapses in the crock by the second week.\n\n### 3. Thulai idudhal - pricking with the palmyra-thorn comb\n\nEach cooled berry is rolled under a **பனை முள்ளுச் சட்டுவம்** (*panai mulli sattuvam*), a flat wooden paddle studded with palmyra thorns, until roughly three dozen capillary channels run from skin to stone. The pricking is the hinge of the whole craft: unpricked fruit cures only at the skin and rots at the core, while cut or quartered fruit falls apart and is no longer uppilitta nellikai at all. No iron needle, awl or blade is ever used, because gooseberry gallotannin strikes an inky blue-black on contact with ferric iron.\n\n### 4. Adukkudhal - layering into the seasoned jaadi\n\nA new **உப்புச் சாடி** (*uppu jaadi*) is first seasoned for a week with plain brine and scoured out, never soaped. The pricked fruit is then bedded in alternating layers with coarse rock salt, about one part salt to five parts fruit by weight, and flooded with a **saturated twenty-two percent brine** that has been boiled, skimmed, cooled overnight and strained through muslin. The brine is judged ready when a test berry floats shoulder-high rather than sinking. Every fruit is pinned a full handspan below the brine line by a scalded **கல் எடை** (*kal eedu*) granite press stone resting on a palmyra-stalk cross.\n\n### 5. Pathappaduthal - forty days of anaerobic cure\n\nThe neck is closed with a doubled **மல் துணி** (*mull thuni*) muslin tie and an inverted earthen plate, set in the darkest corner of the house, and left undisturbed through forty days of **Chithirai and Vaikasi** heat. Nothing is stirred and the stone is never lifted. Over those weeks the liquor turns from clear to a deep tea-brown as hydrolysable gallotannin leaches out of the pricked flesh, the astringency (**துவர்ப்பு**, *thuvarppu*) moves from fruit to brine, and wild **Lactobacillus plantarum** and **L. brevis** riding in on the fruit skin drive the pH down from about 5.6 to 3.4. The fruit shrinks, firms and goes faintly translucent. On the fortieth day the household lifts the stone, and the jaadi either smells cleanly sour-salt, in which case it is set for the year, or smells yeasty, in which case the whole crock is poured away.\n"
    },
    {
        "slug": "technology-aerobic-solar-drying-and-wild-mustard-fenugreek-brine-tempering",
        "file": "technology-aerobic-solar-drying-and-wild-mustard-fenugreek-brine-tempering.md",
        "category": "technology",
        "name_en": "Brined Whole Amla Solar-Deck Glazing, Roasted Mustard-Fenugreek Dusting & Gingelly Sealing",
        "name_ta": "ஊறிய முழு நெல்லி வெயில் உலர்த்தல், வறுத்த கடுகு-வெந்தயப் பொடி தூவல் மற்றும் நல்லெண்ணெய் காப்புத் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Second-stage finishing craft of the Sedapatti salt-curing households, which takes the forty-day cured whole uppilitta nellikai out of the jaadi and converts it into the two keeping grades of the valley without sugar, honey or syrup: ladling the cured berries onto the open granite roof deck (kal thalam) of the house in a single layer at mid-morning, baking them through three or four alternating veyil cycles in which the fruit glazes in the high Sedapatti solar glare by day and is dunked back into its own mother brine (thaai uvar neer) at dusk, so that each cycle draws another film of liquor to the surface and dries it there until the skin wrinkles into fine longitudinal pleats and the flesh goes translucent honey-gold without ever being candied, then dry-roasting coarse kadugu mustard and vendhayam fenugreek on a clay kal chatti until the mustard pops and the fenugreek darkens to coffee-brown, pounding them with vara milagai and perungayam into a gritty temper dust, rolling the glazed berries in that dust, repacking them into a smaller jaadi under the reduced and strained mother brine, and floating a finger-thick cap of raw uncooked nallennai gingelly oil on the surface as the seal so that the spiced nelli oorugai matures a further three months in the dark without a single drop of water, vinegar or fried tempering ever entering the jar.",
        "summary_ta": "சேடபட்டி உப்புப் பதப்படுத்தும் குடும்பங்களின் இரண்டாம் நிலை முடிவுறுத் தொழில்: நாற்பது நாள் ஊறிய முழு உப்பிலிட்ட நெல்லிக்காயைச் சாடியிலிருந்து எடுத்து, சர்க்கரையோ தேனோ பாகோ இன்றி இரு வகைப் பதப்பொருளாக மாற்றும் முறை. காலை வெயிலில் வீட்டு மாடியின் கல் தளத்தில் ஒரு அடுக்காகப் பரப்பி, பகலில் தீவிர வெயிலில் பொசுக்கி, மாலையில் அதே தாய் உவர்நீரில் திரும்ப மூழ்த்தி, மூன்று-நான்கு முறை இந்த வெயில்-உவர்நீர் சுழற்சியைச் செய்து, தோல் நுண் சுருக்கங்களாகச் சுருங்கி சதை ஒளிபுகும் தேன் நிறமாகும் வரை முதிர்விப்பது. பின்னர் கல் சட்டியில் கடுகு வெடிக்கும் வரையும் வெந்தயம் கபில நிறமாகும் வரையும் வறுத்து, வர மிளகாய் பெருங்காயத்துடன் இடித்த சொரசொரப்பான பொடியில் காய்களைப் புரட்டி, சிறிய சாடியில் வற்றிய தாய் உவர்நீருடன் அடுக்கி, மேலே விரல் கனம் பச்சை நல்லெண்ணெயைக் காப்பாக மிதக்கவிட்டு மூன்று மாதம் இருட்டில் முதிர்விக்கும் தொழில்நுட்பம். தண்ணீர், காடி, தாளிப்பு எதுவும் ஜாடிக்குள் நுழைவதில்லை.",
        "sources": [
            "Tamil Nadu Culinary Heritage Documentation Project, Solar Maturation of Brined Whole Fruit",
            "Siddha Pathartha Guna Chintamani on Uvar Nelli and Kadugu Vendhaya Choornam",
            "Oral Testimony of Sedapatti Terrace Deck Oorugai Makers"
        ],
        "content": "# Brined Whole Amla Solar-Deck Glazing, Roasted Mustard-Fenugreek Dusting & Gingelly Sealing\n\nThe forty-day cure in the **uppu jaadi** makes the fruit keep. What makes it *eatable* is the second stage, carried out on the flat **கல் தளம்** (*kal thalam*) granite roof deck of the Sedapatti house. This stage is a **glazing**, not a drying to a flake: the whole berry must come off the deck still plump, wrinkled and translucent, never brittle. Nothing sweet enters here either. There is no sugar, no honey, no jaggery syrup, no candying pan.\n\n### 1. Veyil-uvar neer cycling on the stone deck\n\nThe cured berries are lifted out of the mother brine with a palmyra ladle and spread **one layer deep** on the swept stone deck at mid-morning, never on a cloth and never stacked. They bake through the hard Sedapatti glare until the surface goes matt and tight, and at dusk the whole tray is **dunked straight back into its own மல்கிய தாய் உவர்நீர்** (*thaai uvar neer*, mother brine) overnight. This is repeated three or four times. Each cycle wicks another film of salt liquor to the skin and dries it there, so the fruit builds a glassy cured rind from the outside in, the skin pleating into fine longitudinal wrinkles and the flesh clearing to a translucent honey-gold. The test is a thumb press: the berry must dent and spring back. A berry that cracks has had one cycle too many and is set aside for pounding into salt cakes.\n\n### 2. Kadugu-vendhaya varuval, the roasted temper dust\n\nOn a thick clay **கல் சட்டி** (*kal chatti*) reserved for dry work, coarse **கடுகு** (*kadugu*, mustard) is roasted until it pops and throws its sharp oil, and **வெந்தயம்** (*vendhayam*, fenugreek) is roasted separately and slowly until it darkens to coffee-brown, no further, because a burnt fenugreek turns the whole jar bitter. They are pounded with **வர மிளகாய்** (*vara milagai*, sun-dried chilli) and a lump of **பெருங்காயம்** (*perungayam*, asafoetida) into a deliberately gritty dust, never a fine flour. The mustard gives the pungency and its own antimicrobial oil, the fenugreek gives the slick mucilage that makes the brine cling to the fruit, and the asafoetida settles the gas.\n\n### 3. Puratthal and the gingelly cap\n\nThe glazed berries are rolled in the temper dust by hand in a wide bronze pan, repacked into a smaller jaadi, and covered with the **reduced mother brine**, which has been strained and simmered down to about two-thirds. Then comes the seal that defines the craft: a **finger-thick float of raw, uncooked நல்லெண்ணெய்** (*nallennai*, gingelly oil) poured on the surface. The oil is never heated and nothing is ever fried into it, because a tempering fried in oil carries water and burnt solids that will mould the jar by the second month. The oil cap excludes air from the brine surface, and a muslin tie and earthen plate go back over the neck.\n\n### 4. Three months of dark maturation\n\nThe jar then sits three months in the dark before the household will open it for the table. Over that time the roasted spice fractions migrate into the brine, the brine darkens further to near-black, and the raw edge of the salt rounds out. The valley holds two finished grades off this one line: the plain **sun-glazed salt nelli** eaten as it comes, and the **spiced nelli oorugai** matured under the oil cap. The keeping agents are stated flatly by every household as **உப்பு, வெயில், எண்ணெய்** (salt, sun, oil) and never sugar, smoke or a buried pot.\n"
    },
    {
        "slug": "artifact-translucent-wrinkled-whole-salted-amla-berries-and-aged-spiced-nelli-oorugai",
        "file": "artifact-translucent-wrinkled-whole-salted-amla-berries-and-aged-spiced-nelli-oorugai.md",
        "category": "artifact",
        "name_en": "Translucent Golden Whole Salted Nellikai Spheres, Dark Aged Brine Syrups & Spiced Pickles",
        "name_ta": "ஒளிபுகும் சுருங்கிய முழு உப்பு நெல்லிக்காய்கள், முதிர்ந்த கார ஊறுகாய் திரவங்கள் மற்றும் ஊறுகாய்ப் பதார்த்தங்கள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "The finished eaten products of the Sedapatti whole-fruit brine craft, one fruit kept round and intact in four grades with not a sweet or a confection among them: the plain uppilitta nellikai itself, a wrinkled thumb-sized sphere of translucent honey-gold flesh still showing its six ribs and its pricking pinholes, firm enough to dent and spring back under the thumb, eaten whole with hot rice and gingelly oil at noon or sucked down to the stone by a field hand at the end of a row; the darker spiced nelli oorugai matured three months under a raw gingelly oil cap in roasted mustard-fenugreek temper dust, served by the single berry beside curd rice and kanji; the thick near-black aged brine liquor (uppu neer kasayam) drawn off the bottom of an old jaadi, a salt-sour tannin syrup with no sugar in it at all, spooned into warm water for a thirsty worker, used to sour a rasam when tamarind is short and given by the half-spoon for bleeding gums and a flat appetite; and the hard pounded nelli uppu kal cakes of cracked cured fruit, rock salt and pepper broken off and sucked on a long cart haul, so that the whole berry is the dish, the brine is the medicine and the cake is the road ration.",
        "summary_ta": "சேடபட்டி முழுக்காய் உவர்நீர்க் கைவினையின் முடிந்த உண்பொருட்கள் - ஒரே கனி நான்கு பதங்களில், இனிப்போ பாகுப் பதார்த்தமோ ஒன்றுமில்லை. முதலாவது உப்பிலிட்ட நெல்லிக்காயே: ஆறு வரிகளும் துளைக் குறிகளும் தெரியும், ஒளிபுகும் தேன் நிற சதையுடைய சுருங்கிய கட்டைவிரல் அளவு உருண்டை; கட்டைவிரலால் அழுத்தினால் குழிந்து மீளும் திண்மை; மதிய சாதத்துடன் நல்லெண்ணெய் விட்டு முழுதாக உண்ணப்படுவது. இரண்டாவது மூன்று மாதம் நல்லெண்ணெய்க் காப்பின் கீழ் வறுத்த கடுகு-வெந்தயப் பொடியில் முதிர்ந்த கார நெல்லி ஊறுகாய். மூன்றாவது பழைய சாடியின் அடியில் தேங்கும் கரிய முதிர் உவர்நீர்க் கஷாயம் - சர்க்கரையே இல்லாத உப்புப் புளிப்புத் திரவம், வெந்நீரில் கலந்து தாகத்திற்கும், புளி இல்லாத நாளில் ரசம் புளிக்கவும், பல் ஈறு இரத்தம் வடிதலுக்கும் அரை கரண்டி மருந்தாகவும் தரப்படுவது. நான்காவது வெடித்த காய், கல் உப்பு, மிளகு இடித்த கெட்டியான நெல்லி உப்புக் கட்டி - நெடுந்தூர வண்டிப் பயணத்தில் உறிஞ்சப்படும் பயண உணவு.",
        "sources": [
            "Tamil Nadu Culinary Heritage Documentation Project, Whole-Fruit Oorugai Product Grades",
            "Siddha Pathartha Guna Chintamani on Uvar Nelli Kasayam",
            "Oral Testimony of Sedapatti and Thirumangalam Households"
        ],
        "content": "# Translucent Golden Whole Salted Nellikai Spheres, Dark Aged Brine Syrups & Spiced Pickles\n\nThe Sedapatti craft produces **four grades off one fruit**, and the defining fact about all four is that the gooseberry stays **whole and round**. Nothing here is ground, nothing is shredded to a flake, and nothing is sweetened.\n\n### 1. Uppilitta nellikai, the plain salt-cured whole berry\n\nThe staple grade. A thumb-sized sphere, shrunk perhaps a third from its green weight, skin pleated into fine longitudinal wrinkles but still carrying its **six vertical ribs** and the faint stipple of the palmyra-thorn **pricking pinholes**. Held up to the light the flesh is a clear translucent honey-gold around the pale six-angled stone. It dents under the thumb and springs back; a berry that stays dented has gone over. It tastes salt first, then a clean sharp sour, then a long slow astringency that fades because most of the tannin has gone into the brine. It is eaten **whole**, one or two berries mounded beside hot rice with a spoon of raw gingelly oil at noon, or taken out of the jar in the field and sucked down to the stone at the end of a row.\n\n### 2. Spiced nelli oorugai\n\nThe same berry after solar-deck glazing, a rolling in roasted **kadugu-vendhayam** temper dust and three months under a raw gingelly oil cap. Darker, almost mahogany, slick with oil, pungent with mustard and faintly bitter-sweet from the fenugreek. It is served by the **single berry** rather than the spoonful, beside curd rice, kanji or a plain pepper rasam, and it is the grade that goes out of the valley to the Madurai mandis.\n\n### 3. Uppu neer kasayam, the aged brine liquor\n\nWhat collects at the bottom of a jaadi after a year is prized as much as the fruit: a thick, near-black, viscous liquor of salt, fruit acid and leached gallotannin, with **no sugar in it anywhere** so it is in no sense a syrup of the murabba kind. A spoon stirred into warm water is given to a thirsty worker coming in off the fields; a ladle sours a rasam or a kanji when tamarind is short; and a half-spoon is given straight for slack bleeding gums, a dry mouth and a flat appetite. An old mother jar's liquor is never thrown out, and a cup of it is carried over to seed the next season's brine.\n\n### 4. Nelli uppu kal, the sucking cake\n\nThe cracked and over-glazed berries that failed the thumb test are pounded with coarse rock salt and black pepper and pressed into hard dark cakes that dry stone-solid on the deck. A piece rides in a fold of the waistcloth and is **sucked on a long cart haul** against thirst and bleeding gums. It is road medicine disguised as a snack, and it is the grade the salt carters themselves took west over the passes.\n"
    },
    {
        "slug": "artifact-thick-stoneware-uppu-jaadi-crocks-and-muslin-cotton-neck-ties",
        "file": "artifact-thick-stoneware-uppu-jaadi-crocks-and-muslin-cotton-neck-ties.md",
        "category": "artifact",
        "name_en": "Glazed Dense Stoneware Uppu-Jaadi Crocks, Earthen Jar Covers & Breathable Muslin Neck Ties",
        "name_ta": "கனத்த பீங்கான் உப்புச் சாடிகள், களிமண் தட்டுகள் மற்றும் வாய் கட்டும் பருத்தித் துணிகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "The vessel-and-weight toolkit of the Sedapatti whole-fruit brine household, a kit built around holding round fruit motionless under a brine line for forty days rather than around grinding or shredding anything: the thick-walled dense high-fire glazed stoneware uppu jaadi with its heavy ribbed belly, narrow shoulder and short neck, sized by the padi and broken in by a week of plain-brine seasoning and a scour with ash and never soap, whose vitrified salt glaze will not be corroded by a twenty-two percent brine or leach a trace of metal into a year-long cure; the inverted unglazed earthen mooddi thattu plate that caps the mouth and the doubled breathable muslin mull thuni neck tie lashed under the shoulder with cotton twine, a closure that excludes flies and dust while still letting fermentation gas bleed off, so that the jar is sealed against air but never corked, luted shut or buried; the scalded granite kal eedu press stones and palmyra-stalk cross lattices that pin every berry a handspan below the brine; the palmyra-thorn pricking paddle, the wicker blanching scoop, the swept open granite kal thalam roof deck used for solar glazing, the dry-roasting clay kal chatti and stone pounder for the mustard-fenugreek dust, the wide bronze rolling pan and palmyra ladles and coconut-shell measures; and an absolute refusal of all iron needles, iron knives and tinned trays, since gooseberry gallotannin strikes an inky blue-black on ferric iron.",
        "summary_ta": "சேடபட்டி முழுக்காய் உவர்நீர்க் குடும்பத்தின் பாத்திர-எடைக் கருவித் தொகுப்பு - அரைப்பதற்கோ துருவுவதற்கோ அல்ல, உருண்டைக் காயை நாற்பது நாள் உவர்நீர்க் கோட்டுக்குக் கீழ் அசையாமல் பிடித்து வைப்பதற்கே அமைந்தது. கனத்த சுவருடைய உயர் சூளை பீங்கான் உப்புச் சாடி: விலாக் கோடுகளுள்ள வயிறு, குறுகிய தோள், சிறு வாய்; படி அளவில் வகைப்படும்; ஒரு வாரம் வெற்று உவர்நீரில் ஊறி, சாம்பலால் தேய்த்துப் பழக்கப்படும், சோப்பு ஒருபோதும் இல்லை; இருபத்திரண்டு விழுக்காடு உவர்நீரால் அரிக்கப்படாத, உலோகம் கலக்காத கண்ணாடிப் பூச்சு. மேலே கவிழ்த்து வைக்கும் பூசப்படாத மண் மூடித் தட்டு, தோளுக்குக் கீழே பருத்திக் கயிற்றால் கட்டப்படும் இரட்டை மல் துணி - ஈ, தூசி தடுத்து நொதிப்புக் காற்றை வெளியேற விடும் மூடல்; ஆணி அடைப்போ, மண் பூச்சோ, புதைத்து வைப்போ இல்லை. சுடுநீரில் கழுவிய கல் எடைகள், பனை மட்டைச் சிலுவைக் கட்டை, பனை முள்ளுத் துளைப் பலகை, மூங்கில் சுரண்டும் கரண்டி, வெயில் முதிர்வுக்கான கல் தளம், வறுவலுக்கான கல் சட்டி, அகன்ற வெண்கலச் சட்டி, பனை கரண்டிகள், தேங்காய் ஓட்டு அளவைகள். இரும்பு ஊசி, இரும்புக் கத்தி, ஈயத் தட்டு அனைத்தும் முற்றாக மறுக்கப்படும் - நெல்லித் டானின் இரும்புடன் சேர்ந்து கருநீலமாகும்.",
        "sources": [
            "Craft and Pottery Survey of Madurai District Salt-Curing Vessels",
            "Tamil Nadu Culinary Heritage Documentation Project, Jaadi Typology and Closures",
            "Oral Testimony of Sedapatti Potters and Curing Households"
        ],
        "content": "# Glazed Dense Stoneware Uppu-Jaadi Crocks, Earthen Jar Covers & Breathable Muslin Neck Ties\n\nThe Sedapatti kit is not a grinding kit. There is no ammi slab at its centre and no shredding scraper in it at all. Every object in it exists to **hold a round fruit motionless under a brine line in the dark**.\n\n### The uppu jaadi\n\nThe centre of the household is the **உப்புச் சாடி** (*uppu jaadi*), a thick-walled, heavy, dense **high-fire glazed stoneware** crock with a ribbed belly, a sharply drawn-in shoulder and a short narrow neck, sized by the **padi** and standing anywhere from one to five marakkal. The narrow neck matters: it holds the press stone's bearing and gives the smallest possible brine surface to the air. The vitrified glaze is lead-free and will not be corroded by a twenty-two percent brine held for a year, nor will it leach any metal into a cure that is sitting in acid and salt for twelve months. A new jaadi is **broken in** with a week of plain brine standing in it, then scoured out with wood ash and sand; soap is never allowed near one, and a jar that has held oil is never reused for brine.\n\n### The closure: earthen plate and muslin neck tie\n\nThe mouth is capped with an **inverted unglazed earthen mooddi thattu** plate and then bound with a **doubled மல் துணி** (*mull thuni*) muslin neck tie, lashed under the shoulder with cotton twine. This closure is the craft's quiet argument: it is **sealed against flies, dust and splashed water but deliberately breathable**, so that the carbon dioxide of the early lactic ferment can bleed away. Nothing is corked, nothing is luted with mud and nothing is buried in the ground. A corked jaadi in the first fortnight will push its own cap off.\n\n### Weights and lattices\n\nA scalded **கல் எடை** (*kal eedu*) granite press stone, river-rounded and about the size of two fists, bears down on a cross-lattice of **palmyra leaf stalks** cut to the jar's inner diameter, pinning every berry a full handspan below the brine. The stone is scalded in boiling water before it goes in and is never handled with oiled hands.\n\n### The rest of the kit\n\nA **palmyra-thorn pricking paddle** (*panai mulli sattuvam*); a long-handled **wicker blanching scoop** for the sixty-count scald; the swept open **granite kal thalam roof deck** that serves as the solar glazing floor; a thick clay **kal chatti** kept only for dry-roasting mustard and fenugreek, with a small stone pounder for the temper dust; a **wide bronze pan** for rolling the glazed fruit in that dust; palmyra ladles, coconut-shell measures and a brass funnel for decanting the aged liquor.\n\n### The iron prohibition\n\nNo iron needle, no iron knife, no iron salting pan and no tinned drying tray is permitted at any stage. Gooseberry gallotannins strike an **inky blue-black** with ferric iron, blackening both fruit and brine, and the households state the rule absolutely: brass, bronze, stone, clay, palmyra and wood only.\n"
    },
    {
        "slug": "concept-osmotic-hypertonic-tannin-solubilization-and-lactobacillus-acid-fermentation",
        "file": "concept-osmotic-hypertonic-tannin-solubilization-and-lactobacillus-acid-fermentation.md",
        "category": "concept",
        "name_en": "Saturated Saline Hypertonic Dehydration, Astringent Tannin Leaching & Acidic Brine Fermentation",
        "name_ta": "செறிவூட்டிய உவர்நீர் சவ்வூடுபரவல் நீர்நீக்கம், துவர்ப்பு டானின் கரைதல் மற்றும் லாக்டிக் அமில நொதித்தல் அறிவியல்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "The food science of the Sedapatti whole-berry cure, read as three processes running at once inside one sealed jaadi rather than as nutrition: first, hypertonic osmosis across the pricked skin, in which a saturated twenty-two percent brine of about 4.5 molal sodium chloride plasmolyzes the parenchyma cells, pulls roughly a third of the fruit's free water out through the palmyra-thorn capillary channels and drops water activity to near 0.75, below the threshold at which moulds, osmophilic yeasts and Clostridium can function, so the berry firms and shrinks instead of softening; second, the solubilization and counter-diffusion of astringency, in which hydrolysable gallotannins and ellagitannins leach out of the flesh into the salt phase along the same channels, darkening the brine to tea-brown and then near-black and carrying the puckering thuvarppu out of the fruit, which is why a cured berry tastes far less astringent than a raw one while its brine tastes of nothing but tannin and salt; and third, a halotolerant heterofermentative lactic ferment, in which wild Lactobacillus plantarum and L. brevis arriving on the fruit skin and in the unrefined rock salt metabolize the fruit's own sugars under the anaerobic brine and the breathable muslin closure, driving pH from about 5.6 down to 3.4 so that salt, low water activity and lactic acidity together hold the jar for a year with no vinegar, no boiling, no sugar and no sterilization anywhere in the process.",
        "summary_ta": "சேடபட்டி முழுக்காய்ப் பதப்படுத்தலின் உணவு அறிவியல் - ஊட்டச்சத்துக் கணக்காக அல்ல, ஒரே மூடிய சாடிக்குள் ஒரே நேரத்தில் ஓடும் மூன்று செயல்முறைகளாக. ஒன்று, துளையிட்ட தோல் வழியான மீ-விறைப்பு சவ்வூடுபரவல்: சுமார் 4.5 மோலல் செறிவுள்ள இருபத்திரண்டு விழுக்காடு உவர்நீர் சதைச் செல்களைச் சுருக்கி, பனை முள்ளுத் துளை வழியே கனியின் கட்டற்ற நீரில் மூன்றில் ஒரு பங்கை இழுத்து, நீர்த்தன்மையை 0.75 அளவுக்குத் தாழ்த்தி பூஞ்சை, ஈஸ்ட், கிளாஸ்ட்ரிடியம் இயங்க முடியாத நிலையை உருவாக்குவது. இரண்டு, துவர்ப்பு கரைந்து எதிர்ப் பரவல் செய்தல்: நீராற்பகுப்புத் தக்க கேலோ-டானின்களும் எல்லாஜிடானின்களும் அதே வழியே உப்புப் பகுதிக்குக் கரைந்து, உவர்நீரைத் தேயிர்ப் பழுப்பாகவும் பின் கருப்பாகவும் மாற்றி, துவர்ப்பைக் கனியிலிருந்து வெளியேற்றுவது. மூன்று, உப்புத் தாங்கும் லாக்டிக் நொதித்தல்: கனித் தோலிலும் சுத்திகரிக்காத கல் உப்பிலும் வரும் லாக்டோபேசில்லஸ் ப்ளான்டாரம், எல். ப்ரெவிஸ் காற்றில்லா உவர்நீரில் கனியின் சர்க்கரையைச் சிதைத்து அமிலத்தன்மையை 5.6இல் 3.4 ஆகத் தாழ்த்துவது. உப்பு, தாழ்ந்த நீர்த்தன்மை, லாக்டிக் அமிலம் மூன்றும் சேர்ந்து காடி, கொதித்தல், சர்க்கரை, கிருமி நீக்கம் எதுவுமின்றி ஓராண்டு காக்கின்றன.",
        "sources": [
            "Pharmacological Analysis of Brine-Cured Phyllanthus Emblica",
            "Food Microbiology of Traditional Tamil Anaerobic Oorugai Ferments",
            "Siddha Pathartha Guna Chintamani on Uvar Rasa and Thuvarppu"
        ],
        "content": "# Saturated Saline Hypertonic Dehydration, Astringent Tannin Leaching & Acidic Brine Fermentation\n\nThree processes run simultaneously inside a sealed Sedapatti **uppu jaadi**, and the craft's whole rule-set is explicable as the management of their interaction.\n\n### 1. Hypertonic osmosis through the pricked skin\n\nA saturated brine at twenty-two percent w/w is roughly **4.5 molal sodium chloride**, far hypertonic to the gooseberry's cell sap. Across the cut surfaces of the **palmyra-thorn capillary channels**, water leaves the parenchyma and sodium and chloride enter, the protoplast pulls away from the cell wall in frank **plasmolysis**, and about a third of the fruit's free water is drawn out into the liquor. The practical consequence is counter-intuitive and is exactly what the households describe: a berry in saturated brine **firms and shrinks**, where a berry in weak brine swells, waterlogs and finally collapses. The dehydration drops **water activity to near 0.75**, below the operating floor of moulds, osmophilic yeasts and *Clostridium*, which is why no sterilization, boiling or vinegar is needed at all. The sixty-count blanch matters here too: it crazes the surface wax and denatures polyphenol oxidase, so the pricked flesh neither sheds brine nor browns enzymatically.\n\n### 2. Solubilization and counter-diffusion of astringency\n\nMoving the other way along the same channels are the fruit's **hydrolysable gallotannins and ellagitannins** - emblicanin, punigluconin and their relatives - which are freely soluble in the salt phase. They leach steadily out of the flesh into the brine, which is why the liquor darkens from clear through tea-brown to near-black over forty days while the fruit lightens. This is the measurable form of the kitchen statement that **the astringency moves out of the fruit and into the uvar neer**: a cured berry is markedly less puckering than a raw one, and its spent brine tastes of almost nothing but tannin and salt. It also explains why the aged liquor is kept as a medicine in its own right, and why **ferric iron is banned absolutely**, since dissolved gallotannin and iron form the inky blue-black ferric-tannate complex on contact.\n\n### 3. Halotolerant lactic fermentation under the muslin\n\nThe cure is not merely a salting. Wild **Lactobacillus plantarum** and **L. brevis**, arriving on the fruit skin and in unrefined rock salt, are halotolerant enough to work at this salinity and metabolize the fruit's own residual sugars into lactic acid, with the heterofermentative strains throwing carbon dioxide as well. Over roughly the first fortnight the **pH falls from about 5.6 to 3.4**. This is why the closure is a breathable muslin neck tie under an earthen plate rather than a cork or a mud lute - the gas must bleed off - and why the fruit must stay **fully submerged** under a granite press stone, since the ferment is anaerobic and any berry riding above the brine line grows a surface yeast film that will spoil the jar.\n\n### The three-fold hurdle\n\nSalt, low water activity and lactic acidity together constitute a classic multiple-hurdle preservation, each insufficient alone. The ascorbate of the fruit, meanwhile, is never given a long thermal load - a sixty-count blanch and then cold salt for a year - and is further spared by the gallotannin fraction acting as a sacrificial reducing partner, which is the biochemical reason a salt-cured whole gooseberry remains an anti-scorbutic a year after the jar was closed.\n"
    },
    {
        "slug": "concept-sedapatti-semi-arid-red-loam-foothills-and-wild-nellikai-orchard-terroir",
        "file": "concept-sedapatti-semi-arid-red-loam-foothills-and-wild-nellikai-orchard-terroir.md",
        "category": "concept",
        "name_en": "Sedapatti Semi-Arid Red Sandy Loams, High Solar Glare & Native High-Acid Emblica Terroir",
        "name_ta": "சேடபட்டி வறண்ட செம்மண் நிலம், தீவிர சூரிய வெப்பக் கதிர்வீச்சு மற்றும் நாட்டு அமில நெல்லிச் சூழலியல்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Soil, sun and cultivar terroir that made the Sedapatti valleys of Madurai district a country of whole-fruit brine pickling rather than of confections or relishes: a semi-arid Mullai floor of deep red sandy loam and red ferruginous gravel regolith weathered in place from Nagamalai charnockite and hornblende gneiss, free-draining to a fault, low in nitrogen and organic carbon, on which the long-lived country Emblica of the bunds and dry-garden borders sets a small, hard, heavy, thick-fleshed berry of one thumb size with six sharp ribs, a dense low-pectin flesh and a very high titratable acidity, nothing like the big soft watery grafted Banarasi and Chakaiya orchard fruit, so that this cultivar holds its shape through a year in saturated brine where a watery fruit disintegrates; an exceptionally high solar glare regime of cloudless Chithirai and Vaikasi afternoons running near forty degrees with low relative humidity, dry nights with no dew to speak of because the valley sits in the Varushanad rain shadow well back from both coasts, which is precisely what permits the open granite roof-deck veyil cycling that would be impossible in a mist-bound foothill town; and the decisive consequence that fruit this hard and this acidic cannot be eaten raw in quantity and need not be shredded or ground at all, since it can simply be pricked, salted and held whole, giving the valley a jar of round pickled berries where the Ghat foothills got a relish and the honey-cliff country got a murabba.",
        "summary_ta": "மதுரை மாவட்டச் சேடபட்டிப் பள்ளத்தாக்குகளை ஊறுகாய் நாடாக - பாகுப் பதார்த்த நாடாகவோ துவையல் நாடாகவோ அல்ல - மாற்றிய மண், வெயில், ரக சூழலியல். நாகமலைச் சார்னோக்கைட் மற்றும் ஹார்ன்பிளெண்ட் நெய்ஸ் பாறைகளிலிருந்து அதே இடத்தில் சிதைந்த ஆழமான செம்மண் மற்றும் செங்கல் சரளைப் படிவுகள் கொண்ட வறண்ட முல்லை நிலம்; அதிவேக வடிகால், குறைந்த நைட்ரஜன், குறைந்த கரிமச் சத்து. அதில் வரப்புகளிலும் புன்செய் எல்லைகளிலும் நிற்கும் நெடுங்காலம் வாழும் நாட்டு நெல்லி, கட்டைவிரல் அளவு சிறிய, கட்டியான, கனமான, ஆறு கூர் வரிகளுடைய, குறைந்த பெக்டின், மிக உயர்ந்த அமிலத்தன்மை கொண்ட காயைத் தருகிறது - பெரிய நீர்ச் சதையுள்ள ஒட்டுரக பனாரசி, சகைய்யா கனிகள் போல் அல்ல. இந்த ரகமே ஓராண்டு செறிவுவர்நீரில் வடிவம் குலையாமல் நிற்கும். மேகமற்ற சித்திரை-வைகாசி மதியங்களில் நாற்பது பாகை வெப்பம், குறைந்த ஈரப்பதம், பனி விழாத வறண்ட இரவுகள் - வருசநாடு மழை நிழலில் இருப்பதால் - இவையே திறந்த கல் தள வெயில் முதிர்வை சாத்தியமாக்குகின்றன. இத்தனை கட்டியான, அமிலமான காயைப் பச்சையாக அளவுக்கு உண்ண முடியாது; துருவவோ அரைக்கவோ தேவையில்லை; துளையிட்டு உப்பிட்டு முழுதாகவே வைக்கலாம்.",
        "sources": [
            "Soil Survey of Madurai District Red Loam Dry-Garden Tracts",
            "Horticultural Survey of Country Phyllanthus Emblica Landraces",
            "Tamil Nadu Agro-Climatic Atlas, Varushanad Rain Shadow Zone"
        ],
        "content": "# Sedapatti Semi-Arid Red Sandy Loams, High Solar Glare & Native High-Acid Emblica Terroir\n\nWhy a jar of round pickled berries here, and not a relish or a confection? The answer is in three things: the soil, the cultivar it forces, and the sky above the roof deck.\n\n### The red loam floor\n\nThe Sedapatti block lies on a semi-arid **Mullai** floor of deep **red sandy loam** (**செம்மண்**, *semmann*) and red ferruginous gravel regolith, weathered in place from the **charnockite and hornblende gneiss** of the Nagamalai and the Saptur ridge rather than carried in as hill wash. It is free-draining to a fault, poor in nitrogen and organic carbon, and it carries dry-garden millet, pulse and cotton rather than any irrigated fruit orchard. The gooseberry here is not a plantation crop: it is the **long-lived country Emblica** standing on field bunds, dry-garden borders, temple margins and village commons, often older than the house beside it.\n\n### The cultivar the soil forces\n\nStressed by a thin, fast-draining, nitrogen-poor soil, that country tree sets a berry that is **small, hard, heavy and thick-fleshed**, about one thumb across, with six sharply drawn vertical ribs, a dense **low-pectin** flesh and a very **high titratable acidity**. This is nothing like the big, soft, watery grafted **Banarasi, Krishna and Chakaiya** orchard fruit of the plains nurseries. The distinction is the whole basis of the craft: a dense low-pectin berry **holds its sphere through a year in saturated brine**, while a watery high-pectin fruit waterlogs, splits at the ribs and disintegrates into the liquor within a month. Sedapatti households will reject bought orchard fruit outright for a jaadi, however large and cheap it is.\n\n### The solar regime and the dry night\n\nThe valley sits well back from both coasts in the **Varushanad rain shadow**, and its Chithirai and Vaikasi afternoons run near forty degrees under near-cloudless skies with low relative humidity and a punishing glare off the red soil. Crucially, **the nights are dry and there is no dew to speak of**. That single fact licenses the craft's second stage: trays can be left out on the open **granite roof deck** through a hot evening and the fruit dunked back into brine at leisure, where a mist-bound Ghat-gap foothill town has to carry every mat indoors before dark. High glare plus dry nights equals **veyil cycling**, and veyil cycling is what glazes a whole brined berry translucent.\n\n### The consequence\n\nFruit this hard and this acid cannot be eaten raw in any quantity, so it must be processed. But equally, fruit this dense **need not be shredded, steamed or ground at all** - it can simply be blanched, pricked, salted and held whole. The terroir therefore handed this valley a **jar of whole pickled berries**, where the wet Ghat foothills were handed a stone-ground relish and the honey-cliff country a candied murabba.\n"
    },
    {
        "slug": "concept-sangam-salt-cart-umana-mercantilism-and-long-voyage-sour-fruit-provisioning",
        "file": "concept-sangam-salt-cart-umana-mercantilism-and-long-voyage-sour-fruit-provisioning.md",
        "category": "concept",
        "name_en": "Sangam Umanar Coastal Rock-Salt Caravans, Long Trans-Ghats Voyage Food & Scurvy Prevention Lore",
        "name_ta": "சங்ககால உமணர் உப்பு வண்டி வணிகம், பெருவழிப் பயணப் புளிப்பு உணவுப் பாதுகாப்பு மற்றும் கடல்வழி நெறிமுறைகள்",
        "era": "Sangam Era to Medieval Era",
        "year_start": -300,
        "year_end": 1600,
        "thinai": "Mullai / Neithal",
        "summary_en": "The economic and dietary doctrine that tied the Sedapatti brine jar to the coast at one end and to the long road at the other, read from the buying side of the salt trade rather than from the saltpan: the inland curing household as the bulk customer of the Umanar salt carters, who brought coarse unrefined kal uppu up from the Korkai, Uvari and Thoothukudi alams by bullock cart over the Vaigai plain to the Thirumangalam and Sedapatti weekly markets, and whose arrival in Panguni and Chithirai, just as the country Emblica came in, fixed the pickling season by the calendar of the carts rather than of the fruit, with salt bought by the marakkal against grain, chilli and jar-space in a barter the households still quote as uppe-nel-maari; the counter-flow in which the finished jar travelled back out as the one provision that would not spoil on a long haul, since a whole brine-cured berry carries almost no free water, no dairy, no coconut and no cooked oil, so a few berries and a lump of nelli uppu kal cake rode in a waistcloth fold where a curry soured by afternoon, feeding the carter on the trans-Ghats pass roads west toward Shenkottai, the pilgrim, the garrison and the Korkai pearl and Muziris coasting crews on voyages of weeks; and the classical medical lore of the slack bleeding gum, the loosening tooth, the dry mouth and the bruising that overtake men long on the road or long at sea, prescribed against with a carried sour salt fruit in the idiom of taste and dosha but amounting in effect to deliberate scurvy prevention, which is why the sucking cake is road medicine disguised as a snack.",
        "summary_ta": "சேடபட்டி உவர்நீர்ச் சாடியை ஒரு முனையில் கடற்கரையோடும் மறு முனையில் நெடுவழியோடும் இணைத்த பொருளாதார-உணவு நெறிமுறை, உப்பளத்தின் பக்கமிருந்து அல்ல, உப்பு வாங்கும் பக்கமிருந்து. உள்நாட்டுப் பதப்படுத்தும் குடும்பமே உமணர் உப்பு வண்டிக்காரரின் மொத்த வாடிக்கையாளர். கொற்கை, உவரி, தூத்துக்குடி அளங்களிலிருந்து சுத்திகரிக்காத கல் உப்பை மாட்டு வண்டியில் வைகைச் சமவெளி வழியாகத் திருமங்கலம், சேடபட்டி வாரச் சந்தைகளுக்குக் கொண்டுவந்தனர். பங்குனி-சித்திரையில் நாட்டு நெல்லி வரும் அதே நேரம் வண்டிகள் வந்ததால், ஊறுகாய்ப் பருவம் கனியின் நாட்காட்டியால் அல்ல, வண்டியின் நாட்காட்டியால் நிர்ணயிக்கப்பட்டது; உப்பு மரக்காலால் தானியம், மிளகாய், சாடி இடத்திற்கு ஈடாக - உப்பே நெல் மாறி - பண்டமாற்றப்பட்டது. எதிர்த் திசையில், முடிந்த சாடி நெடும்பயணத்தில் கெடாத ஒரே உணவாகத் திரும்பிச் சென்றது: முழு உவர்நீர்க் காயில் கட்டற்ற நீரில்லை, பால், தேங்காய், பொரித்த எண்ணெய் இல்லை. சில காய்களும் ஒரு நெல்லி உப்புக் கட்டியும் இடுப்புத் துணி மடிப்பில் பயணித்தன; மேற்கே செங்கோட்டை கணவாய்ப் பாதை வண்டிக்காரர், யாத்ரிகர், படைவீரர், கொற்கை முத்துக் குளிப்போர், முசிறி கடற்பயணக் குழுவினர் இதையே சார்ந்திருந்தனர். நெடுநாள் வழியிலோ கடலிலோ இருப்பவருக்கு வரும் ஈறு இரத்தம், பல் ஆட்டம், வாய் வறட்சி, தோல் தடிப்பு ஆகியவற்றுக்கு எதிராகப் புளிப்பு உப்புக் கனி கொண்டுசெல்லப் பரிந்துரைக்கும் செவ்விலக்கிய மருத்துவக் குறிப்புகள், சுவை-தோஷ மொழியில் இருந்தாலும், விளைவில் ஸ்கர்வி தடுப்பே.",
        "sources": [
            "Sangam Literary Analysis of Umanar Caravan and Provision Verse",
            "Historical Economics of Pandya Inland Salt Distribution",
            "Siddha Pathiya Canons on Travel Diet and Bleeding Gums"
        ],
        "content": "# Sangam Umanar Coastal Rock-Salt Caravans, Long Trans-Ghats Voyage Food & Scurvy Prevention Lore\n\nThe Sedapatti jaadi is an inland object with two long strings attached to it: one running down to the coast where its salt comes from, and one running out along the pass roads where its fruit goes.\n\n### The household as the salt carter's customer\n\nMost accounts of the **உமணர்** (*Umanar*) read them from the saltpan outward. Sedapatti reads them from the other end, as the **supplier to the curing household**. Coarse unrefined **kal uppu** came up by bullock cart from the **Korkai, Uvari and Thoothukudi alams** across the Vaigai plain to the weekly markets of **Thirumangalam** and Sedapatti, and the households bought it by the **marakkal** in bulk, against grain, chilli and sometimes space in the jar itself, in the barter the old people still quote as **உப்பே நெல் மாறி** (*uppe-nel-maari*). Two things followed from this. First, unrefined cart salt carries its own halotolerant lactic flora and its magnesium and calcium fraction, which the households insist makes a crisper berry than clean modern salt - the raw material is part of the ferment. Second, and decisively, **the carts fixed the season**: they came up in Panguni and Chithirai, which is exactly when the country Emblica came in, so the pickling calendar in this valley is the **calendar of the salt carts** as much as of the fruit.\n\n### The counter-flow: the jar as voyage food\n\nWhat went back out was the finished cure, because it was the one provision on the market that would not spoil on a long haul. A whole brine-cured berry has almost **no free water**, no curd, no coconut milk, no dairy of any kind and no cooked or fried oil in it. Where a vegetable curry or a yoghurt in the same bundle sours by afternoon, a few **uppilitta nellikai** berries in a leaf twist and a lump of **nelli uppu kal** cake in a fold of the waistcloth come through a day, a week and a month unchanged. That is why the cure fed the carter on the **trans-Ghats pass roads running west toward Shenkottai and the Kerala coast**, the pilgrim walking to the Ghat shrines, the garrison on short rations, and the **Korkai pearl-diving and Muziris coasting crews** on voyages of weeks with no fresh produce aboard.\n\n### The scurvy lore\n\nClassical Tamil medical writing describes a recognisable cluster in men long on the road or long at sea: **slack bleeding gums, loosening teeth, dry mouth, easy bruising** and a heaviness that no quantity of rice relieves. Against it the texts prescribe a carried **sour salt fruit**, in the idiom of taste (**புளிப்பு, உவர்ப்பு**) and dosha rather than of nutrition, but amounting in effect to deliberate **scurvy prevention**: a salt-cured gooseberry is one of the very few ascorbate-bearing foods that survives a month in a cloth bundle in the heat. The sucking cake is thus road medicine disguised as a snack, and the half-spoon of aged brine liquor given for bleeding gums is the same prescription in liquid form.\n\n### The household economics\n\nA full jaadi was the cheapest standing insurance in a dry-farming house: one Chithirai's gathering off the bund trees, one marakkal of cart salt, no fuel, no sugar and no cash outlay, against a year of sour relish, travel ration and household medicine.\n"
    },
    {
        "slug": "institution-sedapatti-traditional-salt-curing-households-and-madurai-oorugai-mandis",
        "file": "institution-sedapatti-traditional-salt-curing-households-and-madurai-oorugai-mandis.md",
        "category": "institution",
        "name_en": "Sedapatti Traditional Salt-Curing Domestic Cottages and Madurai Central Pickle Mandis",
        "name_ta": "சேடபட்டி பாரம்பரிய உப்புப் பதப்படுத்தும் குடும்பப் பட்டறைகள் மற்றும் மதுரை மத்திய ஊறுகாய் மண்டிகள்",
        "era": "Medieval Era to Modern Era",
        "year_start": 1300,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "The two-tier social organisation that carries the Sedapatti whole-fruit brine craft, a domestic cottage trade with no guild above it and no factory in it: at the village end, the salt-curing households of the Sedapatti, Usilampatti and Peraiyur villages, where the jaadi row stands in the darkest inner corner of the house and the craft descends in the female line as mother-to-daughter instruction in judging the thumb-size grade, counting the blanch, reading the brine float and smelling the fortieth day, with ownership of a lineage of mother jars whose seed liquor is carried forward season after season, borrowed between kin, and given as part of a daughter's setting-up; bund-tree tenure and gathering custom in which the country Emblica on a field bund belongs to the landholder but the Chithirai windfall and the headload gathering rights are shared with tenant and labouring families, and the jar is paid in kind; and at the town end, the Madurai pickle mandis, the oorugai wholesalers of the Puthu Mandapam lanes and the Madurai central market, who send collection carts out to the Thirumangalam and Sedapatti weekly shandies, grade whole cured berries by size, translucency and brine colour, buy the spiced oil-sealed grade by the jaadi for the Madurai, Dindigul and Ramanathapuram retail trade, and in the modern period supply the bus-stand and temple-street packet trade, while the plain unspiced grade and the aged liquor mostly never leave the village at all.",
        "summary_ta": "சேடபட்டி முழுக்காய் உவர்நீர்க் கைவினையைத் தாங்கும் இரு அடுக்குச் சமூக அமைப்பு - மேலே சங்கமில்லை, உள்ளே தொழிற்சாலையில்லை, குடும்பக் கைத்தொழிலே. கிராமப் பக்கத்தில் சேடபட்டி, உசிலம்பட்டி, பேரையூர் கிராமங்களின் உப்புப் பதப்படுத்தும் குடும்பங்கள்: வீட்டின் இருண்ட உள்மூலையில் சாடி வரிசை நிற்கும்; கட்டைவிரல் அளவு தரம் பிரிப்பது, சுரண்டல் எண்ணிக்கை, உவர்நீர் மிதப்புப் பரிசோதனை, நாற்பதாம் நாள் மணம் அறிதல் - இவை தாயிடமிருந்து மகளுக்குக் கற்பிக்கப்படும் பெண் வழி மரபு. தாய்ச் சாடி வம்சாவளி, அதன் விதை உவர்நீர் பருவம் பருவம் முன்னெடுக்கப்படும், உறவினருக்குக் கடனாகத் தரப்படும், மகளுக்குச் சீராகவும் அளிக்கப்படும். வரப்பு மரப் பயன்பாட்டு வழக்கம்: வரப்பில் நிற்கும் நாட்டு நெல்லி நிலக்கிழாருக்கே உரியது, ஆனால் சித்திரை உதிர்வும் தலைச்சுமைப் பறிப்பு உரிமையும் குத்தகை, கூலிக் குடும்பங்களுடன் பகிரப்படும்; சாடியே கூலி. நகரப் பக்கத்தில் மதுரை ஊறுகாய் மண்டிகள்: புது மண்டபத் தெருக்களும் மதுரை மத்திய சந்தையும்; திருமங்கலம், சேடபட்டி வாரச் சந்தைகளுக்குச் சேகரிப்பு வண்டி அனுப்பி, முழுக் காய்களை அளவு, ஒளிபுகுதல், உவர்நீர் நிறம் கொண்டு தரம் பிரித்து, எண்ணெய் மூடிய கார வகையைச் சாடிக் கணக்கில் வாங்கி மதுரை, திண்டுக்கல், ராமநாதபுரம் சில்லறை வணிகத்திற்கும் பேருந்து நிலைய, கோயில் தெருப் பொட்டலம் வணிகத்திற்கும் அளிப்பர். கார மில்லாத சாதா வகையும் முதிர் உவர்நீரும் பெரும்பாலும் கிராமத்தை விட்டு வெளியேறுவதில்லை.",
        "sources": [
            "Bazaar Trade Returns of the Madurai Oorugai Wholesale Mandis",
            "Social Survey of Madurai District Domestic Food-Curing Households",
            "Oral Testimony of Sedapatti and Usilampatti Mother-Jar Lineages"
        ],
        "content": "# Sedapatti Traditional Salt-Curing Domestic Cottages and Madurai Central Pickle Mandis\n\nThere is no guild over this craft and no factory in it. It is carried by two tiers that meet at a weekly shandy.\n\n### The village tier: the salt-curing household\n\nIn the villages of the **Sedapatti, Usilampatti and Peraiyur** tracts, the unit of production is the house. The **jaadi row** stands in the darkest inner corner, away from the cooking fire and the doorway, often on a low mud plinth. The knowledge descends in the **female line**, as mother-to-daughter instruction in four judgements that cannot be written down: grading the fruit to one thumb size by feel, counting the sixty-count blanch, reading the **brine float test** off a single test berry, and smelling the jar on the fortieth day to decide whether it is set for the year or must be poured away.\n\nAttached to this is a form of property the valley takes seriously: a **lineage of mother jars**. A house's oldest jaadi carries forward its own seed liquor, a cup of which goes into each new season's brine, and that liquor's descent is remembered across generations. Mother jars are lent between kin when a cure fails, and a jar with its seed liquor is given as part of a daughter's setting-up when she marries out.\n\n### Bund-tree tenure and the gathering custom\n\nThe country Emblica stands on **field bunds, dry-garden borders and village commons**, not in orchards, so its produce is governed by custom rather than by sale. The tree on a bund belongs to the landholder, but the **Chithirai windfall and the headload gathering right** are shared with tenant and labouring families who do the picking, and the customary payment is in kind: a share of the cured jar rather than a wage. This is why nearly every house in these villages has a jaadi row, including houses with no land.\n\n### The town tier: the Madurai oorugai mandis\n\nAt the other end sit the **ஊறுகாய் மண்டிகள்** (*oorugai mandis*) of Madurai - the pickle wholesalers of the **Puthu Mandapam** lanes beside the temple and the stalls of the central market. They send collection carts out to the **Thirumangalam and Sedapatti weekly shandies**, and they grade what arrives on three visible criteria: **size uniformity, translucency of the flesh and the colour of the brine**. They buy the **spiced, oil-sealed grade by the whole jaadi**, decant it into retail jars for the Madurai, Dindigul and Ramanathapuram trade, and in the modern period supply the bus-stand, railway-platform and temple-street packet trade, with a share going out to the Tamil diaspora.\n\nThe division is sharp and worth stating: the **spiced grade is the commodity, and the plain grade is the household's own**. Plain unspiced berries and the prized aged liquor mostly never leave the village at all, because the mandis cannot price a medicine that the maker will not sell.\n"
    },
    {
        "slug": "place-sedapatti-ancient-pandya-nelli-haven",
        "file": "place-sedapatti-ancient-pandya-nelli-haven.md",
        "category": "place",
        "name_en": "Sedapatti: Ancient Pandya Red Loam Valley Whole Salt-Cured Nellikai & Jaadi Pickle Haven",
        "name_ta": "சேடபட்டி - பண்டைய பாண்டிய செம்மண் பள்ளத்தாக்கு முழு உப்பு நெல்லிக்காய் மற்றும் ஊறுகாய்ச் சாடித் தளம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Mullai",
        "summary_en": "Sedapatti (lat 9.8000, lng 77.7800), an old block and village cluster in the south-western uplands of Madurai district in Tamil Nadu, set on a semi-arid Mullai floor of deep red sandy loam and ferruginous gravel between the Nagamalai ridge and the Saptur and Varushanad outliers, on the Madurai to Usilampatti, Peraiyur and Sedapatti road, drained by the Kottakudi and the short seasonal feeders of the Vaigai that run hard in the north-east monsoon and stand dry for months, lying well back from both coasts in the Varushanad rain shadow so that its Chithirai afternoons burn near forty degrees under near-cloudless skies and its nights fall dry with no dew; a dry-farming country of millet, pulse and cotton with no fruit orchards at all, whose gooseberry comes instead off long-lived country Emblica trees standing on the field bunds, dry-garden borders and temple margins of every village and coming in as Chithirai headloads; long an inland Pandya market tract between the Madurai plain and the western pass roads, whose households bought coarse rock salt by the marakkal off the Umanar bullock carts coming up from the Korkai and Thoothukudi alams through the Thirumangalam shandy; and still the valley whose inner house corners hold the ribbed glazed stoneware uppu jaadi rows with their granite press stones and muslin neck ties, and whose flat granite roof decks carry the brined whole berries out to glaze in the sun, the place where the native gooseberry is neither candied nor ground but pricked, salted and kept whole for a year.",
        "summary_ta": "சேடபட்டி (அட்சரேகை 9.8000, தீர்க்கரேகை 77.7800) - தமிழ்நாட்டு மதுரை மாவட்டத்தின் தென்மேற்கு மேட்டுப் பகுதியில் உள்ள பழைய வட்டமும் கிராமத் தொகுதியும். நாகமலைத் தொடருக்கும் சாப்டூர், வருசநாடு மேடுகளுக்கும் இடையே ஆழமான செம்மண், இரும்புச் சரளை கொண்ட வறண்ட முல்லை நிலம்; மதுரை-உசிலம்பட்டி-பேரையூர்-சேடபட்டி சாலையில்; கொட்டகுடி ஆறும் வைகையின் பருவகால ஓடைகளும் வடகிழக்குப் பருவத்தில் பெருகி மாதங்கள் வறண்டு கிடக்கும். இரு கடற்கரைகளிலிருந்தும் விலகி வருசநாடு மழை நிழலில் இருப்பதால் சித்திரை மதியங்கள் மேகமற்ற வானின் கீழ் நாற்பது பாகை கொதிக்கும், இரவுகள் பனியின்றி வறண்டிருக்கும். கம்பு, பருப்பு, பருத்தி விளையும் புன்செய் நாடு; பழத் தோட்டங்கள் இல்லை; நெல்லி வரப்புகளிலும் புன்செய் எல்லைகளிலும் கோயில் ஓரங்களிலும் நிற்கும் நெடுங்காலம் வாழும் நாட்டு மரங்களிலிருந்தே சித்திரைத் தலைச்சுமையாக வருகிறது. மதுரைச் சமவெளிக்கும் மேற்கு கணவாய்ப் பாதைகளுக்கும் இடைப்பட்ட உள்நாட்டுப் பாண்டிய சந்தை வட்டாரம்; கொற்கை, தூத்துக்குடி அளங்களிலிருந்து திருமங்கலம் சந்தை வழியாக வந்த உமணர் மாட்டு வண்டிகளிடம் குடும்பங்கள் மரக்கால் கணக்கில் கல் உப்பு வாங்கின. இன்றும் வீட்டு உள்மூலைகளில் விலாக் கோடுள்ள பீங்கான் உப்புச் சாடி வரிசைகள், கல் எடைகள், மல் துணிக் கட்டுகள்; தட்டையான கல் தள மாடிகளில் வெயிலில் முதிரும் ஊறிய முழு நெல்லிக்காய்கள். நாட்டு நெல்லியைப் பாகிலிடாமல், அரைக்காமல், துளையிட்டு உப்பிட்டு முழுதாக ஓராண்டு காக்கும் ஊர்.",
        "sources": [
            "Madurai District Gazetteer, Sedapatti and Peraiyur Blocks",
            "Soil Survey of Madurai District Red Loam Dry-Garden Tracts",
            "Oral Testimony of Sedapatti Salt-Curing Households"
        ],
        "content": "# Sedapatti: Ancient Pandya Red Loam Valley Whole Salt-Cured Nellikai & Jaadi Pickle Haven\n\n**Sedapatti** (lat **9.8000**, lng **77.7800**) is an old block and village cluster in the **south-western uplands of Madurai district**, Tamil Nadu, on the road running out of Madurai through **Usilampatti and Peraiyur** toward the western hills. It sits on a semi-arid **Mullai** floor of deep **red sandy loam** and ferruginous gravel, pinched between the **Nagamalai** ridge and the **Saptur and Varushanad outliers**, and drained by the **Kottakudi** and the short seasonal feeders of the **Vaigai** that run hard for a few weeks in the north-east monsoon and then stand dry for months.\n\n### A rain-shadow valley with dry nights\n\nThe decisive climatic fact is that Sedapatti lies well back from both coasts in the **Varushanad rain shadow**. Its **Chithirai and Vaikasi** afternoons burn near forty degrees under near-cloudless skies with low humidity and a hard glare off the red soil, and its nights fall **dry, with no dew to speak of**. A valley with dry nights can leave brined fruit out on an open roof through the evening; a mist-bound foothill town cannot. The whole second stage of the local craft rests on this.\n\n### Dry-farming country with no orchards\n\nThis is millet, pulse and cotton country, worked as **புன்செய்** dry garden with tank and well irrigation in patches and no fruit orchards at all. The gooseberry here is consequently not a crop: it comes off **long-lived country Emblica trees standing on field bunds, dry-garden borders, tank bunds and temple margins** in every village, some of them older than the houses beside them, and it arrives in the village as **Chithirai headloads** rather than as graded market fruit. The berry such a tree sets on such a soil is small, hard, heavy, six-ribbed and sharply acid - exactly the fruit that will hold its shape through a year in saturated brine.\n\n### An inland Pandya salt market\n\nHistorically the tract was an inland **Pandya** market country between the Madurai plain and the western pass roads over toward **Shenkottai and the Kerala coast**. Its households were the inland customers of the **Umanar salt carters**, buying coarse unrefined **kal uppu** by the **marakkal** off bullock carts that came up from the **Korkai, Uvari and Thoothukudi alams** through the **Thirumangalam** weekly shandy, and the cured jars went back out along the same roads as carter and pilgrim provision.\n\n### What the houses hold today\n\nThe inner corners of Sedapatti, Usilampatti and Peraiyur houses still hold the **ribbed glazed stoneware uppu jaadi rows** with their scalded granite press stones, palmyra-stalk lattices and doubled muslin neck ties; the palmyra-thorn pricking paddles hang on the wall; and through Chithirai and Vaikasi the flat **granite roof decks** carry trays of brined whole berries out to glaze in the glare and go back into the mother brine at dusk. It is the valley where the native gooseberry is **neither candied in honey nor ground on a stone, but pricked, salted and kept whole and round for a year**.\n"
    },
    {
        "slug": "text-sangam-corpus-sirupanarruppadai-and-purananuru-on-salted-fruits-and-travel-rations",
        "file": "text-sangam-corpus-sirupanarruppadai-and-purananuru-on-salted-fruits-and-travel-rations.md",
        "category": "text",
        "name_en": "Sangam Classics Sirupanarruppadai & Purananuru on Salt-Cured Fruits and Caravanners Hospitality",
        "name_ta": "உப்பிலிட்ட கனிகள் மற்றும் வழிப்போக்கர் உணவு குறித்த சங்க இலக்கிய சிறுபாணாற்றுப்படை மற்றும் புறநானூற்றுப் பாடல்கள்",
        "era": "Sangam Era to Medieval Era",
        "year_start": -300,
        "year_end": 1600,
        "thinai": "Mullai / Neithal",
        "summary_en": "The literary and textual warrant for salt-cured whole sour fruit as carried provision in classical Tamil, read as a dossier of guest-and-road verse rather than of saltpan topography: the arruppadai guide-poem convention itself, in which Sirupanarruppadai directs a bard along a route from household to household and inventories at each halt exactly what is set before a traveller, so that the mention of salt, of uvar and puli tastes and of preserved sour relish beside the rice is evidence of a provisioning practice and not merely of a flavour; the Purananuru and Akananuru verses on the hospitality of the dry inland tracts, where a poor Mullai house with no meat and no sweet to offer still sets out salt, a sour pickled fruit and gruel before a guest, and on the Umanar carters whose families moved with their bullock carts and whose halting-grounds the poems treat as waypoints of the inland roads; the Purananuru tradition of Avvaiyar and Athiyaman and the gift of the long-life nellikai, which the Sedapatti households quote not for its elixir of immortality but as the classical proof that the gooseberry was the fruit one gave to someone who had to last; and the later Siddha pathiya and nigandu canons that license uvar nelli, uppilitta kani and the salt-brine kasayam as daily pathartha and as travel diet, together establishing a continuous textual line from Sangam guest-verse to the modern jaadi in the corner of a Madurai district house.",
        "summary_ta": "செவ்விய தமிழில் உப்பிலிட்ட முழுப் புளிப்புக் கனியைப் பயண உணவாகக் காட்டும் இலக்கிய-நூல் சான்றுகள் - உப்பளக் காட்சிப் பாடல்களாக அல்ல, விருந்து-வழி பாடல் தொகுப்பாக. முதலில் ஆற்றுப்படை மரபே: சிறுபாணாற்றுப்படை பாணனை ஒரு வீட்டிலிருந்து மறு வீட்டுக்கு வழிப்படுத்தி, ஒவ்வொரு தங்குமிடத்திலும் வழிப்போக்கர் முன் வைக்கப்படுவதை வரிசைப்படுத்துகிறது; எனவே உப்பு, உவர்ப்பு-புளிப்புச் சுவைகள், சாதத்துடன் வைக்கும் பதப்படுத்திய புளிப்புக் கறி பற்றிய குறிப்புகள் சுவைக் குறிப்பு மட்டுமல்ல, உணவு ஏற்பாட்டு வழக்கத்தின் சான்று. அடுத்து வறண்ட உள்நாட்டு விருந்தோம்பல் பற்றிய புறநானூறு, அகநானூறு பாடல்கள்: இறைச்சியும் இனிப்பும் தர வசதியில்லாத ஏழை முல்லை வீடும் உப்பும் ஊறுகாய்க் கனியும் கஞ்சியும் விருந்தினர் முன் வைக்கும்; குடும்பத்துடன் வண்டியில் நகரும் உமணர், அவர் தங்குமிடங்கள் உள்நாட்டு வழிகளின் கட்டங்களாகப் பாடப்படுகின்றன. ஔவையார்-அதியமான் நெல்லிக்கனிக் கொடை மரபு - சேடபட்டிக் குடும்பங்கள் அதை அமரத்துவ அமிழ்தமாக அல்ல, நெடுநாள் தாங்க வேண்டியவருக்குத் தரும் கனி நெல்லியே என்ற செவ்வியல் சான்றாகவே எடுத்துக்கூறுகின்றனர். பின்னர் உவர் நெல்லி, உப்பிலிட்ட கனி, உப்பு நீர்க் கஷாயம் ஆகியவற்றை நாளும் உண்ணும் பதார்த்தமாகவும் பயண உணவாகவும் அனுமதிக்கும் சித்த பத்திய, நிகண்டு நூல்கள். சங்க விருந்து பாடலிலிருந்து இன்றைய மதுரை மாவட்ட வீட்டு மூலைச் சாடிவரை தொடர்ச்சியான நூல் வழி.",
        "sources": [
            "Literary Analysis of Sirupanarruppadai Guide-Poem Provision Inventories",
            "Purananuru and Akananuru Verses on Mullai Hospitality and Umanar Halts",
            "Siddha Pathiya and Nigandu Canons on Uvar Nelli and Travel Diet"
        ],
        "content": "# Sangam Classics Sirupanarruppadai & Purananuru on Salt-Cured Fruits and Caravanners Hospitality\n\nThe Sedapatti craft has no treatise of its own. Its textual warrant is assembled instead out of **guest-verse and road-verse**, which is a different kind of evidence from saltpan description and has to be read differently.\n\n### The arruppadai convention as a provisioning record\n\n**சிறுபாணாற்றுப்படை** (*Sirupanarruppadai*) belongs to the **ஆற்றுப்படை** guide-poem genre: a bard is directed along a route from one patron's household to the next, and at each halt the poem **inventories what is actually set before the traveller**. This is why the genre is useful here. When such a poem names salt, names the **உவர்ப்பு** and **புளிப்பு** tastes, and names a preserved sour relish set beside the rice and gruel of a halt, it is recording a **provisioning practice** - what a household kept standing by to feed a stranger at any season - rather than simply praising a flavour. The arruppadai corpus is in that sense a survey of what inland Tamil houses had in the jar.\n\n### Purananuru, Akananuru and the hospitality of the dry tracts\n\nThe **புறநானூறு** and **அகநானூறு** verses most quoted in these villages are the ones about the hospitality of poor **Mullai** households: a house with no meat to kill and no sweet to offer still sets out **salt, a sour pickled fruit and gruel** before a guest, and the poems treat this as sufficient and honourable. The same corpus carries the **Umanar** carters whose families travelled with the bullock carts and whose halting grounds the poets use as waypoints of the inland roads - the other half of the Sedapatti salt story, seen from the verse.\n\n### Avvaiyar, Athiyaman and the long-life nellikai\n\nThe famous **Purananuru** tradition of **Athiyaman** giving **Avvaiyar** the rare long-life gooseberry is cited constantly in this valley, but with a pointed local gloss. The households do not read it as an elixir of immortality. They read it as the classical proof that the **nellikai was the fruit you gave to someone who had to last** - the traveller, the poet on the road, the soldier - which is precisely the use the brine jar puts it to.\n\n### The Siddha pathiya and nigandu canons\n\nLater **சித்த பத்திய** regimen literature and the **நிகண்டு** lexicons close the line, licensing **உவர் நெல்லி** (*uvar nelli*, salt gooseberry), **உப்பிலிட்ட கனி** (salt-laid fruit) and the salt-brine **கஷாயம்** as daily pathartha, as appetite-kindling relish and specifically as **travel diet** for those long on the road. Taken together, the arruppadai inventories, the Mullai hospitality verse, the Athiyaman gift and the pathiya canons give a continuous textual line from Sangam guest-poetry to the jaadi standing in the corner of a Madurai district house today.\n"
    }
]


EDGES = [
    [
        "technology-whole-amla-blanching-rock-salt-brine-immersion-and-jaadi-anaerobic-curing",
        "produces",
        "artifact-translucent-wrinkled-whole-salted-amla-berries-and-aged-spiced-nelli-oorugai",
        "material_culture",
        "Classical to Modern Era",
        "Forty days under saturated brine and a granite press stone yield the whole wrinkled translucent uppilitta nellikai and its dark aged liquor",
        "Culinary Field Documentation"
    ],
    [
        "technology-aerobic-solar-drying-and-wild-mustard-fenugreek-brine-tempering",
        "produces",
        "artifact-translucent-wrinkled-whole-salted-amla-berries-and-aged-spiced-nelli-oorugai",
        "material_culture",
        "Classical to Modern Era",
        "Solar-deck veyil cycling, roasted mustard-fenugreek dusting and a raw gingelly oil cap yield the spiced nelli oorugai grade",
        "Culinary Field Documentation"
    ],
    [
        "technology-whole-amla-blanching-rock-salt-brine-immersion-and-jaadi-anaerobic-curing",
        "uses_tool",
        "artifact-thick-stoneware-uppu-jaadi-crocks-and-muslin-cotton-neck-ties",
        "material_culture",
        "Ancient to Modern Era",
        "The ribbed glazed stoneware uppu jaadi, scalded granite kal eedu weight and doubled muslin neck tie hold the fruit under brine without corking it",
        "Craft and Pottery Survey"
    ],
    [
        "technology-aerobic-solar-drying-and-wild-mustard-fenugreek-brine-tempering",
        "uses_tool",
        "artifact-thick-stoneware-uppu-jaadi-crocks-and-muslin-cotton-neck-ties",
        "material_culture",
        "Ancient to Modern Era",
        "The granite kal thalam roof deck, dry-roasting kal chatti and wide bronze rolling pan carry the glazing and tempering line",
        "Craft and Pottery Survey"
    ],
    [
        "technology-whole-amla-blanching-rock-salt-brine-immersion-and-jaadi-anaerobic-curing",
        "applies_concept",
        "concept-osmotic-hypertonic-tannin-solubilization-and-lactobacillus-acid-fermentation",
        "material_culture",
        "Ancient to Modern Era",
        "Micro-pricking and a saturated 22 percent brine drive plasmolysis, gallotannin counter-diffusion and the wild lactic ferment to pH 3.4",
        "Pharmacological Analysis"
    ],
    [
        "technology-aerobic-solar-drying-and-wild-mustard-fenugreek-brine-tempering",
        "applies_concept",
        "concept-osmotic-hypertonic-tannin-solubilization-and-lactobacillus-acid-fermentation",
        "material_culture",
        "Ancient to Modern Era",
        "Veyil cycling and the gingelly oil cap drop water activity further and exclude air from the matured brine surface",
        "Pharmacological Analysis"
    ],
    [
        "concept-sedapatti-semi-arid-red-loam-foothills-and-wild-nellikai-orchard-terroir",
        "supplies",
        "technology-whole-amla-blanching-rock-salt-brine-immersion-and-jaadi-anaerobic-curing",
        "material_culture",
        "Ancient to Modern Era",
        "Sedapatti red sandy loams force a small dense low-pectin country berry that holds its sphere through a year in saturated brine",
        "Soil Survey"
    ],
    [
        "institution-sedapatti-traditional-salt-curing-households-and-madurai-oorugai-mandis",
        "located_in",
        "place-sedapatti-ancient-pandya-nelli-haven",
        "material_culture",
        "Modern Era",
        "Mother-jar households of the Sedapatti and Usilampatti villages feed the Madurai Puthu Mandapam oorugai mandis through the Thirumangalam shandy",
        "Bazaar Trade Returns"
    ],
    [
        "technology-whole-amla-blanching-rock-salt-brine-immersion-and-jaadi-anaerobic-curing",
        "located_in",
        "place-sedapatti-ancient-pandya-nelli-haven",
        "material_culture",
        "Sangam Era to Modern Era",
        "Jaadi rows in dark inner corners and brined fruit glazing on granite roof decks fill the Sedapatti red loam villages",
        "Field Survey"
    ],
    [
        "text-sangam-corpus-sirupanarruppadai-and-purananuru-on-salted-fruits-and-travel-rations",
        "documents",
        "concept-sangam-salt-cart-umana-mercantilism-and-long-voyage-sour-fruit-provisioning",
        "material_culture",
        "Sangam Era to Medieval Era",
        "Arruppadai halt inventories, Mullai hospitality verse and Siddha pathiya canons license salt-cured sour fruit as carried road provision",
        "Literary Analysis"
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
