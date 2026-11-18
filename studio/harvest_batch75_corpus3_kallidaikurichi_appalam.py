#!/usr/bin/env python3
"""
Harvester: Batch 75 Corpus 3 - Ancient Tamil Kallidaikurichi Black Gram (Ulundu) Appalam Dough Kneading,
Stone-Rolling & Sun-Drying Craft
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
        "slug": "technology-dehulled-black-gram-milling-alkaline-ash-infusion-and-mallet-pounding",
        "file": "technology-dehulled-black-gram-milling-alkaline-ash-infusion-and-mallet-pounding.md",
        "category": "technology",
        "name_en": "Dehulled Black Gram Stone-Milling, Appala Karam Alkaline Salt Infusion & Wooden Mallet Pounding on Granite",
        "name_ta": "தோல் நீக்கிய உளுந்து கல் அரைப்பு, அப்பளக் காரம் உப்புக் கலவை மற்றும் கருங்கல் மேல் மரக் கொட்டாப்புளி இடிப்புத் தொழில்நுட்பம்",
        "era": "Medieval Era to Modern Era",
        "year_start": 1200,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Dough-making stage of the Kallidaikurichi appalam craft on the Porunai (Tamirabarani) in Tirunelveli district: split dehulled white urad (ulunthu paruppu) is sun-dried, stone-milled to a talc-fine ulunthu maavu and sieved, then wetted with soft river water carrying rock salt and appala karam (an alkaline sodium carbonate salt, anciently leached from uvar mann efflorescence and plant ash), mixed stiff, and beaten for up to an hour with a heavy wooden mallet on a polished granite kottu-kallu block until the dough turns glossy, elastic and stringy enough to be pulled into a long log without tearing.",
        "summary_ta": "திருநெல்வேலி மாவட்டம் பொருநை (தாமிரபரணி) கரையிலுள்ள கல்லிடைக்குறிச்சி அப்பளத் தொழிலின் மாவுப் பகுதி: தோல் நீக்கிய வெள்ளை உளுந்தம் பருப்பை வெயிலில் உலர்த்திக் கல் இயந்திரத்தில் நுண்ணிய உளுந்து மாவாக அரைத்துச் சலித்து, கல் உப்பும் அப்பளக் காரமும் கரைத்த மென்மையான ஆற்று நீரால் இறுக்கமாகப் பிசைந்து, மழமழப்பான கருங்கல் கொட்டுக்கல் மேல் கனமான மரக் கொட்டாப்புளியால் ஒரு மணி நேரம் வரை இடித்து, மாவு பளபளத்து இழுவைத் தன்மை பெறும் வரை பதப்படுத்தும் முறை.",
        "sources": [
            "Tamil Nadu Culinary Heritage Documentation Project, Tirunelveli Appalam Cottage Industry Survey",
            "Oral Testimony of Kallidaikurichi and Ambasamudram Agraharam Appalam Households",
            "Food Science Literature on Vigna mungo Mucilage and Papad Khar Chemistry",
        ],
        "content": """
# Dehulled Black Gram Stone-Milling, Appala Karam Alkaline Salt Infusion & Wooden Mallet Pounding on Granite

The **Kallidaikurichi appalam** (கல்லிடைக்குறிச்சி அப்பளம்) of the **Porunai / Tamirabarani** valley in Tirunelveli district begins as a dough that has almost nothing in it: **split dehulled white black gram** (உளுந்தம் பருப்பு, *ulunthu paruppu*, *Vigna mungo*), **rock salt** (கல் உப்பு), the alkaline salt called **appala karam** (அப்பளக் காரம்) and **soft river water**. There is no rice flour, no sago, no maida, no egg, no leavening yeast and no fermentation. Everything that later makes the disc thin, translucent and explosively crisp is built in by three operations: milling, alkaline infusion and pounding.

### 1. Selecting and drying the gram

Only **round, white, fully dehulled split urad** is taken; any split still carrying a fleck of black seed coat is picked out by hand on a winnowing tray (முறம், *muram*), because the coat specks the finished sheet grey and its fibre tears a thin roll. The dal is spread on cloth in the open courtyard sun for a day or two until it is **bone-dry and rings when poured**. Damp dal gums the mill stones and gives a coarse, warm flour whose proteins have begun to change.

### 2. Stone-milling to ulunthu maavu

The dry dal is ground between stones, once on the household **hand quern** (திருகை, *thirugai*) and in the last century in the village **stone flour mill** (கல் இயந்திரம்), to a flour as fine as talc: **ulunthu maavu** (உளுந்து மாவு). The miller keeps the stones cool and the feed slow. Over-heated flour loses the pulling strength of its mucilage. The flour is passed through a fine cloth or brass-mesh sieve; the gritty tail is re-milled or sent to the kitchen. A good appalam flour is creamy white, faintly sweet-smelling and squeaks between the fingers.

### 3. Appala karam and salt water

In a brass or earthen vessel the maker dissolves **rock salt** and **appala karam** in measured **Tamirabarani water**. Appala karam is an **alkaline sodium carbonate salt**. In the old households it came from the white **உவர் மண்** (*uvar mann*) efflorescence scraped off saline soils and from leached plant ash; in modern practice it is bought as a packeted mixture of sodium carbonate and bicarbonate. A typical household proportion is roughly **one measure of karam to fifty to sixty of flour**. Too little and the appalam cooks hard and flat. Too much and it turns yellow, tastes soapy and blisters unevenly. Some households add crushed **black pepper**, **cumin** or a pinch of **asafoetida** (பெருங்காயம்) at this stage for the *milagu appalam* grade, but the plain white appalam carries only salt and karam.

### 4. Mixing stiff

The salt-karam water is worked into the flour little by little until it becomes a **stiff, dry-looking crumb** that holds together only when squeezed. A soft dough cannot be pounded. It smears instead of folding, and it later dries into a warped, cracked sheet.

### 5. Kottal: pounding with the wooden mallet

The crumb is heaped on a **polished granite block** (the *kottu-kallu*, கொட்டுக்கல்) and beaten with a heavy **wooden mallet or short pestle** (கொட்டாப்புளி / உலக்கை). The beater lifts and drops in a steady rhythm, turns the mass a quarter round every few strokes and folds it back over itself, often working in pairs so that one woman turns while the other strikes. A batch is pounded for **thirty minutes to an hour**. The dough changes visibly. It darkens slightly, goes from dull to **glossy**, from crumbly to **elastic**, and finally draws out in **long strings** when a lump is pulled. Pounding does what kneading by hand cannot: it forces the alkaline water into every particle, swells the protein and mucilage into one continuous network, and drives out trapped air that would later burst as blisters.

### 6. Pulling the log and cutting the balls

The finished dough is smeared with a few drops of **gingelly oil** (நல்லெண்ணெய்), rolled into a long rope (*kuzhal*) about two fingers thick and pinched or cut into equal **small balls** (*urundai*). The equal size of these balls fixes the equal diameter of the finished appalams. From here the dough passes to the rolling and drying stage (see [[technology-heavy-stone-rolling-muslin-sheeting-and-shadow-drying-stabilization]]).

### Why the stages cannot be shortened

Each step guards a property of the final disc. Dehulling gives the whiteness and translucency, fine milling gives a sheet that can be rolled thin without tearing, the alkali gives the swelling and the crisp open puff (see [[concept-arabino-galactan-protein-gelation-alkaline-saponification-and-thermal-puffing-mechanics]]), and pounding gives the elastic strength to roll a sheet thinner than a thumbnail.
""",
    },
    {
        "slug": "technology-heavy-stone-rolling-muslin-sheeting-and-shadow-drying-stabilization",
        "file": "technology-heavy-stone-rolling-muslin-sheeting-and-shadow-drying-stabilization.md",
        "category": "technology",
        "name_en": "Micro-Thin Rolling-Pin Sheeting, Muslin Cloth Spreading, Indoor Shadow Moisture Equalization & Stone-Weighted Stacking",
        "name_ta": "மெல்லிய அப்பளக் குழவி இழைப்பு, மல் துணி விரிப்பு, உள்ளறை நிழல் உலர்த்தல் ஈரச் சமநிலை மற்றும் கல் எடை அடுக்குதல் முறை",
        "era": "Medieval Era to Modern Era",
        "year_start": 1200,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Sheeting and drying stage of the Kallidaikurichi appalam craft: each pounded black gram dough ball is dusted with fine flour or smeared with gingelly oil and rolled with a slender wooden appala kuzhavi on a smooth board or granite slab into a translucent circle under a millimetre thick, laid out on spread muslin or old veshti cloth, dried first in indoor shade and on shaded verandahs so that moisture equalizes slowly from core to rim without warping or cracking, then finished briefly in mild morning sun, and stacked in counted bundles pressed flat under a board and a heavy stone before wrapping.",
        "summary_ta": "கல்லிடைக்குறிச்சி அப்பளத் தொழிலின் இழைப்பு மற்றும் உலர்த்தல் பகுதி: இடித்த உளுந்து மாவு உருண்டைகளை நுண் மாவு தூவியோ நல்லெண்ணெய் தடவியோ மெல்லிய மர அப்பளக் குழவியால் மழமழப்பான பலகை அல்லது கருங்கல் மேல் ஒரு மில்லிமீட்டருக்கும் குறைவான ஒளி ஊடுருவும் வட்டங்களாக இழைத்து, விரித்த மல் துணி அல்லது பழைய வேட்டி மேல் பரப்பி, முதலில் உள்ளறை நிழலிலும் திண்ணையிலும் மெதுவாக ஈரம் சமநிலைப்பட உலர்த்தி, பின் இளம் காலை வெயிலில் சிறிது முடித்து, எண்ணிய கட்டுகளாக அடுக்கிப் பலகையும் கனமான கல்லும் வைத்துத் தட்டையாக அழுத்தும் முறை.",
        "sources": [
            "Tamil Nadu Culinary Heritage Documentation Project, Tirunelveli Appalam Cottage Industry Survey",
            "Oral Testimony of Kallidaikurichi Appalam Rolling Women and Drying-Verandah Households",
            "Food Engineering Studies on Papad Drying Kinetics and Moisture Equalization",
        ],
        "content": """
# Micro-Thin Rolling-Pin Sheeting, Muslin Cloth Spreading, Indoor Shadow Moisture Equalization & Stone-Weighted Stacking

Once the black gram dough has been pounded glossy on the granite block (see [[technology-dehulled-black-gram-milling-alkaline-ash-infusion-and-mallet-pounding]]), the **Kallidaikurichi** household turns it into the thin translucent disc that gives the appalam its name. This second stage is **sheeting (இழைத்தல், *izhaiththal*) and drying (உலர்த்தல்)**, and its whole rule is **slowness in the shade**. An appalam rolled well and dried in a hurry under hard sun will curl, crack and fry flat. The same appalam rolled well and dried slowly in shadow will lie flat in its bundle for months and bloom in hot oil.

### 1. Rolling with the appala kuzhavi

Each dough ball is pressed flat with the palm on a smooth **wooden board** (பலகை, *palagai*) or a **polished granite slab**. The board is lightly dusted with fine ulunthu maavu, or both board and ball are touched with a smear of **gingelly oil**. The roller is a slender wooden **appala kuzhavi** (அப்பளக் குழவி), thinner than a chapati pin and turned smooth. The roller works from the centre outward in short strokes, turning the disc a little after each stroke, so that the circle grows evenly and stays round. A practised woman rolls a disc to **well under a millimetre**, thin enough to see the grain of the board through it, in under half a minute. Rim and centre must come out equal in thickness. A thick centre stays leathery in the oil and a thin rim burns.

Large households used heavier rolling: a thick wooden or turned stone roller drawn over a stack of discs between cloth, giving a flatter, more even sheet for the wide **"plate" appalam** sold to marriage kitchens.

### 2. Laying out on muslin

Rolled discs are lifted one by one on the flat of the hand and laid side by side on **spread muslin or old cotton veshti and saree cloth** (மல் துணி) on the floor of an inner room, a **shaded verandah** (திண்ணை, *thinnai*) or a cool terrace under a thatch or tile overhang. Cloth is chosen over mat or bare floor for three reasons. It does not mark the soft disc. It wicks moisture from the underside so the sheet dries from both faces at once. And it can be lifted by its corners to move a whole row into or out of the light without touching the appalams.

### 3. Shadow drying: equalizing the moisture

The first and longest drying is in **shade, not sun**: indoors or under a roof edge where air moves but no direct ray falls. Here the fresh disc, which holds perhaps a third of its weight in water, loses moisture slowly and above all **evenly**, so that core and rim shrink together. In hard sun the surface case-hardens, the rim dries ahead of the centre, and the disc curls into a cup or cracks across. Shadow drying runs from some hours to most of a day depending on the season. The discs are turned once, peeled gently off the cloth, when the upper face has lost its tackiness.

### 4. A short finish in mild sun

When the discs are leathery and no longer cool to the cheek, they are carried out on their cloths for a **brief finish in mild morning or late afternoon sun**, until they are dry and stiff but still flexible enough to bend slightly without snapping. The target, as later food-engineering work on papads confirms, is a residual moisture of roughly **twelve to sixteen percent**. Drier than that and the sheet becomes brittle and breaks in transport. Wetter than that it moulds in the monsoon and fries with a tough centre.

### 5. Counting, pressing and stacking

The dried appalams are counted into **bundles of twenty-five, fifty or a hundred**, stacked edge to edge, and **pressed flat under a board weighted with a heavy stone** overnight. This last pressing irons out any remaining warp so that the bundle packs tight, travels without breakage and fries flat. Bundles are wrapped in paper or palm-leaf and later in printed paper packets, and stored in a dry room or tin away from the damp.

### The craft's dependence on weather

Because the whole stage is driven by air and shade rather than fire, appalam making in the Porunai villages follows the **dry months** and stops in the heaviest **north-east monsoon** spells, when sheets will not dry before they mould. The valley's moderate humidity and steady breeze off the Western Ghats (see [[concept-kallidaikurichi-porunai-riverine-microclimate-and-tambraparani-water-softness-terroir]]) are as much a working tool as the kuzhavi.
""",
    },
    {
        "slug": "artifact-translucent-thin-circular-black-gram-appalams-and-fried-crisps",
        "file": "artifact-translucent-thin-circular-black-gram-appalams-and-fried-crisps.md",
        "category": "artifact",
        "name_en": "Translucent Thin Circular Black Gram Appalams, Pepper Appalams & Hot Sesame Oil Fried Puffed Crisps",
        "name_ta": "ஒளி ஊடுருவும் மெல்லிய வட்ட உளுந்து அப்பளங்கள், மிளகு அப்பளம் மற்றும் சூடான நல்லெண்ணெயில் பொரித்த பொங்கிய அப்பளங்கள்",
        "era": "Medieval Era to Modern Era",
        "year_start": 1200,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "The finished goods of the Kallidaikurichi appalam craft: dry, flexible, creamy-white translucent circles of pounded black gram dough rolled under a millimetre thick in graded sizes from the small sippi and kuzhal-sized appalam to the wide plate appalam for wedding feasts, the plain salted white appalam, the black-pepper-flecked milagu appalam and cumin variants, sold in counted bundles of twenty-five to a hundred, and their transformed state when dropped into smoking-hot gingelly oil: a disc that blisters and puffs within two or three seconds into a pale, light, shattering crisp, the essential crackling accompaniment of the South Indian banana-leaf meal with sambar, rasam and mor.",
        "summary_ta": "கல்லிடைக்குறிச்சி அப்பளத் தொழிலின் முடிந்த பொருட்கள்: இடித்த உளுந்து மாவை ஒரு மில்லிமீட்டருக்கும் குறைவாக இழைத்து உலர்த்திய, வளையும் தன்மையுள்ள, வெண்மையான ஒளி ஊடுருவும் வட்டங்கள்; சிறிய அப்பளம் முதல் திருமண விருந்துக்கான பெரிய தட்டு அப்பளம் வரை அளவுகள்; உப்பு வெள்ளை அப்பளம், மிளகு அப்பளம், சீரக அப்பளம்; இருபத்தைந்து முதல் நூறு வரை எண்ணிய கட்டுகள்; சூடான நல்லெண்ணெயில் இரண்டு மூன்று நொடிகளில் கொப்பளித்துப் பொங்கும் மொறுமொறுப்பான அப்பளம், வாழையிலைச் சாப்பாட்டின் சாம்பார், ரசம், மோருடன் இன்றியமையாத துணை.",
        "sources": [
            "Tamil Nadu Culinary Heritage Documentation Project, Tirunelveli Appalam Cottage Industry Survey",
            "Oral Testimony of Kallidaikurichi Appalam Traders and Tirunelveli Marriage Cooks (Samayalkarar)",
            "Tamil Brahmin Household Cookery Manuals on Appalam, Vadam and Vathal",
        ],
        "content": """
# Translucent Thin Circular Black Gram Appalams, Pepper Appalams & Hot Sesame Oil Fried Puffed Crisps

The **Kallidaikurichi appalam** (கல்லிடைக்குறிச்சி அப்பளம்) exists in two states. The first is the **dry raw disc** as it leaves the drying verandah: a thin, flexible, creamy-white circle of pounded black gram. The second is the **fried crisp** it becomes a few seconds after it touches hot oil. Both are the product, and a buyer judges the first by what it promises for the second.

### The raw disc

A good raw Kallidaikurichi appalam is:

- **Thin and translucent.** Held to the light it glows evenly and the shadow of a finger shows through, with no thick opaque centre.
- **Round and flat.** It is a true circle with a clean, slightly feathered rim, with no cupping or curling, and it lies flat in a pressed bundle.
- **Creamy white**, never yellow (a sign of too much appala karam) and never grey (seed-coat specks or old flour).
- **Flexible.** It bends a little before breaking and does not shatter in the hand, a sign of correct residual moisture.
- **Clean-smelling.** It smells faintly of urad and salt, with no mustiness and no soapy alkaline note.

### Grades and sizes

Households and traders sell the appalam in several standard forms:

- **Small appalam** (*chinna appalam*), palm-sized, for daily household meals.
- **Medium appalam**, the standard bundle size for shops and the weekly market.
- **Plate appalam** (*thattu appalam*), wide discs the size of a plate, rolled for **marriage and temple feasts**, where one appalam is laid on each banana leaf.
- **Plain white appalam**, with only salt and karam.
- **Milagu appalam** (மிளகு அப்பளம்), studded with crushed black pepper.
- **Seeraga appalam**, with cumin, and garlic or chilli variants made for outside markets.

Appalams are counted, not weighed, into **bundles of twenty-five, fifty or a hundred**, pressed flat and wrapped. The bundle count is the unit of trade at the village and the mandi (see [[institution-kallidaikurichi-traditional-appalam-makers-guilds-and-porunai-culinary-mandis]]).

### The fried crisp

In the kitchen the disc is slipped into **smoking-hot gingelly oil** (நல்லெண்ணெய்) or coconut oil in an iron *kadai*. Within **two to three seconds** it blisters all over, expands perhaps a quarter beyond its raw diameter, turns opaque and pale ivory, and is lifted out with a perforated ladle before it browns. The fried appalam is **light, open-celled and shattering**. It snaps with a sound, melts on the tongue and leaves a faint salt-alkaline savour. Under-dried discs fry tough in the centre; over-dried or over-old ones fry hard and flat; too much karam fries yellow-brown and bitter. The physics of this expansion is treated in [[concept-arabino-galactan-protein-gelation-alkaline-saponification-and-thermal-puffing-mechanics]].

Appalams are also **roasted** directly over coals or a flame, turned with tongs, for an oil-free crisp in fasting and convalescent diets.

### Place in the meal

On the Tamil banana-leaf meal the fried appalam sits at the edge of the leaf and is crumbled over **sambar rice, rasam rice and curd rice**. It is the crunch against the soft rice and gravies. It is obligatory in a full feast (*virundhu*), and the size and whiteness of the appalam served is a quiet mark of the host's standing. Kallidaikurichi bundles were long carried as gifts and as part of the sweet-and-savoury trousseau (*seer*) sent with brides from Tirunelveli families.
""",
    },
    {
        "slug": "artifact-wooden-dough-pounding-mallets-and-polished-granite-kottu-kallu-blocks",
        "file": "artifact-wooden-dough-pounding-mallets-and-polished-granite-kottu-kallu-blocks.md",
        "category": "artifact",
        "name_en": "Wooden Dough-Pounding Mallets, Polished Granite Kottu-Kallu Blocks, Appala Kuzhavi Rolling Pins & Drying Cloths",
        "name_ta": "மர மாவு இடிக்கும் கொட்டாப்புளிகள், மழமழப்பான கருங்கல் கொட்டுக்கல், அப்பளக் குழவிகள், இழைப்புப் பலகைகள் மற்றும் உலர்த்தும் துணிகள்",
        "era": "Medieval Era to Modern Era",
        "year_start": 1200,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "The toolkit of a Kallidaikurichi appalam household: the heavy hardwood dough-pounding mallet or short pestle (kottapuli, ulakkai) of tamarind, vaagai or iluppai wood, the low square polished granite kottu-kallu pounding block with a dished, glass-smooth face worn by generations of beating, the slender turned wooden appala kuzhavi rolling pin and the smooth palagai rolling board, the stone flour quern (thirugai) and brass-mesh sieves, the muram winnowing tray for picking dal, the spread muslin and old veshti drying cloths, and the board-and-stone press for flattening counted bundles.",
        "summary_ta": "கல்லிடைக்குறிச்சி அப்பள வீட்டின் கருவிகள்: புளி, வாகை அல்லது இலுப்பை மரத்தாலான கனமான மாவு இடிக்கும் கொட்டாப்புளி அல்லது குட்டை உலக்கை; தலைமுறைகளாக இடித்துக் கண்ணாடி போல் மழமழத்த குழிவான முகமுடைய தாழ்ந்த சதுரக் கருங்கல் கொட்டுக்கல்; மெல்லிய மர அப்பளக் குழவி மற்றும் மழமழப்பான பலகை; திருகை மற்றும் பித்தளைச் சல்லடை; பருப்பு புடைக்கும் முறம்; உலர்த்தும் மல் துணி மற்றும் பழைய வேட்டிகள்; கட்டுகளை அழுத்தும் பலகையும் கல்லும்.",
        "sources": [
            "Tamil Nadu Culinary Heritage Documentation Project, Tirunelveli Appalam Cottage Industry Survey",
            "Oral Testimony of Kallidaikurichi Carpenters (Thachar) and Stone-Cutters (Kal Thachar)",
            "Material Culture Studies of Tamil Domestic Grinding and Pounding Stones",
        ],
        "content": """
# Wooden Dough-Pounding Mallets, Polished Granite Kottu-Kallu Blocks, Appala Kuzhavi Rolling Pins & Drying Cloths

The **Kallidaikurichi appalam** is made with no fire, no oven and no machine in its making stage. Its whole toolkit is **wood, granite and cloth**, and every object exists to do one of four things: **clean** the dal, **mill** it, **pound** the dough elastic, or **roll and dry** it thin. Several of these objects outlive their makers and pass down with the house.

### The kottu-kallu: granite pounding block

The heart of the kit is the **kottu-kallu** (கொட்டுக்கல்), a low, squarish or round block of **close-grained grey or black granite** dressed by village stone-cutters (*kal thachar*) from the charnockite and gneiss of the Porunai hills. It stands a hand or two high, so that the beater, seated or squatting, strikes downward with the full weight of the arm. Its upper face is cut flat and then **polished by use**: years of pounding with oiled dough wear it into a shallow dish, **glass-smooth and dark with oil**, which neither sheds grit into the dough nor lets the dough stick. A block that sheds grit is discarded at once, since one grain of stone ruins a rolled sheet. Old households distinguish a "seasoned" kottu-kallu, which takes the dough cleanly, from a new one that must be broken in with oil and waste dough for weeks.

### The kottapuli: wooden mallet and pestle

The dough is beaten with a **heavy hardwood mallet** (கொட்டாப்புளி, *kottapuli*), or in some houses with a **short thick pestle** (உலக்கை, *ulakkai*) cut down from the full-length paddy pestle. The wood is **tamarind (புளி), vaagai or iluppai**: dense, tough, oily woods that do not splinter or absorb water. The head is wide and slightly convex. The handle is smoothed by the hand and sometimes bound with an iron ring at the striking end to stop splitting. The weight, a kilogram or more, is the working force: the beater lets it fall rather than driving it, and keeps a rhythm for the better part of an hour.

### The appala kuzhavi and palagai

For rolling, the household keeps a **slender turned wooden rolling pin**, the **appala kuzhavi** (அப்பளக் குழவி). It is thinner and lighter than a chapati pin, sometimes tapered at the ends, and turned from teak, rosewood or tamarind by the village carpenter (*thachar*). It is rolled on a smooth **wooden board** (பலகை, *palagai*) or a small polished stone slab. Each woman tends to own her own kuzhavi and board, worn to the size of her hand and her stroke, and dislikes rolling with another's.

### Milling and cleaning tools

- The **thirugai** (திருகை), a two-stone hand quern with a wooden handle peg, for grinding the dry dal to flour in the household. It was later replaced by the village stone flour mill.
- **Brass-mesh and fine cloth sieves** for drawing off the talc-fine ulunthu maavu.
- The **muram** (முறம்), the woven bamboo or palm-leaf winnowing tray, for picking out stones and seed-coated splits from the dal.
- Brass or earthen **mixing vessels** (*paanai*, *thavalai*) for dissolving salt and appala karam.

### Drying and pressing equipment

- **Muslin and old cotton cloths**: worn veshtis, sarees and dhotis, washed soft, spread on inner-room floors and verandahs to receive the rolled discs.
- The **board-and-stone press**: a flat plank laid over a stack of dried appalams and weighted with a heavy river or granite stone overnight to flatten the bundle.
- **Tins, baskets and palm-leaf wraps** for storing counted bundles dry.

The technique these tools serve is described in [[technology-dehulled-black-gram-milling-alkaline-ash-infusion-and-mallet-pounding]] and [[technology-heavy-stone-rolling-muslin-sheeting-and-shadow-drying-stabilization]].
""",
    },
    {
        "slug": "concept-arabino-galactan-protein-gelation-alkaline-saponification-and-thermal-puffing-mechanics",
        "file": "concept-arabino-galactan-protein-gelation-alkaline-saponification-and-thermal-puffing-mechanics.md",
        "category": "concept",
        "name_en": "Black Gram Arabinogalactan Mucilage & Protein Gelation, Alkaline Swelling and Saponification, and Hot-Oil Steam Puffing Physics",
        "name_ta": "உளுந்தின் அராபினோ-கேலக்டன் கொழகொழப்பு மற்றும் புரத ஜெல் பிணைப்பு, காரத்தால் வீக்கம் மற்றும் சோப்பாக்கம், சூடான எண்ணெயில் நீராவியால் பொங்கும் இயற்பியல்",
        "era": "Modern Scientific Interpretation of Medieval Craft",
        "year_start": 1200,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Food-science explanation of why black gram alone makes a true appalam: the water-soluble arabinogalactan-rich mucilage and globulin proteins of Vigna mungo form a viscous, cohesive, film-forming gel that pounding develops into a continuous elastic network; appala karam sodium carbonate raises dough pH to around nine or ten, swelling and partly solubilizing proteins and mucilage, strengthening the film and giving the cream colour and alkaline savour, with only minor true saponification of the gram's small lipid fraction; and a shade-dried glassy sheet at twelve to sixteen percent moisture flashes its bound water to steam in oil at 180 to 200 degrees Celsius, inflating microscopic bubbles in the softened protein-polysaccharide film within seconds before it sets into a rigid open-celled crisp.",
        "summary_ta": "உளுந்து மட்டும் ஏன் உண்மையான அப்பளம் தருகிறது என்பதன் உணவு அறிவியல் விளக்கம்: உளுந்தின் நீரில் கரையும் அராபினோ-கேலக்டன் நிறைந்த கொழகொழப்பும் குளோபுலின் புரதங்களும் இடிப்பால் தொடர்ச்சியான இழுவைப் பிணைப்பாக மாறுகின்றன; அப்பளக் காரம் (சோடியம் கார்பனேட்) மாவின் காரத்தன்மையை உயர்த்திப் புரதத்தை வீங்கவைத்துப் படலத்தை வலுப்படுத்துகிறது, உளுந்தின் சிறிய கொழுப்புப் பகுதியில் சிறிதளவு சோப்பாக்கம் நிகழ்கிறது; பன்னிரண்டு முதல் பதினாறு சதவீத ஈரமுள்ள நிழலில் உலர்ந்த அப்பளம் 180-200 பாகை எண்ணெயில் தன் நீரை நொடிகளில் நீராவியாக்கி நுண் குமிழ்களாகப் பொங்கி மொறுமொறுப்பான துளை அமைப்பாக இறுகுகிறது.",
        "sources": [
            "Food Science Literature on Vigna mungo Mucilage, Arabinogalactan and Globulin Functionality",
            "Cereal and Legume Technology Studies on Papad Khar (Sodium Carbonate) and Papad Expansion",
            "Food Engineering Studies on Steam Expansion and Glass Transition in Fried Snack Sheets",
        ],
        "content": """
# Black Gram Arabinogalactan Mucilage & Protein Gelation, Alkaline Swelling and Saponification, and Hot-Oil Steam Puffing Physics

Tamil cooks have always known that a true **appalam** must be made of **black gram** (உளுந்து, *Vigna mungo*). Rice, green gram and chickpea sheets can be made, but they do not roll as thin, do not hold together as well and do not bloom the same way in oil. The reasons lie in three linked pieces of chemistry and physics, all of which the **Kallidaikurichi** craft exploits without naming: **mucilage-protein gelation**, **alkaline modification**, and **steam puffing**.

### 1. The mucilage-protein network

Black gram is unusual among pulses in carrying a substantial **water-soluble mucilage**, a **heteropolysaccharide rich in arabinose and galactose** (an **arabinogalactan-type** gum, with associated protein). This is the same slime that makes urad batter rise and hold gas in idli and dosa. When the fine flour is wetted, the mucilage hydrates into a **viscous, sticky, film-forming gel**. Alongside it, the gram's **globulin and albumin proteins**, roughly a quarter of the dry seed, swell and partly unfold.

**Pounding** on the granite kottu-kallu (see [[technology-dehulled-black-gram-milling-alkaline-ash-infusion-and-mallet-pounding]]) is the mechanical work that turns these separate wetted particles into **one continuous network**. Repeated compression and folding forces water into every grain, aligns and entangles the polysaccharide chains with the unfolded proteins, and squeezes out air. The result is a dough with real **viscoelastic strength**, glossy and stringy, that can be stretched to under a millimetre without tearing. Pulses with little mucilage give a short, crumbly dough that tears when rolled thin.

### 2. What the alkali does

The **appala karam** is an alkaline sodium salt, essentially **sodium carbonate** with some bicarbonate. It is the modern purified form of the efflorescent **uvar mann** and leached plant ashes used in earlier centuries. It does several things at once.

- **It raises dough pH** from the near-neutral of plain gram flour to roughly **pH 9 to 10**. At this pH the gram proteins carry a strong net negative charge, repel one another, **swell and partly solubilize**, and bind more water. The dough becomes more extensible and its dried film tougher and more uniform.
- **It increases mucilage viscosity and hydration**, strengthening the film that will later trap steam.
- **It lightly saponifies lipids.** Black gram is a lean seed, with only about one to two percent fat, but in strong alkali a small part of its free fatty acids and of the gingelly oil smeared on the dough is converted to **sodium soaps**. These act as surfactants at bubble walls during frying and contribute to the faint "alkaline" savour. This **saponification is real but minor**. The dominant effect of the karam is on protein and polysaccharide, not on fat, and an over-dose is recognized by a soapy taste and yellow colour.
- **It contributes colour and flavour**, through mild alkaline browning reactions that give the creamy tint, and the characteristic savoury-bitter edge that the tongue reads as "appalam".
- **Bicarbonate fractions release carbon dioxide** on heating, adding a small gas component to the steam puff.

### 3. Drying into a glassy sheet

**Shade drying** (see [[technology-heavy-stone-rolling-muslin-sheeting-and-shadow-drying-stabilization]]) brings the disc down to roughly **twelve to sixteen percent moisture** slowly and uniformly. At this water content the protein-polysaccharide matrix at room temperature is in a **glassy or near-glassy, leathery state**: stiff, stable against microbes, but still holding enough water to drive expansion. Uneven drying leaves a moisture gradient that later fries unevenly, as a tough centre or burnt rim; fast sun drying case-hardens the surface and seals moisture inside.

### 4. Thermal puffing in hot oil

When the dry disc is dropped into gingelly oil at about **180 to 200 °C**, heat transfer through a sheet well under a millimetre thick is almost instantaneous. Several things happen within **two to three seconds**:

1. The matrix passes its **glass transition** and becomes **rubbery and extensible**.
2. The bound water **flashes to steam**, together with a little carbon dioxide from the karam, nucleating at countless microscopic air cells and imperfections in the film.
3. Expanding vapour **inflates these cells into bubbles**, which is why the sheet visibly blisters and grows in diameter. The mucilage-protein film stretches around the bubbles rather than rupturing, thanks to the network built by pounding and the alkaline swelling.
4. As water leaves, the matrix **dries and sets rigid**, locking the expanded structure into a light, **open-celled, brittle foam**.

The outcome is the shattering, near-weightless fried appalam described in [[artifact-translucent-thin-circular-black-gram-appalams-and-fried-crisps]]. Every rule of the craft maps onto this mechanism: fine flour and dehulling for a defect-free film, pounding for network strength, karam for swelling and extensibility, slow shade drying for a uniform glassy sheet, and very hot oil for a rapid enough steam flash to expand the sheet before it simply dries and browns.
""",
    },
    {
        "slug": "concept-kallidaikurichi-porunai-riverine-microclimate-and-tambraparani-water-softness-terroir",
        "file": "concept-kallidaikurichi-porunai-riverine-microclimate-and-tambraparani-water-softness-terroir.md",
        "category": "concept",
        "name_en": "Kallidaikurichi Porunai Riverine Microclimate, Western Ghats Breeze & Soft Tamirabarani Water Appalam Terroir",
        "name_ta": "கல்லிடைக்குறிச்சி பொருநை ஆற்றுப் படுகை நுண் தட்பவெப்பம், மேற்குத் தொடர்ச்சி மலைக் காற்று மற்றும் மென்மையான தாமிரபரணி நீர் அப்பளச் சூழல்",
        "era": "Medieval Era to Modern Era",
        "year_start": 1200,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Environmental doctrine explaining why the Kallidaikurichi and Ambasamudram stretch of the Porunai became a celebrated appalam country: the perennial Tamirabarani fed from the Pothigai hills by both monsoons supplies soft, low-mineral river and channel water believed by makers to give a whiter, smoother, better-pulling dough with a predictable alkaline response; the Marutham paddy and pulse belt of the anicut-channel wet lands gives a local supply of urad grown as a rice-fallow crop; and the valley's steady dry breeze, moderate humidity and long rain-light months between the monsoons suit slow shade drying of thin sheets on verandahs.",
        "summary_ta": "கல்லிடைக்குறிச்சி-அம்பாசமுத்திரம் பொருநைப் பகுதி ஏன் புகழ்பெற்ற அப்பள நாடானது என்பதன் சூழல் விளக்கம்: பொதிகை மலையிலிருந்து இரு பருவமழைகளாலும் நிறையும் வற்றாத தாமிரபரணி, குறைந்த கனிமமுள்ள மென்மையான ஆற்று மற்றும் கால்வாய் நீரைத் தருகிறது, இது மாவை வெண்மையாகவும் மழமழப்பாகவும் இழுவைத் தன்மையுடனும் ஆக்குவதாக நம்பப்படுகிறது; அணைக்கட்டுக் கால்வாய் மருத நிலத்தில் நெல்லுக்குப் பின் உளுந்து விளைகிறது; பள்ளத்தாக்கின் நிலையான உலர் காற்றும் மிதமான ஈரப்பதமும் நிழல் உலர்த்தலுக்கு ஏற்றவை.",
        "sources": [
            "Tamirabarani Basin Hydrology and Water Quality Studies, Tirunelveli District",
            "Tirunelveli District Gazetteer on Ambasamudram Taluk Agriculture and Cottage Industries",
            "Oral Testimony of Kallidaikurichi Appalam Makers on River Water and Drying Weather",
        ],
        "content": """
# Kallidaikurichi Porunai Riverine Microclimate, Western Ghats Breeze & Soft Tamirabarani Water Appalam Terroir

Ask an old **Kallidaikurichi** appalam maker why her appalams are whiter and bloom better than those made elsewhere, and the first answer is nearly always the same: **"Porunai thanni"**, the water of the Porunai, the **Tamirabarani**. The claim is part lore and part sound physical sense. Together with the local gram supply and the drying weather, it makes up a genuine **craft terroir** for the appalam of Ambasamudram taluk.

### The river and its water

The **Tamirabarani** (தாமிரபரணி), called **Porunai** (பொருநை) in classical Tamil, rises in the **Pothigai (Agasthyamalai) hills** of the southern Western Ghats and is among the few perennial rivers of Tamil Nadu. It is fed by **both the south-west and north-east monsoons**. At Kallidaikurichi, only some tens of kilometres below the hills, it is a fast, clear stream running over granite and gneiss bedrock. Its water there is generally described as **soft and low in dissolved minerals**, with little of the hardness that comes from long passage over limestone or saline soils lower down the plain.

For an appalam, that matters in two ways:

- **Predictable alkaline response.** Hard water carries calcium and magnesium bicarbonates that buffer the appala karam, precipitate carbonates and can bind with the gram's mucilage and proteins, leaving a dough that is shorter and greyer. Soft water lets the karam raise the pH cleanly, so a household's fixed measure of karam gives the same swelling every time (see [[concept-arabino-galactan-protein-gelation-alkaline-saponification-and-thermal-puffing-mechanics]]).
- **A whiter, smoother dough.** Makers say Porunai water gives dough that "pulls" (*izhukkum*) better and dries whiter. This is the most persistently held belief of the craft, and the trade traditionally sold it as part of the name.

### Marutham wet land and the rice-fallow gram

Kallidaikurichi lies in the **Marutham** belt of the upper Tamirabarani, where a chain of old **anicuts and channels** waters paddy fields. Black gram is grown here and across the Tirunelveli plain as a **rice-fallow pulse**, broadcast into the moist paddy stubble after harvest and maturing on residual moisture. A ready **local supply of fresh urad**, plus easy access by road and rail to the larger pulse markets of the south, gave the village's appalam makers a steady raw material.

### The drying weather

The upper Tamirabarani valley sits at the foot of the Ghats, near the **Aryankavu and Shencottah gaps**. Through the south-west monsoon months it receives **a dry, gusty wind** that spills over the passes after losing its rain on the Kerala side, and the plain gets comparatively light rain then. Its main wet season is the **north-east monsoon (October to December)**. The long stretch from **January to September** therefore offers **moderate humidity, high light and a steady breeze**, which is ideal for drying thin sheets **slowly in shade** on verandahs and in inner rooms without mould and without the case-hardening of a still, scorching inland afternoon (see [[technology-heavy-stone-rolling-muslin-sheeting-and-shadow-drying-stabilization]]).

### Granite underfoot

The same hill country supplies the **fine-grained granite and charnockite** from which village stone-cutters dress the **kottu-kallu** pounding blocks and querns (see [[artifact-wooden-dough-pounding-mallets-and-polished-granite-kottu-kallu-blocks]]). Stone that holds a polish and does not shed grit is part of the local endowment.

### Lore and limits

The specific virtue of "Porunai water" has not been isolated by controlled study, and modern appalam units elsewhere use treated soft water to imitate it. But the combination of soft river water, a local pulse supply, granite and the drying climate is a coherent explanation of why this one stretch of the river, and not the hotter, harder-watered country further east, became the name on the bundle.
""",
    },
    {
        "slug": "concept-sangam-ulundu-agronomy-purananuru-pounded-cakes-and-traditional-appala-vanikar-lore",
        "file": "concept-sangam-ulundu-agronomy-purananuru-pounded-cakes-and-traditional-appala-vanikar-lore.md",
        "category": "concept",
        "name_en": "Sangam Ulundu Agronomy, Classical Pounded and Fried Pulse Cakes, and Appala Vanikar Trader Lore",
        "name_ta": "சங்க கால உழுந்து வேளாண்மை, செவ்விலக்கிய இடித்த மற்றும் பொரித்த பருப்புப் பண்டங்கள், அப்பள வணிகர் மரபுக் கதைகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Cultural-historical doctrine tracing the appalam's lineage: black gram (uzhunthu) is named in Sangam poetry as a field crop of the dry and wet lands, notably in Kurunthokai 68 with its red-stemmed gram pods likened to quail's legs; classical and medieval Tamil texts describe pounding grain and pulse in mortars and frying cakes in oil as feast foods; the thin fried pulse wafer itself, known in Sanskrit as parpata and in Tamil as appalam, appears in medieval culinary and temple-offering records; and oral appala vanikar lore of the Tirunelveli bundle traders, agraharam women's cottage production and the Porunai village names on the packet carry the craft into the modern market.",
        "summary_ta": "அப்பளத்தின் மரபுவழியைக் காட்டும் பண்பாட்டு வரலாற்றுக் கோட்பாடு: சங்கப் பாடல்களில் உழுந்து வயல் பயிராகக் குறிக்கப்படுகிறது, குறிப்பாகக் குறுந்தொகை 68 இல் காடையின் கால் போன்ற செங்கால் உழுந்து; செவ்விலக்கிய மற்றும் இடைக்காலத் தமிழ் நூல்கள் உரலில் தானியம் இடிப்பதையும் எண்ணெயில் பண்டங்கள் பொரிப்பதையும் விருந்து உணவாகக் கூறுகின்றன; மெல்லிய பொரித்த பருப்புத் தட்டு (வடமொழியில் பர்ப்பட, தமிழில் அப்பளம்) இடைக்கால உணவு மற்றும் கோயில் நைவேத்திய ஆவணங்களில் வருகிறது; திருநெல்வேலி அப்பள வணிகர்கள், அக்ரஹாரப் பெண்களின் குடிசைத் தொழில் பற்றிய வாய்மொழி மரபு இதனை நவீன சந்தைக்குக் கொண்டுசெல்கிறது.",
        "sources": [
            "Kurunthokai 68 (Uzhunthu Pods Likened to Quail's Legs)",
            "K. T. Achaya, Indian Food: A Historical Companion, on Parpata, Papad and Appalam",
            "Oral Testimony of Tirunelveli Appalam Bundle Traders (Appala Vanikar)",
        ],
        "content": """
# Sangam Ulundu Agronomy, Classical Pounded and Fried Pulse Cakes, and Appala Vanikar Trader Lore

The **Kallidaikurichi appalam** is a medieval and modern product. But it stands on a much older Tamil foundation: a pulse named in **Sangam poetry**, a culture of **pounding** grain in mortars, and a feast tradition of **oil-fried cakes**. This doctrine traces that lineage carefully, separating what the texts say from what the trade says.

### 1. Uzhunthu in Sangam agronomy

Black gram appears in classical Tamil as **உழுந்து** (*uzhunthu*). The best-known image is in **Kurunthokai 68**, which opens with **"பூழ்க்கால் அன்ன செங்கால் உழுந்தின்"**, the **red-stemmed black gram whose stalks are like the legs of the quail**, and goes on to its ripening, bursting pods in the cold season. The image shows a poet who knew the crop closely, standing in the field at harvest. Elsewhere in the anthologies uzhunthu appears among the **pulses and millets of the dry and wet lands**, harvested, threshed and stored alongside paddy and varagu. The agronomy these poems imply is the one still practised on the Tirunelveli plain: gram sown on residual moisture after the main crop and harvested in the cool dry months (see [[concept-kallidaikurichi-porunai-riverine-microclimate-and-tambraparani-water-softness-terroir]]).

### 2. Pounding and frying in the classical kitchen

Sangam and post-Sangam poetry is full of the **mortar and pestle** (உரல், உலக்கை): women pounding paddy in rhythm with work songs, the pestle's sound marking a prosperous house. The **Purananuru** and the Arruppadai guides describe bards feasted with **fried and oil-rich foods**, fat meat, cakes and pancakes, by generous patrons. Later Tamil texts and temple records name **adai, appam, vadai and paniyaram**, cakes of pounded or ground rice and pulse cooked on griddles or in oil. None of these is an appalam. But they establish the two operations the appalam depends on, **pounding a pulse dough** and **frying in hot oil**, as old, everyday Tamil kitchen practice. Where popular writing speaks of "Purananuru pounded cakes" as appalam ancestors, it is drawing an inference from this kitchen culture, not quoting a verse that names the appalam.

### 3. Parpata, papad and appalam

The thin fried or roasted pulse wafer itself is documented from the **medieval period**. Sanskrit culinary and medical works describe **parpata** (पर्पट), a thin dried disc of pulse flour, and food historians such as **K. T. Achaya** trace the North Indian **papad** and the South Indian **pappadam / appalam** from it. In the Tamil country the appalam became part of the **temple and feast meal**, and of the dried, stored provisions (*vadam, vathal, appalam*) laid in by every household against the monsoon.

### 4. Appala vanikar lore

The trade has its own oral history. In the agraharams and streets of **Kallidaikurichi, Ambasamudram and nearby Porunai villages**, appalam making grew as a **women's household industry**: dough pounded and rolled at home, dried on verandahs, and counted into bundles. These were then gathered by **appala vanikar**, bundle traders who carried them by bullock cart, and later by the Tirunelveli-Shencottah railway, to **Tirunelveli Junction, Madurai, Thiruvananthapuram** and beyond (see [[institution-kallidaikurichi-traditional-appalam-makers-guilds-and-porunai-culinary-mandis]]). Trader tales credit particular families with secret karam proportions, speak of bundles sent to the courts of **Travancore**, and treat "Kallidaikurichi" on a packet as a guarantee in its own right. These stories are best read as **trade lore**: valuable evidence of reputation and of how the craft saw itself, not dated history.

### 5. What the lineage shows

Read together, the strands show a **continuity of materials and gestures** rather than of a single recipe: the same pulse, the same pounding, the same oil, refined in the medieval kitchen into a thin keeping-wafer and then specialized in one river village into a named product.
""",
    },
    {
        "slug": "institution-kallidaikurichi-traditional-appalam-makers-guilds-and-porunai-culinary-mandis",
        "file": "institution-kallidaikurichi-traditional-appalam-makers-guilds-and-porunai-culinary-mandis.md",
        "category": "institution",
        "name_en": "Kallidaikurichi Traditional Appalam Makers' Household Collectives, Bundle Traders & Porunai Culinary Mandis",
        "name_ta": "கல்லிடைக்குறிச்சி பாரம்பரிய அப்பளத் தயாரிப்பாளர் குடும்பக் கூட்டமைப்புகள், கட்டு வணிகர்கள் மற்றும் பொருநை உணவுச் சந்தைகள்",
        "era": "Colonial Era to Modern Era",
        "year_start": 1850,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "The social and commercial organization of the Kallidaikurichi appalam: agraharam and street households in which women pound, roll and dry appalams as a home industry under a senior woman who holds the karam proportion; neighbourhood work-sharing groups that pool pounding labour and drying space; master-makers who take orders for wedding and temple feasts; bundle traders (appala vanikar) and commission agents who advance gram and karam, collect counted bundles and carry them by cart and the Tirunelveli-Shencottah railway to the Ambasamudram, Tirunelveli Junction, Madurai and Thiruvananthapuram mandis; and the later small appalam units, cooperatives and self-help groups that carry the Kallidaikurichi name in modern trade.",
        "summary_ta": "கல்லிடைக்குறிச்சி அப்பளத்தின் சமூக மற்றும் வணிக அமைப்பு: அக்ரஹாரம் மற்றும் தெரு வீடுகளில் காரக் கணக்கை வைத்திருக்கும் மூத்த பெண்ணின் கீழ் பெண்கள் இடித்து, இழைத்து, உலர்த்தும் வீட்டுத் தொழில்; இடிப்பு உழைப்பையும் உலர்த்தும் இடத்தையும் பகிரும் அக்கம்பக்கக் குழுக்கள்; திருமண, கோயில் விருந்துகளுக்கு ஆணை எடுக்கும் தலைமைத் தயாரிப்பாளர்கள்; உளுந்தும் காரமும் முன்பணமாகத் தந்து கட்டுகளைச் சேகரித்து அம்பாசமுத்திரம், திருநெல்வேலி சந்திப்பு, மதுரை, திருவனந்தபுரம் சந்தைகளுக்கு வண்டியிலும் ரயிலிலும் கொண்டுசெல்லும் அப்பள வணிகர்கள்; பின்னாளைய சிறு அப்பள அலகுகள், கூட்டுறவுகள், மகளிர் சுய உதவிக் குழுக்கள்.",
        "sources": [
            "Tirunelveli District Gazetteer on Ambasamudram Taluk Cottage Industries",
            "Oral Testimony of Kallidaikurichi Appalam Households, Bundle Traders and Commission Agents",
            "Tamil Nadu Women's Self-Help Group and Khadi-Village Industries Records on Appalam Units",
        ],
        "content": """
# Kallidaikurichi Traditional Appalam Makers' Household Collectives, Bundle Traders & Porunai Culinary Mandis

The **Kallidaikurichi appalam** was never a factory product. For most of its history it has been made in **homes**, organized by **kinship and neighbourhood**, and moved to market by **traders** who never touched the dough. The "guild" of the appalam, in the sense of a body that kept standards and controlled the name, was this whole web of households, master-makers and merchants rather than a chartered corporation.

### 1. The household unit

The basic unit is the **household kitchen and verandah**, classically in the **agraharam streets** of Kallidaikurichi and of neighbouring Porunai villages such as **Ambasamudram, Vikramasingapuram and Mannarkoil**, and in later generations across many communities. The work is overwhelmingly **women's work**:

- A **senior woman** (*periya ammal*, the "big mother" of the house) holds the **karam and salt proportion**, judges the flour, and decides when the dough is pounded enough. Her proportion is the household's secret and is passed to daughters and daughters-in-law.
- **Younger women and girls** roll, lay out, turn and count.
- **Men** typically handle buying gram, milling, carrying stone blocks and bundles, and dealing with traders.

### 2. Neighbourhood work-sharing

Pounding is heavy and slow, and drying needs floor space. Neighbouring houses therefore formed **informal work-sharing groups**: women gathering at one house to pound and roll in turns, and the drying of a large order spread across several verandahs. These groups were also the **standard-keepers** of the street. A house whose appalams fried flat or yellow was known by its neighbours, and its bundles were refused by the traders.

### 3. Master-makers and feast orders

Certain households and later small workshops became **master-makers**, taking **orders for weddings, temple festivals and death-anniversary feasts**, where hundreds of large plate appalams were needed on one day. They kept extra kottu-kallu blocks and rolling boards and hired neighbourhood women by the batch. **Marriage cooks** (*samayalkarar*) of the Tirunelveli region had their preferred appalam houses, and recommended them to the families they served.

### 4. Appala vanikar: bundle traders and agents

Between household and market stood the **appala vanikar**, the bundle traders and commission agents. Their typical practice was to:

- **advance urad dal and karam** to households, sometimes on credit against future bundles;
- **collect counted bundles** of twenty-five, fifty or a hundred on a fixed round of streets;
- **grade** by size, whiteness and dryness, rejecting cupped, cracked or mouldy stock;
- **pack and carry** bundles by bullock cart to the Ambasamudram market, and after the late nineteenth century by the **Tirunelveli-Shencottah railway**, which ran through the taluk, to larger markets.

### 5. The Porunai culinary mandis

The appalam moved through the **provision mandis** that dealt in dry stores such as pulses, jaggery, tamarind, pepper, *vadam* and *vathal*: the weekly **santhai** at Ambasamudram, the wholesale bazaars at **Tirunelveli Junction and Palayamkottai**, **Madurai**, and across the passes in **Thiruvananthapuram** and other Travancore towns. In these mandis "Kallidaikurichi" functioned as a **trade name** and commanded a price premium over unbranded appalams.

### 6. Modern forms

In the twentieth century the household system was partly absorbed into **small appalam units**: workshops with mechanical dough mixers and, later, sheeting machines, alongside surviving hand-pounding houses. **Women's cooperatives, self-help groups and village industry schemes** organized credit and marketing. Many packets now carry the Kallidaikurichi name from units across the district, and the hand-pounded, shade-dried household appalam has become the premium tier the older institutions were built around (see [[technology-dehulled-black-gram-milling-alkaline-ash-infusion-and-mallet-pounding]]).
""",
    },
    {
        "slug": "place-kallidaikurichi-ancient-porunai-appalam-haven",
        "file": "place-kallidaikurichi-ancient-porunai-appalam-haven.md",
        "category": "place",
        "name_en": "Kallidaikurichi: Ancient Porunai Riverside Black Gram Appalam Haven of Ambasamudram Taluk",
        "name_ta": "கல்லிடைக்குறிச்சி: அம்பாசமுத்திரம் வட்டத்தின் பழம்பெரும் பொருநை ஆற்றங்கரை உளுந்து அப்பள நகர்",
        "era": "Medieval Era to Modern Era",
        "year_start": 1000,
        "year_end": 2026,
        "thinai": "Marutham",
        "summary_en": "Kallidaikurichi (lat 8.6900, lng 77.4600), a riverside town on the Porunai (Tamirabarani) in Ambasamudram taluk, Tirunelveli district, Tamil Nadu, at the foot of the Pothigai hills of the southern Western Ghats: a Marutham anicut-channel paddy and pulse belt with old agraharam streets and temples, celebrated across South India as the home of the Kallidaikurichi appalam, the hand-pounded, kuzhavi-rolled, shade-dried black gram wafer made in its households with soft Porunai water and sold in counted bundles to the Tirunelveli, Madurai and Travancore markets.",
        "summary_ta": "கல்லிடைக்குறிச்சி (அட்சரேகை 8.6900, தீர்க்கரேகை 77.4600), தமிழ்நாடு திருநெல்வேலி மாவட்டம் அம்பாசமுத்திரம் வட்டத்தில் தென் மேற்குத் தொடர்ச்சி மலையின் பொதிகை அடிவாரத்தில் பொருநை (தாமிரபரணி) ஆற்றங்கரையிலுள்ள ஊர்: அணைக்கட்டுக் கால்வாய் நெல் மற்றும் பருப்பு விளையும் மருத நிலம், பழைய அக்ரஹாரத் தெருக்கள் மற்றும் கோயில்கள்; மென்மையான பொருநை நீரால் வீடுகளில் கையால் இடித்து, குழவியால் இழைத்து, நிழலில் உலர்த்தி, எண்ணிய கட்டுகளாகத் திருநெல்வேலி, மதுரை, திருவிதாங்கூர் சந்தைகளுக்கு விற்கப்படும் கல்லிடைக்குறிச்சி அப்பளத்தின் தாயகமாகத் தென்னிந்தியா முழுவதும் புகழ்பெற்றது.",
        "sources": [
            "Tirunelveli District Gazetteer on Ambasamudram Taluk",
            "Tamil Nadu Culinary Heritage Documentation Project, Tirunelveli Appalam Cottage Industry Survey",
            "Oral Testimony of Kallidaikurichi Residents and Appalam Households",
        ],
        "content": """
# Kallidaikurichi: Ancient Porunai Riverside Black Gram Appalam Haven of Ambasamudram Taluk

**Kallidaikurichi** (கல்லிடைக்குறிச்சி; lat **8.6900**, lng **77.4600**) is a riverside town on the **Porunai, the Tamirabarani**, in **Ambasamudram taluk** of **Tirunelveli district**, Tamil Nadu. It lies a few kilometres below Ambasamudram, in the last broad stretch of valley before the river leaves the shadow of the **Pothigai (Agasthyamalai) hills** of the southern Western Ghats and runs out east across the Tirunelveli plain toward Korkai and the sea. Across South India its name means one thing in the kitchen: **appalam**.

### The river town

The town grew on the **south bank of the Tamirabarani** amid the **Marutham** wet country of the upper basin, where a chain of old **anicuts and irrigation channels** waters paddy and, after the paddy, black gram and other pulses. Its grid of **agraharam streets**, temples and river bathing ghats (*padithurai*) reflects the medieval and later settlement of temple and Brahmin communities along this reach of the river, alongside the cultivating, trading and artisan quarters of the wider town. The same Porunai frontage hosts other old crafts and trades, but in modern memory the appalam has eclipsed them all.

### Why the appalam settled here

Four local advantages come together at Kallidaikurichi (treated in [[concept-kallidaikurichi-porunai-riverine-microclimate-and-tambraparani-water-softness-terroir]]):

- **Soft, clear Porunai water**, close to its hill source, which makers credit with the whiteness and pull of their dough.
- **Locally grown urad**, from the rice-fallow pulse crop of the surrounding paddy lands.
- **Granite** from the nearby hills for the polished **kottu-kallu** pounding blocks and querns.
- A **drying climate** of steady breeze, moderate humidity and long rain-light months between monsoons, which suits slow shade drying on verandahs.

### The appalam streets

In the working seasons the town's craft is visible from the street. **Thinnai verandahs and inner rooms** are spread with cloths covered in drying discs. The dull rhythmic **thud of wooden mallets** on granite comes from courtyards. **Women roll** on boards at doorways. Traders' bundles stack up on the porches of agents. The work is organized household by household and street by street (see [[institution-kallidaikurichi-traditional-appalam-makers-guilds-and-porunai-culinary-mandis]]), and finished bundles leave for **Tirunelveli Junction, Madurai, Thiruvananthapuram** and, today, for packaged-food markets across India and the Tamil diaspora.

### The craft in outline

- **Milling and pounding**: dehulled urad stone-milled to fine flour, salted and alkalized with appala karam, beaten elastic on granite (see [[technology-dehulled-black-gram-milling-alkaline-ash-infusion-and-mallet-pounding]]).
- **Rolling and drying**: rolled micro-thin with the appala kuzhavi, dried in shade on muslin, pressed flat in counted bundles (see [[technology-heavy-stone-rolling-muslin-sheeting-and-shadow-drying-stabilization]]).
- **Product**: the translucent white Kallidaikurichi appalam that puffs in seconds in hot gingelly oil (see [[artifact-translucent-thin-circular-black-gram-appalams-and-fried-crisps]]).

### Connections

Kallidaikurichi sits on the old road and the **Tirunelveli-Shencottah railway** linking the Tamirabarani plain to Kerala through the Ghats. That corridor carried its appalams west into Travancore as readily as east to Tirunelveli, and kept the town a trading place as well as a farming one.
""",
    },
    {
        "slug": "text-classical-tamil-corpus-and-sangam-verses-on-ulundham-kali-and-porunai-foodways",
        "file": "text-classical-tamil-corpus-and-sangam-verses-on-ulundham-kali-and-porunai-foodways.md",
        "category": "text",
        "name_en": "Classical Tamil Corpus and Sangam Verses on Uzhunthu, Pulse Porridges and Cakes, and Porunai River Foodways",
        "name_ta": "உழுந்து, பருப்புக் களி மற்றும் பண்டங்கள், பொருநை ஆற்றங்கரை உணவு மரபுகள் பற்றிய செவ்வியல் தமிழ் நூல்களும் சங்கப் பாடல்களும்",
        "era": "Sangam Era to Medieval Era",
        "year_start": -300,
        "year_end": 1500,
        "thinai": "Marutham",
        "summary_en": "Textual dossier gathering the classical Tamil evidence behind the appalam's ingredients and setting: Kurunthokai 68 and other Sangam anthology lines naming uzhunthu as a field pulse, verses on pounding with ural and ulakkai and on oil-fried feast cakes in the Purananuru and the Arruppadai guides, later Tamil and Sanskrit-derived culinary vocabulary for pulse porridge (kali), adai, vadai and the thin parpata wafer, Siddha and medical lore on black gram as a strengthening food, and the classical praise of the Porunai river and the Pothigai hills as a fertile, food-rich Pandya country.",
        "summary_ta": "அப்பளத்தின் மூலப்பொருட்களுக்கும் சூழலுக்கும் பின்னுள்ள செவ்வியல் தமிழ்ச் சான்றுகளைத் தொகுக்கும் நூல் ஆவணம்: உழுந்தை வயல் பருப்பாகக் குறிக்கும் குறுந்தொகை 68 மற்றும் பிற சங்கத் தொகை வரிகள்; புறநானூறு மற்றும் ஆற்றுப்படை நூல்களில் உரல், உலக்கை இடிப்பு மற்றும் எண்ணெயில் பொரித்த விருந்துப் பண்டங்கள்; பருப்புக் களி, அடை, வடை, மெல்லிய பர்ப்பட அப்பளம் பற்றிய பிற்காலச் சொற்கள்; உழுந்தை வலிமை தரும் உணவாகக் கூறும் சித்த மருத்துவ மரபு; பொருநை ஆற்றையும் பொதிகை மலையையும் வளமான பாண்டிய நாடாகப் போற்றும் செவ்வியல் புகழ்ச்சி.",
        "sources": [
            "Kurunthokai 68 and Sangam Anthology References to Uzhunthu",
            "Purananuru and Porunararruppadai on Feasting, Pounding and Fried Foods",
            "Siddha Pathartha Guna Chintamani on Uzhunthu (Black Gram)",
        ],
        "content": """
# Classical Tamil Corpus and Sangam Verses on Uzhunthu, Pulse Porridges and Cakes, and Porunai River Foodways

No classical Tamil poem names the **appalam**. What the classical corpus does preserve is the **world the appalam was later made from**: the pulse **uzhunthu** in the field, the **mortar and pestle** in the courtyard, **oil-fried feast foods** in the patron's hall, and the **Porunai** as a river of plenty. This dossier gathers those texts and states plainly what each can and cannot support.

### 1. Uzhunthu in the Sangam anthologies

- **Kurunthokai 68.** The poem opens **"பூழ்க்கால் அன்ன செங்கால் உழுந்தின்"**, "of the red-stemmed black gram, like the legs of the quail", and follows the ripened pods into the cold season. This is the clearest Sangam image of black gram as a **cultivated field crop**, observed at harvest.
- **Other anthology lines** in the Natrinai, Ainkurunuru and Akananuru list **uzhunthu with millets, horse gram (kollu), avarai and paddy** among the harvests of settled farming country and the stores of a prosperous household.

These verses support the claim that black gram was a familiar Tamil crop by the early centuries CE. They say nothing about how it was cooked.

### 2. Pounding: ural and ulakkai

The **mortar** (உரல், *ural*) and **pestle** (உலக்கை, *ulakkai*) are among the most frequent domestic objects in Sangam poetry: women pounding paddy and millet to **work songs** (*vallai paattu*), the pestle laid across a doorway, the sound of pounding marking a living, well-fed village. The **wooden mallet on granite** of the Kallidaikurichi appalam kitchen (see [[artifact-wooden-dough-pounding-mallets-and-polished-granite-kottu-kallu-blocks]]) stands in this long line of percussive food preparation.

### 3. Feasting, fat and frying

The **Purananuru** and the **Arruppadai** guide poems, especially the **Porunararruppadai** and **Sirupanarruppadai**, describe bards received by kings and chiefs with **meat roasted and fried in fat, rice with ghee, and cakes and dainties**, served without stint. The texts establish **frying in oil and fat as feast cookery**, the culinary register in which the fried appalam later took its place on the banana leaf (see [[artifact-translucent-thin-circular-black-gram-appalams-and-fried-crisps]]).

### 4. Kali, adai and the parpata wafer

Post-Sangam and medieval Tamil vocabulary adds the named pulse and grain preparations: **kali** (களி, thick porridge of millet or pulse flour), **adai** (griddle cakes of ground rice and pulse), **vadai** (fried pulse fritters, notably of urad), and **paniyaram**. Sanskrit culinary and medical works of the same centuries describe **parpata**, a thin dried disc of pulse flour, roasted or fried, the documented ancestor of papad and appalam. The appalam's Tamil name and its place among stored dry provisions (*vadam, vathal*) belong to this medieval layer (see [[concept-sangam-ulundu-agronomy-purananuru-pounded-cakes-and-traditional-appala-vanikar-lore]]).

### 5. Siddha lore on black gram

The Siddha materia medica, notably the **Pathartha Guna Chintamani**, treats **uzhunthu** as a **heavy, strengthening, bone- and flesh-building food**, good for the weak and the convalescent but slow to digest. The medical tradition accordingly pairs urad dishes with **pepper, asafoetida, cumin and dry ginger**, the same spices found in the milagu and seeraga appalams.

### 6. The Porunai in classical praise

The **Porunai** (Tamirabarani) and the **Pothigai** hills at its source are praised in Tamil poetry and Pandya tradition as the heart of a **fertile, rain-blessed Pandya country**, rich in paddy and pearls and associated with the sage **Agastya** and the origins of Tamil itself. Kallidaikurichi stands within this celebrated reach of the river (see [[place-kallidaikurichi-ancient-porunai-appalam-haven]]).

### Reading the corpus honestly

The classical texts give the **crop, the gesture and the feast**. The **product** is medieval and modern. Claims that the Sangam poets ate appalams go beyond the evidence. Claims that the appalam distils very old Tamil practices of pulse farming, pounding and frying are well founded.
""",
    },
]

EDGES = [
    [
        "technology-dehulled-black-gram-milling-alkaline-ash-infusion-and-mallet-pounding",
        "precedes",
        "technology-heavy-stone-rolling-muslin-sheeting-and-shadow-drying-stabilization",
        "material_culture",
        "Medieval Era to Modern Era",
        "The glossy, elastic pounded black gram dough pulled into a log and cut into equal balls is passed to the kuzhavi rolling and shade-drying stage",
        "Culinary Field Documentation",
    ],
    [
        "technology-heavy-stone-rolling-muslin-sheeting-and-shadow-drying-stabilization",
        "produces",
        "artifact-translucent-thin-circular-black-gram-appalams-and-fried-crisps",
        "material_culture",
        "Medieval Era to Modern Era",
        "Micro-thin rolling, shade drying on muslin and stone-weighted pressing yield the flat translucent Kallidaikurichi appalam in counted bundles",
        "Culinary Field Documentation",
    ],
    [
        "technology-dehulled-black-gram-milling-alkaline-ash-infusion-and-mallet-pounding",
        "uses",
        "artifact-wooden-dough-pounding-mallets-and-polished-granite-kottu-kallu-blocks",
        "material_culture",
        "Medieval Era to Modern Era",
        "The dough is beaten for up to an hour with a hardwood kottapuli mallet on a polished granite kottu-kallu block",
        "Culinary Field Documentation",
    ],
    [
        "technology-heavy-stone-rolling-muslin-sheeting-and-shadow-drying-stabilization",
        "uses",
        "artifact-wooden-dough-pounding-mallets-and-polished-granite-kottu-kallu-blocks",
        "material_culture",
        "Medieval Era to Modern Era",
        "Sheeting uses the appala kuzhavi and palagai board, muslin drying cloths and the board-and-stone press",
        "Culinary Field Documentation",
    ],
    [
        "concept-arabino-galactan-protein-gelation-alkaline-saponification-and-thermal-puffing-mechanics",
        "explains",
        "technology-dehulled-black-gram-milling-alkaline-ash-infusion-and-mallet-pounding",
        "material_culture",
        "Modern Scientific Interpretation",
        "Mucilage-protein gelation and alkaline swelling explain why pounded, karam-treated urad dough rolls thinner than a thumbnail without tearing",
        "Food Science Analysis",
    ],
    [
        "concept-arabino-galactan-protein-gelation-alkaline-saponification-and-thermal-puffing-mechanics",
        "explains",
        "artifact-translucent-thin-circular-black-gram-appalams-and-fried-crisps",
        "material_culture",
        "Modern Scientific Interpretation",
        "Steam flash and glass transition in hot gingelly oil explain the two-second blistering puff of the dried appalam into an open-celled crisp",
        "Food Science Analysis",
    ],
    [
        "concept-kallidaikurichi-porunai-riverine-microclimate-and-tambraparani-water-softness-terroir",
        "enables",
        "technology-heavy-stone-rolling-muslin-sheeting-and-shadow-drying-stabilization",
        "material_culture",
        "Medieval Era to Modern Era",
        "Steady Ghats breeze, moderate humidity and long rain-light months make slow verandah shade drying reliable",
        "Environmental Analysis",
    ],
    [
        "concept-kallidaikurichi-porunai-riverine-microclimate-and-tambraparani-water-softness-terroir",
        "characterizes",
        "place-kallidaikurichi-ancient-porunai-appalam-haven",
        "material_culture",
        "Medieval Era to Modern Era",
        "Soft Porunai water, rice-fallow urad, hill granite and drying climate form the appalam terroir of Kallidaikurichi",
        "Environmental Analysis",
    ],
    [
        "institution-kallidaikurichi-traditional-appalam-makers-guilds-and-porunai-culinary-mandis",
        "located_in",
        "place-kallidaikurichi-ancient-porunai-appalam-haven",
        "material_culture",
        "Colonial Era to Modern Era",
        "Agraharam household collectives, master-makers and bundle agents work the appalam streets of Kallidaikurichi",
        "Field Survey",
    ],
    [
        "institution-kallidaikurichi-traditional-appalam-makers-guilds-and-porunai-culinary-mandis",
        "trades",
        "artifact-translucent-thin-circular-black-gram-appalams-and-fried-crisps",
        "material_culture",
        "Colonial Era to Modern Era",
        "Appala vanikar collect counted bundles and carry them to the Tirunelveli, Madurai and Travancore mandis",
        "Oral Testimony",
    ],
    [
        "technology-dehulled-black-gram-milling-alkaline-ash-infusion-and-mallet-pounding",
        "located_in",
        "place-kallidaikurichi-ancient-porunai-appalam-haven",
        "material_culture",
        "Medieval Era to Modern Era",
        "The thud of wooden mallets on granite blocks sounds from the courtyards of Kallidaikurichi's appalam households",
        "Field Survey",
    ],
    [
        "text-classical-tamil-corpus-and-sangam-verses-on-ulundham-kali-and-porunai-foodways",
        "documents",
        "concept-sangam-ulundu-agronomy-purananuru-pounded-cakes-and-traditional-appala-vanikar-lore",
        "material_culture",
        "Sangam Era to Medieval Era",
        "Kurunthokai 68, Sangam pounding and feasting verses and the medieval parpata vocabulary underpin the appalam lineage doctrine",
        "Literary Analysis",
    ],
    [
        "concept-sangam-ulundu-agronomy-purananuru-pounded-cakes-and-traditional-appala-vanikar-lore",
        "contextualizes",
        "institution-kallidaikurichi-traditional-appalam-makers-guilds-and-porunai-culinary-mandis",
        "material_culture",
        "Sangam Era to Modern Era",
        "Appala vanikar trade lore and agraharam women's production carry the old pulse-pounding culture into the modern market",
        "Oral Testimony",
    ],
    [
        "text-classical-tamil-corpus-and-sangam-verses-on-ulundham-kali-and-porunai-foodways",
        "mentions",
        "place-kallidaikurichi-ancient-porunai-appalam-haven",
        "material_culture",
        "Sangam Era to Medieval Era",
        "Classical praise of the Porunai and Pothigai as fertile Pandya country frames the river reach where Kallidaikurichi stands",
        "Literary Analysis",
    ],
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
        text_en = d["summary_en"] + " " + d["content"].strip()[:800]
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
