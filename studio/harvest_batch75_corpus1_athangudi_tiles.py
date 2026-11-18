#!/usr/bin/env python3
"""
Harvester: Batch 75 Corpus 1 - Ancient Tamil Athangudi Handmade Floor Tile (Kannaadi Tharai Kal)
Glass-Plate Stenciling, Mineral Pigment Pouring & Hydraulic Curing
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
        "slug": "technology-glass-mold-mineral-pigment-slurry-stenciling-and-hydraulic-curing",
        "file": "technology-glass-mold-mineral-pigment-slurry-stenciling-and-hydraulic-curing.md",
        "category": "technology",
        "name_en": "Glass-Mould Mineral Pigment Slurry Stenciling & Hydraulic Curing of Athangudi Tiles",
        "name_ta": "கண்ணாடித் தட்டு அச்சில் கனிம வண்ணக் குழம்பு ஊற்றி, பித்தளை அச்சால் பூ வரைந்து, நீரில் கெட்டிப்படுத்தும் ஆத்தங்குடி தரைக்கல் தொழில்நுட்பம்",
        "era": "Colonial Era to Modern Era",
        "year_start": 1900,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The Athangudi kannaadi tharai kal is made face-down and unfired: a square iron or brass frame is set on a thick sheet of float glass greased with a film of oil, a freehand-bent brass pattern stencil is dropped inside it, and each walled cell of the stencil is filled by hand from a small cup of liquid colour slurry, white or grey Portland cement ground with dry mineral oxide pigment (red and yellow iron oxide, chromium green, cobalt or ultramarine blue, carbon black) and fine sieved sand. The stencil is lifted vertically within seconds so the wet colours meet without mixing, a dry sprinkle of cement and sand is dusted over to draw excess water out of the colour coat, and a stiff backfill of one part cement to two or three parts local river sand is packed and hand-tamped to make up the body. The tile is never kiln-fired; it gains strength only by hydraulic set, demoulded after about a day, submerged in a water tank, then shade-dried for up to three weeks. The face that touched the glass emerges mirror-smooth, which is why the tile is called kannaadi, glass.",
        "summary_ta": "ஆத்தங்குடி கண்ணாடித் தரைக்கல் சூளையில் சுடப்படுவதில்லை; கவிழ்த்த நிலையில் செய்யப்படுகிறது. எண்ணெய் பூசிய தடித்த கண்ணாடித் தட்டின் மீது சதுர இரும்பு அல்லது பித்தளைச் சட்டம் வைக்கப்பட்டு, அதனுள் கையால் வளைத்த பித்தளைப் பூ அச்சு இறக்கப்படுகிறது. அச்சின் ஒவ்வொரு அறையிலும் வெள்ளை அல்லது சாம்பல் சிமெண்ட், இரும்பு ஆக்சைடு சிவப்பு, மஞ்சள், குரோமியம் பச்சை, நீலம், கரி கருப்பு போன்ற உலர் கனிம வண்ணம், மெல்லிய சலித்த மணல் கலந்த வண்ணக் குழம்பு சிறு கோப்பையால் ஊற்றப்படுகிறது. சில நொடிகளில் அச்சு நேராக மேலே தூக்கப்படுகிறது; வண்ண அடுக்கின் கூடுதல் நீரை உறிஞ்ச உலர் சிமெண்ட்-மணல் தூவப்படுகிறது; பின் ஒரு பங்கு சிமெண்டுக்கு இரண்டு மூன்று பங்கு ஆற்று மணல் கலந்த கெட்டிக் கலவை நிரப்பி அழுத்தப்படுகிறது. ஒரு நாள் கழித்து அச்சிலிருந்து எடுத்து நீர்த் தொட்டியில் மூழ்கவைத்து, மூன்று வாரம் வரை நிழலில் உலர்த்துகின்றனர். கண்ணாடியைத் தொட்ட முகம் கண்ணாடி போல் வழுவழுப்பாக வருவதால் இதைக் கண்ணாடிக் கல் என்கின்றனர்.",
        "sources": [
            "Oral Testimony of Athangudi Hereditary Tile-Making Workshop Masters, Karaikudi Taluk",
            "Field Documentation of Hand-Poured Cement Encaustic Tile Production in Chettinad Workshops",
            "Comparative Studies of European Cement Tile (Carreaux de Ciment) and Chettinad Hand-Stencilled Tiles"
        ],
        "content": """
# Glass-Mould Mineral Pigment Slurry Stenciling & Hydraulic Curing of Athangudi Tiles

The **Athangudi tile** — locally the **Athangudi poo-kal** (flower stone) or **kannaadi tharai kal** (glass floor stone) — is a **cement encaustic tile made face-down and never fired**. Everything that distinguishes it from a ceramic tile follows from those two facts: the pattern is not painted on a surface but **poured as a solid colour layer several millimetres deep**, and the tile gains its strength not in a kiln but by the **hydraulic set of Portland cement under water**.

## 1. The Casting Bed: Glass Below, Frame Above

Each tile begins on a **thick sheet of glass**, traditionally plate glass and now float glass of about **8–12 mm**, laid on a dead-level masonry or timber bench. The glass is wiped with a **thin film of oil** (groundnut or used engine oil in modern workshops) so the cement will release. On it sits the **tile frame (chattam)** — an open square of iron or brass, commonly **6 × 6, 8 × 8 or 10 × 10 inches**, with a depth of roughly **18–22 mm**. The glass is the mould face: whatever touches it becomes the walking surface of the tile.

## 2. The Stencil and the Pour

Inside the frame the master drops the **brass pattern stencil (achu)** — thin brass strip bent freehand with pliers into the cells of a lotus, a rosette, a geometric star, a creeper border. The stencil stands on the glass like a cookie-cutter of many compartments.

The **colour slurry (vanna-kuzhambu)** is mixed in small tins: **white Portland cement** (for pale and bright colours) or **grey cement** (for dark reds, blacks and greens), **dry mineral oxide pigment**, and **very fine sieved sand or marble dust**, brought to the consistency of thick cream. The palette is mineral and inert:

| Colour | Pigment |
|---|---|
| Brick and oxblood red | Red iron oxide (haematite, Fe2O3) |
| Ochre and mustard | Yellow iron oxide (goethite, FeOOH) |
| Leaf green | Chromium oxide (Cr2O3) |
| Blue | Cobalt or ultramarine blue |
| Black | Carbon black or black iron oxide (magnetite) |
| White and cream | White cement with titanium dioxide or lime |

The artisan fills each cell from a **small cup or ladle** by hand, colour by colour, to a depth of **about 3–5 mm**, tapping the frame so the slurry levels and wets the glass without bubbles.

## 3. Lifting the Stencil

Within seconds of the last pour the stencil is **lifted straight up**. The colours, still fluid but heavy, close the thin gap left by the brass wall and meet at a sharp line **without bleeding**, because each slurry has been mixed to the same consistency. A slow or tilted lift smears the pattern; this is the single movement apprentices practise longest.

## 4. The Dry Sprinkle and the Backfill

A **dry sprinkle (ular-thoovu)** of cement and fine sand is dusted over the wet colour layer. It **absorbs surplus water from the colour coat**, lowering its water–cement ratio and preventing the next layer from churning the colours. Over this the **backfill (pin-kalavai)** — a semi-dry mortar of **one part cement to two or three parts local river sand** — is heaped in, packed into the corners and **hand-tamped** with a wooden float or pressed flat with a trowel, then struck level with the frame top.

## 5. Hydraulic Curing

The tile is **never fired**. It is left in the frame on the glass in shade for **about a day**, then the frame is opened and the tile lifted off the glass. It is then **submerged in a water tank (thotti)** for several days so the cement keeps hydrating with no water loss, and afterwards **shade-dried and stacked for up to twenty-one days**. Direct sun at this stage causes surface crazing and dusting.

## 6. Why the Face Shines

The face was cast against oiled glass, so it **reproduces the glass's flatness and gloss**. No glaze is applied; the sheen deepens with years of foot traffic. A finished floor is laid on a lime or cement bed, washed, and traditionally **rubbed dry with rice husk** rather than polished with acid or machines — see [[technology-rice-husk-dry-rubbing-and-water-tank-submersion-hardening]].
"""
    },
    {
        "slug": "technology-rice-husk-dry-rubbing-and-water-tank-submersion-hardening",
        "file": "technology-rice-husk-dry-rubbing-and-water-tank-submersion-hardening.md",
        "category": "technology",
        "name_en": "Rice Husk Dry Rubbing & Water Tank Submersion Hardening of Athangudi Tiles",
        "name_ta": "ஆத்தங்குடி தரைக்கல்லை நீர்த்தொட்டியில் மூழ்கவைத்துக் கெட்டிப்படுத்தி, உமியால் உலர்த்தேய்த்து மெருகூட்டும் தொழில்நுட்பம்",
        "era": "Colonial Era to Modern Era",
        "year_start": 1900,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The second half of the Athangudi workshop cycle, everything that happens after the tile leaves the glass. The green tile, about a day old and still friable, is lowered into a brick-and-cement water tank called the thotti and kept fully submerged for three to seven days so that hydration of calcium silicates proceeds with no evaporative water loss, then lifted onto shaded racks and air-cured for up to twenty-one days before sale. After laying, the floor is washed and left to dry, then rubbed by hand with dry paddy husk, umi, from the local rice mills: the hard silica-rich husk acts as a gentle abrasive and absorbent, lifting cement haze and efflorescent bloom from the glass-cast face and burnishing it to a soft sheen without acid, machine grinding or wax. Daily wet mopping afterwards is the only maintenance, and the gloss deepens with use.",
        "summary_ta": "கண்ணாடியிலிருந்து எடுத்த பின் ஆத்தங்குடிப் பட்டறையில் நடப்பவை இவை. ஒரு நாள் வயதான, இன்னும் நொறுங்கக்கூடிய பச்சைக் கல்லைச் செங்கல்-சிமெண்ட் நீர்த் தொட்டியில் மூன்று முதல் ஏழு நாள் முழுதும் மூழ்கவைக்கின்றனர்; நீர் ஆவியாகாமல் கால்சியம் சிலிகேட் நீரேற்றம் தொடர்கிறது. பின் நிழலான அடுக்குகளில் இருபத்தொரு நாள் வரை காற்றில் உலரவைக்கின்றனர். தரையில் பதித்த பின் கழுவி உலர்த்தி, அருகிலுள்ள அரிசி ஆலைகளின் உலர் நெல் உமியால் கையால் தேய்க்கின்றனர். சிலிக்கா நிறைந்த உமி மென்மையான தேய்ப்பானாகவும் உறிஞ்சியாகவும் செயல்பட்டு, சிமெண்ட் படலத்தையும் உப்புப் பூப்பையும் நீக்கி, அமிலமோ இயந்திரமோ மெழுகோ இன்றி மெல்லிய பளபளப்பைத் தருகிறது. பின் தினமும் ஈரத்துணியால் துடைப்பதே பராமரிப்பு; பயன்பாட்டால் பளபளப்பு கூடுகிறது.",
        "sources": [
            "Oral Testimony of Athangudi Tile Layers and Chettinad Mansion Caretakers",
            "Field Notes on Curing Tanks and Stacking Yards of Athangudi Workshops",
            "Building Conservation Guidance on Maintenance of Historic Cement Tile Floors"
        ],
        "content": """
# Rice Husk Dry Rubbing & Water Tank Submersion Hardening of Athangudi Tiles

An Athangudi tile is made in minutes and finished over weeks. The pour on glass — see [[technology-glass-mold-mineral-pigment-slurry-stenciling-and-hydraulic-curing]] — gives it its pattern; the **water tank** gives it its strength; the **rice husk** gives it its face.

## 1. The Green Tile

A tile freshly lifted off the glass after about **twenty-four hours** is a **green tile (pachai-kal)**: it holds its shape and its colours are fixed, but the cement has reached only a small fraction of its final strength. It can be scratched with a fingernail at the edge and will snap if dropped. Workers carry green tiles **flat, face-up, one at a time**.

## 2. The Thotti: Submersion Curing

Every Athangudi workshop has one or more **thotti** — rectangular **brick-and-cement water tanks**, waist-deep, filled from a well or bore. Green tiles are stood on edge or stacked with spacers and **kept fully submerged for three to seven days**.

The logic is the chemistry of Portland cement. Its strength comes from **tricalcium and dicalcium silicate reacting with water** to form **calcium silicate hydrate (C-S-H) gel** and **calcium hydroxide**. That reaction needs water continuously; if a thin 18–20 mm tile dries in the Chettinad summer wind, hydration stops near the surface, leaving a **weak, dusting, crazed face**. Under water there is **no evaporation, no thermal shock and no surface drying**, so the colour layer and backfill hydrate together and bond as one body.

## 3. Rack Curing

From the tank the tiles go to **shaded racks or stacks (adukku)** under thatch or tin, where they **air-cure for up to twenty-one days**. Masters will not sell a tile that has not "rested"; an under-cured tile curls at the corners and chips at the edges in laying.

## 4. Laying

Tiles are laid on a **lime-surki or cement-sand bed**, butted tightly with hairline joints, and **grouted with cement slurry tinted to the field colour**. The floor is then kept damp for some days and washed clean.

## 5. Umi Thaeyppu: Rice Husk Dry Rubbing

The fresh floor carries a dull grey **cement haze** and sometimes white **efflorescent bloom** (calcium hydroxide carried to the surface and carbonated). Instead of acid washing or machine grinding, which would cut through the glass-cast skin, the Chettinad practice is to **rub the dry floor by hand with dry paddy husk (umi)** from the local rice mills, pressed under a sack pad or the sole of the foot, sometimes with a little **coconut oil**.

Rice husk is about **15–20 % silica by weight**, concentrated in its hard outer epidermis, so it acts as a **very fine, self-renewing abrasive** that lifts haze without scratching, while its fibrous bulk **absorbs moisture and loose fines**. The result is a soft, deep sheen that reveals the colour.

## 6. Maintenance and Patina

After that, the only care is **daily wet mopping**. No wax, sealant or acid is used. With decades of bare-foot traffic the glass-cast face burnishes further — the reason century-old Chettinad mansion floors are glossier than new ones.
"""
    },
    {
        "slug": "artifact-athangudi-geometric-floral-patterned-encaustic-tiles-and-brass-stencils",
        "file": "artifact-athangudi-geometric-floral-patterned-encaustic-tiles-and-brass-stencils.md",
        "category": "artifact",
        "name_en": "Athangudi Geometric & Floral Patterned Encaustic Tiles and Brass Stencils",
        "name_ta": "ஆத்தங்குடி வடிவியல் மற்றும் பூ வடிவ வண்ணத் தரைக்கற்களும் பித்தளை அச்சுகளும்",
        "era": "Colonial Era to Modern Era",
        "year_start": 1900,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The finished objects of the Athangudi craft and the tool that draws them. The tiles are unfired cement encaustic tiles, commonly six, eight or ten inches square and about eighteen to twenty-two millimetres thick, whose pattern is a solid three-to-five-millimetre layer of coloured cement rather than a surface glaze, so it does not wear off. They are designed as modular sets: a field tile whose quarter-motifs join across four tiles into a larger rosette or lotus medallion, matching border tiles and corner tiles, so that a mansion hall is planned like a carpet. The motif repertoire mixes Victorian and Mediterranean cement-tile geometry, stars, interlaced squares, checkerboards and Maltese crosses, with Tamil floral and temple motifs such as the lotus, kolam-like dot grids, creepers and mango leaf, in oxblood red, ochre, bottle green, indigo and black on cream. Each pattern is held in a brass stencil, a cellular cutter of thin brass strip bent and soldered freehand by the workshop master, which is the workshop's most valued property.",
        "summary_ta": "ஆத்தங்குடிக் கைவினையின் இறுதிப் பொருள்களும் அவற்றை வரையும் கருவியும். இக்கற்கள் சுடாத சிமெண்ட் வண்ணக் கற்கள்; பொதுவாக ஆறு, எட்டு அல்லது பத்து அங்குலச் சதுரம், பதினெட்டு முதல் இருபத்திரண்டு மில்லிமீட்டர் தடிமன். வடிவம் மேல் மெருகு அல்ல; மூன்று முதல் ஐந்து மில்லிமீட்டர் ஆழமான வண்ணச் சிமெண்ட் அடுக்கு, எனவே தேய்ந்து போவதில்லை. நான்கு கற்கள் சேர்ந்தால் பெரிய தாமரை அல்லது பூ வட்டம் உருவாகும் வகையில் நடுக்கல், ஓரக்கல், மூலைக்கல் என்று தொகுப்பாக வடிவமைக்கப்படுகின்றன; மாளிகைக் கூடம் ஒரு கம்பளம் போலத் திட்டமிடப்படுகிறது. விக்டோரியன், மத்தியதரைக் கடல் வடிவியலும் தாமரை, கோலப் புள்ளி, கொடி, மாவிலை போன்ற தமிழ் வடிவங்களும் கலந்துள்ளன. ஒவ்வொரு வடிவமும் பட்டறைத் தலைவர் கையால் வளைத்துப் பற்றவைத்த மெல்லிய பித்தளைப் பட்டை அச்சில் உள்ளது; அதுவே பட்டறையின் மதிப்புமிக்க சொத்து.",
        "sources": [
            "Survey of Floor Tile Patterns in Nattukottai Chettiar Mansions of Athangudi, Kanadukathan and Karaikudi",
            "Oral Testimony of Athangudi Brass Stencil Makers",
            "Comparative Catalogue of Victorian Encaustic and Mediterranean Cement Tile Motifs"
        ],
        "content": """
# Athangudi Geometric & Floral Patterned Encaustic Tiles and Brass Stencils

## 1. What the Tile Is

An **Athangudi tile** is an **unfired cement encaustic tile**. "Encaustic" here is used in the trade sense of a tile whose **pattern is inlaid through a depth of material** rather than printed or glazed on the surface — the pattern is a **solid layer of coloured cement 3–5 mm deep** over a sand-cement body. The tile can be worn down by a couple of millimetres and **the pattern is still there**.

Standard formats:

| Format | Typical use |
|---|---|
| 6 × 6 in (≈150 mm) | Borders, verandahs, small rooms |
| 8 × 8 in (≈200 mm) | General floors, the most common size |
| 10 × 10 in, 12 × 12 in | Halls, modern villas |
| Hexagons and rectangles | Specialty borders and skirting |

Thickness is about **18–22 mm**; weight about **1.5–2 kg** for an 8-inch tile.

## 2. The Modular Floor

Athangudi floors are **designed, not tiled**. A pattern set typically comprises:

- **Field tiles (nadu-kal)** — each carrying a quarter or half motif, so that **four tiles join into a larger rosette, lotus or star medallion**, and the whole room reads as a continuous lattice;
- **Border tiles (ora-kal)** — running bands of creeper, wave, key-fret or chain;
- **Corner tiles (moolai-kal)** — turning the border;
- **Plain tiles** in a solid colour to frame and rest the eye.

A Chettinad hall (**valavu**) or passage was laid out **like a carpet**, the border following the room's walls and the field centred on the axis of the main door.

## 3. The Motif Repertoire

Two traditions meet in one floor:

- **European cement-tile geometry** — eight-pointed stars, interlaced squares, checkerboards, Maltese crosses, fleur-de-lis and Victorian rosettes — reflecting the imported Italian, Spanish, English and later Japanese tiles that the Nattukottai Chettiars first brought home;
- **Tamil floral and ritual motifs** — the **lotus (thamarai)**, **kolam-like dot-and-loop grids**, **mango leaf (maavilai)**, **creepers (kodi)**, temple-car wheels and **lamps**.

The classic palette is **oxblood red, ochre-mustard, bottle green, indigo and black on cream**, all mineral oxide colours, with modern workshops adding pastels and pinks.

## 4. The Brass Stencil (Achu)

Each pattern lives in its **brass stencil (pithalai achu)** — a cellular cutter made of **thin brass strip (about 0.5–1 mm)** bent with pliers to the drawn design and **soldered at the junctions**, fixed inside a light outer square sized to fall within the tile frame, sometimes with a small handle bar across the top for lifting. One stencil cell = one colour pour.

Brass is chosen because it **does not rust in wet cement**, holds a crisp bend, can be **soldered and repaired**, and stays smooth so the slurry releases cleanly on the lift. A stencil serves for **thousands of tiles**.

Stencil-making is the **master's skill**: the design is drawn on paper at full size, the strip bent freehand to it, and the stencil tried and trued on glass. A workshop's stock of stencils — often **dozens to hundreds of patterns**, some inherited from grandfathers — is its **catalogue and its capital**, and patterns are recognised by buyers by workshop.

See also [[artifact-sheet-glass-casting-beds-and-perforated-brass-divider-frames]].
"""
    },
    {
        "slug": "artifact-sheet-glass-casting-beds-and-perforated-brass-divider-frames",
        "file": "artifact-sheet-glass-casting-beds-and-perforated-brass-divider-frames.md",
        "category": "artifact",
        "name_en": "Sheet Glass Casting Beds & Perforated Brass Divider Frames",
        "name_ta": "கண்ணாடித் தட்டு வார்ப்புப் படுக்கைகளும் துளையிட்ட பித்தளைப் பிரிப்புச் சட்டங்களும்",
        "era": "Colonial Era to Modern Era",
        "year_start": 1900,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The working bench equipment of an Athangudi tile workshop, as distinct from the tiles and patterns themselves. The casting bed is a waist-high masonry or timber bench topped with thick sheets of plate or float glass, each a little larger than a tile, levelled with a spirit level and greased with oil before every pour; a chipped or scratched glass prints its flaw on every tile, so glasses are rotated, ground flat and replaced. On the glass stands the tile frame, a hinged or split square mould of iron or brass with a removable collar that sets the tile's size and thickness and opens at a corner pin so the green tile can be released without cracking. Inside it sit the divider frames: brass cell walls and outer rims, perforated with small holes or slots along the top for gripping and drainage and for screwing on a lifting bar, sized to clear the frame by a few millimetres. With them go the pouring cups and spouted tins for colour slurry, sieves for pigment and sand, wooden tamping floats, steel trowels, and the stacking spacers for the curing tank.",
        "summary_ta": "ஆத்தங்குடித் தரைக்கல் பட்டறையின் வேலைமேசைக் கருவிகள். இடுப்பு உயர செங்கல் அல்லது மர மேசையின் மேல் கல்லைவிடச் சற்றுப் பெரிய தடித்த கண்ணாடித் தட்டுகள் மட்டம் பார்த்து வைக்கப்பட்டு, ஒவ்வொரு ஊற்றலுக்கும் முன் எண்ணெய் பூசப்படுகின்றன; கீறலோ உடைவோ உள்ள கண்ணாடி ஒவ்வொரு கல்லிலும் அந்தக் குறையைப் பதிக்கும் என்பதால் அவை மாற்றப்படுகின்றன. கண்ணாடி மேல் கல்லின் அளவையும் தடிமனையும் நிர்ணயிக்கும், மூலையில் ஆணி திறந்து பச்சைக் கல்லை விடுவிக்கும் இரும்பு அல்லது பித்தளைச் சதுரச் சட்டம். அதனுள் பித்தளைப் பிரிப்புச் சட்டங்கள்; பிடிக்கவும் தூக்கும் கம்பி பொருத்தவும் மேல் விளிம்பில் சிறு துளைகள் இடப்பட்டவை. கூடவே வண்ணக் குழம்பு ஊற்றும் மூக்குக் கோப்பைகள், சல்லடைகள், மர அழுத்துக் கட்டைகள், கரண்டிகள், தொட்டியில் அடுக்கும் இடைவெளிக் கட்டைகள்.",
        "sources": [
            "Field Inventory of Tools in Athangudi Tile Workshops",
            "Oral Testimony of Athangudi Workshop Masters on Frame and Glass Maintenance",
            "Technical Notes on Hand-Made Cement Tile Moulds and Presses"
        ],
        "content": """
# Sheet Glass Casting Beds & Perforated Brass Divider Frames

The tiles are famous; the **bench** that makes them is not. Yet every quality of an Athangudi tile — its flatness, its gloss, its square edges, its crisp colour lines — is set by a handful of tools on the workshop bench.

## 1. The Casting Bed (Kannaadi Padukkai)

A **waist-high bench of brick and cement or heavy timber**, often under a thatched or tin-roofed shed open on the sides for air. On it, in a row, lie **sheets of thick glass**:

- **Thickness** about **8–12 mm** — thick enough not to flex or crack under tamping;
- **Size** a little larger than the tile, so the frame sits wholly on glass;
- **Levelled** with a spirit level and bedded on sand or mortar so it cannot rock;
- **Oiled** with a rag before every pour to release the cement.

Because the tile face is a **cast of the glass**, a **scratch, chip or pit in the glass prints on every tile**. Glasses are inspected daily, rotated, and replaced when worn. In the early days plate glass came through the same import trade that brought Belgian mirrors and chandeliers to Chettinad mansions.

## 2. The Tile Frame (Chattam)

The **frame** is an open square mould of **iron or brass**, machined true, which sets the tile's **size and thickness**. It is usually **hinged or split at one corner with a locking pin**, or made with a **removable top collar**, so that after a day it can be **opened outward** and the green tile freed without dragging its edges. Frames are kept square with a try-square; an out-of-square frame produces tiles that will not butt.

## 3. The Perforated Brass Divider Frames

Inside the tile frame sits the **brass divider frame** — the stencil of [[artifact-athangudi-geometric-floral-patterned-encaustic-tiles-and-brass-stencils]] seen as a tool:

- An **outer rim** that clears the tile frame by a few millimetres;
- **Cell walls** of thin brass strip, soldered to the rim and to each other;
- **Perforations** — small holes or slots along the upper edge of the rim and bars, used to **screw or wire on a lifting bar**, to give the fingers purchase, and to let trapped air and slurry escape so cells fill evenly;
- A **lifting handle** across the top for the straight vertical lift.

## 4. Pouring and Packing Tools

| Tool | Use |
|---|---|
| Spouted tins and small cups | Pouring each colour slurry into its cell |
| Mixing tins, one per colour | Colour slurry kept separate all day |
| Fine sieves | Sifting pigment, white cement and fine sand |
| Wooden tamping float | Packing the backfill into corners |
| Steel trowel and straight-edge | Striking the back level with the frame |
| Spacers and boards | Stacking green tiles in the thotti and on racks |

## 5. The Hydraulic Press Question

Industrial cement tiles in Europe were compacted in **hydraulic presses**. Most Athangudi workshops historically **did not use a press** — the backfill is hand-tamped — and the "hydraulic" of the craft is the **hydraulic cement and water curing**, not a machine. Some modern units add a small screw or lever press for uniformity.
"""
    },
    {
        "slug": "concept-hydraulic-cement-sand-matrix-crystallization-and-oxide-pigment-interfacial-bonding",
        "file": "concept-hydraulic-cement-sand-matrix-crystallization-and-oxide-pigment-interfacial-bonding.md",
        "category": "concept",
        "name_en": "Hydraulic Cement-Sand Matrix Crystallization & Oxide Pigment Interfacial Bonding",
        "name_ta": "நீரியல் சிமெண்ட்-மணல் கலவையின் படிகமாதலும் ஆக்சைடு வண்ணத் துகள்களின் இடைமுகப் பிணைப்பும்",
        "era": "Modern Era",
        "year_start": 1900,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The materials science of why an unfired Athangudi tile works. Portland cement is hydraulic: its alite and belite (tricalcium and dicalcium silicate) react with water to form an interlocking gel of calcium silicate hydrate with plates of portlandite and needles of ettringite, which grows into and around sand grains and pigment particles and binds them without heat. Mineral oxide pigments such as haematite, goethite, chromium oxide and cobalt aluminate are chemically inert and alkali-stable at pH above twelve and lightfast, so they are not dissolved or bleached but mechanically locked inside the hydrate matrix; their loading is kept below roughly ten percent of cement weight, beyond which strength falls. The colour coat and the sand backfill bond into one body because the dry sprinkle lowers the face's water-cement ratio and both layers hydrate together underwater, leaving no cold joint. The glass face reproduces a dense, low-porosity cement skin. Efflorescence, crazing and colour bleed are explained by water movement, drying shrinkage and unequal slurry consistency.",
        "summary_ta": "சுடாத ஆத்தங்குடிக் கல் ஏன் உறுதியாக உள்ளது என்பதன் பொருள் அறிவியல். போர்ட்லாந்து சிமெண்ட் நீரியல் தன்மையுடையது; அதன் ட்ரைகால்சியம், டைகால்சியம் சிலிகேட்டுகள் நீருடன் வினைபுரிந்து கால்சியம் சிலிகேட் ஹைட்ரேட் ஜெல், போர்ட்லாண்டைட் தகடுகள், எட்ரிங்கைட் ஊசிகள் என ஒன்றோடொன்று பின்னிய அமைப்பை உருவாக்கி, வெப்பமின்றி மணல், வண்ணத் துகள்களைச் சுற்றி வளர்ந்து பிணைக்கின்றன. ஹேமடைட், கோதைட், குரோமியம் ஆக்சைடு, கோபால்ட் அலுமினேட் போன்ற கனிம ஆக்சைடு வண்ணங்கள் வேதியியல் ரீதியாகச் செயலற்றவை, பன்னிரண்டுக்கு மேற்பட்ட காரத்தன்மையிலும் ஒளியிலும் நிலைப்பவை; எனவே கரையாமல் ஹைட்ரேட் வலையில் பூட்டப்படுகின்றன. வண்ணம் சிமெண்ட் எடையில் சுமார் பத்து விழுக்காட்டுக்குக் குறைவாக வைக்கப்படுகிறது. உலர் தூவல் முக அடுக்கின் நீர்-சிமெண்ட் விகிதத்தைக் குறைப்பதாலும் இரு அடுக்குகளும் நீருக்குள் ஒன்றாகக் கெட்டிப்படுவதாலும் இடைமுகப் பிளவு இல்லாமல் ஒரே உடலாகின்றன. உப்புப் பூப்பு, வெடிப்பு, வண்ணக் கசிவு ஆகியவை நீர் நகர்வு, உலர் சுருக்கம், சமமற்ற குழம்புப் பதம் ஆகியவற்றால் விளக்கப்படுகின்றன.",
        "sources": [
            "Taylor, H. F. W., Cement Chemistry (2nd ed., 1997)",
            "EN 12878: Pigments for the Colouring of Building Materials Based on Cement and/or Lime",
            "Studies on Water-Cement Ratio, Curing Regime and Surface Durability of Cement Tiles"
        ],
        "content": """
# Hydraulic Cement-Sand Matrix Crystallization & Oxide Pigment Interfacial Bonding

An Athangudi tile is **colour locked in stone that was never heated**. Understanding why that works — and why it sometimes fails — is a matter of cement chemistry, pigment chemistry, and the physics of two wet layers becoming one.

## 1. A Hydraulic Binder

**Portland cement** is a **hydraulic** binder: it hardens by reacting with water, and it hardens **under water**. Its main clinker phases are:

| Phase | Formula (cement notation) | Role |
|---|---|---|
| Alite | C3S, tricalcium silicate | Early strength, first days to weeks |
| Belite | C2S, dicalcium silicate | Later strength, weeks to years |
| Aluminate | C3A | Fast reaction; controlled by gypsum |
| Ferrite | C4AF | Minor; colours grey cement |

With water the silicates form **calcium silicate hydrate (C-S-H)** — a nanoscale, poorly crystalline gel that is the actual glue — plus hexagonal plates of **portlandite, Ca(OH)2**. The aluminate with gypsum forms needles of **ettringite**. These hydrates **grow outward from each cement grain into the water-filled space**, interlocking with each other and **enveloping sand grains and pigment particles**. Strength is the density of that interlocked network.

## 2. Why the Water Tank Matters

Hydration consumes water and the reaction slows drastically if relative humidity in the pores falls below about **80 %**. A thin tile in dry wind loses water from its face first — exactly where the colour coat is. **Submersion curing** keeps every pore saturated, so hydration continues until the capillary pores are filled with gel. The result is lower **porosity**, lower **water absorption**, higher **abrasion resistance**, and less **drying shrinkage cracking**.

## 3. Pigments: Inert Guests, Not Dyes

A pigment for cement must survive a **pH above 12.5**, be **insoluble**, **lightfast**, and not interfere with the set. **Mineral oxides** satisfy all three:

- **Red iron oxide** (haematite, α-Fe2O3), **yellow iron oxide** (goethite, α-FeOOH), **black iron oxide** (magnetite, Fe3O4);
- **Chromium oxide green** (Cr2O3);
- **Cobalt blue** (CoAl2O4) or **ultramarine**;
- **Titanium dioxide** for whites, with **white cement** as the base.

Organic dyes and many earth colours bleach or bleed in alkali. Oxides are sub-micron particles that **coat the cement grains and are then entombed by growing C-S-H** — a **mechanical and physical, not chemical, bond**. Because they add surface area without binding, loading is held to **under ~10 % of cement weight** (the saturation point in standards such as EN 12878); beyond it, colour deepens little while strength drops. **White cement** gives clean, bright colours because grey cement's ferrite phase dulls them.

## 4. One Body, Not Two Layers

The colour coat is wet; the backfill is semi-dry. Two mechanisms prevent a **cold joint** between them:

1. The **dry sprinkle** of cement and sand draws free water out of the colour coat, **lowering its water–cement ratio** (giving a denser face) and providing dry cement at the interface that hydrates with water from both sides.
2. Both layers are cast **within minutes** and **cure together under water**, so hydrates grow continuously across the interface.

## 5. The Glass-Cast Skin

Cast against smooth glass, the face forms a **cement-rich, fine-particle skin** with almost no surface voids — the "wall effect." It is dense, low in porosity and glossy, and wears to a burnish rather than abrading to grit.

## 6. Defects Explained

| Defect | Cause |
|---|---|
| White bloom (efflorescence) | Ca(OH)2 carried to surface by evaporating water, carbonating to CaCO3 |
| Hairline crazing | Rapid surface drying; sun on green tiles |
| Colour bleed at pattern lines | Slurries of unequal consistency; slow or tilted stencil lift |
| Delamination | Colour coat too wet or allowed to skin before backfill |
| Dusting face | Under-curing; excess water in colour slurry |
"""
    },
    {
        "slug": "concept-athangudi-chettinad-local-clay-sand-alluvial-terroir-and-merchant-mansion-architecture",
        "file": "concept-athangudi-chettinad-local-clay-sand-alluvial-terroir-and-merchant-mansion-architecture.md",
        "category": "concept",
        "name_en": "Athangudi Chettinad Local Clay-Sand Alluvial Terroir & Merchant Mansion Architecture",
        "name_ta": "ஆத்தங்குடி செட்டிநாட்டின் உள்ளூர் களிமண்-மணல் வண்டல் நிலவியலும் வணிகர் மாளிகைக் கட்டிடக்கலையும்",
        "era": "Colonial Era to Modern Era",
        "year_start": 1850,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Why the tile craft took root in the dry Chettinad plateau of Sivaganga and Pudukkottai rather than near a cement factory. The country is a red lateritic and sandy upland between the Vaigai and the Pambar, with seasonal streams and hundreds of rain-fed tanks, ooranis and temple tanks whose beds and stream channels yield clean, sharp, well-graded sand, and whose red earth gave the brick and tile kilns of the region. Athangudi workshops attribute part of their tiles' quality to this local sand. The demand side was architecture: between about 1850 and 1940 the Nattukottai Chettiar bankers, enriched by moneylending in Burma, Ceylon, Malaya and Indochina, built thousands of palatial houses across the seventy-five or ninety-six Chettinad villages, aligned on a grid of streets, with a thinnai porch, a pillared front hall, an open central courtyard, the valavu, ringed by Burma teak columns, egg-white lime plaster walls, and vast floor areas that were first laid with imported Italian, English and Japanese tiles and then with locally poured Athangudi tiles that replicated and outlasted them.",
        "summary_ta": "சிமெண்ட் தொழிற்சாலை அருகில் இல்லாமல், சிவகங்கை-புதுக்கோட்டையின் வறண்ட செட்டிநாட்டு மேட்டு நிலத்தில் இந்தக் கைவினை ஏன் வேரூன்றியது என்பது. வைகைக்கும் பாம்பாறுக்கும் இடையிலான செம்மண் சரளை, மணல் மேட்டு நிலம் இது; பருவகால ஓடைகளும் நூற்றுக்கணக்கான மழைநீர்க் கண்மாய்கள், ஊருணிகள், கோவில் குளங்களும் சுத்தமான கூர்மையான மணலைத் தருகின்றன; செம்மண் செங்கல், ஓடு சூளைகளுக்கு ஆதாரம். ஆத்தங்குடிப் பட்டறைகள் தங்கள் கல்லின் தரத்தில் ஒரு பகுதியை இந்த உள்ளூர் மணலுக்குக் காரணமாகக் கூறுகின்றன. தேவைப் பக்கம் கட்டிடக்கலை: ஏறத்தாழ 1850 முதல் 1940 வரை பர்மா, இலங்கை, மலேயா, இந்தோசீனாவில் வட்டித் தொழிலால் செல்வம் பெற்ற நாட்டுக்கோட்டை நகரத்தார் செட்டிநாட்டு ஊர்களில் ஆயிரக்கணக்கான மாளிகைகளைக் கட்டினர்; திண்ணை, தூண் கூடம், நடுவில் திறந்த முற்றம் சூழ்ந்த வளவு, பர்மா தேக்குத் தூண்கள், முட்டை வெள்ளைச் சுண்ணாம்புச் சுவர்கள், இறக்குமதி இத்தாலிய, ஆங்கில, ஜப்பானிய ஓடுகள், பின்னர் அவற்றைப் பின்பற்றி மிஞ்சிய உள்ளூர் ஆத்தங்குடிக் கற்கள் கொண்ட பரந்த தரைகள்.",
        "sources": [
            "Muthiah, S., Meyappan, M. and Ramaswamy, V., The Chettiar Heritage (2000)",
            "Geological Survey of India Notes on the Laterite and Sedimentary Formations of Sivaganga and Pudukkottai",
            "Architectural Surveys of Chettinad Settlements for World Heritage Tentative Listing"
        ],
        "content": """
# Athangudi Chettinad Local Clay-Sand Alluvial Terroir & Merchant Mansion Architecture

Athangudi is a village of a few thousand people with no cement plant, no glassworks and no pigment mine. That its tiles came to floor half of Chettinad, and then villas and hotels across India and abroad, is explained by two things in the same landscape: **the sand underfoot** and **the mansions overhead**.

## 1. The Land

Chettinad lies on the **dry red upland of Sivaganga and Pudukkottai districts**, between the **Vaigai** to the south-west and the **Pambar** and **Vellar** to the north-east. The country is a mosaic of:

- **Red lateritic gravel and sandy loam** on the rises, with scrub and palmyra — the **mullai** register of dry woodland and pasture;
- **Rain-fed tanks (kanmai), village ponds (oorani) and temple tanks** in the hollows, and **paddy** below their bunds — the **marutham** register;
- **Seasonal streams** whose beds carry **clean, angular, well-graded quartz sand**, washed of clay by the monsoon flush.

The Nagarathar settlements are famous for their **water engineering**: each village was planned around tanks fed by channels from the surrounding catchment, and their desilting threw up both clay and sand.

## 2. Why the Sand Matters

A cement tile's backfill is mostly **sand**, and its quality sets the tile's strength. Athangudi masters say plainly that **the local sand is part of the recipe**. Materials science agrees in general terms: **sharp, clean, well-graded sand** packs densely, needs less water and cement paste to fill its voids, and bonds better than rounded, silty or clay-coated sand. Fine sieved fractions of the same sand go into the **colour slurry**.

The same **red earth** fed the region's **brick and Mangalore-type roof tile kilns**, so the building trades — masons, kiln-men, carpenters, plasterers — were already concentrated here.

## 3. The Merchant Mansions

The demand came from the **Nattukottai Chettiars (Nagarathar)**, a banking caste whose moneylending networks in **Burma, Ceylon, Malaya, Singapore, Saigon and beyond** peaked between about **1850 and 1930**. They poured their wealth into **palatial houses (veedu)** across the **seventy-five to ninety-six Chettinad villages** — Karaikudi, Kanadukathan, Kothamangalam, Pallathur, Devakottai, Athangudi and others.

A typical Chettinad mansion:

1. **Thinnai** — raised street-front porch;
2. **Pattasalai / front hall** — a pillared reception space;
3. **Valavu** — the great **open central courtyard**, ringed by colonnades of **Burma teak** or granite pillars, with rooms for each married son off it;
4. Successive inner courtyards for dining, kitchens and stores;
5. Walls of **muttai chunnam**, lime plaster burnished with egg white to a marble gloss;
6. **Belgian glass**, Italian marble, English cast iron, and acres of **floor**.

The **Athangudi Palace** (Lakshmi House) of the village itself is one of the region's showpiece mansions.

## 4. From Import to Local Craft

The earliest grand floors were laid with **imported tiles** — Italian and Spanish cement tiles, English encaustics, and later **Japanese majolica wall tiles**. Local masons learned to **replicate cement tiles by hand on glass** with local sand and cement, and the result — cheaper, repairable, made to order, and as durable — became the **Athangudi tile**. The courtyards, verandahs and halls of the mansions were its first market and remain its showroom.

See [[place-athangudi-ancient-chettinad-tile-haven]].
"""
    },
    {
        "slug": "concept-classical-to-colonial-chettinad-merchant-craft-guilds-and-artisan-lineage-lore",
        "file": "concept-classical-to-colonial-chettinad-merchant-craft-guilds-and-artisan-lineage-lore.md",
        "category": "concept",
        "name_en": "Classical to Colonial Chettinad Merchant Craft Guilds & Artisan Lineage Lore",
        "name_ta": "சங்க காலம் முதல் காலனிய காலம் வரை செட்டிநாட்டு வணிகக் கைவினைக் குழுக்களும் கைவினைஞர் மரபுக் கதைகளும்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The long frame in which the Athangudi tile makers sit: the Tamil relationship between merchant patrons and artisan lineages. Sangam poems already name the vanikar merchants of the Kaveri port of Puhar, and medieval inscriptions record the great itinerant merchant bodies, the Ainnurruvar or Five Hundred of Ayyavole, the Manigramam and the Nanadesi, who endowed temples and protected artisans. Nagarathar tradition traces the Nattukottai Chettiars from Kaveripoompattinam to the Pandya country, where they organised as nine temple clans, the koils of Ilayathangudi, Mathur, Vairavanpatti, Iraniyur, Pillayarpatti, Nemam, Iluppaikudi, Soorakudi and Velangudi. Through them a patronage system grew in which mansion building employed hereditary stapathi masons, Achari carpenters and metalworkers, plasterers, and in the twentieth century tile makers. Athangudi tile workshops are family concerns in which brass stencils, recipes and pattern books pass from father to son, apprentices learn by pouring for years before cutting a stencil, and a master's patterns are recognised as a lineage signature.",
        "summary_ta": "ஆத்தங்குடித் தரைக்கல் கைவினைஞர்கள் அமையும் நீண்ட வரலாற்றுச் சட்டகம்: வணிகப் புரவலர்களுக்கும் கைவினைக் குடிகளுக்குமான தமிழ் உறவு. சங்கப் பாடல்கள் காவிரிப்பூம்பட்டினத்தின் வணிகரைக் குறிப்பிடுகின்றன; இடைக்காலக் கல்வெட்டுகள் ஐந்நூற்றுவர், மணிக்கிராமம், நானாதேசி போன்ற பெரும் வணிகக் குழுக்கள் கோவில்களுக்குக் கொடை அளித்துக் கைவினைஞர்களைக் காத்ததைப் பதிவு செய்கின்றன. நகரத்தார் மரபு நாட்டுக்கோட்டைச் செட்டியார்களைக் காவிரிப்பூம்பட்டினத்திலிருந்து பாண்டிய நாட்டுக்கு வந்தவர்களாகக் கூறுகிறது; அங்கு இளையாத்தங்குடி, மாத்தூர், வைரவன்பட்டி, இரணியூர், பிள்ளையார்பட்டி, நேமம், இலுப்பைக்குடி, சூரக்குடி, வேலங்குடி என ஒன்பது கோவில் பிரிவுகளாக அமைந்தனர். மாளிகைக் கட்டுமானம் பரம்பரை ஸ்தபதிகள், ஆசாரித் தச்சர், உலோகக் கைவினைஞர், சுண்ணாம்புக் கலைஞர், இருபதாம் நூற்றாண்டில் தரைக்கல் செய்வோரைப் பணியமர்த்தியது. ஆத்தங்குடிப் பட்டறைகள் குடும்பத் தொழில்கள்; பித்தளை அச்சுகளும் கலவை முறைகளும் தந்தையிடமிருந்து மகனுக்குச் செல்கின்றன.",
        "sources": [
            "Rudner, D. W., Caste and Capitalism in Colonial India: The Nattukottai Chettiars (1994)",
            "South Indian Inscriptions on the Ainnurruvar, Manigramam and Nanadesi Merchant Bodies",
            "Oral Genealogies of Athangudi Tile-Making Families"
        ],
        "content": """
# Classical to Colonial Chettinad Merchant Craft Guilds & Artisan Lineage Lore

The Athangudi tile is a twentieth-century object, but the social machine that produced it — **rich merchant patrons commissioning hereditary artisan lineages** — is among the oldest institutions in Tamil history.

## 1. Sangam Merchants

The Sangam corpus and the epic **Silappadikaram** (c. 5th–6th century CE) portray **Puhar (Kaveripoompattinam)**, the Chola port at the Kaveri mouth, as a city of **vanikar** merchants and of artisans in their own streets — goldsmiths, weavers, bronze-workers, painters. **Kovalan**, the epic's hero, is himself a merchant's son. Merchant wealth and artisan skill already lived side by side.

## 2. Medieval Merchant Bodies

From about the **9th to the 13th century**, inscriptions across South India and South-East Asia record great **merchant corporations**:

- The **Ainnurruvar** — the "Five Hundred" of **Ayyavole** (Aihole);
- The **Manigramam**;
- The **Nanadesi** — "of many countries";
- The **Anjuvannam**, associated with West Asian traders.

These bodies **endowed temples, built tanks and rest-houses, and maintained guards and craftsmen**. Their pattern — trade profits converted into **religious and civic building** — is the one the Nagarathar would follow.

## 3. Nagarathar Origin Lore

Nagarathar tradition holds that the community lived at **Kaveripoompattinam**, left after floods and royal displeasure, and was settled by a **Pandya king** in the dry country now called **Chettinad**. There they organised into **nine temple clans (koil)**, each centred on a shrine:

1. **Ilayathangudi**, 2. **Mathur**, 3. **Vairavanpatti**, 4. **Iraniyur**, 5. **Pillayarpatti**, 6. **Nemam**, 7. **Iluppaikudi**, 8. **Soorakudi**, 9. **Velangudi**.

Clan membership governs marriage and temple duty; the clan temples themselves were renovated lavishly with overseas profits.

## 4. The Colonial Boom and Its Artisans

As **bankers to Burma, Ceylon, Malaya and Indochina** under the British Empire, the Nattukottai Chettiars accumulated enormous capital between **1850 and 1930**, much of it spent at home. Every mansion and temple renovation employed:

- **Stapathis and kal-thachar** — hereditary masons and stone-carvers;
- **Achari** lineages — carpenters carving teak doors and pillars, and brass and bell-metal workers;
- **Chunnam** plasterers burnishing egg-white lime;
- From the early 1900s, **tile makers** — who began by copying imported cement tiles.

## 5. Lineage in the Workshop

Athangudi workshops are **family concerns**, often named for a founder. What passes down:

- **Brass stencils** — the most valued inheritance; some in use for three generations;
- **Pattern books and drawings**, and the memory of which mansion has which floor;
- **Mix recipes** — pigment ratios, slurry consistency, sand source;
- **Hand skill** — apprentices **pour and lift for years** before they are allowed to **bend a stencil**.

Buyers recognise a master's patterns as a **lineage signature**. When Chettinad's fortunes collapsed after the **Burma expulsions of the 1930s–1960s**, the craft shrank; its revival from the **1990s** came with heritage tourism, hotel and villa demand, and design interest in handmade tiles.

See [[institution-athangudi-traditional-tile-makers-guilds-and-chettinad-artisan-workshops]].
"""
    },
    {
        "slug": "institution-athangudi-traditional-tile-makers-guilds-and-chettinad-artisan-workshops",
        "file": "institution-athangudi-traditional-tile-makers-guilds-and-chettinad-artisan-workshops.md",
        "category": "institution",
        "name_en": "Athangudi Traditional Tile Makers' Guilds & Chettinad Artisan Workshops",
        "name_ta": "ஆத்தங்குடி பாரம்பரியத் தரைக்கல் தயாரிப்பாளர் சங்கங்களும் செட்டிநாட்டுக் கைவினைப் பட்டறைகளும்",
        "era": "Colonial Era to Modern Era",
        "year_start": 1920,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The working organisation of the craft today: a cluster of small family-run tile units in and around Athangudi village near Karaikudi, each with a shed of casting benches, water curing tanks, a stacking yard and a showroom of sample boards. A unit typically employs a handful to a few dozen workers, including women who mix colour slurry and pour, men who tamp backfill and handle tanks, and the master who keeps the stencils and takes orders. Production is mostly made to order by the square foot from pattern catalogues, with an experienced pourer making perhaps a hundred or so tiles a day. Units sell directly to homeowners, architects, heritage hotels and exporters, and coordinate informally on prices and labour. Their recurring problems are rising cement and pigment costs, competition from cheap factory vitrified tiles and machine-made copies sold under the Athangudi name, labour shortage as young people leave, and the need for collective branding; craft development agencies, NGOs and design schools have run training, documentation and cluster programmes with them.",
        "summary_ta": "இன்றைய கைவினையின் அமைப்பு: காரைக்குடி அருகே ஆத்தங்குடியிலும் சுற்றுப்புறங்களிலும் உள்ள சிறிய குடும்பத் தரைக்கல் அலகுகளின் தொகுப்பு; ஒவ்வொன்றிலும் வார்ப்பு மேசைக் கொட்டகை, நீர்த் தொட்டிகள், அடுக்கும் முற்றம், மாதிரிப் பலகைகள் கொண்ட காட்சியறை உள்ளன. ஒரு அலகில் சிலர் முதல் சில பத்துப் பேர் வரை பணிபுரிகின்றனர்; வண்ணக் குழம்பு கலந்து ஊற்றும் பெண்கள், கலவை அழுத்தித் தொட்டிகளைக் கையாளும் ஆண்கள், அச்சுகளைக் காத்து ஆணை பெறும் தலைவர். உற்பத்தி பெரும்பாலும் வடிவப் பட்டியலிலிருந்து சதுர அடிக் கணக்கில் ஆணைப்படி. வீட்டு உரிமையாளர், கட்டிடக் கலைஞர், பாரம்பரிய விடுதிகள், ஏற்றுமதியாளர்களுக்கு நேரடியாக விற்கின்றனர். சிமெண்ட், வண்ண விலை உயர்வு, மலிவான தொழிற்சாலைக் கற்கள், ஆத்தங்குடிப் பெயரில் விற்கப்படும் இயந்திரப் போலிகள், இளைஞர் வெளியேற்றத்தால் தொழிலாளர் பற்றாக்குறை ஆகியவை அவற்றின் சிக்கல்கள்; கைவினை மேம்பாட்டு அமைப்புகள், தொண்டு நிறுவனங்கள், வடிவமைப்புப் பள்ளிகள் பயிற்சியும் ஆவணமாக்கலும் நடத்தியுள்ளன.",
        "sources": [
            "Craft Cluster Documentation of Athangudi Tile Units, Sivaganga District",
            "Interviews with Athangudi Tile Workshop Owners and Workers",
            "Design School Field Studies on Chettinad Crafts"
        ],
        "content": """
# Athangudi Traditional Tile Makers' Guilds & Chettinad Artisan Workshops

There is no single Athangudi tile factory. The craft lives in a **cluster of small family workshops** in and around **Athangudi village**, a short drive from **Karaikudi**, together with a few units in neighbouring villages and towns.

## 1. Anatomy of a Workshop

| Space | What happens |
|---|---|
| **Casting shed** | Rows of glass-topped benches; pouring, sprinkling, backfilling |
| **Curing tanks (thotti)** | Green tiles submerged for days |
| **Stacking yard** | Shaded racks for air curing up to three weeks |
| **Store** | Cement bags, pigment tins, sieved sand heaps, frames |
| **Stencil room or chest** | The brass stencils — locked, the master's domain |
| **Showroom** | Sample boards of laid patterns; colour charts |

## 2. Division of Labour

- **The master (mudhalali / aasan)** — keeps the stencils, designs and bends new ones, fixes colour recipes, takes orders and supervises quality.
- **Pourers** — often **women**, who mix colour slurry and fill the stencil cells; pouring is the most skilled repetitive task, and an experienced pourer works on the order of **a hundred or so tiles a day**.
- **Backfillers and tank hands** — usually men, who mix and tamp the sand-cement back, demould, carry and stack.
- **Apprentices** — relatives and village youth learning by sieving, mixing and carrying before they pour.

Workforces range from a **handful to a few dozen** per unit.

## 3. How the Business Works

- **Made to order**, priced **by the square foot**, from catalogues of standard patterns; customers can request **custom colours and new stencils**.
- Orders from **homeowners, architects, heritage hotels, resorts, interior designers** across Tamil Nadu, India and abroad; lead times of weeks for large jobs.
- Units **coordinate informally** — on prices, on lending labour in peak season, on referrals — rather than through a formal chartered guild, though owners have organised associations to represent the cluster.

## 4. Pressures

1. **Rising input costs** — cement, white cement and imported oxide pigments.
2. **Competition** — cheap factory **vitrified and ceramic tiles**; and **machine-pressed copies** sold under the "Athangudi" name, which damage the reputation of the hand-poured product.
3. **Labour** — young people leaving for Karaikudi, Chennai and the Gulf; the work is wet, physical and slow.
4. **Branding** — the need for collective marks of origin and standards so buyers can tell hand-made from imitation.

## 5. Support and Revival

Craft development agencies, NGOs, banks and **design and architecture schools** have run **documentation, training, design-diversification and cluster-development** programmes with the units, and heritage-conscious architects have made Athangudi floors a signature of contemporary South Indian design.

See [[concept-classical-to-colonial-chettinad-merchant-craft-guilds-and-artisan-lineage-lore]].
"""
    },
    {
        "slug": "place-athangudi-ancient-chettinad-tile-haven",
        "file": "place-athangudi-ancient-chettinad-tile-haven.md",
        "category": "place",
        "name_en": "Athangudi: Ancient Chettinad Handmade Floor Tile Haven",
        "name_ta": "ஆத்தங்குடி: செட்டிநாட்டுக் கைவினைத் தரைக்கல் தலம்",
        "era": "Medieval Era to Modern Era",
        "year_start": 1300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "The Chettinad village of Athangudi stands at lat 10.1700, lng 78.7800 in Karaikudi taluk of Sivaganga district, Tamil Nadu, on the dry red upland of the Mullai and Marutham registers, a few kilometres from Karaikudi, the commercial capital of Chettinad, and close to Kanadukathan, Pallathur and Kothamangalam. It is one of the Nagarathar villages, laid out in a grid of broad streets lined with Chettiar mansions, among them the much-visited Athangudi Palace or Lakshmi House with its Burma teak pillars, Belgian glass, egg-white lime walls and tiled courtyards. The village gave its name to the hand-poured cement floor tile, the Athangudi tile or kannaadi tharai kal, made here in family workshops since the early twentieth century, and it lies within the Chettinad settlement landscape proposed for UNESCO World Heritage listing. Visitors come for the mansions, the tile workshops where pouring on glass can be watched, and the surrounding temples, tanks and Chettinad cuisine.",
        "summary_ta": "ஆத்தங்குடி என்ற செட்டிநாட்டு ஊர் அட்சரேகை 10.1700, தீர்க்கரேகை 78.7800 இல், தமிழ்நாட்டின் சிவகங்கை மாவட்டம் காரைக்குடி வட்டத்தில், முல்லை-மருதத் திணைகளின் வறண்ட செம்மண் மேட்டு நிலத்தில் உள்ளது; செட்டிநாட்டின் வணிகத் தலைநகரான காரைக்குடியிலிருந்து சில கிலோமீட்டர் தொலைவு, கானாடுகாத்தான், பள்ளத்தூர், கொத்தமங்கலம் அருகில். அகலமான தெருக்களின் கட்டத்தில் செட்டியார் மாளிகைகள் வரிசையாக உள்ள நகரத்தார் ஊர்களில் ஒன்று; பர்மா தேக்குத் தூண்கள், பெல்ஜியக் கண்ணாடி, முட்டை வெள்ளைச் சுண்ணாம்புச் சுவர்கள், கல் பதித்த முற்றங்கள் கொண்ட ஆத்தங்குடி அரண்மனை எனும் லட்சுமி இல்லம் புகழ்பெற்றது. இருபதாம் நூற்றாண்டின் தொடக்கம் முதல் இங்குக் குடும்பப் பட்டறைகளில் கையால் ஊற்றிச் செய்யப்படும் சிமெண்ட் தரைக்கல்லுக்கு, ஆத்தங்குடிக் கல் அல்லது கண்ணாடித் தரைக்கல்லுக்கு, இவ்வூர் பெயர் தந்தது. யுனெஸ்கோ உலகப் பாரம்பரியப் பட்டியலுக்கு முன்மொழியப்பட்ட செட்டிநாட்டுக் குடியிருப்பு நிலப்பரப்பில் அடங்கும்.",
        "sources": [
            "Survey of India Topographic Sheets for Karaikudi Taluk, Sivaganga District",
            "Muthiah, S., Meyappan, M. and Ramaswamy, V., The Chettiar Heritage (2000)",
            "UNESCO World Heritage Tentative List: Chettinad, Village Clusters of the Tamil Merchants"
        ],
        "content": """
# Athangudi: Ancient Chettinad Handmade Floor Tile Haven

**Athangudi** stands at **lat 10.1700, lng 78.7800**, in **Karaikudi taluk** of **Sivaganga district**, Tamil Nadu — a Chettinad village a few kilometres from **Karaikudi**, the commercial capital of the region, and within easy reach of **Kanadukathan**, **Pallathur**, **Kothamangalam** and **Kottaiyur**.

## 1. Landscape

The village sits on the **dry red upland of Chettinad**: lateritic gravel, sandy loam, palmyra and scrub on the rises — the **mullai** register — and **rain-fed tanks, ooranis and paddy** in the hollows — the **marutham** register. Rainfall is modest and monsoon-dependent; the Nagarathar villages survived by **careful tank engineering**, and those tanks and stream beds are the source of the **sharp clean sand** the tile workshops prize. See [[concept-athangudi-chettinad-local-clay-sand-alluvial-terroir-and-merchant-mansion-architecture]].

## 2. A Nagarathar Village

Athangudi is one of the **Nattukottai Chettiar (Nagarathar)** villages. Its plan is typical: a **grid of broad streets**, oriented to the cardinal directions, lined with **mansions** whose street fronts present a raised **thinnai**, a monumental carved door, and long walls hiding sequences of **courtyards** behind.

The best known is the **Athangudi Palace (Lakshmi House / Lakshmi Vilas)**, celebrated for:

- **Burma teak** pillars and carved doors;
- **Belgian glass** and mirrors, Italian marble;
- Walls and ceilings in **egg-white lime plaster** and painted panels;
- **Tiled floors** in which imported and Athangudi-made tiles can be compared.

## 3. The Tile Village

The village gave its name to the **Athangudi tile** — the **kannaadi tharai kal** or **poo-kal**, a **hand-poured, unfired cement tile** cast on glass, coloured with **mineral oxide pigments** and **cured in water tanks**. Workshops have operated here since the **early twentieth century**, first to supply the mansion boom, now to supply homes, hotels and designers far beyond Chettinad. Several units welcome visitors to watch the **pour on glass and the stencil lift**.

## 4. Heritage Setting

Athangudi lies within the **Chettinad settlement landscape**, placed on India's **UNESCO World Heritage Tentative List** as the village clusters of the Tamil merchants. Nearby are the clan temples of the Nagarathar, **Pillayarpatti**'s rock-cut Karpaga Vinayakar shrine, the antique markets of Karaikudi, and the cuisine and cotton **kandangi** sarees for which Chettinad is known.

## 5. Gazetteer

| Field | Value |
|---|---|
| Coordinates | 10.1700 N, 78.7800 E |
| Taluk / District | Karaikudi / Sivaganga |
| Region | Chettinad |
| Thinai | Mullai and Marutham |
| Known for | Athangudi hand-poured cement tiles; Athangudi Palace |
| Nearest town | Karaikudi |
"""
    },
    {
        "slug": "text-chettinad-architectural-chronicles-and-traditional-athangudi-tilemaking-lore",
        "file": "text-chettinad-architectural-chronicles-and-traditional-athangudi-tilemaking-lore.md",
        "category": "text",
        "name_en": "Chettinad Architectural Chronicles & Traditional Athangudi Tilemaking Lore",
        "name_ta": "செட்டிநாட்டுக் கட்டிடக்கலை வரலாற்றுப் பதிவுகளும் ஆத்தங்குடி தரைக்கல் செய்முறை மரபுக் கதைகளும்",
        "era": "Colonial Era to Modern Era",
        "year_start": 1900,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The body of writing and oral knowledge through which the Athangudi tile is known, and a caution about its limits. There is no classical or medieval Tamil treatise on cement tiles; the craft is twentieth-century and its primary record is oral, held in workshop families as recipes, stencil inventories and sayings about sand, water and patience. The written chronicle comes from three directions: the Nagarathar community's own histories, account books and mansion-building records, including the muhurtham dates and contractor accounts of house construction; twentieth-century scholarship on Chettiar banking and society, notably Rudner's Caste and Capitalism in Colonial India; and heritage architecture literature from the 1990s onward, including The Chettiar Heritage, conservation surveys by architects and design schools, and the UNESCO tentative-list dossier on Chettinad, which document mansion plans and floors. Earlier Tamil building lore, the Vastu and Silpa texts such as Mayamata and Manasara on site, plan and proportion, frames the mansions but not the tiles. Workshop lore stresses the stencil lift, the dry sprinkle, the water tank and never drying green tiles in sun.",
        "summary_ta": "ஆத்தங்குடித் தரைக்கல் அறியப்படும் எழுத்து, வாய்மொழி அறிவுத் தொகுப்பும் அதன் எல்லைகள் பற்றிய எச்சரிக்கையும். சிமெண்ட் தரைக்கல் பற்றிய சங்க அல்லது இடைக்காலத் தமிழ் நூல் எதுவுமில்லை; இது இருபதாம் நூற்றாண்டுக் கைவினை, அதன் முதன்மைப் பதிவு வாய்மொழி; பட்டறைக் குடும்பங்களில் கலவை முறைகள், அச்சுப் பட்டியல்கள், மணல், நீர், பொறுமை பற்றிய சொற்களாக உள்ளது. எழுத்துப் பதிவு மூன்று வழிகளில் வருகிறது: நகரத்தார் சமூகத்தின் சொந்த வரலாறுகள், கணக்குப் புத்தகங்கள், வீடு கட்டும் முகூர்த்த நாட்கள், ஒப்பந்தக் கணக்குகள்; ருட்னரின் நூல் போன்ற செட்டியார் வங்கியியல், சமூகம் பற்றிய இருபதாம் நூற்றாண்டு ஆய்வுகள்; 1990களிலிருந்து செட்டியார் பாரம்பரியம் நூல், கட்டிடக் கலைஞர்களின் பாதுகாப்பு ஆய்வுகள், யுனெஸ்கோ ஆவணம் போன்ற பாரம்பரியக் கட்டிடக்கலை நூல்கள். மயமதம், மானசாரம் போன்ற வாஸ்து-சிற்ப நூல்கள் மாளிகைகளுக்குச் சட்டகம் தருகின்றன, கற்களுக்கு அல்ல. அச்சைத் தூக்குதல், உலர் தூவல், நீர்த் தொட்டி, பச்சைக் கல்லை வெயிலில் உலர்த்தாமை என்பதைப் பட்டறை மரபு வலியுறுத்துகிறது.",
        "sources": [
            "Muthiah, S., Meyappan, M. and Ramaswamy, V., The Chettiar Heritage (2000)",
            "Rudner, D. W., Caste and Capitalism in Colonial India: The Nattukottai Chettiars (1994)",
            "Mayamata and Manasara Silpa-Sastra Treatises on Domestic Architecture"
        ],
        "content": """
# Chettinad Architectural Chronicles & Traditional Athangudi Tilemaking Lore

This dossier maps **what is written and what is remembered** about the Athangudi tile — and is explicit about what is **not** written.

## 1. No Ancient Treatise

There is **no Sangam, medieval or Silpa-Sastra text on cement tiles**. Portland cement itself dates from the **nineteenth century**, and Athangudi tilemaking from the **early twentieth**. Claims of great antiquity for the tile are **romance**; the *antiquity* belongs to the **merchant patronage tradition** and to Tamil **building lore** that frames the houses the tiles were made for.

## 2. Classical Building Lore That Frames the Mansions

- **Mayamata** and **Manasara** — Sanskrit **Vastu / Silpa** treatises long used by South Indian stapathis — govern **site selection, orientation, the grid (vastu-purusha mandala), courtyard proportions and door placement** in houses. Chettinad mansions' axial plans, central open courts and graded thresholds echo this lore.
- Tamil domestic tradition of **floors** — beaten earth smeared with **cow dung**, lime-and-brick floors, and the daily **kolam** drawn at the threshold — supplies the visual vocabulary of dot grids and loops that recurs in tile patterns.

## 3. The Nagarathar Record

The community kept meticulous records:

- **Account books (kanakku)** of the overseas banking firms, and household ledgers recording **mansion construction** — materials bought, contractors paid, **muhurtham** dates for foundation and house-entry;
- **Temple and clan records** of the nine koils;
- Family **genealogies** and marriage records.

These show **imported tiles** being bought from Europe and Japan and, later, **local tile work** commissioned.

## 4. Modern Scholarship and Heritage Literature

| Work / source | Contribution |
|---|---|
| D. W. Rudner, *Caste and Capitalism in Colonial India* (1994) | Social and economic history of Nattukottai Chettiar banking |
| S. Muthiah, M. Meyappan, V. Ramaswamy, *The Chettiar Heritage* (2000) | Mansions, interiors, crafts and customs |
| Conservation surveys by architects and design schools | Measured drawings of mansions; documentation of tile workshops |
| UNESCO Tentative List entry on Chettinad | Settlement plans and heritage significance |
| Craft cluster reports | Processes, economics and problems of the tile units |

## 5. Workshop Lore

What the masters say, passed by mouth:

- **"The glass makes the face; the water makes the stone."**
- **Lift the achu straight, like drawing water from a well** — never tilt it.
- **Every colour the same thickness**, or the lines will bleed.
- **Sprinkle dry before you fill**, or the colours will rise into the back.
- **Never let the sun see a green tile.**
- **Our sand is our secret** — the local stream and tank sand.
- **Rub with umi, not with acid** — rice husk for the first polish, water forever after.

These sayings encode the technical logic set out in [[technology-glass-mold-mineral-pigment-slurry-stenciling-and-hydraulic-curing]] and [[concept-hydraulic-cement-sand-matrix-crystallization-and-oxide-pigment-interfacial-bonding]].
"""
    }
]

_ERA = "Colonial Era to Modern Era"
_EV = "Athangudi Workshop Practice and Chettinad Heritage Documentation"
EDGES = [
    ["technology-glass-mold-mineral-pigment-slurry-stenciling-and-hydraulic-curing", "produces",
     "artifact-athangudi-geometric-floral-patterned-encaustic-tiles-and-brass-stencils", "material_culture", _ERA,
     "The pour on glass through the brass achu is what produces the patterned Athangudi tile", _EV],
    ["technology-glass-mold-mineral-pigment-slurry-stenciling-and-hydraulic-curing", "uses",
     "artifact-sheet-glass-casting-beds-and-perforated-brass-divider-frames", "material_culture", _ERA,
     "Every tile is cast on an oiled glass bed inside an iron or brass frame and divider", _EV],
    ["technology-glass-mold-mineral-pigment-slurry-stenciling-and-hydraulic-curing", "precedes",
     "technology-rice-husk-dry-rubbing-and-water-tank-submersion-hardening", "material_culture", _ERA,
     "Green tiles lifted from the glass go into the thotti water tank and are finally rubbed with rice husk", _EV],
    ["technology-rice-husk-dry-rubbing-and-water-tank-submersion-hardening", "finishes",
     "artifact-athangudi-geometric-floral-patterned-encaustic-tiles-and-brass-stencils", "material_culture", _ERA,
     "Submersion curing hardens and umi rubbing burnishes the finished tile face", _EV],
    ["concept-hydraulic-cement-sand-matrix-crystallization-and-oxide-pigment-interfacial-bonding", "explains",
     "technology-glass-mold-mineral-pigment-slurry-stenciling-and-hydraulic-curing", "material_culture", "Modern Era",
     "C-S-H growth, inert oxide pigments and the dry sprinkle explain why an unfired tile holds its colour", "Cement Chemistry Literature"],
    ["concept-hydraulic-cement-sand-matrix-crystallization-and-oxide-pigment-interfacial-bonding", "explains",
     "technology-rice-husk-dry-rubbing-and-water-tank-submersion-hardening", "material_culture", "Modern Era",
     "Hydration needs saturated pores, which is why the tiles are cured underwater and never sun-dried", "Cement Chemistry Literature"],
    ["concept-athangudi-chettinad-local-clay-sand-alluvial-terroir-and-merchant-mansion-architecture", "supplies",
     "technology-glass-mold-mineral-pigment-slurry-stenciling-and-hydraulic-curing", "material_culture", _ERA,
     "Sharp clean tank and stream sand of the Chettinad upland forms the backfill and colour slurry", _EV],
    ["concept-athangudi-chettinad-local-clay-sand-alluvial-terroir-and-merchant-mansion-architecture", "located_in",
     "place-athangudi-ancient-chettinad-tile-haven", "geography", _ERA,
     "The red upland, tanks and Nagarathar mansions of Athangudi are the terroir and the market of the tile", _EV],
    ["institution-athangudi-traditional-tile-makers-guilds-and-chettinad-artisan-workshops", "practices",
     "technology-glass-mold-mineral-pigment-slurry-stenciling-and-hydraulic-curing", "social", _ERA,
     "The family workshops of Athangudi carry out the pour, the tank cure and the stacking", _EV],
    ["institution-athangudi-traditional-tile-makers-guilds-and-chettinad-artisan-workshops", "located_in",
     "place-athangudi-ancient-chettinad-tile-haven", "geography", _ERA,
     "The tile units cluster in and around Athangudi village near Karaikudi", _EV],
    ["institution-athangudi-traditional-tile-makers-guilds-and-chettinad-artisan-workshops", "owns",
     "artifact-sheet-glass-casting-beds-and-perforated-brass-divider-frames", "material_culture", _ERA,
     "Glass beds, frames and inherited brass stencils are the capital of each workshop", _EV],
    ["concept-classical-to-colonial-chettinad-merchant-craft-guilds-and-artisan-lineage-lore", "contextualizes",
     "institution-athangudi-traditional-tile-makers-guilds-and-chettinad-artisan-workshops", "social", "Sangam Era to Modern Era",
     "Merchant patronage of hereditary artisan lineages, from Puhar to the Nagarathar, frames the tile workshops", "Comparative Historical Analysis"],
    ["concept-classical-to-colonial-chettinad-merchant-craft-guilds-and-artisan-lineage-lore", "associated_with",
     "concept-athangudi-chettinad-local-clay-sand-alluvial-terroir-and-merchant-mansion-architecture", "social", _ERA,
     "Nagarathar banking wealth built the mansions whose floors created demand for the tile", "Comparative Historical Analysis"],
    ["text-chettinad-architectural-chronicles-and-traditional-athangudi-tilemaking-lore", "documents",
     "technology-glass-mold-mineral-pigment-slurry-stenciling-and-hydraulic-curing", "textual", _ERA,
     "Workshop sayings and heritage literature record the pour, sprinkle, tank and husk sequence", "Heritage Literature and Oral Tradition"],
    ["text-chettinad-architectural-chronicles-and-traditional-athangudi-tilemaking-lore", "documents",
     "place-athangudi-ancient-chettinad-tile-haven", "textual", _ERA,
     "Chettinad architectural chronicles describe Athangudi's mansions and tile workshops", "Heritage Literature and Oral Tradition"],
    ["artifact-sheet-glass-casting-beds-and-perforated-brass-divider-frames", "shapes",
     "artifact-athangudi-geometric-floral-patterned-encaustic-tiles-and-brass-stencils", "material_culture", _ERA,
     "The glass bed gives the tile its gloss and the frame its square edges", _EV],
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
        assert len(emb_en) == 1024, f"unexpected embedding dim {len(emb_en)}"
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
