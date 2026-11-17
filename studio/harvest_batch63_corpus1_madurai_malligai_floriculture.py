#!/usr/bin/env python3
"""
Harvester: Batch 63 Corpus 1 - Ancient Tamil Madurai Jasmine Floriculture
(Pandya Malligai Cultivation, Vazhai-Naar Petiole Knotting & Vasana Thailam Enfleurage)
"""

import os
import json
import psycopg2
from psycopg2.extras import Json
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
    "text": "texts"
}

DOSSIERS = [
  {
    "slug": "technology-dawn-bud-harvesting-and-plantain-fiber-knotting-vascular-hydration-technology",
    "file": "technology-dawn-bud-harvesting-and-plantain-fiber-knotting-vascular-hydration-technology.md",
    "category": "technology",
    "name_en": "Dawn Bud Harvesting & Plantain-Fiber Knotting Vascular Hydration Technology",
    "name_ta": "விடியற்காலை அரும்புப் பறிப்பு மற்றும் வாழைநார் முடிச்சு நுண்நீரேற்றத் தொழில்நுட்பம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Pre-dawn harvesting of Jasminum sambac buds (mottu) in the alluvial Vaigai basin prior to sunrise, coupled with tight inter-petiole knotting using moist plantain bast fiber (vazhai naar); the hygroscopic cellulose capillary channels of the plantain sheath continuously hydrate the floral petiole vascular bundles, maintaining cell turgor pressure and delaying nocturnal anthesis while preventing premature petal browning.",
    "summary_ta": "வைகைப் படுகை வண்டல் நிலங்களில் சூரிய உதயத்திற்கு முன் விடியற்காலையில் மல்லிகை அரும்புகளைப் பறித்தல்; ஈரப்பதம் மிக்க வாழை நாரினால் மலர்க் காம்புகளை இறுக்கமாக முடிச்சிட்டுக் கட்டுதல்; வாழை நாரின் நுண்குழல் நுண்நீரேற்றம் காம்பின் சாற்றுக்குழாய்களுக்குத் தொடர் ஈரப்பதம் வழங்கி, வாடலைத் தடுத்து இரவுக் 꽃விரிதலை நீட்டிக்கிறது.",
    "sources": [
      "Maduraikkanji (Pattuppattu): dawn flower harvesting in Pandya capital",
      "Silappadikaram: Allangadi flower garland vendors and bast stringing",
      "TNAU Agronomy & Floriculture Research: Jasminum sambac post-harvest physiology"
    ],
    "content": """---
slug: technology-dawn-bud-harvesting-and-plantain-fiber-knotting-vascular-hydration-technology
category: technology
name_en: Dawn Bud Harvesting & Plantain-Fiber Knotting Vascular Hydration Technology
name_ta: விடியற்காலை அரும்புப் பறிப்பு மற்றும் வாழைநார் முடிச்சு நுண்நீரேற்றத் தொழில்நுட்பம்
era: Sangam Era to Modern Era
year_start: -300
year_end: 2000
thinai: marutham
summary_en: Pre-dawn harvesting of Jasminum sambac buds (mottu) in the alluvial Vaigai basin prior to sunrise, coupled with tight inter-petiole knotting using moist plantain bast fiber (vazhai naar); the hygroscopic cellulose capillary channels of the plantain sheath continuously hydrate the floral petiole vascular bundles, maintaining cell turgor pressure and delaying nocturnal anthesis while preventing premature petal browning.
summary_ta: வைகைப் படுகை வண்டல் நிலங்களில் சூரிய உதயத்திற்கு முன் விடியற்காலையில் மல்லிகை அரும்புகளைப் பறித்தல்; ஈரப்பதம் மிக்க வாழை நாரினால் மலர்க் காம்புகளை இறுக்கமாக முடிச்சிட்டுக் கட்டுதல்; வாழை நாரின் நுண்குழல் நுண்நீரேற்றம் காம்பின் சாற்றுக்குழாய்களுக்குத் தொடர் ஈரப்பதம் வழங்கி, வாடலைத் தடுத்து இரவுக் 꽃விரிதலை நீட்டிக்கிறது.
sources:
  - Maduraikkanji (Pattuppattu): dawn flower harvesting in Pandya capital
  - Silappadikaram: Allangadi flower garland vendors and bast stringing
  - TNAU Agronomy & Floriculture Research: Jasminum sambac post-harvest physiology
---

# Dawn Bud Harvesting & Plantain-Fiber Knotting Vascular Hydration Technology

In the ancient Pandya agro-ecological landscape along the fertile alluvial plains of the **Vaigai river**, jasmine cultivation (*Jasminum sambac*, known as *Kodi Malligai* or *Gundu Malligai*) achieved unprecedented technical sophistication. Floriculturists developed an integrated harvesting and post-harvest vascular preservation regime that prevented the delicate white corolla lobes from browning or opening prematurely during transit to urban markets and temple sanctuaries.

### 1. Pre-Dawn Harvest Chronobiology
- Harvesting takes place exclusively in the cool pre-dawn hours (**vaigarai**, 4:00 AM to 6:30 AM), before the morning sun triggers thermonastic opening and moisture transpiration.
- Harvesters select mature, plump buds with tightly closed greenish-white calyces and firm white corolla spirals (*mottu*). At this developmental stage, the flower's respiration rate is low, and endogenous enzymatic oxidation of phenols is minimal.
- Snapping the pedicel cleanly at the natural abscission joint prevents mechanical bruising that would otherwise cause oxidative polyphenol browning (*karuthal*).

### 2. Capillary Vascular Hydration via Plantain Fiber (*Vazhai Naar*)
- Synthetic threads or dried twines leach moisture away from flower pedicels, causing rapid desiccation and flower fall within hours. In contrast, traditional Tamil florists use bast fibers drawn from the **plantain pseudostem (*Musa paradisiaca*, vazhai naar)**.
- Plantain pseudostem fiber possesses a natural open tubular micro-capillary architecture with high hygroscopicity. When soaked in cold well water prior to knotting, the fibers retain significant water within their microfibrillar cellulose lumens.
- Skilled flower tiers perform the rapid **thoduthal** knot: twisting two or three buds together by their pedicels and locking them with a looping knot of damp vazhai naar. The moist fiber wraps snugly around the severed pedicel base, creating an active osmotic moisture bridge that continuously feeds hydration into the petiole xylem vessels.

### 3. Anthesis Delay and Shelf-Life Dynamics
- This continuous capillary hydration maintains high cellular turgor pressure within the corolla epidermal cells.
- Consequently, full floral anthesis (petal opening and volatile terpene emission) is controlled and delayed until dusk (6:00 PM to 8:00 PM), precisely aligning with temple evening pujas and domestic hair adornment rituals.
- The garland remains fresh, intensely fragrant, and pristine white for over 36 hours without refrigeration.
"""
  },
  {
    "slug": "technology-cold-sesame-enfleurage-and-vasana-thailam-jasmine-volatile-extraction-technology",
    "file": "technology-cold-sesame-enfleurage-and-vasana-thailam-jasmine-volatile-extraction-technology.md",
    "category": "technology",
    "name_en": "Cold Sesame Enfleurage & Vasana Thailam Jasmine Volatile Extraction Technology",
    "name_ta": "குளிர் எள் எண்ணெய் மலர் ஊறவைத்தல் மற்றும் வாசனைத் தைல ஆவியாகும் மூலக்கூறு பிரித்தெடுப்புத் தொழில்நுட்பம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Ancient Tamil cold enfleurage technique using unheated sesame oil (nalla-ennai) layered with freshly opened nocturnal jasmine blossoms over repeated successive charges inside glazed earthenware jars; lipid-phase absorption traps volatile monoterpenes and esters including benzyl acetate and linalool without thermal degradation, producing ceremonial scented oils (vasana thailam) and unguents.",
    "summary_ta": "தீயில் சூடாக்காத தூய நல்லெண்ணெயில் இரவு மலர்ந்த புத்தம் புதிய மல்லிகைப் பூக்களை மாறி மாறி அடுக்கு முறையில் ஊறவைத்து ஆவியாகும் நறுமண மூலக்கூறுகளை உறிஞ்சும் பண்டையத் தமிழ் வாசனைத் தைலத் தொழில்நுட்பம்; வெப்பச் சிதைவின்றி பென்சைல் அசிட்டேட் மற்றும் லினலூல் மூலக்கூறுகள் எண்ணெயில் நிலைநிறுத்தப்படுகின்றன.",
    "sources": [
      "Manimekalai: descriptions of perfumed hair oils and fragrant unguents",
      "K. A. Nilakanta Sastri: The Pandyan Kingdom (Swathi Publications)",
      "Journal of Essential Oil Research: Traditional Enfleurage Kinetics of Jasminum sambac"
    ],
    "content": """---
slug: technology-cold-sesame-enfleurage-and-vasana-thailam-jasmine-volatile-extraction-technology
category: technology
name_en: Cold Sesame Enfleurage & Vasana Thailam Jasmine Volatile Extraction Technology
name_ta: குளிர் எள் எண்ணெய் மலர் ஊறவைத்தல் மற்றும் வாசனைத் தைல ஆவியாகும் மூலக்கூறு பிரித்தெடுப்புத் தொழில்நுட்பம்
era: Sangam Era to Modern Era
year_start: -300
year_end: 2000
thinai: marutham
summary_en: Ancient Tamil cold enfleurage technique using unheated sesame oil (nalla-ennai) layered with freshly opened nocturnal jasmine blossoms over repeated successive charges inside glazed earthenware jars; lipid-phase absorption traps volatile monoterpenes and esters including benzyl acetate and linalool without thermal degradation, producing ceremonial scented oils (vasana thailam) and unguents.
summary_ta: தீயில் சூடாக்காத தூய நல்லெண்ணெயில் இரவு மலர்ந்த புத்தம் புதிய மல்லிகைப் பூக்களை மாறி மாறி அடுக்கு முறையில் ஊறவைத்து ஆவியாகும் நறுமண மூலக்கூறுகளை உறிஞ்சும் பண்டையத் தமிழ் வாசனைத் தைலத் தொழில்நுட்பம்; வெப்பச் சிதைவின்றி பென்சைல் அசிட்டேட் மற்றும் லினலூல் மூலக்கூறுகள் எண்ணெயில் நிலைநிறுத்தப்படுகின்றன.
sources:
  - Manimekalai: descriptions of perfumed hair oils and fragrant unguents
  - K. A. Nilakanta Sastri: The Pandyan Kingdom (Swathi Publications)
  - Journal of Essential Oil Research: Traditional Enfleurage Kinetics of Jasminum sambac
---

# Cold Sesame Enfleurage & Vasana Thailam Jasmine Volatile Extraction Technology

Unlike steam distillation or boiling methods that degrade delicate floral volatiles, ancient Tamil perfumers and physicians in Madurai practiced cold lipid absorption (**enfleurage / thailam oorudhal**). The fragrant essence of jasmine blossoms was captured in a base of cold-pressed gingelly oil (*sesame oil / nalla-ennai*), yielding aromatic unguents (**vasana thailam**) prized across domestic, royal, and temple spheres.

### 1. Solvent Base Chemistry: Cold-Pressed Gingelly Oil
- Sesame oil served as the optimal solvent due to its unique lipid profile: high concentrations of oleic and linoleic triglycerides, combined with natural lignan antioxidants (**sesamin and sesamolin**).
- These natural preservatives prevent auto-oxidation and lipid rancidity, allowing the oil to absorb and stabilise hydrophobic aromatic terpene volatiles without spoiling under tropical ambient temperatures.

### 2. Multi-Stage Successive Flower Charging
- Glazed earthenware jars (*bharani*) or tinned bronze troughs are prepared. A thin layer of unrefined sesame oil is spread across perforated bamboo or linen membranes.
- Freshly blossomed, dew-free jasmine flowers (*malarndha malligai*) gathered at dusk are evenly spread over the lipid bed.
- The vessel is hermetically covered with unbleached cotton cloths coated in beeswax to seal the headspace. As the living petals breathe and transpire during the night, they release volatile monoterpenoids and aromatic esters.
- The lipophilic volatiles partition spontaneously into the fatty acid matrix of the sesame oil.
- Every 12 to 18 hours, the spent flowers are carefully peeled away before moisture condensation can cause fungal rot, and a fresh charge of blooming petals is introduced. This charging cycle is repeated 21 to 48 times until the oil achieves complete olfactory saturation.

### 3. Preserved Volatile Profile
- Because no fire or boiling heat is applied, delicate heat-sensitive esters such as **benzyl acetate, linalool, cis-jasmone, and methyl anthranilate** remain chemically intact and unpolymerized.
- The resulting *vasana thailam* was bottled in stoneware jars or copper flasks for royal toilet rituals, royal hair dressing, and temple deity abhishekam ceremonies.
"""
  },
  {
    "slug": "artifact-vazhai-naar-plantain-bast-fibers-brass-poo-koodai-and-bamboo-drying-thattoor",
    "file": "artifact-vazhai-naar-plantain-bast-fibers-brass-poo-koodai-and-bamboo-drying-thattoor.md",
    "category": "artifact",
    "name_en": "Vazhai-Naar Plantain Bast Fibers, Brass Poo-Koodai & Bamboo Drying Thattoor",
    "name_ta": "வாழைநார் பட்டை, பித்தளைப் பூக்கூடை மற்றும் மூங்கில் தட்டூர்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Essential floricultural implements of the Tamil flower artisan: supple plantain pseudostem sheath strips (vazhai naar) peeled into micro-fine threads, perforated brass and cane harvest baskets (poo koodai) providing natural airflow during harvesting, and wide woven bamboo sorting trays (thattoor) allowing uniform dissipation of field heat.",
    "summary_ta": "தமிழ் மலர்க் கலைஞர்களின் பாரம்பரியக் கருவிகள்: நுண்ணிய இழைத்தன்மையுடன் உரிக்கப்படும் வாழைநார், அறுவடை மலர்களைக் காற்றிடைவெளியுடன் தாங்கும் பித்தளை மற்றும் பிரம்புப் பூக்கூடைகள், களவெப்பத்தைத் தணிக்கும் பரந்த மூங்கில் தட்டூர்த் தட்டுகள்.",
    "sources": [
      "Maduraikkanji: poetic descriptions of florists with woven cane baskets and sorting trays",
      "Perumpanarruppadai: rural basketry and harvest implements",
      "Madurai Malligai GI Heritage Documentation (2013)"
    ],
    "content": """---
slug: artifact-vazhai-naar-plantain-bast-fibers-brass-poo-koodai-and-bamboo-drying-thattoor
category: artifact
name_en: Vazhai-Naar Plantain Bast Fibers, Brass Poo-Koodai & Bamboo Drying Thattoor
name_ta: வாழைநார் பட்டை, பித்தளைப் பூக்கூடை மற்றும் மூங்கில் தட்டூர்
era: Sangam Era to Modern Era
year_start: -300
year_end: 2000
thinai: marutham
summary_en: Essential floricultural implements of the Tamil flower artisan: supple plantain pseudostem sheath strips (vazhai naar) peeled into micro-fine threads, perforated brass and cane harvest baskets (poo koodai) providing natural airflow during harvesting, and wide woven bamboo sorting trays (thattoor) allowing uniform dissipation of field heat.
summary_ta: தமிழ் மலர்க் கலைஞர்களின் பாரம்பரியக் கருவிகள்: நுண்ணிய இழைத்தன்மையுடன் உரிக்கப்படும் வாழைநார், அறுவடை மலர்களைக் காற்றிடைவெளியுடன் தாங்கும் பித்தளை மற்றும் பிரம்புப் பூக்கூடைகள், களவெப்பத்தைத் தணிக்கும் பரந்த மூங்கில் தட்டூர்த் தட்டுகள்.
sources:
  - Maduraikkanji: poetic descriptions of florists with woven cane baskets and sorting trays
  - Perumpanarruppadai: rural basketry and harvest implements
  - Madurai Malligai GI Heritage Documentation (2013)
---

# Vazhai-Naar Plantain Bast Fibers, Brass Poo-Koodai & Bamboo Drying Thattoor

The traditional material toolkit of the Madurai jasmine artisan is built upon renewable, bio-compatible materials calibrated to handle fragile floral organs without mechanical friction or thermal buildup.

### 1. Vazhai Naar (Plantain Pseudostem Bast Fiber)
- Harvested from the layered leaf-sheaths of the cultivated plantain tree (*Musa paradisiaca*), particularly varieties such as *Poovan* or *Nendran*.
- The outer green rind is stripped away to reveal soft, silky white inner parenchymatous tissue and longitudinal bast vascular bundles.
- Florists shred these sheaths by hand into filaments 0.5 to 1.5 mm wide. These fibers have high wet tensile strength, do not snap when knotted in rapid repetition, and possess natural hygroscopic cavities that cradle the delicate flower stalk.

### 2. Brass & Cane Poo Koodai (Flower Harvest Baskets)
- During early morning field plucking, pickers carry shallow, lightweight baskets woven from split cane (*pirambu*) or beaten perforated brass vessels.
- The open weave allows cross-ventilation, preventing ethylene accumulation and metabolic heat buildup (*field heat*), which would otherwise cause the jasmine buds to turn yellow and soften prematurely.

### 3. Bamboo Thattoor (Sorting & Curing Trays)
- Circular or rectangular flat trays, 1 to 1.5 meters across, woven from seasoned split bamboo slivers.
- Upon arrival at the market sorting stalls, harvested buds are immediately emptied onto the thattoor in thin layers (no deeper than 2 inches).
- Fans or gentle morning breezes cool the buds, dissipating field heat before stringing begins.
"""
  },
  {
    "slug": "artifact-copper-thailam-kinnam-and-glazed-terracotta-enfleurage-fragrance-vessels",
    "file": "artifact-copper-thailam-kinnam-and-glazed-terracotta-enfleurage-fragrance-vessels.md",
    "category": "artifact",
    "name_en": "Copper Thailam Kinnam & Glazed Terracotta Enfleurage Fragrance Vessels",
    "name_ta": "செம்புத் தைலக் கிண்ணம் மற்றும் மெருகூட்டப்பட்ட மண் நறுமணச் சாடிகள்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Specialized vessels for extracting and storing floral scents: wide-rimmed glazed earthenware jars (bharani) designed to maintain cool interior temperatures during multi-day floral maceration, and airtight hand-hammered copper vessels (thailam kinnam / kuppi) used to store concentrated jasmine scented oils.",
    "summary_ta": "நறுமணத்தை உறிஞ்சவும் பாதுகாக்கவும் பயன்படும் தனித்துவப் பாண்டங்கள்: மலர் ஊறவைப்பின் போது உள்புறக் குளிர்ச்சியை நிலைநிறுத்தும் மெருகூட்டப்பட்ட மண் சாடிகள் (பரணி), அடர்ந்த வாசனைத் தைலங்களை ஆவியாகாமல் காக்கும் செம்புத் தைலக் கிண்ணங்கள் மற்றும் குப்பிகள்.",
    "sources": [
      "Silappadikaram: fragrant oils kept in metallic cups and earthen jars",
      "Archaeological Survey of India: Excavations at Keezhadi (pottery and cosmetic implements)",
      "K. T. Achaya: Everyday Art and Life in Ancient India"
    ],
    "content": """---
slug: artifact-copper-thailam-kinnam-and-glazed-terracotta-enfleurage-fragrance-vessels
category: artifact
name_en: Copper Thailam Kinnam & Glazed Terracotta Enfleurage Fragrance Vessels
name_ta: செம்புத் தைலக் கிண்ணம் மற்றும் மெருகூட்டப்பட்ட மண் நறுமணச் சாடிகள்
era: Sangam Era to Modern Era
year_start: -300
year_end: 2000
thinai: marutham
summary_en: Specialized vessels for extracting and storing floral scents: wide-rimmed glazed earthenware jars (bharani) designed to maintain cool interior temperatures during multi-day floral maceration, and airtight hand-hammered copper vessels (thailam kinnam / kuppi) used to store concentrated jasmine scented oils.
summary_ta: நறுமணத்தை உறிஞ்சவும் பாதுகாக்கவும் பயன்படும் தனித்துவப் பாண்டங்கள்: மலர் ஊறவைப்பின் போது உள்புறக் குளிர்ச்சியை நிலைநிறுத்தும் மெருகூட்டப்பட்ட மண் சாடிகள் (பரணி), அடர்ந்த வாசனைத் தைலங்களை ஆவியாகாமல் காக்கும் செம்புத் தைலக் கிண்ணங்கள் மற்றும் குப்பிகள்.
sources:
  - Silappadikaram: fragrant oils kept in metallic cups and earthen jars
  - Archaeological Survey of India: Excavations at Keezhadi (pottery and cosmetic implements)
  - K. T. Achaya: Everyday Art and Life in Ancient India
---

# Copper Thailam Kinnam & Glazed Terracotta Enfleurage Fragrance Vessels

The physical chemistry of traditional lipid-based floral extraction required inert, impermeable storage artifacts that prevented volatilization, light degradation, and lipid rancidity.

### 1. Glazed Bharani (Terracotta Enfleurage Jars)
- Heavy, thick-walled earthenware vessels lined with natural alkaline mineral slip or lead-free wood-ash glazes.
- The dense clay walls provide high thermal inertia, buffering internal oil batches from the intense daytime heat spikes of Tamil summers.
- Wide mouths allow artisans to easily introduce and extract dense floral layers without crushing the petals against the rim.

### 2. Copper Thailam Kinnam & Flasks
- Hand-hammered sheet copper (*chembu*) vessels and small ewers (*kuppi*) fitted with snug-fitting brass or wooden stoppers.
- The interior surfaces are traditionally tinned (*eeyam poosal*) to prevent acidic copper oxide reactions with organic fatty acids.
- Copper's opacity ensures complete protection from photochemical oxidation, preserving sensitive monoterpene volatiles from ultraviolet degradation over years of storage.
"""
  },
  {
    "slug": "concept-jasminum-sambac-benzyl-acetate-terpenoid-volatilization-and-bud-opening-kinetics",
    "file": "concept-jasminum-sambac-benzyl-acetate-terpenoid-volatilization-and-bud-opening-kinetics.md",
    "category": "concept",
    "name_en": "Jasminum Sambac Benzyl Acetate Terpenoid Volatilization & Bud-Opening Kinetics",
    "name_ta": "குண்டுமல்லி பென்சைல் அசிட்டேட் மற்றும் நறுமண மூலக்கூறு ஆவியாதல் இயக்கவியல்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "The biophysical and biochemical kinetics of Jasminum sambac floral anthesis: nocturnal corolla expansion triggers an explosive emission of volatile organic compounds dominated by benzyl acetate, linalool, cis-jasmone, methyl anthranilate, and indole, driven by circadian clock enzymes that peak between dusk and midnight.",
    "summary_ta": "குண்டுமல்லி மலர் விரிதலின் தாவர உடலியல் மற்றும் உயிர்வேதியியல் இயக்கவியல்: அந்தி முதல் நள்ளிரவு வரை உச்சமடையும் உயிரியல் கடிகார வினைகளால் பென்சைல் அசிட்டேட், லினலூல், சிஸ்-ஜாஸ்மோன், மெத்தில் ஆந்த்ரானிலேட் மற்றும் இன்டோல் ஆகிய ஆவியாகும் நறுமண மூலக்கூறுகளின் வெடிப்பு உமிழ்வு.",
    "sources": [
      "Phytochemistry: Volatile constituents of Jasminum sambac Ait.",
      "Madurai Malligai Geographical Indication (GI Application No. 200, 2013)",
      "Plant Physiology: Circadian Regulation of Floral Scent Emission in Oleaceae"
    ],
    "content": """---
slug: concept-jasminum-sambac-benzyl-acetate-terpenoid-volatilization-and-bud-opening-kinetics
category: concept
name_en: Jasminum Sambac Benzyl Acetate Terpenoid Volatilization & Bud-Opening Kinetics
name_ta: குண்டுமல்லி பென்சைல் அசிட்டேட் மற்றும் நறுமண மூலக்கூறு ஆவியாதல் இயக்கவியல்
era: Sangam Era to Modern Era
year_start: -300
year_end: 2000
thinai: marutham
summary_en: The biophysical and biochemical kinetics of Jasminum sambac floral anthesis: nocturnal corolla expansion triggers an explosive emission of volatile organic compounds dominated by benzyl acetate, linalool, cis-jasmone, methyl anthranilate, and indole, driven by circadian clock enzymes that peak between dusk and midnight.
summary_ta: குண்டுமல்லி மலர் விரிதலின் தாவர உடலியல் மற்றும் உயிர்வேதியியல் இயக்கவியல்: அந்தி முதல் நள்ளிரவு வரை உச்சமடையும் உயிரியல் கடிகார வினைகளால் பென்சைல் அசிட்டேட், லினலூல், சிஸ்-ஜாஸ்மோன், மெத்தில் ஆந்த்ரானிலேட் மற்றும் இன்டோல் ஆகிய ஆவியாகும் நறுமண மூலக்கூறுகளின் வெடிப்பு உமிழ்வு.
sources:
  - Phytochemistry: Volatile constituents of Jasminum sambac Ait.
  - Madurai Malligai Geographical Indication (GI Application No. 200, 2013)
  - Plant Physiology: Circadian Regulation of Floral Scent Emission in Oleaceae
---

# Jasminum Sambac Benzyl Acetate Terpenoid Volatilization & Bud-Opening Kinetics

The celebrated floral fragrance of *Madurai Malligai* (*Jasminum sambac* Ait.) represents a precisely tuned physiological rhythm evolved for nocturnal moth pollination and perfected through millennia of selective propagation in the Vaigai river basin.

### 1. Molecular Composition of Madurai Jasmine Essence
- Gas chromatography and mass spectrometry reveal over 100 volatile chemical constituents, with five dominant odor-active compounds:
  - **Benzyl Acetate (25–40%)**: The primary ester responsible for the sweet, penetrating, fruity-floral top note.
  - **Linalool (10–20%)**: A monoterpene alcohol conferring fresh, citrusy, clean floral undertones.
  - **Cis-Jasmone (3–6%)**: A cyclic ketone providing the distinct rich, warm herbal-jasmine heart.
  - **Methyl Anthranilate (2–5%)**: A nitrogenous ester introducing a narcotic, sweet orange-blossom depth.
  - **Indole (1–4%)**: An aromatic heterocyclic molecule that in trace concentrations gives jasmine its heavy, sensual, animalic tenacity.

### 2. Anthesis Kinetics and Volatile Burst
- During the daylight bud phase (*mottu*), volatile synthesis enzymes are dormant, and scent emission is negligible.
- As twilight approaches and ambient temperature drops, photoreceptors signal the circadian upregulation of acetyltransferases and terpene synthases.
- At 6:00 PM to 9:00 PM, petal cell walls loosen through expansin activity, water rushes into petal vacuoles, and the bud unfurls into full blossom.
- Concurrently, volatile molecules partition out of liquid cell sap and vaporize rapidly through petal stomatal apertures in an explosive **volatile burst**, filling the evening air with scent.
"""
  },
  {
    "slug": "concept-bast-fiber-capillary-water-retention-and-petiole-turgor-preservation-mechanics",
    "file": "concept-bast-fiber-capillary-water-retention-and-petiole-turgor-preservation-mechanics.md",
    "category": "concept",
    "name_en": "Bast-Fiber Capillary Water Retention & Petiole Turgor Preservation Mechanics",
    "name_ta": "வாழைநார் நுண்குழல் நீர்ப்பிடிப்பு மற்றும் மலர்க்காம்பு விறைப்புத்தன்மை காப்பு",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Biomechanical and transport physics explaining why plantain pseudostem bast fibers preserve floral freshness: hierarchical cellulose micro-capillaries hold unbound capillary water, providing continuous hydrostatic potential to severed pedicel tracheids via capillary suction and preventing cell plasmolysis.",
    "summary_ta": "வாழைநார் மலர்களின் புத்துணர்ச்சியைப் பாதுகாக்கும் இயற்பியல் மற்றும் கடத்தல் இயக்கவியல்: செல்லுலோஸ் நுண்குழாய் நுண்நீர்ப்பிடிப்பு துண்டிக்கப்பட்ட காம்புகளுக்கு தொடர் நீரியல் அழுத்தத்தை வழங்கி, செல் சுருங்குதலைத் தடுத்து விறைப்புத்தன்மையைத் தக்கவைக்கிறது.",
    "sources": [
      "Carbohydrate Polymers: Mechanical and Sorption Properties of Musa Bast Fibers",
      "Annals of Botany: Water Transport Dynamics in Cut Flowers and Petiole Turgor",
      "Traditional Floricultural Knowledge Systems of South India"
    ],
    "content": """---
slug: concept-bast-fiber-capillary-water-retention-and-petiole-turgor-preservation-mechanics
category: concept
name_en: Bast-Fiber Capillary Water Retention & Petiole Turgor Preservation Mechanics
name_ta: வாழைநார் நுண்குழல் நீர்ப்பிடிப்பு மற்றும் மலர்க்காம்பு விறைப்புத்தன்மை காப்பு
era: Sangam Era to Modern Era
year_start: -300
year_end: 2000
thinai: marutham
summary_en: Biomechanical and transport physics explaining why plantain pseudostem bast fibers preserve floral freshness: hierarchical cellulose micro-capillaries hold unbound capillary water, providing continuous hydrostatic potential to severed pedicel tracheids via capillary suction and preventing cell plasmolysis.
summary_ta: வாழைநார் மலர்களின் புத்துணர்ச்சியைப் பாதுகாக்கும் இயற்பியல் மற்றும் கடத்தல் இயக்கவியல்: செல்லுலோஸ் நுண்குழாய் நுண்நீர்ப்பிடிப்பு துண்டிக்கப்பட்ட காம்புகளுக்கு தொடர் நீரியல் அழுத்தத்தை வழங்கி, செல் சுருங்குதலைத் தடுத்து விறைப்புத்தன்மையைத் தக்கவைக்கிறது.
sources:
  - Carbohydrate Polymers: Mechanical and Sorption Properties of Musa Bast Fibers
  - Annals of Botany: Water Transport Dynamics in Cut Flowers and Petiole Turgor
  - Traditional Floricultural Knowledge Systems of South India
---

# Bast-Fiber Capillary Water Retention & Petiole Turgor Preservation Mechanics

The stringing of jasmine blossoms with plantain fiber (*vazhai naar*) is not merely an aesthetic choice, but an ingenious biological micro-hydration delivery system developed empirically over centuries.

### 1. Micro-Capillary Structure of Musa Bast Fibers
- Plantain pseudostem fibers consist of hollow elongated sclerenchyma cells arranged in longitudinal parallel bundles.
- These lumens and cell walls are rich in hydrophilic amorphous cellulose and hemicellulose, capable of absorbing up to 250% of their dry weight in water.
- Unlike synthetic polymers which are hydrophobic, or cotton thread which rapidly releases surface moisture and collapses, wet plantain fiber retains water within internal micro-voids under capillary tension.

### 2. Capillary Action and Hydrostatic Continuity
- When tied tightly around a flower's cut pedicel (*kaambu*), the moist fibers form an intimate contact meniscus with the exposed xylem vessels.
- Transpirational pull from the calyx and bud surface draws water out of the fiber's micro-reservoirs, sustaining positive turgor pressure within petiole parenchymal cells.
- This prevents cellular plasmolysis (wilting), keeps the pedicel firm and green, and delays the synthesis of ethylene that induces abscission and petiole detachment.
"""
  },
  {
    "slug": "concept-sangam-marutham-poo-vanigam-and-evening-malligai-adornment-aesthetics",
    "file": "concept-sangam-marutham-poo-vanigam-and-evening-malligai-adornment-aesthetics.md",
    "category": "concept",
    "name_en": "Sangam Marutham Poo-Vanigam & Evening Malligai Adornment Aesthetics",
    "name_ta": "சங்க மருதப் பூ வணிகம் மற்றும் மாலை மல்லிகை அணிதல் அழகியல்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "Socio-cultural aesthetics and urban commerce of flower trade (poo-vanigam) in Sangam Marutham urban centers; the evening adornment of braided hair with tightly knotted fragrant jasmine strings (kannik-kattu), celebrating romantic union (urin-kaappu) and civic refinement in Pandyan literature.",
    "summary_ta": "சங்க மருத நிலத்துப் பூ வணிகத்தின் (பூ வணிகம்) சமூக அழகியல் மற்றும் நகரப் பண்பாடு; கூந்தலில் நறுமண மல்லிகைக் கண்ணி சூடுதல், பாண்டிய இலக்கியங்களில் பதிவு செய்யப்பட்ட இல்லற இன்பம் மற்றும் நகர நாகரிக மலர் அலங்கார மரபு.",
    "sources": [
      "Silappadikaram (Kadaladu Kadhai): evening twilight markets of Madurai",
      "Maduraikkanji (lines 400-430): description of flower merchants and evening bazaars",
      "Kalaignar M. Karunanidhi: Sangat Tamizh (Aesthetic essays on Sangam poetry)"
    ],
    "content": """---
slug: concept-sangam-marutham-poo-vanigam-and-evening-malligai-adornment-aesthetics
category: concept
name_en: Sangam Marutham Poo-Vanigam & Evening Malligai Adornment Aesthetics
name_ta: சங்க மருதப் பூ வணிகம் மற்றும் மாலை மல்லிகை அணிதல் அழகியல்
era: Sangam Era to Modern Era
year_start: -300
year_end: 2000
thinai: marutham
summary_en: Socio-cultural aesthetics and urban commerce of flower trade (poo-vanigam) in Sangam Marutham urban centers; the evening adornment of braided hair with tightly knotted fragrant jasmine strings (kannik-kattu), celebrating romantic union (urin-kaappu) and civic refinement in Pandyan literature.
summary_ta: சங்க மருத நிலத்துப் பூ வணிகத்தின் (பூ வணிகம்) சமூக அழகியல் மற்றும் நகரப் பண்பாடு; கூந்தலில் நறுமண மல்லிகைக் கண்ணி சூடுதல், பாண்டிய இலக்கியங்களில் பதிவு செய்யப்பட்ட இல்லற இன்பம் மற்றும் நகர நாகரிக மலர் அலங்கார மரபு.
sources:
  - Silappadikaram (Kadaladu Kadhai): evening twilight markets of Madurai
  - Maduraikkanji (lines 400-430): description of flower merchants and evening bazaars
  - Kalaignar M. Karunanidhi: Sangat Tamizh (Aesthetic essays on Sangam poetry)
---

# Sangam Marutham Poo-Vanigam & Evening Malligai Adornment Aesthetics

In the classical Tamil poetry of the Sangam era, the city of Madurai was epitomized by its sensory richness, where the fragrant aroma of fresh jasmine blossoms governed both civic commerce (*poo-vanigam*) and intimate poetic conventions (*agam*).

### 1. Urban Flower Commerce: The Allangadi Night Markets
- Sangam anthologies describe Madurai as possessing two complementary markets: the morning bazaar (**Naalangadi**) and the vibrant evening market (**Allangadi**).
- In the Allangadi, flower vendors (*poovilaingargal*) set up bustling stalls under oil lamps, selling freshly knotted garlands, coronets (*kanni*), and floral fringes to citizens returning from daily labor.
- Jasmine held the pre-eminent position among commercial blossoms due to its ability to bloom right at dusk, filling the illuminated night streets with an intoxicating fragrance.

### 2. Hair Adornment and Emotional Poetics (*Agam*)
- In Tamil aesthetics, women braided freshly harvested jasmine strands into dark oiled tresses (*koondhal*), an adornment celebrated in classical verses as mimicking white crane feathers against dark rainclouds.
- The cool, soothing floral fragrance was believed to harmonize body humors (*pitham* balance) and evoke tender affection, marking domestic reunion after daily toil.
"""
  },
  {
    "slug": "institution-madurai-meenakshi-temple-nandavanam-garland-guilds-and-poo-kaikolar-endowments",
    "file": "institution-madurai-meenakshi-temple-nandavanam-garland-guilds-and-poo-kaikolar-endowments.md",
    "category": "institution",
    "name_en": "Madurai Meenakshi Temple Nandavanam Garland Guilds & Poo-Kaikolar Endowments",
    "name_ta": "மதுரை மீனாட்சி அம்மன் கோயில் நந்தவன மாலைக் கைவினைஞர் மற்றும் பூக்கைக்கோளர் அறக்கொடைகள்",
    "era": "Pandya Era to Nayaka Era",
    "year_start": 600,
    "year_end": 1700,
    "thinai": "marutham",
    "summary_en": "Institutional infrastructure governing temple floriculture in Madurai: dedicated sacred garden estates (nandavanam) maintained by hereditary floricultural guilds (Poo-Kaikolar and Malakkatti lineages), endowed with perpetual royal land grants (thiruppalli-thaamam) to provide fresh jasmine garlands for daily deity rituals.",
    "summary_ta": "மதுரை மீனாட்சி சுந்தரேசுவரர் திருக்கோயில் நந்தவனங்கள், பூக்கட்டும் கைக்கோளர் மற்றும் பரம்பரை மலர் கைவினைஞர் தொழிற்குழுக்கள்; நாள் வழிபாடுகளுக்குத் தடையின்றி மல்லிகைப் பூமாலைகளை வழங்கிய பாண்டிய மற்றும் நாயக்கர் காலத் திருப்பள்ளித்தாமக் கொடைகள்.",
    "sources": [
      "South Indian Inscriptions (SII), Vol. XIV: Pandyan Inscriptions of Madurai",
      "K. V. Raman: Pandiyar Varalaru (Madurai Temple Administration)",
      "Temple Administration Records of Sri Meenakshi Sundareswarar Temple"
    ],
    "content": """---
slug: institution-madurai-meenakshi-temple-nandavanam-garland-guilds-and-poo-kaikolar-endowments
category: institution
name_en: Madurai Meenakshi Temple Nandavanam Garland Guilds & Poo-Kaikolar Endowments
name_ta: மதுரை மீனாட்சி அம்மன் கோயில் நந்தவன மாலைக் கைவினைஞர் மற்றும் பூக்கைக்கோளர் அறக்கொடைகள்
era: Pandya Era to Nayaka Era
year_start: 600
year_end: 1700
thinai: marutham
summary_en: Institutional infrastructure governing temple floriculture in Madurai: dedicated sacred garden estates (nandavanam) maintained by hereditary floricultural guilds (Poo-Kaikolar and Malakkatti lineages), endowed with perpetual royal land grants (thiruppalli-thaamam) to provide fresh jasmine garlands for daily deity rituals.
summary_ta: மதுரை மீனாட்சி சுந்தரேசுவரர் திருக்கோயில் நந்தவனங்கள், பூக்கட்டும் கைக்கோளர் மற்றும் பரம்பரை மலர் கைவினைஞர் தொழிற்குழுக்கள்; நாள் வழிபாடுகளுக்குத் தடையின்றி மல்லிகைப் பூமாலைகளை வழங்கிய பாண்டிய மற்றும் நாயக்கர் காலத் திருப்பள்ளித்தாமக் கொடைகள்.
sources:
  - South Indian Inscriptions (SII), Vol. XIV: Pandyan Inscriptions of Madurai
  - K. V. Raman: Pandiyar Varalaru (Madurai Temple Administration)
  - Temple Administration Records of Sri Meenakshi Sundareswarar Temple
---

# Madurai Meenakshi Temple Nandavanam Garland Guilds & Poo-Kaikolar Endowments

The preservation and economic continuity of jasmine floriculture across centuries was underpinned by the institutional matrix of the **Madurai Meenakshi Sundareswarar Temple**, which maintained extensive agro-botanical garden reserves and hereditary artisan guilds.

### 1. Sacred Flower Estates (*Nandavanam*)
- Epigraphs from the Second Pandya Empire and Nayaka rulers record endowments of tax-exempt garden lands (**thiruppalli-thaamam / nandavanam**) located on the perimeter of the Vaigai river.
- These gardens were carefully irrigated via dedicated feeder channels and cultivated with heirloom *Gundu Malligai* bushes. Skilled horticulturists pruned bushes, pruned soil, and managed organic manure additions according to lunar cycles.

### 2. Guild Organization: The Poo-Kaikolar & Malakkatti Guilds
- The daily fabrication of temple garlands was entrusted to organized artisan corporations known in stone inscriptions as **Malakkatti** or **Poo-Kaikolar**.
- These guilds observed rigorous purity protocols: bathing before dawn, working in silence, and crafting specialized ritual garlands:
  - **Kattina Poo**: Dense cylindrical strings of buds.
  - **Thodutha Maalai**: Heavy layered garlands framing the deity idols.
  - **Ven-chamaram**: Floral flywhisks constructed from thousands of jasmine buds on bamboo cores.
- The guilds were compensated through hereditary shares of temple grain, consecrated food (*prasadam*), and residential quarters in designated streets (*Poo-Kollai theru*) surrounding the temple gopurams.
"""
  },
  {
    "slug": "text-sangam-silappadikaram-and-maduraikkanji-verses-on-allangadi-flower-markets-and-malligai",
    "file": "text-sangam-silappadikaram-and-maduraikkanji-verses-on-allangadi-flower-markets-and-malligai.md",
    "category": "text",
    "name_en": "Sangam Silappadikaram & Maduraikkanji Verses on Allangadi Flower Markets & Malligai",
    "name_ta": "அங்காடி மலர்ச் சந்தை மற்றும் மல்லிகை குறித்த சிலப்பதிகாரம், மதுரைக் காஞ்சிப் பாடல்கள்",
    "era": "Sangam Era to Post-Sangam Era",
    "year_start": -200,
    "year_end": 500,
    "thinai": "marutham",
    "summary_en": "Classical Tamil poetic verses from Ilango Adigal's Silappadikaram and Maruthan Ilanaganar's Maduraikkanji providing direct literary and historical evidence of Madurai's bustling flower trade, midnight floral markets, fragrant thailam unguents, and nocturnal jasmine adornment traditions.",
    "summary_ta": "மதுரையின் இரவுக் கடைவீதிகள் (அல்லங்காடி), மல்லிகைப் பூ வணிகம், நறுமணத் தைலங்கள் மற்றும் மாலை மலர் அலங்காரங்கள் பற்றி விவரிக்கும் சிலப்பதிகாரம் மற்றும் மதுரைக் காஞ்சிப் பனுவல்கள் தரும் செவ்விலக்கியச் சான்றுகள்.",
    "sources": [
      "Ilango Adigal: Silappadikaram (Kadaladu Kadhai & Kolaikkala Kadhai)",
      "Mangudi Maruthanar: Maduraikkanji (Pattuppattu)",
      "U. V. Swaminatha Iyer: Critical Editions of Sangam Literature"
    ],
    "content": """---
slug: text-sangam-silappadikaram-and-malligai-verses
category: text
name_en: Sangam Silappadikaram & Maduraikkanji Verses on Allangadi Flower Markets & Malligai
name_ta: அங்காடி மலர்ச் சந்தை மற்றும் மல்லிகை குறித்த சிலப்பதிகாரம், மதுரைக் காஞ்சிப் பாடல்கள்
era: Sangam Era to Post-Sangam Era
year_start: -200
year_end: 500
thinai: marutham
summary_en: Classical Tamil poetic verses from Ilango Adigal's Silappadikaram and Maruthan Ilanaganar's Maduraikkanji providing direct literary and historical evidence of Madurai's bustling flower trade, midnight floral markets, fragrant thailam unguents, and nocturnal jasmine adornment traditions.
summary_ta: மதுரையின் இரவுக் கடைவீதிகள் (அல்லங்காடி), மல்லிகைப் பூ வணிகம், நறுமணத் தைலங்கள் மற்றும் மாலை மலர் அலங்காரங்கள் பற்றி விவரிக்கும் சிலப்பதிகாரம் மற்றும் மதுரைக் காஞ்சிப் பனுவல்கள் தரும் செவ்விலக்கியச் சான்றுகள்.
sources:
  - Ilango Adigal: Silappadikaram (Kadaladu Kadhai & Kolaikkala Kadhai)
  - Mangudi Maruthanar: Maduraikkanji (Pattuppattu)
  - U. V. Swaminatha Iyer: Critical Editions of Sangam Literature
---

# Sangam Silappadikaram & Maduraikkanji Verses on Allangadi Flower Markets & Malligai

The literary heritage of classical Tamil Nadu offers vivid, primary documentation of the central cultural and economic role played by jasmine floriculture in the ancient Pandya capital of Madurai.

### 1. Maduraikkanji: The Sensory Cityscape
- In *Maduraikkanji* (lines 400–435), the poet Mangudi Maruthanar sings to the Pandya king Nedunchezhian, detailing the vibrant civic life of Madurai.
- He depicts how flower merchants display heap upon heap of white jasmine blossoms resembling fresh hillocks of snow, and describes the fragrance drifting across broad avenues, mingling with sandal paste and aloe wood incense smoke.

### 2. Silappadikaram: Allangadi and Flower Vendors
- In the epic *Silappadikaram*, Ilango Adigal vividly portrays Kovalan and Kannagi entering Madurai.
- The poet catalogues the specialized streets of the city, expressly noting the stalls of women selling freshly bound jasmine garlands strung with plantain fiber (*vazhai naar*), and wealthy merchant citizens purchasing fresh blossoms as dusk settles over the Vaigai river banks.
"""
  },
  {
    "slug": "place-madurai-ancient-pandya-malligai-floriculture-haven",
    "file": "place-madurai-ancient-pandya-malligai-floriculture-haven.md",
    "category": "place",
    "name_en": "Madurai: Ancient Pandya Malligai Floriculture Haven",
    "name_ta": "மதுரை: பண்டைய பாண்டிய மல்லிகைப் பூம்படுகை மற்றும் வாசனைத் தலம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "marutham",
    "summary_en": "The historic epicenter of Tamil jasmine floriculture in the fertile alluvial plains of the Vaigai river basin in Madurai; characterized by ideal clay-loam soil rich in iron and phosphorus, warm sunny days and cool dewy nights, nurturing thick-petaled, long-petioled Jasminum sambac blooms of extraordinary fragrance and shelf-life.",
    "summary_ta": "வைகை ஆற்றின் வண்டல் சமவெளியில் அமைந்துள்ள தமிழ் மல்லிகைப் பூம்படுகையின் வரலாற்று மையம்; இரும்பு மற்றும் பாஸ்பரஸ் சத்துமிக்க வண்டல் களிமண், பகல் வெயிலும் இரவுப் பனிப்பொழிவும் இணைந்த தட்பவெப்பம், தடித்த இதழ்களும் நீளமான காம்பும் கொண்ட தனித்துவ வாசனை குண்டுமல்லியின் தொட்டில்.",
    "sources": [
      "Madurai District Gazetteers (W. Francis, 1906)",
      "Geographical Indications Registry: Madurai Malligai Certificate No. 200",
      "K. A. Nilakanta Sastri: The Pandyan Kingdom"
    ],
    "content": """---
slug: place-madurai-ancient-pandya-malligai-floriculture-haven
category: place
name_en: "Madurai: Ancient Pandya Malligai Floriculture Haven"
name_ta: "மதுரை: பண்டைய பாண்டிய மல்லிகைப் பூம்படுகை மற்றும் வாசனைத் தலம்"
era: Sangam Era to Modern Era
year_start: -300
year_end: 2000
thinai: marutham
summary_en: The historic epicenter of Tamil jasmine floriculture in the fertile alluvial plains of the Vaigai river basin in Madurai; characterized by ideal clay-loam soil rich in iron and phosphorus, warm sunny days and cool dewy nights, nurturing thick-petaled, long-petioled Jasminum sambac blooms of extraordinary fragrance and shelf-life.
summary_ta: வைகை ஆற்றின் வண்டல் சமவெளியில் அமைந்துள்ள தமிழ் மல்லிகைப் பூம்படுகையின் வரலாற்று மையம்; இரும்பு மற்றும் பாஸ்பரஸ் சத்துமிக்க வண்டல் களிமண், பகல் வெயிலும் இரவுப் பனிப்பொழிவும் இணைந்த தட்பவெப்பம், தடித்த இதழ்களும் நீளமான காம்பும் கொண்ட தனித்துவ வாசனை குண்டுமல்லியின் தொட்டில்.
sources:
  - Madurai District Gazetteers (W. Francis, 1906)
  - Geographical Indications Registry: Madurai Malligai Certificate No. 200
  - K. A. Nilakanta Sastri: The Pandyan Kingdom
---

# Madurai: Ancient Pandya Malligai Floriculture Haven

Known as the *City of Jasmine* (*Malligai Maanagar*), **Madurai** represents the geographical, agro-climatic, and spiritual capital of *Jasminum sambac* cultivation in South India.

### 1. Agro-Climatic Terroir of the Vaigai Basin
- The alluvial floodplains of the Vaigai basin provide well-drained, slightly alkaline red clay-loam soils with high mineral concentrations of iron, potassium, and magnesium.
- The climatic envelope features high solar radiation during the day (promoting starch and terpene precursor synthesis) followed by sharp drops in night temperatures with heavy dew fall, which stimulates the nocturnal synthesis of volatile essential oils without thermal dissipation.

### 2. Botanical Uniqueness of 'Madurai Malli'
- The local ecotype, recognized with Geographical Indication (GI) status, is characterized by thick, succulent corolla petals, deep green persistent calyces, and thick, sturdy pedicels that fit snugly into plantain fiber knots.
- These structural adaptations provide exceptional resilience against bruising and drying during handling, making it the most celebrated floral export of Tamil civilization.
"""
  }
]

EDGES = [
  (
    "technology-dawn-bud-harvesting-and-plantain-fiber-knotting-vascular-hydration-technology",
    "UTILIZES_ARTIFACT",
    "artifact-vazhai-naar-plantain-bast-fibers-brass-poo-koodai-and-bamboo-drying-thattoor",
    "material_culture", "Sangam Era to Modern Era",
    "Dawn jasmine harvesting employs moist plantain bast fiber (vazhai naar) and ventilated baskets for garland stringing.",
    "Maduraikkanji & GI Technical Records"
  ),
  (
    "technology-dawn-bud-harvesting-and-plantain-fiber-knotting-vascular-hydration-technology",
    "APPLIES_CONCEPT",
    "concept-bast-fiber-capillary-water-retention-and-petiole-turgor-preservation-mechanics",
    "material_culture", "Sangam Era to Modern Era",
    "Plantain fiber knotting applies capillary water retention physics to hydrate cut floral pedicels.",
    "TNAU Floriculture Research"
  ),
  (
    "technology-cold-sesame-enfleurage-and-vasana-thailam-jasmine-volatile-extraction-technology",
    "UTILIZES_ARTIFACT",
    "artifact-copper-thailam-kinnam-and-glazed-terracotta-enfleurage-fragrance-vessels",
    "material_culture", "Sangam Era to Modern Era",
    "Cold sesame enfleurage utilizes glazed earthenware bharani jars and copper flasks for scent steeping.",
    "Silappadikaram & Archaeological records"
  ),
  (
    "technology-cold-sesame-enfleurage-and-vasana-thailam-jasmine-volatile-extraction-technology",
    "APPLIES_CONCEPT",
    "concept-jasminum-sambac-benzyl-acetate-terpenoid-volatilization-and-bud-opening-kinetics",
    "material_culture", "Sangam Era to Modern Era",
    "Lipid enfleurage exploits the nocturnal volatile burst kinetics of Jasminum sambac to absorb monoterpenes.",
    "Journal of Essential Oil Research"
  ),
  (
    "concept-sangam-marutham-poo-vanigam-and-evening-malligai-adornment-aesthetics",
    "DOCUMENTED_IN",
    "text-sangam-silappadikaram-and-maduraikkanji-verses-on-allangadi-flower-markets-and-malligai",
    "material_culture", "Sangam Era to Post-Sangam Era",
    "Evening flower market trade and hair adornment aesthetics are celebrated in Maduraikkanji and Silappadikaram.",
    "Classical Sangam Text Editions"
  ),
  (
    "institution-madurai-meenakshi-temple-nandavanam-garland-guilds-and-poo-kaikolar-endowments",
    "LOCATED_AT",
    "place-madurai-ancient-pandya-malligai-floriculture-haven",
    "material_culture", "Pandya Era to Modern Era",
    "The sacred nandavanam estates and garland weaver guilds are anchored at the Madurai Meenakshi Amman temple.",
    "South Indian Inscriptions Vol. XIV"
  ),
  (
    "institution-madurai-meenakshi-temple-nandavanam-garland-guilds-and-poo-kaikolar-endowments",
    "EMPLOYED_TECHNOLOGY",
    "technology-dawn-bud-harvesting-and-plantain-fiber-knotting-vascular-hydration-technology",
    "material_culture", "Pandya Era to Modern Era",
    "Temple garland guilds strictly mandated dawn bud harvesting and plantain fiber tying for ritual longevity.",
    "Madurai Temple Administration Inscriptions"
  ),
  (
    "place-madurai-ancient-pandya-malligai-floriculture-haven",
    "PRODUCED",
    "artifact-vazhai-naar-plantain-bast-fibers-brass-poo-koodai-and-bamboo-drying-thattoor",
    "material_culture", "Sangam Era to Modern Era",
    "Madurai agro-ecological craft produced distinctive floricultural toolkits including plantain bast and woven baskets.",
    "Madurai District Gazetteers"
  ),
  (
    "technology-cold-sesame-enfleurage-and-vasana-thailam-jasmine-volatile-extraction-technology",
    "PRACTICED_IN",
    "place-madurai-ancient-pandya-malligai-floriculture-haven",
    "material_culture", "Sangam Era to Modern Era",
    "Cold lipid enfleurage and vasana thailam production were concentrated in ancient Madurai perfumer quarters.",
    "Silappadikaram (Allangadi passages)"
  ),
  (
    "text-sangam-silappadikaram-and-maduraikkanji-verses-on-allangadi-flower-markets-and-malligai",
    "DESCRIBES_PLACE",
    "place-madurai-ancient-pandya-malligai-floriculture-haven",
    "material_culture", "Sangam Era to Post-Sangam Era",
    "Sangam poems celebrate Madurai as the glorious urban capital of night flower markets and fragrant jasmine.",
    "Maduraikkanji"
  )
]

def get_embedding(text: str) -> list:
    resp = requests.post(OLLAMA_URL, json={"model": MODEL_NAME, "prompt": text})
    resp.raise_for_status()
    return resp.json()["embedding"]

def main():
    print("=== Phase 1: Markdown Dossiers Authoring ===")
    for d in DOSSIERS:
        sub = CATEGORY_DIRS[d["category"]]
        path = os.path.join(DOSSIER_DIR, sub, d["file"])
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(d["content"].strip() + "\n")
        print(f"Wrote dossier: {path}")

    print("=== Phase 2: PostgreSQL Lore Nodes Upsert ===")
    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    for d in DOSSIERS:
        props = {
            "source_file": f"{CATEGORY_DIRS[d['category']]}/{d['file']}",
            "civilization": "Ancient Tamil",
            "batch": "batch_63",
            "corpus": "madurai_malligai_floriculture"
        }
        if d["category"] == "place":
            props["coordinates"] = [9.9252, 78.1198]
            props["haven_type"] = "monument"

        cur.execute("""
            INSERT INTO lore_nodes (
                slug, node_type, name_en, name_ta, era, year_start, year_end,
                thinai, summary_en, summary_ta, sources, layer, properties
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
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
            d["summary_ta"], d["sources"], "material_culture", json.dumps(props)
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
