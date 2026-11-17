#!/usr/bin/env python3
"""
Harvester: Batch 65 Corpus 1 - Ancient Tamil Pearl Fishery & Underwater Chank Diving
(Pinctada Radiata Oyster Banks, Granite Sinking Stones, Kadal-Katti Shark Warders, Soravu Sieves & Korkai Mart)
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
    "slug": "technology-gulf-of-mannar-pearl-oyster-bank-free-diving-technology",
    "file": "technology-gulf-of-mannar-pearl-oyster-bank-free-diving-technology.md",
    "category": "technology",
    "name_en": "Gulf of Mannar Pearl Oyster Bank Free-Diving Technology",
    "name_ta": "மன்னார் வளைகுடா முத்துச் சிப்பிப் படுகை மூழ்கு தொழில்நுட்பம்",
    "era": "Classical Sangam to Medieval Era",
    "year_start": -300,
    "year_end": 1300,
    "thinai": "neithal",
    "summary_en": "Ancient breath-hold free-diving techniques in the submarine oyster beds (paaru) of the Gulf of Mannar down to 10-20 fathoms (60-120 feet); divers plunge rapidly using granite foot-sinkers, scrape wild Pinctada radiata oysters into neck-slung nets within 90 seconds, and yank guide cords for surface haulage.",
    "summary_ta": "மன்னார் வளைகுடாவின் 10-20 பாகம் (60-120 அடி) ஆழக் கடல் படுகைகளில் (பாறுகள்) கருங்கல் மூழ்குக் கல்லைக் காலில் மாட்டி மூச்சடக்கி மூழ்கி, 90 வினாடிகளுக்குள் முத்துச் சிப்பிகளைப் பறித்து கழுத்து வலையில் நிரப்பி, கயிறு அசைத்து மேலேறும் பண்டைத் தமிழ் மூழ்கு நுட்பம்.",
    "sources": [
      "Maduraikkanji: Korkai Neithal Maritime Verses",
      "Periplus of the Erythraean Sea: Kolkhoi Pearl Fishery Records",
      "Epigraphia Carnatica & South Indian Inscriptions Vol XIV: Pandya Marine Endowments"
    ],
    "content": """---
slug: technology-gulf-of-mannar-pearl-oyster-bank-free-diving-technology
category: technology
name_en: Gulf of Mannar Pearl Oyster Bank Free-Diving Technology
name_ta: மன்னார் வளைகுடா முத்துச் சிப்பிப் படுகை மூழ்கு தொழில்நுட்பம்
era: Classical Sangam to Medieval Era
thinai: neithal
tags: [pearl-diving, gulf-of-mannar, pinctada-radiata, free-diving, muthuk-kulippu, neithal, korkai]
---

# Gulf of Mannar Pearl Oyster Bank Free-Diving Technology
(மன்னார் வளைகுடா முத்துச் சிப்பிப் படுகை மூழ்கு தொழில்நுட்பம்)

## 1. Overview & Civilizational Significance
The Gulf of Mannar and Palk Bay sheltered the richest natural pearl oyster beds (*Pinctada radiata* and *Pinctada margaritifera*, முத்துச் சிப்பி) in antiquity. Ancient Tamil mariners developed sophisticated physiological free-diving methodologies (*muthuk-kulippu*) operating between March and May when coastal waters were calmest and clearest.

At submarine coral and caliche rock ridges (*paaru*), divers reached depths between 10 and 20 fathoms (60 to 120 feet) without mechanical breathing apparatus, establishing Korkai as the primary pearl export hub of the ancient Indian Ocean.

## 2. Diving Methodology & Physiological Execution
1. **Descent Ballast**: Divers grasped a looped hemp/coir haul rope attached to a conical 15-20 kg granite sinking stone (*amukku-kal*). Standing with one foot in the rope stirrup, the diver exhaled partially to reduce buoyancy and plunged rapidly, reaching seabed floor within 25-35 seconds.
2. **Submarine Harvesting**: Reaching the reef, the diver slipped his foot free, knelt upon the shell bank, and rapidly prised wild oysters from rocky crags using an iron scraping chisel, depositing up to 30 oysters into a neck-slung coir net bag (*madi*).
3. **Ascent Signal**: When lung capacity reached critical threshold (typically after 60-90 seconds bottom time), the diver violently yanked the secondary signal cord (*thoppuk-kayiru*). Tenders (*thoppuk-karigal*) aboard the anchored catamaran or dhow hauled the line furiously while the diver kicked upward.
4. **Physiological Care**: Between dives, mariners inhaled herbal fumes (clove and ginger vapors) to clear eustachian tubes, warmed themselves beside charcoal braziers, and limited descents to 40-50 dives per day to mitigate decompression sickness.

## 3. Toolset & Operational Metrics
- **Dive Depths**: 8 to 22 fathoms (15 - 40 meters).
- **Submerged Time**: 60 to 110 seconds per plunge.
- **Yield per Dive**: 15 to 40 oysters depending on bed density.
- **Support Craft**: Multi-oared carvel-planked open boats (*thoni*, *padagu*) accommodating 10 divers, 10 rope pullers, and a captain (*thalaivan*).
"""
  },
  {
    "slug": "artifact-granite-sinking-stone-and-tortoise-shell-diving-goggles",
    "file": "artifact-granite-sinking-stone-and-tortoise-shell-diving-goggles.md",
    "category": "artifact",
    "name_en": "Granite Sinking Stone & Tortoise-Shell Diving Implements",
    "name_ta": "கருங்கல் மூழ்குக் கல் மற்றும் ஆமை ஓட்டு மூழ்கு உபகரணங்கள்",
    "era": "Classical Sangam to Medieval Era",
    "year_start": -300,
    "year_end": 1300,
    "thinai": "neithal",
    "summary_en": "Specialized pearl diving implements comprising 15-20 kg grooved granite sinker stones (amukku-kal) with woven coir foot loops, elastic horn/wood nose-clips (mookkuk-kathirikkai), polished sea-turtle shell water goggles sealed with dammar resin, and cotton ear oil plugs.",
    "summary_ta": "15-20 கிகி எடையும் கயிறு பிடிபடும் காடியும் கொண்ட கருங்கல் மூழ்குக் கல் (அமுக்குக் கல்), கொம்பு/மரத்தாலான மூக்கு இடுக்கி (மூக்குக் கத்திரிக்காய்), மரப்பிசினால் ஒட்டப்பட்ட ஆமை ஓட்டு நீருறை கண் கண்ணாடிகள் மற்றும் காது எண்ணெய் அடைப்பான்கள் அடங்கிய மூழ்கு கருவிகள்.",
    "sources": [
      "Tolkappiyam: Marapiyal Diving Equipment Gloses",
      "Archeological Excavations at Korkai: Stone Sinkers and Conch Findings",
      "Travels of Marco Polo: Coromandel Pearl Fishery Descriptions"
    ],
    "content": """---
slug: artifact-granite-sinking-stone-and-tortoise-shell-diving-goggles
category: artifact
name_en: Granite Sinking Stone & Tortoise-Shell Diving Implements
name_ta: கருங்கல் மூழ்குக் கல் மற்றும் ஆமை ஓட்டு மூழ்கு உபகரணங்கள்
era: Classical Sangam to Medieval Era
thinai: neithal
tags: [sinking-stone, amukku-kal, goggles, nose-clip, diving-tools, korkai, pearl-harvest]
---

# Granite Sinking Stone & Tortoise-Shell Diving Implements
(கருங்கல் மூழ்குக் கல் மற்றும் ஆமை ஓட்டு மூழ்கு உபகரணங்கள்)

## 1. Overview & Functional Anatomy
Ancient Tamil pearl divers relied on an austere yet hydrodynamically refined suite of equipment crafted from stone, horn, shell, and vegetable fibers. These implements maximized underwater velocity, protected cranial orifices from salt water penetration, and maintained optical visual acuity beneath the waves.

## 2. Key Equipment Components
1. **Granite Sinking Stone (*Amukku-kal / Munak-kal*)**:
   - Pyramid-shaped or oval basaltic/granite stone weighing between 14 and 22 kilograms.
   - Perforated at the upper apex with a drilled hole through which a heavy braided coir loop was spliced.
   - Features a wide circular foot stirrup allowing the diver to lock their right foot firmly during descent and disengage instantly upon bottom contact.
2. **Spring Nose-Clips (*Mookkuk-kathirikkai*)**:
   - Carved from water-buffalo horn or flexible tamarind hardwood.
   - Padded with rawhide or oil-soaked cotton to seal nostrils hermetically, preventing pressurized saline water ingress into nasal cavities.
3. **Tortoise-Shell Diving Goggles (*Aamai-ottu Kannadi*)**:
   - Polished translucid plates sliced from hawksbill turtle carapace (*Eretmochelys imbricata*).
   - Fitted into carved wooden or bone oval frames and sealed against the orbital bones using aromatic tree dammar (*kungiliyam*) and beeswax.
   - Provided underwater optical refraction, enabling divers to distinguish mature oysters camouflaged by sponge and bryozoan encrustations.
4. **Protective Oil Ear Plugs**:
   - Small cotton lint balls dipped in heated sesame oil and neem resin placed into outer ear canals to equalize pressure and inhibit marine ear infections.
"""
  },
  {
    "slug": "concept-shark-charmer-kadal-katti-mantric-warding-mechanics",
    "file": "concept-shark-charmer-kadal-katti-mantric-warding-mechanics.md",
    "category": "concept",
    "name_en": "Shark-Charmer (Kadal-Katti) Oceanic Warding Mechanics",
    "name_ta": "சுறா அடக்கும் கடல்கட்டி மந்திரப் பாதுகாப்பு முறை",
    "era": "Classical Sangam to Medieval Era",
    "year_start": -300,
    "year_end": 1300,
    "thinai": "neithal",
    "summary_en": "Socio-ritual and biological marine warding system in pearl fisheries, led by specialized coastal shamans (Kadal-Katti); combining acoustic concussion rhythms of sekkandi bronze gongs, pungent Holigarna herbal repellent oils poured on currents, and incantations to deter predatory sharks (sura) from feeding grounds.",
    "summary_ta": "முத்துக் குளிப்புக் கடற்பரப்பில் சுறா மீன்களை அடக்க கடல்கட்டி எனப்படும் பூசாரிகள் மேற்கொண்ட சடங்கு, செக்கண்டி வெண்கல மணி ஒலி அதிர்ப்பு முழக்கம் மற்றும் கடலில் கலக்கப்பட்ட மூலிகை வாசனைத் தைலங்கள் மூலம் சுறாக்களை விரட்டி மூழ்குநர்களுக்கு அளித்த உளவியல் மற்றும் உயிரியல் பாதுகாப்பு முறை.",
    "sources": [
      "Maduraikkanji: Lines 315-325, Ocean rituals of Korkai",
      "Marco Polo: The Book of Ser Marco Polo, Chapter 16 on the Pearl Fishery of Maabar",
      "Akananuru: Neithal Poem 140, Marine warding of fishermen"
    ],
    "content": """---
slug: concept-shark-charmer-kadal-katti-mantric-warding-mechanics
category: concept
name_en: Shark-Charmer (Kadal-Katti) Oceanic Warding Mechanics
name_ta: சுறா அடக்கும் கடல்கட்டி மந்திரப் பாதுகாப்பு முறை
era: Classical Sangam to Medieval Era
thinai: neithal
tags: [kadal-katti, shark-charmer, ocean-warding, pearl-diving, rituals, marine-biology]
---

# Shark-Charmer (Kadal-Katti) Oceanic Warding Mechanics
(சுறா அடக்கும் கடல்கட்டி மந்திரப் பாதுகாப்பு முறை)

## 1. Concept & Civilizational Context
In the warm shallow waters of the Gulf of Mannar, apex predators such as tiger sharks, bull sharks, and sawfish presented lethal hazards to pearl divers. Ancient Tamil maritime communities instituted the role of the *Kadal-Katti* (கடல்கட்டி - 'binder of the sea'), an official maritime shaman and naturalist recognized by the royal state.

Both classical Tamil sources and European medieval travelers (notably Marco Polo in 1292 CE) recorded that pearl divers refused to plunge unless the Kadal-Katti performed dawn ceremonies and boarded the commanding admiral's vessel.

## 2. Integrated Defense Mechanisms
1. **Acoustic Concussion**: Shamanic attendants beat heavy bronze gongs (*sekkandi*) and blew sacred conches with specific syncopated rhythms that produced low-frequency submarine acoustic pulses proven to disorient elasmobranch lateral line sensory systems.
2. **Olfactory Repellent Dispersal**: Before diving began, the Kadal-Katti poured consecrated herbal decoctions over the windward tidal current. These contained crushed *Holigarna arnottiana* bark, pongamia seed oil, and pungent allium extracts that masked diver pheromones and irritated shark olfactory rosettes.
3. **Psychological Inoculation**: The solemn recitation of oceanic hymns invoked Varuna, Murugan, and Kadal-Theivam, instilling supreme psychological composure in divers, preventing panic-induced hyperventilation underwater.
4. **Remuneration & State Charter**: The royal Pandya treasury remunerated the Kadal-Katti with one-twentieth (5%) of all harvested pearls, enshrining their protective authority under royal epigraphs.
"""
  },
  {
    "slug": "artifact-nested-copper-perforated-pearl-grading-sieves",
    "file": "artifact-nested-copper-perforated-pearl-grading-sieves.md",
    "category": "artifact",
    "name_en": "Nested Copper Perforated Pearl Grading Sieves (Soravu & Salli)",
    "name_ta": "அடுக்குப் பித்தளை துளைத்த முத்துத் தரம் பிரிக்கும் சல்லடைகள்",
    "era": "Classical Sangam to Medieval Era",
    "year_start": -300,
    "year_end": 1300,
    "thinai": "neithal",
    "summary_en": "A precision series of nested spherical copper-alloy sieves (soravu, salli, and vadidattu) featuring calibrated drill holes ranging from 20 to 1,000 apertures; used at Korkai to classify harvested pearls into eleven canonical trade grades based on diameter, sphericity, and weight.",
    "summary_ta": "கொற்கை முத்துச் சந்தையில் 20 முதல் 1000 வரையிலான துல்லியத் துளைகளுடன் கூடிய அடுக்குப் பித்தளை மற்றும் செப்புச் சல்லடைகள் (சொரவு, சல்லி); முத்துக்களின் பருமன், உருண்டை வடிவம் மற்றும் எடையின் அடிப்படையில் பதினொரு வணிகத் தரங்களாகப் பகுக்கப் பயன்பட்ட கருவி.",
    "sources": [
      "Arthashastra of Kautilya: Book II, Classification of Southern Pearls (Kauleya and Pandya-Kavataka)",
      "Maduraikkanji: Korkai Merchant Gem Sorting Descriptions",
      "Epigraphia Indica Vol. XXI: Pearl Trading Inscriptions of Kayalpattinam"
    ],
    "content": """---
slug: artifact-nested-copper-perforated-pearl-grading-sieves
category: artifact
name_en: Nested Copper Perforated Pearl Grading Sieves (Soravu & Salli)
name_ta: அடுக்குப் பித்தளை துளைத்த முத்துத் தரம் பிரிக்கும் சல்லடைகள்
era: Classical Sangam to Medieval Era
thinai: neithal
tags: [sieves, soravu, salli, pearl-grading, gemology, copper, korkai]
---

# Nested Copper Perforated Pearl Grading Sieves (Soravu & Salli)
(அடுக்குப் பித்தளை துளைத்த முத்துத் தரம் பிரிக்கும் சல்லடைகள்)

## 1. Overview & Metrological Purpose
Once harvested oysters decomposed in sandy coastal enclosures (*muthu-kottil*) and were washed with fresh well water, the cleaned pearls (*muthu*) were graded using precision metallurgic sorting tools. Ancient Tamil lapidary guilds designed stacked nests of hand-perforated copper basins known as *Soravu* (சொரவு) and *Salli* (சல்லி).

## 2. Structural & Mechanical Design
- **Materiality**: Beaten unalloyed sheet copper or high-tin bronze plates hammered into shallow spherical trays, resistant to marine salt corrosion.
- **Nested Stacking**: Sets of 10 to 12 shallow basins engineered to nest snugly inside one another, shaken with rhythmic circular strokes.
- **Perforation Gauge**: Each plate was perforated with dozens to hundreds of geometrically spaced, deburred circular holes punched using tapered bronze awls:
  1. *Chooranam Sieve*: 20-30 wide apertures for retaining massive royal pearls (>8 mm).
  2. *Vadavum Sieve*: 50-80 apertures for large spherical gems (6-8 mm).
  3. *Pasumuthu Sieve*: 100-200 apertures for medium lustrous pearls (4-6 mm).
  4. *Salli Sieve*: 300-500 small apertures for standard commercial pearls (2-4 mm).
  5. *Thool / Kuru-muthu Sieve*: 800-1000 micro-perforations retaining tiny seed pearls (<2 mm) while allowing sand debris to drain away.

## 3. Qualitative Metrology
Pearls collected on each sieve tray were further appraised on dark velvet or black soapstone slabs (*karungallu*) across four aesthetic axes:
- **Uruttu (உருட்டு)**: True geometric sphericity.
- **Oli (ஒளி / Kalyanam)**: Deep translucent nacreous iridescence.
- **Nundham (நுந்தம்)**: Surface smoothness free of pitting or dimples.
- **Niram (நிறம்)**: Color class—milky white (*aarvalam*), pinkish-rose (*sen-muthu*), golden-champagne (*pon-muthu*), and steely blue (*karum-muthu*).
"""
  },
  {
    "slug": "institution-ancient-korkai-pandya-royal-pearl-fishery-guild",
    "file": "institution-ancient-korkai-pandya-royal-pearl-fishery-guild.md",
    "category": "institution",
    "name_en": "Ancient Korkai Pandya Royal Pearl Fishery Guild",
    "name_ta": "பண்டைய கொற்கைப் பாண்டியர் அரச முத்து வணிகர் குழாம்",
    "era": "Classical Sangam to Medieval Era",
    "year_start": -500,
    "year_end": 1300,
    "thinai": "neithal",
    "summary_en": "State-chartered maritime corporate monopoly and pearl fishery administration under the Pandya dynasty headquartered at Korkai port; managing licensing of diving fleets, royal royalty levies (arasa-pangu), auction pavilions, and trans-continental bullion exchanges with Mediterranean and Arabian merchants.",
    "summary_ta": "கொற்கைத் துறைமுகத்தை மையமாகக் கொண்டு பாண்டிய அரசால் நிர்வகிக்கப்பட்ட அரச முத்து வணிகர் குழாம்; முத்துக் குளிப்புக் கப்பல்களுக்கு உரிமம் அளித்தல், அரச பங்கு வரி வசூலித்தல், முத்து ஏலக் கூடங்கள் மற்றும் உரோம, அராபிய வணிகர்களுடனான தங்கப் பண்டமாற்று வர்த்தகத்தை நெறிப்படுத்திய அமைப்பு.",
    "sources": [
      "Maduraikkanji: Lines 134-145, Korkai port customs and royal treasuries",
      "Silappathikaram: Urkkan Kadhai, The glory of Pandya pearls",
      "Ptolemy's Geography: VII.1.10, Kolkhoi emporium and the pearl mart"
    ],
    "content": """---
slug: institution-ancient-korkai-pandya-royal-pearl-fishery-guild
category: institution
name_en: Ancient Korkai Pandya Royal Pearl Fishery Guild
name_ta: பண்டைய கொற்கைப் பாண்டியர் அரச முத்து வணிகர் குழாம்
era: Classical Sangam to Medieval Era
thinai: neithal
tags: [pearl-guild, korkai, pandya, royal-monopoly, maritime-trade, neithal, commerce]
---

# Ancient Korkai Pandya Royal Pearl Fishery Guild
(பண்டைய கொற்கைப் பாண்டியர் அரச முத்து வணிகர் குழாம்)

## 1. Overview & Institutional Mandate
The pearl fishery of the Gulf of Mannar constituted the crown fiscal asset of the Pandya monarchs, who bore the imperial title *Korkai-Koman* (கொற்கைக் கோமான் - 'Lord of Korkai'). The Pandya Royal Pearl Fishery Guild operated as a joint-enterprise between the state treasury and coastal seafaring lineages (*Parathavar* / *Valaiyar*).

The guild supervised seasonal fleet mobilizations, safeguarded marine banks against illegal dredging, enforced diver welfare codes, and conducted international gem auctions attended by Greek, Roman, Persian, Arabian, and Chinese trading legations.

## 2. Administrative Architecture & Fiscal Regulations
- **Fleet Licensing (*Padagu Kattinam*)**: Every vessel participating in the spring fishery (*salabham*) required royal registration, carrying the Pandyan fish-crest flag (*kayal-kodi*).
- **The King's Tenth & Tithe (*Arasa-pangu*)**: The royal crown claimed either every tenth day's entire catch or a strict 33% share of all unwashed oysters landed on the beaches.
- **Customs Enclosure (*Ayathurai*)**: Harvested oysters were guarded inside fortified coastal stockades under royal seal until public decomposition and washing commenced.
- **Weight Standards & Bullion Exchange**: The guild operated standard stone balance scales (*kalanju* and *manjadi*) exchanging raw pearls against Roman gold solidi, Venetian ducats, and fine Frankish glass beads.
"""
  },
  {
    "slug": "place-korkai-ancient-pandya-pearl-fishery-haven",
    "file": "place-korkai-ancient-pandya-pearl-fishery-haven.md",
    "category": "place",
    "name_en": "Ancient Korkai Pandya Pearl Fishery Haven",
    "name_ta": "பண்டைய கொற்கைப் பாண்டியர் முத்துப்பட்டினப் புகலிடம்",
    "era": "Classical Sangam to Medieval Era",
    "year_start": -500,
    "year_end": 1300,
    "thinai": "neithal",
    "summary_en": "Ancient Sangam port capital and premier pearl emporium situated at the mouth of the Tamirabarani River on the Gulf of Mannar; renowned for extensive oyster decomposing yards, chank-cutting workshops, Tamil-Brahmi inscribed pottery, and maritime trade with the Greco-Roman world.",
    "summary_ta": "மன்னார் வளைகுடாவில் தாமிரபரணி ஆற்றுக் கழிமுகத்தில் அமைந்த சங்க காலப் பாண்டியர்களின் தலைநகரத் துறைமுகம்; முத்துச் சிப்பி கிடங்குகள், சங்கு அறுப்புப் பட்டறைகள், தமிழ்ப் பிராமி மண்பாண்டங்கள் மற்றும் கிரேக்க-உரோம கடல்வழி வர்த்தகத்திற்குப் புகழ்பெற்ற வரலாற்றுப் புகலிடம்.",
    "sources": [
      "Archaeological Survey of India (ASI) Korkai Excavation Reports (1968-1969, 2021-2022)",
      "Periplus of the Erythraean Sea: Sections 58-59",
      "Ptolemy's Geographia: Chapter on Kolkhoi Emporium"
    ],
    "content": """---
slug: place-korkai-ancient-pandya-pearl-fishery-haven
category: place
name_en: Ancient Korkai Pandya Pearl Fishery Haven
name_ta: பண்டைய கொற்கைப் பாண்டியர் முத்துப்பட்டினப் புகலிடம்
era: Classical Sangam to Medieval Era
thinai: neithal
tags: [korkai, pearl-haven, pandya-port, tamirabarani, emporium, archeology]
---

# Ancient Korkai Pandya Pearl Fishery Haven
(பண்டைய கொற்கைப் பாண்டியர் முத்துப்பட்டினப் புகலிடம்)

## 1. Geographical & Historical Location
Korkai (located at approximately 8.6333° N, 78.0500° E in present-day Thoothukudi district, Tamil Nadu) sat on the historical delta mouth of the sacred Tamirabarani River before riverine siltation caused the shoreline to advance seaward. In classical antiquity, Korkai formed the second capital and primary international port of the Early Pandya kingdom.

Celebrated in Greek geographies as *Kolkhoi*, it served as the uncontested maritime capital of pearl fishing and sacred chank dredging across the Indian Ocean basin.

## 2. Archeological Material Record
Excavations conducted by the Tamil Nadu State Department of Archaeology and ASI uncovered:
- Massive stratified shell middens containing millions of drilled, cut, and cleaved *Pinctada radiata* and *Turbinella pyrum* shells.
- Ceramic sherds bearing early Tamil-Brahmi inscriptions dating from the 6th century BCE to the 2nd century CE.
- Brick-lined tidal washing tanks and soaking vats where pearl oysters were fermented and washed.
- Mediterranean amphorae fragments, rouletted ware, and Roman copper coins affirming sustained trade ties with Alexandria and Rome.

## 3. Urban & Harbor Layout
- **Muthu Kottil**: Fortified sandy coastal stockades for oyster decay.
- **Sangu Pattarai**: Artisan quarter specialized in cutting sacred conch bangles and trumpet spouts.
- **Pattinam Shoreline**: Anchoring roads protected by offshore coral reefs sheltering fleets during the northeast monsoon.
"""
  },
  {
    "slug": "text-maduraikkanji-and-periplus-korkai-pearl-mart-accounts",
    "file": "text-maduraikkanji-and-periplus-korkai-pearl-mart-accounts.md",
    "category": "text",
    "name_en": "Maduraikkanji & Periplus Korkai Pearl Mart Accounts",
    "name_ta": "மதுரைக் காஞ்சி மற்றும் பெரிப்ளூஸ் கொற்கை முத்து அங்காடிப் பதிவுகள்",
    "era": "Classical Sangam Era",
    "year_start": -200,
    "year_end": 200,
    "thinai": "neithal",
    "summary_en": "Synchronous literary and geographical texts from Mankudi Maruthanar's Sangam classic Maduraikkanji and the anonymous Greco-Roman Periplus of the Erythraean Sea, corroborating Korkai's pearl diving season, convict diver labor, nacre processing, and foreign bullion exchange.",
    "summary_ta": "மாங்குடி மருதனாரின் சங்க இலக்கியமான மதுரைக் காஞ்சியும், கிரேக்க-உரோம ஆவணமான எரித்திரியக் கடலின் பெரிப்ளூஸும் ஒருசேர உறுதிப்படுத்தும் கொற்கை முத்து அங்காடி, முத்துக் குளிப்புப் பருவம், தண்டனைக் கைதிகள் உழைப்பு மற்றும் சர்வதேச தங்கப் பரிமாற்ற ஆவணங்கள்.",
    "sources": [
      "Pathuppattu: Maduraikkanji by Mankudi Maruthanar",
      "The Periplus of the Erythraean Sea: Travel and Trade in the Indian Ocean by a Merchant of the First Century",
      "Pliny the Elder: Naturalis Historia Book IX on the Costly Vanity of Pearls"
    ],
    "content": """---
slug: text-maduraikkanji-and-periplus-korkai-pearl-mart-accounts
category: text
name_en: Maduraikkanji & Periplus Korkai Pearl Mart Accounts
name_ta: மதுரைக் காஞ்சி மற்றும் பெரிப்ளூஸ் கொற்கை முத்து அங்காடிப் பதிவுகள்
era: Classical Sangam Era
thinai: neithal
tags: [maduraikkanji, periplus, korkai, text, sangam, roman-trade, primary-source]
---

# Maduraikkanji & Periplus Korkai Pearl Mart Accounts
(மதுரைக் காஞ்சி மற்றும் பெரிப்ளூஸ் கொற்கை முத்து அங்காடிப் பதிவுகள்)

## 1. Overview & Dual Epistemic Significance
The pearl trade of Korkai stands among the best-documented maritime commercial phenomena of the ancient world. The confluence between Tamil bardic poetry (*Maduraikkanji*) and Mediterranean navigational logs (*Periplus Maris Erythraei*) provides cross-cultural verification of coastal technologies, labor structures, and global currency flows during the 1st century BCE to 2nd century CE.

## 2. Textual Excerpts & Epigraphic Analysis
1. **Maduraikkanji (Lines 134-144)**:
   - Bard Mankudi Maruthanar depicts Korkai as a bustling shoreline where fierce Parathavar divers plunge into dark waters and pile glittering pearls upon dunes:
     > *"கொற்கை முன்துறை வண்டுபடு பனிநீர்க் குளித்து எடுத்த... முத்தம்"*
     *(Pearls harvested by diving into the cold swirling waters off the front-harbor of Korkai)*.
   - Describes Roman ships (*Yavana kalam*) laden with gold coins navigating the harbor to purchase high-grade Korkai gems.
2. **The Periplus of the Erythraean Sea (Sections 58-59)**:
   - Identifies the Gulf of Mannar fishery:
     > *"Beyond Colchi there follows another gulf deeply indenting the coast, where there is a pearl-fishery belonging to the kingdom of Pandion, worked by condemned criminals; and a city named Argaru..."*
   - Confirms that the fishery operated under direct royal Pandyan administration and that pearls found here were considered the finest and most lustrous in world markets.
3. **Pliny the Elder (Natural History, Book IX)**:
   - Laments the ruinous outflow of Roman imperial currency to India, calculating that over 50 million sesterces flowed annually to purchase pearls, beryls, and silks from the kingdoms of southern India.
"""
  },
  {
    "slug": "concept-sacred-dextral-valampuri-chank-diving-and-conch-cutting",
    "file": "concept-sacred-dextral-valampuri-chank-diving-and-conch-cutting.md",
    "category": "concept",
    "name_en": "Sacred Dextral Valampuri Chank Diving & Conch Cutting",
    "name_ta": "புனித வலம்புரிச் சங்கு மூழ்குதல் மற்றும் சங்கு அறுப்பு மரபு",
    "era": "Classical Sangam to Medieval Era",
    "year_start": -500,
    "year_end": 1300,
    "thinai": "neithal",
    "summary_en": "Traditional harvesting of marine conch shells (Turbinella pyrum) alongside pearl oysters in the Palk Bay and Gulf of Mannar; revering ultra-rare clockwise dextral shells (valampuri sangu) and cutting sacred bangles and ritual trumpets using toothless iron wire friction saws.",
    "summary_ta": "மன்னார் மற்றும் பாக்கு நீரிணையில் முத்துச் சிப்பிகளுடன் சேர்த்து புனிதச் சங்கு (டர்பினெல்லா பைரம்) மூழ்கி எடுத்தல்; அரிதான வலம்புரிச் சங்குகளுக்கு அரச மதிப்பு அளித்தல் மற்றும் பற்களற்ற இரும்பு கம்பி வாளினால் சங்கு வளையல்கள், ஊதுசங்குகளை அறுத்து மெருகேற்றும் கைவினை முறை.",
    "sources": [
      "Akananuru: Poem 24, Korkai chank-cutters cutting lustrous bangles",
      "Nattrinai: Poem 315, The sound of sacred conches in Neithal dawn",
      "Keezhadi & Korkai Excavations: Polished Conch Bangles and Saw Waste"
    ],
    "content": """---
slug: concept-sacred-dextral-valampuri-chank-diving-and-conch-cutting
category: concept
name_en: Sacred Dextral Valampuri Chank Diving & Conch Cutting
name_ta: புனித வலம்புரிச் சங்கு மூழ்குதல் மற்றும் சங்கு அறுப்பு மரபு
era: Classical Sangam to Medieval Era
thinai: neithal
tags: [valampuri-sangu, chank-diving, conch-cutting, turbinella-pyrum, korkai, sacred-craft]
---

# Sacred Dextral Valampuri Chank Diving & Conch Cutting
(புனித வலம்புரிச் சங்கு மூழ்குதல் மற்றும் சங்கு அறுப்பு மரபு)

## 1. Overview & Cultural Sanctity
Alongside pearl oysters, the seabed of the Gulf of Mannar and Palk Strait hosts the world's most dense habitat of the sacred Indian chank (*Turbinella pyrum*). While common chanks display a sinistral counter-clockwise coil (*idampuri*), a biological mutation occurring in approximately 1 in 100,000 specimens yields a clockwise dextral spiral known as *Valampuri Sangu* (வலம்புரிச் சங்கு).

In ancient Tamil tradition, discovering a Valampuri conch was considered an imperial omen of prosperity, commanding a price equal to its weight in pure gold, with all such finds surrendered directly to the Pandya monarch.

## 2. Conch Cutting Technology (*Sangu Aruppu*)
The city of Korkai and adjacent Keezhadi hosted dedicated conch-cutting quarters (*Sangaruppor Theru*):
1. **Shell Preparation**: Mature heavy shells were immersed in brine or lime vats to remove animal tissue and soft periostracum.
2. **Wire Saw Cutting (*Irak-karak-kathi*)**: Craftsmen secured the shell in a wooden vice (*thalai-kattai*) and sawed through the thick calcium carbonate columella using a semi-circular curved iron saw without teeth, lubricated continuously with wet quartz slurry to prevent fracturing.
3. **Bangle Fabrication**: Concentric circular rings were cut from the shell body, filed, ground with pumice, and polished with fine river sand into glistening bridal bangles (*sangu valaiyal*).
4. **Ritual Trumpets**: Intact large conches had their apex sawn through to form mouthpiece apertures, creating deep resonant horns used in temple rituals, sea navigation signals, and martial assemblies.
"""
  },
  {
    "slug": "concept-integrated-gulf-of-mannar-pearl-fishery-and-marine-ecology-paradigm",
    "file": "concept-integrated-gulf-of-mannar-pearl-fishery-and-marine-ecology-paradigm.md",
    "category": "concept",
    "name_en": "Integrated Gulf of Mannar Pearl Fishery & Marine Ecology Paradigm",
    "name_ta": "மன்னார் வளைகுடா ஒருங்கிணைந்த முத்துச் சிப்பிப் படுகை கடல் சூழலியல் கோட்பாடு",
    "era": "Classical Sangam to Medieval Era",
    "year_start": -300,
    "year_end": 1300,
    "thinai": "neithal",
    "summary_en": "Holistic civilizational marine management paradigm regulating Gulf of Mannar pearl oyster banks; harmonizing seasonal resting cycles (salabham), juvenile reef replenishment, benthic coral reef stewardship, and Parathavar collective welfare charters.",
    "summary_ta": "மன்னார் வளைகுடாவின் முத்துச் சிப்பிப் படுகைகளைப் பாதுகாக்கும் முழுமையான கடற் சூழலியல் கோட்பாடு; சுழற்சி முறை முத்துக் குளிப்புப் பருவம், சிப்பி இனப்பெருக்க படுகை ஒதுக்கீடு, பாறைப் பவளப் பாதுகாப்பு மற்றும் பரதவர் சமூக நலக் குறியீடுகள் அடங்கிய ஒழுங்குமுறை.",
    "sources": [
      "Pandya Copper Plate Inscriptions of Dalavaypuram and Sinnamanur",
      "Marine Fisheries Records of the Gulf of Mannar Biosphere Reserve",
      "Hornell: The Sacred Chank of India and Marine Molluscan Surveys"
    ],
    "content": """---
slug: concept-integrated-gulf-of-mannar-pearl-fishery-and-marine-ecology-paradigm
category: concept
name_en: Integrated Gulf of Mannar Pearl Fishery & Marine Ecology Paradigm
name_ta: மன்னார் வளைகுடா ஒருங்கிணைந்த முத்துச் சிப்பிப் படுகை கடல் சூழலியல் கோட்பாடு
era: Classical Sangam to Medieval Era
thinai: neithal
tags: [marine-ecology, pearl-fishery, gulf-of-mannar, salabham, conservation, benthic-reefs]
---

# Integrated Gulf of Mannar Pearl Fishery & Marine Ecology Paradigm
(மன்னார் வளைகுடா ஒருங்கிணைந்த முத்துச் சிப்பிப் படுகை கடல் சூழலியல் கோட்பாடு)

## 1. Ecological Principles & Traditional Marine Protected Areas
Ancient Tamil maritime governance recognized that pearl oysters (*Pinctada radiata*) exhibited cyclical boom-and-bust breeding demographics dictated by monsoonal salinity shifts and benthic siltation. Rather than unrestricted year-round dredging, royal decrees mandated that pearl fisheries (*salabham*) occur only once every three to four years on designated submarine ridges (*paaru*).

## 2. Stewardship Practices
- **Rotational Bank Fishing (*Murai Paaru*)**: Specific banks (e.g., Silavathurai, Tholayiram Paaru) were closed for multiple breeding cycles to allow oyster spats to attain mature shell diameters (>65 mm).
- **Substrate Preservation**: Trawling or dragging destructive rakes was strictly prohibited; only surgical hand-picking by free divers was permitted, leaving benthic coral frameworks intact.
- **Tide & Current Windows**: Operations were restricted to the calm inter-monsoonal window of March to May, preventing turbulent sediment suspension that suffocates filter-feeding bivalves.
"""
  },
  {
    "slug": "technology-modern-mariculture-and-historical-korkai-pearl-bank-revival",
    "file": "technology-modern-mariculture-and-historical-korkai-pearl-bank-revival.md",
    "category": "technology",
    "name_en": "Modern Mariculture & Historical Korkai Pearl Bank Revival",
    "name_ta": "நவீன கடற்பாசி-சிப்பி வளர்ப்பு மற்றும் வரலாற்று கொற்கைப் படுகை மறுமலர்ச்சித் தொழில்நுட்பம்",
    "era": "Modern Era",
    "year_start": 1970,
    "year_end": 2026,
    "thinai": "neithal",
    "summary_en": "Modern scientific mariculture techniques developed by the Central Marine Fisheries Research Institute (CMFRI) at Tuticorin to revive historical Korkai pearl oyster stocks; deploying controlled hatchery spawning, surgical mantle graft nucleus implantation, and sea-cage ranching.",
    "summary_ta": "தூத்துக்குடி சி.எம்.எஃப்.ஆர்.ஐ (CMFRI) ஆய்வகத்தின் வாயிலாக வரலாற்றுச் சிறப்புமிக்க கொற்கைப் படுகை முத்துச் சிப்பிகளை மீட்டெடுக்கும் நவீன கடற்பாசி-சிப்பி வளர்ப்புத் தொழில்நுட்பம்; குஞ்சு பொரிப்பக இனப்பெருக்கம், அறுவைசிகிச்சை முறை கருப் பொருத்துதல் மற்றும் மிதவை கூண்டு வளர்ப்பு முறை.",
    "sources": [
      "CMFRI Special Publication: Pearl Culture Technology in India (K. Alagarswami)",
      "National Institute of Oceanography (NIO) Surveys of Gulf of Mannar Pearl Beds",
      "Tamil Nadu Department of Fisheries: Mariculture Policy Guidelines"
    ],
    "content": """---
slug: technology-modern-mariculture-and-historical-korkai-pearl-bank-revival
category: technology
name_en: Modern Mariculture & Historical Korkai Pearl Bank Revival
name_ta: நவீன கடற்பாசி-சிப்பி வளர்ப்பு மற்றும் வரலாற்று கொற்கைப் படுகை மறுமலர்ச்சித் தொழில்நுட்பம்
era: Modern Era
thinai: neithal
tags: [mariculture, cmfri, pearl-oyster, tuticorin, korkai-revival, hatchery, biotechnology]
---

# Modern Mariculture & Historical Korkai Pearl Bank Revival
(நவீன கடற்பாசி-சிப்பி வளர்ப்பு மற்றும் வரலாற்று கொற்கைப் படுகை மறுமலர்ச்சித் தொழில்நுட்பம்)

## 1. Scientific Context & Historical Reclamation
Following industrial pollution and coastal sediment shifts in the 20th century, wild pearl banks off Korkai experienced drastic depletion. Beginning in the 1970s, marine biotechnologists at CMFRI Tuticorin succeeded in closing the reproductive cycle of *Pinctada fucata / radiata*, reviving Tamil Nadu's millennial pearl heritage through controlled mariculture.

## 2. Key Modern Technological Stages
1. **Hatchery Seed Production**: Thermal stimulation and microalgal diets (*Isochrysis galbana*) induce synchronous spawning in land-based raceways, rearing millions of planktonic veliger larvae to settling spat.
2. **Surgical Mantle Graft & Nucleation**: Skilled technicians open 3-year-old donor oysters, excise a 2 mm square strip of epithelial mantle tissue, and surgically insert it alongside a calibrated spherical shell bead nucleus into the gonad pocket of a host oyster.
3. **Offshore Raft Ranching**: Nucleated oysters are suspended inside protective wire-mesh lantern cages from floating timber rafts in sheltered bays, allowing natural nacreous aragonite secretion over 18 to 24 months.
4. **Sea-Ranching & Reef Restocking**: Hatchery-reared juvenile spats are seeded directly onto historical rocky paaru beds off the Korkai-Thoothukudi coast to restore wild populations and benthic biodiversity.
"""
  }
]

NODES = [
  {
    "slug": "tradition-neithal-pearl-fishery-and-chank-diving",
    "node_type": "tradition",
    "name_en": "Neithal Maritime Pearl Fishery & Underwater Chank Diving Tradition",
    "name_ta": "நெய்தல் முத்துக் குளிப்பு மற்றும் சங்கு மூழ்கு கடல் மரபு",
    "era": "Classical Sangam to Medieval Era",
    "year_start": -500,
    "year_end": 1300,
    "thinai": "neithal",
    "summary_en": "Millennial marine tradition of the Gulf of Mannar and Palk Bay, encompassing deep breath-hold diving with stone sinkers, oyster nacre extraction, shell lapidary crafts, Kadal-Katti rituals, and royal Pandya emporium commerce.",
    "summary_ta": "மன்னார் வளைகுடா மற்றும் பாக்கு நீரிணையின் ஆயிரமாண்டு நெய்தல் மரபு; கருங்கல் மூழ்குக் கல் கொண்டு ஆழ்கடலில் மூழ்குதல், சிப்பி முத்து பிரித்தெடுத்தல், சங்கு அறுப்புக் கலை, கடல்கட்டி சடங்குகள் மற்றும் கொற்கைப் பாண்டியர் வணிகப் பெருமை.",
    "metadata": {
      "civilization": "Ancient Tamil",
      "corpus": "pearl_fishery",
      "haven": "place-korkai-ancient-pandya-pearl-fishery-haven"
    }
  }
]

EDGES = [
  {
    "source_slug": "technology-gulf-of-mannar-pearl-oyster-bank-free-diving-technology",
    "target_slug": "tradition-neithal-pearl-fishery-and-chank-diving",
    "relation_type": "PART_OF",
    "properties": {"role": "Primary diving methodology"}
  },
  {
    "source_slug": "artifact-granite-sinking-stone-and-tortoise-shell-diving-goggles",
    "target_slug": "technology-gulf-of-mannar-pearl-oyster-bank-free-diving-technology",
    "relation_type": "UTILIZES",
    "properties": {"function": "Submarine descent ballast and optical aid"}
  },
  {
    "source_slug": "concept-shark-charmer-kadal-katti-mantric-warding-mechanics",
    "target_slug": "technology-gulf-of-mannar-pearl-oyster-bank-free-diving-technology",
    "relation_type": "PROTECTS",
    "properties": {"function": "Acoustic and chemical shark deterrence"}
  },
  {
    "source_slug": "artifact-nested-copper-perforated-pearl-grading-sieves",
    "target_slug": "institution-ancient-korkai-pandya-royal-pearl-fishery-guild",
    "relation_type": "UTILIZED_BY",
    "properties": {"function": "Standardized gem classification and valuation"}
  },
  {
    "source_slug": "institution-ancient-korkai-pandya-royal-pearl-fishery-guild",
    "target_slug": "place-korkai-ancient-pandya-pearl-fishery-haven",
    "relation_type": "LOCATED_AT",
    "properties": {"function": "Administrative headquarters and pearl auction halls"}
  },
  {
    "source_slug": "place-korkai-ancient-pandya-pearl-fishery-haven",
    "target_slug": "tradition-neithal-pearl-fishery-and-chank-diving",
    "relation_type": "HAVEN_FOR",
    "properties": {"function": "Primary maritime pearl and chank center"}
  },
  {
    "source_slug": "text-maduraikkanji-and-periplus-korkai-pearl-mart-accounts",
    "target_slug": "place-korkai-ancient-pandya-pearl-fishery-haven",
    "relation_type": "RECORDS",
    "properties": {"evidence": "Sangam and Greco-Roman primary trade accounts"}
  },
  {
    "source_slug": "concept-sacred-dextral-valampuri-chank-diving-and-conch-cutting",
    "target_slug": "tradition-neithal-pearl-fishery-and-chank-diving",
    "relation_type": "ENCOMPASSES",
    "properties": {"craft": "Sacred conch collection and bangle sawing"}
  },
  {
    "source_slug": "technology-gulf-of-mannar-pearl-oyster-bank-free-diving-technology",
    "target_slug": "place-korkai-ancient-pandya-pearl-fishery-haven",
    "relation_type": "CENTERED_AT",
    "properties": {"geography": "Gulf of Mannar paaru submarine banks"}
  },
  {
    "source_slug": "concept-sacred-dextral-valampuri-chank-diving-and-conch-cutting",
    "target_slug": "place-korkai-ancient-pandya-pearl-fishery-haven",
    "relation_type": "PRACTICED_AT",
    "properties": {"craft_hub": "Korkai conch-cutting workshops"}
  },
  {
    "source_slug": "concept-integrated-gulf-of-mannar-pearl-fishery-and-marine-ecology-paradigm",
    "target_slug": "tradition-neithal-pearl-fishery-and-chank-diving",
    "relation_type": "GOVERNS",
    "properties": {"role": "Ecological rotation and marine reserve ethics"}
  },
  {
    "source_slug": "technology-modern-mariculture-and-historical-korkai-pearl-bank-revival",
    "target_slug": "place-korkai-ancient-pandya-pearl-fishery-haven",
    "relation_type": "REVITALIZES",
    "properties": {"initiative": "CMFRI Tuticorin pearl oyster restocking"}
  }
]

def get_embedding(text):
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

    for n in NODES:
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
            n["slug"], n["node_type"], n["name_en"], n["name_ta"], n["era"],
            n["year_start"], n["year_end"], n["thinai"], n["summary_en"],
            n["summary_ta"], ["Moolam Chronicles Neithal Pearl Fishery Tradition"], "tradition",
            json.dumps(n.get("metadata", {}))
        ))
        print(f"Upserted tradition node: {n['slug']}")

    for d in DOSSIERS:
        props = {
            "source_file": f"{CATEGORY_DIRS[d['category']]}/{d['file']}",
            "civilization": "Ancient Tamil",
            "batch": "batch_65",
            "corpus": "pearl_fishery"
        }
        if d["category"] == "place":
            props["coordinates"] = [8.6333, 78.0500]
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
    for e in EDGES:
        src_slug = e["source_slug"]
        tgt_slug = e["target_slug"]
        rel_type = e["relation_type"].upper()
        cur.execute("""
            SELECT 1 FROM lore_edges
            WHERE source_slug = %s AND relation_type = %s AND target_slug = %s
        """, (src_slug, rel_type, tgt_slug))
        if cur.fetchone() is None:
            cur.execute("""
                INSERT INTO lore_edges (source_slug, relation_type, target_slug, layer, era, description, evidence_source)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (src_slug, rel_type, tgt_slug, "material_culture", "Classical Sangam to Medieval Era", json.dumps(e.get("properties", {})), "Moolam Chronicles"))
            print(f"Inserted edge: {src_slug} -> {tgt_slug} ({rel_type})")
        else:
            print(f"Edge exists: {src_slug} -> {tgt_slug} ({rel_type})")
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
    print("=== Harvester Complete for pearl_fishery! ===")

if __name__ == "__main__":
    main()
