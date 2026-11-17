#!/usr/bin/env python3
"""
Harvester: Batch 58 - Silk Sericulture, Kanchipuram Pit-Loom Weaving & Zari Metallurgy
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
    "slug": "technology-kanchipuram-korvai-interlocked-weft-three-shuttle-pit-loom-weaving-technology",
    "file": "technology-kanchipuram-korvai-interlocked-weft-three-shuttle-pit-loom-weaving-technology.md",
    "category": "technology",
    "name_en": "Kanchipuram Korvai Interlocked-Weft Three-Shuttle Pit-Loom Weaving Technology",
    "name_ta": "காஞ்சிபுரம் கோர்வை பின்னல் ஊடை மூன்று நாடா குழித்தறி நெசவுத் தொழில்நுட்பம்",
    "era": "Medieval Era to Modern Era",
    "year_start": 1000,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Kanchipuram korvai weaving: three shuttles thrown on every pick, one body udal shuttle by the periya nesavaalar main weaver and two karai border shuttles by the sinna aal assistant, the body and border wefts looped into a pinnal dovetail interlock in the open shed before the achu reed beats; separately dyed three-ply border warps, 240 to 320 ends per inch, jacquard adai lifting rudraksham, mayil and gopuram border motifs, the pallu joined by petni warp-interlocking, and a slow 12 to 18 centimetres per day output.",
    "summary_ta": "காஞ்சிபுரம் கோர்வை நெசவு: ஒவ்வொரு ஊடையிலும் மூன்று நாடாக்கள் — உடலுக்கு ஒன்று, இரு கரைகளுக்கு இரண்டு — பெரிய நெசவாளரும் சின்ன ஆளும் சேர்ந்து உடல் ஊடையையும் கரை ஊடையையும் பின்னலாகக் கோர்த்து அச்சால் அடித்தல்; முந்தியைப் பெட்னி முறையில் பாவில் இணைத்தல்; நாளுக்கு 12–18 செ.மீ. மட்டுமே நெய்தல்.",
    "sources": [
      "Weavers' Service Centre, Kanchipuram: Korvai Technical Notes",
      "Geographical Indication Registry: Kanchipuram Silk (GI No. 6, 2005)",
      "Census of India 1961: Handicrafts Survey Monograph, Silk Weaving of Kanchipuram"
    ],
    "content": "---\nslug: technology-kanchipuram-korvai-interlocked-weft-three-shuttle-pit-loom-weaving-technology\ncategory: technology\nname_en: Kanchipuram Korvai Interlocked-Weft Three-Shuttle Pit-Loom Weaving Technology\nname_ta: காஞ்சிபுரம் கோர்வை பின்னல் ஊடை மூன்று நாடா குழித்தறி நெசவுத் தொழில்நுட்பம்\nera: Medieval Era to Modern Era\nyear_start: 1000\nyear_end: 2026\nthinai: marutham\nsummary_en: Kanchipuram korvai weaving: three shuttles thrown on every pick, one body udal shuttle by the periya nesavaalar main weaver and two karai border shuttles by the sinna aal assistant, the body and border wefts looped into a pinnal dovetail interlock in the open shed before the achu reed beats; separately dyed three-ply border warps, 240 to 320 ends per inch, jacquard adai lifting rudraksham, mayil and gopuram border motifs, the pallu joined by petni warp-interlocking, and a slow 12 to 18 centimetres per day output.\nsummary_ta: காஞ்சிபுரம் கோர்வை நெசவு: ஒவ்வொரு ஊடையிலும் மூன்று நாடாக்கள் — உடலுக்கு ஒன்று, இரு கரைகளுக்கு இரண்டு — பெரிய நெசவாளரும் சின்ன ஆளும் சேர்ந்து உடல் ஊடையையும் கரை ஊடையையும் பின்னலாகக் கோர்த்து அச்சால் அடித்தல்; முந்தியைப் பெட்னி முறையில் பாவில் இணைத்தல்; நாளுக்கு 12–18 செ.மீ. மட்டுமே நெய்தல்.\nsources:\n  - Weavers' Service Centre, Kanchipuram: Korvai Technical Notes\n  - Geographical Indication Registry: Kanchipuram Silk (GI No. 6, 2005)\n  - Census of India 1961: Handicrafts Survey Monograph, Silk Weaving of Kanchipuram\n---\n\n# Kanchipuram Korvai Interlocked-Weft Three-Shuttle Pit-Loom Weaving Technology\n\nThe heavy Kanchipuram *pattu* sari is distinguished from every other Indian silk by **korvai** (கோர்வை, \"joining, linking\"): the body (*udal* / உடல்) and the two side borders (*karai* / கரை) are woven in **different colours on the same warp at the same time**, and their wefts are **interlocked** at each body–border junction so that the contrast colour runs cleanly to the selvedge without any floating threads on the reverse. It is a weft-interlocking tapestry technique executed at the speed of a plain-weave loom.\n\n### 1. The Three-Shuttle Pick Cycle\n- A korvai loom carries **three shuttles** (*naadaa* / நாடா) in play on every pick: one large shuttle for the body weft and two small shuttles for the left and right borders.\n- The **main weaver** (*periya nesavaalar*) throws the body shuttle across the body width only; the **assistant** (*sinna aal*, often a family member seated beside the pit) handles the two border shuttles from the selvedge inward.\n- At each junction the body weft and border weft are **looped around each other** (*pinnal* / பின்னல், a dovetail interlock) within the shed before the beater (*achu* / அச்சு, the reed) is pulled. The interlock is made in the open shed so it sits on the same weft line and is invisible from the face.\n- Because each pick needs three insertions plus two hand interlocks, an experienced pair weaves only **~12–18 cm per day** on a fully figured korvai sari—roughly a fifth of the speed of an unjoined border sari.\n\n### 2. Warp Construction for Korvai Borders\n- Body and border warps are **dyed separately** and joined on the warp beam; the border warp is usually a **three-ply twisted mulberry yarn** (20/22 denier filaments, 3-ply) set at a higher density than the body to carry heavy zari figuring.\n- Typical reed counts are **60–80 dents per inch** with 2–4 ends per dent, giving **240–320 ends per inch** in the body; the borders are denser still.\n- The **pallu** (*mundhi* / முந்தி, the end-piece) is woven separately on a second warp and joined by the **petni** (பெட்னி) warp-interlocking technique, in which the warp ends of body and pallu are knotted or looped across a zig-zag line—so a true Kanchipuram sari is \"joined in both directions\": korvai across the weft, petni across the warp.\n\n### 3. Figuring with the Jacquard\n- Border motifs—*rudraksham*, *mayil* (peacock), *annam* (hamsa), *thazhampoo*, *gopuram* temple-tower teeth and *mallimoggu* jasmine buds—are lifted by a **jacquard** (*adai*) mounted above the pit, reading a chain of punched **adavu** cards. Only the border warp is harnessed to the jacquard; the body is raised by treadle-operated heddles.\n- **Zari extra-weft** is inserted by tiny bobbins within the border only, then interlocked with the ground weft—so zari does not travel the full width and is never wasted on the back of the body.\n\n### 4. Why Korvai Exists\n- Korvai makes the contrast border **structurally integral**: it does not fray from the body, the border cannot be cut away and re-sold as a separate piece, and the sari can survive generations of folding. Korvai saris are therefore heavy (often 800 g – 1.2 kg) and are made for weddings and temple offerings.\n"
  },
  {
    "slug": "technology-mulberry-silkworm-degumming-charka-filament-reeling-and-natural-mordant-dyeing-technology",
    "file": "technology-mulberry-silkworm-degumming-charka-filament-reeling-and-natural-mordant-dyeing-technology.md",
    "category": "technology",
    "name_en": "Mulberry Silkworm Degumming, Charka Filament Reeling & Natural Mordant Dyeing Technology",
    "name_ta": "மல்பெரிப் பட்டுப்புழுக் கூட்டின் பசை நீக்கல், சர்க்கா இழை சுற்றல் மற்றும் இயற்கை நிறமூன்றி சாயமேற்றல் தொழில்நுட்பம்",
    "era": "Medieval Era to Modern Era",
    "year_start": 1000,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Bombyx mori silk yarn chain: five-instar rearing on mulberry, sun or steam stifling of cocoons, open-pan cocoon cooking and twig brushing for filament ends, charka hand-reeling of 5 to 10 bave ends through a button guide with chambon croisure, throwing into organzine and tram, sericin degumming in soap-nut poovanthi and soda-ash lye at 95 to 98 degrees Celsius for 45 to 90 minutes with 22 to 26 percent weight loss, and natural mordant dyeing with padikaaram alum, kadukkai myrobalan tannin, iron saddening, chaaya ver chay root red, lac crimson and avuri indigo kili-pachai green.",
    "summary_ta": "மல்பெரி இலையில் வளர்க்கப்பட்ட பட்டுப்புழுக் கூடுகளை வெயிலில் அல்லது ஆவியில் உலர்த்தி, வெந்நீரில் வேகவைத்து சர்க்காவில் இழை சுற்றுதல்; பூவந்தி மற்றும் சோடா உப்பு நீரில் கொதிக்கவைத்து செரிசின் பசையை நீக்குதல்; படிகாரம், கடுக்காய், இரும்பு நிறமூன்றிகளுடன் சாயவேர், அரக்கு, அவுரி, மஞ்சள் கொண்டு பட்டு நூலுக்குச் சாயமேற்றுதல்.",
    "sources": [
      "Central Silk Board: Handbook of Silk Technology",
      "Central Sericultural Research and Training Institute, Mysuru: Reeling Manuals",
      "Tamil Lexicon (University of Madras)"
    ],
    "content": "---\nslug: technology-mulberry-silkworm-degumming-charka-filament-reeling-and-natural-mordant-dyeing-technology\ncategory: technology\nname_en: Mulberry Silkworm Degumming, Charka Filament Reeling & Natural Mordant Dyeing Technology\nname_ta: மல்பெரிப் பட்டுப்புழுக் கூட்டின் பசை நீக்கல், சர்க்கா இழை சுற்றல் மற்றும் இயற்கை நிறமூன்றி சாயமேற்றல் தொழில்நுட்பம்\nera: Medieval Era to Modern Era\nyear_start: 1000\nyear_end: 2026\nthinai: marutham\nsummary_en: Bombyx mori silk yarn chain: five-instar rearing on mulberry, sun or steam stifling of cocoons, open-pan cocoon cooking and twig brushing for filament ends, charka hand-reeling of 5 to 10 bave ends through a button guide with chambon croisure, throwing into organzine and tram, sericin degumming in soap-nut poovanthi and soda-ash lye at 95 to 98 degrees Celsius for 45 to 90 minutes with 22 to 26 percent weight loss, and natural mordant dyeing with padikaaram alum, kadukkai myrobalan tannin, iron saddening, chaaya ver chay root red, lac crimson and avuri indigo kili-pachai green.\nsummary_ta: மல்பெரி இலையில் வளர்க்கப்பட்ட பட்டுப்புழுக் கூடுகளை வெயிலில் அல்லது ஆவியில் உலர்த்தி, வெந்நீரில் வேகவைத்து சர்க்காவில் இழை சுற்றுதல்; பூவந்தி மற்றும் சோடா உப்பு நீரில் கொதிக்கவைத்து செரிசின் பசையை நீக்குதல்; படிகாரம், கடுக்காய், இரும்பு நிறமூன்றிகளுடன் சாயவேர், அரக்கு, அவுரி, மஞ்சள் கொண்டு பட்டு நூலுக்குச் சாயமேற்றுதல்.\nsources:\n  - Central Silk Board: Handbook of Silk Technology\n  - Central Sericultural Research and Training Institute, Mysuru: Reeling Manuals\n  - Tamil Lexicon (University of Madras)\n---\n\n# Mulberry Silkworm Degumming, Charka Filament Reeling & Natural Mordant Dyeing Technology\n\nThe Kanchipuram yarn chain runs from the mulberry rearing houses of the Kollegal–Mysore–Hosur plateau to the dye-yards on the Vegavathi river. It has four unit operations: **cocoon stifling and cooking**, **charka reeling**, **throwing and degumming**, and **mordant dyeing**.\n\n### 1. Rearing and Stifling\n- **Bombyx mori** larvae are reared on mulberry (*Morus alba*, Tamil *musukkattai* / மல்பெரி) leaf through five instars over ~25–28 days; the spinning larva extrudes a single continuous **bave** (two fibroin brins glued by sericin) of 800–1,500 m.\n- Cocoons are **stifled** within 2–3 days—sun-dried, steamed in a basket over boiling water, or hot-air dried at 80–90 °C—to kill the pupa before the moth cuts an exit hole and breaks the filament.\n\n### 2. Cocoon Cooking and Charka Reeling\n- Stifled cocoons are **cooked** in near-boiling water (open-pan cooking) to soften—not remove—the sericin, then brushed with a twig or coir brush (*thudaippam*) to find the true filament ends.\n- On the **charka** (சர்க்கா), a hand-turned or treadle reel, the reeler draws 5–10 bave ends together through a **thread guide (button)**, crosses the thread on itself (*chambon* / *tavelle* croisure) to squeeze out water and round the yarn, and winds it onto a large wooden or bamboo swift. Charka raw silk is coarse and uneven (often 30–60 denier) and supplies the weft; finer, evener **cottage-basin** and multi-end machine reeled silk (20/22 denier) supplies the warp.\n- **Raw silk** is then **thrown**: doubled and twisted into *organzine* (warp, two-fold, high twist) or *tram* (weft, low twist).\n\n### 3. Degumming (Sericin Removal)\n- Raw silk carries **20–30% sericin**. It is boiled off in a **soap–alkali bath**—traditionally *vellai sooppu* (country soap), soap-nut (*poovanthi*, **Sapindus**) and wood-ash or **soda ash (Na₂CO₃)** lye at pH 9.5–10.5—at **95–98 °C for 45–90 minutes**, with a second, fresher bath to finish.\n- Weight loss of **22–26%** marks complete degumming; the yarn turns from harsh and yellowish to soft, lustrous **\"boiled-off\" silk**. Over-boiling (pH > 11, > 2 h) hydrolyses fibroin and the yarn goes chalky and weak.\n\n### 4. Natural Mordant Dyeing\n- Degummed silk is **mordanted** before or with the dye: **alum (padikaaram / படிகாரம்)** for bright reds and yellows; **myrobalan (kadukkai, Terminalia chebula)** tannins for fastness and as a base for blacks; **iron (annabhedi, ferrous sulphate)** saddening to dark greens, browns and blacks.\n- Classic Kanchipuram colourants: **chay root (chaaya ver, Oldenlandia umbellata)** and madder for alizarin reds; **lac** (*arakku*) for crimson; **indigo (avuri, Indigofera tinctoria)** vats for blues; **turmeric** and **pomegranate rind** for yellows; indigo over-dyed with turmeric for the famous *kili-pachai* (parrot green).\n- Fastness is achieved by metal–dye **coordination complexes**: Al³⁺ or Fe²⁺/³⁺ bridges the anthraquinone or flavonoid chromophore to the carboxyl and hydroxyl side chains of fibroin's tyrosine, serine and aspartate residues.\n"
  },
  {
    "slug": "concept-silk-fibroin-and-sericin-protein-crystallography-and-tensile-strength-biochemistry",
    "file": "concept-silk-fibroin-and-sericin-protein-crystallography-and-tensile-strength-biochemistry.md",
    "category": "concept",
    "name_en": "Silk Fibroin & Sericin Protein Crystallography and Tensile Strength Biochemistry",
    "name_ta": "பட்டு ஃபைப்ரோயின் மற்றும் செரிசின் புரதப் படிகவியல், இழுவலிமை உயிர்வேதியியல்",
    "era": "Modern Era",
    "year_start": 1900,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Molecular science of Bombyx mori silk: fibroin H-chain of about 390 kDa disulphide-linked to the 26 kDa L-chain with P25 glycoprotein in a 6:6:1 unit, GAGAGS Gly-Ala-Gly-Ala-Gly-Ser hexapeptide repeats folding into antiparallel beta-pleated Silk II sheets solved by Marsh, Corey and Pauling in 1955 with alternating 3.5 and 5.7 angstrom inter-sheet spacings, metastable Silk I in the gland, 0.5 to 0.6 GPa tensile strength and 15 to 20 percent elongation, and first-order hot alkaline removal kinetics of serine-rich sericin gum.",
    "summary_ta": "பட்டுப்புழுவின் ஃபைப்ரோயின் புரதத்தில் கிளைசின்-அலனின் மீள்வரிசைகள் எதிர்இணை பீட்டா தகடுகளாக மடிந்து பட்டு II படிக அமைப்பை உருவாக்குதல்; அதனால் பட்டு இழைக்கு அதிக இழுவலிமையும் நெகிழ்ச்சியும்; செரின் நிறைந்த செரிசின் பசை வெப்ப காரநீரில் முதல்வரிசை வேகவியலில் கரைந்து நீங்குதல்.",
    "sources": [
      "Marsh, Corey and Pauling (1955), Biochimica et Biophysica Acta: An Investigation of the Structure of Silk Fibroin",
      "Inoue et al. (2000), Journal of Biological Chemistry: Silk Fibroin Elementary Unit 6:6:1",
      "Central Silk Board: Handbook of Silk Technology"
    ],
    "content": "---\nslug: concept-silk-fibroin-and-sericin-protein-crystallography-and-tensile-strength-biochemistry\ncategory: concept\nname_en: Silk Fibroin & Sericin Protein Crystallography and Tensile Strength Biochemistry\nname_ta: பட்டு ஃபைப்ரோயின் மற்றும் செரிசின் புரதப் படிகவியல், இழுவலிமை உயிர்வேதியியல்\nera: Modern Era\nyear_start: 1900\nyear_end: 2026\nthinai: marutham\nsummary_en: Molecular science of Bombyx mori silk: fibroin H-chain of about 390 kDa disulphide-linked to the 26 kDa L-chain with P25 glycoprotein in a 6:6:1 unit, GAGAGS Gly-Ala-Gly-Ala-Gly-Ser hexapeptide repeats folding into antiparallel beta-pleated Silk II sheets solved by Marsh, Corey and Pauling in 1955 with alternating 3.5 and 5.7 angstrom inter-sheet spacings, metastable Silk I in the gland, 0.5 to 0.6 GPa tensile strength and 15 to 20 percent elongation, and first-order hot alkaline removal kinetics of serine-rich sericin gum.\nsummary_ta: பட்டுப்புழுவின் ஃபைப்ரோயின் புரதத்தில் கிளைசின்-அலனின் மீள்வரிசைகள் எதிர்இணை பீட்டா தகடுகளாக மடிந்து பட்டு II படிக அமைப்பை உருவாக்குதல்; அதனால் பட்டு இழைக்கு அதிக இழுவலிமையும் நெகிழ்ச்சியும்; செரின் நிறைந்த செரிசின் பசை வெப்ப காரநீரில் முதல்வரிசை வேகவியலில் கரைந்து நீங்குதல்.\nsources:\n  - Marsh, Corey and Pauling (1955), Biochimica et Biophysica Acta: An Investigation of the Structure of Silk Fibroin\n  - Inoue et al. (2000), Journal of Biological Chemistry: Silk Fibroin Elementary Unit 6:6:1\n  - Central Silk Board: Handbook of Silk Technology\n---\n\n# Silk Fibroin & Sericin Protein Crystallography and Tensile Strength Biochemistry\n\nThe lustre, drape, dye-uptake and strength that Tamil weavers judged by hand are consequences of the molecular architecture of two proteins secreted by the silk gland of **Bombyx mori**: the structural core **fibroin** and the gum coat **sericin**.\n\n### 1. Fibroin Molecular Assembly\n- Fibroin is secreted as an **H-chain (~390 kDa)**, an **L-chain (~26 kDa)** linked to it by a single disulphide bond, and the glycoprotein **P25 (~30 kDa)**, in an approximate **6 : 6 : 1** elementary unit.\n- The H-chain is dominated by the hexapeptide repeat **Gly-Ala-Gly-Ala-Gly-Ser (GAGAGS)**; glycine (~45 mol%), alanine (~30%) and serine (~12%) make up almost 90% of residues. Short, tyrosine-rich amorphous linkers break up the crystalline blocks.\n\n### 2. Beta-Sheet Crystallography (Silk I and Silk II)\n- In the spun fibre the GAGAGS blocks fold into **antiparallel β-pleated sheets** (**Silk II**), first resolved by **Marsh, Corey and Pauling (1955)**. Glycine side chains (H) all point to one face of a sheet and alanine methyls to the other, so sheets stack with **alternating inter-sheet distances of ~3.5 Å and ~5.7 Å**.\n- The commonly quoted orthorhombic cell has **a ≈ 9.4 Å** (inter-sheet), **b ≈ 6.97 Å** (fibre axis, dipeptide repeat) and **c ≈ 9.2 Å** (hydrogen-bond direction). Crystallinity of degummed fibre is **~40–50%**, with crystallites ~2 × 5 × 7 nm oriented along the fibre axis.\n- **Silk I** is the metastable, water-soluble, crankshaft-like conformation stored in the gland lumen; shear and dehydration during spinning through the spinneret convert it to Silk II—nature's own wet-spinning process.\n\n### 3. Tensile Mechanics\n- Degummed *B. mori* silk has a tensile strength of **~0.5–0.6 GPa**, elongation at break of **15–20%**, an initial modulus of **~10–17 GPa**, and toughness of ~70 MJ/m³. The hydrogen-bonded β-crystallites act as stiff physical cross-links, while the amorphous tyrosine-rich matrix provides extensibility.\n- Moisture plasticises the amorphous regions: wet silk loses ~10–20% strength. This is why weavers wet only the weft and keep the **warp dry and sized with rice starch (kanji)**.\n\n### 4. Sericin and Its Removal Kinetics\n- **Sericin** (20–30% of cocoon weight) is a family of glue proteins (20–400 kDa) rich in **serine (~30–33 mol%)**, aspartic acid and glycine, mostly in random coil with some β-structure; its abundance of polar hydroxyl groups makes it water-soluble at high temperature.\n- Degumming in hot alkaline soap follows approximately **first-order kinetics** in the remaining sericin: the rate constant rises steeply with temperature (soluble outer layers dissolve within minutes at 95 °C; the inner, more crystalline sericin layer needs 45–90 minutes). Alkali hydrolyses peptide bonds and swells the gum; soap emulsifies waxes and carries off fragments.\n- Removing sericin exposes fibroin's triangular cross-section, whose smooth prism-like faces reflect light like a prism—the **scroop and lustre** of Kanchipuram *pattu*.\n"
  },
  {
    "slug": "concept-ancient-tamil-pure-silver-and-gold-wire-drawing-and-silk-core-zari-metallurgy",
    "file": "concept-ancient-tamil-pure-silver-and-gold-wire-drawing-and-silk-core-zari-metallurgy.md",
    "category": "concept",
    "name_en": "Ancient Tamil Pure Silver & Gold Wire Drawing and Silk-Core Zari Metallurgy",
    "name_ta": "பண்டைய தமிழ்த் தூய வெள்ளி-தங்கக் கம்பி இழுப்பு மற்றும் பட்டு உள்ளக ஜரிகை உலோகவியல்",
    "era": "Medieval Era to Modern Era",
    "year_start": 800,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Zari jarigai metallurgy: refined 99.9 percent silver rod swaged and drawn through graded jandri steel draw-plates with 15 to 20 percent area reduction per pass and 600 degree annealing down to 0.08 millimetre wire, flattened between steel rollers into badla ribbon, gilt by gold-leaf mercury amalgam fire-gilding or modern cyanide electroplating, and helically wrapped around a dyed two-ply silk core; pure zari versus half-fine copper and imitation zari, the burn test, urukku-kaarar bullion recovery, and the unresolved 243 silver-to-gold wrapping figure.",
    "summary_ta": "தூய வெள்ளிக் கம்பியை ஜந்திரி இழுப்புத் தகடுகள் வழியே படிப்படியாக இழுத்து, இடையிடையே சூடாக்கி மெல்லிய கம்பியாக்கி, உருளைகளில் தட்டையாக்கி, தங்க முலாம் பூசி, சாயமிட்ட பட்டு நூல் உள்ளகத்தைச் சுற்றி ஜரிகை தயாரிக்கும் உலோகவியல்; எரித்துச் சோதிக்கும் முறை மற்றும் பழைய புடவைகளிலிருந்து வெள்ளி, தங்கம் மீட்பு.",
    "sources": [
      "Tamil Nadu Handloom Weavers' Co-operative Society (Co-optex): Pure Zari Specifications",
      "Bureau of Indian Standards IS 2785: Zari (Metallic Embroidery Threads)",
      "Census of India 1961: Zari Industry Monograph"
    ],
    "content": "---\nslug: concept-ancient-tamil-pure-silver-and-gold-wire-drawing-and-silk-core-zari-metallurgy\ncategory: concept\nname_en: Ancient Tamil Pure Silver & Gold Wire Drawing and Silk-Core Zari Metallurgy\nname_ta: பண்டைய தமிழ்த் தூய வெள்ளி-தங்கக் கம்பி இழுப்பு மற்றும் பட்டு உள்ளக ஜரிகை உலோகவியல்\nera: Medieval Era to Modern Era\nyear_start: 800\nyear_end: 2026\nthinai: marutham\nsummary_en: Zari jarigai metallurgy: refined 99.9 percent silver rod swaged and drawn through graded jandri steel draw-plates with 15 to 20 percent area reduction per pass and 600 degree annealing down to 0.08 millimetre wire, flattened between steel rollers into badla ribbon, gilt by gold-leaf mercury amalgam fire-gilding or modern cyanide electroplating, and helically wrapped around a dyed two-ply silk core; pure zari versus half-fine copper and imitation zari, the burn test, urukku-kaarar bullion recovery, and the unresolved 243 silver-to-gold wrapping figure.\nsummary_ta: தூய வெள்ளிக் கம்பியை ஜந்திரி இழுப்புத் தகடுகள் வழியே படிப்படியாக இழுத்து, இடையிடையே சூடாக்கி மெல்லிய கம்பியாக்கி, உருளைகளில் தட்டையாக்கி, தங்க முலாம் பூசி, சாயமிட்ட பட்டு நூல் உள்ளகத்தைச் சுற்றி ஜரிகை தயாரிக்கும் உலோகவியல்; எரித்துச் சோதிக்கும் முறை மற்றும் பழைய புடவைகளிலிருந்து வெள்ளி, தங்கம் மீட்பு.\nsources:\n  - Tamil Nadu Handloom Weavers' Co-operative Society (Co-optex): Pure Zari Specifications\n  - Bureau of Indian Standards IS 2785: Zari (Metallic Embroidery Threads)\n  - Census of India 1961: Zari Industry Monograph\n---\n\n# Ancient Tamil Pure Silver & Gold Wire Drawing and Silk-Core Zari Metallurgy\n\n**Zari** (*jarigai* / ஜரிகை; older Tamil *pon-izhai*, \"gold thread\") is a composite yarn: a **flattened metal ribbon (badla)** helically wrapped around a **silk core**. The Kanchipuram tradition of \"pure zari\" is a **silver ribbon gilt with gold**, not solid gold—gold alone is too soft and too costly, while silver supplies the body and ductility.\n\n### 1. Ingot to Wire (Kambi Izhuppu)\n- Refined silver (≥ 99.9% Ag) is cast into a rod (*kattai*) and **hammered and swaged** to ~6 mm, then **drawn** through a graded series of dies—historically holes punched in hardened steel draw-plates (*jandri*), later diamond and tungsten-carbide dies.\n- Each pass reduces area by ~15–20%. Between groups of passes the wire is **annealed** at ~600 °C to recrystallise the work-hardened grains; silver's face-centred cubic lattice and high stacking-fault energy allow reduction from 6 mm to **0.08–0.1 mm** with dozens of passes.\n- Drawing is lubricated with beeswax, tallow or soap solution; a skilled *jarigai-kaarar* judges die wear by the \"song\" of the wire.\n\n### 2. Flattening (Badla) and Gilding\n- The fine round wire is passed between **polished steel rollers** to produce a flat ribbon (*badla* / *thattai kambi*) about **0.25–0.3 mm wide and a few microns thick**.\n- **Gilding**: in the older method the silver rod was wrapped in **gold leaf** or fire-gilt with **gold–mercury amalgam** (the mercury driven off by heat) *before* drawing, so the gold layer was drawn down with the silver—**mercury fire-gilding**. The modern pure-zari process **electroplates** the flattened silver ribbon with gold in a cyanide bath.\n- Tamil Nadu and Kanchipuram co-operative \"pure zari\" specifications fix minimum silver and gold contents (silver around 40–57% and gold around 0.5–0.6% of total zari weight, the balance being silk core); figures differ between standards and periods and must be checked against the edition cited. Cheaper **\"half-fine\"** zari uses silver-plated copper, and **imitation (tested)** zari uses polyester film.\n\n### 3. Wrapping on the Silk Core\n- The ribbon is wound in a tight **S- or Z-helix** around a **two-ply dyed silk core** (red or yellow, so that gaps do not show) on a wrapping spindle, at a pitch where adjacent turns just touch, covering the core completely. The wrap count per unit length is set by ribbon width and core diameter; heavier temple-grade zari uses a thicker core and wider ribbon.\n- The project brief for this corpus cites a **\"243\" silver-to-gold wrapping figure** from workshop tradition. Its exact referent (wraps per inch, die count, or a weight ratio) is **not documented** in the published standards consulted here, and it is recorded as an open question rather than an established value.\n\n### 4. Testing and Recovery\n- Buyers test pure zari by **burning a short length**: the silk core chars away leaving a bright silver-gold skeleton; copper-based zari turns black or green. Old saris are melted down by **zari refiners** (*urukku-kaarar*) to recover silver and gold—making a Kanchipuram sari a store of bullion.\n"
  },
  {
    "slug": "concept-sangam-sirupanarruppadai-and-maduraikkanji-descriptions-of-fine-gauze-kalingam-and-pattu",
    "file": "concept-sangam-sirupanarruppadai-and-maduraikkanji-descriptions-of-fine-gauze-kalingam-and-pattu.md",
    "category": "concept",
    "name_en": "Sangam Sirupanarruppadai & Maduraikkanji Descriptions of Fine Gauze Kalingam and Pattu",
    "name_ta": "சிறுபாணாற்றுப்படை மற்றும் மதுரைக்காஞ்சியில் நுண்ணிய கலிங்கம், பட்டு ஆடை வருணனைகள்",
    "era": "Sangam Era",
    "year_start": -300,
    "year_end": 300,
    "thinai": "marutham",
    "summary_en": "Sangam textile vocabulary of kalingam, aruvai, thugil and pattudai: Porunararruppadai's aravuri anna aruvai, cloth like a snake's cast slough so fine the eye cannot find its threads (nokku nuzhai kallaa); Sirupanarruppadai's Nalliyakkodan clothing poor bards in new kalingam and Pekan giving his shawl to a shivering peacock; Maduraikkanji's naalangaadi and allangaadi markets of Madurai selling fine many-coloured cloth; Naccinarkkiniyar's glosses and the Kalinga etymology debate.",
    "summary_ta": "சங்க இலக்கியத்தில் கலிங்கம், அறுவை, துகில், பட்டுடை: பொருநராற்றுப்படையில் நோக்கு நுழை கல்லா நுண்மைய அரவுரி அன்ன அறுவை; சிறுபாணாற்றுப்படையில் நல்லியக்கோடன் பாணர்க்கு புதுக் கலிங்கம் அளித்தல், மயிலுக்குப் போர்வை ஈந்த பேகன்; மதுரைக்காஞ்சியில் நாளங்காடி, அல்லங்காடிகளில் நுண்ணிய பல்வண்ண ஆடைகள்.",
    "sources": [
      "Porunararruppadai (Mudathama Kanniyar)",
      "Sirupanarruppadai (Nallur Nattattanar)",
      "Maduraikkanchi (Mangudi Maruthanar)",
      "Naccinarkkiniyar's Commentary on Pattuppattu"
    ],
    "content": "---\nslug: concept-sangam-sirupanarruppadai-and-maduraikkanji-descriptions-of-fine-gauze-kalingam-and-pattu\ncategory: concept\nname_en: Sangam Sirupanarruppadai & Maduraikkanji Descriptions of Fine Gauze Kalingam and Pattu\nname_ta: சிறுபாணாற்றுப்படை மற்றும் மதுரைக்காஞ்சியில் நுண்ணிய கலிங்கம், பட்டு ஆடை வருணனைகள்\nera: Sangam Era\nyear_start: -300\nyear_end: 300\nthinai: marutham\nsummary_en: Sangam textile vocabulary of kalingam, aruvai, thugil and pattudai: Porunararruppadai's aravuri anna aruvai, cloth like a snake's cast slough so fine the eye cannot find its threads (nokku nuzhai kallaa); Sirupanarruppadai's Nalliyakkodan clothing poor bards in new kalingam and Pekan giving his shawl to a shivering peacock; Maduraikkanji's naalangaadi and allangaadi markets of Madurai selling fine many-coloured cloth; Naccinarkkiniyar's glosses and the Kalinga etymology debate.\nsummary_ta: சங்க இலக்கியத்தில் கலிங்கம், அறுவை, துகில், பட்டுடை: பொருநராற்றுப்படையில் நோக்கு நுழை கல்லா நுண்மைய அரவுரி அன்ன அறுவை; சிறுபாணாற்றுப்படையில் நல்லியக்கோடன் பாணர்க்கு புதுக் கலிங்கம் அளித்தல், மயிலுக்குப் போர்வை ஈந்த பேகன்; மதுரைக்காஞ்சியில் நாளங்காடி, அல்லங்காடிகளில் நுண்ணிய பல்வண்ண ஆடைகள்.\nsources:\n  - Porunararruppadai (Mudathama Kanniyar)\n  - Sirupanarruppadai (Nallur Nattattanar)\n  - Maduraikkanchi (Mangudi Maruthanar)\n  - Naccinarkkiniyar's Commentary on Pattuppattu\n---\n\n# Sangam Sirupanarruppadai & Maduraikkanji Descriptions of Fine Gauze Kalingam and Pattu\n\nSangam poetry uses a precise textile vocabulary: **kalingam** (கலிங்கம், fine cloth, often gauze-like), **aruvai** (அறுவை, a cut length of cloth), **thugil** (துகில்), **aadai** (ஆடை), **kaazhagam**, and **pattu** (பட்டு, silk) or **pattudai** (பட்டுடை, silk garment). Three *Pattuppattu* idylls carry the densest textile imagery.\n\n### 1. Porunararruppadai: The Snake-Slough Cloth\n- In **Porunararruppadai** (Mudathama Kanniyar, to Karikal Chola) the patron strips the bard of his sweat-soaked rags and dresses him in cloth \"**like the cast slough of a snake**\" (*aravuri anna aruvai*), \"so fine that the eye cannot find its threads\" (*nokku nuzhai kallaa nunmaiya*). The image—transparent, seamless, crinkled—defines the Sangam ideal of gauze.\n- The same idiom of cloth \"like vapour\" (*aavi anna*) appears in Perumpanarruppadai, and the commentator **Naccinarkkiniyar** glosses these as fabrics woven of fine-spun cotton and silk floss.\n\n### 2. Sirupanarruppadai: Kalingam as Royal Gift\n- In **Sirupanarruppadai** (Nallur Nattattanar, to Nalliyakkodan of Oymanadu) the bard guide recounts that the patron receives poor musicians and replaces their tattered garments with **new kalingam**, feeds them, and sends them away with chariots and elephants. Cloth is a central unit of royal *kodai* (gift-giving).\n- The poem's catalogue of the **seven great patrons** (*kadai-ezhu vallal*) includes **Pekan**, who gave his **shawl (*poam*) to a shivering peacock**—a textile gift that became proverbial for unreasoning generosity.\n\n### 3. Maduraikkanji: Cloth in the Urban Market\n- **Maduraikkanji** (Mangudi Maruthanar, to Pandyan Nedunchezhiyan) depicts the day and night markets (*naalangaadi* and *allangaadi*) of Madurai, where cloth sellers display fine garments alongside flowers, perfumes and bangles, and noble women wear **soft, fine cloths of many colours**. The poem treats fine cloth as a marker of urban affluence and a commodity of long-distance trade.\n- Across the corpus, **silk (pattu)** is a luxury garment of kings, deities and the wealthy, while **kalingam** spans fine cotton and silk; scholars debate whether the word recalls imports from **Kalinga** (Odisha) or is a native Tamil term for fine cloth.\n\n### 4. Technical Reading\n- The Sangam descriptions imply **high-count yarns** and loose, open **gauze or tabby weaves**—consistent with archaeological spindle whorls from Kodumanal and Arikamedu and with the Periplus and Roman demand for Indian fine cloth. Silk itself in the Sangam age was largely of **non-mulberry (wild) or imported** origin; true mulberry silk weaving at Kanchipuram is a later, medieval development.\n"
  },
  {
    "slug": "artifact-traditional-kanchipuram-heavy-wooden-pit-looms-flying-shuttles-and-jacquard-adavu-cards",
    "file": "artifact-traditional-kanchipuram-heavy-wooden-pit-looms-flying-shuttles-and-jacquard-adavu-cards.md",
    "category": "artifact",
    "name_en": "Traditional Kanchipuram Heavy Wooden Pit Looms, Flying Shuttles & Jacquard Adavu Cards",
    "name_ta": "பாரம்பரியக் காஞ்சிபுரம் கனமரக் குழித்தறிகள், பறக்கும் நாடாக்கள் மற்றும் ஜக்கார்டு அடவு அட்டைகள்",
    "era": "Medieval Era to Modern Era",
    "year_start": 1000,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Material culture of the Kanchipuram loom: the kuzhi-thari pit loom sunk 0.9 metres into cool moist earth with mithi treadles, teak and vaagai thuni-urulai cloth beam and paavu-urulai warp beam, split-bamboo achu reed and cotton vizhudhu heddles; rosewood throw shuttles kept for korvai versus the John Kay 1733 fly shuttle with picking stick and shuttle boxes; and overhead 120, 240 or 480 hook jacquards reading laced chains of 2,000 to 4,000 punched adavu pasteboard cards via needles, griffe and comber board, punched from naksha point-paper designs.",
    "summary_ta": "காஞ்சிபுரக் குழித்தறி: ஈரமண் குழியில் மிதிகளுடன் அமைந்த தேக்கு, வாகை மரச் சட்டம், துணி உருளை, பாவு உருளை, அச்சு, விழுது; கோர்வைக்குக் கை நாடா, சாதாரணப் புடவைக்குப் பறக்கும் நாடா; தறிக்கு மேல் ஜக்கார்டு இயந்திரம் ஆயிரக்கணக்கான துளையிட்ட அடவு அட்டைகளைப் படித்து கரை, முந்தி வடிவங்களை எழுப்புதல்.",
    "sources": [
      "Weavers' Service Centre, Kanchipuram: Loom Survey Reports",
      "Census of India 1961: Handicrafts Survey Monograph, Silk Weaving of Kanchipuram",
      "Indian Institute of Handloom Technology, Salem: Jacquard Mechanism Manuals"
    ],
    "content": "---\nslug: artifact-traditional-kanchipuram-heavy-wooden-pit-looms-flying-shuttles-and-jacquard-adavu-cards\ncategory: artifact\nname_en: Traditional Kanchipuram Heavy Wooden Pit Looms, Flying Shuttles & Jacquard Adavu Cards\nname_ta: பாரம்பரியக் காஞ்சிபுரம் கனமரக் குழித்தறிகள், பறக்கும் நாடாக்கள் மற்றும் ஜக்கார்டு அடவு அட்டைகள்\nera: Medieval Era to Modern Era\nyear_start: 1000\nyear_end: 2026\nthinai: marutham\nsummary_en: Material culture of the Kanchipuram loom: the kuzhi-thari pit loom sunk 0.9 metres into cool moist earth with mithi treadles, teak and vaagai thuni-urulai cloth beam and paavu-urulai warp beam, split-bamboo achu reed and cotton vizhudhu heddles; rosewood throw shuttles kept for korvai versus the John Kay 1733 fly shuttle with picking stick and shuttle boxes; and overhead 120, 240 or 480 hook jacquards reading laced chains of 2,000 to 4,000 punched adavu pasteboard cards via needles, griffe and comber board, punched from naksha point-paper designs.\nsummary_ta: காஞ்சிபுரக் குழித்தறி: ஈரமண் குழியில் மிதிகளுடன் அமைந்த தேக்கு, வாகை மரச் சட்டம், துணி உருளை, பாவு உருளை, அச்சு, விழுது; கோர்வைக்குக் கை நாடா, சாதாரணப் புடவைக்குப் பறக்கும் நாடா; தறிக்கு மேல் ஜக்கார்டு இயந்திரம் ஆயிரக்கணக்கான துளையிட்ட அடவு அட்டைகளைப் படித்து கரை, முந்தி வடிவங்களை எழுப்புதல்.\nsources:\n  - Weavers' Service Centre, Kanchipuram: Loom Survey Reports\n  - Census of India 1961: Handicrafts Survey Monograph, Silk Weaving of Kanchipuram\n  - Indian Institute of Handloom Technology, Salem: Jacquard Mechanism Manuals\n---\n\n# Traditional Kanchipuram Heavy Wooden Pit Looms, Flying Shuttles & Jacquard Adavu Cards\n\n### 1. The Kuzhi-Thari (Pit Loom)\n- The Kanchipuram **pit loom** (*kuzhi-thari* / குழித்தறி) is built over a rectangular pit ~0.9–1.0 m deep, in which the weaver's legs and the **treadles** (*mithi* / மிதி) hang. The pit keeps the yarn close to cool, moist earth—vital for silk warps that become brittle and static-charged in dry air.\n- The frame is of seasoned **teak, vaagai (Albizia lebbeck) or jackwood**: a heavy **breast beam** and **cloth beam** (*thuni-urulai*) at the weaver's chest, a **warp beam** (*paavu-urulai*) behind, and a **sley-and-reed** (*achu*) hung from an overhead swing frame. Warps are long—often 6–9 saris (36–55 m) per beam—and are tensioned by a weighted ratchet.\n- The **reed** (*achu*) of split bamboo or later steel dents sets the warp density; the **heddles** (*vizhudhu*) of cotton loops are lifted by pulleys and treadles.\n\n### 2. Shuttles\n- **Throw shuttles** (*naadaa*) are boat-shaped, of polished **rosewood or tamarind**, with a bamboo pirn; korvai looms keep one large body shuttle and two small border shuttles. Because of the hand interlocking, **korvai weaving stays with throw shuttles**.\n- The **fly shuttle** (*paravai naadaa* / *parakkum naadaa*)—John Kay's 1733 invention, spread in India from the early twentieth century by Salvation Army and government weaving schools—uses a **picking stick**, **picker** and **shuttle boxes** at each end of the sley to fire the shuttle across with one jerk. It doubled output on plain bodies and non-korvai saris but cannot interlock border wefts.\n\n### 3. Jacquard and Adavu Cards\n- Figured borders and pallus are controlled by a **jacquard** mounted on a tall frame above the loom (introduced to South India in the late nineteenth to early twentieth century; earlier figures were made with a **drawboy harness**, the *jaala* or *naksha* system).\n- The jacquard reads an endless chain of **punched pasteboard cards** (*adavu* / அடவு, \"pattern\"; also *attai*), one card per pick. Each hole lets a spring-loaded **needle** stay in place so its **hook** is lifted by the griffe, raising its warp ends through the **comber board** and harness cords.\n- Kanchipuram jacquards are typically **120-, 240- or 480-hook** machines; a large pallu design may need **2,000–4,000 cards**, laced in sequence with cord. Designs are first drawn on **graph paper (point paper)** by the *naksha* designer, then **punched** card by card on a piano-type card-punching machine.\n- Today many weavers use **electronic jacquards** or computer-aided card punching, but the card chains (*adavu kattu*) remain heirlooms, lent and sold between families.\n"
  },
  {
    "slug": "artifact-brass-water-degumming-vats-copper-dye-boilers-and-bamboo-spool-reeling-charkas",
    "file": "artifact-brass-water-degumming-vats-copper-dye-boilers-and-bamboo-spool-reeling-charkas.md",
    "category": "artifact",
    "name_en": "Brass Water Degumming Vats, Copper Dye Boilers & Bamboo Spool Reeling Charkas",
    "name_ta": "பித்தளைப் பசைநீக்கு அண்டாக்கள், செப்புச் சாயக் கொப்பரைகள் மற்றும் மூங்கில் கண்டு சுற்றும் சர்க்காக்கள்",
    "era": "Medieval Era to Modern Era",
    "year_start": 1000,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Yarn-processing vessels and wheels of the Kanchipuram silk chain: 60 to 150 litre pithalai andaa brass degumming vats resisting soap-nut and soda-ash liquor with hanks turned on bamboo kol rods, riveted sembu kopparai copper dye boilers and vengalam bell-metal pots acting as Cu co-mordant, buried avuri thottil earthenware indigo vats, bamboo-spoked raatai reeling charkas with porcelain button guides, kandu-sutrum raatai pirn winding wheels, and street warping on paavu-kuchi pegs sized with rice-starch kanji.",
    "summary_ta": "பட்டு நூலின் செரிசின் பசை நீக்கக் கொதிக்கவைக்கும் பித்தளை அண்டாக்கள், சாயமிடும் செப்புக் கொப்பரைகள், வெண்கலப் பானைகள், அவுரித் தொட்டிகள், மூங்கில் ராட்டைச் சர்க்காக்கள், கண்டு சுற்றும் ராட்டை, தெருவில் பாவுக் குச்சிகளில் பாவு ஓட்டி கஞ்சி போடுதல்.",
    "sources": [
      "Central Silk Board: Handbook of Silk Technology",
      "Chingleput District Gazetteer",
      "Weavers' Service Centre, Kanchipuram: Pre-loom Process Notes"
    ],
    "content": "---\nslug: artifact-brass-water-degumming-vats-copper-dye-boilers-and-bamboo-spool-reeling-charkas\ncategory: artifact\nname_en: Brass Water Degumming Vats, Copper Dye Boilers & Bamboo Spool Reeling Charkas\nname_ta: பித்தளைப் பசைநீக்கு அண்டாக்கள், செப்புச் சாயக் கொப்பரைகள் மற்றும் மூங்கில் கண்டு சுற்றும் சர்க்காக்கள்\nera: Medieval Era to Modern Era\nyear_start: 1000\nyear_end: 2026\nthinai: marutham\nsummary_en: Yarn-processing vessels and wheels of the Kanchipuram silk chain: 60 to 150 litre pithalai andaa brass degumming vats resisting soap-nut and soda-ash liquor with hanks turned on bamboo kol rods, riveted sembu kopparai copper dye boilers and vengalam bell-metal pots acting as Cu co-mordant, buried avuri thottil earthenware indigo vats, bamboo-spoked raatai reeling charkas with porcelain button guides, kandu-sutrum raatai pirn winding wheels, and street warping on paavu-kuchi pegs sized with rice-starch kanji.\nsummary_ta: பட்டு நூலின் செரிசின் பசை நீக்கக் கொதிக்கவைக்கும் பித்தளை அண்டாக்கள், சாயமிடும் செப்புக் கொப்பரைகள், வெண்கலப் பானைகள், அவுரித் தொட்டிகள், மூங்கில் ராட்டைச் சர்க்காக்கள், கண்டு சுற்றும் ராட்டை, தெருவில் பாவுக் குச்சிகளில் பாவு ஓட்டி கஞ்சி போடுதல்.\nsources:\n  - Central Silk Board: Handbook of Silk Technology\n  - Chingleput District Gazetteer\n  - Weavers' Service Centre, Kanchipuram: Pre-loom Process Notes\n---\n\n# Brass Water Degumming Vats, Copper Dye Boilers & Bamboo Spool Reeling Charkas\n\n### 1. Brass Degumming Vats (Pithalai Andaa)\n- Hanks of raw silk are boiled off in wide-mouthed **brass vats** (*pithalai andaa* / பித்தளை அண்டா, *thavalai*) of 60–150 litres, set on three-stone or brick hearths fired with tamarind and casuarina wood.\n- Brass (Cu–Zn ~70:30) was chosen because it **resists the alkaline soap-nut and soda-ash liquor** better than iron (which would rust-stain the silk) and gives even heat. The hanks hang on **smooth bamboo or teak rods** (*kol*) laid across the rim so they are turned rather than stirred, to avoid tangling (*sikku*).\n- The spent liquor—thick with dissolved sericin—was traditionally run off to irrigate plantain and coconut, a crude recovery of its nitrogen.\n\n### 2. Copper Dye Boilers (Sembu Saaya Kopparai)\n- Dyeing used **riveted or hammered copper boilers** (*sembu kopparai*) and smaller **bell-metal (vengalam)** pots. Copper's high thermal conductivity gives uniform dye-bath temperatures (typically 80–90 °C for natural dyes on silk; silk must not be dyed at a rolling boil).\n- Dyers know copper itself acts as a mild **co-mordant**: trace Cu²⁺ dulls and \"saddens\" some yellows and improves light-fastness of others. For bright alum reds a **tinned copper** or brass vessel was used; for **iron-saddened blacks** an earthen or iron pot was kept separate to avoid contaminating the coppers.\n- Indigo was never boiled: it was reduced in buried **earthenware indigo vats** (*avuri thottil*) by lime and jaggery fermentation at ambient temperature.\n\n### 3. Bamboo Spool Reeling Charkas\n- The **charka** (சர்க்கா) of the reeler is a large wooden or **bamboo-spoked swift** (*raatai*), 1–1.5 m across, turned by a crank or treadle; the reeling basin sits in front, with a **porcelain or glass button guide** and a **croisure** crossing frame.\n- For the weaver, yarn is rewound from hanks onto **bamboo spools and pirns** (*kandu*, *kuzhal*) on a small **spinning-wheel-type winding charka** (*kandu-sutrum raatai*); the pirns slip into the shuttle. Kanchipuram households keep a winding charka on the verandah, usually worked by women and children, feeding several looms.\n- The **warping** is done in the street: long bamboo **warping pegs** (*paavu-kuchi*) are driven at intervals of 10–20 m, and the warp is walked out and **sized** with **rice-starch kanji** brushed on with a coir-and-palm brush, then dried in the sun before beaming.\n"
  },
  {
    "slug": "place-kanchipuram-ancient-thondaimandalam-silk-weaving-and-zari-haven",
    "file": "place-kanchipuram-ancient-thondaimandalam-silk-weaving-and-zari-haven.md",
    "category": "place",
    "name_en": "Kanchipuram: Ancient Thondaimandalam Silk Weaving & Zari Haven",
    "name_ta": "காஞ்சிபுரம்: பண்டைய தொண்டைமண்டலப் பட்டு நெசவு மற்றும் ஜரிகைத் தலம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Kanchipuram (Kachi) on the Vegavathi near the Palar in Thondaimandalam, seat of Thondaiman Ilandiraiyan and Pallava capital: silk-weaving quarters of Pillaiyarpalayam, Ayyampettai, Sevilimedu and Thirupparuthikundram around the Kamakshi, Ekambareswarar and Varadaraja temples with loom pits in front rooms, dyers, zari dealers and naksha card-punchers in the same lanes, Krishnadevaraya-era expansion, the 2005 Geographical Indication for Kanchipuram silk, and the Kamakshi Amman and Murugan co-operative silk societies on Gandhi Road.",
    "summary_ta": "வேகவதி, பாலாறு கரையில் தொண்டைமண்டலத்தின் தலைநகரான காஞ்சிபுரம்; பிள்ளையார்பாளையம், அய்யம்பேட்டை, செவிலிமேடு, திருப்பருத்திக்குன்றம் ஆகிய நெசவுத் தெருக்கள்; காமாட்சி அம்மன், ஏகாம்பரேசுவரர், வரதராஜப் பெருமாள் கோயில்களைச் சுற்றிய பட்டுத் தொழில்; 2005 புவிசார் குறியீடு; காமாட்சி அம்மன், முருகன் பட்டு கூட்டுறவுச் சங்கங்கள்.",
    "sources": [
      "Chingleput District Gazetteer",
      "Geographical Indication Registry: Kanchipuram Silk (GI No. 6, 2005)",
      "Perumpanarruppadai (Kadiyalur Uruttirangannanar)"
    ],
    "content": "---\nslug: place-kanchipuram-ancient-thondaimandalam-silk-weaving-and-zari-haven\ncategory: place\nname_en: Kanchipuram: Ancient Thondaimandalam Silk Weaving & Zari Haven\nname_ta: காஞ்சிபுரம்: பண்டைய தொண்டைமண்டலப் பட்டு நெசவு மற்றும் ஜரிகைத் தலம்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: marutham\nsummary_en: Kanchipuram (Kachi) on the Vegavathi near the Palar in Thondaimandalam, seat of Thondaiman Ilandiraiyan and Pallava capital: silk-weaving quarters of Pillaiyarpalayam, Ayyampettai, Sevilimedu and Thirupparuthikundram around the Kamakshi, Ekambareswarar and Varadaraja temples with loom pits in front rooms, dyers, zari dealers and naksha card-punchers in the same lanes, Krishnadevaraya-era expansion, the 2005 Geographical Indication for Kanchipuram silk, and the Kamakshi Amman and Murugan co-operative silk societies on Gandhi Road.\nsummary_ta: வேகவதி, பாலாறு கரையில் தொண்டைமண்டலத்தின் தலைநகரான காஞ்சிபுரம்; பிள்ளையார்பாளையம், அய்யம்பேட்டை, செவிலிமேடு, திருப்பருத்திக்குன்றம் ஆகிய நெசவுத் தெருக்கள்; காமாட்சி அம்மன், ஏகாம்பரேசுவரர், வரதராஜப் பெருமாள் கோயில்களைச் சுற்றிய பட்டுத் தொழில்; 2005 புவிசார் குறியீடு; காமாட்சி அம்மன், முருகன் பட்டு கூட்டுறவுச் சங்கங்கள்.\nsources:\n  - Chingleput District Gazetteer\n  - Geographical Indication Registry: Kanchipuram Silk (GI No. 6, 2005)\n  - Perumpanarruppadai (Kadiyalur Uruttirangannanar)\n---\n\n# Kanchipuram: Ancient Thondaimandalam Silk Weaving & Zari Haven\n\n**Kanchipuram** (*Kachi*, *Kanchi*) lies on the **Vegavathi** river near its meeting with the **Palar**, ~70 km south-west of Chennai, at the heart of historic **Thondaimandalam** (தொண்டைமண்டலம்)—the land of the Tiraiyar chiefs in the Sangam age and the capital of the **Pallavas** (c. 4th–9th c. CE).\n\n### 1. Historical Layers\n- Sangam poetry knows Kachi as the seat of **Thondaiman Ilandiraiyan**, the patron of **Perumpanarruppadai**. Under the Pallavas it became a city of temples (Kailasanatha, Vaikuntha Perumal), of the **ghatika** college, and of Buddhist and Jain learning.\n- Chola and Vijayanagara rule made it a centre of temple economy. Kanchipuram tradition holds that weaving communities (Saliyar, and later Devanga and Pattunulkarar) settled near the great temples to supply **deity and festival silks**; Vijayanagara-era patronage under **Krishnadevaraya** (early 16th c.) is often credited with expanding silk weaving.\n\n### 2. Weaving Quarters\n- Weaving is concentrated in streets and suburbs around the **Kamakshi Amman**, **Ekambareswarar** and **Varadaraja Perumal** temples—**Pillaiyarpalayam**, **Ayyampettai**, **Sevilimedu**, **Thirupparuthikundram** (the old Jain quarter whose name recalls cotton, *paruthi*), **Ennaikaran** and **Periya Kanchipuram** streets. Many houses have a loom pit in the front room.\n- Supporting trades—**dyers**, **zari dealers**, **naksha** designers, **card-punchers**, **warpers** and **pirn winders**—cluster in the same lanes, forming a complete, walkable production district.\n\n### 3. The Kanchipuram Silk Sari\n- The Kanchipuram sari is defined by **pure mulberry silk** sourced largely from Karnataka, **pure zari**, **korvai** contrast borders and **petni** pallus, and temple motifs (*gopuram*, *rudraksham*, *mayil*, *annam*, *yaali*, *checks*).\n- **Kanchipuram Silk** received **Geographical Indication** protection in **2005**, among the first GI products registered in India; the GI requires production within the Kanchipuram area by registered weavers using specified silk and zari.\n\n### 4. Co-operatives and Markets\n- The weavers' co-operatives—among them the **Kamakshi Amman Silk Society**, **Murugan Silk Society** and **Arignar Anna Silk Society**—operate stores along Gandhi Road, alongside private master-weaver and trader showrooms. Wedding-season demand, especially for the *koorai pudavai* (bridal sari), sets the rhythm of the town's year.\n"
  },
  {
    "slug": "institution-salia-and-pattunulkarar-master-weaver-guilds-and-temple-pattu-endowment-trusts",
    "file": "institution-salia-and-pattunulkarar-master-weaver-guilds-and-temple-pattu-endowment-trusts.md",
    "category": "institution",
    "name_en": "Salia & Pattunulkarar Master-Weaver Guilds and Temple Pattu Endowment Trusts",
    "name_ta": "சாலியர் மற்றும் பட்டுநூல்காரர் முதன்மை நெசவாளர் சங்கங்கள், கோயில் பட்டு அறக்கட்டளைகள்",
    "era": "Medieval Era to Modern Era",
    "year_start": 800,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Corporate organisation of Tamil silk weavers: Saliyar or Pattusaliyar weaver communities in Chola saliya-teru streets settled by Rajaraja I near the Thanjavur temple, their street councils fixing wages and festival levies; Gujarati-origin Pattunulkarar Sourashtra silk weavers settled in Madurai, Kumbakonam and Paramakudi under Nayak patronage with Queen Mangammal's 1704 proclamation; mudalaali master-weaver putting-out with munpanam debt advances and Co-optex co-operatives; and temple pattu endowment trusts buying parivattam deity vestments with hereditary mirasu and mandagappadi rights.",
    "summary_ta": "சோழர் கல்வெட்டுகளில் சாலியத் தெருக்களில் குடியேற்றப்பட்ட சாலியர், பட்டுச்சாலியர் நெசவாளர்; நாயக்கர் காலத்தில் மதுரை, கும்பகோணம், பரமக்குடியில் குடியேறிய பட்டுநூல்காரர் சௌராஷ்டிரர்; ராணி மங்கம்மாளின் 1704 அறிவிப்பு; முதலாளி முன்பணம், கூட்டுறவுச் சங்கங்கள்; கோயில் தெய்வத்துக்குப் பரிவட்டப் பட்டு அளிக்கும் அறக்கட்டளைகளும் மிராசு உரிமைகளும்.",
    "sources": [
      "South Indian Inscriptions, Vol. II (Thanjavur Brihadisvara Temple)",
      "Edgar Thurston: Castes and Tribes of Southern India (1909)",
      "Madurai District Gazetteer"
    ],
    "content": "---\nslug: institution-salia-and-pattunulkarar-master-weaver-guilds-and-temple-pattu-endowment-trusts\ncategory: institution\nname_en: Salia & Pattunulkarar Master-Weaver Guilds and Temple Pattu Endowment Trusts\nname_ta: சாலியர் மற்றும் பட்டுநூல்காரர் முதன்மை நெசவாளர் சங்கங்கள், கோயில் பட்டு அறக்கட்டளைகள்\nera: Medieval Era to Modern Era\nyear_start: 800\nyear_end: 2026\nthinai: marutham\nsummary_en: Corporate organisation of Tamil silk weavers: Saliyar or Pattusaliyar weaver communities in Chola saliya-teru streets settled by Rajaraja I near the Thanjavur temple, their street councils fixing wages and festival levies; Gujarati-origin Pattunulkarar Sourashtra silk weavers settled in Madurai, Kumbakonam and Paramakudi under Nayak patronage with Queen Mangammal's 1704 proclamation; mudalaali master-weaver putting-out with munpanam debt advances and Co-optex co-operatives; and temple pattu endowment trusts buying parivattam deity vestments with hereditary mirasu and mandagappadi rights.\nsummary_ta: சோழர் கல்வெட்டுகளில் சாலியத் தெருக்களில் குடியேற்றப்பட்ட சாலியர், பட்டுச்சாலியர் நெசவாளர்; நாயக்கர் காலத்தில் மதுரை, கும்பகோணம், பரமக்குடியில் குடியேறிய பட்டுநூல்காரர் சௌராஷ்டிரர்; ராணி மங்கம்மாளின் 1704 அறிவிப்பு; முதலாளி முன்பணம், கூட்டுறவுச் சங்கங்கள்; கோயில் தெய்வத்துக்குப் பரிவட்டப் பட்டு அளிக்கும் அறக்கட்டளைகளும் மிராசு உரிமைகளும்.\nsources:\n  - South Indian Inscriptions, Vol. II (Thanjavur Brihadisvara Temple)\n  - Edgar Thurston: Castes and Tribes of Southern India (1909)\n  - Madurai District Gazetteer\n---\n\n# Salia & Pattunulkarar Master-Weaver Guilds and Temple Pattu Endowment Trusts\n\n### 1. The Saliyar (Salia, Pattusaliyar)\n- The **Saliyar** (சாலியர்)—also *Pattusaliyar* (\"silk Saliyar\") and *Saligar*—are among the oldest Tamil weaving communities named in inscriptions. Chola records mention **saliya-teru** (Saliya streets) attached to royal temples, and the **Thanjavur Brihadisvara** inscriptions of **Rajaraja I** settle weavers in streets near the temple.\n- Saliyar organised through **caste-assemblies** (*nagaram*-style street councils and regional *nattars*) that fixed wage rates, arbitrated disputes over yarn and looms, and collected levies for their temple festivals. The **Padmasaliyar** of the Telugu and Kannada country and the Tamil **Saliyar** share traditions and the goddess cult of **Chowdeshwari** or local Amman deities.\n\n### 2. The Pattunulkarar (Sourashtra Silk Weavers)\n- The **Pattunulkarar** (பட்டுநூல்காரர், \"silk-thread people\"), self-designated **Sourashtras**, are silk weavers of Gujarati origin who migrated south through Devagiri and Vijayanagara and settled in **Madurai, Thanjavur, Kumbakonam, Salem, Paramakudi** and Kanchipuram from the 16th–17th century under Nayak patronage, speaking the **Sourashtra** language.\n- A celebrated **1704 Madurai** dispute ended with a proclamation by **Queen Mangammal** recognising their claim to Brahmanical rites, a sign of their wealth and organisation. Their **sabhas** run schools, temples (e.g., Madurai's Sourashtra **Prasanna Venkatachalapathy** temple) and credit funds.\n\n### 3. Master Weavers and Co-operatives\n- The working unit is the **master weaver** (*mudalaali*, *periya nesavaalar*), who advances **silk, zari and designs** to loom households, pays **piece wages** (*kooli*) per sari and markets the finished goods—a putting-out system. Debt advances (*munpanam*) bind weavers to masters.\n- From the 1940s **weavers' co-operative societies** under the Madras (now Tamil Nadu) Handloom department and **Co-optex** (founded 1935) offered an alternative channel, supplying yarn at controlled rates and buying finished saris.\n\n### 4. Temple Pattu Endowment Trusts\n- Temples hold **pattu endowments**: lands or cash deposits given by kings, merchants and guilds whose income buys **silk vestments (parivattam, vastram)** for the deity on festival days, cloth for the *thiruvaabaranam* procession and **canopies (vidhaanam)**.\n- Weaver guilds hold the **hereditary right (mirasu)** to supply the deity's silk and to present it in procession—at Kanchipuram's Kamakshi and Varadaraja temples, the weaving streets offer *pattu* on fixed festival days, and weavers' *mandagappadi* (festival-day sponsorship) rights are jealously guarded.\n"
  },
  {
    "slug": "text-chola-and-pallava-epigraphs-on-pattudai-royal-silk-taxation-and-deity-vastra-grants",
    "file": "text-chola-and-pallava-epigraphs-on-pattudai-royal-silk-taxation-and-deity-vastra-grants.md",
    "category": "text",
    "name_en": "Chola & Pallava Epigraphs on Pattudai, Royal Silk Taxation and Deity Vastra Grants",
    "name_ta": "பட்டுடை, அரச பட்டு வரி மற்றும் தெய்வ வஸ்திர நிவந்தங்கள் பற்றிய சோழ, பல்லவக் கல்வெட்டுகள்",
    "era": "Medieval Era",
    "year_start": 600,
    "year_end": 1300,
    "thinai": "marutham",
    "summary_en": "Pallava and Chola inscriptions on the textile economy: Kasakudi and Tandantottam copper-plate immunities from loom, weaver and dyer dues in brahmadeya villages; Chola thari-irai loom tax, pattadai-nulaayam silk-yarn due and saaliya-thari Saliya loom levies assigned to temple festival budgets; Rajaraja I's Thanjavur Brihadisvara records of pattu, pattudai and parivattam deity vestments; and land or gold endowments buying a fixed number of vastram garments per year woven by named weaving streets.",
    "summary_ta": "பல்லவ செப்பேடுகளான காசாக்குடி, தண்டந்தோட்டம் பட்டயங்களில் தறி, நெசவாளர், சாயக்காரர் வரிவிலக்குகள்; சோழர் கல்வெட்டுகளில் தறியிறை, பட்டடை நூலாயம், சாலியத் தறி வரிகள் கோயில் விழாச் செலவுக்கு ஒதுக்கப்படுதல்; இராசராசனின் தஞ்சைப் பெருவுடையார் கோயில் கல்வெட்டுகளில் தெய்வத்துக்குப் பட்டு, பரிவட்டம், வஸ்திர நிவந்தங்கள்.",
    "sources": [
      "South Indian Inscriptions, Vol. II (Thanjavur Brihadisvara Temple)",
      "Kasakudi Plates of Nandivarman II Pallavamalla",
      "Tandantottam Plates of Nandivarman II",
      "Noboru Karashima: South Indian History and Society: Studies from Inscriptions"
    ],
    "content": "---\nslug: text-chola-and-pallava-epigraphs-on-pattudai-royal-silk-taxation-and-deity-vastra-grants\ncategory: text\nname_en: Chola & Pallava Epigraphs on Pattudai, Royal Silk Taxation and Deity Vastra Grants\nname_ta: பட்டுடை, அரச பட்டு வரி மற்றும் தெய்வ வஸ்திர நிவந்தங்கள் பற்றிய சோழ, பல்லவக் கல்வெட்டுகள்\nera: Medieval Era\nyear_start: 600\nyear_end: 1300\nthinai: marutham\nsummary_en: Pallava and Chola inscriptions on the textile economy: Kasakudi and Tandantottam copper-plate immunities from loom, weaver and dyer dues in brahmadeya villages; Chola thari-irai loom tax, pattadai-nulaayam silk-yarn due and saaliya-thari Saliya loom levies assigned to temple festival budgets; Rajaraja I's Thanjavur Brihadisvara records of pattu, pattudai and parivattam deity vestments; and land or gold endowments buying a fixed number of vastram garments per year woven by named weaving streets.\nsummary_ta: பல்லவ செப்பேடுகளான காசாக்குடி, தண்டந்தோட்டம் பட்டயங்களில் தறி, நெசவாளர், சாயக்காரர் வரிவிலக்குகள்; சோழர் கல்வெட்டுகளில் தறியிறை, பட்டடை நூலாயம், சாலியத் தறி வரிகள் கோயில் விழாச் செலவுக்கு ஒதுக்கப்படுதல்; இராசராசனின் தஞ்சைப் பெருவுடையார் கோயில் கல்வெட்டுகளில் தெய்வத்துக்குப் பட்டு, பரிவட்டம், வஸ்திர நிவந்தங்கள்.\nsources:\n  - South Indian Inscriptions, Vol. II (Thanjavur Brihadisvara Temple)\n  - Kasakudi Plates of Nandivarman II Pallavamalla\n  - Tandantottam Plates of Nandivarman II\n  - Noboru Karashima: South Indian History and Society: Studies from Inscriptions\n---\n\n# Chola & Pallava Epigraphs on Pattudai, Royal Silk Taxation and Deity Vastra Grants\n\nCopper plates and temple-wall inscriptions of the Pallava and Chola states form the documentary core for medieval Tamil textile history. They record **who wove**, **what was taxed**, and **what cloth the gods received**.\n\n### 1. Pallava Records\n- Pallava copper-plate charters (e.g., the **Kasakudi** and **Tandantottam** plates of the 8th century) list the immunities granted to *brahmadeya* villages: the donee is freed from a long series of royal dues, among which appear levies on **looms and weavers**, on **dyers**, and on cloth-making groups—showing that weaving was already a taxable craft under the Pallavas.\n- Kanchipuram temple inscriptions of the Pallava and later periods mention **saliyar** and cloth endowments for temple deities.\n\n### 2. Chola Taxation of Silk and Looms\n- Chola inscriptions record a family of textile dues:\n  - **thari-irai** (தறியிறை) — a **loom tax** levied per loom;\n  - **pattadai-nulaayam** (பட்டடை நூலாயம்) — a due on **silk / fine cloth and yarn**, read by epigraphists as a tax on weavers of silk cloth;\n  - **saaliya-thari** — looms of Saliya weavers specifically;\n  - dues on dyers (*saayakkaarar*) and on cloth shops.\n- Many grants assign these dues to temples, so the **loom tax of a weaving street flowed directly into a temple's festival budget**.\n\n### 3. Deity Vastra Grants\n- Temple inscriptions—most famously the **Thanjavur Brihadisvara** records of **Rajaraja I** (c. 1010 CE)—list the **pattu** (silk) vestments, **pattudai**, embroidered canopies and **parivattam** cloths gifted to the deity and processional images, with their weight and value.\n- Donors endow land or gold whose interest buys a fixed number of **vastram** (garments) per year for the god and goddess, often specified by colour and length; some grants require the cloth to be woven by the weavers of a named street. Merchant guilds such as the **Ainnurruvar** also made textile gifts.\n\n### 4. Reading the Epigraphs\n- The epigraphs show three structural facts: weaving was **fiscally visible** (taxed per loom), it was **embedded in temple economies** (taxes and gifts flowed to temples), and **silk was a ritual and royal luxury**—*pattudai* for kings and deities, cotton for most people. The Kanchipuram silk economy grew on this medieval base.\n"
  }
]

EDGES = [
  [
    "technology-kanchipuram-korvai-interlocked-weft-three-shuttle-pit-loom-weaving-technology",
    "utilizes_artifact",
    "artifact-traditional-kanchipuram-heavy-wooden-pit-looms-flying-shuttles-and-jacquard-adavu-cards",
    "material_culture",
    "Medieval Era to Modern Era",
    "Korvai three-shuttle weaving runs on the kuzhi-thari pit loom with a jacquard reading adavu cards",
    "Weavers' Service Centre, Kanchipuram"
  ],
  [
    "technology-kanchipuram-korvai-interlocked-weft-three-shuttle-pit-loom-weaving-technology",
    "manifested_at",
    "place-kanchipuram-ancient-thondaimandalam-silk-weaving-and-zari-haven",
    "material_culture",
    "Medieval Era to Modern Era",
    "Korvai contrast-border saris are the signature product of Kanchipuram weaving streets",
    "GI Registry: Kanchipuram Silk"
  ],
  [
    "technology-kanchipuram-korvai-interlocked-weft-three-shuttle-pit-loom-weaving-technology",
    "applies_concept",
    "concept-ancient-tamil-pure-silver-and-gold-wire-drawing-and-silk-core-zari-metallurgy",
    "material_culture",
    "Medieval Era to Modern Era",
    "Zari extra-weft is inserted only within korvai borders and pallus",
    "Co-optex Pure Zari Specifications"
  ],
  [
    "technology-mulberry-silkworm-degumming-charka-filament-reeling-and-natural-mordant-dyeing-technology",
    "applies_concept",
    "concept-silk-fibroin-and-sericin-protein-crystallography-and-tensile-strength-biochemistry",
    "material_culture",
    "Modern Era",
    "Alkaline degumming removes serine-rich sericin and exposes beta-sheet fibroin",
    "Central Silk Board Handbook"
  ],
  [
    "technology-mulberry-silkworm-degumming-charka-filament-reeling-and-natural-mordant-dyeing-technology",
    "utilizes_artifact",
    "artifact-brass-water-degumming-vats-copper-dye-boilers-and-bamboo-spool-reeling-charkas",
    "material_culture",
    "Medieval Era to Modern Era",
    "Brass andaa vats, copper dye boilers and bamboo charkas carry out degumming, dyeing and reeling",
    "Central Silk Board Handbook"
  ],
  [
    "technology-kanchipuram-korvai-interlocked-weft-three-shuttle-pit-loom-weaving-technology",
    "derives_from",
    "technology-mulberry-silkworm-degumming-charka-filament-reeling-and-natural-mordant-dyeing-technology",
    "material_culture",
    "Medieval Era to Modern Era",
    "Korvai warps and wefts are degummed, dyed and wound mulberry silk",
    "Weavers' Service Centre, Kanchipuram"
  ],
  [
    "concept-sangam-sirupanarruppadai-and-maduraikkanji-descriptions-of-fine-gauze-kalingam-and-pattu",
    "documented_in",
    "text-chola-and-pallava-epigraphs-on-pattudai-royal-silk-taxation-and-deity-vastra-grants",
    "material_culture",
    "Sangam Era to Medieval Era",
    "Sangam pattudai and kalingam vocabulary continues in Chola pattudai and vastra records",
    "South Indian Inscriptions Vol. II"
  ],
  [
    "institution-salia-and-pattunulkarar-master-weaver-guilds-and-temple-pattu-endowment-trusts",
    "governs_place",
    "place-kanchipuram-ancient-thondaimandalam-silk-weaving-and-zari-haven",
    "material_culture",
    "Medieval Era to Modern Era",
    "Weaver communities and co-operatives organise the Kanchipuram silk streets",
    "Chingleput District Gazetteer"
  ],
  [
    "institution-salia-and-pattunulkarar-master-weaver-guilds-and-temple-pattu-endowment-trusts",
    "documented_in",
    "text-chola-and-pallava-epigraphs-on-pattudai-royal-silk-taxation-and-deity-vastra-grants",
    "material_culture",
    "Medieval Era",
    "Chola inscriptions record saliya-teru settlements, saaliya-thari loom dues and deity vastra endowments",
    "South Indian Inscriptions Vol. II"
  ],
  [
    "institution-salia-and-pattunulkarar-master-weaver-guilds-and-temple-pattu-endowment-trusts",
    "organizes_practice",
    "technology-kanchipuram-korvai-interlocked-weft-three-shuttle-pit-loom-weaving-technology",
    "material_culture",
    "Medieval Era to Modern Era",
    "Master weavers advance silk, zari and adavu designs to korvai loom households",
    "Census of India 1961 Monograph"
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
