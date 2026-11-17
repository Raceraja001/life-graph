#!/usr/bin/env python3
"""
Harvester: Batch 57 - Ancient Tamil Salterns (Uppalam) & Umanar Caravan Logistics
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
    "slug": "technology-uppalam-marine-tidal-inundation-solar-fractional-crystallization-and-salt-scraping-technology",
    "file": "technology-uppalam-marine-tidal-inundation-solar-fractional-crystallization-and-salt-scraping-technology.md",
    "category": "technology",
    "name_en": "Uppalam Marine Tidal Inundation, Solar Fractional Crystallization & Salt Scraping Technology",
    "name_ta": "உப்பளக் கடல் ஓதநீர்ப் பாய்ச்சல், சூரியப் படிநிலைப் படிகமாக்கல் மற்றும் உப்பு வாருதல் தொழில்நுட்பம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "neithal",
    "summary_en": "The Coromandel uppalam pan train: spring-tide (otham) inundation through sluiced feeder creeks into reservoir condenser beds, staged solar evaporation from 3.5 to 25 degrees Baume, decanting gypsum-saturated pickle brine into tamped-clay crystallizer pans, harvesting white halite between 25.7 and 29 degrees Baume, and the uppalar's dawn salt scraping with wooden rakes before bittern is run off.",
    "summary_ta": "கோரமண்டல் உப்பளங்களில் அமாவாசை-பௌர்ணமி ஓதநீரைக் கால்வாய் மடைகள் வழியே தேக்கப் பாத்திகளுக்குப் பாய்ச்சுதல், சூரிய வெப்பத்தில் போமே அடர்த்தியைப் படிப்படியாக உயர்த்துதல், களிமண் படிகப் பாத்திகளில் வெண்ணுப்பு விளைவித்தல் மற்றும் விடியலில் மரப் பலகையால் உப்பு வாருதல்.",
    "sources": [
      "Sirupanarruppadai 55-64",
      "Perumpanarruppadai 29-65",
      "Madras Salt Department Reports (Coromandel Pans)",
      "Usiglio (1849) Seawater Evaporation Sequence"
    ],
    "content": "---\nslug: technology-uppalam-marine-tidal-inundation-solar-fractional-crystallization-and-salt-scraping-technology\ncategory: technology\nname_en: Uppalam Marine Tidal Inundation, Solar Fractional Crystallization & Salt Scraping Technology\nname_ta: உப்பளக் கடல் ஓதநீர்ப் பாய்ச்சல், சூரியப் படிநிலைப் படிகமாக்கல் மற்றும் உப்பு வாருதல் தொழில்நுட்பம்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: neithal\nsummary_en: The Coromandel uppalam pan train: spring-tide (otham) inundation through sluiced feeder creeks into reservoir condenser beds, staged solar evaporation from 3.5 to 25 degrees Baume, decanting gypsum-saturated pickle brine into tamped-clay crystallizer pans, harvesting white halite between 25.7 and 29 degrees Baume, and the uppalar's dawn salt scraping with wooden rakes before bittern is run off.\nsummary_ta: கோரமண்டல் உப்பளங்களில் அமாவாசை-பௌர்ணமி ஓதநீரைக் கால்வாய் மடைகள் வழியே தேக்கப் பாத்திகளுக்குப் பாய்ச்சுதல், சூரிய வெப்பத்தில் போமே அடர்த்தியைப் படிப்படியாக உயர்த்துதல், களிமண் படிகப் பாத்திகளில் வெண்ணுப்பு விளைவித்தல் மற்றும் விடியலில் மரப் பலகையால் உப்பு வாருதல்.\nsources:\n  - Sirupanarruppadai 55-64\n  - Perumpanarruppadai 29-65\n  - Madras Salt Department Reports (Coromandel Pans)\n  - Usiglio (1849) Seawater Evaporation Sequence\n---\n\n# Uppalam Marine Tidal Inundation, Solar Fractional Crystallization & Salt Scraping Technology\n\nThe *uppalam* (உப்பளம், 'salt field') of the Coromandel *neithal* coast is a gravity-and-sun machine: a chain of shallow earthen beds that turns 3.5 percent seawater into a near-saturated pickle and then into white cubic halite, using no fuel other than the April–September land-wind sun. The workers who run it are the *uppalar* / *alavar* (அளவர்); the poets call them *uppu vilaiyum alavar*.\n\n### 1. Tidal Intake: Otham Inundation (ஓதநீர்ப் பாய்ச்சல்)\n- Pans sit on the supratidal clay flats behind backwater lagoons (*kazhi* / கழி) such as Kaliveli and the Buckingham-era creeks of Marakkanam.\n- At new- and full-moon spring tides (*otham*), seawater rises up feeder creeks (*vaaykkaal*) and is admitted through wooden plank sluices (*madai* / மடை) into a large, deep **reservoir bed** (*theekkam*), where suspended silt settles.\n- Shutting the madai at the turn of the tide traps the head of water; in later pans, a *yetram* lift or treadle scoop raised water from creek to reservoir at neap tides.\n\n### 2. Condenser Train & Baume Staging\n- Brine is moved by gravity through 3–6 successively shallower **condenser beds** (*aavi-paathi*), each a few centimetres deep, so that surface area per litre rises as volume falls.\n- Saltmasters judged strength by eye, taste and the floating of a dried *iluppai* seed or an egg; the modern Baume hydrometer reads the same stages:\n  - **3.5 °Bé** – raw seawater (density ~1.025 g/cm³)\n  - **~7–10 °Bé** – calcium carbonate and iron oxides drop as a fine sludge\n  - **~13–25 °Bé** – calcium sulfate (gypsum, CaSO₄·2H₂O) crystallises as needles on the condenser floor\n  - **25.7 °Bé** – sodium chloride saturation (density ~1.21 g/cm³): the 'pickle' is ready\n- The craft secret is to **decant the pickle off the gypsum beds just before 25.7 °Bé**, so gypsum stays behind and does not co-precipitate with the salt.\n\n### 3. Crystallizer Pans & Harvest Window\n- Crystallizers (*vilai-paathi* / விளைபாத்தி) are square beds 10–15 cm deep with floors of rammed and puddled clay, rolled smooth and sometimes lined with a crust of old salt so new crystals lift clean.\n- The pickle is held between **25.7 and ~29 °Bé**. Above ~29–30 °Bé, magnesium sulfate and magnesium chloride start to come down, giving bitter, wet, hygroscopic salt. That leftover mother liquor is the *bittern* (*kaippu-neer* / கைப்புநீர்), which must be run off to waste channels or kept for other uses.\n- A full cycle from intake to scraping takes 10–20 days in high summer.\n\n### 4. Dawn Salt Scraping (உப்பு வாருதல்)\n- Scraping is done at first light, when the crust is cool and the workers are spared the glare. Uppalar push long-handled wooden rakes and plank scrapers (*uppu-palagai*) across the pan, heaping the crystals into conical windrows along the bunds.\n- After draining on the bund, the salt is carried in palm-leaf baskets to the platform mound (*uppu-kuvai*), thatched with palmyra fronds against the October north-east monsoon.\n- Wood is used for scraping, never iron: metal tools stain salt with rust and tear up the clay floor.\n"
  },
  {
    "slug": "technology-umanar-bullock-cart-caravan-logistics-salt-packing-and-trans-peninsular-barter-technology",
    "file": "technology-umanar-bullock-cart-caravan-logistics-salt-packing-and-trans-peninsular-barter-technology.md",
    "category": "technology",
    "name_en": "Umanar Bullock-Cart Caravan Logistics, Salt Packing & Trans-Peninsular Barter Technology",
    "name_ta": "உமணர் எருதுவண்டிச் சாத்து போக்குவரத்து, உப்பு மூட்டை கட்டுதல் மற்றும் தீபகற்பம் கடந்த பண்டமாற்றுத் தொழில்நுட்பம்",
    "era": "Sangam Era to Early Modern Era",
    "year_start": -300,
    "year_end": 1850,
    "thinai": "palai",
    "summary_en": "The convoy engineering of the Umanar salt sattu: trains of 20 to 100 heavy carts each drawn by a yoked pair of bullocks, spare axles and wheel-pins carried in the cart bed, salt packed in straw-lined palm-mat bales against dew and monsoon damp, 15 to 20 kilometre daily marches between watered halting grounds, and trans-peninsular routes from Coromandel salterns up the Kaveri and Palar valleys to Kongu and the Western Ghats passes.",
    "summary_ta": "உமணர் உப்புச் சாத்தின் போக்குவரத்துப் பொறியியல்: இணை எருதுகள் பூட்டிய நூறு வரையிலான கனமான வண்டிகள், வண்டியில் கொண்டுசெல்லும் மாற்று அச்சாணிகள், வைக்கோல் பனைப்பாய் உப்பு மூட்டைகள், நாள்தோறும் பதினைந்து இருபது கல் பயணம் மற்றும் கோரமண்டல் உப்பளங்களிலிருந்து கொங்கு, மேற்குமலைக் கணவாய்கள் வரையிலான வழித்தடங்கள்.",
    "sources": [
      "Sirupanarruppadai 55-64",
      "Perumpanarruppadai 46-65",
      "Akananuru 17 and 207 (Umanar sattu imagery)",
      "Buchanan, Journey through Mysore, Canara and Malabar (1807)"
    ],
    "content": "---\nslug: technology-umanar-bullock-cart-caravan-logistics-salt-packing-and-trans-peninsular-barter-technology\ncategory: technology\nname_en: Umanar Bullock-Cart Caravan Logistics, Salt Packing & Trans-Peninsular Barter Technology\nname_ta: உமணர் எருதுவண்டிச் சாத்து போக்குவரத்து, உப்பு மூட்டை கட்டுதல் மற்றும் தீபகற்பம் கடந்த பண்டமாற்றுத் தொழில்நுட்பம்\nera: Sangam Era to Early Modern Era\nyear_start: -300\nyear_end: 1850\nthinai: palai\nsummary_en: The convoy engineering of the Umanar salt sattu: trains of 20 to 100 heavy carts each drawn by a yoked pair of bullocks, spare axles and wheel-pins carried in the cart bed, salt packed in straw-lined palm-mat bales against dew and monsoon damp, 15 to 20 kilometre daily marches between watered halting grounds, and trans-peninsular routes from Coromandel salterns up the Kaveri and Palar valleys to Kongu and the Western Ghats passes.\nsummary_ta: உமணர் உப்புச் சாத்தின் போக்குவரத்துப் பொறியியல்: இணை எருதுகள் பூட்டிய நூறு வரையிலான கனமான வண்டிகள், வண்டியில் கொண்டுசெல்லும் மாற்று அச்சாணிகள், வைக்கோல் பனைப்பாய் உப்பு மூட்டைகள், நாள்தோறும் பதினைந்து இருபது கல் பயணம் மற்றும் கோரமண்டல் உப்பளங்களிலிருந்து கொங்கு, மேற்குமலைக் கணவாய்கள் வரையிலான வழித்தடங்கள்.\nsources:\n  - Sirupanarruppadai 55-64\n  - Perumpanarruppadai 46-65\n  - Akananuru 17 and 207 (Umanar sattu imagery)\n  - Buchanan, Journey through Mysore, Canara and Malabar (1807)\n---\n\n# Umanar Bullock-Cart Caravan Logistics, Salt Packing & Trans-Peninsular Barter Technology\n\nThe *Umanar* (உமணர்) were the salt carriers of Tamilakam, turning coastal pan surplus into inland supply. Their convoy, the *uppu-sattu* (உப்புச் சாத்து), was a moving logistics system with its own engineering for wheels, loads, animals, water and security.\n\n### 1. Convoy Architecture\n- A sattu ran from 20 to over 100 carts. Each cart was drawn by a **yoked pair of draught bullocks** (Kangayam and Umblachery-type breeds were later favoured), with a spare pair walking loose for every 5–6 carts.\n- Perumpanarruppadai describes long strings of carts moving in file, with **spare axles (*achu*) and pins (*achaani*) lashed under the cart bed**, because a broken axle on a sandy *palai* track could stall the whole convoy.\n- Lead carts carried the clan's cooking pots, water skins and women and children, so the convoy was also a moving village.\n\n### 2. Salt Packing Against Moisture\n- Salt is hygroscopic, especially when magnesium bittern has not been fully drained, so packing was the core technique.\n- Carts were floored with **paddy straw (*vaikkol*) over split-bamboo slats**, and the salt was rammed into bales of woven palmyra or date-palm matting (*paai-mootai*). The tops were capped with straw and tied with coir.\n- On halts, bales were stacked on stone or log footings off the dew-wet ground and covered with palm thatch, a portable version of the pan-side salt mound.\n- Wastage targets were practical: a well-packed bale lost only a few percent of its weight on a 300 km march, while a poorly packed one could weep away a fifth of its load.\n\n### 3. Stage Planning & Route Geometry\n- Loaded bullock carts covered roughly **15–20 km a day**, so routes were stitched together from halting grounds (*thangal*, later *pettai* or *chatram*) placed by tanks, wells and shade trees.\n- Main axes ran **inland along river valleys**: Marakkanam and Eyilpattinam up the Palar and Ponnaiyar to Thondai and Kongu; Kaveri-delta pans up the Kaveri to Karur and Kodumanal; and on through the Palghat gap and Bodi passes to the Western Ghats spice country.\n- Return loads (paddy, millet, pepper, cardamom, honey, hides) meant the carts were never empty, which is what made the barter economics work over trans-peninsular distances.\n\n### 4. Barter Execution at the Village Edge\n- On entering a village the Umanar women called out the rate: salt against paddy in an **equal measure** (*nellum uppum nere*), using the village's own wooden measure (*marakkaal*) so neither side could cheat.\n- Tallies of bales issued, tolls paid at forts, and debts owed were recorded with **fired terracotta counters** and notched sticks, then reconciled at the end of the season.\n"
  },
  {
    "slug": "concept-seawater-halite-fractional-precipitation-and-magnesium-bittern-separation-chemistry",
    "file": "concept-seawater-halite-fractional-precipitation-and-magnesium-bittern-separation-chemistry.md",
    "category": "concept",
    "name_en": "Seawater Halite Fractional Precipitation & Magnesium Bittern Separation Chemistry",
    "name_ta": "கடல்நீர் ஹேலைட் படிநிலை வீழ்படிவாதல் மற்றும் மக்னீசியக் கைப்புநீர் பிரிப்பு வேதியியல்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "neithal",
    "summary_en": "Physical chemistry of the Usiglio precipitation sequence in a solar saltern: CaCO3 then gypsum CaSO4.2H2O drop out first, halite NaCl crystallizes at 25.7 Baume, and the magnesium-rich bittern mother liquor of MgCl2, MgSO4 (epsomite), KCl and bromide must be separated above 29-30 Baume, since Mg2+ salts make the product bitter, deliquescent and caking.",
    "summary_ta": "உப்பளத்தில் கடல்நீர் ஆவியாகும்போது முதலில் சுண்ணாம்புக் கார்பனேட், பின் ஜிப்சம், அதன்பின் சோடியம் குளோரைடு படிகமாதல்; மக்னீசியம் குளோரைடு, மக்னீசியம் சல்பேட், பொட்டாசியம் குளோரைடு நிறைந்த கசப்பான கைப்புநீரைப் பிரித்தெடுக்கும் வேதியியல் கோட்பாடு.",
    "sources": [
      "Usiglio, Annales de Chimie et de Physique (1849)",
      "Warren, Evaporites: Sediments, Resources and Hydrocarbons",
      "CSMCRI Bhavnagar Solar Salt Technology Bulletins"
    ],
    "content": "---\nslug: concept-seawater-halite-fractional-precipitation-and-magnesium-bittern-separation-chemistry\ncategory: concept\nname_en: Seawater Halite Fractional Precipitation & Magnesium Bittern Separation Chemistry\nname_ta: கடல்நீர் ஹேலைட் படிநிலை வீழ்படிவாதல் மற்றும் மக்னீசியக் கைப்புநீர் பிரிப்பு வேதியியல்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: neithal\nsummary_en: Physical chemistry of the Usiglio precipitation sequence in a solar saltern: CaCO3 then gypsum CaSO4.2H2O drop out first, halite NaCl crystallizes at 25.7 Baume, and the magnesium-rich bittern mother liquor of MgCl2, MgSO4 (epsomite), KCl and bromide must be separated above 29-30 Baume, since Mg2+ salts make the product bitter, deliquescent and caking.\nsummary_ta: உப்பளத்தில் கடல்நீர் ஆவியாகும்போது முதலில் சுண்ணாம்புக் கார்பனேட், பின் ஜிப்சம், அதன்பின் சோடியம் குளோரைடு படிகமாதல்; மக்னீசியம் குளோரைடு, மக்னீசியம் சல்பேட், பொட்டாசியம் குளோரைடு நிறைந்த கசப்பான கைப்புநீரைப் பிரித்தெடுக்கும் வேதியியல் கோட்பாடு.\nsources:\n  - Usiglio, Annales de Chimie et de Physique (1849)\n  - Warren, Evaporites: Sediments, Resources and Hydrocarbons\n  - CSMCRI Bhavnagar Solar Salt Technology Bulletins\n---\n\n# Seawater Halite Fractional Precipitation & Magnesium Bittern Separation Chemistry\n\nA solar saltern is a fractional crystallizer: as evaporation removes water, each dissolved salt comes out of solution once its solubility product is exceeded. The ancient uppalar's rule of thumb, 'drain before it turns bitter', is a working control of the **halite / magnesium-bittern boundary**.\n\n### 1. Composition of the Feed\nTypical seawater (35 g/L total dissolved salts) holds, per litre, about 27.2 g NaCl, 3.8 g MgCl₂, 1.7 g MgSO₄, 1.3 g CaSO₄, 0.9 g K₂SO₄, 0.1 g CaCO₃ and 0.08 g MgBr₂. Sodium chloride is about 78 percent of the solids. Magnesium salts are about 15 percent and are the main impurity to manage.\n\n### 2. The Usiglio Sequence (by Baume degree)\n| Stage | °Bé | Density g/cm³ | Volume remaining | Phase precipitating |\n|---|---|---|---|---|\n| Seawater | 3.5 | 1.026 | 100% | — |\n| Carbonate | ~7–10 | 1.05–1.07 | ~50% | CaCO₃ (aragonite), Fe₂O₃ |\n| Gypsum | ~13–25 | 1.10–1.21 | ~20% → 10% | CaSO₄·2H₂O |\n| Halite | 25.7–29 | 1.21–1.25 | ~10% → 2% | NaCl |\n| Bittern | >29–30 | >1.26 | <2% | MgSO₄·7H₂O (epsomite), KCl·MgCl₂·6H₂O (carnallite), MgCl₂ |\n\n- About **70–75 percent of the NaCl** precipitates between 25.7 and 29 °Bé, while Mg²⁺ stays below saturation. Pushing evaporation to 30–32 °Bé recovers a little more NaCl but co-precipitates magnesium sulfate and chloride.\n\n### 3. Why Magnesium Bittern Must Be Separated\n- **Taste:** Mg²⁺ and SO₄²⁻ give a sharp bitter, astringent note (*kaippu*), hence the Tamil name *kaippu-neer* ('bitter water') for bittern.\n- **Hygroscopy:** MgCl₂ is deliquescent (critical relative humidity ~33 percent, against ~75 percent for pure NaCl), so magnesium-contaminated salt pulls in moisture, weeps and cakes on the monsoon road.\n- **Washing:** Ancient practice of rinsing heaps with saturated brine, or letting windrows drain on the bund for days, leaches the thin intercrystalline film of bittern while barely dissolving the halite. This is the same principle as modern brine washing.\n\n### 4. Crystal Habit & Purity Indicators\n- Slow surface evaporation gives **hopper crystals**, hollow inverted pyramids that float on the brine. Bottom growth gives compact cubes.\n- Large, clear, 'dry-rustling' cubes indicated low magnesium. Small, sticky, grey crystals indicated late harvest or gypsum carry-over.\n- Bittern itself was a resource: a source of epsom-like purgative salts and of *nigari*-type magnesium coagulants, and in modern times of bromine and potash.\n"
  },
  {
    "slug": "concept-sangam-uman-kudi-nomadic-caravan-kinship-and-uppum-nellum-ner-kallu-barter-economics",
    "file": "concept-sangam-uman-kudi-nomadic-caravan-kinship-and-uppum-nellum-ner-kallu-barter-economics.md",
    "category": "concept",
    "name_en": "Sangam Uman-Kudi Nomadic Caravan Kinship & Uppum Nellum Ner-Kallu Barter Economics",
    "name_ta": "சங்ககால உமண் குடி நாடோடிச் சாத்து உறவுமுறை மற்றும் 'உப்பும் நெல்லும் நேர்' கல்லுப்பு பண்டமாற்றுப் பொருளியல்",
    "era": "Sangam Era",
    "year_start": -300,
    "year_end": 300,
    "thinai": "palai",
    "summary_en": "Kinship and exchange logic of the Uman-kudi: whole families (umanar men, umatti women and children) living on the move with their carts, clan-endogamous caravan kin-groups pooling bullocks and risk, and the Uppum nellum ner-kallu rule from Akananuru 140 and 390 setting white crystal salt (ven-kal uppu) at par with paddy measure for measure as a fair-price anchor across thinai.",
    "summary_ta": "உமண் குடியின் உறவுமுறையும் பண்டமாற்று நெறியும்: வண்டிகளிலேயே வாழ்ந்த உமணர், உமட்டியர், குழந்தைகள் அடங்கிய நாடோடிக் குடும்பங்கள், எருதுகளையும் இடரையும் பகிர்ந்த குலச் சாத்துகள், அகநானூறு 140, 390 கூறும் 'நெல்லும் உப்பும் நேரே' எனும் வெண்கல் உப்பு-நெல் சமமதிப்பு விதி.",
    "sources": [
      "Akananuru 140 (Ammuvanar)",
      "Akananuru 390",
      "Sirupanarruppadai 55-64",
      "Kurunthogai 269"
    ],
    "content": "---\nslug: concept-sangam-uman-kudi-nomadic-caravan-kinship-and-uppum-nellum-ner-kallu-barter-economics\ncategory: concept\nname_en: Sangam Uman-Kudi Nomadic Caravan Kinship & Uppum Nellum Ner-Kallu Barter Economics\nname_ta: சங்ககால உமண் குடி நாடோடிச் சாத்து உறவுமுறை மற்றும் 'உப்பும் நெல்லும் நேர்' கல்லுப்பு பண்டமாற்றுப் பொருளியல்\nera: Sangam Era\nyear_start: -300\nyear_end: 300\nthinai: palai\nsummary_en: Kinship and exchange logic of the Uman-kudi: whole families (umanar men, umatti women and children) living on the move with their carts, clan-endogamous caravan kin-groups pooling bullocks and risk, and the Uppum nellum ner-kallu rule from Akananuru 140 and 390 setting white crystal salt (ven-kal uppu) at par with paddy measure for measure as a fair-price anchor across thinai.\nsummary_ta: உமண் குடியின் உறவுமுறையும் பண்டமாற்று நெறியும்: வண்டிகளிலேயே வாழ்ந்த உமணர், உமட்டியர், குழந்தைகள் அடங்கிய நாடோடிக் குடும்பங்கள், எருதுகளையும் இடரையும் பகிர்ந்த குலச் சாத்துகள், அகநானூறு 140, 390 கூறும் 'நெல்லும் உப்பும் நேரே' எனும் வெண்கல் உப்பு-நெல் சமமதிப்பு விதி.\nsources:\n  - Akananuru 140 (Ammuvanar)\n  - Akananuru 390\n  - Sirupanarruppadai 55-64\n  - Kurunthogai 269\n---\n\n# Sangam Uman-Kudi Nomadic Caravan Kinship & Uppum Nellum Ner-Kallu Barter Economics\n\nThe *Uman-kudi* (உமண் குடி) is the earliest mobile trading kin-group in Tamil literature. Its economics cannot be separated from its kinship. The caravan was a household on wheels, and the fair-price rule it carried, *uppum nellum ner* ('salt and paddy, equal'), was a moral norm as well as a market rate.\n\n### 1. Families on the Move\n- Sirupanarruppadai shows the Umanar travelling **with wives and children in the carts**. The *umatti* (உமட்டி) rides with a child on her hip, and a pet monkey plays with the cart's fittings while the bullocks plod on.\n- Women were the salespeople. In Akananuru 140, a young umatti walks the lanes of a paddy village calling out the price of salt, and the poem turns on the young man's longing for her.\n- Children learned route, measure and bullock husbandry on the road. Births, marriages and deaths happened along the circuit, with recognised camp-sites serving as the clan's ritual ground.\n\n### 2. Caravan Kinship Structure\n- A sattu was formed from **clan-linked households** who pooled bullocks, carts, spare axles and armed escorts. Marriages within the caravan network kept capital (draught animals, cart timber, route rights) inside the group.\n- A senior leader (*sattu-thalaivan*) negotiated tolls with *palai* chieftains and fort-keepers, and decided halt sites and water rights.\n- Risk was mutualised: if a cart broke or bullocks died, kin redistributed loads. Losses to robbers on *palai* tracks are a recurring Sangam motif and the reason for armed escort.\n\n### 3. Uppum Nellum Ner-Kallu: The Parity Rule\n- Akananuru 140 records the call **'nellum uppum nere, uririr kolliro'** ('paddy and salt are equal, villagers, will you take it?'). Akananuru 390 gives the parallel phrase **'nellin nere ven-kal uppu'** (white stone-salt equal to paddy).\n- *Ven-kal uppu* (வெண்கல் உப்பு, 'white-stone salt') names the hard, coarse crystal salt of the pans. *Ner* (நேர்) means 'equal, straight, fair'. So **'uppum nellum ner-kallu'** packs the whole contract into one phrase: crystal salt and paddy, exchanged one measure for one measure.\n- **Why parity was stable:** salt cost little at the pan but much to carry, and paddy cost little in the delta but was scarce on the coast and the dry upland. A one-to-one *volume* rate (by marakkal), not a weight rate, roughly balanced the coastal salt surplus against the inland grain surplus once transport was priced in. It also gave a focal price that needed no coinage and no haggling between strangers from different *thinai*.\n- **Seasonal deviations:** in lean months or far inland, poems and later records imply premiums, such as salt for more than its measure of grain. The *ner* rule acted as an ethical anchor that was invoked to shame overcharging, not as a fixed price.\n\n### 4. Economic Significance\n- Salt-paddy parity made salt a quasi-currency of the *ainthinai* system. Pepper, honey, hides and venison were all quoted against it in upland exchange.\n- The Umanar thus linked *neithal* (coast), *marutham* (delta) and *kurinji/mullai* (hills and pasture) into one exchange circuit centuries before regular coinage reached villages.\n"
  },
  {
    "slug": "concept-siddha-indu-uppu-and-samuthira-uppu-mineral-therapeutics-and-digestive-homeostasis",
    "file": "concept-siddha-indu-uppu-and-samuthira-uppu-mineral-therapeutics-and-digestive-homeostasis.md",
    "category": "concept",
    "name_en": "Siddha Indu Uppu & Samuthira Uppu Mineral Therapeutics & Digestive Homeostasis",
    "name_ta": "சித்த மருத்துவத்தில் இந்துப்பு மற்றும் சமுத்திர உப்பு கனிம மருந்தியல் மற்றும் செரிமானச் சமநிலை",
    "era": "Medieval to Modern Era",
    "year_start": 600,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Siddha pharmacology of salts: Indu uppu (Sindhu rock salt, mined halite) prized as cooling and tridosha-balancing, versus Samuthira uppu (solar sea salt, kalluppu) classed as heating and Kapha-cutting; uvarppu as one of the six tastes (arusuvai), salt as anupanam vehicle in Thirikadugu and digestive chooranams, and the physiology of chloride for gastric HCl, sodium-glucose co-transport and electrolyte homeostasis.",
    "summary_ta": "சித்த மருத்துவத்தில் உப்பு வகைகள்: குளிர்ச்சி தரும், முக்குற்றம் சமன்செய்யும் இந்துப்பு (சிந்து மலை உப்பு) மற்றும் வெப்பம் தரும், கபம் அறுக்கும் சமுத்திர உப்பு (கல்லுப்பு); அறுசுவையில் உவர்ப்பு, திரிகடுகு சூரணங்களில் உப்பு அனுபானம், இரைப்பை அமிலம் மற்றும் மின்பகுபொருள் சமநிலை.",
    "sources": [
      "Pathartha Guna Chinthamani (Uppu varga)",
      "Gunapadam: Thathu Jeeva Vaguppu",
      "Siddha Formulary of India",
      "Guyton & Hall, Textbook of Medical Physiology (gastric secretion)"
    ],
    "content": "---\nslug: concept-siddha-indu-uppu-and-samuthira-uppu-mineral-therapeutics-and-digestive-homeostasis\ncategory: concept\nname_en: Siddha Indu Uppu & Samuthira Uppu Mineral Therapeutics & Digestive Homeostasis\nname_ta: சித்த மருத்துவத்தில் இந்துப்பு மற்றும் சமுத்திர உப்பு கனிம மருந்தியல் மற்றும் செரிமானச் சமநிலை\nera: Medieval to Modern Era\nyear_start: 600\nyear_end: 2026\nthinai: marutham\nsummary_en: Siddha pharmacology of salts: Indu uppu (Sindhu rock salt, mined halite) prized as cooling and tridosha-balancing, versus Samuthira uppu (solar sea salt, kalluppu) classed as heating and Kapha-cutting; uvarppu as one of the six tastes (arusuvai), salt as anupanam vehicle in Thirikadugu and digestive chooranams, and the physiology of chloride for gastric HCl, sodium-glucose co-transport and electrolyte homeostasis.\nsummary_ta: சித்த மருத்துவத்தில் உப்பு வகைகள்: குளிர்ச்சி தரும், முக்குற்றம் சமன்செய்யும் இந்துப்பு (சிந்து மலை உப்பு) மற்றும் வெப்பம் தரும், கபம் அறுக்கும் சமுத்திர உப்பு (கல்லுப்பு); அறுசுவையில் உவர்ப்பு, திரிகடுகு சூரணங்களில் உப்பு அனுபானம், இரைப்பை அமிலம் மற்றும் மின்பகுபொருள் சமநிலை.\nsources:\n  - Pathartha Guna Chinthamani (Uppu varga)\n  - Gunapadam: Thathu Jeeva Vaguppu\n  - Siddha Formulary of India\n  - Guyton & Hall, Textbook of Medical Physiology (gastric secretion)\n---\n\n# Siddha Indu Uppu & Samuthira Uppu Mineral Therapeutics & Digestive Homeostasis\n\nSiddha medicine does not treat 'salt' as one substance. *Gunapadam* (materia medica) lists a family of *uppu* (உப்பு) with distinct taste, potency (*veeryam*) and post-digestive effect (*pirivu*). The two most used are **Indu uppu** (இந்துப்பு) and **Samuthira uppu** (சமுத்திர உப்பு).\n\n### 1. Indu Uppu: Sindhu Rock Salt\n- *Indu / Sindhu uppu* is mined halite from the Salt Range of the Sindhu (Indus) basin. It arrived in Tamilakam via long-distance trade and is pinkish-white from trace iron oxide.\n- Siddha classes it as **seetha veeryam (cooling)**, light and *tridosha-samana* (balancing all three humours). It is the salt of choice in medicines and in the diet of the convalescent, the pregnant and those with Pitta disorders.\n- Mineralogically it is >97 percent NaCl, with trace K, Ca, Mg, sulfate and iron, and **little to no magnesium-chloride bittern**. This fits its 'non-heating, non-weeping' reputation.\n\n### 2. Samuthira Uppu: Solar Sea Salt\n- *Samuthira uppu* (also *kalluppu*, *karuppu-uppu* when unrefined) is the coastal pan salt of the uppalam.\n- Siddha classes it as **ushna veeryam (heating)**, sharp and penetrating. It cuts Kapha (mucus), kindles *agni* (digestive fire) and relieves Vata bloating. In excess it aggravates Pitta, causing burning, thirst and skin eruptions.\n- Its residual magnesium and sulfate (from incomplete bittern drainage) explain the slight bitterness and laxative edge that distinguish it from rock salt.\n\n### 3. Uvarppu Among the Arusuvai\n- In the six-taste doctrine (*arusuvai*), **uvarppu (saltiness)** is made of the elements water and fire (*neer + thee*). It moistens, softens, aids digestion and draws other tastes into the tissues.\n- Overuse of uvarppu is held to cause greying, wrinkling, bleeding disorders and loss of strength, which is a classical warning against excess sodium.\n\n### 4. Therapeutic Uses\n- **Anupanam (vehicle):** Indu uppu is a standard vehicle for digestive powders such as *Thirikadugu chooranam* (dry ginger, pepper, long pepper) and *Asta chooranam*, sharpening appetite and relieving flatulence.\n- **Gargles and nasya:** warm samuthira-uppu water for sore throat, tonsillitis and gum swelling.\n- **Fomentation:** roasted salt in a cloth bundle (*uppu-ottradam*) for joint stiffness and Vata pain.\n- **Preservation:** salt-curing of *oorugai* pickles and *vathal* draws on its antimicrobial osmotic effect.\n\n### 5. Digestive Homeostasis: Physiological Basis\n- **Gastric acid:** parietal cells draw Cl⁻ from plasma to secrete HCl (pH 1–2). Chronic sodium-chloride deficit blunts acid output and protein digestion, which matches the Siddha claim that salt 'kindles agni'.\n- **Absorption:** SGLT1 sodium-glucose co-transport in the small intestine needs luminal Na⁺. This is why salt plus jaggery or rice water (*kanji*) is an effective traditional rehydration remedy.\n- **Electrolyte balance:** Na⁺/K⁺ balance governs extracellular fluid volume and nerve conduction. Rock salt's slightly lower sodium and trace potassium content make it the gentler daily salt in Siddha dietetics.\n"
  },
  {
    "slug": "artifact-wooden-salt-scrapers-woven-palm-leaf-salt-baskets-and-shallow-clay-crystallizer-pans",
    "file": "artifact-wooden-salt-scrapers-woven-palm-leaf-salt-baskets-and-shallow-clay-crystallizer-pans.md",
    "category": "artifact",
    "name_en": "Wooden Salt Scrapers, Woven Palm-Leaf Salt Baskets & Shallow Clay Crystallizer Pans",
    "name_ta": "மர உப்புவாரிப் பலகைகள், பனையோலை உப்புக் கூடைகள் மற்றும் ஆழமற்ற களிமண் படிகப் பாத்திகள்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "neithal",
    "summary_en": "The material toolkit of the uppalar: T-shaped wooden salt scrapers and long-handled plank rakes (uppu-palagai) of non-rusting palmyra and neem wood, tightly woven palmyra-leaf head baskets (olai-koodai) that drain bittern as salt is carried, and shallow rammed-clay crystallizer pans 10 to 15 cm deep with puddled clay floors and low mud bunds.",
    "summary_ta": "உப்பளத் தொழிலாளரின் கருவிகள்: துருப்பிடிக்காத பனை, வேப்ப மரத்தாலான T வடிவ உப்புவாரிப் பலகைகள், கைப்புநீர் வடியும் நெருக்கமான பனையோலைத் தலைக்கூடைகள், பதினைந்து செ.மீ. ஆழமுள்ள மிதித்துப் பதமாக்கிய களிமண் படிகப் பாத்திகள்.",
    "sources": [
      "Perumpanarruppadai 29-65",
      "Narrinai neithal-thinai poems on uppalam labour",
      "Arikamedu and Alagankulam excavation reports (coastal craft assemblages)"
    ],
    "content": "---\nslug: artifact-wooden-salt-scrapers-woven-palm-leaf-salt-baskets-and-shallow-clay-crystallizer-pans\ncategory: artifact\nname_en: Wooden Salt Scrapers, Woven Palm-Leaf Salt Baskets & Shallow Clay Crystallizer Pans\nname_ta: மர உப்புவாரிப் பலகைகள், பனையோலை உப்புக் கூடைகள் மற்றும் ஆழமற்ற களிமண் படிகப் பாத்திகள்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: neithal\nsummary_en: The material toolkit of the uppalar: T-shaped wooden salt scrapers and long-handled plank rakes (uppu-palagai) of non-rusting palmyra and neem wood, tightly woven palmyra-leaf head baskets (olai-koodai) that drain bittern as salt is carried, and shallow rammed-clay crystallizer pans 10 to 15 cm deep with puddled clay floors and low mud bunds.\nsummary_ta: உப்பளத் தொழிலாளரின் கருவிகள்: துருப்பிடிக்காத பனை, வேப்ப மரத்தாலான T வடிவ உப்புவாரிப் பலகைகள், கைப்புநீர் வடியும் நெருக்கமான பனையோலைத் தலைக்கூடைகள், பதினைந்து செ.மீ. ஆழமுள்ள மிதித்துப் பதமாக்கிய களிமண் படிகப் பாத்திகள்.\nsources:\n  - Perumpanarruppadai 29-65\n  - Narrinai neithal-thinai poems on uppalam labour\n  - Arikamedu and Alagankulam excavation reports (coastal craft assemblages)\n---\n\n# Wooden Salt Scrapers, Woven Palm-Leaf Salt Baskets & Shallow Clay Crystallizer Pans\n\nThe uppalam runs on three simple artifact groups, all built from coastal materials that do not react with brine.\n\n### 1. Wooden Salt Scrapers & Rakes (உப்புவாரிப் பலகை)\n- **T-scraper (uppu-palagai):** a flat plank 45–70 cm wide, mortised at right angles onto a 2–3 m handle. It is pushed across the crystallizer floor to gather crystals without gouging the clay.\n- **Toothed rake (uppu-paarai / varandi):** used first to break the crust of hopper crystals before scraping.\n- **Timber choice:** palmyra (*panai*) heartwood, neem (*vembu*) and babul (*karuvelam*), all dense and brine-tolerant. **No iron edges**, because rust stains salt yellow and iron blades cut the puddled floor.\n- Handles are often bound with coir where the hands grip. Blades are re-trued every season by planing the worn front edge.\n\n### 2. Woven Palm-Leaf Salt Baskets (பனையோலைக் கூடை)\n- **Olai-koodai** head baskets are woven from split young palmyra leaflets in a tight twill. They are open enough to let residual bittern drip out as wet salt is carried, and tight enough to hold crystals.\n- Carriers balance 20–30 kg on a coiled head-pad (*summadu*) between the pan and the salt mound (*uppu-kuvai*).\n- Larger shallow trays (*thattu*) are used for winnowing out sand and gypsum flakes, and lidded palm boxes (*petti*) store fine table salt in the household.\n\n### 3. Shallow Clay Crystallizer Pans (களிமண் படிகப் பாத்தி)\n- Crystallizers are rectangles roughly 10 × 20 m to 30 × 30 m, divided by mud bunds (*varappu*) 30–40 cm high and wide enough to walk on.\n- **Floor build:** the native saline clay is wetted, trodden by feet or bullocks (*mithithal*), rammed with wooden beaters, then rolled with a stone roller until impermeable and glassy. A thin first crop of salt is left as a 'salt floor' so later harvests lift clean.\n- Brine depth is kept at 5–15 cm. Shallower gives faster evaporation but finer, dirtier crystals; deeper gives coarse, cleaner *kalluppu*.\n- Small plank sluices (*madai*) and lined channels move pickle in and drain bittern out to waste ditches.\n"
  },
  {
    "slug": "artifact-heavy-spoked-umanar-bullock-carts-straw-salt-bales-and-terracotta-tally-tokens",
    "file": "artifact-heavy-spoked-umanar-bullock-carts-straw-salt-bales-and-terracotta-tally-tokens.md",
    "category": "artifact",
    "name_en": "Heavy Spoked Umanar Bullock Carts, Straw Salt Bales & Terracotta Tally Tokens",
    "name_ta": "ஆரக்கால் உமணர் எருதுவண்டிகள், வைக்கோல் உப்பு மூட்டைகள் மற்றும் சுடுமண் கணக்குச் சில்லுகள்",
    "era": "Sangam Era to Early Modern Era",
    "year_start": -300,
    "year_end": 1850,
    "thinai": "palai",
    "summary_en": "Material culture of the salt caravan: heavy spoked-wheel saagadam carts with iron-tyred felloes, acacia axles and achaani linchpins; straw-and-palm-mat salt bales (vaikkol uppu-mootai) bound with coir; and fired terracotta tally tokens, discs and notched counters used by Umanar caravan leaders to keep count of bales, tolls and barter credit.",
    "summary_ta": "உப்புச் சாத்தின் பொருள் பண்பாடு: இரும்புப் பட்டை பூட்டிய ஆரக்கால் சகடங்கள், கருவேல அச்சும் அச்சாணியும், கயிற்றால் கட்டிய வைக்கோல் பனைப்பாய் உப்பு மூட்டைகள், மூட்டை, சுங்கம், கடன் கணக்கு வைக்கப் பயன்பட்ட சுடுமண் கணக்குச் சில்லுகள்.",
    "sources": [
      "Perumpanarruppadai 46-65",
      "Tirukkural 475 (peeli-pei saagadam achiru)",
      "Kodumanal and Alagankulam excavation reports (terracotta discs and gamesmen)"
    ],
    "content": "---\nslug: artifact-heavy-spoked-umanar-bullock-carts-straw-salt-bales-and-terracotta-tally-tokens\ncategory: artifact\nname_en: Heavy Spoked Umanar Bullock Carts, Straw Salt Bales & Terracotta Tally Tokens\nname_ta: ஆரக்கால் உமணர் எருதுவண்டிகள், வைக்கோல் உப்பு மூட்டைகள் மற்றும் சுடுமண் கணக்குச் சில்லுகள்\nera: Sangam Era to Early Modern Era\nyear_start: -300\nyear_end: 1850\nthinai: palai\nsummary_en: Material culture of the salt caravan: heavy spoked-wheel saagadam carts with iron-tyred felloes, acacia axles and achaani linchpins; straw-and-palm-mat salt bales (vaikkol uppu-mootai) bound with coir; and fired terracotta tally tokens, discs and notched counters used by Umanar caravan leaders to keep count of bales, tolls and barter credit.\nsummary_ta: உப்புச் சாத்தின் பொருள் பண்பாடு: இரும்புப் பட்டை பூட்டிய ஆரக்கால் சகடங்கள், கருவேல அச்சும் அச்சாணியும், கயிற்றால் கட்டிய வைக்கோல் பனைப்பாய் உப்பு மூட்டைகள், மூட்டை, சுங்கம், கடன் கணக்கு வைக்கப் பயன்பட்ட சுடுமண் கணக்குச் சில்லுகள்.\nsources:\n  - Perumpanarruppadai 46-65\n  - Tirukkural 475 (peeli-pei saagadam achiru)\n  - Kodumanal and Alagankulam excavation reports (terracotta discs and gamesmen)\n---\n\n# Heavy Spoked Umanar Bullock Carts, Straw Salt Bales & Terracotta Tally Tokens\n\nThree artifact classes defined the Umanar on the road: the cart, the bale and the token.\n\n### 1. Heavy Spoked Bullock Carts (சகடம் / Saagadam)\n- **Wheels:** large spoked wheels 1.2–1.5 m in diameter, with 10–14 radial spokes (*aarakkal*) mortised into a turned hub (*kudam*) and a rim of curved felloe segments (*vattai*). From the early historic period onward the rim was bound with a **shrunk-on iron tyre** that the village smith fitted hot.\n- **Axle & linchpin:** a single fixed axle (*achu*) of babul (*karuvelam*) or tamarind heartwood, greased with castor oil or animal fat, with the wheel held by an iron or hardwood **linchpin (*achaani*)**. Tirukkural 475 uses the image of an axle overloaded with peacock feathers to warn against overloading. Spare axles were standard caravan kit.\n- **Body:** a long, narrow bed with side-rails of bamboo, a yoke (*nugam*) for two bullocks, and a matting canopy (*koodu*) at the front under which the family travelled.\n- **Payload:** about 0.8–1.2 tonnes per cart over level ground.\n\n### 2. Straw Salt Bales (வைக்கோல் உப்பு மூட்டை)\n- Salt was rammed into **cylinders of woven palmyra or date-palm matting**, padded inside with **paddy straw (*vaikkol*)**, capped with straw and tied with coir in a criss-cross hitch.\n- A standard bale held about one *kalam* (a dry measure of roughly 100–130 litres). This let the caravan quote stock by bale-count.\n- Straw absorbed dew and kept the outer salt from dissolving, and the palm mat stopped abrasion against cart rails. At halts bales were stacked on stone or log footings.\n\n### 3. Terracotta Tally Tokens (சுடுமண் கணக்குச் சில்லு)\n- Early historic sites along salt routes (Kodumanal, Alagankulam, Arikamedu, Uraiyur) yield large numbers of **fired-clay discs, perforated counters and pottery sherds ground into round tokens**.\n- Alongside gaming and spindle uses, a recurring interpretation is **accounting**: a token per bale or per measure issued, kept on a cord or in a pouch, and moved between pots to track credit owed by each village or toll paid at each fort.\n- Some sherds carry **Tamil-Brahmi owner-marks or graffiti symbols** of the kind found on caravan-route pottery, and these may serve as clan or consignment identifiers.\n"
  },
  {
    "slug": "place-eyilpattinam-marakkanam-ancient-coromandel-saltern-and-umanar-haven",
    "file": "place-eyilpattinam-marakkanam-ancient-coromandel-saltern-and-umanar-haven.md",
    "category": "place",
    "name_en": "Eyilpattinam-Marakkanam: Ancient Coromandel Saltern & Umanar Haven",
    "name_ta": "எயிற்பட்டினம்-மரக்காணம்: பண்டைக் கோரமண்டல் உப்பளம் மற்றும் உமணர் புகலிடம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "neithal",
    "summary_en": "Eyilpattinam, the walled port of Oymanadu praised in Sirupanarruppadai and identified with Ptolemy's Sopatma near modern Marakkanam on the Kaliveli backwater, as a staging haven where Coromandel saltern output was loaded onto Umanar bullock-cart caravans bound up the Palar and Ponnaiyar valleys, and where uppalam fields still cover thousands of acres today.",
    "summary_ta": "சிறுபாணாற்றுப்படை போற்றும் ஓய்மா நாட்டின் மதில்சூழ் துறைமுகமான எயிற்பட்டினம் (இன்றைய மரக்காணம், கழுவேலி உப்பங்கழி): கோரமண்டல் உப்பளங்களின் வெண்ணுப்பு உமணர் வண்டிச் சாத்துகளில் பாலாறு, பெண்ணையாறு வழியே உள்நாட்டுக்குக் கொண்டுசெல்லப்பட்ட உமணர் தங்குதளம்.",
    "sources": [
      "Sirupanarruppadai 152-163 (Eyirpattinam of Nalliyakodan)",
      "Ptolemy, Geographia VII.1 (Sopatma)",
      "Periplus Maris Erythraei 60",
      "Villupuram District Gazetteer"
    ],
    "content": "---\nslug: place-eyilpattinam-marakkanam-ancient-coromandel-saltern-and-umanar-haven\ncategory: place\nname_en: Eyilpattinam-Marakkanam: Ancient Coromandel Saltern & Umanar Haven\nname_ta: எயிற்பட்டினம்-மரக்காணம்: பண்டைக் கோரமண்டல் உப்பளம் மற்றும் உமணர் புகலிடம்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: neithal\nsummary_en: Eyilpattinam, the walled port of Oymanadu praised in Sirupanarruppadai and identified with Ptolemy's Sopatma near modern Marakkanam on the Kaliveli backwater, as a staging haven where Coromandel saltern output was loaded onto Umanar bullock-cart caravans bound up the Palar and Ponnaiyar valleys, and where uppalam fields still cover thousands of acres today.\nsummary_ta: சிறுபாணாற்றுப்படை போற்றும் ஓய்மா நாட்டின் மதில்சூழ் துறைமுகமான எயிற்பட்டினம் (இன்றைய மரக்காணம், கழுவேலி உப்பங்கழி): கோரமண்டல் உப்பளங்களின் வெண்ணுப்பு உமணர் வண்டிச் சாத்துகளில் பாலாறு, பெண்ணையாறு வழியே உள்நாட்டுக்குக் கொண்டுசெல்லப்பட்ட உமணர் தங்குதளம்.\nsources:\n  - Sirupanarruppadai 152-163 (Eyirpattinam of Nalliyakodan)\n  - Ptolemy, Geographia VII.1 (Sopatma)\n  - Periplus Maris Erythraei 60\n  - Villupuram District Gazetteer\n---\n\n# Eyilpattinam-Marakkanam: Ancient Coromandel Saltern & Umanar Haven\n\n**Coordinates:** `12.19° N, 79.95° E` (Marakkanam), on the north shore of the Kaliveli lagoon outlet\n**Landscape:** *Neithal* backwater coast with lagoon, sand barrier and saline clay flats\n**Modern District:** Villupuram, Tamil Nadu\n\n### 1. Sangam Eyilpattinam\n- Sirupanarruppadai, sung for the Oymanadu chieftain **Nalliyakodan**, describes **Eyirpattinam (எயிற்பட்டினம், 'walled port')** as a coastal town where the bard on the road is fed and sheltered. Its harbour imagery of the neithal shore, salt-field workers and boats places it among the period's working salt ports.\n- Ptolemy's **Sopatma** and the Periplus's port of the same name on the Coromandel run are widely identified with this Marakkanam–Eyilpattinam stretch, a place where local craft ('sangara' rafts and coasters) traded along the shore.\n\n### 2. Saltern Geography\n- The **Kaliveli backwater**, one of the largest coastal wetlands in peninsular India, opens to the sea through the Marakkanam–Yedayanthittu channel. Its brackish margins and sun-baked clay flats are ideal uppalam terrain: impermeable soil, strong April–September land winds, low rainfall in the evaporation season and tidal water at the doorstep.\n- Today the **Marakkanam salterns cover several thousand acres** and remain one of Tamil Nadu's main sea-salt centres after Thoothukudi. They continue a production landscape attested in medieval Chola and Pallava inscriptions mentioning salt pans of the area.\n\n### 3. The Umanar Haven\n- Eyilpattinam was a **staging haven for salt caravans**. Umanar camps lay on the dry ridges behind the pans, where bullocks grazed, carts were repaired and bales were packed.\n- From here caravans fanned **inland up the Palar and Ponnaiyar (Thenpennai) valleys** to Kanchipuram, Thiruvannamalai, the Javadi foothills and onward to Kongu, returning with paddy, millet, cotton and hill produce.\n- The town's later Muslim-Marakkayar maritime community, temple endowments and colonial salt-cess stations layered over this caravan base and preserved Marakkanam's role as a salt-and-cart interchange into the modern period.\n"
  },
  {
    "slug": "institution-uman-guild-confederacies-and-coastal-saltern-tenure-assemblies",
    "file": "institution-uman-guild-confederacies-and-coastal-saltern-tenure-assemblies.md",
    "category": "institution",
    "name_en": "Uman Guild Confederacies & Coastal Saltern Tenure Assemblies",
    "name_ta": "உமண் வணிகக் குழுக் கூட்டமைப்புகள் மற்றும் கடற்கரை உப்பள உரிமை மன்றங்கள்",
    "era": "Sangam Era to Early Modern Era",
    "year_start": -200,
    "year_end": 1800,
    "thinai": "neithal",
    "summary_en": "Governance of the salt economy: confederacies of Uman caravan guilds bound by route compacts, shared toll agreements and mutual escort, alongside coastal saltern tenure assemblies of pan-holding uppalar families that allotted pan plots (uppalam-pangu), scheduled tidal sluice turns, and settled royal salt dues and temple endowments recorded in Pallava and Chola epigraphs.",
    "summary_ta": "உப்புப் பொருளாதார ஆட்சிமுறை: வழித்தட உடன்படிக்கை, சுங்க ஒப்பந்தம், காவல் துணை ஆகியவற்றால் இணைந்த உமண் சாத்துக் கூட்டமைப்புகள்; உப்பளப் பங்கு ஒதுக்குதல், மடைநீர் முறை நிர்ணயம், அரச உப்புவரி மற்றும் கோயில் நிவந்தம் தீர்த்த கடற்கரை உப்பள உரிமை மன்றங்கள்.",
    "sources": [
      "South Indian Inscriptions (Pallava and Chola salt-pan grants)",
      "Kayalpattinam and Marakkanam epigraphs on salt measures",
      "Karashima, South Indian History and Society"
    ],
    "content": "---\nslug: institution-uman-guild-confederacies-and-coastal-saltern-tenure-assemblies\ncategory: institution\nname_en: Uman Guild Confederacies & Coastal Saltern Tenure Assemblies\nname_ta: உமண் வணிகக் குழுக் கூட்டமைப்புகள் மற்றும் கடற்கரை உப்பள உரிமை மன்றங்கள்\nera: Sangam Era to Early Modern Era\nyear_start: -200\nyear_end: 1800\nthinai: neithal\nsummary_en: Governance of the salt economy: confederacies of Uman caravan guilds bound by route compacts, shared toll agreements and mutual escort, alongside coastal saltern tenure assemblies of pan-holding uppalar families that allotted pan plots (uppalam-pangu), scheduled tidal sluice turns, and settled royal salt dues and temple endowments recorded in Pallava and Chola epigraphs.\nsummary_ta: உப்புப் பொருளாதார ஆட்சிமுறை: வழித்தட உடன்படிக்கை, சுங்க ஒப்பந்தம், காவல் துணை ஆகியவற்றால் இணைந்த உமண் சாத்துக் கூட்டமைப்புகள்; உப்பளப் பங்கு ஒதுக்குதல், மடைநீர் முறை நிர்ணயம், அரச உப்புவரி மற்றும் கோயில் நிவந்தம் தீர்த்த கடற்கரை உப்பள உரிமை மன்றங்கள்.\nsources:\n  - South Indian Inscriptions (Pallava and Chola salt-pan grants)\n  - Kayalpattinam and Marakkanam epigraphs on salt measures\n  - Karashima, South Indian History and Society\n---\n\n# Uman Guild Confederacies & Coastal Saltern Tenure Assemblies\n\nSalt making and salt carrying were run by two linked institutions: on the shore, **saltern tenure assemblies** that governed who worked which pan and when; on the road, **Uman guild confederacies** that governed who carried salt where, and on what terms.\n\n### 1. Coastal Saltern Tenure Assemblies (உப்பள உரிமை மன்றம்)\n- **Pan shares (uppalam-pangu):** a saltern block was held collectively by pan-working families. Plots of crystallizers and their share of reservoir water were allotted by hereditary right and re-confirmed at an annual assembly.\n- **Sluice rota (madai-murai):** because all pans drew on one tidal intake, the assembly set the order and duration of sluice opening at each spring tide. It also fined families who drew out of turn or let bittern run into a neighbour's condenser.\n- **Common works:** the assembly organised collective labour for desilting feeder creeks, rebuilding the sea bund after cyclones and re-puddling reservoir floors before the season.\n- **Dues:** inscriptions from Pallava and Chola times record salt pans granted or taxed, with a share of salt or its value paid to the crown or assigned to temple lamps and feeding. Later epigraphs mention salt measured by a standard local measure at the pan before release. The assembly was the collecting and answerable body.\n\n### 2. Uman Guild Confederacies (உமண் கூட்டமைப்பு)\n- Individual caravans (*sattu*) were federated through **kin and route compacts**: groups using the same corridor agreed on halting grounds, watering order at tanks, and not undercutting the *ner* (parity) rate in each other's villages.\n- **Toll diplomacy:** confederacies negotiated lump toll agreements with chieftains and fort-keepers on passes and fords, so a single payment covered all member carts.\n- **Mutual escort and insurance:** member caravans travelled in combined convoys across bandit-prone *palai* tracts, and loss of carts or bullocks was made good from a common contribution.\n- **Supply contracts with saltern assemblies:** at Eyilpattinam–Marakkanam and similar havens, confederacies held standing rights to lift salt after each harvest, sometimes advancing grain to pan families against future crop. This tied coast and caravan into one credit system.\n\n### 3. Continuity\n- The pattern of shore assemblies plus road confederacies survived into the Nayaka and early colonial periods, when *uppu-vanigar* merchant bodies and caravan headmen dealt with East India Company salt monopolies. It was ended only by the 1805–1880 government salt regime.\n"
  },
  {
    "slug": "text-sangam-narrinai-and-akanannuru-poetry-on-umanar-caravans-and-saltern-pan-landscapes",
    "file": "text-sangam-narrinai-and-akanannuru-poetry-on-umanar-caravans-and-saltern-pan-landscapes.md",
    "category": "text",
    "name_en": "Sangam Narrinai & Akanannuru Poetry on Umanar Caravans & Saltern Pan Landscapes",
    "name_ta": "உமணர் சாத்துகளும் உப்பளக் காட்சிகளும் பற்றிய சங்க நற்றிணை மற்றும் அகநானூற்றுப் பாடல்கள்",
    "era": "Sangam Era",
    "year_start": -200,
    "year_end": 300,
    "thinai": "neithal",
    "summary_en": "Literary corpus of the salt landscape: Narrinai neithal-thinai poems where white salt mounds, brackish kazhi lagoons and pan-workers frame lovers' separation; Akanannuru 140 by Ammuvanar with the umatti salt-seller's cry nellum uppum nere; Akanannuru 390 on white-stone salt equal to paddy; and Sirupanarruppadai's Umanar carts with women, children and a playful monkey rolling inland.",
    "summary_ta": "உப்பள நிலக்காட்சி பற்றிய இலக்கியத் தொகுப்பு: வெண்ணுப்புக் குவியல், உப்பங்கழி, உப்பளத் தொழிலாளர் பின்னணியில் பிரிவைப் பாடும் நற்றிணை நெய்தல் பாடல்கள்; அம்மூவனாரின் அகநானூறு 140 'நெல்லும் உப்பும் நேரே'; அகநானூறு 390; குழந்தைகளுடனும் குரங்குடனும் செல்லும் உமணர் வண்டிகளைச் சொல்லும் சிறுபாணாற்றுப்படை.",
    "sources": [
      "Akananuru 140 (Ammuvanar)",
      "Akananuru 390",
      "Narrinai (neithal-thinai poems)",
      "Sirupanarruppadai 55-64",
      "Kurunthogai 269"
    ],
    "content": "---\nslug: text-sangam-narrinai-and-akanannuru-poetry-on-umanar-caravans-and-saltern-pan-landscapes\ncategory: text\nname_en: Sangam Narrinai & Akanannuru Poetry on Umanar Caravans & Saltern Pan Landscapes\nname_ta: உமணர் சாத்துகளும் உப்பளக் காட்சிகளும் பற்றிய சங்க நற்றிணை மற்றும் அகநானூற்றுப் பாடல்கள்\nera: Sangam Era\nyear_start: -200\nyear_end: 300\nthinai: neithal\nsummary_en: Literary corpus of the salt landscape: Narrinai neithal-thinai poems where white salt mounds, brackish kazhi lagoons and pan-workers frame lovers' separation; Akanannuru 140 by Ammuvanar with the umatti salt-seller's cry nellum uppum nere; Akanannuru 390 on white-stone salt equal to paddy; and Sirupanarruppadai's Umanar carts with women, children and a playful monkey rolling inland.\nsummary_ta: உப்பள நிலக்காட்சி பற்றிய இலக்கியத் தொகுப்பு: வெண்ணுப்புக் குவியல், உப்பங்கழி, உப்பளத் தொழிலாளர் பின்னணியில் பிரிவைப் பாடும் நற்றிணை நெய்தல் பாடல்கள்; அம்மூவனாரின் அகநானூறு 140 'நெல்லும் உப்பும் நேரே'; அகநானூறு 390; குழந்தைகளுடனும் குரங்குடனும் செல்லும் உமணர் வண்டிகளைச் சொல்லும் சிறுபாணாற்றுப்படை.\nsources:\n  - Akananuru 140 (Ammuvanar)\n  - Akananuru 390\n  - Narrinai (neithal-thinai poems)\n  - Sirupanarruppadai 55-64\n  - Kurunthogai 269\n---\n\n# Sangam Narrinai & Akanannuru Poetry on Umanar Caravans & Saltern Pan Landscapes\n\nSangam poetry is the oldest surviving witness to the Tamil salt economy. The salt pan and the salt cart are not just set-dressing. They carry the *neithal* mood of waiting and lament (*irangal*) and the *palai* mood of separation on the road.\n\n### 1. Akanannuru 140 (Ammuvanar): The Salt-Seller's Cry\n- A young umatti from a salt-carting family walks down a paddy village street and calls: **'nellum uppum nere; uririr kolliro'** ('paddy and salt are equal; villagers, will you buy?').\n- The hero, smitten, follows her through the lanes. The poem's love plot depends on the commercial cry, which makes it the classic textual source for **salt-paddy parity** and for women as the Umanar's traders.\n- It also sketches the carts parked outside the village and the bullocks resting, an ethnographic snapshot of a caravan halt.\n\n### 2. Akanannuru 390: White-Stone Salt Equal to Paddy\n- The parallel line **'nellin nere ven-kal uppu'** ('white-stone salt equal to paddy') again shows a salt-girl selling in a settled street.\n- The adjective *ven-kal* (white stone) points to coarse crystal pan salt, the *kalluppu* of the uppalam. This is the root of the phrase *uppum nellum ner-kallu*.\n\n### 3. Narrinai: The Saltern Pan Landscape\n- Narrinai's neithal poems fill the shore with **heaped white salt (*ven-uppu kuvai*)**, brackish creeks (*kazhi*), screw-pine (*thazhai*) hedges, herons over the pans and the **uppalar who 'grow salt without ploughing'**. That image of crops without ploughs recurs as a mark of the neithal economy.\n- Salt-field workers and Umanar departing with laden carts serve as metaphors for the beloved's going away and the heroine's dried-up tears 'like salt left on the pan'.\n\n### 4. Sirupanarruppadai 55-64 & Kurunthogai 269\n- Sirupanarruppadai pictures the **Umanar's carts rolling through the palai**: the umatti with her child, a pet monkey playing with the salt-pan pearl-oyster shells or cart fittings, and lines of bullocks.\n- Kurunthogai 269 alludes to the salt merchant's return and the fair-price ethic of the coastal town.\n\n### 5. Value as Historical Evidence\n- Read with Perumpanarruppadai (salt carts and spare axles) and the Tirukkural axle simile, these poems give a consistent picture: **family-based nomadic salt caravans, volume-parity barter with paddy, and solar crystal salt from neithal pans** in the early centuries CE. Archaeology of salt-route sites is still catching up with this picture.\n"
  }
]

EDGES = [
  [
    "technology-uppalam-marine-tidal-inundation-solar-fractional-crystallization-and-salt-scraping-technology",
    "applies_concept",
    "concept-seawater-halite-fractional-precipitation-and-magnesium-bittern-separation-chemistry",
    "material_culture",
    "Sangam Era to Modern Era",
    "Condenser-to-crystallizer staging follows the gypsum / halite / magnesium bittern precipitation sequence",
    "Usiglio (1849)"
  ],
  [
    "technology-uppalam-marine-tidal-inundation-solar-fractional-crystallization-and-salt-scraping-technology",
    "utilizes_artifact",
    "artifact-wooden-salt-scrapers-woven-palm-leaf-salt-baskets-and-shallow-clay-crystallizer-pans",
    "material_culture",
    "Sangam Era to Modern Era",
    "Dawn salt scraping uses wooden plank scrapers, palm-leaf baskets and rammed-clay crystallizer pans",
    "Perumpanarruppadai"
  ],
  [
    "technology-uppalam-marine-tidal-inundation-solar-fractional-crystallization-and-salt-scraping-technology",
    "located_in",
    "place-eyilpattinam-marakkanam-ancient-coromandel-saltern-and-umanar-haven",
    "material_culture",
    "Sangam Era to Modern Era",
    "Tidal uppalam pans on the Kaliveli backwater at Eyilpattinam-Marakkanam",
    "Villupuram District Gazetteer"
  ],
  [
    "technology-umanar-bullock-cart-caravan-logistics-salt-packing-and-trans-peninsular-barter-technology",
    "utilizes_artifact",
    "artifact-heavy-spoked-umanar-bullock-carts-straw-salt-bales-and-terracotta-tally-tokens",
    "material_culture",
    "Sangam Era to Early Modern Era",
    "Caravans run on spoked saagadam carts, straw salt bales and terracotta tally counters",
    "Perumpanarruppadai 46-65"
  ],
  [
    "technology-umanar-bullock-cart-caravan-logistics-salt-packing-and-trans-peninsular-barter-technology",
    "applies_concept",
    "concept-sangam-uman-kudi-nomadic-caravan-kinship-and-uppum-nellum-ner-kallu-barter-economics",
    "material_culture",
    "Sangam Era",
    "Caravan logistics executes the uppum nellum ner salt-paddy parity barter through kin-based convoys",
    "Akananuru 140"
  ],
  [
    "technology-umanar-bullock-cart-caravan-logistics-salt-packing-and-trans-peninsular-barter-technology",
    "departs_from",
    "place-eyilpattinam-marakkanam-ancient-coromandel-saltern-and-umanar-haven",
    "material_culture",
    "Sangam Era to Early Modern Era",
    "Umanar caravans loaded salt at the Eyilpattinam haven before heading up the Palar and Ponnaiyar valleys",
    "Sirupanarruppadai"
  ],
  [
    "concept-sangam-uman-kudi-nomadic-caravan-kinship-and-uppum-nellum-ner-kallu-barter-economics",
    "documented_in",
    "text-sangam-narrinai-and-akanannuru-poetry-on-umanar-caravans-and-saltern-pan-landscapes",
    "material_culture",
    "Sangam Era",
    "Akanannuru 140 and 390 record the salt-seller's parity cry and white-stone salt equal to paddy",
    "Akananuru 140, 390"
  ],
  [
    "institution-uman-guild-confederacies-and-coastal-saltern-tenure-assemblies",
    "governs_place",
    "place-eyilpattinam-marakkanam-ancient-coromandel-saltern-and-umanar-haven",
    "material_culture",
    "Pallava-Chola Era",
    "Saltern tenure assemblies allotted pan shares and sluice turns at Marakkanam",
    "South Indian Inscriptions"
  ],
  [
    "institution-uman-guild-confederacies-and-coastal-saltern-tenure-assemblies",
    "organizes_practice",
    "technology-umanar-bullock-cart-caravan-logistics-salt-packing-and-trans-peninsular-barter-technology",
    "material_culture",
    "Sangam Era to Early Modern Era",
    "Uman confederacies set route compacts, joint tolls and mutual escort for salt convoys",
    "Karashima"
  ],
  [
    "concept-seawater-halite-fractional-precipitation-and-magnesium-bittern-separation-chemistry",
    "informs_concept",
    "concept-siddha-indu-uppu-and-samuthira-uppu-mineral-therapeutics-and-digestive-homeostasis",
    "material_culture",
    "Medieval to Modern Era",
    "Residual magnesium bittern explains why Siddha ranks heating sea salt apart from cooling Indu rock salt",
    "Gunapadam"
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
