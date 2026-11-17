#!/usr/bin/env python3
"""
Harvester: Batch 61 - Ancient Kaveri Sholapith Carving (Netti-Velai), Aeschynomene aspera Marsh Harvesting & Temple Miniature Sculpture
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

CATEGORY_DIRS = {
    "technology": "technologies",
    "artifact": "artifacts",
    "concept": "concepts",
    "institution": "institutions",
    "place": "places",
    "text": "texts",
}

def category_dir(category: str) -> str:
    return CATEGORY_DIRS.get(category, category + "s")

DOSSIERS = [
  {
    "slug": "technology-aeschynomene-aspera-reed-peeling-cylindrical-pith-slicing-and-sheet-planing-technology",
    "file": "technology-aeschynomene-aspera-reed-peeling-cylindrical-pith-slicing-and-sheet-planing-technology.md",
    "category": "technology",
    "name_en": "Aeschynomene aspera Reed Peeling, Cylindrical Pith Slicing & Sheet Planing Technology",
    "name_ta": "நெட்டித் தண்டு தோலுரித்தல், உருளைச் சோற்றுத் தக்கை சீவுதல் மற்றும் மெல்லிய தகடு இழைத்தல் தொழில்நுட்பம்",
    "era": "Medieval Era to Colonial Era",
    "year_start": 1100,
    "year_end": 1950,
    "thinai": "marutham",
    "summary_en": "How a netti-velai worker turns a dried Aeschynomene aspera stem into ivory-white working stock: sun-dried netti stems 3-5 cm thick are cut into 20-30 cm billets at the nodes, the thin brown bark rind is scraped and peeled off with the back of the kaththi, and the bare cylinder is then rotated against a long broad razor knife held almost flat so it unrolls as one continuous paper-thin spiral ribbon (rotary peeling, like unwinding a scroll) 0.2-0.5 mm thick; the ribbons are pressed flat under a board, stacked and laminated, while thicker blocks are planed on a wooden bench into square sheets and cut into strips, rods and beads ready for carving.",
    "summary_ta": "காய்ந்த நெட்டித் தண்டை தந்த வெண்மைத் தகடுகளாக மாற்றும் முறை: 3-5 செ.மீ தடிமனான நெட்டித் தண்டுகளை கணுக்களில் 20-30 செ.மீ துண்டுகளாக வெட்டி, மெல்லிய பழுப்புத் தோலைக் கத்தியின் முதுகால் சுரண்டி உரித்து, வெற்று உருளையை நீண்ட அகலமான சவரக் கத்தியின் மீது சுழற்றி 0.2-0.5 மி.மீ மெல்லிய தொடர் சுருள் நாடாவாகச் சீவி, பலகையின் கீழ் அழுத்தி சமப்படுத்தி, தடித்த துண்டுகளை மர மேசையில் இழைத்து சதுரத் தகடுகள், கீற்றுகள், கம்பிகள், மணிகளாக வெட்டுதல்.",
    "sources": [
      "Geographical Indications Registry, Chennai: Thanjavur Netti Works, GI Application and Journal (Thanjavur netti-velai)",
      "Census of India 1961, Vol. IX Madras, Part VII-A: Handicrafts and Artisans (pith work entries)",
      "Watt, G., A Dictionary of the Economic Products of India, Vol. I (1889), s.v. Aeschynomene aspera, 'shola pith'",
      "Mukharji, T.N., Art-Manufactures of India (1888), pith work section",
      "Poompuhar (Tamil Nadu Handicrafts Development Corporation) craft notes on Thanjavur netti work"
    ],
    "content": "---\nslug: technology-aeschynomene-aspera-reed-peeling-cylindrical-pith-slicing-and-sheet-planing-technology\ncategory: technology\nname_en: Aeschynomene aspera Reed Peeling, Cylindrical Pith Slicing & Sheet Planing Technology\nname_ta: நெட்டித் தண்டு தோலுரித்தல், உருளைச் சோற்றுத் தக்கை சீவுதல் மற்றும் மெல்லிய தகடு இழைத்தல் தொழில்நுட்பம்\nera: Medieval Era to Colonial Era\nyear_start: 1100\nyear_end: 1950\nthinai: marutham\nsummary_en: How a netti-velai worker turns a dried Aeschynomene aspera stem into ivory-white working stock: sun-dried netti stems 3-5 cm thick are cut into 20-30 cm billets at the nodes, the thin brown bark rind is scraped and peeled off with the back of the kaththi, and the bare cylinder is then rotated against a long broad razor knife held almost flat so it unrolls as one continuous paper-thin spiral ribbon (rotary peeling, like unwinding a scroll) 0.2-0.5 mm thick; the ribbons are pressed flat under a board, stacked and laminated, while thicker blocks are planed on a wooden bench into square sheets and cut into strips, rods and beads ready for carving.\nsummary_ta: காய்ந்த நெட்டித் தண்டை தந்த வெண்மைத் தகடுகளாக மாற்றும் முறை: 3-5 செ.மீ தடிமனான நெட்டித் தண்டுகளை கணுக்களில் 20-30 செ.மீ துண்டுகளாக வெட்டி, மெல்லிய பழுப்புத் தோலைக் கத்தியின் முதுகால் சுரண்டி உரித்து, வெற்று உருளையை நீண்ட அகலமான சவரக் கத்தியின் மீது சுழற்றி 0.2-0.5 மி.மீ மெல்லிய தொடர் சுருள் நாடாவாகச் சீவி, பலகையின் கீழ் அழுத்தி சமப்படுத்தி, தடித்த துண்டுகளை மர மேசையில் இழைத்து சதுரத் தகடுகள், கீற்றுகள், கம்பிகள், மணிகளாக வெட்டுதல்.\nsources:\n  - Geographical Indications Registry, Chennai: Thanjavur Netti Works, GI Application and Journal (Thanjavur netti-velai)\n  - Census of India 1961, Vol. IX Madras, Part VII-A: Handicrafts and Artisans (pith work entries)\n  - Watt, G., A Dictionary of the Economic Products of India, Vol. I (1889), s.v. Aeschynomene aspera, 'shola pith'\n  - Mukharji, T.N., Art-Manufactures of India (1888), pith work section\n  - Poompuhar (Tamil Nadu Handicrafts Development Corporation) craft notes on Thanjavur netti work\n---\n\n# Aeschynomene aspera Reed Peeling, Cylindrical Pith Slicing & Sheet Planing Technology\n\n**Netti** (நெட்டி) is the Tamil name of *Aeschynomene aspera* L., the \"sola\" or **sholapith** plant. The craft is called **netti-velai** (நெட்டி வேலை, \"netti work\"). Bengal knows the same material as *shola* and the Odisha and Assam traditions use it for deity ornaments too. In the Thanjavur country the craft grew around temple decoration and the Maratha court. The word \"pith\" is a trade name: the white tissue is not true pith but soft wood (see the cell-matrix concept dossier).\n\n### 1. Stock Preparation\n1. **Drying:** stems pulled from the marsh (see the harvesting concept dossier) are bundled and **sun-dried for one to three weeks** until they are light and rattle when knocked. Wet stems tear under the knife. Over-dry stems crumble.\n2. **Cutting billets:** each stem, usually **3-5 cm thick** at the base, is cut at the nodes into **20-30 cm billets**. The node rings are hard and are discarded or kept for coarse beads.\n3. **Peeling the rind:** the brown bark is thin, less than 1 mm. It is scraped off with the back or the heel of the **kaththi** so the edge stays sharp. A clean billet is a smooth ivory-white cylinder with a small hollow at the centre.\n\n### 2. Rotary Spiral Slicing\n- The billet is held in the left hand and the long, broad, very thin **razor knife** is held almost flat against it in the right.\n- The worker rolls the cylinder **towards the edge** while pushing the blade forward in a slight sawing stroke. The blade enters just below the surface and the cylinder **unrolls into one continuous spiral ribbon**, the same idea as rotary veneer peeling of logs.\n- A skilled worker gets ribbons **0.2-0.5 mm thick** and as long as the billet allows, often **50 cm to over 1 m** when unrolled. The ribbon is translucent at the thinnest and opaque ivory at 0.5 mm.\n- The blade must be stropped every few minutes. A dull edge crushes the soft cells and leaves a fuzzy, grey surface that will not take gum or gold leaf.\n\n### 3. Pressing, Laminating and Planing\n- Fresh ribbons curl back to the stem's shape. They are laid flat and **pressed under a plank** with a weight for a day.\n- Thicker panels are made by **laminating** two to four ribbons with **tamarind-seed gum** (see the carving technology dossier), grain crossed for strength.\n- Solid **blocks and sheets** for architectural work are cut lengthwise and **planed on a softwood bench** with the same flat blade, giving square sheets 2-10 mm thick.\n- Sheets are then cut into **strips, rods, cones, discs and beads**. Beads are made by cutting short lengths and rolling them under the palm.\n\n### 4. Yield and Waste\n- One good stem gives a handful of ribbons and a few sheets. Offcuts become **flower petals, tiny beads and garland fillers**, so very little is wasted.\n- Finished stock is stored dry in closed tins. Damp makes it limp and allows mould; this is why netti work is kept away from monsoon moisture.\n"
  },
  {
    "slug": "technology-netti-velai-scalpel-micro-carving-tamarind-gum-adhesion-and-gold-leaf-embellishment",
    "file": "technology-netti-velai-scalpel-micro-carving-tamarind-gum-adhesion-and-gold-leaf-embellishment.md",
    "category": "technology",
    "name_en": "Netti-Velai Scalpel Micro-Carving, Tamarind Gum Adhesion & Gold Leaf Embellishment",
    "name_ta": "நெட்டி வேலை நுண் கத்தி செதுக்கல், புளியங்கொட்டைப் பசை ஒட்டுதல் மற்றும் தங்க இழை அலங்காரம்",
    "era": "Medieval Era to Colonial Era",
    "year_start": 1500,
    "year_end": 1950,
    "thinai": "marutham",
    "summary_en": "The assembly stage of Thanjavur netti work: ivory pith sheets are marked with a pricking needle and cut with fine-pointed scalpels into lattice jali windows, kalasa finials, petal fringes and pierced filigree, crimped and fluted by pressing with a bone folder, then joined by tamarind seed starch gum (puliyankottai pasai) made by roasting, husking, grinding and boiling tamarind kernel powder into a clear sticky paste; mica (abhrakam) flakes, coloured foil, zari thread and beaten gold or brass leaf (thanga ilai) are laid over gum-sized areas, and the piece is mounted in a glass case against dust and damp.",
    "summary_ta": "தஞ்சாவூர் நெட்டி வேலையின் இணைப்பு நிலை: தந்த வெண் நெட்டித் தகடுகளில் ஊசியால் குறித்து, கூர்மையான நுண் கத்திகளால் சாளர ஜாலி, கலசம், இதழ் விளிம்பு, துளையிட்ட வலைவேலை வெட்டி, எலும்பு மடிப்பானால் மடிப்பு அழுத்தி, வறுத்து உமி நீக்கி அரைத்து கொதிக்கவைத்த புளியங்கொட்டைப் பசையால் ஒட்டி, அப்பிரகம், வண்ணத் தாள், சரிகை, தங்க/பித்தளை இழைகளைப் பசை பூசிய இடங்களில் பதித்து, தூசி ஈரம் தடுக்கக் கண்ணாடிப் பெட்டியில் பொருத்துதல்.",
    "sources": [
      "Geographical Indications Registry, Chennai: Thanjavur Netti Works GI Journal",
      "Rao, P.S. & Srinivasan, M., Tamarind Kernel Powder: Chemistry and Industrial Uses, Indian Textile Journal (1960s)",
      "Census of India 1961, Vol. IX Madras, Part VII-A: Handicrafts and Artisans",
      "Jaitly, J., Crafts Atlas of India (2012), Tamil Nadu section",
      "Ranjan, A. & Ranjan, M.P. (eds.), Handmade in India (2007), pith crafts"
    ],
    "content": "---\nslug: technology-netti-velai-scalpel-micro-carving-tamarind-gum-adhesion-and-gold-leaf-embellishment\ncategory: technology\nname_en: Netti-Velai Scalpel Micro-Carving, Tamarind Gum Adhesion & Gold Leaf Embellishment\nname_ta: நெட்டி வேலை நுண் கத்தி செதுக்கல், புளியங்கொட்டைப் பசை ஒட்டுதல் மற்றும் தங்க இழை அலங்காரம்\nera: Medieval Era to Colonial Era\nyear_start: 1500\nyear_end: 1950\nthinai: marutham\nsummary_en: The assembly stage of Thanjavur netti work: ivory pith sheets are marked with a pricking needle and cut with fine-pointed scalpels into lattice jali windows, kalasa finials, petal fringes and pierced filigree, crimped and fluted by pressing with a bone folder, then joined by tamarind seed starch gum (puliyankottai pasai) made by roasting, husking, grinding and boiling tamarind kernel powder into a clear sticky paste; mica (abhrakam) flakes, coloured foil, zari thread and beaten gold or brass leaf (thanga ilai) are laid over gum-sized areas, and the piece is mounted in a glass case against dust and damp.\nsummary_ta: தஞ்சாவூர் நெட்டி வேலையின் இணைப்பு நிலை: தந்த வெண் நெட்டித் தகடுகளில் ஊசியால் குறித்து, கூர்மையான நுண் கத்திகளால் சாளர ஜாலி, கலசம், இதழ் விளிம்பு, துளையிட்ட வலைவேலை வெட்டி, எலும்பு மடிப்பானால் மடிப்பு அழுத்தி, வறுத்து உமி நீக்கி அரைத்து கொதிக்கவைத்த புளியங்கொட்டைப் பசையால் ஒட்டி, அப்பிரகம், வண்ணத் தாள், சரிகை, தங்க/பித்தளை இழைகளைப் பசை பூசிய இடங்களில் பதித்து, தூசி ஈரம் தடுக்கக் கண்ணாடிப் பெட்டியில் பொருத்துதல்.\nsources:\n  - Geographical Indications Registry, Chennai: Thanjavur Netti Works GI Journal\n  - Rao, P.S. & Srinivasan, M., Tamarind Kernel Powder: Chemistry and Industrial Uses, Indian Textile Journal (1960s)\n  - Census of India 1961, Vol. IX Madras, Part VII-A: Handicrafts and Artisans\n  - Jaitly, J., Crafts Atlas of India (2012), Tamil Nadu section\n  - Ranjan, A. & Ranjan, M.P. (eds.), Handmade in India (2007), pith crafts\n---\n\n# Netti-Velai Scalpel Micro-Carving, Tamarind Gum Adhesion & Gold Leaf Embellishment\n\nOnce the stock is sliced and planed, the craft becomes **micro-carving and assembly**. Netti cannot be carved like wood with a gouge. It is cut, pierced, folded and glued, like very thick paper that holds a crisp edge.\n\n### 1. Marking and Scalpel Cutting\n- Designs are drawn lightly or **pricked through a paper stencil** with a needle onto the white sheet.\n- Cutting uses **fine-pointed scalpels and small flat blades** (see the tools dossier). The blade is drawn, not pushed, in one clean stroke. Re-cutting a line tears the cells.\n- Typical cut elements: **jali** lattice windows, **kalasa** pot finials, **yali** brackets, petal fringes for flowers, pierced **filigree** borders and the stepped tiers (*tala*) of a gopuram.\n- Fine **fluting and crimping** is made by pressing with a **bone or wooden folder** on a soft board. The cells collapse along the line and hold the crease permanently.\n\n### 2. Tamarind Seed Gum (Puliyankottai Pasai)\n1. Tamarind seeds (*puliyankottai*) are **roasted** on a pan until the brown seed coat cracks.\n2. The coat is knocked off, and the cream kernels are **ground** into fine flour (tamarind kernel powder).\n3. The flour is stirred into cold water and **boiled** to a clear, sticky paste. The working polymer is **xyloglucan**, a branched polysaccharide that gels and dries tough and slightly flexible.\n- It wets the open cell surface well, soaks in a little, and dries **without yellowing badly**, which matters on white work. It was also the sizing for cloth and paper in the delta.\n- Rice paste (*soru pasai*) and gum arabic were used too. In the 20th century synthetic PVA glue largely replaced tamarind gum.\n\n### 3. Embellishment\n- **Mica** (*abhrakam*) flakes are glued on to sparkle under oil lamps.\n- **Gold leaf** (*thanga ilai*) or cheaper brass leaf and coloured **foil** are laid on areas sized with thin gum, pressed with cotton, and the loose leaf brushed away.\n- **Zari** thread, sequins and coloured paper are added for festival pieces. Classical temple replicas are often left **plain ivory white**, so the carving itself is seen.\n\n### 4. Mounting\n- Large models are built on a thin board base. Finished pieces are fixed inside **glass cases** to keep off dust, insects and damp, because netti is hygroscopic and goes limp in humid air.\n"
  },
  {
    "slug": "artifact-curved-kaththi-pith-slicing-razors-fine-scalpels-and-softwood-carving-tables",
    "file": "artifact-curved-kaththi-pith-slicing-razors-fine-scalpels-and-softwood-carving-tables.md",
    "category": "artifact",
    "name_en": "Curved Kaththi Pith Slicing Razors, Fine Scalpels & Softwood Carving Tables",
    "name_ta": "வளைந்த நெட்டி சீவும் கத்தி, நுண் கத்திகள் மற்றும் மென்மர செதுக்கு மேசைகள்",
    "era": "Medieval Era to Colonial Era",
    "year_start": 1500,
    "year_end": 1950,
    "thinai": "marutham",
    "summary_en": "The netti-velai toolkit: the long, broad, thin-bladed kaththi razor knife of hand-forged carbon steel (about 25-35 cm, slightly curved, single bevel, wood or horn handle) used to rotary-slice pith cylinders into spiral ribbons; a set of fine needle-pointed scalpels and short chisel-tipped blades for jali piercing; a whetstone (sanaikkal) and leather strop with oil for a hair-splitting edge; brass and steel pricking needles, bone folders and steel rulers; and a low softwood carving table or plank whose yielding surface protects both blade edge and fragile pith.",
    "summary_ta": "நெட்டி வேலைக் கருவித் தொகுப்பு: கையால் அடித்த கரி எஃகு நீண்ட அகல மெல்லிய கத்தி (25-35 செ.மீ, சற்று வளைந்த, ஒருபக்கச் சாய்வு, மர அல்லது கொம்புப் பிடி) உருளைத் தக்கையைச் சுருள் நாடாவாகச் சீவ; ஜாலி துளையிட ஊசிமுனை நுண் கத்திகள், உளி முனைக் கத்திகள்; முடி பிளக்கும் கூர்மைக்குச் சாணைக்கல், எண்ணெய் தடவிய தோல் பட்டை; பித்தளை/எஃகு ஊசிகள், எலும்பு மடிப்பான், அளவுகோல்; கத்தி முனையையும் மென்தக்கையையும் காக்கும் மென்மரத் தாழ்ந்த செதுக்கு மேசை.",
    "sources": [
      "Census of India 1961, Vol. IX Madras, Part VII-A: Handicrafts and Artisans",
      "Mukharji, T.N., Art-Manufactures of India (1888)",
      "Geographical Indications Registry, Chennai: Thanjavur Netti Works GI Journal",
      "Ghosh, S., Sholapith Craft of Bengal, Indian Museum Bulletin (comparative toolkit)"
    ],
    "content": "---\nslug: artifact-curved-kaththi-pith-slicing-razors-fine-scalpels-and-softwood-carving-tables\ncategory: artifact\nname_en: Curved Kaththi Pith Slicing Razors, Fine Scalpels & Softwood Carving Tables\nname_ta: வளைந்த நெட்டி சீவும் கத்தி, நுண் கத்திகள் மற்றும் மென்மர செதுக்கு மேசைகள்\nera: Medieval Era to Colonial Era\nyear_start: 1500\nyear_end: 1950\nthinai: marutham\nsummary_en: The netti-velai toolkit: the long, broad, thin-bladed kaththi razor knife of hand-forged carbon steel (about 25-35 cm, slightly curved, single bevel, wood or horn handle) used to rotary-slice pith cylinders into spiral ribbons; a set of fine needle-pointed scalpels and short chisel-tipped blades for jali piercing; a whetstone (sanaikkal) and leather strop with oil for a hair-splitting edge; brass and steel pricking needles, bone folders and steel rulers; and a low softwood carving table or plank whose yielding surface protects both blade edge and fragile pith.\nsummary_ta: நெட்டி வேலைக் கருவித் தொகுப்பு: கையால் அடித்த கரி எஃகு நீண்ட அகல மெல்லிய கத்தி (25-35 செ.மீ, சற்று வளைந்த, ஒருபக்கச் சாய்வு, மர அல்லது கொம்புப் பிடி) உருளைத் தக்கையைச் சுருள் நாடாவாகச் சீவ; ஜாலி துளையிட ஊசிமுனை நுண் கத்திகள், உளி முனைக் கத்திகள்; முடி பிளக்கும் கூர்மைக்குச் சாணைக்கல், எண்ணெய் தடவிய தோல் பட்டை; பித்தளை/எஃகு ஊசிகள், எலும்பு மடிப்பான், அளவுகோல்; கத்தி முனையையும் மென்தக்கையையும் காக்கும் மென்மரத் தாழ்ந்த செதுக்கு மேசை.\nsources:\n  - Census of India 1961, Vol. IX Madras, Part VII-A: Handicrafts and Artisans\n  - Mukharji, T.N., Art-Manufactures of India (1888)\n  - Geographical Indications Registry, Chennai: Thanjavur Netti Works GI Journal\n  - Ghosh, S., Sholapith Craft of Bengal, Indian Museum Bulletin (comparative toolkit)\n---\n\n# Curved Kaththi Pith Slicing Razors, Fine Scalpels & Softwood Carving Tables\n\nPith is so soft that the tools are few and simple. Everything depends on **edge sharpness**: a blade that would be sharp enough for wood still crushes netti cells.\n\n### 1. The Kaththi Slicing Razor\n- **Form:** a long, broad, thin blade about **25-35 cm** long and **3-5 cm** wide, slightly curved along the edge, with a **single bevel** so it rides flat on the cylinder.\n- **Steel:** hand-forged **carbon steel** by village smiths (*kollan*). It takes a finer edge than stainless and is easy to re-hone.\n- **Handle:** wood or horn, sometimes no handle at all, the tang wrapped in cloth.\n- **Use:** held almost parallel to the stem for spiral slicing, and drawn along sheets for planing (see the slicing technology dossier).\n\n### 2. Fine Scalpels and Small Blades\n- **Needle-pointed knives** for piercing jali windows and cutting curves.\n- **Short chisel-edged blades** for straight cuts and for trimming gopuram tiers.\n- Today many workers use surgical scalpels and replaceable razor blades, which suit the material well.\n\n### 3. Sharpening Kit\n- **Whetstone** (*sanaikkal*) with water or oil, and a **leather strop**.\n- The edge is stropped many times an hour. Workers test it by shaving a hair or by how cleanly it cuts a test ribbon.\n\n### 4. Marking and Forming Tools\n- **Pricking needles** (brass or steel) for transferring stencils.\n- **Bone folders** and smooth wooden sticks for creasing and fluting.\n- **Steel rulers and dividers** for gopuram tiers that must be symmetrical.\n- Small gum bowls, brushes and **tweezers** for placing tiny pieces.\n\n### 5. The Softwood Carving Table\n- A low table or plank of soft wood (mango or similar), or a board covered with cloth.\n- The soft surface lets the scalpel point sink a little after cutting through, so the edge does not dull and the sheet does not crack.\n- Workers sit on the floor with the plank on their knees or on a low stool, in good daylight.\n"
  },
  {
    "slug": "artifact-sholapith-miniature-temple-gopurams-processional-vahanas-and-bridal-crowns",
    "file": "artifact-sholapith-miniature-temple-gopurams-processional-vahanas-and-bridal-crowns.md",
    "category": "artifact",
    "name_en": "Sholapith Miniature Temple Gopurams, Processional Vahanas & Bridal Crowns",
    "name_ta": "நெட்டி சிறுவடிவக் கோயில் கோபுரங்கள், உலா வாகனங்கள் மற்றும் மணமகள் கிரீடங்கள்",
    "era": "Medieval Era to Colonial Era",
    "year_start": 1600,
    "year_end": 1950,
    "thinai": "marutham",
    "summary_en": "The products of Thanjavur netti work: scale miniature replicas of the Brihadisvara (Big Temple) vimana with its octagonal sikhara and Nandi mandapa, Thanjavur palace towers and Kumbakonam gopurams built tier by tier in ivory-white pith; miniature processional vahanas (peacock, swan, bull, garuda) and ther temple-car models for festival display; thalaikattu festival headgear, kireedam bridal crowns, mundasu marriage chaplets and nethi-chutti; and netti malai pith garlands and flower-imitating offerings for deities that do not wilt.",
    "summary_ta": "தஞ்சாவூர் நெட்டி வேலைப் பொருட்கள்: எண்கோணச் சிகரமும் நந்தி மண்டபமும் கொண்ட பெரிய கோயில் விமானம், தஞ்சை அரண்மனைக் கோபுரங்கள், கும்பகோணம் கோபுரங்களின் அடுக்கு அடுக்கான தந்த வெண் சிறு மாதிரிகள்; மயில், அன்னம், காளை, கருடன் உலா வாகனங்கள், தேர் மாதிரிகள்; விழாத் தலைக்கட்டு, மணமகள் கிரீடம், திருமண முண்டாசு, நெற்றிச்சுட்டி; வாடாத நெட்டி மாலைகள், தெய்வங்களுக்கான மலர்ப் போலி அர்ப்பணிப்புகள்.",
    "sources": [
      "Geographical Indications Registry, Chennai: Thanjavur Netti Works GI Journal (product list)",
      "Poompuhar (TNHDC) catalogues, Thanjavur netti work replicas",
      "Pichard, P., Tanjavur Brhadisvara: An Architectural Study (IGNCA/EFEO, 1995)",
      "Jaitly, J., Crafts Atlas of India (2012)"
    ],
    "content": "---\nslug: artifact-sholapith-miniature-temple-gopurams-processional-vahanas-and-bridal-crowns\ncategory: artifact\nname_en: Sholapith Miniature Temple Gopurams, Processional Vahanas & Bridal Crowns\nname_ta: நெட்டி சிறுவடிவக் கோயில் கோபுரங்கள், உலா வாகனங்கள் மற்றும் மணமகள் கிரீடங்கள்\nera: Medieval Era to Colonial Era\nyear_start: 1600\nyear_end: 1950\nthinai: marutham\nsummary_en: The products of Thanjavur netti work: scale miniature replicas of the Brihadisvara (Big Temple) vimana with its octagonal sikhara and Nandi mandapa, Thanjavur palace towers and Kumbakonam gopurams built tier by tier in ivory-white pith; miniature processional vahanas (peacock, swan, bull, garuda) and ther temple-car models for festival display; thalaikattu festival headgear, kireedam bridal crowns, mundasu marriage chaplets and nethi-chutti; and netti malai pith garlands and flower-imitating offerings for deities that do not wilt.\nsummary_ta: தஞ்சாவூர் நெட்டி வேலைப் பொருட்கள்: எண்கோணச் சிகரமும் நந்தி மண்டபமும் கொண்ட பெரிய கோயில் விமானம், தஞ்சை அரண்மனைக் கோபுரங்கள், கும்பகோணம் கோபுரங்களின் அடுக்கு அடுக்கான தந்த வெண் சிறு மாதிரிகள்; மயில், அன்னம், காளை, கருடன் உலா வாகனங்கள், தேர் மாதிரிகள்; விழாத் தலைக்கட்டு, மணமகள் கிரீடம், திருமண முண்டாசு, நெற்றிச்சுட்டி; வாடாத நெட்டி மாலைகள், தெய்வங்களுக்கான மலர்ப் போலி அர்ப்பணிப்புகள்.\nsources:\n  - Geographical Indications Registry, Chennai: Thanjavur Netti Works GI Journal (product list)\n  - Poompuhar (TNHDC) catalogues, Thanjavur netti work replicas\n  - Pichard, P., Tanjavur Brhadisvara: An Architectural Study (IGNCA/EFEO, 1995)\n  - Jaitly, J., Crafts Atlas of India (2012)\n---\n\n# Sholapith Miniature Temple Gopurams, Processional Vahanas & Bridal Crowns\n\n### 1. Architectural Miniatures\n- **Brihadisvara (Big Temple) replica:** the best-known netti piece. The model follows the real plan: the square *garbhagriha* base, the **13-tier pyramidal vimana**, the **octagonal sikhara** dome and kalasa, the gopura entrances and the **Nandi mandapa**. Tiers are cut as separate stepped frames, each with tiny *kudu* arches and pilasters, and stacked with gum.\n- Other replicas: **Thanjavur palace towers** (the Maratha-period armoury and bell tower), **Kumbakonam and Srirangam gopurams**, and **Tiruvarur** temple car (*ther*).\n- Scale is usually 1:200 to 1:500. A tabletop Big Temple can take a worker **two to four weeks**.\n\n### 2. Processional Vahanas and Festival Pieces\n- Miniature **vahanas**: peacock (Murugan), swan (*annam*), bull (*rishabam*), **garuda**, elephant and lion, often set on a little wheeled base.\n- **Mandapa and kudai** (umbrella) models, and *kolu* display pieces for Navaratri.\n\n### 3. Crowns and Headgear\n- **Thalaikattu:** festival headgear and turban-crowns for dancers, folk-theatre actors and temple figures.\n- **Kireedam** bridal crowns, **mundasu** marriage chaplets worn by the groom, and **nethi-chutti** forehead ornaments.\n- Because netti weighs almost nothing (see the cell-matrix concept dossier), a large crown can be worn for hours.\n\n### 4. Netti Garlands and Floral Offerings\n- **Netti malai:** garlands of pith flowers, beads and fringed tassels. They do not wilt, so they are used where fresh flowers cannot be renewed daily, and for weddings and installation rites.\n- Pith imitations of jasmine, lotus and marigold are offered to deities and hung on processional images.\n"
  },
  {
    "slug": "concept-aeschynomene-aspera-parenchymatous-spongy-cell-matrix-and-hygroscopic-pliability",
    "file": "concept-aeschynomene-aspera-parenchymatous-spongy-cell-matrix-and-hygroscopic-pliability.md",
    "category": "concept",
    "name_en": "Aeschynomene aspera Parenchymatous Spongy Cell Matrix & Hygroscopic Pliability",
    "name_ta": "நெட்டியின் பாரென்கைமா கடற்பஞ்சு செல் அமைப்பு மற்றும் ஈரம் உறிஞ்சும் நெகிழ்வுத்தன்மை",
    "era": "Medieval Era to Colonial Era",
    "year_start": 1100,
    "year_end": 1950,
    "thinai": "marutham",
    "summary_en": "Why netti behaves the way it does: the white 'pith' of Aeschynomene aspera is really secondary xylem made almost entirely of thin-walled, unlignified, air-filled parenchyma cells in a closed-cell honeycomb, with sparse narrow vessels, giving an ultralight density of about 0.05-0.08 g/cm3 (lighter than balsa and cork) and porosity above 90 percent; aerenchyma-like air spaces keep the marsh plant afloat, the cellulose-pectin walls collapse cleanly under a sharp edge, and the material is hygroscopic, softening and becoming pliable when humidified and crisp when dry, which carvers exploit for bending petals and curls.",
    "summary_ta": "நெட்டியின் தன்மை ஏன்: நெட்டியின் வெண் 'தக்கை' உண்மையில் இரண்டாம் நிலை சைலம்; மெல்லிய சுவர், லிக்னின் இல்லாத, காற்று நிறைந்த பாரென்கைமா செல்களின் மூடிய தேன்கூடு அமைப்பு, அரிதான குறுகிய குழாய்கள்; அடர்த்தி சுமார் 0.05-0.08 கி/செ.மீ³ (பால்சா, கார்க்கை விட இலேசு), 90% மேல் துளைத்தன்மை; காற்றறைகள் சதுப்புத் தாவரத்தை மிதக்க வைக்கின்றன; செல்லுலோஸ்-பெக்டின் சுவர்கள் கூர்முனையில் சுத்தமாக நசுங்குகின்றன; ஈரத்தில் மென்மையாகி வளையும், உலர்ந்தால் மொறுமொறுப்பு.",
    "sources": [
      "Metcalfe, C.R. & Chalk, L., Anatomy of the Dicotyledons (1950), Leguminosae: Aeschynomene",
      "Ghosh, S.S. & Purkayastha, S.K., Anatomy of Shola (Aeschynomene aspera), Indian Forester (1960s)",
      "Gibson, L.J. & Ashby, M.F., Cellular Solids: Structure and Properties (2nd ed., 1997)",
      "Watt, G., A Dictionary of the Economic Products of India, Vol. I (1889)"
    ],
    "content": "---\nslug: concept-aeschynomene-aspera-parenchymatous-spongy-cell-matrix-and-hygroscopic-pliability\ncategory: concept\nname_en: Aeschynomene aspera Parenchymatous Spongy Cell Matrix & Hygroscopic Pliability\nname_ta: நெட்டியின் பாரென்கைமா கடற்பஞ்சு செல் அமைப்பு மற்றும் ஈரம் உறிஞ்சும் நெகிழ்வுத்தன்மை\nera: Medieval Era to Colonial Era\nyear_start: 1100\nyear_end: 1950\nthinai: marutham\nsummary_en: Why netti behaves the way it does: the white 'pith' of Aeschynomene aspera is really secondary xylem made almost entirely of thin-walled, unlignified, air-filled parenchyma cells in a closed-cell honeycomb, with sparse narrow vessels, giving an ultralight density of about 0.05-0.08 g/cm3 (lighter than balsa and cork) and porosity above 90 percent; aerenchyma-like air spaces keep the marsh plant afloat, the cellulose-pectin walls collapse cleanly under a sharp edge, and the material is hygroscopic, softening and becoming pliable when humidified and crisp when dry, which carvers exploit for bending petals and curls.\nsummary_ta: நெட்டியின் தன்மை ஏன்: நெட்டியின் வெண் 'தக்கை' உண்மையில் இரண்டாம் நிலை சைலம்; மெல்லிய சுவர், லிக்னின் இல்லாத, காற்று நிறைந்த பாரென்கைமா செல்களின் மூடிய தேன்கூடு அமைப்பு, அரிதான குறுகிய குழாய்கள்; அடர்த்தி சுமார் 0.05-0.08 கி/செ.மீ³ (பால்சா, கார்க்கை விட இலேசு), 90% மேல் துளைத்தன்மை; காற்றறைகள் சதுப்புத் தாவரத்தை மிதக்க வைக்கின்றன; செல்லுலோஸ்-பெக்டின் சுவர்கள் கூர்முனையில் சுத்தமாக நசுங்குகின்றன; ஈரத்தில் மென்மையாகி வளையும், உலர்ந்தால் மொறுமொறுப்பு.\nsources:\n  - Metcalfe, C.R. & Chalk, L., Anatomy of the Dicotyledons (1950), Leguminosae: Aeschynomene\n  - Ghosh, S.S. & Purkayastha, S.K., Anatomy of Shola (Aeschynomene aspera), Indian Forester (1960s)\n  - Gibson, L.J. & Ashby, M.F., Cellular Solids: Structure and Properties (2nd ed., 1997)\n  - Watt, G., A Dictionary of the Economic Products of India, Vol. I (1889)\n---\n\n# Aeschynomene aspera Parenchymatous Spongy Cell Matrix & Hygroscopic Pliability\n\n### 1. Not Pith but Soft Wood\n- Botanically the white tissue of the netti stem is mostly **secondary xylem** (wood) laid down by the cambium, not the central pith. The true pith is only a thin core, often hollow.\n- Unlike normal wood, this xylem is made almost entirely of **thin-walled parenchyma** with **little or no lignin**. Fibres are few and vessels are **sparse and narrow**.\n\n### 2. Closed-Cell Honeycomb\n- Under a microscope the tissue looks like a **honeycomb of polygonal cells**, each filled with air and sealed by a thin cellulose-pectin wall.\n- **Density** is about **0.05-0.08 g/cm³**. Balsa is about 0.1-0.2 and cork about 0.12-0.24, so netti is one of the lightest natural solids used in craft.\n- **Porosity** is above 90 %. In the marsh these air spaces work like **aerenchyma**, keeping the stem buoyant and supplying air to submerged parts.\n\n### 3. Why It Cuts Cleanly\n- When a sharp edge passes, the thin walls **collapse locally** instead of splitting along grain. The cut face is smooth and white and the edge stays crisp.\n- A dull edge crushes many cell rows and leaves a grey, fibrous surface. This is why stropping matters so much (see the tools dossier).\n- Light scattering at millions of air-wall interfaces gives the **ivory-white** colour and the soft sheen.\n\n### 4. Hygroscopic Pliability\n- The unlignified walls absorb moisture from air. **Humidified** netti (breathed on, or kept near a damp cloth) becomes **soft and pliable**, and petals, curls and tassels can be bent and pressed into shape.\n- As it **dries** the shape sets and the material becomes crisp again. This is the same principle as shaping wet paper.\n- The same property is the weakness of finished work: in monsoon damp it sags and can mould, so pieces are cased.\n\n### 5. Comparison with Bengal Shola\n- Bengal *shola* comes from *Aeschynomene aspera* and *A. indica*. Craftsmen there prefer the thicker, whiter *A. aspera* stems, and so do Thanjavur workers.\n- The same lightness gave the material its colonial use for **sola topi** pith helmets.\n"
  },
  {
    "slug": "concept-kaveri-marshland-hydrophyte-cyclical-harvesting-and-wetland-reed-ecology",
    "file": "concept-kaveri-marshland-hydrophyte-cyclical-harvesting-and-wetland-reed-ecology.md",
    "category": "concept",
    "name_en": "Kaveri Marshland Hydrophyte Cyclical Harvesting & Wetland Reed Ecology",
    "name_ta": "காவிரிச் சதுப்பு நீர்த்தாவர சுழற்சி அறுவடை மற்றும் ஈரநில நாணல் சூழலியல்",
    "era": "Medieval Era to Colonial Era",
    "year_start": 1000,
    "year_end": 1950,
    "thinai": "marutham",
    "summary_en": "The ecology behind netti supply: Aeschynomene aspera is an annual leguminous hydrophyte that springs up from seed in waterlogged paddy margins, eri tank beds, kulam ponds and swampy kollams of the lower Kaveri delta after the south-west and north-east monsoon floods, reaching 1.5-2.5 m in a season; root nodules with Rhizobium fix nitrogen and enrich the paddy soil; harvesters wade waist-deep after the post-monsoon recession (Thai-Masi), pull or cut mature stems at the base, leave seed pods to shatter for next year's stand, and float bundles out to dry on tank bunds, a cyclical, self-renewing harvest tied to the marutham wetland calendar.",
    "summary_ta": "நெட்டி கிடைப்பின் சூழலியல்: நெட்டி ஒரு ஆண்டுத் தாவரம், பருப்புக் குடும்ப நீர்த்தாவரம்; தென்மேற்கு, வடகிழக்குப் பருவமழை வெள்ளத்திற்குப் பின் கீழ்க் காவிரிப் படுகையின் நீர்தேங்கிய வயல் ஓரங்கள், ஏரிப் படுகைகள், குளங்கள், சதுப்புக் கொல்லைகளில் விதையிலிருந்து முளைத்து ஒரு பருவத்தில் 1.5-2.5 மீ வளரும்; வேர் முடிச்சுகளின் ரைசோபியம் நைட்ரஜனை நிலைப்படுத்தி வயல் மண்ணை வளமாக்கும்; நீர் வடிந்த பின் தை-மாசியில் இடுப்பளவு நீரில் இறங்கி முதிர்ந்த தண்டுகளை அடியில் வெட்டி, அடுத்த ஆண்டுக்கு விதைக் காய்களை விட்டு, கட்டுகளை மிதக்கவிட்டு ஏரிக்கரையில் உலர்த்துதல்.",
    "sources": [
      "Gamble, J.S., Flora of the Presidency of Madras, Vol. I (1915), Leguminosae: Aeschynomene aspera",
      "Cook, C.D.K., Aquatic and Wetland Plants of India (1996)",
      "Ladha, J.K. et al., Stem-nodulating legumes as green manure in lowland rice, Plant and Soil (1992)",
      "Thanjavur District Gazetteer (Madras District Gazetteers, Hemingway, 1906)"
    ],
    "content": "---\nslug: concept-kaveri-marshland-hydrophyte-cyclical-harvesting-and-wetland-reed-ecology\ncategory: concept\nname_en: Kaveri Marshland Hydrophyte Cyclical Harvesting & Wetland Reed Ecology\nname_ta: காவிரிச் சதுப்பு நீர்த்தாவர சுழற்சி அறுவடை மற்றும் ஈரநில நாணல் சூழலியல்\nera: Medieval Era to Colonial Era\nyear_start: 1000\nyear_end: 1950\nthinai: marutham\nsummary_en: The ecology behind netti supply: Aeschynomene aspera is an annual leguminous hydrophyte that springs up from seed in waterlogged paddy margins, eri tank beds, kulam ponds and swampy kollams of the lower Kaveri delta after the south-west and north-east monsoon floods, reaching 1.5-2.5 m in a season; root nodules with Rhizobium fix nitrogen and enrich the paddy soil; harvesters wade waist-deep after the post-monsoon recession (Thai-Masi), pull or cut mature stems at the base, leave seed pods to shatter for next year's stand, and float bundles out to dry on tank bunds, a cyclical, self-renewing harvest tied to the marutham wetland calendar.\nsummary_ta: நெட்டி கிடைப்பின் சூழலியல்: நெட்டி ஒரு ஆண்டுத் தாவரம், பருப்புக் குடும்ப நீர்த்தாவரம்; தென்மேற்கு, வடகிழக்குப் பருவமழை வெள்ளத்திற்குப் பின் கீழ்க் காவிரிப் படுகையின் நீர்தேங்கிய வயல் ஓரங்கள், ஏரிப் படுகைகள், குளங்கள், சதுப்புக் கொல்லைகளில் விதையிலிருந்து முளைத்து ஒரு பருவத்தில் 1.5-2.5 மீ வளரும்; வேர் முடிச்சுகளின் ரைசோபியம் நைட்ரஜனை நிலைப்படுத்தி வயல் மண்ணை வளமாக்கும்; நீர் வடிந்த பின் தை-மாசியில் இடுப்பளவு நீரில் இறங்கி முதிர்ந்த தண்டுகளை அடியில் வெட்டி, அடுத்த ஆண்டுக்கு விதைக் காய்களை விட்டு, கட்டுகளை மிதக்கவிட்டு ஏரிக்கரையில் உலர்த்துதல்.\nsources:\n  - Gamble, J.S., Flora of the Presidency of Madras, Vol. I (1915), Leguminosae: Aeschynomene aspera\n  - Cook, C.D.K., Aquatic and Wetland Plants of India (1996)\n  - Ladha, J.K. et al., Stem-nodulating legumes as green manure in lowland rice, Plant and Soil (1992)\n  - Thanjavur District Gazetteer (Madras District Gazetteers, Hemingway, 1906)\n---\n\n# Kaveri Marshland Hydrophyte Cyclical Harvesting & Wetland Reed Ecology\n\n### 1. The Plant\n- *Aeschynomene aspera* L. (Fabaceae) is an **annual, erect hydrophyte** 1.5-2.5 m tall with feathery pinnate leaves, yellow pea flowers and jointed seed pods (*loments*).\n- The stem thickens fast in standing water, building up the light white wood. Plants grown in deeper water have **thicker, whiter stems**, which workers prize.\n\n### 2. Habitat in the Kaveri Delta\n- It grows in **waterlogged paddy margins, eri tank beds, kulam ponds, irrigation channel edges and swampy kollams** across the lower Kaveri delta: the Thanjavur, Papanasam, Kumbakonam and Tiruvarur country.\n- These are classic **marutham** (cultivated riverine plain) landscapes in Sangam poetic geography, where reeds, lotus and paddy share the water.\n\n### 3. Nitrogen Fixing\n- Like many *Aeschynomene*, it carries **root nodules with Rhizobium-type bacteria** and some relatives also nodulate on the stem. Farmers saw it as harmless or even good for the paddy soil.\n- After harvest the roots and leaves left in the mud act as **green manure**.\n\n### 4. The Harvest Cycle\n1. **Germination:** seeds sprout when the monsoon floods (south-west, then north-east in Aippasi-Karthigai) fill the low ground.\n2. **Growth:** three to five months of standing water.\n3. **Harvest:** after the waters recede, in **Thai-Masi** (January-March), harvesters wade in **waist-deep**, pull or cut mature stems at the base.\n4. **Seed reserve:** some plants are left standing so the pods **shatter** and seed the next season's stand. No sowing is needed.\n5. **Transport and drying:** bundles are floated out, carried to tank bunds and dried in the sun.\n\n### 5. Threats\n- Drainage of wetlands, herbicide use in paddy and conversion of tank beds have reduced wild stands. Workers today often buy stems from farther afield, a key concern for the craft's survival.\n"
  },
  {
    "slug": "concept-maratha-and-nayaka-royal-court-netti-art-patronage-and-sacerdotal-garlandry",
    "file": "concept-maratha-and-nayaka-royal-court-netti-art-patronage-and-sacerdotal-garlandry.md",
    "category": "concept",
    "name_en": "Maratha & Nayaka Royal Court Netti Art Patronage & Sacerdotal Garlandry",
    "name_ta": "மராட்டிய, நாயக்க அரசவை நெட்டிக் கலை ஆதரவு மற்றும் கோயில் மாலைக் கலை",
    "era": "Nayaka Era to Thanjavur Maratha Era",
    "year_start": 1532,
    "year_end": 1855,
    "thinai": "marutham",
    "summary_en": "How royal and temple patronage shaped netti art: the Thanjavur Nayakas (Sevappa, Achyutappa, Raghunatha) expanded temple festivals and mandapas, and the Thanjavur Maratha Bhonsle rulers from Ekoji (Venkoji) to Serfoji II and Shivaji II supported court workshops (karkhanas) alongside Thanjavur painting, Tanjore dolls and art plates; netti workers supplied court and durbar decorations, Navaratri and Dasara displays, pith models of the Big Temple for royal gifts, and sacerdotal garlandry: pith malai, kudai umbrellas and canopies for the utsava murti that lasted through a festival without wilting.",
    "summary_ta": "அரசு, கோயில் ஆதரவு நெட்டிக் கலையை வடிவமைத்தது: தஞ்சை நாயக்கர்கள் (செவ்வப்பர், அச்சுதப்பர், ரகுநாதர்) கோயில் விழாக்களையும் மண்டபங்களையும் பெருக்கினர்; ஏகோஜி முதல் சரபோஜி II, சிவாஜி II வரை தஞ்சை மராட்டிய போன்ஸ்லே அரசர்கள் தஞ்சாவூர் ஓவியம், தலையாட்டி பொம்மை, கலைத்தட்டுடன் அரசவைப் பட்டறைகளை (கார்கானா) ஆதரித்தனர்; நெட்டித் தொழிலாளர் அரசவை அலங்காரம், நவராத்திரி-தசரா காட்சி, அரச பரிசுக்கான பெரிய கோயில் மாதிரி, உற்சவ மூர்த்திக்கு வாடாத நெட்டி மாலை, குடை, விதானம் வழங்கினர்.",
    "sources": [
      "Vriddhagirisan, V., The Nayaks of Tanjore (1942)",
      "Srinivasan, K.R., Thanjavur Maratha records: Modi documents of the Saraswathi Mahal Library (catalogue series)",
      "Subramanian, K.R., The Maratha Rajas of Tanjore (1928)",
      "Appasamy, J., Tanjavur Painting of the Maratha Period (1980)"
    ],
    "content": "---\nslug: concept-maratha-and-nayaka-royal-court-netti-art-patronage-and-sacerdotal-garlandry\ncategory: concept\nname_en: Maratha & Nayaka Royal Court Netti Art Patronage & Sacerdotal Garlandry\nname_ta: மராட்டிய, நாயக்க அரசவை நெட்டிக் கலை ஆதரவு மற்றும் கோயில் மாலைக் கலை\nera: Nayaka Era to Thanjavur Maratha Era\nyear_start: 1532\nyear_end: 1855\nthinai: marutham\nsummary_en: How royal and temple patronage shaped netti art: the Thanjavur Nayakas (Sevappa, Achyutappa, Raghunatha) expanded temple festivals and mandapas, and the Thanjavur Maratha Bhonsle rulers from Ekoji (Venkoji) to Serfoji II and Shivaji II supported court workshops (karkhanas) alongside Thanjavur painting, Tanjore dolls and art plates; netti workers supplied court and durbar decorations, Navaratri and Dasara displays, pith models of the Big Temple for royal gifts, and sacerdotal garlandry: pith malai, kudai umbrellas and canopies for the utsava murti that lasted through a festival without wilting.\nsummary_ta: அரசு, கோயில் ஆதரவு நெட்டிக் கலையை வடிவமைத்தது: தஞ்சை நாயக்கர்கள் (செவ்வப்பர், அச்சுதப்பர், ரகுநாதர்) கோயில் விழாக்களையும் மண்டபங்களையும் பெருக்கினர்; ஏகோஜி முதல் சரபோஜி II, சிவாஜி II வரை தஞ்சை மராட்டிய போன்ஸ்லே அரசர்கள் தஞ்சாவூர் ஓவியம், தலையாட்டி பொம்மை, கலைத்தட்டுடன் அரசவைப் பட்டறைகளை (கார்கானா) ஆதரித்தனர்; நெட்டித் தொழிலாளர் அரசவை அலங்காரம், நவராத்திரி-தசரா காட்சி, அரச பரிசுக்கான பெரிய கோயில் மாதிரி, உற்சவ மூர்த்திக்கு வாடாத நெட்டி மாலை, குடை, விதானம் வழங்கினர்.\nsources:\n  - Vriddhagirisan, V., The Nayaks of Tanjore (1942)\n  - Srinivasan, K.R., Thanjavur Maratha records: Modi documents of the Saraswathi Mahal Library (catalogue series)\n  - Subramanian, K.R., The Maratha Rajas of Tanjore (1928)\n  - Appasamy, J., Tanjavur Painting of the Maratha Period (1980)\n---\n\n# Maratha & Nayaka Royal Court Netti Art Patronage & Sacerdotal Garlandry\n\n### 1. The Nayaka Foundation (1532-1673)\n- The **Thanjavur Nayakas** (Sevappa, Achyutappa, Raghunatha, Vijayaraghava) rebuilt and enlarged temples across the delta, added **mandapas, gopurams and festival halls**, and multiplied the yearly **utsava** calendar.\n- More festivals meant more demand for temporary decoration: canopies, garlands, umbrellas and arches. Light, white, non-wilting netti fitted that demand.\n\n### 2. The Thanjavur Maratha Court (1676-1855)\n- **Ekoji (Venkoji)** founded the Bhonsle line. Later rulers, especially **Tulaja I, Pratapsingh, Serfoji II (1798-1832)** and **Shivaji II**, ran court workshops (*karkhanas*) for painting, metalwork, dolls and decorative crafts.\n- Netti work sat in this same courtly world as **Thanjavur painting**, **Tanjore dolls** (*thalaiyatti bommai*) and **art plates**. Pith models and decorations were made for durbars, weddings and **Navaratri/Dasara** displays.\n- Detailed **models of the Big Temple** and palace towers became fitting **royal gifts** to visitors and, in the colonial period, to British officers.\n- Specific documentary mentions of netti in Maratha Modi records are not well published; much of this account rests on craft tradition and the general record of court karkhanas.\n\n### 3. Sacerdotal Garlandry\n- In temple use netti belongs to **alankaram**, the dressing of the image. For the **utsava murti** carried in procession, pith supplies **garlands (malai), kudai umbrellas, small canopies (vitanam), prabha frames and kireedam crowns**.\n- Fresh flower garlands wilt in hours under lamps and sun. Pith garlands last the whole festival and can be kept for the next.\n- Garland-making for temples was itself an old endowed service (see the epigraph text dossier), so netti joined a long tradition of temple garlandry rather than replacing it.\n"
  },
  {
    "slug": "institution-netti-thozhilalar-guilds-and-temple-utsava-alankaram-cooperative-brotherhoods",
    "file": "institution-netti-thozhilalar-guilds-and-temple-utsava-alankaram-cooperative-brotherhoods.md",
    "category": "institution",
    "name_en": "Netti Thozhilalar Guilds & Temple Utsava Alankaram Cooperative Brotherhoods",
    "name_ta": "நெட்டித் தொழிலாளர் சங்கங்கள் மற்றும் கோயில் உற்சவ அலங்காரக் கூட்டுறவுச் சகோதரத்துவம்",
    "era": "Medieval Era to Modern Era",
    "year_start": 1600,
    "year_end": 2025,
    "thinai": "marutham",
    "summary_en": "The social organisation of netti work: hereditary family workshops of netti thozhilalar (pith workers) in Thanjavur and Papanasam where fathers, wives and children share slicing, cutting and gluing; informal brotherhoods that took contracts for temple utsava alankaram (decorating processional deities, vahanas and ther cars for Brahmotsavam, Chithirai and Masi festivals) and shared stem supply and tools; and their modern successors, the Thanjavur netti work artisans' cooperative society, Poompuhar sales outlets, DC (Handicrafts) training schemes and the Geographical Indication registered for Thanjavur Netti Works.",
    "summary_ta": "நெட்டி வேலையின் சமூக அமைப்பு: தஞ்சாவூர், பாபநாசத்தில் தந்தை, மனைவி, பிள்ளைகள் சீவுதல், வெட்டுதல், ஒட்டுதல் பகிரும் பரம்பரைக் குடும்பப் பட்டறைகள்; பிரம்மோற்சவம், சித்திரை, மாசி விழாக்களுக்கு உற்சவ மூர்த்தி, வாகனம், தேர் அலங்காரம் ஒப்பந்தம் எடுத்து தண்டு, கருவிகளைப் பகிர்ந்த சகோதரக் குழுக்கள்; தற்போதைய தஞ்சாவூர் நெட்டி வேலைக் கைவினைஞர் கூட்டுறவுச் சங்கம், பூம்புகார் விற்பனை நிலையங்கள், கைவினைப் பயிற்சித் திட்டங்கள், தஞ்சாவூர் நெட்டி வேலைக்குப் பதிவான புவிசார் குறியீடு.",
    "sources": [
      "Geographical Indications Registry, Chennai: Thanjavur Netti Works GI (applicant and producer details)",
      "Office of the Development Commissioner (Handicrafts), Ministry of Textiles: Pith craft cluster reports, Thanjavur",
      "Census of India 1961, Vol. IX Madras, Part VII-A: Handicrafts and Artisans",
      "Poompuhar (TNHDC) annual reports"
    ],
    "content": "---\nslug: institution-netti-thozhilalar-guilds-and-temple-utsava-alankaram-cooperative-brotherhoods\ncategory: institution\nname_en: Netti Thozhilalar Guilds & Temple Utsava Alankaram Cooperative Brotherhoods\nname_ta: நெட்டித் தொழிலாளர் சங்கங்கள் மற்றும் கோயில் உற்சவ அலங்காரக் கூட்டுறவுச் சகோதரத்துவம்\nera: Medieval Era to Modern Era\nyear_start: 1600\nyear_end: 2025\nthinai: marutham\nsummary_en: The social organisation of netti work: hereditary family workshops of netti thozhilalar (pith workers) in Thanjavur and Papanasam where fathers, wives and children share slicing, cutting and gluing; informal brotherhoods that took contracts for temple utsava alankaram (decorating processional deities, vahanas and ther cars for Brahmotsavam, Chithirai and Masi festivals) and shared stem supply and tools; and their modern successors, the Thanjavur netti work artisans' cooperative society, Poompuhar sales outlets, DC (Handicrafts) training schemes and the Geographical Indication registered for Thanjavur Netti Works.\nsummary_ta: நெட்டி வேலையின் சமூக அமைப்பு: தஞ்சாவூர், பாபநாசத்தில் தந்தை, மனைவி, பிள்ளைகள் சீவுதல், வெட்டுதல், ஒட்டுதல் பகிரும் பரம்பரைக் குடும்பப் பட்டறைகள்; பிரம்மோற்சவம், சித்திரை, மாசி விழாக்களுக்கு உற்சவ மூர்த்தி, வாகனம், தேர் அலங்காரம் ஒப்பந்தம் எடுத்து தண்டு, கருவிகளைப் பகிர்ந்த சகோதரக் குழுக்கள்; தற்போதைய தஞ்சாவூர் நெட்டி வேலைக் கைவினைஞர் கூட்டுறவுச் சங்கம், பூம்புகார் விற்பனை நிலையங்கள், கைவினைப் பயிற்சித் திட்டங்கள், தஞ்சாவூர் நெட்டி வேலைக்குப் பதிவான புவிசார் குறியீடு.\nsources:\n  - Geographical Indications Registry, Chennai: Thanjavur Netti Works GI (applicant and producer details)\n  - Office of the Development Commissioner (Handicrafts), Ministry of Textiles: Pith craft cluster reports, Thanjavur\n  - Census of India 1961, Vol. IX Madras, Part VII-A: Handicrafts and Artisans\n  - Poompuhar (TNHDC) annual reports\n---\n\n# Netti Thozhilalar Guilds & Temple Utsava Alankaram Cooperative Brotherhoods\n\n### 1. Family Workshops\n- Netti work is a **household craft**. Men usually slice and plane stems and build large models. Women and children cut petals, roll beads and string garlands.\n- Skills pass from parent to child. Several families in a street often share stem purchases and sell through the same middlemen.\n\n### 2. Utsava Alankaram Brotherhoods\n- Temple festivals need many hands in a short time. Groups of netti workers, often related, took **contracts for utsava alankaram**: dressing processional images, decorating **vahanas** and **ther** cars, and making garlands and umbrellas for **Brahmotsavam**, **Chithirai** and **Masi** festivals.\n- They shared tools, stems and payment. These were informal brotherhoods rather than chartered guilds, but they worked like guilds in controlling who got the temple work.\n\n### 3. Modern Institutions\n- **Cooperative society:** Thanjavur netti workers formed an artisans' cooperative to buy stems in bulk and sell finished work.\n- **Poompuhar** (Tamil Nadu Handicrafts Development Corporation) buys and sells netti replicas through its showrooms.\n- **DC (Handicrafts)** schemes run training, design workshops and craft awards. Master craftsmen have won state and national awards for Big Temple models.\n- **Geographical Indication:** *Thanjavur Netti Works* is registered as a GI of Tamil Nadu, protecting the name for producers of the district.\n\n### 4. Pressures\n- Fewer young people take up the craft. Wetland loss raises stem costs. Synthetic thermocol imitations undercut netti in garlands. GI and cooperative marketing are the main supports.\n"
  },
  {
    "slug": "text-medieval-temple-cholan-and-maratha-epigraphs-on-netti-garlands-and-canopy-tributes",
    "file": "text-medieval-temple-cholan-and-maratha-epigraphs-on-netti-garlands-and-canopy-tributes.md",
    "category": "text",
    "name_en": "Medieval Temple Cholan & Maratha Epigraphs on Netti Garlands & Canopy Tributes",
    "name_ta": "நெட்டி மாலைகள் மற்றும் விதானக் காணிக்கைகள் பற்றிய இடைக்காலச் சோழ, மராட்டியக் கோயில் கல்வெட்டுகள்",
    "era": "Chola Era to Thanjavur Maratha Era",
    "year_start": 985,
    "year_end": 1855,
    "thinai": "marutham",
    "summary_en": "The written record around temple garlands and canopies: Rajaraja I's Brihadisvara inscriptions (South Indian Inscriptions Vol. II) list endowments of vitanam canopies, kudai umbrellas and pattam ornaments and assign lands to tirumalai garland-makers and nandavanam flower-garden keepers; tirumalai-ppuram and tiru-nandavanam-ppuram grants recur in Chola records across the delta; later Nayaka and Maratha copper plates and Modi records note festival alankaram expenses. The specific word netti is rarely if ever attested in Chola epigraphs, so these texts document the garland institution netti work later served rather than pith itself.",
    "summary_ta": "கோயில் மாலைகள், விதானங்கள் பற்றிய எழுத்துப் பதிவு: முதலாம் ராஜராஜனின் பெரிய கோயில் கல்வெட்டுகள் (தென்னிந்தியக் கல்வெட்டுகள் தொகுதி II) விதானம், குடை, பட்டம் காணிக்கைகளையும், திருமாலை தொடுப்போர், நந்தவனக் காவலர்க்கான நிலங்களையும் பதிவு செய்கின்றன; திருமாலைப்புறம், திருநந்தவனப்புறம் கொடைகள் படுகை முழுதும் வருகின்றன; பின்னர் நாயக்க, மராட்டியச் செப்பேடுகள், மோடி ஆவணங்கள் விழா அலங்காரச் செலவுகளைக் குறிக்கின்றன. 'நெட்டி' என்ற சொல் சோழக் கல்வெட்டுகளில் அரிதாகவே காணப்படுவதால் இவை நெட்டி பிற்காலத்தில் சேவை செய்த மாலை நிறுவனத்தையே ஆவணப்படுத்துகின்றன.",
    "sources": [
      "Hultzsch, E. (ed.), South Indian Inscriptions, Vol. II: Tamil Inscriptions of the Rajarajesvara Temple at Tanjavur (1891-1913)",
      "Annual Reports on (South) Indian Epigraphy, Madras (ARE), delta temple garland endowments",
      "Karashima, N., A Concordance of Nayakas: The Vijayanagar Inscriptions in South India (2002)",
      "Saraswathi Mahal Library, Thanjavur: Modi Records of the Thanjavur Maratha Court (catalogue)"
    ],
    "content": "---\nslug: text-medieval-temple-cholan-and-maratha-epigraphs-on-netti-garlands-and-canopy-tributes\ncategory: text\nname_en: Medieval Temple Cholan & Maratha Epigraphs on Netti Garlands & Canopy Tributes\nname_ta: நெட்டி மாலைகள் மற்றும் விதானக் காணிக்கைகள் பற்றிய இடைக்காலச் சோழ, மராட்டியக் கோயில் கல்வெட்டுகள்\nera: Chola Era to Thanjavur Maratha Era\nyear_start: 985\nyear_end: 1855\nthinai: marutham\nsummary_en: The written record around temple garlands and canopies: Rajaraja I's Brihadisvara inscriptions (South Indian Inscriptions Vol. II) list endowments of vitanam canopies, kudai umbrellas and pattam ornaments and assign lands to tirumalai garland-makers and nandavanam flower-garden keepers; tirumalai-ppuram and tiru-nandavanam-ppuram grants recur in Chola records across the delta; later Nayaka and Maratha copper plates and Modi records note festival alankaram expenses. The specific word netti is rarely if ever attested in Chola epigraphs, so these texts document the garland institution netti work later served rather than pith itself.\nsummary_ta: கோயில் மாலைகள், விதானங்கள் பற்றிய எழுத்துப் பதிவு: முதலாம் ராஜராஜனின் பெரிய கோயில் கல்வெட்டுகள் (தென்னிந்தியக் கல்வெட்டுகள் தொகுதி II) விதானம், குடை, பட்டம் காணிக்கைகளையும், திருமாலை தொடுப்போர், நந்தவனக் காவலர்க்கான நிலங்களையும் பதிவு செய்கின்றன; திருமாலைப்புறம், திருநந்தவனப்புறம் கொடைகள் படுகை முழுதும் வருகின்றன; பின்னர் நாயக்க, மராட்டியச் செப்பேடுகள், மோடி ஆவணங்கள் விழா அலங்காரச் செலவுகளைக் குறிக்கின்றன. 'நெட்டி' என்ற சொல் சோழக் கல்வெட்டுகளில் அரிதாகவே காணப்படுவதால் இவை நெட்டி பிற்காலத்தில் சேவை செய்த மாலை நிறுவனத்தையே ஆவணப்படுத்துகின்றன.\nsources:\n  - Hultzsch, E. (ed.), South Indian Inscriptions, Vol. II: Tamil Inscriptions of the Rajarajesvara Temple at Tanjavur (1891-1913)\n  - Annual Reports on (South) Indian Epigraphy, Madras (ARE), delta temple garland endowments\n  - Karashima, N., A Concordance of Nayakas: The Vijayanagar Inscriptions in South India (2002)\n  - Saraswathi Mahal Library, Thanjavur: Modi Records of the Thanjavur Maratha Court (catalogue)\n---\n\n# Medieval Temple Cholan & Maratha Epigraphs on Netti Garlands & Canopy Tributes\n\n### 1. Rajaraja's Big Temple Inscriptions\n- The inscriptions on the Brihadisvara (Rajarajesvara) temple, edited in **South Indian Inscriptions Vol. II**, list Rajaraja I's and his queens' gifts in great detail: gold and jewelled ornaments, **pattam** (forehead plates), **kudai** umbrellas, **vitanam** canopies over the image, lamps and vessels.\n- They also allot land and pay to temple servants, among them people who made **garlands** (*tirumalai*) and kept the **nandavanam** flower gardens.\n\n### 2. Garland Grants Across the Delta\n- Chola records repeatedly mention **tirumalai-ppuram** (land whose produce paid for garlands) and **tiru-nandavanam-ppuram** (land for flower gardens).\n- These show garlanding as a **funded, permanent temple service**, centuries before netti work is clearly visible.\n\n### 3. Nayaka and Maratha Records\n- Nayaka grants and Thanjavur Maratha **copper plates** and **Modi** documents in the Saraswathi Mahal Library record festival expenses, temple *kattalai* (endowed services) and decorations for processions.\n- Pith decoration is consistent with this record, but published explicit mentions of *netti* are scarce.\n\n### 4. What the Texts Can and Cannot Show\n- **Can:** that canopies, umbrellas and garlands were endowed temple items, and that garland-makers were salaried servants.\n- **Cannot:** that these early garlands were made of pith. Fresh flowers are the default reading. The link to netti comes from the later craft, which made **non-wilting versions** of the same endowed items.\n"
  },
  {
    "slug": "place-papanasam-ancient-kaveri-marsh-sholapith-and-netti-haven",
    "file": "place-papanasam-ancient-kaveri-marsh-sholapith-and-netti-haven.md",
    "category": "place",
    "name_en": "Papanasam: Ancient Kaveri Marsh Sholapith & Netti Haven",
    "name_ta": "பாபநாசம்: பண்டைய காவிரிச் சதுப்பு நெட்டி வேலை மையம்",
    "era": "Medieval to Colonial Era",
    "year_start": 1000,
    "year_end": 1950,
    "thinai": "marutham",
    "lat": 10.9239,
    "lng": 79.2814,
    "summary_en": "Papanasam on the Kaveri between Thanjavur and Kumbakonam, in the heart of the delta: a taluk town of paddy fields, channels and tanks whose low marshy ground supplied netti stems; famed for the 108 Sivalingam temple (Ramalingaswamy) and the Pallaivanathar temple, it lies among the festival temples of Thirukarukavur, Swamimalai and Kumbakonam that consumed netti garlands and alankaram, and with nearby Thanjavur forms the home cluster of Thanjavur Netti Works, a sholapith haven where marsh, river and temple economy met.",
    "summary_ta": "தஞ்சாவூருக்கும் கும்பகோணத்துக்கும் இடையே காவிரிக் கரையில் படுகையின் நடுவில் உள்ள பாபநாசம்: வயல்கள், வாய்க்கால்கள், குளங்கள் கொண்ட வட்ட நகரம்; இதன் தாழ்ந்த சதுப்பு நிலம் நெட்டித் தண்டுகளை வழங்கியது; 108 சிவலிங்கக் கோயில் (இராமலிங்கசுவாமி), பாலைவனநாதர் கோயிலுக்குப் புகழ் பெற்றது; திருக்கருகாவூர், சுவாமிமலை, கும்பகோணம் விழாக் கோயில்களிடையே அமைந்து நெட்டி மாலை, அலங்காரத் தேவையை நிறைவு செய்தது; அருகிலுள்ள தஞ்சாவூருடன் தஞ்சாவூர் நெட்டி வேலையின் தாயகத் தொகுதி.",
    "sources": [
      "Thanjavur District Gazetteer (Madras District Gazetteers, Hemingway, 1906), Papanasam taluk",
      "Geographical Indications Registry, Chennai: Thanjavur Netti Works GI Journal (production area)",
      "Annual Reports on Indian Epigraphy: Papanasam and Thirukarukavur temple inscriptions",
      "Survey of India topographic sheets, Kaveri delta (Papanasam)"
    ],
    "content": "---\nslug: place-papanasam-ancient-kaveri-marsh-sholapith-and-netti-haven\ncategory: place\nname_en: Papanasam: Ancient Kaveri Marsh Sholapith & Netti Haven\nname_ta: பாபநாசம்: பண்டைய காவிரிச் சதுப்பு நெட்டி வேலை மையம்\nera: Medieval to Colonial Era\nyear_start: 1000\nyear_end: 1950\nthinai: marutham\nlat: 10.9239\nlng: 79.2814\nsummary_en: Papanasam on the Kaveri between Thanjavur and Kumbakonam, in the heart of the delta: a taluk town of paddy fields, channels and tanks whose low marshy ground supplied netti stems; famed for the 108 Sivalingam temple (Ramalingaswamy) and the Pallaivanathar temple, it lies among the festival temples of Thirukarukavur, Swamimalai and Kumbakonam that consumed netti garlands and alankaram, and with nearby Thanjavur forms the home cluster of Thanjavur Netti Works, a sholapith haven where marsh, river and temple economy met.\nsummary_ta: தஞ்சாவூருக்கும் கும்பகோணத்துக்கும் இடையே காவிரிக் கரையில் படுகையின் நடுவில் உள்ள பாபநாசம்: வயல்கள், வாய்க்கால்கள், குளங்கள் கொண்ட வட்ட நகரம்; இதன் தாழ்ந்த சதுப்பு நிலம் நெட்டித் தண்டுகளை வழங்கியது; 108 சிவலிங்கக் கோயில் (இராமலிங்கசுவாமி), பாலைவனநாதர் கோயிலுக்குப் புகழ் பெற்றது; திருக்கருகாவூர், சுவாமிமலை, கும்பகோணம் விழாக் கோயில்களிடையே அமைந்து நெட்டி மாலை, அலங்காரத் தேவையை நிறைவு செய்தது; அருகிலுள்ள தஞ்சாவூருடன் தஞ்சாவூர் நெட்டி வேலையின் தாயகத் தொகுதி.\nsources:\n  - Thanjavur District Gazetteer (Madras District Gazetteers, Hemingway, 1906), Papanasam taluk\n  - Geographical Indications Registry, Chennai: Thanjavur Netti Works GI Journal (production area)\n  - Annual Reports on Indian Epigraphy: Papanasam and Thirukarukavur temple inscriptions\n  - Survey of India topographic sheets, Kaveri delta (Papanasam)\n---\n\n# Papanasam: Ancient Kaveri Marsh Sholapith & Netti Haven\n\n### 1. Setting\n- **Papanasam** (10.9239° N, 79.2814° E) lies on the south bank of the **Kaveri** about 25 km north-east of **Thanjavur** and 15 km south-west of **Kumbakonam**. The **Kudamurutti** and Kaveri branches and many irrigation channels cross the taluk.\n- The land is flat paddy country with **tanks (eri, kulam) and low, waterlogged patches** where netti grows wild after the floods (see the marshland ecology dossier).\n\n### 2. Temples\n- The **108 Sivalingam temple** (Ramalingaswamy) is linked by legend to Rama's worship after the war in Lanka, and the town's name, \"destroyer of sin\", comes from the same story.\n- The **Pallaivanathar** temple and nearby **Thirukarukavur**, **Swamimalai**, **Thiruvalanchuli** and the great temples of **Kumbakonam** hold a dense calendar of festivals. Each needs garlands, umbrellas and decorated vahanas, the core market for netti work.\n\n### 3. Craft Cluster\n- With **Thanjavur** city, the villages of the Papanasam area make up the home cluster of the **Thanjavur Netti Works** GI. Stems from local marshes were cut, sliced and sold here and in Thanjavur's temple bazaars.\n- Big Temple replicas for the tourist trade are now mostly made in Thanjavur city, while garland and festival work stays close to village temples.\n\n### 4. Why Here\n- The meeting of **marsh** (raw stem), **river** (transport and water) and **temple economy** (demand), within reach of the Nayaka and Maratha courts at Thanjavur, made the Papanasam-Thanjavur belt the natural home of Tamil netti work.\n"
  }
]

EDGES = [
  [
    "concept-kaveri-marshland-hydrophyte-cyclical-harvesting-and-wetland-reed-ecology",
    "supplies_material_to",
    "technology-aeschynomene-aspera-reed-peeling-cylindrical-pith-slicing-and-sheet-planing-technology",
    "material_culture",
    "Medieval Era to Colonial Era",
    "Post-monsoon Thai-Masi harvest of netti stems from delta marshes and tank beds supplies the dried billets that are peeled and spiral-sliced.",
    "Gamble, Flora of the Presidency of Madras (1915); Thanjavur District Gazetteer (1906)"
  ],
  [
    "technology-aeschynomene-aspera-reed-peeling-cylindrical-pith-slicing-and-sheet-planing-technology",
    "applies_concept",
    "concept-aeschynomene-aspera-parenchymatous-spongy-cell-matrix-and-hygroscopic-pliability",
    "material_culture",
    "Medieval Era to Colonial Era",
    "Continuous ribbon slicing works because the unlignified closed-cell parenchyma collapses cleanly under a flat razor edge.",
    "Metcalfe & Chalk, Anatomy of the Dicotyledons (1950)"
  ],
  [
    "technology-aeschynomene-aspera-reed-peeling-cylindrical-pith-slicing-and-sheet-planing-technology",
    "utilizes_artifact",
    "artifact-curved-kaththi-pith-slicing-razors-fine-scalpels-and-softwood-carving-tables",
    "material_culture",
    "Medieval Era to Colonial Era",
    "The long broad single-bevel kaththi is the rotary slicing and planing blade, kept keen on sanaikkal and strop.",
    "Census of India 1961, Handicrafts and Artisans"
  ],
  [
    "technology-netti-velai-scalpel-micro-carving-tamarind-gum-adhesion-and-gold-leaf-embellishment",
    "depends_on",
    "technology-aeschynomene-aspera-reed-peeling-cylindrical-pith-slicing-and-sheet-planing-technology",
    "material_culture",
    "Medieval Era to Colonial Era",
    "Scalpel micro-carving and gum assembly start from the pressed ribbons and planed sheets produced by slicing.",
    "Thanjavur Netti Works GI Journal"
  ],
  [
    "technology-netti-velai-scalpel-micro-carving-tamarind-gum-adhesion-and-gold-leaf-embellishment",
    "produces_artifact",
    "artifact-sholapith-miniature-temple-gopurams-processional-vahanas-and-bridal-crowns",
    "material_culture",
    "Nayaka Era to Colonial Era",
    "Jali-pierced tiers, kalasa finials, gum lamination and gold leaf build the Big Temple vimana replicas, vahanas and bridal crowns.",
    "Poompuhar (TNHDC) catalogues"
  ],
  [
    "concept-aeschynomene-aspera-parenchymatous-spongy-cell-matrix-and-hygroscopic-pliability",
    "explains",
    "artifact-sholapith-miniature-temple-gopurams-processional-vahanas-and-bridal-crowns",
    "material_culture",
    "Medieval Era to Colonial Era",
    "Density of 0.05-0.08 g/cm3 makes large thalaikattu headgear and bridal crowns wearable, and hygroscopic pliability allows bent petals and curls.",
    "Gibson & Ashby, Cellular Solids (1997)"
  ],
  [
    "concept-maratha-and-nayaka-royal-court-netti-art-patronage-and-sacerdotal-garlandry",
    "patronizes_artifact",
    "artifact-sholapith-miniature-temple-gopurams-processional-vahanas-and-bridal-crowns",
    "material_culture",
    "Nayaka Era to Thanjavur Maratha Era",
    "Nayaka festival expansion and Maratha court karkhanas commissioned pith temple models as royal gifts and utsava garlands and canopies.",
    "Subramanian, The Maratha Rajas of Tanjore (1928)"
  ],
  [
    "institution-netti-thozhilalar-guilds-and-temple-utsava-alankaram-cooperative-brotherhoods",
    "organizes_practice",
    "technology-netti-velai-scalpel-micro-carving-tamarind-gum-adhesion-and-gold-leaf-embellishment",
    "material_culture",
    "Medieval Era to Modern Era",
    "Family workshops and utsava alankaram brotherhoods divide carving, gluing and garland stringing and take festival contracts.",
    "DC (Handicrafts) pith craft cluster reports, Thanjavur"
  ],
  [
    "text-medieval-temple-cholan-and-maratha-epigraphs-on-netti-garlands-and-canopy-tributes",
    "documents",
    "concept-maratha-and-nayaka-royal-court-netti-art-patronage-and-sacerdotal-garlandry",
    "material_culture",
    "Chola Era to Thanjavur Maratha Era",
    "Rajaraja's vitanam, kudai and tirumalai garland endowments and later Maratha alankaram records frame the temple garlandry that netti work came to serve.",
    "South Indian Inscriptions Vol. II (Hultzsch)"
  ],
  [
    "place-papanasam-ancient-kaveri-marsh-sholapith-and-netti-haven",
    "hosts_institution",
    "institution-netti-thozhilalar-guilds-and-temple-utsava-alankaram-cooperative-brotherhoods",
    "material_culture",
    "Medieval to Colonial Era",
    "Papanasam's marsh stems and festival temples sustain netti thozhilalar households in the Thanjavur Netti Works GI cluster.",
    "Thanjavur Netti Works GI Journal; Thanjavur District Gazetteer"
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
        props_dict = {"category": d["category"], "canonical_file": d["file"]}
        if "lat" in d and "lng" in d:
            props_dict["lat"] = d["lat"]
            props_dict["lng"] = d["lng"]
        props = json.dumps(props_dict)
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
