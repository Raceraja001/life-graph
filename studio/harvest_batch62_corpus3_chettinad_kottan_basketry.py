#!/usr/bin/env python3
"""
Harvester: Batch 62 - Ancient Tamil Chettinad Kottan Palmyra Palm-Leaf Basketry & Geometric Structural Weaving (Kottan-Kavin-Kalai)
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
    "slug": "technology-kuruthu-olai-tender-palm-leaf-curing-splitting-and-sizing-technology",
    "file": "technology-kuruthu-olai-tender-palm-leaf-curing-splitting-and-sizing-technology.md",
    "category": "technology",
    "name_en": "Kuruthu Olai Tender Palm-Leaf Curing, Splitting & Sizing Technology",
    "name_ta": "குருத்தோலை இளம் பனையோலை பதப்படுத்தல், கிழித்தல் மற்றும் அளவாக்கும் தொழில்நுட்பம்",
    "era": "Medieval to Colonial Era",
    "year_start": 1500,
    "year_end": 1947,
    "thinai": "palai",
    "summary_en": "Kuruthu olai (குருத்தோலை) preparation for Chettinad kottan baskets: the pale, still-folded central spear frond of the palmyra, Borassus flabellifer, is cut before it opens so that its lamina is soft, thin-cuticled and ivory white; the folded segments are opened, the stiff central midrib eerkku (ஈர்க்கு) is stripped out with a thumbnail and knife, and the leaflets are sun-dried for one to two days to drive off free water and then shade-cured indoors for several days so that slow, even moisture loss leaves the fibre supple instead of brittle; before plaiting the cured leaf is briefly dampened or dipped in warm water, and the strips are sized into uniform ribbons, commonly about 3 to 12 mm wide, by drawing them past a fixed brass slicing blade, the sinnu-kathi (சின்னுக் கத்தி), or a comb of blades set to a gauge, so that every ribbon has identical width and the woven checks close without gaps.",
    "summary_ta": "குருத்தோலை தயாரிப்பு: பனை மரத்தின் நடுவில் இன்னும் விரியாத வெளிர்நிற இளம் குருத்தோலையை வெட்டி, மடிப்புகளைப் பிரித்து, நடு ஈர்க்கை உருவி நீக்குகிறார்கள்; ஓரிரு நாள் வெயிலில் உலர்த்தி, பின்னர் பல நாள் நிழலில் பதப்படுத்துவதால் ஓலை உடையாமல் நெகிழ்வாக இருக்கிறது; பின்னும் முன் சிறிது நனைத்து, பித்தளைச் சின்னுக் கத்தியின் வழியே இழுத்து ஒரே அகலமுள்ள நாடாக்களாக அளவாக்குகிறார்கள்.",
    "sources": [
      "S. Muthiah, Meenakshi Meyappan and Visalakshi Ramaswamy, The Chettiar Heritage (Chennai: The Chettiar Heritage, 2000)",
      "M.Rm.Rm. Cultural Foundation, Karaikudi: kottan revival workshop documentation",
      "Jyotindra Jain and Aditi Ranjan (eds.), Handmade in India: A Geographic Encyclopedia of Indian Handicrafts (New Delhi: Council of Handicraft Development Corporations, 2007)",
      "K. T. Davis and D. V. Johnson, Palmyra palm (Borassus flabellifer) uses in South Asia, Economic Botany 41 (1987)"
    ],
    "content": "---\nslug: technology-kuruthu-olai-tender-palm-leaf-curing-splitting-and-sizing-technology\ncategory: technology\nname_en: Kuruthu Olai Tender Palm-Leaf Curing, Splitting & Sizing Technology\nname_ta: குருத்தோலை இளம் பனையோலை பதப்படுத்தல், கிழித்தல் மற்றும் அளவாக்கும் தொழில்நுட்பம்\nera: Medieval to Colonial Era\nyear_start: 1500\nyear_end: 1947\nthinai: palai\nsummary_en: Kuruthu olai (குருத்தோலை) preparation for Chettinad kottan baskets: the pale, still-folded central spear frond of the palmyra, Borassus flabellifer, is cut before it opens so that its lamina is soft, thin-cuticled and ivory white; the folded segments are opened, the stiff central midrib eerkku (ஈர்க்கு) is stripped out with a thumbnail and knife, and the leaflets are sun-dried for one to two days to drive off free water and then shade-cured indoors for several days so that slow, even moisture loss leaves the fibre supple instead of brittle; before plaiting the cured leaf is briefly dampened or dipped in warm water, and the strips are sized into uniform ribbons, commonly about 3 to 12 mm wide, by drawing them past a fixed brass slicing blade, the sinnu-kathi (சின்னுக் கத்தி), or a comb of blades set to a gauge, so that every ribbon has identical width and the woven checks close without gaps.\nsummary_ta: குருத்தோலை தயாரிப்பு: பனை மரத்தின் நடுவில் இன்னும் விரியாத வெளிர்நிற இளம் குருத்தோலையை வெட்டி, மடிப்புகளைப் பிரித்து, நடு ஈர்க்கை உருவி நீக்குகிறார்கள்; ஓரிரு நாள் வெயிலில் உலர்த்தி, பின்னர் பல நாள் நிழலில் பதப்படுத்துவதால் ஓலை உடையாமல் நெகிழ்வாக இருக்கிறது; பின்னும் முன் சிறிது நனைத்து, பித்தளைச் சின்னுக் கத்தியின் வழியே இழுத்து ஒரே அகலமுள்ள நாடாக்களாக அளவாக்குகிறார்கள்.\nsources:\n  - S. Muthiah, Meenakshi Meyappan and Visalakshi Ramaswamy, The Chettiar Heritage (Chennai: The Chettiar Heritage, 2000)\n  - M.Rm.Rm. Cultural Foundation, Karaikudi: kottan revival workshop documentation\n  - Jyotindra Jain and Aditi Ranjan (eds.), Handmade in India: A Geographic Encyclopedia of Indian Handicrafts (New Delhi: Council of Handicraft Development Corporations, 2007)\n  - K. T. Davis and D. V. Johnson, Palmyra palm (Borassus flabellifer) uses in South Asia, Economic Botany 41 (1987)\n---\n\n# Kuruthu Olai Tender Palm-Leaf Curing, Splitting & Sizing Technology\n\nThe **kottan** (கொட்டான்) of Chettinad is plaited from **kuruthu olai**, the young, unopened central leaf of the palmyra palm, *Borassus flabellifer* (பனை). Mature leaves are used for thatch, fans and manuscript folios; only the pale tender spear frond is soft and fine enough for the tight geometric checkwork of a kottan.\n\n### 1. Harvesting the Spear Frond\n- A palmyra carries a crown of fan-shaped leaves with a folded **spear leaf** at its centre. The climber cuts it while it is still closed, pale ivory or straw coloured, with a thin cuticle and fully flexible tissue.\n- One or two spear leaves are taken per tree per season, so the palm is not weakened. The leaves come from the dry *palai* and red-soil country around Karaikudi, Devakottai and Ramanathapuram.\n\n### 2. Opening and Stripping the Eerkku\n- The pleated leaf is fanned open and cut into segments along the folds.\n- The stiff central rib of each segment, the **eerkku** (ஈர்க்கு), is split out with a thumbnail and a small knife. The eerkku are saved and bundled for brooms (*vilakkumaaru*). What is left is two thin halves of lamina for plaiting.\n\n### 3. Sun-Drying then Shade-Curing\n- **Sun-drying** for one to two days drives off most free water and bleaches the leaf.\n- The leaf is then **shade-cured** indoors, stacked loosely and turned, for several days. Slow, even drying stops the brittle, cracked edges that come from drying too fast in the sun, and keeps the fibres able to bend round a fold without splitting.\n- Cured leaf is bundled and stored dry. It keeps for months.\n\n### 4. Re-wetting\n- Just before plaiting the bundle is sprinkled or dipped briefly in water, or in warm water for coloured strips, and wrapped in wet cloth. This brings the leaf back to a leathery, foldable state.\n\n### 5. Sizing with the Sinnu-Kathi\n- Each leaf half is drawn past a fixed **brass slicing blade**, the *sinnu-kathi* (சின்னுக் கத்தி), or through a gauge of blades set a fixed distance apart, giving ribbons of identical width, commonly **3 to 12 mm** depending on how fine the basket is.\n- Even width matters: in a diagonal plait every strip crosses every other one, so one wide strip opens gaps across the whole surface.\n- Ribbons are trimmed to the same thickness by scraping, and the ragged leaf edges are cut off.\n\n### 6. Output\n- The sized, cured ribbons go either straight to plaiting as natural strips or to the dye pot (see the botanical mordant dyeing concept) for the red, yellow, green and blue strips of the checkered pattern.\n"
  },
  {
    "slug": "technology-diagonal-double-walled-iru-madi-pinnal-plaiting-and-rim-binding-technology",
    "file": "technology-diagonal-double-walled-iru-madi-pinnal-plaiting-and-rim-binding-technology.md",
    "category": "technology",
    "name_en": "Diagonal Double-Walled Iru-Madi Pinnal Plaiting & Rim Binding Technology",
    "name_ta": "சாய்வுக் கோண இருமடி பின்னல் இரட்டைச் சுவர் முடைதல் மற்றும் வாய் கட்டுதல் தொழில்நுட்பம்",
    "era": "Medieval to Colonial Era",
    "year_start": 1500,
    "year_end": 1947,
    "thinai": "palai",
    "summary_en": "Iru-madi pinnal (இருமடி பின்னல்), the double-walled diagonal plaiting of the Chettinad kottan: sized palmyra ribbons are laid in two sets crossing at right angles but running at 45 degrees to the base edge, bias plaiting, and woven over-one-under-one for checkerboard or over-two-under-two for herringbone twill; the square base is plaited first, the strips are turned up at the corners to make the walls, and at the mouth each strip is folded back down on itself and tucked through the inner face, so the basket has two complete plaited skins, an outer coloured skin and an inner plain skin, locked together; because every strip is pinched by its neighbours along both diagonals, the plait is a self-locking geometric tessellation that spreads load over many crossings and gives a light box great stiffness against crushing; the rim is reinforced, vaai kattudhal (வாய் கட்டுதல்), by sandwiching a hoop of split bamboo or cane between the two walls and binding it with a spiral or cross-lacing of palm strip.",
    "summary_ta": "இருமடி பின்னல்: அளவாக்கிய பனையோலை நாடாக்களை அடிப்பக்கத்துக்கு 45 பாகை சாய்வாக இரு தொகுதிகளாக ஒன்றுக்கு ஒன்று குறுக்காக வைத்து, ஒன்று மேல் ஒன்று கீழ் என்ற சதுரக் கட்டமாகவோ இரண்டு மேல் இரண்டு கீழ் என்ற மீன்முள் பின்னலாகவோ முடைகிறார்கள்; சதுர அடியை முடைந்து, மூலைகளில் நாடாக்களை மேலே திருப்பிச் சுவர் எழுப்பி, வாயில் ஒவ்வொரு நாடாவையும் உள்பக்கமாக மடித்துச் செருகுவதால் வெளி வண்ணச் சுவரும் உள் வெற்றுச் சுவரும் கொண்ட இரட்டைச் சுவர் உருவாகிறது; வாயில் பிளந்த மூங்கில் அல்லது பிரம்பு வளையத்தை இரு சுவர்களுக்கிடையே வைத்து ஓலை நாடாவால் குறுக்குக் கட்டு கட்டுவதே வாய் கட்டுதல்.",
    "sources": [
      "S. Muthiah, Meenakshi Meyappan and Visalakshi Ramaswamy, The Chettiar Heritage (Chennai, 2000)",
      "M.Rm.Rm. Cultural Foundation, Karaikudi: kottan revival workshop documentation",
      "Paulus Gerdes, Women, Art and Geometry in Southern Africa (Trenton: Africa World Press, 1998), on diagonal plaiting geometry",
      "Jyotindra Jain and Aditi Ranjan (eds.), Handmade in India (2007), section on Tamil Nadu palm-leaf crafts"
    ],
    "content": "---\nslug: technology-diagonal-double-walled-iru-madi-pinnal-plaiting-and-rim-binding-technology\ncategory: technology\nname_en: Diagonal Double-Walled Iru-Madi Pinnal Plaiting & Rim Binding Technology\nname_ta: சாய்வுக் கோண இருமடி பின்னல் இரட்டைச் சுவர் முடைதல் மற்றும் வாய் கட்டுதல் தொழில்நுட்பம்\nera: Medieval to Colonial Era\nyear_start: 1500\nyear_end: 1947\nthinai: palai\nsummary_en: Iru-madi pinnal (இருமடி பின்னல்), the double-walled diagonal plaiting of the Chettinad kottan: sized palmyra ribbons are laid in two sets crossing at right angles but running at 45 degrees to the base edge, bias plaiting, and woven over-one-under-one for checkerboard or over-two-under-two for herringbone twill; the square base is plaited first, the strips are turned up at the corners to make the walls, and at the mouth each strip is folded back down on itself and tucked through the inner face, so the basket has two complete plaited skins, an outer coloured skin and an inner plain skin, locked together; because every strip is pinched by its neighbours along both diagonals, the plait is a self-locking geometric tessellation that spreads load over many crossings and gives a light box great stiffness against crushing; the rim is reinforced, vaai kattudhal (வாய் கட்டுதல்), by sandwiching a hoop of split bamboo or cane between the two walls and binding it with a spiral or cross-lacing of palm strip.\nsummary_ta: இருமடி பின்னல்: அளவாக்கிய பனையோலை நாடாக்களை அடிப்பக்கத்துக்கு 45 பாகை சாய்வாக இரு தொகுதிகளாக ஒன்றுக்கு ஒன்று குறுக்காக வைத்து, ஒன்று மேல் ஒன்று கீழ் என்ற சதுரக் கட்டமாகவோ இரண்டு மேல் இரண்டு கீழ் என்ற மீன்முள் பின்னலாகவோ முடைகிறார்கள்; சதுர அடியை முடைந்து, மூலைகளில் நாடாக்களை மேலே திருப்பிச் சுவர் எழுப்பி, வாயில் ஒவ்வொரு நாடாவையும் உள்பக்கமாக மடித்துச் செருகுவதால் வெளி வண்ணச் சுவரும் உள் வெற்றுச் சுவரும் கொண்ட இரட்டைச் சுவர் உருவாகிறது; வாயில் பிளந்த மூங்கில் அல்லது பிரம்பு வளையத்தை இரு சுவர்களுக்கிடையே வைத்து ஓலை நாடாவால் குறுக்குக் கட்டு கட்டுவதே வாய் கட்டுதல்.\nsources:\n  - S. Muthiah, Meenakshi Meyappan and Visalakshi Ramaswamy, The Chettiar Heritage (Chennai, 2000)\n  - M.Rm.Rm. Cultural Foundation, Karaikudi: kottan revival workshop documentation\n  - Paulus Gerdes, Women, Art and Geometry in Southern Africa (Trenton: Africa World Press, 1998), on diagonal plaiting geometry\n  - Jyotindra Jain and Aditi Ranjan (eds.), Handmade in India (2007), section on Tamil Nadu palm-leaf crafts\n---\n\n# Diagonal Double-Walled Iru-Madi Pinnal Plaiting & Rim Binding Technology\n\nThe kottan's strength and its look both come from one technique: **iru-madi pinnal** (இருமடி பின்னல், \"two-fold plait\"), a diagonal plait made in two complete layers.\n\n### 1. Bias Layout\n- Two sets of ribbons cross at right angles but are laid at **45 degrees to the base edge**. This is **diagonal or bias plaiting**, not the vertical warp and horizontal weft of a loom.\n- Over-one-under-one gives a **checkerboard**. Over-two-under-two, stepped by one each row, gives a **twill**, and reversing the step makes **herringbone** chevrons and diamonds.\n\n### 2. Building the Box\n- The **square base** is plaited first, from the centre out.\n- At the edge of the base the strips are **bent up at 90 degrees**. Because the strips run on the diagonal, each corner is formed by turning the plait, without cutting any strip.\n- The walls rise to the height wanted, usually square in plan, sometimes tapering slightly so that a lid will slide over.\n\n### 3. The Second Wall\n- At the mouth every strip is **folded back down** on itself, inward, and plaited down the inside of the wall, and in finer pieces right across the floor.\n- The result is a **double-walled** box: an outer skin in coloured strips with the geometric pattern, and an inner skin in plain strips, tied together at every fold. The cut ends are hidden between the layers.\n\n### 4. Why It Is Stiff\n- Each strip is pinched along both diagonals by the strips that cross it. Friction at hundreds of crossings holds the plait, so it does not unravel even if a strip breaks. This is a **self-locking geometric tessellation**.\n- A load on the lid or wall goes out along the two diagonal families of strips and is shared by many crossings instead of resting on a few.\n- Two skins with an air gap act like a light sandwich panel. A small kottan can carry the weight of a person standing on it.\n\n### 5. Rim Binding: Vaai Kattudhal\n- The mouth, where the strips turn, takes the most wear. In **vaai kattudhal** (வாய் கட்டுதல்) a hoop of **split bamboo or cane** is slid between the two walls at the rim.\n- The rim is then bound with a **spiral or cross-lacing** of palm strip passed through the plait, and in finer pieces with coloured strip. Some dowry pieces add brass edging over this.\n\n### 6. Lids\n- The lid (*moodi*) is plaited the same way, a little larger, so that it slides down over the walls and fits closely.\n"
  },
  {
    "slug": "artifact-geometric-checkered-seervarisai-kottan-nested-storage-baskets-and-lids",
    "file": "artifact-geometric-checkered-seervarisai-kottan-nested-storage-baskets-and-lids.md",
    "category": "artifact",
    "name_en": "Geometric Checkered Seervarisai Kottan Nested Storage Baskets & Lids",
    "name_ta": "வடிவியல் கட்டம் போட்ட சீர்வரிசைக் கொட்டான் அடுக்குச் சேமிப்புக் கூடைகளும் மூடிகளும்",
    "era": "Medieval to Modern Era",
    "year_start": 1600,
    "year_end": 2000,
    "thinai": "palai",
    "summary_en": "Seervarisai kottan sets, the graduated nests of square, lidded, double-walled palmyra baskets given in a Nagarathar Chettiar bride's dowry: a set may run from palm-sized boxes a few centimetres across to large chests, each one fitting inside the next like Russian dolls so that a dozen or more kottans travel as a single cube; every box has a close-fitting telescoping moodi lid that slides down over the walls; the outer skin carries bold geometric checks, diamonds, chevrons, zigzag borders and stepped crosses in sappan red, turmeric yellow, green and indigo blue against natural ivory strips, sometimes with the bride's name or initials plaited into the lid; they stored rice, dry legumes, tamarind, dried chillies, spices, betel nut, sweets and jewellery.",
    "summary_ta": "சீர்வரிசைக் கொட்டான் தொகுதிகள்: நகரத்தார் மணப்பெண்ணின் சீர்வரிசையில் கொடுக்கப்படும், உள்ளங்கை அளவு முதல் பெரிய பெட்டி வரை ஒன்றுக்குள் ஒன்று அடங்கும் சதுர மூடியுள்ள இரட்டைச் சுவர் பனையோலைக் கூடைகள்; ஒவ்வொன்றுக்கும் சுவர்மேல் இறங்கும் இறுக்கமான மூடி உண்டு; வெளிப்புறத்தில் சிவப்பு, மஞ்சள், பச்சை, நீல வண்ணக் கட்டங்கள், வைரம், கோணக்கோடு வடிவங்கள், சில நேரம் மணப்பெண்ணின் பெயரும் முடையப்பட்டிருக்கும்; அரிசி, பருப்பு, புளி, மிளகாய், மசாலா, பாக்கு, இனிப்பு, நகைகள் வைக்கப் பயன்பட்டன.",
    "sources": [
      "S. Muthiah, Meenakshi Meyappan and Visalakshi Ramaswamy, The Chettiar Heritage (Chennai, 2000)",
      "Visalakshi Ramaswamy, M.Rm.Rm. Cultural Foundation, Karaikudi: kottan collection and revival notes",
      "Jyotindra Jain and Aditi Ranjan (eds.), Handmade in India (2007)"
    ],
    "content": "---\nslug: artifact-geometric-checkered-seervarisai-kottan-nested-storage-baskets-and-lids\ncategory: artifact\nname_en: Geometric Checkered Seervarisai Kottan Nested Storage Baskets & Lids\nname_ta: வடிவியல் கட்டம் போட்ட சீர்வரிசைக் கொட்டான் அடுக்குச் சேமிப்புக் கூடைகளும் மூடிகளும்\nera: Medieval to Modern Era\nyear_start: 1600\nyear_end: 2000\nthinai: palai\nsummary_en: Seervarisai kottan sets, the graduated nests of square, lidded, double-walled palmyra baskets given in a Nagarathar Chettiar bride's dowry: a set may run from palm-sized boxes a few centimetres across to large chests, each one fitting inside the next like Russian dolls so that a dozen or more kottans travel as a single cube; every box has a close-fitting telescoping moodi lid that slides down over the walls; the outer skin carries bold geometric checks, diamonds, chevrons, zigzag borders and stepped crosses in sappan red, turmeric yellow, green and indigo blue against natural ivory strips, sometimes with the bride's name or initials plaited into the lid; they stored rice, dry legumes, tamarind, dried chillies, spices, betel nut, sweets and jewellery.\nsummary_ta: சீர்வரிசைக் கொட்டான் தொகுதிகள்: நகரத்தார் மணப்பெண்ணின் சீர்வரிசையில் கொடுக்கப்படும், உள்ளங்கை அளவு முதல் பெரிய பெட்டி வரை ஒன்றுக்குள் ஒன்று அடங்கும் சதுர மூடியுள்ள இரட்டைச் சுவர் பனையோலைக் கூடைகள்; ஒவ்வொன்றுக்கும் சுவர்மேல் இறங்கும் இறுக்கமான மூடி உண்டு; வெளிப்புறத்தில் சிவப்பு, மஞ்சள், பச்சை, நீல வண்ணக் கட்டங்கள், வைரம், கோணக்கோடு வடிவங்கள், சில நேரம் மணப்பெண்ணின் பெயரும் முடையப்பட்டிருக்கும்; அரிசி, பருப்பு, புளி, மிளகாய், மசாலா, பாக்கு, இனிப்பு, நகைகள் வைக்கப் பயன்பட்டன.\nsources:\n  - S. Muthiah, Meenakshi Meyappan and Visalakshi Ramaswamy, The Chettiar Heritage (Chennai, 2000)\n  - Visalakshi Ramaswamy, M.Rm.Rm. Cultural Foundation, Karaikudi: kottan collection and revival notes\n  - Jyotindra Jain and Aditi Ranjan (eds.), Handmade in India (2007)\n---\n\n# Geometric Checkered Seervarisai Kottan Nested Storage Baskets & Lids\n\nThe best known Chettinad kottans are the **nested sets** made for a bride's **seervarisai** (சீர்வரிசை), the array of household goods she takes to her new home.\n\n### 1. Form\n- **Square** in plan, straight-sided, with a flat base and a **lid** (*moodi*) that telescopes down over the walls.\n- Plaited in **iru-madi pinnal**, double-walled, with a bamboo or cane hoop bound into the rim.\n- Sizes are **graduated** so that each box sits inside the next, from a palm-sized box a few centimetres across to chests big enough for a sack of rice. A set of a dozen or more travels as **one cube**.\n\n### 2. Pattern\n- Natural ivory strips are plaited with dyed strips in **sappan or madder red, turmeric yellow, green and indigo blue**.\n- Motifs are geometric because the plait is: **checks, diamonds, chevrons, zigzag borders, stepped crosses** and concentric squares on the lid.\n- Some lids carry the **bride's name, initials or a date** worked in coloured strips.\n\n### 3. Uses\n- Large boxes held **rice, dry legumes (thuvaram paruppu, ulundhu), tamarind and dried chillies**.\n- Middle sizes held **spices, jaggery, murukku and sweets** sent with the bride.\n- Small ones held **betel nut, cardamom, cloves, coins and gold ornaments**.\n- The cured palm wall breathes, so dry foods kept without going mouldy in a humid house (see the Borassus foliar mechanics concept).\n\n### 4. Life of a Set\n- Sets were displayed at the wedding, then used in the household for decades. Old sets were reused for festival offerings and gifts, and are now collected as heritage pieces.\n"
  },
  {
    "slug": "artifact-brass-trimmed-vetrilai-kottan-dowry-caskets-and-bone-creasing-bodkins",
    "file": "artifact-brass-trimmed-vetrilai-kottan-dowry-caskets-and-bone-creasing-bodkins.md",
    "category": "artifact",
    "name_en": "Brass-Trimmed Vetrilai Kottan Dowry Caskets & Bone Creasing Bodkins",
    "name_ta": "பித்தளை விளிம்பிட்ட வெற்றிலைக் கொட்டான் சீதனப் பேழைகளும் எலும்பு மடிப்பூசிகளும்",
    "era": "Nayak Era to Modern Era",
    "year_start": 1650,
    "year_end": 2000,
    "thinai": "palai",
    "summary_en": "Vetrilai kottan (வெற்றிலைக் கொட்டான்), the small fine-plaited palmyra caskets for betel leaves, areca nut, slaked lime and spices that were part of a Nagarathar dowry: their corners, rims and lid edges were trimmed with thin hammered brass sheet folded over the bound rim and fixed with small brass pins or rivets, sometimes with brass corner caps, a hasp or a little bell, so that the palm box gained a metal-protected edge against daily opening; the plaiting tool kit that made them included smooth bone creasing bodkins, flat folders and pointed awls of polished cattle or buffalo bone, used to crease each strip at the fold, lift a crossing so a strip end can be tucked through the double wall, and burnish the plait flat, together with the brass sinnu-kathi slicing blade and a wooden square former.",
    "summary_ta": "வெற்றிலைக் கொட்டான்: வெற்றிலை, பாக்கு, சுண்ணாம்பு, மசாலா வைக்கும் நுண்ணிய பின்னலுடைய சிறிய பனையோலைப் பேழைகள்; அவற்றின் மூலைகள், வாய், மூடி விளிம்புகளில் மெல்லிய பித்தளைத் தகட்டை மடித்து சிறு பித்தளை ஆணிகளால் பொருத்தினர்; இவற்றை முடைய, மாடு அல்லது எருமை எலும்பால் செய்த வழுவழுப்பான மடிப்பூசிகளும் தட்டை மடிப்பான்களும் நாடாவை மடிக்கவும், குறுக்குப் பின்னலைத் தூக்கி முனையைச் செருகவும், பின்னலைத் தேய்த்துச் சமனாக்கவும் பயன்பட்டன.",
    "sources": [
      "S. Muthiah, Meenakshi Meyappan and Visalakshi Ramaswamy, The Chettiar Heritage (Chennai, 2000)",
      "M.Rm.Rm. Cultural Foundation, Karaikudi: kottan revival workshop documentation",
      "Jyotindra Jain and Aditi Ranjan (eds.), Handmade in India (2007)"
    ],
    "content": "---\nslug: artifact-brass-trimmed-vetrilai-kottan-dowry-caskets-and-bone-creasing-bodkins\ncategory: artifact\nname_en: Brass-Trimmed Vetrilai Kottan Dowry Caskets & Bone Creasing Bodkins\nname_ta: பித்தளை விளிம்பிட்ட வெற்றிலைக் கொட்டான் சீதனப் பேழைகளும் எலும்பு மடிப்பூசிகளும்\nera: Nayak Era to Modern Era\nyear_start: 1650\nyear_end: 2000\nthinai: palai\nsummary_en: Vetrilai kottan (வெற்றிலைக் கொட்டான்), the small fine-plaited palmyra caskets for betel leaves, areca nut, slaked lime and spices that were part of a Nagarathar dowry: their corners, rims and lid edges were trimmed with thin hammered brass sheet folded over the bound rim and fixed with small brass pins or rivets, sometimes with brass corner caps, a hasp or a little bell, so that the palm box gained a metal-protected edge against daily opening; the plaiting tool kit that made them included smooth bone creasing bodkins, flat folders and pointed awls of polished cattle or buffalo bone, used to crease each strip at the fold, lift a crossing so a strip end can be tucked through the double wall, and burnish the plait flat, together with the brass sinnu-kathi slicing blade and a wooden square former.\nsummary_ta: வெற்றிலைக் கொட்டான்: வெற்றிலை, பாக்கு, சுண்ணாம்பு, மசாலா வைக்கும் நுண்ணிய பின்னலுடைய சிறிய பனையோலைப் பேழைகள்; அவற்றின் மூலைகள், வாய், மூடி விளிம்புகளில் மெல்லிய பித்தளைத் தகட்டை மடித்து சிறு பித்தளை ஆணிகளால் பொருத்தினர்; இவற்றை முடைய, மாடு அல்லது எருமை எலும்பால் செய்த வழுவழுப்பான மடிப்பூசிகளும் தட்டை மடிப்பான்களும் நாடாவை மடிக்கவும், குறுக்குப் பின்னலைத் தூக்கி முனையைச் செருகவும், பின்னலைத் தேய்த்துச் சமனாக்கவும் பயன்பட்டன.\nsources:\n  - S. Muthiah, Meenakshi Meyappan and Visalakshi Ramaswamy, The Chettiar Heritage (Chennai, 2000)\n  - M.Rm.Rm. Cultural Foundation, Karaikudi: kottan revival workshop documentation\n  - Jyotindra Jain and Aditi Ranjan (eds.), Handmade in India (2007)\n---\n\n# Brass-Trimmed Vetrilai Kottan Dowry Caskets & Bone Creasing Bodkins\n\n### 1. The Vetrilai Kottan\n- A **small, fine kottan** for the betel set: **vetrilai** (betel leaf, *Piper betle*), **pakku** (areca nut), **chunnambu** (slaked lime) and cardamom or cloves.\n- Plaited from the narrowest ribbons, often **3 to 4 mm**, so the checks are tiny and the walls firm.\n- Some have **internal partitions** or a small inner box for the lime, so that the damp lime does not touch the leaves.\n\n### 2. Brass Trim\n- The corners, mouth and lid edge, which take the most wear, are **trimmed with thin hammered brass sheet** folded over the bound rim and fixed with **small brass pins or rivets** through the plait.\n- Better pieces add **brass corner caps**, a small **hasp and staple**, a ring handle or a tiny bell, and the brass may be punched with dots or a simple border.\n- The brass both protects the rim and marks the box as a gift piece. These were kept in the bride's set and brought out for guests.\n\n### 3. Bone Creasing Bodkins\nThe kottan maker's tools are few:\n- **Bone bodkins and folders**, cut from cattle or buffalo bone and polished smooth, a pointed one and a flat one. The point **lifts a crossing** so that a strip end can be **tucked back through the double wall**. The flat edge **creases each strip** sharply at the fold and **burnishes** the finished plait.\n- Bone is used because it is smooth, does not stain, and will not cut the leaf the way a metal point can.\n- The **sinnu-kathi**, a brass slicing blade or gauge for cutting ribbons to width.\n- A **wooden square former** or block of the right size for building the walls true.\n- A bowl of water and a damp cloth to keep the strips pliable.\n"
  },
  {
    "slug": "concept-borassus-flabellifer-foliar-tensile-mechanics-and-hygroscopic-breathability",
    "file": "concept-borassus-flabellifer-foliar-tensile-mechanics-and-hygroscopic-breathability.md",
    "category": "concept",
    "name_en": "Borassus Flabellifer Foliar Tensile Mechanics & Hygroscopic Breathability",
    "name_ta": "பனையோலையின் இழுவிசை இயக்கவியலும் ஈரம் உறிஞ்சி வெளியிடும் சுவாசத் தன்மையும்",
    "era": "Medieval to Modern Era",
    "year_start": 1500,
    "year_end": 2000,
    "thinai": "palai",
    "summary_en": "Why cured palmyra kuruthu olai makes a strong, breathing storage basket: the Borassus flabellifer lamina is a lignocellulosic composite in which parallel vascular bundles capped with thick-walled sclerenchyma fibre strands run the length of the leaf, so a strip is strong and stiff in tension along its grain but splits easily across it, which is why ribbons are sized along the venation and why diagonal plaiting, which puts every strip in tension, uses that strength best; slow shade-curing keeps the cellulose microfibrils and the lignin-hemicellulose matrix from cracking so the strip can fold 180 degrees; the cell walls are hygroscopic, taking up and releasing water vapour to stay near equilibrium moisture content with the room, and the many small gaps of the plait let air move, so a kottan buffers humidity, lets condensation escape and keeps grain, legumes, betel nut and spices dry enough that mould fungi such as Aspergillus cannot grow, unlike a sealed metal or glazed container that traps moisture.",
    "summary_ta": "பனையோலை ஒரு லிக்னோசெல்லுலோஸ் கூட்டுப்பொருள்; நீளவாக்கில் ஓடும் நாளக் கற்றைகளும் தடித்த சுவருடைய நார்க் கற்றைகளும் இருப்பதால் நீள்திசையில் இழுவிசை வலிமை அதிகம், குறுக்கே எளிதில் கிழியும்; நிழலில் மெதுவாகப் பதப்படுத்துவதால் நார்கள் உடையாமல் மடிக்க முடிகிறது; செல் சுவர்கள் ஈரத்தை உறிஞ்சியும் வெளியிட்டும் அறையின் ஈரப்பதத்துடன் சமநிலையில் இருக்கின்றன; பின்னலின் சிறு இடைவெளிகள் காற்றோட்டம் தருவதால் தானியம், பருப்பு, பாக்கு, மசாலா பூஞ்சை பிடிக்காமல் காக்கப்படுகின்றன.",
    "sources": [
      "K. T. Davis and D. V. Johnson, Palmyra palm (Borassus flabellifer) uses in South Asia, Economic Botany 41 (1987)",
      "P. B. Tomlinson, The Structural Biology of Palms (Oxford: Clarendon Press, 1990)",
      "C. A. S. Hill, Wood Modification and hygroscopicity of lignocellulosics (Wiley, 2006)",
      "J. I. Pitt and A. D. Hocking, Fungi and Food Spoilage (Springer, 3rd ed. 2009), on water activity limits for mould growth"
    ],
    "content": "---\nslug: concept-borassus-flabellifer-foliar-tensile-mechanics-and-hygroscopic-breathability\ncategory: concept\nname_en: Borassus Flabellifer Foliar Tensile Mechanics & Hygroscopic Breathability\nname_ta: பனையோலையின் இழுவிசை இயக்கவியலும் ஈரம் உறிஞ்சி வெளியிடும் சுவாசத் தன்மையும்\nera: Medieval to Modern Era\nyear_start: 1500\nyear_end: 2000\nthinai: palai\nsummary_en: Why cured palmyra kuruthu olai makes a strong, breathing storage basket: the Borassus flabellifer lamina is a lignocellulosic composite in which parallel vascular bundles capped with thick-walled sclerenchyma fibre strands run the length of the leaf, so a strip is strong and stiff in tension along its grain but splits easily across it, which is why ribbons are sized along the venation and why diagonal plaiting, which puts every strip in tension, uses that strength best; slow shade-curing keeps the cellulose microfibrils and the lignin-hemicellulose matrix from cracking so the strip can fold 180 degrees; the cell walls are hygroscopic, taking up and releasing water vapour to stay near equilibrium moisture content with the room, and the many small gaps of the plait let air move, so a kottan buffers humidity, lets condensation escape and keeps grain, legumes, betel nut and spices dry enough that mould fungi such as Aspergillus cannot grow, unlike a sealed metal or glazed container that traps moisture.\nsummary_ta: பனையோலை ஒரு லிக்னோசெல்லுலோஸ் கூட்டுப்பொருள்; நீளவாக்கில் ஓடும் நாளக் கற்றைகளும் தடித்த சுவருடைய நார்க் கற்றைகளும் இருப்பதால் நீள்திசையில் இழுவிசை வலிமை அதிகம், குறுக்கே எளிதில் கிழியும்; நிழலில் மெதுவாகப் பதப்படுத்துவதால் நார்கள் உடையாமல் மடிக்க முடிகிறது; செல் சுவர்கள் ஈரத்தை உறிஞ்சியும் வெளியிட்டும் அறையின் ஈரப்பதத்துடன் சமநிலையில் இருக்கின்றன; பின்னலின் சிறு இடைவெளிகள் காற்றோட்டம் தருவதால் தானியம், பருப்பு, பாக்கு, மசாலா பூஞ்சை பிடிக்காமல் காக்கப்படுகின்றன.\nsources:\n  - K. T. Davis and D. V. Johnson, Palmyra palm (Borassus flabellifer) uses in South Asia, Economic Botany 41 (1987)\n  - P. B. Tomlinson, The Structural Biology of Palms (Oxford: Clarendon Press, 1990)\n  - C. A. S. Hill, Wood Modification and hygroscopicity of lignocellulosics (Wiley, 2006)\n  - J. I. Pitt and A. D. Hocking, Fungi and Food Spoilage (Springer, 3rd ed. 2009), on water activity limits for mould growth\n---\n\n# Borassus Flabellifer Foliar Tensile Mechanics & Hygroscopic Breathability\n\n### 1. The Leaf as a Fibre Composite\n- A palmyra leaf segment is a **lignocellulosic composite**. **Vascular bundles**, each capped with strands of thick-walled **sclerenchyma fibres**, run in parallel along its length, set in softer parenchyma and covered by a waxy epidermis.\n- So the strip is **anisotropic**: strong and stiff in **tension along the grain**, weak **across** it, where it splits between bundles.\n- This is why ribbons are cut **along the venation** with the sinnu-kathi, and why a fold is made across the strip, not along it.\n\n### 2. Why Diagonal Plaiting Suits It\n- In a plait each strip is held at crossings and carries load mainly **in tension along its length**, the direction in which it is strongest.\n- Bias plaiting sends a load on the wall out along two diagonal families of strips, so many crossings share it.\n\n### 3. Curing and Foldability\n- Fast drying in hot sun makes the surface shrink before the inside and sets up cracks; **slow shade-curing** lets moisture leave evenly, so the cellulose microfibrils and the lignin and hemicellulose matrix stay unbroken.\n- Re-wetting before plaiting softens the hemicellulose, so the strip can be **creased through 180 degrees** at the rim without snapping.\n\n### 4. Hygroscopic Breathability\n- The cell walls are **hygroscopic**. Hydroxyl groups in cellulose and hemicellulose take up water vapour when the air is damp and give it back when it is dry, so the wall stays near **equilibrium moisture content** with the room.\n- The plait is not airtight. Small gaps between crossings let air **diffuse** through the walls.\n- Together these **buffer humidity** inside the box and let condensation escape. Grain, dry legumes, betel nut and spices stay at a low **water activity**, below the level (about 0.7) at which storage moulds such as *Aspergillus* and *Penicillium* grow.\n- A sealed metal or glazed jar, by contrast, traps any moisture in the food and can sweat when the temperature falls at night.\n\n### 5. Limits\n- Palm leaf does not stop insects, and it will rot if wetted for long. Households kept kottans off the floor, aired them in the sun and added neem leaves or dried chillies against weevils.\n"
  },
  {
    "slug": "concept-botanical-mordant-dyeing-of-palm-strips-and-chromatic-longevity-chemistry",
    "file": "concept-botanical-mordant-dyeing-of-palm-strips-and-chromatic-longevity-chemistry.md",
    "category": "concept",
    "name_en": "Botanical Mordant Dyeing of Palm Strips & Chromatic Longevity Chemistry",
    "name_ta": "பனையோலை நாடாக்களுக்கு இயற்கை நிறமூட்டியும் நிலைப்படுத்தியும் கொண்டு சாயமிடுதலும் நிற நீடிப்பு வேதியியலும்",
    "era": "Medieval to Colonial Era",
    "year_start": 1500,
    "year_end": 1947,
    "thinai": "palai",
    "summary_en": "How kottan makers coloured palmyra strips with plant dyes: sappanwood (Caesalpinia sappan, pathimugam) chips boiled to release brazilin, which oxidises to the red chromophore brazilein, and manjistha or Indian madder (Rubia cordifolia) root giving the anthraquinones alizarin and purpurin, both fixed with alum, potassium aluminium sulfate, whose Al3+ ions chelate the hydroxy-keto groups of the dye and bind to the cellulose to form an insoluble coloured lake; turmeric (Curcuma longa) curcumin for yellow, which is bright but light-fugitive and is steadied with alum; indigo blue from a fermented Indigofera vat in which reduced soluble leuco-indigo soaks into the strip and oxidises back to insoluble indigo in air; green from indigo over turmeric; strips were boiled in the dye bath because the waxy leaf cuticle resists cold dyeing; the old plant colours fade to soft tones in light, while synthetic aniline dyes, used from the late nineteenth century, are brighter but often bleed.",
    "summary_ta": "பனையோலை நாடாக்களுக்கு இயற்கைச் சாயம்: பதிமுகம் மரத்துண்டுகளைக் கொதிக்க வைத்தால் பிரசிலின் வெளிவந்து சிவப்பு பிரசிலினாக ஆக்சிஜனேறுகிறது; மஞ்சிட்டி வேரில் அலிசரின், பர்ப்பூரின் சிவப்பு; இரண்டும் படிகாரத்தின் அலுமினிய அயனிகளால் நிலைநிறுத்தப்படுகின்றன; மஞ்சளின் குர்குமின் மஞ்சள் நிறம், ஒளியில் மங்குவதால் படிகாரம் சேர்க்கப்படுகிறது; அவுரி நொதித்த தொட்டியில் கரையும் லியூகோ இண்டிகோ ஓலையில் ஊறி காற்றில் நீல இண்டிகோவாக மாறுகிறது; மஞ்சள் மேல் நீலம் பச்சை தருகிறது; மெழுகுப் படலம் இருப்பதால் நாடாக்கள் சாயத்தில் கொதிக்க வைக்கப்படுகின்றன.",
    "sources": [
      "Dominique Cardon, Natural Dyes: Sources, Tradition, Technology and Science (London: Archetype, 2007)",
      "Jenny Balfour-Paul, Indigo (London: British Museum Press, 1998)",
      "Visalakshi Ramaswamy, M.Rm.Rm. Cultural Foundation, Karaikudi: notes on natural dye revival for kottan strips",
      "K. Ramaswamy and K. Sivakumar, natural dyeing of plant fibres with alum mordant, Indian Journal of Traditional Knowledge"
    ],
    "content": "---\nslug: concept-botanical-mordant-dyeing-of-palm-strips-and-chromatic-longevity-chemistry\ncategory: concept\nname_en: Botanical Mordant Dyeing of Palm Strips & Chromatic Longevity Chemistry\nname_ta: பனையோலை நாடாக்களுக்கு இயற்கை நிறமூட்டியும் நிலைப்படுத்தியும் கொண்டு சாயமிடுதலும் நிற நீடிப்பு வேதியியலும்\nera: Medieval to Colonial Era\nyear_start: 1500\nyear_end: 1947\nthinai: palai\nsummary_en: How kottan makers coloured palmyra strips with plant dyes: sappanwood (Caesalpinia sappan, pathimugam) chips boiled to release brazilin, which oxidises to the red chromophore brazilein, and manjistha or Indian madder (Rubia cordifolia) root giving the anthraquinones alizarin and purpurin, both fixed with alum, potassium aluminium sulfate, whose Al3+ ions chelate the hydroxy-keto groups of the dye and bind to the cellulose to form an insoluble coloured lake; turmeric (Curcuma longa) curcumin for yellow, which is bright but light-fugitive and is steadied with alum; indigo blue from a fermented Indigofera vat in which reduced soluble leuco-indigo soaks into the strip and oxidises back to insoluble indigo in air; green from indigo over turmeric; strips were boiled in the dye bath because the waxy leaf cuticle resists cold dyeing; the old plant colours fade to soft tones in light, while synthetic aniline dyes, used from the late nineteenth century, are brighter but often bleed.\nsummary_ta: பனையோலை நாடாக்களுக்கு இயற்கைச் சாயம்: பதிமுகம் மரத்துண்டுகளைக் கொதிக்க வைத்தால் பிரசிலின் வெளிவந்து சிவப்பு பிரசிலினாக ஆக்சிஜனேறுகிறது; மஞ்சிட்டி வேரில் அலிசரின், பர்ப்பூரின் சிவப்பு; இரண்டும் படிகாரத்தின் அலுமினிய அயனிகளால் நிலைநிறுத்தப்படுகின்றன; மஞ்சளின் குர்குமின் மஞ்சள் நிறம், ஒளியில் மங்குவதால் படிகாரம் சேர்க்கப்படுகிறது; அவுரி நொதித்த தொட்டியில் கரையும் லியூகோ இண்டிகோ ஓலையில் ஊறி காற்றில் நீல இண்டிகோவாக மாறுகிறது; மஞ்சள் மேல் நீலம் பச்சை தருகிறது; மெழுகுப் படலம் இருப்பதால் நாடாக்கள் சாயத்தில் கொதிக்க வைக்கப்படுகின்றன.\nsources:\n  - Dominique Cardon, Natural Dyes: Sources, Tradition, Technology and Science (London: Archetype, 2007)\n  - Jenny Balfour-Paul, Indigo (London: British Museum Press, 1998)\n  - Visalakshi Ramaswamy, M.Rm.Rm. Cultural Foundation, Karaikudi: notes on natural dye revival for kottan strips\n  - K. Ramaswamy and K. Sivakumar, natural dyeing of plant fibres with alum mordant, Indian Journal of Traditional Knowledge\n---\n\n# Botanical Mordant Dyeing of Palm Strips & Chromatic Longevity Chemistry\n\n### 1. The Problem with Palm Leaf\n- Palm leaf is mostly cellulose, but its surface has a **waxy cuticle** that repels water. Cold dye baths barely stain it.\n- So strips are **boiled in the dye bath**, often with alum, for an hour or more. Heat softens the wax and opens the surface.\n\n### 2. Reds\n- **Sappanwood**, *Caesalpinia sappan* (பதிமுகம், pathimugam): heartwood chips are boiled to release **brazilin**, which oxidises in air to **brazilein**, the red colouring.\n- **Manjistha** or Indian madder, *Rubia cordifolia* (மஞ்சிட்டி): the root gives the anthraquinones **alizarin** and **purpurin**.\n- Both are **mordant dyes**. With **alum**, potassium aluminium sulfate KAl(SO4)2·12H2O (படிகாரம்), the **Al3+** ion chelates the neighbouring hydroxyl and keto groups of the dye and also binds to the fibre, forming an **insoluble coloured lake** that does not wash out.\n\n### 3. Yellow\n- **Turmeric**, *Curcuma longa* (மஞ்சள்): the yellow is **curcumin**. It stains readily but is **light-fugitive** and turns reddish with alkali. Alum steadies it somewhat. Most old kottan yellows have faded to straw.\n\n### 4. Blue and Green\n- **Indigo** from *Indigofera tinctoria* (அவுரி) is a **vat dye**. In a fermented alkaline vat it is reduced to soluble yellow-green **leuco-indigo**, which soaks into the strip. Lifted into the air it **oxidises back to insoluble blue indigo** inside the fibre. It needs no mordant and is very lightfast.\n- **Green** is made by dipping turmeric yellow strips in indigo.\n\n### 5. Longevity\n- Alum lakes of madder and indigo outlast turmeric by far. Old kottans show this as soft brick reds and greyed blues next to almost-gone yellows.\n- From the late nineteenth century **synthetic aniline dyes** in magenta, green and violet came in through the markets. They are brighter and quicker but often **bleed** and fade unevenly. The twentieth-century revival has gone back to plant dyes for some pieces.\n"
  },
  {
    "slug": "concept-nagarathar-dowry-culture-ritual-gifting-and-seervarisai-kottan-aesthetics",
    "file": "concept-nagarathar-dowry-culture-ritual-gifting-and-seervarisai-kottan-aesthetics.md",
    "category": "concept",
    "name_en": "Nagarathar Dowry Culture, Ritual Gifting & Seervarisai Kottan Aesthetics",
    "name_ta": "நகரத்தார் சீதனப் பண்பாடு, சடங்குக் கொடை மற்றும் சீர்வரிசைக் கொட்டான் அழகியல்",
    "era": "Medieval to Modern Era",
    "year_start": 1600,
    "year_end": 2000,
    "thinai": "palai",
    "summary_en": "The place of the kottan in the gifting culture of the Nagarathar or Nattukottai Chettiars, the banking and trading caste of the 75 or 96 villages of Chettinad: at marriage the bride's family gives a seervarisai, a great display of household goods meant to set up her new home for life, from brass and bronze vessels, wooden and Burma-teak furniture and silver to sacks of rice and dry provisions, laid out for relatives to see; tiers of bright nested kottans packed with spices, betel nut, cardamom, sweets, dry legumes and gold ornaments formed part of this array, and the number, fineness and colour of the kottans showed the family's standing and the skill of its women; kottans were also used for gifts at childbirth, festivals and temple offerings, and their bold checks, zigzags and diamonds in sappan red, turmeric and indigo belong to the same geometric, colour-blocked taste seen in Chettinad kandangi saris, Athangudi tiles and the painted mansions of the region.",
    "summary_ta": "நகரத்தார் (நாட்டுக்கோட்டைச் செட்டியார்) சமூகத்தின் திருமணத்தில் மணப்பெண் வீட்டார் கொடுக்கும் சீர்வரிசை, வாழ்நாள் முழுவதற்குமான வீட்டுப் பொருட்களின் பெரும் காட்சி: பித்தளை, வெண்கலப் பாத்திரங்கள், தேக்கு மரச் சாமான்கள், வெள்ளி, அரிசி, மளிகை; மசாலா, பாக்கு, ஏலக்காய், இனிப்பு, பருப்பு, தங்க நகைகள் நிரப்பிய வண்ணக் கொட்டான் அடுக்குகள் இதன் பகுதி; அவற்றின் எண்ணிக்கையும் நுணுக்கமும் குடும்பத்தின் பெருமையையும் பெண்களின் திறமையையும் காட்டின; கண்டாங்கிச் சேலை, ஆத்தங்குடி ஓடு போன்ற செட்டிநாட்டு வடிவியல் அழகியலின் ஒரு பகுதி.",
    "sources": [
      "David West Rudner, Caste and Capitalism in Colonial India: The Nattukottai Chettiars (Berkeley: University of California Press, 1994)",
      "S. Muthiah, Meenakshi Meyappan and Visalakshi Ramaswamy, The Chettiar Heritage (Chennai, 2000)",
      "Somasundaram Chettiar, Nagarathar traditions and the isaikudimanam marriage agreement (Tamil vernacular accounts)"
    ],
    "content": "---\nslug: concept-nagarathar-dowry-culture-ritual-gifting-and-seervarisai-kottan-aesthetics\ncategory: concept\nname_en: Nagarathar Dowry Culture, Ritual Gifting & Seervarisai Kottan Aesthetics\nname_ta: நகரத்தார் சீதனப் பண்பாடு, சடங்குக் கொடை மற்றும் சீர்வரிசைக் கொட்டான் அழகியல்\nera: Medieval to Modern Era\nyear_start: 1600\nyear_end: 2000\nthinai: palai\nsummary_en: The place of the kottan in the gifting culture of the Nagarathar or Nattukottai Chettiars, the banking and trading caste of the 75 or 96 villages of Chettinad: at marriage the bride's family gives a seervarisai, a great display of household goods meant to set up her new home for life, from brass and bronze vessels, wooden and Burma-teak furniture and silver to sacks of rice and dry provisions, laid out for relatives to see; tiers of bright nested kottans packed with spices, betel nut, cardamom, sweets, dry legumes and gold ornaments formed part of this array, and the number, fineness and colour of the kottans showed the family's standing and the skill of its women; kottans were also used for gifts at childbirth, festivals and temple offerings, and their bold checks, zigzags and diamonds in sappan red, turmeric and indigo belong to the same geometric, colour-blocked taste seen in Chettinad kandangi saris, Athangudi tiles and the painted mansions of the region.\nsummary_ta: நகரத்தார் (நாட்டுக்கோட்டைச் செட்டியார்) சமூகத்தின் திருமணத்தில் மணப்பெண் வீட்டார் கொடுக்கும் சீர்வரிசை, வாழ்நாள் முழுவதற்குமான வீட்டுப் பொருட்களின் பெரும் காட்சி: பித்தளை, வெண்கலப் பாத்திரங்கள், தேக்கு மரச் சாமான்கள், வெள்ளி, அரிசி, மளிகை; மசாலா, பாக்கு, ஏலக்காய், இனிப்பு, பருப்பு, தங்க நகைகள் நிரப்பிய வண்ணக் கொட்டான் அடுக்குகள் இதன் பகுதி; அவற்றின் எண்ணிக்கையும் நுணுக்கமும் குடும்பத்தின் பெருமையையும் பெண்களின் திறமையையும் காட்டின; கண்டாங்கிச் சேலை, ஆத்தங்குடி ஓடு போன்ற செட்டிநாட்டு வடிவியல் அழகியலின் ஒரு பகுதி.\nsources:\n  - David West Rudner, Caste and Capitalism in Colonial India: The Nattukottai Chettiars (Berkeley: University of California Press, 1994)\n  - S. Muthiah, Meenakshi Meyappan and Visalakshi Ramaswamy, The Chettiar Heritage (Chennai, 2000)\n  - Somasundaram Chettiar, Nagarathar traditions and the isaikudimanam marriage agreement (Tamil vernacular accounts)\n---\n\n# Nagarathar Dowry Culture, Ritual Gifting & Seervarisai Kottan Aesthetics\n\n### 1. The Community\n- The **Nagarathar** or **Nattukottai Chettiars** are a Tamil banking and trading caste of **Chettinad**, a cluster of villages traditionally counted as 75 or 96, in present Sivaganga and Pudukkottai districts. From the nineteenth century they lent money and traded across Burma, Ceylon, Malaya and Indochina.\n- Their wealth went into great mansions at home and into marriages.\n\n### 2. Seervarisai\n- At a wedding the bride's family gives **seervarisai** (சீர்வரிசை), literally \"an array of gifts\", meant to equip her household **for life**.\n- It is laid out for relatives to inspect: **brass and bronze vessels** in sets, **wooden and Burma-teak furniture**, silver, cloth, **sacks of rice and provisions**, and baskets.\n- The agreement between the families is written as the **isaikudimanam** (இசைகுடிமானம்) at the marriage.\n\n### 3. The Kottan in the Array\n- **Tiers of bright nested kottans**, stacked by size, were packed with **spices, betel nut, cardamom, sweets, dry legumes and gold ornaments**.\n- Their number, fineness and colour showed the family's standing, and since women of the household plaited or commissioned them, they also showed the **skill of its women**.\n- Kottans also carried gifts at **childbirth** (*valaikappu* and naming), at **Pongal and Deepavali**, and offerings to temples.\n\n### 4. Aesthetics\n- The kottan's pattern is geometric because the plait is: **checks, zigzags, diamonds, stepped crosses** in blocks of **red, yellow, green and blue**.\n- The same taste for bold, colour-blocked geometry runs through Chettinad **kandangi** checked cotton saris, **Athangudi** cement tiles and the painted ceilings and floors of the mansions.\n"
  },
  {
    "slug": "institution-chettinad-aachi-plaiting-guilds-and-rural-artisan-weaver-sisterhoods",
    "file": "institution-chettinad-aachi-plaiting-guilds-and-rural-artisan-weaver-sisterhoods.md",
    "category": "institution",
    "name_en": "Chettinad Aachi Plaiting Guilds & Rural Artisan Weaver Sisterhoods",
    "name_ta": "செட்டிநாட்டு ஆச்சிகளின் முடைதல் குழுக்களும் கிராமக் கைவினைப் பெண் பின்னுநர் சகோதரத்துவமும்",
    "era": "Colonial Era to Modern Era",
    "year_start": 1850,
    "year_end": 2020,
    "thinai": "palai",
    "summary_en": "The women's networks that kept kottan plaiting alive in Chettinad: aachi (ஆச்சி), the respectful name for a Nagarathar Chettiar married woman, ran great joint households while the men were away for years at their banking firms in Burma, Ceylon and Malaya, and in the courtyards and thinnai verandas of the mansions aachis and their daughters plaited kottans, taught the patterns from mother to daughter, and also bought from and commissioned village women of other communities, palmyra-working families and rural artisan weavers, who did much of the plaiting for a fee in leaf or cash; there were no written guild charters, but these sisterhoods shared patterns, sized strip, dye recipes and orders; when the craft declined after the 1930s depression and the end of the Burma trade, it was revived from the 1990s by the M.Rm.Rm. Cultural Foundation of Karaikudi under Visalakshi Ramaswamy, which trained rural women in kottan making, brought back natural dyes and new forms, and sold their work.",
    "summary_ta": "ஆச்சி என்பது நகரத்தார் திருமணமான பெண்ணின் மரியாதைச் சொல்; ஆண்கள் பர்மா, இலங்கை, மலாயாவில் வட்டிக்கடை நடத்த ஆண்டுக்கணக்கில் வெளியே இருந்தபோது ஆச்சிகள் பெரிய கூட்டுக் குடும்பங்களை நடத்தினர்; வீட்டு முற்றங்களிலும் திண்ணைகளிலும் கொட்டான் முடைந்து, வடிவங்களைத் தாயிடமிருந்து மகளுக்குக் கற்றுக்கொடுத்தனர்; கிராமப் பெண் கைவினைஞர்களிடம் கூலிக்கு முடையச் சொல்லினர்; 1990களிலிருந்து காரைக்குடி எம்.ஆர்.எம்.ஆர்.எம். பண்பாட்டு அறக்கட்டளை விசாலாட்சி ராமசாமி தலைமையில் கிராமப் பெண்களுக்குப் பயிற்சி அளித்து இக்கலையை மீட்டெடுத்தது.",
    "sources": [
      "S. Muthiah, Meenakshi Meyappan and Visalakshi Ramaswamy, The Chettiar Heritage (Chennai, 2000)",
      "M.Rm.Rm. Cultural Foundation, Karaikudi: kottan revival and women artisan training records",
      "David West Rudner, Caste and Capitalism in Colonial India: The Nattukottai Chettiars (1994)"
    ],
    "content": "---\nslug: institution-chettinad-aachi-plaiting-guilds-and-rural-artisan-weaver-sisterhoods\ncategory: institution\nname_en: Chettinad Aachi Plaiting Guilds & Rural Artisan Weaver Sisterhoods\nname_ta: செட்டிநாட்டு ஆச்சிகளின் முடைதல் குழுக்களும் கிராமக் கைவினைப் பெண் பின்னுநர் சகோதரத்துவமும்\nera: Colonial Era to Modern Era\nyear_start: 1850\nyear_end: 2020\nthinai: palai\nsummary_en: The women's networks that kept kottan plaiting alive in Chettinad: aachi (ஆச்சி), the respectful name for a Nagarathar Chettiar married woman, ran great joint households while the men were away for years at their banking firms in Burma, Ceylon and Malaya, and in the courtyards and thinnai verandas of the mansions aachis and their daughters plaited kottans, taught the patterns from mother to daughter, and also bought from and commissioned village women of other communities, palmyra-working families and rural artisan weavers, who did much of the plaiting for a fee in leaf or cash; there were no written guild charters, but these sisterhoods shared patterns, sized strip, dye recipes and orders; when the craft declined after the 1930s depression and the end of the Burma trade, it was revived from the 1990s by the M.Rm.Rm. Cultural Foundation of Karaikudi under Visalakshi Ramaswamy, which trained rural women in kottan making, brought back natural dyes and new forms, and sold their work.\nsummary_ta: ஆச்சி என்பது நகரத்தார் திருமணமான பெண்ணின் மரியாதைச் சொல்; ஆண்கள் பர்மா, இலங்கை, மலாயாவில் வட்டிக்கடை நடத்த ஆண்டுக்கணக்கில் வெளியே இருந்தபோது ஆச்சிகள் பெரிய கூட்டுக் குடும்பங்களை நடத்தினர்; வீட்டு முற்றங்களிலும் திண்ணைகளிலும் கொட்டான் முடைந்து, வடிவங்களைத் தாயிடமிருந்து மகளுக்குக் கற்றுக்கொடுத்தனர்; கிராமப் பெண் கைவினைஞர்களிடம் கூலிக்கு முடையச் சொல்லினர்; 1990களிலிருந்து காரைக்குடி எம்.ஆர்.எம்.ஆர்.எம். பண்பாட்டு அறக்கட்டளை விசாலாட்சி ராமசாமி தலைமையில் கிராமப் பெண்களுக்குப் பயிற்சி அளித்து இக்கலையை மீட்டெடுத்தது.\nsources:\n  - S. Muthiah, Meenakshi Meyappan and Visalakshi Ramaswamy, The Chettiar Heritage (Chennai, 2000)\n  - M.Rm.Rm. Cultural Foundation, Karaikudi: kottan revival and women artisan training records\n  - David West Rudner, Caste and Capitalism in Colonial India: The Nattukottai Chettiars (1994)\n---\n\n# Chettinad Aachi Plaiting Guilds & Rural Artisan Weaver Sisterhoods\n\n### 1. The Aachi Household\n- **Aachi** (ஆச்சி) is the respectful title of a married Nagarathar woman. From the mid-nineteenth century the men of Chettinad spent years at a time running **money-lending firms (kadai) in Burma, Ceylon, Malaya and Indochina**.\n- At home the aachis ran large **joint households**, managed stores and arranged marriages, including the making of seervarisai.\n\n### 2. Plaiting at Home\n- In the **courtyards and thinnai verandas** of the mansions, aachis and daughters plaited kottans in the afternoons.\n- Patterns, counts and colour schemes were passed **mother to daughter** by example, not written.\n\n### 3. Rural Artisan Sisterhoods\n- Much of the work was done by **village women of other communities**, palmyra-working families and rural weavers, who plaited for a fee in cash, rice or leaf.\n- There were **no written guild charters**. These were informal sisterhoods that shared sized strip, dye pots, patterns and big wedding orders.\n\n### 4. Decline\n- The **1930s depression**, the loss of the Burma business after 1942, and cheap metal and plastic containers pushed the kottan out of use by the mid-twentieth century.\n\n### 5. Revival\n- From the **1990s** the **M.Rm.Rm. Cultural Foundation** of Karaikudi, led by **Visalakshi Ramaswamy**, trained rural women in kottan making, brought back **natural dyes**, introduced new forms such as bags, boxes and gift packs, and found markets for them. The same foundation also revived the **kandangi** sari.\n"
  },
  {
    "slug": "text-sangam-and-chettinad-vernacular-epigraphs-on-olai-petti-and-ritual-baskets",
    "file": "text-sangam-and-chettinad-vernacular-epigraphs-on-olai-petti-and-ritual-baskets.md",
    "category": "text",
    "name_en": "Sangam & Chettinad Vernacular Epigraphs on Olai Petti & Ritual Baskets",
    "name_ta": "ஓலைப்பெட்டியும் சடங்குக் கூடைகளும் பற்றிய சங்க இலக்கியமும் செட்டிநாட்டு வட்டார எழுத்துப் பதிவுகளும்",
    "era": "Sangam Era to Colonial Era",
    "year_start": -300,
    "year_end": 1947,
    "thinai": "palai",
    "summary_en": "The written trail of the palm-leaf box in Tamil: Sangam poems know the palmyra (panai) as a tree of the dry country and mention palm-leaf vessels, the kudai or folded leaf cup for drinking toddy and the leaf basket in which food and offerings are carried, and the later bhakti and medieval texts name the olai petti (ஓலைப்பெட்டி), the palm-leaf box, and the koodai and kottan of household and temple use; in Chettinad the record is vernacular rather than royal: names, initials and dates of brides plaited into kottan lids, seervarisai lists of gifts written in Tamil in account books and on paper beside the isaikudimanam marriage agreement, and temple donation registers listing baskets of rice, fruit and betel offered at festivals; together these show the leaf box moving from a humble village vessel to a named, recorded dowry object.",
    "summary_ta": "சங்கப் பாடல்கள் பனையை வறண்ட நிலத்தின் மரமாகவும், கள் குடிக்கும் ஓலைக் குடையையும், உணவும் படையலும் சுமக்கும் ஓலைக் கூடையையும் குறிப்பிடுகின்றன; பிற்கால இலக்கியங்களில் ஓலைப்பெட்டி, கூடை, கொட்டான் வீட்டு, கோயில் பயன்பாட்டில் வருகின்றன; செட்டிநாட்டில் இப்பதிவுகள் வட்டார நிலையிலானவை: கொட்டான் மூடிகளில் முடையப்பட்ட மணப்பெண்ணின் பெயரும் தேதியும், இசைகுடிமானத்துடன் கணக்குப் புத்தகங்களில் எழுதப்பட்ட சீர்வரிசைப் பட்டியல்கள், கோயில் திருவிழாக் காணிக்கைக் கூடைகளின் பதிவேடுகள்.",
    "sources": [
      "Purananuru and Kuruntokai, ed. U. V. Swaminatha Iyer (Chennai, repr.), verses on panai and leaf vessels",
      "George L. Hart and Hank Heifetz, The Four Hundred Songs of War and Wisdom: Purananuru (Columbia University Press, 1999)",
      "S. Muthiah, Meenakshi Meyappan and Visalakshi Ramaswamy, The Chettiar Heritage (Chennai, 2000)",
      "Roja Muthiah Research Library, Chennai: Chettinad account books and household papers collection"
    ],
    "content": "---\nslug: text-sangam-and-chettinad-vernacular-epigraphs-on-olai-petti-and-ritual-baskets\ncategory: text\nname_en: Sangam & Chettinad Vernacular Epigraphs on Olai Petti & Ritual Baskets\nname_ta: ஓலைப்பெட்டியும் சடங்குக் கூடைகளும் பற்றிய சங்க இலக்கியமும் செட்டிநாட்டு வட்டார எழுத்துப் பதிவுகளும்\nera: Sangam Era to Colonial Era\nyear_start: -300\nyear_end: 1947\nthinai: palai\nsummary_en: The written trail of the palm-leaf box in Tamil: Sangam poems know the palmyra (panai) as a tree of the dry country and mention palm-leaf vessels, the kudai or folded leaf cup for drinking toddy and the leaf basket in which food and offerings are carried, and the later bhakti and medieval texts name the olai petti (ஓலைப்பெட்டி), the palm-leaf box, and the koodai and kottan of household and temple use; in Chettinad the record is vernacular rather than royal: names, initials and dates of brides plaited into kottan lids, seervarisai lists of gifts written in Tamil in account books and on paper beside the isaikudimanam marriage agreement, and temple donation registers listing baskets of rice, fruit and betel offered at festivals; together these show the leaf box moving from a humble village vessel to a named, recorded dowry object.\nsummary_ta: சங்கப் பாடல்கள் பனையை வறண்ட நிலத்தின் மரமாகவும், கள் குடிக்கும் ஓலைக் குடையையும், உணவும் படையலும் சுமக்கும் ஓலைக் கூடையையும் குறிப்பிடுகின்றன; பிற்கால இலக்கியங்களில் ஓலைப்பெட்டி, கூடை, கொட்டான் வீட்டு, கோயில் பயன்பாட்டில் வருகின்றன; செட்டிநாட்டில் இப்பதிவுகள் வட்டார நிலையிலானவை: கொட்டான் மூடிகளில் முடையப்பட்ட மணப்பெண்ணின் பெயரும் தேதியும், இசைகுடிமானத்துடன் கணக்குப் புத்தகங்களில் எழுதப்பட்ட சீர்வரிசைப் பட்டியல்கள், கோயில் திருவிழாக் காணிக்கைக் கூடைகளின் பதிவேடுகள்.\nsources:\n  - Purananuru and Kuruntokai, ed. U. V. Swaminatha Iyer (Chennai, repr.), verses on panai and leaf vessels\n  - George L. Hart and Hank Heifetz, The Four Hundred Songs of War and Wisdom: Purananuru (Columbia University Press, 1999)\n  - S. Muthiah, Meenakshi Meyappan and Visalakshi Ramaswamy, The Chettiar Heritage (Chennai, 2000)\n  - Roja Muthiah Research Library, Chennai: Chettinad account books and household papers collection\n---\n\n# Sangam & Chettinad Vernacular Epigraphs on Olai Petti & Ritual Baskets\n\n### 1. Sangam Poetry\n- The **panai** (palmyra) appears in Sangam poems as a tree of the dry and coastal country, its tall black trunk and rustling fronds used as images.\n- Poems mention **leaf vessels**: the **kudai** (குடை), a palm leaf folded into a cup for drinking toddy, and leaf baskets in which food, flowers and offerings were carried.\n\n### 2. Medieval and Later Texts\n- Later literature and temple usage name the **olai petti** (ஓலைப்பெட்டி, palm-leaf box), the **koodai** (basket) and the **kottan** as household and temple containers for grain, flowers and offerings.\n\n### 3. Chettinad Vernacular Records\nThe Chettinad record is not in stone charters but in household and community writing:\n- **Plaited inscriptions**: names, initials, sometimes dates, of the bride worked in coloured strip into kottan lids.\n- **Seervarisai lists**: Tamil lists of every gift, kottans included, written in **account books** and on paper alongside the **isaikudimanam** marriage agreement. The Roja Muthiah Research Library in Chennai holds many Chettinad household papers.\n- **Temple registers**: lists of baskets of rice, fruit and betel offered at festivals.\n\n### 4. What the Record Shows\n- The palm-leaf box moves from a **plain village vessel** in early poetry to a **named and listed dowry object** in Chettinad, counted with brass and silver in the seervarisai.\n"
  },
  {
    "slug": "place-kanadukathan-ancient-chettinad-palmyra-kottan-basketry-haven",
    "file": "place-kanadukathan-ancient-chettinad-palmyra-kottan-basketry-haven.md",
    "category": "place",
    "name_en": "Kanadukathan: Ancient Chettinad Palmyra Kottan Basketry Haven",
    "name_ta": "கானாடுகாத்தான்: பண்டைய செட்டிநாட்டுப் பனையோலைக் கொட்டான் கைவினை உறைவிடம்",
    "era": "Medieval to Colonial Era",
    "year_start": 1600,
    "year_end": 1947,
    "thinai": "palai",
    "geo": {
      "lat": 10.1583,
      "lng": 78.7833
    },
    "summary_en": "Kanadukathan (lat 10.1583, lng 78.7833, thinai palai), a Nagarathar village of Chettinad in present Sivaganga district, about 10 km north of Karaikudi on the road to Pudukkottai and Tiruchirappalli, in hot, dry red-laterite country of rain-fed tanks (oorani) and palmyra groves; it is the seat of the Chettinad Palace built in 1912 by Raja Sir Annamalai Chettiar, and its streets are lined with great Nagarathar mansions with Burma-teak pillars, Athangudi-tiled floors and long courtyards in which aachis plaited and stored kottans for seervarisai; the palmyra of the surrounding plain supplied kuruthu olai, and with Karaikudi, Kothamangalam and Devakottai it was a centre of the kottan craft, revived in the late twentieth century as heritage tourism grew in Chettinad.",
    "summary_ta": "கானாடுகாத்தான்: இன்றைய சிவகங்கை மாவட்டத்தில், காரைக்குடிக்கு வடக்கே சுமார் 10 கி.மீ. தொலைவில் புதுக்கோட்டை சாலையில் உள்ள நகரத்தார் ஊர்; ஊருணிகளும் பனந்தோப்புகளும் உள்ள வெப்பமான வறண்ட செம்மண் நிலம்; 1912இல் ராஜா சர் அண்ணாமலை செட்டியார் கட்டிய செட்டிநாட்டு அரண்மனை இங்கு உள்ளது; பர்மா தேக்குத் தூண்கள், ஆத்தங்குடி ஓடுகள் கொண்ட பெரிய வீடுகளின் முற்றங்களில் ஆச்சிகள் சீர்வரிசைக் கொட்டான்களை முடைந்தனர்; சுற்றியுள்ள பனைகள் குருத்தோலை தந்தன.",
    "sources": [
      "S. Muthiah, Meenakshi Meyappan and Visalakshi Ramaswamy, The Chettiar Heritage (Chennai, 2000)",
      "Census of India 2011, District Census Handbook: Sivaganga",
      "Tamil Nadu Tourism Development Corporation, Chettinad heritage circuit notes"
    ],
    "content": "---\nslug: place-kanadukathan-ancient-chettinad-palmyra-kottan-basketry-haven\ncategory: place\nname_en: Kanadukathan: Ancient Chettinad Palmyra Kottan Basketry Haven\nname_ta: கானாடுகாத்தான்: பண்டைய செட்டிநாட்டுப் பனையோலைக் கொட்டான் கைவினை உறைவிடம்\nera: Medieval to Colonial Era\nyear_start: 1600\nyear_end: 1947\nthinai: palai\nlat: 10.1583\nlng: 78.7833\nsummary_en: Kanadukathan (lat 10.1583, lng 78.7833, thinai palai), a Nagarathar village of Chettinad in present Sivaganga district, about 10 km north of Karaikudi on the road to Pudukkottai and Tiruchirappalli, in hot, dry red-laterite country of rain-fed tanks (oorani) and palmyra groves; it is the seat of the Chettinad Palace built in 1912 by Raja Sir Annamalai Chettiar, and its streets are lined with great Nagarathar mansions with Burma-teak pillars, Athangudi-tiled floors and long courtyards in which aachis plaited and stored kottans for seervarisai; the palmyra of the surrounding plain supplied kuruthu olai, and with Karaikudi, Kothamangalam and Devakottai it was a centre of the kottan craft, revived in the late twentieth century as heritage tourism grew in Chettinad.\nsummary_ta: கானாடுகாத்தான்: இன்றைய சிவகங்கை மாவட்டத்தில், காரைக்குடிக்கு வடக்கே சுமார் 10 கி.மீ. தொலைவில் புதுக்கோட்டை சாலையில் உள்ள நகரத்தார் ஊர்; ஊருணிகளும் பனந்தோப்புகளும் உள்ள வெப்பமான வறண்ட செம்மண் நிலம்; 1912இல் ராஜா சர் அண்ணாமலை செட்டியார் கட்டிய செட்டிநாட்டு அரண்மனை இங்கு உள்ளது; பர்மா தேக்குத் தூண்கள், ஆத்தங்குடி ஓடுகள் கொண்ட பெரிய வீடுகளின் முற்றங்களில் ஆச்சிகள் சீர்வரிசைக் கொட்டான்களை முடைந்தனர்; சுற்றியுள்ள பனைகள் குருத்தோலை தந்தன.\nsources:\n  - S. Muthiah, Meenakshi Meyappan and Visalakshi Ramaswamy, The Chettiar Heritage (Chennai, 2000)\n  - Census of India 2011, District Census Handbook: Sivaganga\n  - Tamil Nadu Tourism Development Corporation, Chettinad heritage circuit notes\n---\n\n# Kanadukathan: Ancient Chettinad Palmyra Kottan Basketry Haven\n\n**Kanadukathan** (கானாடுகாத்தான்) lies at **latitude 10.1583° N, longitude 78.7833° E**, in present **Sivaganga district**, about **10 km north of Karaikudi** on the road to Pudukkottai and Tiruchirappalli.\n\n### 1. Setting\n- Hot, dry **red laterite** country of the *palai* type, with low rainfall, rain-fed **tanks (oorani)** and groves of **palmyra**.\n- One of the Nagarathar villages of **Chettinad**, laid out in a grid of wide streets.\n\n### 2. Palace and Mansions\n- The **Chettinad Palace**, built in **1912** by **Raja Sir Annamalai Chettiar**, founder of Annamalai University, stands here.\n- The streets are lined with **Nagarathar mansions** with **Burma-teak pillars**, **Athangudi tile** floors, Italian marble and long open courtyards.\n\n### 3. Kottan Country\n- In those courtyards aachis plaited, stored and displayed **seervarisai kottans**. The palmyra of the plain supplied **kuruthu olai**.\n- With **Karaikudi, Kothamangalam and Devakottai**, Kanadukathan was a centre of the craft.\n\n### 4. Today\n- Since the late twentieth century Chettinad has become a **heritage tourism** circuit. Kottans are made again for visitors and for weddings, alongside kandangi saris and Athangudi tiles.\n"
  }
]

EDGES = [
  [
    "technology-kuruthu-olai-tender-palm-leaf-curing-splitting-and-sizing-technology",
    "supplies_material",
    "technology-diagonal-double-walled-iru-madi-pinnal-plaiting-and-rim-binding-technology",
    "material_culture",
    "Medieval to Colonial Era",
    "Shade-cured kuruthu olai ribbons sized on the sinnu-kathi are the strips of the iru-madi pinnal plait",
    "Muthiah et al. 2000"
  ],
  [
    "concept-borassus-flabellifer-foliar-tensile-mechanics-and-hygroscopic-breathability",
    "explains_phenomenon",
    "technology-kuruthu-olai-tender-palm-leaf-curing-splitting-and-sizing-technology",
    "material_culture",
    "Medieval to Modern Era",
    "Sclerenchyma fibre anisotropy and slow moisture loss explain why the spear frond is shade-cured and cut along its venation",
    "Tomlinson 1990"
  ],
  [
    "concept-botanical-mordant-dyeing-of-palm-strips-and-chromatic-longevity-chemistry",
    "enables_process",
    "technology-diagonal-double-walled-iru-madi-pinnal-plaiting-and-rim-binding-technology",
    "material_culture",
    "Medieval to Colonial Era",
    "Alum-mordanted sappan, madder, turmeric and indigo strips give the coloured outer skin of the double-walled plait",
    "Cardon 2007"
  ],
  [
    "technology-diagonal-double-walled-iru-madi-pinnal-plaiting-and-rim-binding-technology",
    "produces_artifact",
    "artifact-geometric-checkered-seervarisai-kottan-nested-storage-baskets-and-lids",
    "material_culture",
    "Medieval to Modern Era",
    "Bias plaiting with turned corners and a bound bamboo rim builds the graduated nested kottans and telescoping lids",
    "Muthiah et al. 2000"
  ],
  [
    "technology-diagonal-double-walled-iru-madi-pinnal-plaiting-and-rim-binding-technology",
    "utilizes_artifact",
    "artifact-brass-trimmed-vetrilai-kottan-dowry-caskets-and-bone-creasing-bodkins",
    "material_culture",
    "Nayak Era to Modern Era",
    "Bone bodkins lift crossings and crease folds to tuck strip ends through the double wall; fine pieces get brass rim trim",
    "M.Rm.Rm. Cultural Foundation"
  ],
  [
    "concept-borassus-flabellifer-foliar-tensile-mechanics-and-hygroscopic-breathability",
    "explains_phenomenon",
    "artifact-geometric-checkered-seervarisai-kottan-nested-storage-baskets-and-lids",
    "material_culture",
    "Medieval to Modern Era",
    "Hygroscopic cell walls and a breathing plait keep stored grain, legumes and betel nut below mould-growth water activity",
    "Pitt and Hocking 2009"
  ],
  [
    "artifact-geometric-checkered-seervarisai-kottan-nested-storage-baskets-and-lids",
    "manifested_in",
    "concept-nagarathar-dowry-culture-ritual-gifting-and-seervarisai-kottan-aesthetics",
    "material_culture",
    "Medieval to Modern Era",
    "Tiers of nested kottans packed with spices and gold ornaments form part of the Nagarathar seervarisai display",
    "Rudner 1994"
  ],
  [
    "institution-chettinad-aachi-plaiting-guilds-and-rural-artisan-weaver-sisterhoods",
    "practices_technology",
    "technology-diagonal-double-walled-iru-madi-pinnal-plaiting-and-rim-binding-technology",
    "material_culture",
    "Colonial Era to Modern Era",
    "Aachis and rural women plaiters passed iru-madi pinnal patterns from mother to daughter and revived them from the 1990s",
    "M.Rm.Rm. Cultural Foundation"
  ],
  [
    "institution-chettinad-aachi-plaiting-guilds-and-rural-artisan-weaver-sisterhoods",
    "located_in",
    "place-kanadukathan-ancient-chettinad-palmyra-kottan-basketry-haven",
    "material_culture",
    "Colonial Era to Modern Era",
    "Mansion courtyards of Kanadukathan near Karaikudi were workplaces of the aachi plaiting networks",
    "Muthiah et al. 2000"
  ],
  [
    "text-sangam-and-chettinad-vernacular-epigraphs-on-olai-petti-and-ritual-baskets",
    "documents_concept",
    "concept-nagarathar-dowry-culture-ritual-gifting-and-seervarisai-kottan-aesthetics",
    "material_culture",
    "Sangam Era to Colonial Era",
    "Seervarisai gift lists beside the isaikudimanam and names plaited into lids record kottans as dowry objects",
    "Roja Muthiah Research Library"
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
        props = json.dumps({"category": d["category"], "canonical_file": d["file"], **d.get("geo", {})})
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
