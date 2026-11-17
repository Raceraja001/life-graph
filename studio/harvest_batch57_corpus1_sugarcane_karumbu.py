#!/usr/bin/env python3
"""
Harvester: Batch 57 - Ancient Tamil Sugarcane (Karumbu) & Jaggery (Vellam) Technology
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
    "slug": "technology-karumbu-wooden-mortar-roller-crushing-and-juice-extraction-technology",
    "file": "technology-karumbu-wooden-mortar-roller-crushing-and-juice-extraction-technology.md",
    "category": "technology",
    "name_en": "Karumbu Wooden Mortar-Roller Crushing & Juice Extraction Technology",
    "name_ta": "கரும்பு மர உரல்-உருளை ஆலை நசுக்கல் மற்றும் சாறு பிழிதல் தொழில்நுட்பம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Karumbu sugarcane juice extraction using the Tamil wooden mortar-pestle rotary crusher (ural-ulakkai aalai): a hollowed tamarind or iluppai hardwood mortar sunk in the ground with a tilted gyratory pestle-roller turned by a bullock-drawn sweep beam (eruthu-kol), billet feeding by the aalai-kaaran, juice drained through a basal spout into a buried sump pot, 45 to 60 percent juice extraction by repeated re-pressing and primitive imbibition of the bagasse, 16 to 20 degrees Brix raw juice, and sun-dried bagasse (sakkai) recycled as furnace fuel.",
    "summary_ta": "தரையில் புதைக்கப்பட்ட புளி அல்லது இலுப்பை மர உரலில் சாய்வாக நிற்கும் ஆலை உலக்கையை எருது கோல் மூலம் மாடுகள் சுழற்றி கரும்புத் துண்டுகளை நசுக்கி சாறு பிழியும் பண்டைய தமிழ் ஆலை முறை; அடிக்குழாய் வழியே சாறு பானைக்குச் செல்லுதல், சக்கையை மீண்டும் பிழிதல், உலர்ந்த சக்கையை அடுப்பு எரிபொருளாகப் பயன்படுத்துதல்.",
    "sources": [
      "Perumpanarruppadai (Kadiyalur Uruttirangannanar)",
      "Purananuru 99 and 392 (Avvaiyar)",
      "Indian Institute of Sugarcane Research: Traditional Jaggery Manufacture Bulletins"
    ],
    "content": "---\nslug: technology-karumbu-wooden-mortar-roller-crushing-and-juice-extraction-technology\ncategory: technology\nname_en: Karumbu Wooden Mortar-Roller Crushing & Juice Extraction Technology\nname_ta: கரும்பு மர உரல்-உருளை ஆலை நசுக்கல் மற்றும் சாறு பிழிதல் தொழில்நுட்பம்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: marutham\nsummary_en: Karumbu sugarcane juice extraction using the Tamil wooden mortar-pestle rotary crusher (ural-ulakkai aalai): a hollowed tamarind or iluppai hardwood mortar sunk in the ground with a tilted gyratory pestle-roller turned by a bullock-drawn sweep beam (eruthu-kol), billet feeding by the aalai-kaaran, juice drained through a basal spout into a buried sump pot, 45 to 60 percent juice extraction by repeated re-pressing and primitive imbibition of the bagasse, 16 to 20 degrees Brix raw juice, and sun-dried bagasse (sakkai) recycled as furnace fuel.\nsummary_ta: தரையில் புதைக்கப்பட்ட புளி அல்லது இலுப்பை மர உரலில் சாய்வாக நிற்கும் ஆலை உலக்கையை எருது கோல் மூலம் மாடுகள் சுழற்றி கரும்புத் துண்டுகளை நசுக்கி சாறு பிழியும் பண்டைய தமிழ் ஆலை முறை; அடிக்குழாய் வழியே சாறு பானைக்குச் செல்லுதல், சக்கையை மீண்டும் பிழிதல், உலர்ந்த சக்கையை அடுப்பு எரிபொருளாகப் பயன்படுத்துதல்.\nsources:\n  - Perumpanarruppadai (Kadiyalur Uruttirangannanar)\n  - Purananuru 99 and 392 (Avvaiyar)\n  - Indian Institute of Sugarcane Research: Traditional Jaggery Manufacture Bulletins\n---\n\n# Karumbu Wooden Mortar-Roller Crushing & Juice Extraction Technology\n\nThe extraction of juice (*saaru* / சாறு, poetically *theem-pizhi* / தீம்பிழி, \"the sweet squeezing\") from sugarcane (**Saccharum officinarum**, Tamil: **கரும்பு / Karumbu**) was the first and most energy-intensive unit operation of the Tamil jaggery economy. The Sangam poets heard it before they saw it: the *karumbin enthiram* (கரும்பின் எந்திரம், \"the sugarcane machine\") groaned so loudly in the Marutham fields that *Perumpanarruppadai* compares its cry to trumpeting elephants.\n\n### 1. The Ural-Ulakkai (Mortar-Pestle) Rotary Crusher\n- The archetypal Tamil mill (*aalai* / ஆலை) is a **rotary mortar-and-pestle crusher**: a deep mortar (*ural* / உரல்) hollowed from a single bole of hardwood (tamarind, *iluppai* / Madhuca longifolia, or *vaagai* / Albizia lebbeck), or later cut from granite, sunk into the ground to half its height.\n- A massive tapered wooden pestle-roller (*aalai-ulakkai* / ஆலை உலக்கை, 3–4 m long) stands inside the mortar, inclined so that its lower end grinds against the conical mortar wall in an eccentric, gyratory path.\n- A horizontal **sweep beam** (*eruthu-kol* / எருது கோல்) is lashed to the pestle head and to a weighted sliding saddle that rides the mortar rim; one or two yoked bullocks walk a 6–8 m circle, so the pestle simultaneously rotates and rolls, shearing and compressing the cane between wood and wall.\n- The operator seated on the beam (*aalai-kaaran*) feeds 15–20 cm cane billets (*karumbu-thundu*) into the annular gap and ballasts the beam with his own body weight to raise the normal (crushing) force.\n\n### 2. Juice Path & Sump Design\n- Expressed juice percolates through the crushed fibre bed and drains via a bored channel in the mortar base into a spout (*kaal-vaai* / கால்வாய்) discharging into a buried earthen sump pot (*saaru-kuzhi-paanai*).\n- A coarse mat of woven palmyra midrib or a cloth strainer retains fibre fragments (*sakkai* / சக்கை); the sump is skimmed and emptied every half-hour because raw juice begins **acid inversion and microbial fermentation** (Leuconostoc dextran slime) within 30–60 minutes at tropical temperatures.\n\n### 3. Extraction Efficiency & Multiple Pressing\n- A single pass of a wooden mortar-pestle mill recovers only ~45–55% of the juice present in cane (juice extraction on cane weight); experienced crews re-feed the bagasse two or three times, wetting it with a little first-press juice (**primitive imbibition**) to dissolve sucrose trapped in ruptured parenchyma cells, lifting extraction to ~60%.\n- Fresh juice typically reads **16–20 °Brix** with **pH 5.0–5.5**; the sweetness was judged in practice by thumb-and-finger stickiness and by taste.\n- Cane is crushed within 12–24 hours of harvest because post-harvest staling activates endogenous **invertase**, lowering recoverable sucrose.\n\n### 4. Bagasse (Sakkai) as Furnace Fuel\n- The spent fibre (*karumbu-sakkai* / கரும்புச் சக்கை, bagasse) is spread in the sun on threshing floors (*kalam*), turned daily, and dried to below 15% moisture. It is then fed into the tunnel furnace beneath the boiling pans, closing the energy loop of the *aalai-kottil* (mill-shed): the cane supplies the fuel that boils its own juice.\n\n### 5. Transition to Roller Mills\n- From the late medieval period vertical two- and three-roller mills (*urulai aalai*) carved from hardwood or granite, and from the nineteenth century cast-iron \"Beheea\" type three-roller mills, superseded the mortar-pestle crusher, raising extraction to 65–70%. The Tamil vocabulary—*aalai*, *sakkai*, *saaru*—survived unchanged.\n"
  },
  {
    "slug": "technology-vellam-alkaline-lime-clarification-multi-stage-pan-boiling-and-mold-casting-technology",
    "file": "technology-vellam-alkaline-lime-clarification-multi-stage-pan-boiling-and-mold-casting-technology.md",
    "category": "technology",
    "name_en": "Vellam Alkaline Lime Clarification, Multi-Stage Pan Boiling & Mold Casting Technology",
    "name_ta": "வெல்லம் சுண்ணாம்புத் தெளிவாக்கல், பல்நிலைக் கொப்பரைக் காய்ச்சல் மற்றும் அச்சு வார்ப்புத் தொழில்நுட்பம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Vellam (achu-vellam and urundai-vellam) jaggery making: alkaline milk-of-lime Ca(OH)2 sunnambu-neer clarification of raw juice from pH 5 to 6.2 precipitating tricalcium phosphate flocs, vendai okra and deola bark mucilage scum flotation (azhukku skimming), a three-pan cascade of muthal, idai and kadai kopparai over a bagasse-fired tunnel furnace, striking the syrup (paagu) at 116 to 120 degrees Celsius and 90 degrees Brix judged by the cold-water thread test, paddle cooling in the aaru-thottil trough, and casting into wooden or terracotta achu molds.",
    "summary_ta": "கரும்புச் சாற்றில் சுண்ணாம்பு நீர் சேர்த்து அமிலத்தன்மையைக் குறைத்து, வெண்டைக் கோழை கொண்டு அழுக்கை மிதக்கச் செய்து நீக்கி, முதல், இடை, கடைக் கொப்பரைகள் எனும் மூன்று கொப்பரைத் தொடரில் பாகு பதம் வரை காய்ச்சி, ஆற்றுத் தொட்டியில் துடுப்பால் கிளறி அச்சுகளில் ஊற்றி அச்சு வெல்லம், உருண்டை வெல்லம் தயாரிக்கும் தொழில்நுட்பம்.",
    "sources": [
      "Perumpanarruppadai (Kadiyalur Uruttirangannanar)",
      "Indian Institute of Sugarcane Research: Jaggery Clarification Manuals",
      "Coimbatore Sugarcane Breeding Institute Records"
    ],
    "content": "---\nslug: technology-vellam-alkaline-lime-clarification-multi-stage-pan-boiling-and-mold-casting-technology\ncategory: technology\nname_en: Vellam Alkaline Lime Clarification, Multi-Stage Pan Boiling & Mold Casting Technology\nname_ta: வெல்லம் சுண்ணாம்புத் தெளிவாக்கல், பல்நிலைக் கொப்பரைக் காய்ச்சல் மற்றும் அச்சு வார்ப்புத் தொழில்நுட்பம்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: marutham\nsummary_en: Vellam (achu-vellam and urundai-vellam) jaggery making: alkaline milk-of-lime Ca(OH)2 sunnambu-neer clarification of raw juice from pH 5 to 6.2 precipitating tricalcium phosphate flocs, vendai okra and deola bark mucilage scum flotation (azhukku skimming), a three-pan cascade of muthal, idai and kadai kopparai over a bagasse-fired tunnel furnace, striking the syrup (paagu) at 116 to 120 degrees Celsius and 90 degrees Brix judged by the cold-water thread test, paddle cooling in the aaru-thottil trough, and casting into wooden or terracotta achu molds.\nsummary_ta: கரும்புச் சாற்றில் சுண்ணாம்பு நீர் சேர்த்து அமிலத்தன்மையைக் குறைத்து, வெண்டைக் கோழை கொண்டு அழுக்கை மிதக்கச் செய்து நீக்கி, முதல், இடை, கடைக் கொப்பரைகள் எனும் மூன்று கொப்பரைத் தொடரில் பாகு பதம் வரை காய்ச்சி, ஆற்றுத் தொட்டியில் துடுப்பால் கிளறி அச்சுகளில் ஊற்றி அச்சு வெல்லம், உருண்டை வெல்லம் தயாரிக்கும் தொழில்நுட்பம்.\nsources:\n  - Perumpanarruppadai (Kadiyalur Uruttirangannanar)\n  - Indian Institute of Sugarcane Research: Jaggery Clarification Manuals\n  - Coimbatore Sugarcane Breeding Institute Records\n---\n\n# Vellam Alkaline Lime Clarification, Multi-Stage Pan Boiling & Mold Casting Technology\n\nJaggery (**வெல்லம் / Vellam**; also *karuppukkatti*, *sarkkarai-katti*, and mould-cast *achu-vellam* / அச்சு வெல்லம்) is a **non-centrifugal sugar**: the whole clarified cane juice is concentrated by open-pan evaporation and solidified, retaining its molasses, minerals and reducing sugars instead of separating crystals from mother liquor.\n\n### 1. Alkaline Lime Clarification (Sunnambu Theliviththal)\n- Raw juice (pH 5.0–5.5) is strained into the first pan and dosed with milk of lime—slaked **calcium hydroxide, Ca(OH)₂** (*sunnambu-neer* / சுண்ணாம்பு நீர்), prepared by slaking burnt shell or kankar lime—at roughly 0.5–1.0 g per litre, raising pH to **6.0–6.4**.\n- Liming neutralises organic acids (aconitic, malic), arrests **acid-catalysed sucrose inversion**, and precipitates **tricalcium phosphate** flocs that sweep up colloids, waxes, proteins and bagacillo.\n- Vegetable clarificants are added at 60–70 °C: mucilage of *vendai* (okra, Abelmoschus esculentus) stems, *deola* (Hibiscus ficulneus) bark, or *punnai* / castor seed extract. The mucilage polysaccharides bridge the flocs into a buoyant scum (*azhukku* / அழுக்கு, \"the dirt\") that rises as the juice approaches boiling.\n- Overliming (pH > 7) is avoided: alkaline degradation of glucose and fructose darkens the jaggery and makes it soft and hygroscopic.\n\n### 2. Multi-Stage Pan Boiling (Kopparai Thodar)\n- The boiling house (*aalai-kottil*) uses a **three-pan cascade** set over a single tunnel furnace (*neenda-aduppu*) fired with bagasse from the far end:\n  - **Muthal kopparai (first pan, over the chimney end, coolest)** — juice is limed, heated to 85–90 °C and skimmed repeatedly with perforated ladles.\n  - **Idai kopparai (middle pan)** — clarified juice is transferred and brought to a rolling boil; concentration rises from ~18 to ~60 °Brix.\n  - **Kadai kopparai (finishing pan, over the firebox, hottest)** — syrup (*paagu* / பாகு) is concentrated to the **striking point** of **116–120 °C**, ~88–92 °Brix.\n- The striker (*paagu-paarppavar*) tests the strike by dropping syrup into cold water: if it forms a brittle thread that snaps (*kambi-paagu* → *urundai-paagu* stage), the pan is struck. A spoonful of castor or groundnut oil is dropped on the boiling mass to break foam.\n- Each batch of 200–250 litres of juice takes 2.5–3 hours and yields ~10–12% jaggery on cane.\n\n### 3. Cooling, Kneading & Mold Casting (Achu Varppu)\n- The struck syrup is ladled into a shallow wooden or masonry cooling trough (*aaru-thottil*) and worked with wooden paddles to induce **micro-crystallisation** and expel steam; this turns the glassy mass opaque and golden.\n- While still plastic (~80–90 °C), it is cast into:\n  - **Achu molds** — wooden or terracotta cones, cups and bricks pre-dusted with ash or wetted with water, producing *achu-vellam* cones of 0.5–1 kg;\n  - **Urundai balls** — hand-rolled spheres (*urundai-vellam*) of 0.25–2 kg, the signature of Kongu and Kaveri belts;\n  - **Bucket/kalasam blocks** of 10–20 kg for wholesale.\n- Blocks are dried 24–48 hours on bamboo mats, then packed in palmyra-leaf or bamboo baskets.\n"
  },
  {
    "slug": "concept-sucrose-crystallization-inversion-prevention-and-jaggery-caramelization-biochemistry",
    "file": "concept-sucrose-crystallization-inversion-prevention-and-jaggery-caramelization-biochemistry.md",
    "category": "concept",
    "name_en": "Sucrose Crystallization, Inversion Prevention & Jaggery Caramelization Biochemistry",
    "name_ta": "சுக்ரோஸ் படிகமாக்கல், தலைகீழ்மாற்றத் தடுப்பு மற்றும் வெல்லக் கேரமல் உயிர்வேதியியல்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Biochemistry of jaggery boiling: acid- and invertase-catalysed sucrose inversion to glucose and fructose and its prevention by fast crushing and calcium hydroxide pH control; Maillard browning through N-glycosylamine, Amadori rearrangement, Heyns products and Strecker degradation into melanoidin pigments; amine-free caramelization yielding 5-hydroxymethylfurfural (HMF), caramelan and maltol from scorched pan films; and supersaturated sucrose microcrystal nucleation that sets vellam hard when the sucrose to reducing-sugar ratio exceeds six to one.",
    "summary_ta": "கரும்புச் சாற்றில் அமிலம் மற்றும் இன்வெர்டேஸ் நொதியால் சுக்ரோஸ் குளுக்கோஸ், ஃப்ரக்டோஸாக மாறுவதைச் சுண்ணாம்பு மூலம் தடுத்தல், மெயிலார்ட் வினையில் அமடோரி மறுசீரமைப்பு வழியாக மெலனாய்டின் பழுப்பு நிறமிகள் உருவாதல், கருகுதலால் ஹெச்.எம்.எஃப் உருவாதல் மற்றும் மிகைநிறைவுப் பாகில் நுண்படிகங்கள் உருவாகி வெல்லம் இறுகும் உயிர்வேதியியல்.",
    "sources": [
      "Purananuru 392 (Avvaiyar)",
      "Journal of Food Science and Technology: Non-Centrifugal Sugar Chemistry",
      "Indian Institute of Sugarcane Research: Jaggery Quality Standards"
    ],
    "content": "---\nslug: concept-sucrose-crystallization-inversion-prevention-and-jaggery-caramelization-biochemistry\ncategory: concept\nname_en: Sucrose Crystallization, Inversion Prevention & Jaggery Caramelization Biochemistry\nname_ta: சுக்ரோஸ் படிகமாக்கல், தலைகீழ்மாற்றத் தடுப்பு மற்றும் வெல்லக் கேரமல் உயிர்வேதியியல்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: marutham\nsummary_en: Biochemistry of jaggery boiling: acid- and invertase-catalysed sucrose inversion to glucose and fructose and its prevention by fast crushing and calcium hydroxide pH control; Maillard browning through N-glycosylamine, Amadori rearrangement, Heyns products and Strecker degradation into melanoidin pigments; amine-free caramelization yielding 5-hydroxymethylfurfural (HMF), caramelan and maltol from scorched pan films; and supersaturated sucrose microcrystal nucleation that sets vellam hard when the sucrose to reducing-sugar ratio exceeds six to one.\nsummary_ta: கரும்புச் சாற்றில் அமிலம் மற்றும் இன்வெர்டேஸ் நொதியால் சுக்ரோஸ் குளுக்கோஸ், ஃப்ரக்டோஸாக மாறுவதைச் சுண்ணாம்பு மூலம் தடுத்தல், மெயிலார்ட் வினையில் அமடோரி மறுசீரமைப்பு வழியாக மெலனாய்டின் பழுப்பு நிறமிகள் உருவாதல், கருகுதலால் ஹெச்.எம்.எஃப் உருவாதல் மற்றும் மிகைநிறைவுப் பாகில் நுண்படிகங்கள் உருவாகி வெல்லம் இறுகும் உயிர்வேதியியல்.\nsources:\n  - Purananuru 392 (Avvaiyar)\n  - Journal of Food Science and Technology: Non-Centrifugal Sugar Chemistry\n  - Indian Institute of Sugarcane Research: Jaggery Quality Standards\n---\n\n# Sucrose Crystallization, Inversion Prevention & Jaggery Caramelization Biochemistry\n\nThe colour, hardness, keeping quality and flavour of Tamil *vellam* are governed by four competing reactions inside the boiling pan: **sucrose inversion**, **Maillard browning**, **caramelization**, and **supersaturated crystallization**. The empirical rules of the *paagu-paarppavar* (syrup master) are, in modern terms, kinetic controls on these reactions.\n\n### 1. Sucrose Inversion (Thalaikeezh Maatram)\n- Sucrose (C₁₂H₂₂O₁₁, a non-reducing α-D-glucopyranosyl-β-D-fructofuranoside) hydrolyses to an equimolar mixture of **glucose and fructose** (\"invert sugar\"):\n  C₁₂H₂₂O₁₁ + H₂O → C₆H₁₂O₆ (glucose) + C₆H₁₂O₆ (fructose)\n- The reaction is **specific-acid catalysed** (rate ∝ [H⁺]) and strongly temperature dependent (activation energy ~108 kJ/mol): at pH 5.0 and 100 °C, measurable inversion occurs within minutes. It is also catalysed enzymatically by cane **invertase** (β-fructofuranosidase), active in stale cut cane and standing juice.\n- Invert sugar is hygroscopic and does not crystallize readily; high-invert jaggery \"sweats\" (*neer-vidum vellam*), turns sticky and moulds during the north-east monsoon.\n- **Inversion prevention**: (1) crush cane within 24 hours of cutting; (2) boil juice immediately; (3) raise pH to 6.0–6.4 with **calcium hydroxide**; (4) keep residence time at high temperature short through rapid multi-pan boiling.\n\n### 2. Maillard Reaction Browning\n- The reducing sugars (glucose, fructose—typically 5–15% of jaggery) condense with free amino acids (asparagine, aspartic acid, glutamine) of cane juice: carbonyl–amine condensation → **N-glycosylamine** → **Amadori rearrangement** (fructosamines) or **Heyns products** from fructose → dicarbonyl fragmentation → **Strecker degradation** (pyrazines, Strecker aldehydes) → polymeric brown **melanoidins**.\n- Maillard rate rises steeply with pH above 7 and with temperature; this is why overliming produces dark, bitter *karuppu-vellam*, while correctly limed juice yields golden *ponnirak-vellam*.\n- Melanoidins and phenolic co-pigments are antioxidants and contribute the \"roasted, malty\" notes of good jaggery.\n\n### 3. Caramelization\n- Distinct from Maillard, caramelization is the **amine-free thermal dehydration** of sugars. Fructose caramelizes from ~110 °C, sucrose from ~160 °C. In the finishing pan, local film temperatures on the iron surface exceed 150 °C, generating **5-hydroxymethylfurfural (HMF)**, **caramelan, caramelen and caramelin** polymers, furanones and maltol.\n- Scorching (*adippidiththal*) produces bitter, high-HMF jaggery; constant stirring and oil-dropping limit wall overheating.\n\n### 4. Supersaturation & Crystallization Upon Striking\n- At the strike (116–120 °C, ~90 °Brix) the syrup is **supersaturated** with sucrose relative to its solubility at room temperature. Paddle working in the cooling trough supplies shear-induced **secondary nucleation**, producing a dense mass of microcrystals in an amorphous glassy matrix of invert sugar and molasses.\n- The ratio of sucrose to reducing sugars (ideally > 6:1) determines whether the block sets hard and dry (*kal-vellam*) or remains plastic. Inversion control is thus directly crystallization control.\n- *Kalkandu* (sugar candy) and *sarkkarai* (free-flowing sugar) are produced from the same syrup by slow crystallization on threads or by draining molasses through perforated pots.\n"
  },
  {
    "slug": "concept-sangam-karumbu-agroforestry-adhigaman-ancestral-introduction-and-riparian-irrigation",
    "file": "concept-sangam-karumbu-agroforestry-adhigaman-ancestral-introduction-and-riparian-irrigation.md",
    "category": "concept",
    "name_en": "Sangam Karumbu Agroforestry, Adhigaman Ancestral Introduction & Riparian Irrigation",
    "name_ta": "சங்ககாலக் கரும்பு வேளாண்காடியல், அதியமான் முன்னோர் கரும்பு அறிமுகம் மற்றும் ஆற்றங்கரைப் பாசனம்",
    "era": "Sangam Era",
    "year_start": -300,
    "year_end": 300,
    "thinai": "marutham",
    "summary_en": "Sangam agronomy of karumbu: Purananuru 99 and 392 credit the Adhiyar lineage of Adhigaman Nedumaan Anji of Thagadur with bringing the hard-to-obtain noble sugarcane, distinct from wild naanal reed cane; cultivation on Kaveri and Thenpennai riverine alluvium through anicut-fed kaal and vaaykkal channels, eri tank thoombu sluices, ridge-and-furrow paaththi beds, erram well-sweeps and kamalai bullock buckets; three-budded karanai sett propagation, ratoon stubble crops, and a cane–paddy–banana–coconut agroforestry mosaic.",
    "summary_ta": "அதியமான் நெடுமான் அஞ்சியின் முன்னோர் அரும்பெறல் கரும்பை இவண் தந்ததாகப் புறநானூறு 99, 392 கூறும் மரபு; காவிரி, தென்பெண்ணை ஆற்றங்கரை வண்டல் நிலங்களில் வாய்க்கால், ஏரி தூம்பு, பாத்தி, ஏற்றம், கமலை வழிப் பாசனம், கரணை நடவு, கட்டைக் கரும்பு மறுதாம்பு மற்றும் வாழை, தென்னையுடன் இணைந்த வேளாண்காடியல்.",
    "sources": [
      "Purananuru 99 (Avvaiyar)",
      "Purananuru 392 (Avvaiyar)",
      "Ainkurunuru (Marutham decad)"
    ],
    "content": "---\nslug: concept-sangam-karumbu-agroforestry-adhigaman-ancestral-introduction-and-riparian-irrigation\ncategory: concept\nname_en: Sangam Karumbu Agroforestry, Adhigaman Ancestral Introduction & Riparian Irrigation\nname_ta: சங்ககாலக் கரும்பு வேளாண்காடியல், அதியமான் முன்னோர் கரும்பு அறிமுகம் மற்றும் ஆற்றங்கரைப் பாசனம்\nera: Sangam Era\nyear_start: -300\nyear_end: 300\nthinai: marutham\nsummary_en: Sangam agronomy of karumbu: Purananuru 99 and 392 credit the Adhiyar lineage of Adhigaman Nedumaan Anji of Thagadur with bringing the hard-to-obtain noble sugarcane, distinct from wild naanal reed cane; cultivation on Kaveri and Thenpennai riverine alluvium through anicut-fed kaal and vaaykkal channels, eri tank thoombu sluices, ridge-and-furrow paaththi beds, erram well-sweeps and kamalai bullock buckets; three-budded karanai sett propagation, ratoon stubble crops, and a cane–paddy–banana–coconut agroforestry mosaic.\nsummary_ta: அதியமான் நெடுமான் அஞ்சியின் முன்னோர் அரும்பெறல் கரும்பை இவண் தந்ததாகப் புறநானூறு 99, 392 கூறும் மரபு; காவிரி, தென்பெண்ணை ஆற்றங்கரை வண்டல் நிலங்களில் வாய்க்கால், ஏரி தூம்பு, பாத்தி, ஏற்றம், கமலை வழிப் பாசனம், கரணை நடவு, கட்டைக் கரும்பு மறுதாம்பு மற்றும் வாழை, தென்னையுடன் இணைந்த வேளாண்காடியல்.\nsources:\n  - Purananuru 99 (Avvaiyar)\n  - Purananuru 392 (Avvaiyar)\n  - Ainkurunuru (Marutham decad)\n---\n\n# Sangam Karumbu Agroforestry, Adhigaman Ancestral Introduction & Riparian Irrigation\n\n### 1. The Ancestral Introduction Tradition\n- **Purananuru 99** (Avvaiyar, to Adhigaman Nedumaan Anji of Thagadur) praises the king's lineage as the one that \"worshipped the immortals, offered oblations into the fire, and brought hither the sugarcane, so hard to obtain\" (*அமரர்ப் பேணியும் ஆவுதி அருத்தியும் அரும்பெறல் மரபின் கரும்பு இவண் தந்தும்*).\n- **Purananuru 392** repeats the claim of the Adhiyar house as the bringers of cane from a distant land, and medieval commentators (Naccinarkkiniyar) gloss the tradition as an introduction of superior cane from beyond the seas or from the celestial realm.\n- Agronomically, the tradition records the **introduction of thick, juicy \"noble\" canes** (*Saccharum officinarum*) into a Tamil landscape already familiar with thin, fibrous wild canes (*naanal* / *Saccharum spontaneum*, *kaasa*). The Adhigaman territory—Thagadur (Dharmapuri) on the Thenpennai and Kaveri watersheds—was a natural nursery for cane moving south from the Deccan.\n\n### 2. Riparian Irrigation Hydraulics\n- Cane is a 10–14 month, high-water crop (1,800–2,500 mm effective water). Sangam *marutham* cane was therefore planted on **riverine alluvium** (*vandal*) along the Kaveri, Thenpennai, Vaigai and Tamiraparani, watered through:\n  - **Anicut-fed channels** (*kaal* / கால், *vaaykkal* / வாய்க்கால்) diverting river flow by brushwood and stone weirs;\n  - **Eri tank systems** with sluices (*kumizhi*, *thoombu* / தூம்பு) releasing stored monsoon water in the dry months;\n  - **Ridge-and-furrow plots** (*paaththi* / பாத்தி) with furrow irrigation every 7–10 days—*Ainkurunuru* speaks of cane growing in *paaththi* beds.\n- Lifting devices (*erram* / ஏற்றம், counterpoise well-sweeps; *kamalai* leather buckets drawn by bullocks) supplemented gravity flow on terraces above the river.\n\n### 3. Agroforestry & Field Ecology\n- Sangam cane fields formed a mosaic **agroforestry system**: cane plots bordered by coconut and areca, intercropped in the first months with pulses, and fringed by **banana** (*vaazhai*) and **mango** groves along channel banks.\n- Poets describe cane growing amid lotus and *neythal* ponds, its feathery white arrows (*karumbin poo*) bending over flooded rice—an **integrated cane–paddy–tank landscape** in which cane was rotated with rice to break pest cycles.\n- **Propagation** was vegetative: three-budded setts (*karanai* / கரணை) laid end-to-end in furrows; **ratoon** crops (*kattai-karumbu*) were taken from regenerating stubble for one or two years; dried leaf trash (*thogai*) was mulched or burned for ash.\n\n### 4. Cultural Embedding\n- The cane-mill (*aalai*) and its smoke defined the prosperous *marutham* town: Sangam *aatruppadai* guides direct bards to villages where \"the cane press cries out\" and travellers are fed jaggery and the scum (*kaḍi*) of the boiling pans.\n"
  },
  {
    "slug": "concept-siddha-vellam-jaggery-pharmacology-respiratory-toning-and-iron-bioavailability",
    "file": "concept-siddha-vellam-jaggery-pharmacology-respiratory-toning-and-iron-bioavailability.md",
    "category": "concept",
    "name_en": "Siddha Vellam Jaggery Pharmacology, Respiratory Toning & Iron Bioavailability",
    "name_ta": "சித்த மருத்துவ வெல்ல மருந்தியல், சுவாச வலுவூட்டல் மற்றும் இரும்புச்சத்து உயிர்க்கிடைப்பு",
    "era": "Medieval Era to Modern Era",
    "year_start": 600,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Siddha Gunapadam pharmacology of vellam: jaggery as anupanam drug vehicle and lehiyam humectant preservative lowering water activity; Thirikadugu chukku-milagu-thippili with jaggery for kabam cough (irumal) and breathlessness (iraippu) as respiratory toning; occupational lung-cleansing of inhaled coal and stone dust via mucociliary clearance; non-heme iron leached from cast-iron kopparai pans (4 to 11 mg per 100 g) with enhanced bioavailability from ascorbic and aconitic acid chelation as a haematinic for paandu anaemia; and the preference for aged pazhaiya vellam.",
    "summary_ta": "சித்த குணபாடத்தில் வெல்லம் அனுபானமாகவும் லேகிய அடிப்படையாகவும் பயன்படுதல்; சுக்கு, மிளகு, திப்பிலி எனும் திரிகடுகத்துடன் வெல்லம் சேர்த்து இருமல், இரைப்பு போன்ற கபநோய்களுக்குச் சுவாச வலுவூட்டல்; இரும்புக் கொப்பரையில் காய்ச்சிய வெல்லத்தின் இரும்புச்சத்து பாண்டு எனும் இரத்தசோகையைப் போக்குதல்; பழைய வெல்லத்தின் மருத்துவச் சிறப்பு.",
    "sources": [
      "Pathartha Guna Chinthamani",
      "Gunapadam: Mooligai Vaguppu (Murugesa Mudaliyar)",
      "Indian Journal of Traditional Knowledge: Jaggery Nutraceutical Studies"
    ],
    "content": "---\nslug: concept-siddha-vellam-jaggery-pharmacology-respiratory-toning-and-iron-bioavailability\ncategory: concept\nname_en: Siddha Vellam Jaggery Pharmacology, Respiratory Toning & Iron Bioavailability\nname_ta: சித்த மருத்துவ வெல்ல மருந்தியல், சுவாச வலுவூட்டல் மற்றும் இரும்புச்சத்து உயிர்க்கிடைப்பு\nera: Medieval Era to Modern Era\nyear_start: 600\nyear_end: 2026\nthinai: marutham\nsummary_en: Siddha Gunapadam pharmacology of vellam: jaggery as anupanam drug vehicle and lehiyam humectant preservative lowering water activity; Thirikadugu chukku-milagu-thippili with jaggery for kabam cough (irumal) and breathlessness (iraippu) as respiratory toning; occupational lung-cleansing of inhaled coal and stone dust via mucociliary clearance; non-heme iron leached from cast-iron kopparai pans (4 to 11 mg per 100 g) with enhanced bioavailability from ascorbic and aconitic acid chelation as a haematinic for paandu anaemia; and the preference for aged pazhaiya vellam.\nsummary_ta: சித்த குணபாடத்தில் வெல்லம் அனுபானமாகவும் லேகிய அடிப்படையாகவும் பயன்படுதல்; சுக்கு, மிளகு, திப்பிலி எனும் திரிகடுகத்துடன் வெல்லம் சேர்த்து இருமல், இரைப்பு போன்ற கபநோய்களுக்குச் சுவாச வலுவூட்டல்; இரும்புக் கொப்பரையில் காய்ச்சிய வெல்லத்தின் இரும்புச்சத்து பாண்டு எனும் இரத்தசோகையைப் போக்குதல்; பழைய வெல்லத்தின் மருத்துவச் சிறப்பு.\nsources:\n  - Pathartha Guna Chinthamani\n  - Gunapadam: Mooligai Vaguppu (Murugesa Mudaliyar)\n  - Indian Journal of Traditional Knowledge: Jaggery Nutraceutical Studies\n---\n\n# Siddha Vellam Jaggery Pharmacology, Respiratory Toning & Iron Bioavailability\n\nIn Siddha medicine, *vellam* is not merely a sweetener but a **drug vehicle (anupanam / அனுபானம்)**, a **lehiyam base**, and a therapeutic in its own right. *Pathartha Guna Chinthamani* and *Gunapadam* classify *karumbu* and *vellam* by taste (*suvai*: *inippu* / sweet), potency (*veeriyam*: mildly hot, *ushna*) and post-digestive effect (*pirivu*: sweet).\n\n### 1. Anupanam & Lehiyam Base\n- Jaggery masks the bitterness of herbal powders (*chooranam*) and decoctions (*kudineer*), improves patient compliance, and acts as a humectant preservative in electuaries (*lehiyam*, *legiyam*) such as *Inji Lehiyam*, *Thippili Rasayanam* and *Kandankathiri Lehiyam*.\n- The high osmotic pressure of 70–80% sugar solids lowers **water activity** below ~0.75, inhibiting bacterial growth for months.\n\n### 2. Respiratory Toning (Swasa Kosha Balam)\n- Siddha texts prescribe jaggery with **chukku** (dry ginger), **milagu** (black pepper) and **thippili** (long pepper)—the *Thirikadugu* triad—for *kabam* (Kapha) disorders: cough (*irumal*), catarrh, and breathlessness (*iraippu*).\n- *Chukku-vellam* and *milagu-vellam kashayam* are classic household remedies after monsoon chills. Jaggery's warm potency is held to liquefy phlegm (expectorant action).\n- Folk occupational medicine—recorded among stone-cutters, coal and textile-mill workers—holds that daily jaggery \"cleanses the lungs\" of dust. Modern experimental work in rodents exposed to coal-dust and particulate aerosols has reported reduced lung lesions with jaggery feeding, attributed to enhanced **mucociliary clearance** and antioxidant phenolics, though human evidence remains limited.\n\n### 3. Iron Content & Bioavailability\n- Jaggery boiled in **cast-iron kopparai** pans leaches iron from the pan wall into the acidic juice: values of **~4–11 mg Fe per 100 g** are reported, against near zero for refined white sugar.\n- The iron is largely **non-heme ferric/ferrous iron**, whose absorption is enhanced by co-ingested **ascorbic acid** and by the reducing sugars and organic acids (aconitic, citric) of jaggery that chelate and keep Fe²⁺ soluble in the duodenum; it is inhibited by phytates and tea tannins.\n- Siddha prescribes jaggery with **ellu** (sesame) as *ellurundai* and with *karunjeeragam* for post-partum women and anaemic adolescents (*paandu* / பாண்டு, pallor)—a traditional **haematinic** practice consistent with this chemistry.\n- Jaggery also supplies **potassium (~1,000 mg/100 g)**, magnesium, calcium and manganese, and the phenolic/melanoidin fraction gives measurable antioxidant capacity.\n\n### 4. Cautions (Pathiyam)\n- Siddha warns against excess jaggery in *Neerizhivu* (diabetes, madhumeham) and in *pitham* (heat) excess; old jaggery (*pazhaiya vellam*, aged one year) is preferred medicinally over new jaggery, which is considered heavy and phlegm-producing.\n"
  },
  {
    "slug": "artifact-cast-iron-boiling-koparai-granite-sugar-press-rollers-and-terracotta-jaggery-molds",
    "file": "artifact-cast-iron-boiling-koparai-granite-sugar-press-rollers-and-terracotta-jaggery-molds.md",
    "category": "artifact",
    "name_en": "Cast-Iron Boiling Koparai, Granite Sugar Press Rollers & Terracotta Jaggery Molds",
    "name_ta": "வார்ப்பிரும்புக் கொப்பரை, கருங்கல் கரும்பு ஆலை உருளைகள் மற்றும் சுடுமண் வெல்ல அச்சுகள்",
    "era": "Medieval Era to Modern Era",
    "year_start": 800,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Material culture of the jaggery boiling house: wide shallow riveted wrought-iron and cast-iron koparai pans 1.8 to 2.6 metres in diameter with thickened vilimbu rim and forged kaadhu ring handles seated on clay-luted tunnel furnaces; vertical granite kal urulai sugar press rollers with helical worm teeth and wooden pal-chakkaram cogs turned by a bullock sweep, surviving around Dharmapuri and Namakkal; and wheel-thrown fired terracotta mann achu cone and cup molds soaked or ash-dusted for clean release of achu-vellam.",
    "summary_ta": "வெல்லக் காய்ச்சும் கூடத்தின் பொருள்கள்: அகன்ற ஆழமற்ற வார்ப்பிரும்புக் கொப்பரை, விளிம்பு மற்றும் காது வளையங்கள்; காளை சுற்றும் செங்குத்து கருங்கல் உருளை ஆலைகள் மற்றும் மரப் பல்சக்கரங்கள்; குயவர் சக்கரத்தில் வனைந்த சுடுமண் கூம்பு அச்சுகள் சாம்பல் தூவி வெல்லம் வார்த்தல்.",
    "sources": [
      "Perumpanarruppadai (Kadiyalur Uruttirangannanar)",
      "Francis Buchanan: A Journey from Madras through Mysore, Canara and Malabar (1807)",
      "Tamil Nadu State Department of Archaeology Village Surveys"
    ],
    "content": "---\nslug: artifact-cast-iron-boiling-koparai-granite-sugar-press-rollers-and-terracotta-jaggery-molds\ncategory: artifact\nname_en: Cast-Iron Boiling Koparai, Granite Sugar Press Rollers & Terracotta Jaggery Molds\nname_ta: வார்ப்பிரும்புக் கொப்பரை, கருங்கல் கரும்பு ஆலை உருளைகள் மற்றும் சுடுமண் வெல்ல அச்சுகள்\nera: Medieval Era to Modern Era\nyear_start: 800\nyear_end: 2026\nthinai: marutham\nsummary_en: Material culture of the jaggery boiling house: wide shallow riveted wrought-iron and cast-iron koparai pans 1.8 to 2.6 metres in diameter with thickened vilimbu rim and forged kaadhu ring handles seated on clay-luted tunnel furnaces; vertical granite kal urulai sugar press rollers with helical worm teeth and wooden pal-chakkaram cogs turned by a bullock sweep, surviving around Dharmapuri and Namakkal; and wheel-thrown fired terracotta mann achu cone and cup molds soaked or ash-dusted for clean release of achu-vellam.\nsummary_ta: வெல்லக் காய்ச்சும் கூடத்தின் பொருள்கள்: அகன்ற ஆழமற்ற வார்ப்பிரும்புக் கொப்பரை, விளிம்பு மற்றும் காது வளையங்கள்; காளை சுற்றும் செங்குத்து கருங்கல் உருளை ஆலைகள் மற்றும் மரப் பல்சக்கரங்கள்; குயவர் சக்கரத்தில் வனைந்த சுடுமண் கூம்பு அச்சுகள் சாம்பல் தூவி வெல்லம் வார்த்தல்.\nsources:\n  - Perumpanarruppadai (Kadiyalur Uruttirangannanar)\n  - Francis Buchanan: A Journey from Madras through Mysore, Canara and Malabar (1807)\n  - Tamil Nadu State Department of Archaeology Village Surveys\n---\n\n# Cast-Iron Boiling Koparai, Granite Sugar Press Rollers & Terracotta Jaggery Molds\n\n### 1. The Koparai (Kopparai / கொப்பரை) Boiling Pan\n- The jaggery pan is a wide, shallow, flat-bottomed vessel: early pans were of **beaten wrought iron** plates riveted together, later of **cast iron** or mild steel, 1.8–2.6 m in diameter and 0.3–0.45 m deep, holding 250–450 litres of juice.\n- The shallow geometry gives a large **surface-to-volume ratio** for rapid evaporation; a thickened rim (*vilimbu*) and two forged ring handles (*kaadhu*) allow the pan to be lifted from its masonry seating for cleaning.\n- The pan sits over the brick tunnel furnace with a clay luting gasket so flue gas passes beneath without leaking. Iron's thermal conductivity spreads heat evenly, while iron ions leached into the juice contribute to jaggery's mineral content.\n- Smaller copper or bell-metal *kopparai* were used in temple kitchens (*madaippalli*) for preparing *sarkkarai pongal* and *panchamirtham*.\n\n### 2. Granite Sugar Press Rollers (Kal Urulai)\n- In the Kaveri and Kongu belts, stone mills used pairs or triplets of **vertical granite cylinders** (*kal urulai* / கல் உருளை), each ~45–60 cm in diameter and ~60 cm tall, dressed on a lathe-like rotating bed and set in a stone or timber frame (*aalai-chattam*).\n- The central roller was turned by a bullock sweep beam; its cut **helical worm teeth** or wooden cogs (*pal-chakkaram*) meshed with the flanking rollers so that all turned together. Cane was fed between the rollers twice—once on each side of the central roller.\n- Granite's compressive strength (>150 MPa) and abrasion resistance made it durable; abandoned roller pairs survive in villages around Dharmapuri, Namakkal and Thanjavur, often reused as field markers or temple steps.\n\n### 3. Terracotta Jaggery Molds (Mann Achu)\n- **Fired terracotta molds** (*mann achu* / மண் அச்சு) of conical, hemispherical, and cup-shaped forms were thrown on the potter's wheel by Kaveri *kuyavar* potters using fine riverine clay tempered with sand.\n- Molds were soaked in water or dusted with fine wood ash before filling so that the cooling jaggery would release cleanly; porous terracotta absorbs a little surface moisture, giving *achu-vellam* its dry matte skin.\n- Multi-cavity wooden mold boards (*achu-palagai*) of *vaagai* or teak with 20–50 hemispherical cavities later supplemented terracotta, but terracotta cone molds persisted for *kalkandu* draining and for festival *pongal* jaggery.\n\n### 4. Ancillary Pan Furniture\n- Iron stirring paddles (*kaaichal-thuduppu*), long-handled iron scrapers to free scorch from the pan wall, and brick-lined bagasse-feeding ports with iron doors complete the boiling-house toolkit.\n"
  },
  {
    "slug": "artifact-earthenware-syrup-storage-bharani-wooden-skimming-ladles-and-bamboo-sugar-baskets",
    "file": "artifact-earthenware-syrup-storage-bharani-wooden-skimming-ladles-and-bamboo-sugar-baskets.md",
    "category": "artifact",
    "name_en": "Earthenware Syrup Storage Bharani, Wooden Skimming Ladles & Bamboo Sugar Baskets",
    "name_ta": "பாகு சேமிக்கும் மண் பரணி, மரத்தாலான அழுக்கு வடிக்கும் அகப்பைகள் மற்றும் மூங்கில் வெல்லக் கூடைகள்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Storage and handling vessels of the jaggery trade: tall-shouldered earthenware bharani jars burnished with red ochre or sesame-oil smoked to store liquid karumbu-paagu syrup and kaakkai-paagu treacle at low water activity, mudda-paanai molasses-draining pots stoppered with plantain stalk, perforated kanna-agappai coconut-shell and tamarind-wood skimming ladles on long bamboo handles for lifting azhukku scum, and woven moongil kottai bamboo baskets lined with plantain sheath for carting urundai jaggery balls.",
    "summary_ta": "கரும்புப் பாகு மற்றும் காக்கைப் பாகைச் சேமிக்கும் செம்மண் பூசிய மண் பரணிகள், கழிவுப் பாகு வடிக்கும் மொட்டைப் பானைகள், நீண்ட மூங்கில் கைப்பிடியுடைய துளையிட்ட கண்ண அகப்பைகள் கொண்டு அழுக்கு வடித்தல், வாழை மட்டை விரித்த மூங்கில் கோட்டைகளில் உருண்டை வெல்லம் கட்டி வண்டிகளில் அனுப்புதல்.",
    "sources": [
      "Perumpanarruppadai (Kadiyalur Uruttirangannanar)",
      "Madras District Gazetteers: Salem and Coimbatore",
      "Tamil Lexicon (University of Madras)"
    ],
    "content": "---\nslug: artifact-earthenware-syrup-storage-bharani-wooden-skimming-ladles-and-bamboo-sugar-baskets\ncategory: artifact\nname_en: Earthenware Syrup Storage Bharani, Wooden Skimming Ladles & Bamboo Sugar Baskets\nname_ta: பாகு சேமிக்கும் மண் பரணி, மரத்தாலான அழுக்கு வடிக்கும் அகப்பைகள் மற்றும் மூங்கில் வெல்லக் கூடைகள்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: marutham\nsummary_en: Storage and handling vessels of the jaggery trade: tall-shouldered earthenware bharani jars burnished with red ochre or sesame-oil smoked to store liquid karumbu-paagu syrup and kaakkai-paagu treacle at low water activity, mudda-paanai molasses-draining pots stoppered with plantain stalk, perforated kanna-agappai coconut-shell and tamarind-wood skimming ladles on long bamboo handles for lifting azhukku scum, and woven moongil kottai bamboo baskets lined with plantain sheath for carting urundai jaggery balls.\nsummary_ta: கரும்புப் பாகு மற்றும் காக்கைப் பாகைச் சேமிக்கும் செம்மண் பூசிய மண் பரணிகள், கழிவுப் பாகு வடிக்கும் மொட்டைப் பானைகள், நீண்ட மூங்கில் கைப்பிடியுடைய துளையிட்ட கண்ண அகப்பைகள் கொண்டு அழுக்கு வடித்தல், வாழை மட்டை விரித்த மூங்கில் கோட்டைகளில் உருண்டை வெல்லம் கட்டி வண்டிகளில் அனுப்புதல்.\nsources:\n  - Perumpanarruppadai (Kadiyalur Uruttirangannanar)\n  - Madras District Gazetteers: Salem and Coimbatore\n  - Tamil Lexicon (University of Madras)\n---\n\n# Earthenware Syrup Storage Bharani, Wooden Skimming Ladles & Bamboo Sugar Baskets\n\n### 1. Bharani (பரணி) — Earthenware Syrup and Treacle Jars\n- **Liquid cane syrup** (*karumbu-paagu*, *theem-paagu*), drained treacle (*kaakkai-paagu*, molasses) and semi-solid *naattu-sarkkarai* were stored in tall-shouldered earthenware **bharani** jars of 10–40 litres.\n- Interiors were **sealed with a slip of red ochre and burnished**, or smoked and wiped with sesame oil (*nallennai*) to close pores; mouths were tied with oiled cloth and capped with a clay lid luted with cow-dung plaster to exclude ants and moisture.\n- Concentrated syrup (≥70 °Brix) in a sealed bharani keeps for a year because its low **water activity** prevents fermentation; the dark *pazhaiya paagu* was prized in Siddha preparations and in temple *panchamirtham*.\n- Large **mudda-paanai** pots with a basal hole stoppered by a plantain stalk were used to **drain molasses** from crystallizing sugar (the *naattu-sarkkarai* process), the treacle dripping into a bharani below.\n\n### 2. Wooden Skimming Ladles (Azhukku Agappai)\n- The scum (*azhukku*) raised by lime and vegetable clarificants is lifted with **perforated skimming ladles** (*kanna-agappai* / கண்ண அகப்பை, \"eyed ladle\"): a shallow dish of coconut shell, *vaagai* or tamarind wood, 25–35 cm across, drilled with 3–5 mm holes, on a 1.5–2 m bamboo handle so that the skimmer stands clear of the furnace heat.\n- A **solid long-handled ladle** (*neelak-karandi*) transfers juice between the cascading *kopparai*, and a broad **wooden spatula-paddle** (*thuduppu*) works the cooling syrup in the trough.\n- Wood was preferred over metal for skimmers because it does not conduct heat to the hand and does not scratch the pan; tamarind wood's dense interlocking grain resists splitting in boiling syrup.\n\n### 3. Bamboo Sugar Baskets (Moongil Kudai and Kottai)\n- Cured *urundai* and *achu* jaggery were packed for transport in **woven bamboo baskets** (*moongil kottai* / கோட்டை, *kudai* / கூடை) lined with dried **plantain sheath** (*vaazhai-matttai*), palmyra leaf or paddy straw to cushion the balls and wick away moisture.\n- A standard trade basket held 20–30 balls (~25–60 kg); baskets were stitched shut with palmyra fibre and stacked on bullock carts (*vandi*) and on the backs of pack-bullocks of the *umanar*-style caravans travelling to coastal markets.\n- Open-weave baskets permit air circulation, critical because jaggery is **hygroscopic**: tightly sealed jaggery sweats and liquefies in monsoon humidity, whereas basket-packed jaggery stored above floor level on lofts (*paran*) remains firm.\n"
  },
  {
    "slug": "place-mohanur-ancient-kongu-karumbu-sugarcane-and-vellam-jaggery-haven",
    "file": "place-mohanur-ancient-kongu-karumbu-sugarcane-and-vellam-jaggery-haven.md",
    "category": "place",
    "name_en": "Mohanur: Ancient Kongu Karumbu Sugarcane & Vellam Jaggery Haven",
    "name_ta": "மோகனூர்: பண்டைய கொங்கு நாட்டுக் கரும்பு மற்றும் வெல்லத் தலம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Mohanur on the north bank of the Kaveri in Namakkal district, the south-eastern edge of Kongu Nadu facing Karur: a Kaveri-alluvium irrigated karumbu belt anchoring the Kongu jaggery cluster of Paramathi-Velur, Pothanur, Jedarpalayam, Kabilarmalai and Pandamangalam with hundreds of family aalai-kottil sheds making hand-rolled urundai-vellam and naattu-sarkkarai, the twentieth-century Mohanur cooperative sugar mill, and Aadi Perukku jaggery-rice offerings to the river.",
    "summary_ta": "நாமக்கல் மாவட்டத்தில் காவிரியின் வடகரையில் கொங்கு நாட்டின் தென்கிழக்கு எல்லையில் கரூரை எதிர்நோக்கி அமைந்த மோகனூர்; பரமத்தி வேலூர், பொத்தனூர், ஜேடர்பாளையம், கபிலர்மலை, பாண்டமங்கலம் உள்ளிட்ட கொங்கு வெல்லப் பகுதியின் மையம்; உருண்டை வெல்லம், நாட்டுச் சர்க்கரை தயாரிக்கும் ஆலைக் கொட்டில்கள் மற்றும் மோகனூர் கூட்டுறவுச் சர்க்கரை ஆலை.",
    "sources": [
      "Namakkal District Gazetteer",
      "Purananuru 99 (Avvaiyar)",
      "Kongu Chola Inscriptions (South Indian Inscriptions)"
    ],
    "content": "---\nslug: place-mohanur-ancient-kongu-karumbu-sugarcane-and-vellam-jaggery-haven\ncategory: place\nname_en: Mohanur: Ancient Kongu Karumbu Sugarcane & Vellam Jaggery Haven\nname_ta: மோகனூர்: பண்டைய கொங்கு நாட்டுக் கரும்பு மற்றும் வெல்லத் தலம்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: marutham\nsummary_en: Mohanur on the north bank of the Kaveri in Namakkal district, the south-eastern edge of Kongu Nadu facing Karur: a Kaveri-alluvium irrigated karumbu belt anchoring the Kongu jaggery cluster of Paramathi-Velur, Pothanur, Jedarpalayam, Kabilarmalai and Pandamangalam with hundreds of family aalai-kottil sheds making hand-rolled urundai-vellam and naattu-sarkkarai, the twentieth-century Mohanur cooperative sugar mill, and Aadi Perukku jaggery-rice offerings to the river.\nsummary_ta: நாமக்கல் மாவட்டத்தில் காவிரியின் வடகரையில் கொங்கு நாட்டின் தென்கிழக்கு எல்லையில் கரூரை எதிர்நோக்கி அமைந்த மோகனூர்; பரமத்தி வேலூர், பொத்தனூர், ஜேடர்பாளையம், கபிலர்மலை, பாண்டமங்கலம் உள்ளிட்ட கொங்கு வெல்லப் பகுதியின் மையம்; உருண்டை வெல்லம், நாட்டுச் சர்க்கரை தயாரிக்கும் ஆலைக் கொட்டில்கள் மற்றும் மோகனூர் கூட்டுறவுச் சர்க்கரை ஆலை.\nsources:\n  - Namakkal District Gazetteer\n  - Purananuru 99 (Avvaiyar)\n  - Kongu Chola Inscriptions (South Indian Inscriptions)\n---\n\n# Mohanur: Ancient Kongu Karumbu Sugarcane & Vellam Jaggery Haven\n\n**Mohanur** (மோகனூர்) lies on the north (left) bank of the **Kaveri** in present Namakkal district, at the south-eastern edge of the historic **Kongu Nadu**, facing Karur and the Chera–Kongu frontier across the river.\n\n### 1. Geography & Hydrology\n- Mohanur occupies a broad belt of deep, fertile **Kaveri alluvium** and red loams between the Kolli Hills to the north-east and the river to the south. The Kaveri here flows east after its descent from the Mettur–Bhavani reach, and its banks are lined with low anicuts and channel heads.\n- Lift and gravity channels (including the **Mohanur–Raja Vaaykkal** system and local *kaal* branches) carry Kaveri water across a 10–15 km strip of cane, banana, betel and paddy fields, giving Mohanur its year-round irrigated cane crop.\n\n### 2. The Kongu Jaggery Belt\n- Mohanur anchors a contiguous jaggery belt along the Kaveri: **Paramathi-Velur, Pothanur, Jedarpalayam, Kabilarmalai** and **Pandamangalam** on the Namakkal bank, and **Nanjai Pugalur**, **Noyyal** and **Karur** on the facing bank. Hundreds of family-run *aalai-kottil* (crushing-and-boiling sheds) operate here each season from December to May.\n- The belt specialises in hand-rolled **urundai-vellam** (jaggery balls) and **achu-vellam**, together with *naattu-sarkkarai* (country sugar). Kongu jaggery is prized for its light golden colour and low moisture.\n- Kabilarmalai—named for the Sangam poet **Kabilar**—overlooks the belt, linking the jaggery landscape to Sangam memory; tradition associates the hill with Kabilar's last days after the death of his patron Paari.\n\n### 3. Historical Layers\n- In the Sangam age the region lay in the **Kongu frontier** contested by Chera, Chola and the Adhiyar of Thagadur, whose lineage Purananuru credits with introducing sugarcane. Medieval Chola and Kongu Chola inscriptions in the region record wet-land (*nanjai*) grants, channel maintenance, and dues on cane mills.\n- In the twentieth century the **Mohanur cooperative sugar mill** (Salem Cooperative Sugar Mills, Mohanur) introduced vacuum-pan centrifugal sugar alongside the open-pan jaggery tradition, creating a dual economy in which growers choose between mill delivery and their own *aalai*.\n\n### 4. Ritual Sweetness\n- The Kaveri temples around Mohanur—especially the riverside **Asalatheeswarar** and **Kalyana Prasanna Venkataramana** shrines—use local jaggery for *sarkkarai pongal* and *adhirasam* offerings, and *Aadi Perukku* (the Kaveri flood festival) is celebrated with jaggery rice offered to the rising river.\n"
  },
  {
    "slug": "institution-kaveri-riparian-sugarcane-planters-guilds-and-jaggery-mandi-cartels",
    "file": "institution-kaveri-riparian-sugarcane-planters-guilds-and-jaggery-mandi-cartels.md",
    "category": "institution",
    "name_en": "Kaveri Riparian Sugarcane Planters' Guilds & Jaggery Mandi Cartels",
    "name_ta": "காவிரிக் கரைக் கரும்பு உழவர் சங்கங்கள் மற்றும் வெல்ல மண்டி வணிகக் கூட்டமைப்புகள்",
    "era": "Medieval Era to Modern Era",
    "year_start": 900,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Institutions of the Kaveri cane economy: Chitrameli Periyanadu agrarian assemblies, eri-variyam tank committees and neerkatti water-turners scheduling murai-neer rotational irrigation, Chola aalai-vari cane-mill dues; and the jaggery mandi system at Pothanur, Paramathi-Velur, Kodumudi and Erode where tharagar commission agents bound growers through munpanam credit advances and bid by secret hand-signals under a thundu towel, enabling price-ring cartels later curbed by regulated market committees and open tender auctions.",
    "summary_ta": "காவிரிக் கரும்புப் பொருளாதார அமைப்புகள்: சித்திரமேழிப் பெரியநாடு உழவர் பேரவை, ஏரிவாரியம், நீர்கட்டி முறைநீர்ப் பாசனம், சோழர் ஆலை வரி; பொத்தனூர், பரமத்தி வேலூர் வெல்ல மண்டிகளில் தரகர்கள் முன்பணம் கொடுத்து உழவர்களைக் கட்டுப்படுத்தி துண்டுக்குள் கைவிரல் சைகையால் இரகசிய ஏலம் நடத்திய வணிகக் கூட்டமைப்புகள்.",
    "sources": [
      "South Indian Inscriptions: Chola Agrarian Records",
      "Tamil Nadu Agricultural Produce Marketing (Regulation) Act Records",
      "Namakkal and Erode District Gazetteers"
    ],
    "content": "---\nslug: institution-kaveri-riparian-sugarcane-planters-guilds-and-jaggery-mandi-cartels\ncategory: institution\nname_en: Kaveri Riparian Sugarcane Planters' Guilds & Jaggery Mandi Cartels\nname_ta: காவிரிக் கரைக் கரும்பு உழவர் சங்கங்கள் மற்றும் வெல்ல மண்டி வணிகக் கூட்டமைப்புகள்\nera: Medieval Era to Modern Era\nyear_start: 900\nyear_end: 2026\nthinai: marutham\nsummary_en: Institutions of the Kaveri cane economy: Chitrameli Periyanadu agrarian assemblies, eri-variyam tank committees and neerkatti water-turners scheduling murai-neer rotational irrigation, Chola aalai-vari cane-mill dues; and the jaggery mandi system at Pothanur, Paramathi-Velur, Kodumudi and Erode where tharagar commission agents bound growers through munpanam credit advances and bid by secret hand-signals under a thundu towel, enabling price-ring cartels later curbed by regulated market committees and open tender auctions.\nsummary_ta: காவிரிக் கரும்புப் பொருளாதார அமைப்புகள்: சித்திரமேழிப் பெரியநாடு உழவர் பேரவை, ஏரிவாரியம், நீர்கட்டி முறைநீர்ப் பாசனம், சோழர் ஆலை வரி; பொத்தனூர், பரமத்தி வேலூர் வெல்ல மண்டிகளில் தரகர்கள் முன்பணம் கொடுத்து உழவர்களைக் கட்டுப்படுத்தி துண்டுக்குள் கைவிரல் சைகையால் இரகசிய ஏலம் நடத்திய வணிகக் கூட்டமைப்புகள்.\nsources:\n  - South Indian Inscriptions: Chola Agrarian Records\n  - Tamil Nadu Agricultural Produce Marketing (Regulation) Act Records\n  - Namakkal and Erode District Gazetteers\n---\n\n# Kaveri Riparian Sugarcane Planters' Guilds & Jaggery Mandi Cartels\n\n### 1. Planters' Assemblies & Water Rights\n- Medieval Kaveri cane cultivation was governed by village assemblies (*ur*, *sabhai*) and supra-local agrarian assemblies (*nadu*, *periyanadu*); the **Chitrameli Periyanadu**—the great agrarian corporation of cultivators whose emblem was the plough—appears in eleventh–thirteenth century inscriptions regulating land, levies and markets across the Tamil country.\n- Irrigation was managed by **tank and channel committees** (*eri-variyam*, *kalingu* wardens, *neerkatti* water-turners) who scheduled rotational turns (*murai-neer*) among cane, paddy and banana plots. Cane, being a 12-month crop, required priority water allocation negotiated through these bodies.\n- Chola inscriptions record **cane-mill dues** (*aalai-vari* / ஆலை வரி, *karumbu-aalai kadamai*) and endowments of jaggery to temples, showing mills were licensed and taxed as discrete productive assets.\n\n### 2. The Jaggery Mandi\n- Jaggery moves from the *aalai-kottil* to the **mandi** (wholesale market yard) at Pothanur, Paramathi-Velur, Mohanur, Kodumudi, Pugalur and Erode, where it is auctioned weekly to commission agents and inter-state traders.\n- Price is set by colour (golden over dark), moisture, hardness, sucrose content and ball size; samples are broken and tasted by the buyers.\n\n### 3. Mandi Cartels & Secret Bidding\n- Jaggery mandis historically operated through **commission agents** (*tharagar* / தரகர், *mandi-kaarar*) who advanced credit (*munpanam*) to growers before the season, binding them to sell through the agent's yard.\n- Bids were traditionally made by the **covered hand-signal method**: buyer and agent clasp hands under a towel or cloth (*thundu*), indicating price with finger codes so that rival bidders cannot see—a practice that enabled **price rings** in which a few dominant traders tacitly coordinated low bids.\n- Inter-state trader syndicates purchasing for Gujarat, Maharashtra and Uttar Pradesh markets, and cold-storage operators who warehouse jaggery from March to the monsoon festival season, captured much of the seasonal price spread.\n- Twentieth-century reforms—**regulated market committees** (Tamil Nadu Agricultural Produce Marketing Act), open-tender auctions, and cooperative marketing societies—attempted to break these cartels, while cane growers' associations (*karumbu vivasayigal sangam*) agitated for fair cane prices and against adulteration with refined sugar, hydros (sodium hydrosulphite) bleaching and *superphosphate* clarification.\n\n### 4. Social Organisation of the Aalai\n- An *aalai* crew traditionally comprised the owner-cultivator, a hired master boiler (*paagu-kaarar*), bagasse feeders, and women who rolled *urundai* balls—wages were often paid in kind as a share of jaggery (*vellap-pangu*).\n"
  },
  {
    "slug": "text-purananuru-and-perumpanarruppadai-records-on-adhigaman-sugarcane-and-crushing-mills",
    "file": "text-purananuru-and-perumpanarruppadai-records-on-adhigaman-sugarcane-and-crushing-mills.md",
    "category": "text",
    "name_en": "Purananuru & Perumpanarruppadai Records on Adhigaman Sugarcane and Crushing Mills",
    "name_ta": "அதியமான் கரும்பு மற்றும் கரும்பாலைகள் குறித்த புறநானூறு, பெரும்பாணாற்றுப்படைப் பதிவுகள்",
    "era": "Sangam Era",
    "year_start": -300,
    "year_end": 300,
    "thinai": "marutham",
    "summary_en": "Sangam textual testimony on sugarcane: Avvaiyar's Purananuru 99 to Adhigaman Nedumaan Anji with the lines amarar peniyum aavuthi aruththiyum arumperal marabin karumbu ivan thandhum crediting his Adhiyar ancestors with bringing cane of rare descent; Purananuru 392 to his son Pokuttelini reaffirming the cane-bringer dynastic tradition; and Kadiyalur Uruttirangannanar's Perumpanarruppadai describing the karumbin enthiram cane machine roaring like trumpeting elephants amid smoking jaggery-boiling sheds.",
    "summary_ta": "அவ்வையார் அதியமான் நெடுமான் அஞ்சியைப் பாடிய புறநானூறு 99 இல் 'அமரர்ப் பேணியும் ஆவுதி அருத்தியும் அரும்பெறல் மரபின் கரும்பு இவண் தந்தும்' என்ற வரிகள், பொகுட்டெழினியைப் பாடிய புறநானூறு 392, மற்றும் களிறொடு பிளிற்றும் கரும்பின் எந்திரம் பற்றிக் கூறும் கடியலூர் உருத்திரங்கண்ணனாரின் பெரும்பாணாற்றுப்படை.",
    "sources": [
      "Purananuru 99 (Avvaiyar)",
      "Purananuru 392 (Avvaiyar)",
      "Perumpanarruppadai (Kadiyalur Uruttirangannanar)"
    ],
    "content": "---\nslug: text-purananuru-and-perumpanarruppadai-records-on-adhigaman-sugarcane-and-crushing-mills\ncategory: text\nname_en: Purananuru & Perumpanarruppadai Records on Adhigaman Sugarcane and Crushing Mills\nname_ta: அதியமான் கரும்பு மற்றும் கரும்பாலைகள் குறித்த புறநானூறு, பெரும்பாணாற்றுப்படைப் பதிவுகள்\nera: Sangam Era\nyear_start: -300\nyear_end: 300\nthinai: marutham\nsummary_en: Sangam textual testimony on sugarcane: Avvaiyar's Purananuru 99 to Adhigaman Nedumaan Anji with the lines amarar peniyum aavuthi aruththiyum arumperal marabin karumbu ivan thandhum crediting his Adhiyar ancestors with bringing cane of rare descent; Purananuru 392 to his son Pokuttelini reaffirming the cane-bringer dynastic tradition; and Kadiyalur Uruttirangannanar's Perumpanarruppadai describing the karumbin enthiram cane machine roaring like trumpeting elephants amid smoking jaggery-boiling sheds.\nsummary_ta: அவ்வையார் அதியமான் நெடுமான் அஞ்சியைப் பாடிய புறநானூறு 99 இல் 'அமரர்ப் பேணியும் ஆவுதி அருத்தியும் அரும்பெறல் மரபின் கரும்பு இவண் தந்தும்' என்ற வரிகள், பொகுட்டெழினியைப் பாடிய புறநானூறு 392, மற்றும் களிறொடு பிளிற்றும் கரும்பின் எந்திரம் பற்றிக் கூறும் கடியலூர் உருத்திரங்கண்ணனாரின் பெரும்பாணாற்றுப்படை.\nsources:\n  - Purananuru 99 (Avvaiyar)\n  - Purananuru 392 (Avvaiyar)\n  - Perumpanarruppadai (Kadiyalur Uruttirangannanar)\n---\n\n# Purananuru & Perumpanarruppadai Records on Adhigaman Sugarcane and Crushing Mills\n\nTwo Sangam anthologies give the earliest Tamil literary testimony for sugarcane: the *Purananuru* records **who brought the cane**, and the *Perumpanarruppadai* records **how it was crushed**.\n\n### 1. Purananuru 99 — Avvaiyar to Adhigaman Nedumaan Anji\n- The poem opens with the lineage of the Adhiyar kings of **Thagadur** (Dharmapuri):\n  > *அமரர்ப் பேணியும் ஆவுதி அருத்தியும்*\n  > *அரும்பெறல் மரபின் கரும்பு இவண் தந்தும்*\n  \"Worshipping the immortals, feeding the sacrificial fire with oblations, and bringing hither the sugarcane of rare descent...\"\n- The phrase *arumperal marabin karumbu* (\"the cane of a lineage hard to obtain\") frames sugarcane as a **culture-hero gift** of Adhigaman's ancestors, set alongside Vedic sacrifice as a mark of royal merit. Avvaiyar goes on to praise Anji's victory at Kovalur over seven kings.\n- Old commentary glosses the cane as brought \"from the world of the gods\" (*vinnulagam*); modern scholars read it as a historical memory of introducing improved noble cane into the Tamil plateau.\n\n### 2. Purananuru 392 — The Cane-Bringers Remembered\n- Also attributed to Avvaiyar and addressed to Adhigaman's son **Pokuttelini**, Purananuru 392 again identifies the line as the one that brought sugarcane (*karumbu*) to the land, confirming the claim as dynastic tradition rather than a single poetic flourish. The poem belongs to the *kadainilai* / bardic-gift genre, in which the poet arrives at the patron's gate and is rewarded with rich food and drink.\n\n### 3. Perumpanarruppadai — The Roaring Cane Press\n- In Kadiyalur Uruttirangannanar's *Perumpanarruppadai* (praise of Thondaiman Ilanthiraiyan of Kanchi), the bard is guided through *marutham* villages where:\n  - the **cane machine** (*karumbin enthiram* / கரும்பின் எந்திரம்) cries out with a noise like **elephants trumpeting** (*kalirodu pilirrum*),\n  - smoke from the **jaggery-boiling sheds** drifts over the fields,\n  - and travellers are offered **warm jaggery** and the sweet froth of the boiling vats.\n- The word *enthiram* (machine, from Sanskrit *yantra*) shows the press was conceived as a mechanical device; the sound simile implies a heavy wooden mortar-pestle or roller mill grinding under bullock power.\n\n### 4. Corroborating Sangam References\n- *Ainkurunuru* and *Pattinappalai* mention cane in *paaththi* beds and cane fields beside paddy; *Malaipadukadam* lists jaggery among the foods given to bards. Together these texts establish that by the early centuries CE **cultivation, mechanical crushing, and juice boiling** were an established Tamil agro-industry.\n"
  }
]

EDGES = [
  [
    "technology-karumbu-wooden-mortar-roller-crushing-and-juice-extraction-technology",
    "utilizes_artifact",
    "artifact-cast-iron-boiling-koparai-granite-sugar-press-rollers-and-terracotta-jaggery-molds",
    "material_culture",
    "Medieval Era to Modern Era",
    "Granite kal urulai press rollers succeeded the wooden mortar-pestle cane crusher",
    "Buchanan 1807"
  ],
  [
    "technology-karumbu-wooden-mortar-roller-crushing-and-juice-extraction-technology",
    "documented_in",
    "text-purananuru-and-perumpanarruppadai-records-on-adhigaman-sugarcane-and-crushing-mills",
    "material_culture",
    "Sangam Era",
    "Perumpanarruppadai describes the karumbin enthiram roaring like elephants",
    "Perumpanarruppadai"
  ],
  [
    "technology-vellam-alkaline-lime-clarification-multi-stage-pan-boiling-and-mold-casting-technology",
    "applies_concept",
    "concept-sucrose-crystallization-inversion-prevention-and-jaggery-caramelization-biochemistry",
    "material_culture",
    "Sangam Era to Modern Era",
    "Lime clarification and rapid pan boiling control sucrose inversion and Maillard browning",
    "IISR Jaggery Manuals"
  ],
  [
    "technology-vellam-alkaline-lime-clarification-multi-stage-pan-boiling-and-mold-casting-technology",
    "utilizes_artifact",
    "artifact-cast-iron-boiling-koparai-granite-sugar-press-rollers-and-terracotta-jaggery-molds",
    "material_culture",
    "Medieval Era to Modern Era",
    "Three-pan kopparai cascade and terracotta achu molds used in vellam casting",
    "IISR Jaggery Manuals"
  ],
  [
    "technology-vellam-alkaline-lime-clarification-multi-stage-pan-boiling-and-mold-casting-technology",
    "utilizes_artifact",
    "artifact-earthenware-syrup-storage-bharani-wooden-skimming-ladles-and-bamboo-sugar-baskets",
    "material_culture",
    "Sangam Era to Modern Era",
    "Perforated kanna-agappai ladles skim the lime-raised azhukku scum",
    "Tamil Lexicon"
  ],
  [
    "concept-sangam-karumbu-agroforestry-adhigaman-ancestral-introduction-and-riparian-irrigation",
    "documented_in",
    "text-purananuru-and-perumpanarruppadai-records-on-adhigaman-sugarcane-and-crushing-mills",
    "material_culture",
    "Sangam Era",
    "Purananuru 99 and 392 credit Adhigaman's ancestors with bringing sugarcane",
    "Purananuru 99"
  ],
  [
    "concept-sangam-karumbu-agroforestry-adhigaman-ancestral-introduction-and-riparian-irrigation",
    "manifested_at",
    "place-mohanur-ancient-kongu-karumbu-sugarcane-and-vellam-jaggery-haven",
    "material_culture",
    "Sangam Era to Modern Era",
    "Kaveri riparian channel irrigation sustains the Mohanur cane belt",
    "Namakkal District Gazetteer"
  ],
  [
    "concept-siddha-vellam-jaggery-pharmacology-respiratory-toning-and-iron-bioavailability",
    "derives_from",
    "artifact-cast-iron-boiling-koparai-granite-sugar-press-rollers-and-terracotta-jaggery-molds",
    "material_culture",
    "Medieval Era to Modern Era",
    "Iron leached from cast-iron kopparai pans enriches jaggery as a Siddha haematinic",
    "Indian Journal of Traditional Knowledge"
  ],
  [
    "institution-kaveri-riparian-sugarcane-planters-guilds-and-jaggery-mandi-cartels",
    "governs_place",
    "place-mohanur-ancient-kongu-karumbu-sugarcane-and-vellam-jaggery-haven",
    "material_culture",
    "Medieval Era to Modern Era",
    "Mohanur and Paramathi-Velur jaggery mandis run by tharagar commission agents",
    "Namakkal District Gazetteer"
  ],
  [
    "institution-kaveri-riparian-sugarcane-planters-guilds-and-jaggery-mandi-cartels",
    "organizes_practice",
    "technology-vellam-alkaline-lime-clarification-multi-stage-pan-boiling-and-mold-casting-technology",
    "material_culture",
    "Medieval Era to Modern Era",
    "Aalai crews and mandi grading standards shape jaggery boiling and casting",
    "Chola Agrarian Records"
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
