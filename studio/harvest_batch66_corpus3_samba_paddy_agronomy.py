#!/usr/bin/env python3
"""
Harvester: Batch 66 Corpus 3 - Ancient Cauvery Delta Heirloom Samba Paddy Agronomy & Desi Landrace Conservation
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
        "slug": "technology-cauvery-delta-samba-puddle-transplanting-and-green-leaf-manuring",
        "file": "technology-cauvery-delta-samba-puddle-transplanting-and-green-leaf-manuring.md",
        "category": "technology",
        "name_en": "Cauvery Delta Samba Puddle-Transplanting & Green-Leaf Manuring Technology",
        "name_ta": "காவிரி டெல்டா சம்பா சேற்று உழவு நாற்று நடுவு மற்றும் தழை உரத் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Intensive wet-paddy agro-technology of the long-duration Samba season in the heavy alluvial clays of the Cauvery delta: raising seedlings on raised nursery seedbeds (Naatru-Medai), puddling flooded clay basins into an anaerobic slurry with iron-shod ox ploughs and dragged wooden Parambu levelers, trampling green-leaf manures (Kolingi / Tephrosia purpurea, Sesbania rostrata, Pungam / Pongamia leaves) into the mud to supply nitrogen, and hand-transplanting 25-day-old seedlings in clumps into standing water.",
        "summary_ta": "காவிரி டெல்டாவின் கனமான வண்டல் களிமண் வயல்களில் நீண்ட கால சம்பா பருவத்திற்காக உயர்த்திய நாற்றங்கால் மேடையில் நாற்று வளர்த்து, இரும்புக் கொழு பூட்டிய ஏர்க் கலப்பையால் சேற்று உழவு செய்து, மரப் பரம்புப் பலகையால் சமன் செய்து, கொழிஞ்சி, சித்தகத்தி, புங்கம் தழைகளைச் சேற்றில் மிதித்து அமுக்கித் தழைச்சத்து அளித்து, 25 நாள் நாற்றுகளைத் தேங்கிய நீரில் கையால் நடும் நெல் வேளாண் தொழில்நுட்பம்.",
        "sources": [
            "Tamil Nadu Agricultural University, Crop Production Guide: Samba Rice",
            "Porunararruppadai (Mudathama Kanniyar), lines on Kaveri fields",
            "Madras Presidency Tanjore District Manual (1883)"
        ],
        "content": "# Cauvery Delta Samba Puddle-Transplanting & Green-Leaf Manuring Technology\n\nThe **Samba** season (சம்பா பட்டம்) is the long-duration main crop of the Cauvery (காவிரி) delta: sown in **Aadi-Aavani** (July-August) when the Mettur and Grand Anicut waters arrive, and harvested in **Thai** (January) at Pongal. It is the classic **Marutham** (மருதம்) wet-paddy system.\n\n### 1. Raised Nursery Seedbeds (*நாற்றங்கால் மேடை / Naatru-Medai*)\n- A small corner of the field is puddled, enriched with farmyard manure and ash, and raised into beds about 1 to 1.5 m wide separated by drainage furrows.\n- Soaked seed is incubated in wet gunny or straw bundles for 24 hours until it sprouts (*mulai kattuthal*), then broadcast thickly on the bed.\n\n### 2. Puddling the Clay Basin (*சேற்று உழவு*)\n- The main field is flooded and ploughed three to four times with paired bullocks and an **iron-shod ox plough** (*Kozhu*), working the swelling montmorillonitic clay into a soft, water-tight anaerobic slurry.\n- Puddling destroys soil pores, cutting percolation losses, burying weeds and creating the reduced layer in which paddy roots thrive.\n- A heavy wooden **Parambu** leveling plank, dragged by bullocks with the driver standing on it, smooths the basin so that a uniform 2 to 5 cm sheet of water covers every seedling.\n\n### 3. Green-Leaf Manuring (*தழை உரம்*)\n- Before the final puddling, loppings of **Kolingi** (கொழிஞ்சி, *Tephrosia purpurea*), **Sesbania rostrata** (stem-nodulating daincha), **Pungam** (புங்கம், *Pongamia pinnata*), Erukku (*Calotropis*) and Avarai are spread at 6 to 12 tonnes per hectare and **trampled into the mud by foot** (*thazhai mithithal*).\n- Decomposing leaves release nitrogen, potassium and organic acids within two to three weeks; the Kolingi and Pungam leaves are also bitter, deterring stem borers.\n\n### 4. Hand-Transplanting (*நாற்று நடுவு*)\n- Seedlings are pulled at about **25 days**, bundled (*naatru mudi*), their tips trimmed, and transplanted by lines of women singing **Nadavu Pattu** (planting songs), two to three seedlings per hill at about 20 x 15 cm spacing.\n- Standing water is maintained through tillering; the field is drained ten days before harvest.",
    },
    {
        "slug": "technology-heirloom-seed-selection-straw-pattarai-storage-and-desiccation",
        "file": "technology-heirloom-seed-selection-straw-pattarai-storage-and-desiccation.md",
        "category": "technology",
        "name_en": "Heirloom Seed Selection, Straw Pattarai Storage & Desiccation Technology",
        "name_ta": "பாரம்பரிய விதை நெல் தேர்வு, வைக்கோல் பட்டறை சேமிப்பு மற்றும் உலர்த்தல் தொழில்நுட்பம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Indigenous seed-paddy physiology and storage: selecting the most robust, true-to-type panicles in the standing crop (Kathir-Arikkai), threshing them separately and sun-drying the seed on polished cow-dung-smeared threshing floors (Kalam) until grain moisture falls to about 12 percent, then packing it in tightly bound twisted-straw cylindrical silos (Vaikkol-Pattarai / Morambu) and mud-plastered earthen granaries (Kuthir) layered with neem and Vitex negundo (Nochi) leaves to repel rice weevils and grain moths.",
        "summary_ta": "நிற்கும் பயிரில் உறுதியான, இனத்தூய்மையுள்ள கதிர்களைத் தனியே அரிந்து, சாணம் மெழுகிய களத்தில் விதை நெல்லை ஈரப்பதம் 12 சதவீதம் வரை வெயிலில் உலர்த்தி, முறுக்கிய வைக்கோல் கயிற்றால் இறுகக் கட்டிய உருளை வடிவ வைக்கோல் பட்டறை (மோரம்பு) மற்றும் மண் பூசிய குதிர்களில் வேப்பிலை, நொச்சி இலைகளுடன் அடுக்கி வண்டு, அந்துப்பூச்சித் தாக்குதலைத் தடுக்கும் விதைச் சேமிப்புத் தொழில்நுட்பம்.",
        "sources": [
            "Centre for Indian Knowledge Systems, Traditional Seed Storage Practices of Tamil Nadu",
            "Purananuru (granary and seed-paddy verses)",
            "Nel Jayaraman, Save Our Rice Campaign Field Notes"
        ],
        "content": "# Heirloom Seed Selection, Straw Pattarai Storage & Desiccation Technology\n\nIn a landrace economy the seed is the inheritance. Delta households kept their own **vithai nel** (விதை நெல், seed paddy) from year to year, and the rules for choosing, drying and storing it were exacting.\n\n### 1. Panicle Selection in the Field (*கதிர் அரிக்கை / Kathir-Arikkai*)\n- Before the general harvest, the household elder walks the field and marks the healthiest hills: uniform height, true-to-type grain colour and awn, fully filled heavy panicles, no lodging, no blast or brown-spot lesions.\n- These panicles are cut by hand (*arikkai*) and threshed separately by beating on a stone or log, never under bullock treading, to avoid cracking the embryo.\n- The heaviest grain is further sorted by floating in salt water: chaffy, light seed floats and is discarded.\n\n### 2. Desiccation on the Kalam (*களம் உலர்த்தல்*)\n- The threshing floor (*Kalam*) is beaten hard and smeared with cow-dung slurry until polished. Seed is spread thinly and turned with wooden rakes for three to four sunny days.\n- Dryness is tested by biting a grain: a sharp crack signals about **12 percent moisture**, the safe threshold below which respiration, heating and fungal growth are arrested and germination viability is held for a full year.\n\n### 3. The Straw Silo (*வைக்கோல் பட்டறை / Morambu*)\n- Long paddy straw is twisted into thick ropes (*pirimanai*) and coiled upward on a raised platform into a **circular cylindrical silo**, lined inside with loose straw.\n- Dried seed is poured in with handfuls of dried **neem** (வேப்பிலை) and **Nochi** (நொச்சி, *Vitex negundo*) leaves, and the mouth is sealed with straw and a mud cap. The tightly bound straw buffers humidity while breathing.\n\n### 4. The Mud Granary (*குதிர் / Kuthir*)\n- Larger stocks go into **Kuthir**: tall jars of coiled clay mixed with paddy husk and dung, plastered smooth, set on stones above floor damp and opened by a small bottom spout.\n- Layers of neem leaf, turmeric or ash deter the rice weevil (*Sitophilus oryzae*) and Angoumois grain moth (*Sitotroga cerealella*).",
    },
    {
        "slug": "artifact-traditional-wooden-parambu-levelers-iron-ploughs-and-sickles",
        "file": "artifact-traditional-wooden-parambu-levelers-iron-ploughs-and-sickles.md",
        "category": "artifact",
        "name_en": "Traditional Wooden Parambu Levelers, Iron Ploughs & Harvesting Sickles",
        "name_ta": "மரப் பரம்புப் பலகைகள், இரும்புக் கலப்பைகள் மற்றும் அறுவடைக் கொதிவாள்கள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The essential wet-paddy toolset of the Cauvery delta: heavy babul (Karuvelam, Acacia nilotica) or tamarind wood Parambu leveling planks dragged across puddled basins by paired bullocks with the ploughman standing on them, the yoke-and-beam ox plough (Ezhu / Ker) tipped with a forged high-carbon steel share (Kozhu) by the village smith, and fine-toothed serrated iron reaping sickles (Arival) used by lines of harvesters.",
        "summary_ta": "காவிரி டெல்டா நெல் வயலின் முக்கியக் கருவிகள்: சேற்று வயலைச் சமன் செய்ய இரட்டை எருதுகள் இழுக்கும் கருவேல் அல்லது புளிய மரத்தாலான கனமான பரம்புப் பலகை, ஊர்க் கொல்லன் வடித்த உயர் கரிம எஃகுக் கொழு பூட்டிய நுகத்தடி ஏர்க் கலப்பை, மற்றும் அறுவடையாளர்கள் பயன்படுத்தும் நுண்பல் இரம்ப அரிவாள்கள்.",
        "sources": [
            "Tolkappiyam and Kurunthokai references to Ezhu and Kozhu",
            "Adichanallur and Kodumanal iron agricultural tool finds, ASI Reports",
            "Ethnographic survey of Thanjavur agricultural implements"
        ],
        "content": "# Traditional Wooden Parambu Levelers, Iron Ploughs & Harvesting Sickles\n\nThree tools carried the delta paddy year: the plough that opened the clay, the plank that levelled it under water, and the sickle that reaped it.\n\n### 1. The Parambu Leveling Plank (*பரம்பு*)\n- A heavy plank about 2 to 2.5 m long and 25 to 30 cm broad, adzed from **babul** (கருவேல், *Acacia nilotica*) or **tamarind** heartwood: dense woods that do not rot after months in wet mud.\n- Two holes at the ends take ropes or a pole to the yoke; the ploughman **stands on the plank** to add weight as **paired bullocks** drag it through the flooded field, crushing clods, burying weeds and green manure, and laying a mirror-flat surface so water depth is even.\n- A toothed variant (*pallu parambu*) with wooden pegs is used for the first stirring.\n\n### 2. The Iron-Shod Ox Plough (*ஏர் / கலப்பை / கொழு*)\n- The plough (*Ezhu*, *Ker*) is a single wooden body and sole with a long pole (*Erkaal*) to the **nugathadi** yoke and a hand stilt.\n- Its point carries the **Kozhu** (கொழு), a forged iron share: the village smith (*Kollan*) carburises and quench-hardens the tip into **high-carbon steel**, re-forging it each season. Sangam poems speak of the *irumbu kozhu* biting the black earth.\n- The scratch-plough stirs and puddles rather than inverting, ideal for wet clay.\n\n### 3. The Serrated Reaping Sickle (*அரிவாள் / Arival*)\n- A crescent iron blade on a short wooden handle with a **finely serrated edge** (*pal arival*) cut with a chisel, so it saws through stiff Samba straw with a pulling stroke and needs no frequent honing.\n- Reapers work in lines, cutting at knee height, laying handfuls (*arigal*) to dry before binding into sheaves (*kattu*) for the threshing floor.",
    },
    {
        "slug": "artifact-heirloom-samba-grains-mappillai-samba-karuppu-kavuni-and-seeraga-samba",
        "file": "artifact-heirloom-samba-grains-mappillai-samba-karuppu-kavuni-and-seeraga-samba.md",
        "category": "artifact",
        "name_en": "Heirloom Samba Grains: Mappillai Samba, Karuppu Kavuni & Seeraga Samba",
        "name_ta": "பாரம்பரிய சம்பா அரிசிகள் - மாப்பிள்ளை சம்பா, கருப்புக் கவுனி மற்றும் சீரகச் சம்பா",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Three celebrated Tamil rice landraces: Mappillai Samba, the iron- and zinc-rich red 'bridegroom rice' fed to young men who had to prove their stamina by lifting the Ilavatta Kal stone before marriage; Karuppu Kavuni, the pitch-black 'emperor's rice' once reserved for royalty, loaded with anthocyanins such as anti-diabetic cyanidin-3-glucoside; and Seeraga Samba, the tiny cumin-seed-shaped fragrant grain prized for Dindigul and Ambur biryani.",
        "summary_ta": "மூன்று புகழ்பெற்ற தமிழ் நெல் வகைகள்: திருமணத்திற்கு முன் இளவட்டக் கல் தூக்கி வலிமை நிரூபிக்கும் மாப்பிள்ளைகளுக்கு ஊட்டப்பட்ட இரும்பு, துத்தநாகம் நிறைந்த சிவப்பு மாப்பிள்ளை சம்பா; மன்னர்களுக்கு மட்டுமே உரியதாக இருந்த, சர்க்கரை நோய் எதிர்ப்பு ஆந்தோசயனின் நிறைந்த கருமையான கருப்புக் கவுனி; பிரியாணிக்குப் புகழ்பெற்ற சீரக வடிவ நறுமணச் சீரகச் சம்பா.",
        "sources": [
            "Tamil Nadu Rice Research Institute, Aduthurai: Traditional Varieties Catalogue",
            "Siddha Materia Medica (Gunapadam) on Arisi varieties",
            "Nel Thiruvizha Seed Festival Catalogues, Thiruthuraipoondi"
        ],
        "content": "# Heirloom Samba Grains: Mappillai Samba, Karuppu Kavuni & Seeraga Samba\n\nThe delta once grew hundreds of named landraces, each with its own colour, scent, duration and use. Three have become emblems of the revival.\n\n### 1. Mappillai Samba (*மாப்பிள்ளை சம்பா*, Bridegroom Rice)\n- A tall (up to 1.5 m), 160-day red-pericarp Samba with coarse bold grain.\n- Rich in **iron, zinc** and fibre. By tradition a prospective bridegroom ate Mappillai Samba porridge (*kanji*) for months before facing the village test of lifting the heavy **Ilavatta Kal** (இளவட்டக் கல்) stone to prove his strength.\n- Its slow-digesting starch is still recommended for athletes and convalescents.\n\n### 2. Karuppu Kavuni (*கருப்புக் கவுனி*, Emperor's Black Rice)\n- A pitch-black glutinous-tending landrace whose bran is saturated with **anthocyanins**, chiefly **cyanidin-3-glucoside**, that turn the cooking water purple.\n- Tradition holds it was reserved for kings (hence 'forbidden' or emperor's rice). Siddha physicians prescribe it for diabetes and weakness; Chettinad households cook it into *kavuni arisi* sweet with jaggery and coconut.\n\n### 3. Seeraga Samba (*சீரகச் சம்பா*)\n- A micro-grained, short, plump white rice shaped like **cumin seed** (*seeragam*), with a delicate natural fragrance.\n- It absorbs ghee and spice without breaking, making it the classic rice of the **Dindigul and Ambur biryani** and of Nawabi and royal kitchens, and of temple *sakkarai pongal*.\n\n### Other Delta Landraces\nKichili Samba, Thooyamalli, Kattuyanam, Poongar (for mothers after childbirth), Kudavazhai, Karunguruvai, Illupaipoo Samba and Kullakar are among the varieties now conserved.",
    },
    {
        "slug": "concept-alluvial-clay-anaerobic-redox-chemistry-and-biological-nitrogen-fixation",
        "file": "concept-alluvial-clay-anaerobic-redox-chemistry-and-biological-nitrogen-fixation.md",
        "category": "concept",
        "name_en": "Alluvial Clay Anaerobic Redox Chemistry & Biological Nitrogen Fixation",
        "name_ta": "வண்டல் களிமண் காற்றில்லா ஆக்சிஜனேற்ற வேதியியல் மற்றும் உயிரியல் தழைச்சத்து நிலைநிறுத்தம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Soil science of the flooded Cauvery delta paddy: standing water creates a thin oxidized surface layer a few millimetres deep over a deep bluish-grey gleyed anaerobic clay where redox potential falls below -100 mV and ferric iron and manganese are reduced; nitrogen-fixing cyanobacteria (blue-green algae such as Anabaena, Nostoc) and the Azolla-Anabaena symbiosis in the floodwater, together with rhizosphere diazotrophs, fix about 30 to 50 kg of atmospheric nitrogen per hectare per season without synthetic fertiliser.",
        "summary_ta": "நீர் தேங்கிய காவிரி டெல்டா நெல் வயலின் மண் அறிவியல்: மேற்பரப்பில் சில மில்லிமீட்டர் ஆக்சிஜன் நிறைந்த அடுக்கும், கீழே நீலச் சாம்பல் நிற காற்றில்லா களிமண் அடுக்கும் உருவாகி இரும்பு, மாங்கனீசு ஒடுக்கமடைகின்றன; நீலப் பச்சைப் பாசிகள், அசோலா கூட்டுயிர் மற்றும் வேர் மண்டல நுண்ணுயிர்கள் ஹெக்டேருக்கு 30 முதல் 50 கிலோ வளிமண்டலத் தழைச்சத்தை செயற்கை உரமின்றி நிலைநிறுத்துகின்றன.",
        "sources": [
            "Ponnamperuma, F. N., The Chemistry of Submerged Soils (Advances in Agronomy)",
            "Venkataraman, G. S., Blue-Green Algae for Rice Production (FAO Soils Bulletin)",
            "Tamil Nadu Agricultural University, Azolla Biofertilizer Technology"
        ],
        "content": "# Alluvial Clay Anaerobic Redox Chemistry & Biological Nitrogen Fixation\n\nWhy could delta fields yield paddy for two thousand years without chemical fertiliser? The answer lies in the chemistry of **submerged soil**.\n\n### 1. Two Layers Under the Water\n- Within days of flooding, soil microbes consume the dissolved oxygen. Only a **thin oxidized surface zone** (2 to 10 mm, brownish) persists where oxygen diffuses from the floodwater.\n- Below lies the **reduced, gleyed layer**: bluish-grey clay where redox potential (Eh) drops below **-100 to -200 mV**.\n\n### 2. The Reduction Sequence\n- Microbes successively use alternative electron acceptors: nitrate is denitrified, Mn(IV) reduced to Mn(II), **Fe(III) to soluble Fe(II)** (the grey-blue gley colour), sulphate to sulphide, and finally CO2 to methane.\n- Reduction raises the pH of acid soils and lowers it in alkaline soils toward neutral (6.5 to 7), and releases phosphorus bound to iron oxides: a natural fertility boost.\n- Paddy roots survive by piping oxygen down through **aerenchyma** tissue, which oxidizes a thin rust-coloured rhizosphere sheath.\n\n### 3. Biological Nitrogen Fixation\n- In the sunlit floodwater, **cyanobacteria** (blue-green algae: *Anabaena*, *Nostoc*, *Aulosira*, *Tolypothrix*) fix atmospheric N2 in heterocysts.\n- The floating fern **Azolla** (*Azolla pinnata*) houses the symbiont *Anabaena azollae* in its leaf cavities, doubling in 3 to 5 days and adding nitrogen when incorporated.\n- Heterotrophic and associative **diazotrophs** (*Azospirillum*, *Clostridium*) in the anaerobic rhizosphere add more. Together they supply roughly **30 to 50 kg N per hectare per season**.\n- Stem-nodulating *Sesbania rostrata* green manure adds a further 80 to 100 kg N.",
    },
    {
        "slug": "concept-pigmented-rice-pericarp-anthocyanins-and-proanthocyanidin-nutritional-pharmacology",
        "file": "concept-pigmented-rice-pericarp-anthocyanins-and-proanthocyanidin-nutritional-pharmacology.md",
        "category": "concept",
        "name_en": "Pigmented Rice Pericarp Anthocyanins & Proanthocyanidin Nutritional Pharmacology",
        "name_ta": "செந்நெல் மற்றும் கருப்பு நெல் உமி ஆந்தோசயனின் மற்றும் ஊட்டச்சத்து மருத்துவ வேதியியல்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Nutritional biochemistry of red and black pigmented rice bran: the black pericarp is dominated by anthocyanins cyanidin-3-glucoside and peonidin-3-glucoside, the red pericarp by proanthocyanidins (condensed tannins), both with ferulic acid, gamma-oryzanol and tocotrienols, giving free-radical scavenging (ORAC) capacity exceeding blueberries, inhibiting alpha-glucosidase and alpha-amylase to blunt postprandial glycemic spikes, and suppressing NF-kB vascular inflammation.",
        "summary_ta": "சிவப்பு மற்றும் கருப்பு அரிசித் தவிட்டின் ஊட்டச்சத்து உயிர்வேதியியல்: கருப்பு உமித்தோலில் சயனிடின்-3-குளுக்கோசைடு, பியோனிடின்-3-குளுக்கோசைடு ஆந்தோசயனின்களும், சிவப்பு உமித்தோலில் புரோஆந்தோசயனிடின்களும், பெருலிக் அமிலமும் நிறைந்து, புளூபெர்ரியை விட அதிக ஆக்சிஜனேற்ற எதிர்ப்பு, உணவுக்குப் பின் சர்க்கரை உயர்வைக் கட்டுப்படுத்தல், இரத்தக் குழாய் அழற்சி குறைப்பு ஆகிய பயன்களை அளிக்கின்றன.",
        "sources": [
            "Journal of Agricultural and Food Chemistry, Anthocyanins in Black Rice Bran",
            "Food Chemistry, Proanthocyanidins of Red Rice Pericarp",
            "Gunapadam: Siddha Materia Medica on Sivappu and Karuppu Arisi"
        ],
        "content": "# Pigmented Rice Pericarp Anthocyanins & Proanthocyanidin Nutritional Pharmacology\n\nThe colour of Tamil heirloom rice lies in the **pericarp**, the thin bran layer that polishing removes. Kept as hand-pounded or parboiled *kaikuthal arisi*, it is a dense pharmacy.\n\n### 1. Black Pericarp: Anthocyanins\n- Black rice such as **Karuppu Kavuni** accumulates anthocyanins up to 1 to 3 mg per gram of bran: chiefly **cyanidin-3-glucoside** (C3G, about 85 to 95 percent) with **peonidin-3-glucoside**.\n- Gene activation of the *Kala4* (OsB2) regulator switches on anthocyanin biosynthesis in the pericarp.\n\n### 2. Red Pericarp: Proanthocyanidins\n- Red rice (**Mappillai Samba**, Kattuyanam, Poongar) colours from **proanthocyanidins**, condensed tannin polymers of catechin units controlled by the *Rc* gene.\n- Both types carry **ferulic acid**, **gamma-oryzanol**, tocotrienols, iron and zinc.\n\n### 3. Antioxidant Capacity\n- Black and red rice bran extracts show **ORAC** (oxygen radical absorbance capacity) values exceeding blueberries per gram, scavenging superoxide and hydroxyl radicals and protecting LDL from oxidation.\n\n### 4. Glycemic Stabilization\n- C3G and proanthocyanidins **inhibit alpha-glucosidase and alpha-amylase** in the gut, slowing starch breakdown; with intact fibre they lower the glycemic index and flatten **postprandial glucose spikes**. C3G also improves insulin sensitivity via AMPK activation.\n\n### 5. Vascular Anti-Inflammation\n- The pigments suppress **NF-kB** signalling, reducing TNF-alpha, IL-6 and adhesion molecules on endothelial cells: lower vascular inflammation and atherosclerotic plaque formation.\n- Siddha *Gunapadam* classes red rice as strengthening and cooling, and black rice as a restorative for the debilitated and diabetic.",
    },
    {
        "slug": "concept-sangam-marutham-vellamai-agrarian-prosperity-and-kalam-harvest-rituals",
        "file": "concept-sangam-marutham-vellamai-agrarian-prosperity-and-kalam-harvest-rituals.md",
        "category": "concept",
        "name_en": "Sangam Marutham Vellamai Agrarian Prosperity & Kalam Harvest Rituals",
        "name_ta": "சங்க கால மருத நில வேளாண் வளம் மற்றும் களத்துப் பொங்கல் சடங்கு மரபு",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Cultural anthropology of the Marutham agricultural landscape and its harvest culture: Sangam bardic guide-poems Porunararruppadai and Perumpanarruppadai celebrate endless paddy fields bending with golden sheaves, threshing floors where bullocks tread the sheaves in circles to the call-and-response Kalam Pattu (Porador Pattu) threshing songs, and the Thai Pongal custom of boiling newly harvested rice with jaggery in a new clay pot until it overflows, offered to the Sun, the earth and, on Mattu Pongal, to the draft bullocks.",
        "summary_ta": "மருத நில வேளாண் பண்பாட்டு மானிடவியல்: பொருநராற்றுப்படை, பெரும்பாணாற்றுப்படை போற்றும் பொன்னிறக் கதிர் வளைந்த பரந்த வயல்கள், களத்தில் எருதுகள் வட்டமாகச் சுற்றிப் போரடிக்கும்போது பாடும் களப் பாட்டு (போரடிப் பாட்டு), புது நெல்லைப் புதுப் பானையில் வெல்லத்துடன் பொங்கவைத்துக் கதிரவனுக்கும் நிலத்திற்கும் மாட்டுப் பொங்கலில் உழவு மாடுகளுக்கும் படைக்கும் சடங்கு மரபு.",
        "sources": [
            "Porunararruppadai (Pattuppattu)",
            "Perumpanarruppadai (Kadiyalur Uruthirankannanar)",
            "Tamil Folklore Archives: Kalam Pattu and Erettu Pattu threshing songs"
        ],
        "content": "# Sangam Marutham Vellamai Agrarian Prosperity & Kalam Harvest Rituals\n\n**Vellamai** (வேளாண்மை) means both agriculture and generosity: the farmer who feeds others. The **Marutham** (மருதம்) landscape of riverine paddy, named for the Marutham tree (*Terminalia arjuna*) on the canal banks, is the Sangam emblem of abundance.\n\n### 1. The Poetics of Plenty\n- The *aarruppadai* (guide-poems) direct wandering bards to generous patrons by describing their lands. **Porunararruppadai** praises the Chola country of Karikalan where the Kaveri never fails and paddy stands so dense that a resting elephant could hide in it.\n- **Perumpanarruppadai** describes Thondai fields where ploughmen sing, buffaloes wallow, sugarcane presses creak and reapers' sheaves pile into hillocks (*poor*).\n\n### 2. The Threshing Floor (*களம் / Kalam*)\n- Harvested sheaves are stacked on the polished Kalam. Bullocks yoked in a line are driven in circles over them (*porador*, *pinaiyal*), their hooves detaching the grain.\n- The drivers sing **Kalam Pattu** / **Porador Pattu**: call-and-response threshing songs that set the rhythm, praise the oxen and invoke a full measure.\n- Winnowing in the evening wind with *muram* trays; the first heap (*polivu*) is measured with the *marakkal* and portions set aside for the temple, the smith, the carpenter, the barber, the washerman and the poor.\n\n### 3. Pongal: The First Rice\n- On **Thai Pongal** (mid-January) newly harvested rice and milk are boiled with jaggery in a **new clay pot** decorated with turmeric plants until it boils over (*pongalo pongal!*), offered to **Suriyan** the Sun.\n- On **Mattu Pongal** the bullocks are bathed, their horns painted and fed sweet Pongal in gratitude for ploughing and threshing.",
    },
    {
        "slug": "institution-cauvery-delta-vellalar-agrarian-assemblies-and-seed-keepers-trusts",
        "file": "institution-cauvery-delta-vellalar-agrarian-assemblies-and-seed-keepers-trusts.md",
        "category": "institution",
        "name_en": "Cauvery Delta Vellalar Agrarian Assemblies & Seed-Keepers Trusts",
        "name_ta": "காவிரி டெல்டா வேளாளர் விவசாயக் கூட்டமைப்புகள் மற்றும் விதைப்பாதுகாவலர் அமைப்புகள்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Self-governing agrarian institutions of the delta: the Chola-era village assemblies (Ur of cultivators, Sabha of Brahmadeya villages) and their committees such as the Eri-Variyam tank committee managing irrigation channels and the seasonal opening of sluices (Madagu, Kumizhi), community grain-sharing measures for artisans and the needy, and the hereditary seed-keeping of women in farming households, revived as modern seed-keepers' trusts and community seed banks preserving heirloom landraces.",
        "summary_ta": "டெல்டாவின் தன்னாட்சி வேளாண் அமைப்புகள்: சோழர் கால ஊர், சபை கூட்டங்களும் அவற்றின் ஏரி வாரியக் குழுக்களும் வாய்க்கால்களையும் மடை, குமிழித் திறப்பையும் நிர்வகித்தல், கைவினைஞர்க்கும் ஏழைகளுக்கும் தானியப் பங்கீடு, உழவர் குடும்பப் பெண்களின் பரம்பரை விதைப் பாதுகாப்பு, இன்றைய சமூக விதை வங்கிகள் மற்றும் விதைப்பாதுகாவலர் அமைப்புகள்.",
        "sources": [
            "Uttaramerur Sabha Inscriptions of Parantaka I (919-921 CE)",
            "Nilakanta Sastri, The Colas: Village Assemblies",
            "Creating Resources for Empowerment in Action (CREATE), Save Our Rice Records"
        ],
        "content": "# Cauvery Delta Vellalar Agrarian Assemblies & Seed-Keepers Trusts\n\nThe **Vellalar** (வேளாளர்) and the broader cultivating communities of the delta governed their water and seed collectively for a thousand years.\n\n### 1. The Village Assemblies\n- **Ur** (ஊர்): the general assembly of landholding cultivators of an ordinary village.\n- **Sabha** / **Mahasabha** (சபை): the assembly of a Brahmadeya village, famous from the **Uttaramerur** inscriptions specifying election by *kudavolai* (palm-leaf ballots in a pot) and committees (*variyam*).\n- **Nagaram**: the merchants' assembly of a market town. **Vellan-Vagai** lands were those held by cultivators paying revenue directly.\n\n### 2. Water Governance\n- The **Eri-Variyam** (tank committee) and **Thottavariyam** (garden committee) maintained channels, desilted tanks and fixed turns of water.\n- Sluices (*Madagu*, *Kumizhi*) were opened by hereditary sluice-men (*neerkatti*) on dates fixed by the assembly, ensuring tail-end fields got their share.\n\n### 3. Grain Sharing\n- From each threshing-floor heap, customary measures (*swatantram*) went to the temple, village servants and artisans; famine reserves were kept in common granaries.\n\n### 4. Women Seed-Keepers\n- Selecting and storing seed was traditionally a **woman's knowledge**, passed from mother-in-law to daughter-in-law; seed was lent between households and returned with interest in kind (*vithai kadan*).\n- From 2006 the **Save Our Rice** campaign led by **Nel Jayaraman** and CREATE organised farmer seed-keepers into community seed banks and trusts, collecting and multiplying more than 170 traditional landraces and distributing two kilograms of seed to each farmer on condition of returning four.",
    },
    {
        "slug": "place-thiruthuraipoondi-ancient-cauvery-delta-samba-paddy-haven",
        "file": "place-thiruthuraipoondi-ancient-cauvery-delta-samba-paddy-haven.md",
        "category": "place",
        "name_en": "Thiruthuraipoondi: Ancient Cauvery Delta Samba Paddy & Heirloom Haven",
        "name_ta": "திருத்துறைப்பூண்டி - பண்டைய காவிரி டெல்டா சம்பா நெல் மற்றும் பாரம்பரிய விதைத் தளம்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Thiruthuraipoondi (lat 10.5333, lng 79.6500), a coastal tail-end deltaic agrarian town in Tiruvarur district near Muthupet and Point Calimere, epicentre of historic deep-water and flood-receding Samba paddy cultivation in low-lying saline-margin fields, and home of the annual Nel Thiruvizha (paddy festival) begun by Nel Jayaraman at Adhirangam, modern India's foremost hub for saving and distributing hundreds of traditional Tamil rice landraces.",
        "summary_ta": "திருவாரூர் மாவட்டத்தில் முத்துப்பேட்டை, கோடியக்கரை அருகே அமைந்த கடைமடை டெல்டா வேளாண் நகரமான திருத்துறைப்பூண்டி, ஆழ்நீர் மற்றும் வெள்ளம் வடியும் சம்பா நெல் சாகுபடியின் மையம்; நெல் ஜெயராமன் ஆதிரெங்கத்தில் தொடங்கிய ஆண்டு நெல் திருவிழா மூலம் நூற்றுக்கணக்கான பாரம்பரிய நெல் வகைகளைக் காத்துப் பரப்பும் இந்தியாவின் முதன்மைத் தளம்.",
        "sources": [
            "Tiruvarur District Gazetteer",
            "Nel Thiruvizha Annual Reports, Adhirangam, Thiruthuraipoondi",
            "Tevaram hymns on Thiruthuraipoondi Piravi Marundeeswarar Temple"
        ],
        "content": "# Thiruthuraipoondi: Ancient Cauvery Delta Samba Paddy & Heirloom Haven\n\n**Thiruthuraipoondi** (திருத்துறைப்பூண்டி, `lat 10.5333, lng 79.6500`) lies in **Tiruvarur district** at the tail end of the Cauvery delta, where the last distributaries spread out before the Bay of Bengal near **Muthupet** lagoon and **Point Calimere** (Kodiyakkarai).\n\n### 1. The Tail-End Delta\n- Fields here are low-lying, slow-draining and periodically flooded by the northeast monsoon (October-December); the margins near the coast are saline.\n- Farmers developed **deep-water and flood-receding Samba** cultivation: tall, long-duration landraces such as Kuzhiyadichan, Kattuyanam and Samba Mosanam that elongate with rising water and survive submergence, sown or transplanted to ripen as floods recede in January.\n\n### 2. Sacred Geography\n- The town's **Piravi Marundeeswarar** temple, praised in the Tevaram, is one of the Paadal Petra Sthalams of the Chola country. Temple lands and endowments sustained paddy cultivation for centuries.\n\n### 3. Nel Thiruvizha: The Paddy Festival\n- In **2006** the farmer-activist **Nel Jayaraman** (1966-2018), working with the CREATE / Save Our Rice campaign, began the annual **Nel Thiruvizha** (நெல் திருவிழா) at **Adhirangam** near Thiruthuraipoondi.\n- Each year thousands of farmers gather; each receives **2 kg of a traditional variety** to multiply and must return 4 kg the next year. Over 170 landraces, including Mappillai Samba, Karuppu Kavuni, Seeraga Samba, Kichili Samba and Thooyamalli, have been recovered and spread across Tamil Nadu.\n- The festival made Thiruthuraipoondi modern India's foremost epicentre of **paddy landrace conservation**.",
    },
    {
        "slug": "text-sangam-porunararruppadai-and-chola-epigraphs-on-samba-paddy-endowments",
        "file": "text-sangam-porunararruppadai-and-chola-epigraphs-on-samba-paddy-endowments.md",
        "category": "text",
        "name_en": "Sangam Porunararruppadai & Chola Epigraphs on Samba Paddy Endowments",
        "name_ta": "சங்க கால பொருநராற்றுப்படை மற்றும் சோழர் கல்வெட்டுகளில் சம்பா நெல் நிலக்கொடை",
        "era": "Sangam Era to Medieval Era",
        "year_start": -300,
        "year_end": 1200,
        "thinai": "marutham",
        "summary_en": "Literary and epigraphic records of delta paddy: Porunararruppadai, praising Karikal Chola's fertile Kaveri basin where the space in which a mother elephant lies down yields enough grain to feed seven, and where a single Veli of land yields a thousand kalam; and the Thanjavur Brihadisvara (Big Temple) inscriptions of Rajaraja I specifying paddy measured by the Adavallan marakkal, named grades such as Chennel (red paddy) and Samba, and endowed lands for daily sanctum rice offerings (tiruvamudu).",
        "summary_ta": "டெல்டா நெல் பற்றிய இலக்கிய, கல்வெட்டுப் பதிவுகள்: கரிகால் சோழனின் வளமான காவிரி நாட்டில் பிடி யானை படுக்கும் இடம் எழுவரை உண்பிக்கும் நெல் விளைக்கும், ஒரு வேலி நிலம் ஆயிரம் கலம் விளைக்கும் எனப் போற்றும் பொருநராற்றுப்படை; ஆடவல்லான் மரக்காலால் அளந்த செந்நெல், சம்பா நெல்லை நாள்தோறும் திருவமுதுக்கு அளிக்க நிலக்கொடை விவரிக்கும் தஞ்சைப் பெரிய கோயில் முதலாம் இராசராசன் கல்வெட்டுகள்.",
        "sources": [
            "Porunararruppadai (Mudathama Kanniyar), lines 246-248",
            "South Indian Inscriptions Vol. II: Thanjavur Brihadisvara Temple",
            "Purananuru 40 and 391 on Veli yields"
        ],
        "content": "# Sangam Porunararruppadai & Chola Epigraphs on Samba Paddy Endowments\n\n### 1. Porunararruppadai: The Elephant-Space Hyperbole\n- **Porunararruppadai** (பொருநராற்றுப்படை) of the Pattuppattu, by **Mudathama Kanniyar**, guides a drum-bard (*porunan*) to the court of **Karikal Chola**, builder of the Kallanai.\n- It praises the Kaveri land with the famous image: *the space where a mother elephant (pidi) lies down yields grain enough to feed seven* (*pidi padiyum idam ezhuvar*), and a single **Veli** (about 6.6 acres) yields a **thousand kalam** of paddy (*veli ayiram vilaiyutt*).\n- The poem pictures the Kaveri flooding the fields with fresh water even in drought, red-paddy (*sennel*) stalks bending under grain, and storks nesting among the sheaves.\n\n### 2. Thanjavur Big Temple Epigraphs\n- The **Brihadisvara** temple (consecrated 1010 CE) carries the long inscriptions of **Rajaraja I** recording endowments of villages across the Chola realm, their revenues fixed in paddy.\n- Paddy is measured with the standard **Adavallan marakkal** (named after the dancing Siva), a royal measure kept at the temple to unify weights.\n- Grades are named: **Chennel** (செந்நெல், red paddy) and **Samba** (சம்பா) grains, with prescribed quantities of rice for each day's **tiruvamudu** (sacred food offering), lamps and festival feasts.\n- Lands were granted as *devadana* with tenants obliged to deliver fixed measures of specified paddy each harvest.\n\n### 3. Significance\nTogether these sources show the delta's yields, its measurement standards and the deliberate preference for named fine varieties at the heart of Chola ritual economy.",
    }
]

EDGES = [
    [
        "technology-cauvery-delta-samba-puddle-transplanting-and-green-leaf-manuring",
        "utilizes",
        "artifact-traditional-wooden-parambu-levelers-iron-ploughs-and-sickles",
        "material_culture",
        "Sangam Era to Modern Era",
        "Puddling uses iron-shod Kozhu ploughs and bullock-dragged Parambu planks to level the flooded clay basin",
        "Ethnoarchaeology"
    ],
    [
        "technology-cauvery-delta-samba-puddle-transplanting-and-green-leaf-manuring",
        "applies_concept",
        "concept-alluvial-clay-anaerobic-redox-chemistry-and-biological-nitrogen-fixation",
        "material_culture",
        "Sangam Era to Modern Era",
        "Puddling creates the reduced gleyed layer where green manures and cyanobacteria supply nitrogen",
        "Soil Science Studies"
    ],
    [
        "technology-heirloom-seed-selection-straw-pattarai-storage-and-desiccation",
        "preserves",
        "artifact-heirloom-samba-grains-mappillai-samba-karuppu-kavuni-and-seeraga-samba",
        "material_culture",
        "Sangam Era to Modern Era",
        "Kathir-Arikkai selection and straw Pattarai storage keep Mappillai Samba, Karuppu Kavuni and Seeraga Samba true to type",
        "Agronomic Studies"
    ],
    [
        "technology-cauvery-delta-samba-puddle-transplanting-and-green-leaf-manuring",
        "produces",
        "artifact-heirloom-samba-grains-mappillai-samba-karuppu-kavuni-and-seeraga-samba",
        "material_culture",
        "Sangam Era to Modern Era",
        "The long-duration Samba transplanting season yields the delta's heirloom pigmented and fragrant grains",
        "Craft Observation"
    ],
    [
        "artifact-heirloom-samba-grains-mappillai-samba-karuppu-kavuni-and-seeraga-samba",
        "embodies",
        "concept-pigmented-rice-pericarp-anthocyanins-and-proanthocyanidin-nutritional-pharmacology",
        "material_culture",
        "Sangam Era to Modern Era",
        "Karuppu Kavuni's cyanidin-3-glucoside and Mappillai Samba's red proanthocyanidins carry the bran pharmacology",
        "Nutritional Analysis"
    ],
    [
        "artifact-traditional-wooden-parambu-levelers-iron-ploughs-and-sickles",
        "embodies",
        "concept-sangam-marutham-vellamai-agrarian-prosperity-and-kalam-harvest-rituals",
        "material_culture",
        "Sangam Era to Modern Era",
        "Ploughs, sickles and bullocks are honoured in Kalam Pattu threshing songs and Mattu Pongal",
        "Folklore Studies"
    ],
    [
        "institution-cauvery-delta-vellalar-agrarian-assemblies-and-seed-keepers-trusts",
        "operates_in",
        "place-thiruthuraipoondi-ancient-cauvery-delta-samba-paddy-haven",
        "material_culture",
        "Sangam Era to Modern Era",
        "Seed-keepers' trusts gather at the Adhirangam Nel Thiruvizha near Thiruthuraipoondi to exchange landraces",
        "Historical Geography"
    ],
    [
        "institution-cauvery-delta-vellalar-agrarian-assemblies-and-seed-keepers-trusts",
        "practices",
        "technology-heirloom-seed-selection-straw-pattarai-storage-and-desiccation",
        "material_culture",
        "Sangam Era to Modern Era",
        "Women seed-keepers transmit panicle selection, Kalam drying and Pattarai storage across generations",
        "Ethnographic Survey"
    ],
    [
        "place-thiruthuraipoondi-ancient-cauvery-delta-samba-paddy-haven",
        "cultivates",
        "artifact-heirloom-samba-grains-mappillai-samba-karuppu-kavuni-and-seeraga-samba",
        "material_culture",
        "Sangam Era to Modern Era",
        "Thiruthuraipoondi's Nel Thiruvizha multiplies and redistributes Mappillai Samba, Karuppu Kavuni and Seeraga Samba",
        "Geographical Survey"
    ],
    [
        "text-sangam-porunararruppadai-and-chola-epigraphs-on-samba-paddy-endowments",
        "documents",
        "concept-sangam-marutham-vellamai-agrarian-prosperity-and-kalam-harvest-rituals",
        "material_culture",
        "Sangam Era to Medieval Era",
        "Porunararruppadai's elephant-space yields and Big Temple Samba endowments record Marutham abundance",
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
