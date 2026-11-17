#!/usr/bin/env python3
"""
Harvester: Batch 61 - Ancient Tamil Saltpetre Extraction, Sulfur Sublimation, Charcoal Calcination & Temple Festival Pyrotechnics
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
    "slug": "technology-alkaline-earth-leaching-potassium-nitrate-crystallization-and-vediyuppu-refining",
    "file": "technology-alkaline-earth-leaching-potassium-nitrate-crystallization-and-vediyuppu-refining.md",
    "category": "technology",
    "name_en": "Alkaline Earth Leaching, Potassium Nitrate Crystallization & Vediyuppu Refining",
    "name_ta": "காரமண் கசிவு, பொட்டாசியம் நைட்ரேட் படிகமாக்கல் மற்றும் வெடியுப்பு சுத்திகரிப்பு",
    "era": "Medieval to Colonial Era",
    "year_start": 1400,
    "year_end": 1900,
    "thinai": "mullai",
    "summary_en": "Vediyuppu (வெடியுப்பு) refining by the nitre-earth lixiviation route: scraped uvar-mann efflorescence carrying calcium and magnesium nitrates is percolated with water through straw-bedded clay vats, and the brown mother liquor is run through a bed of wood ash (palmyra and tamarind ash rich in potassium carbonate, K2CO3) so that double decomposition, Ca(NO3)2 + K2CO3 -> 2 KNO3 + CaCO3, throws down chalky calcium carbonate and converts the liquor to potassium nitrate; the liquor is boiled down in iron koparai, skimmed of common salt (NaCl) which crystallises out of the hot brine first, and then cooled overnight so that KNO3, whose solubility falls from about 246 g per 100 mL water at 100 degrees Celsius to about 13 g at 0 degrees Celsius, separates as long needle prisms of crude kacha shora; a second re-dissolution with a little milk or glue to flocculate organics and a slow re-crystallisation gives white kalmi shora, the refined vediyuppu of Siddha physicians and gunpowder makers.",
    "summary_ta": "வெடியுப்பு சுத்திகரிப்பு: உவர்மண்ணில் படியும் கால்சியம், மெக்னீசியம் நைட்ரேட்டுகளை வைக்கோல் அடுக்கிய களிமண் தொட்டிகளில் நீரால் கசியவிட்டு, அந்தக் கரைசலை பனை, புளி மரச் சாம்பல் (பொட்டாசியம் கார்பனேட்) வழியே வடிக்கும்போது இரட்டைச் சிதைவு வினையால் கால்சியம் கார்பனேட் வீழ்படிவாகி பொட்டாசியம் நைட்ரேட் உருவாகிறது; இரும்புக் கொப்பரையில் காய்ச்சி, முதலில் படியும் கல்லுப்பை நீக்கி, இரவு முழுவதும் குளிரவிட்டால் ஊசி வடிவ வெடியுப்புப் படிகங்கள் பிரிகின்றன; மீண்டும் கரைத்து மறுபடிகமாக்கி வெண்மையான தூய வெடியுப்பு பெறப்படுகிறது.",
    "sources": [
      "F. Buchanan, A Journey from Madras through the Countries of Mysore, Canara and Malabar (London, 1807), notes on nitre works",
      "J. R. Partington, A History of Greek Fire and Gunpowder (Cambridge, 1960; repr. Johns Hopkins, 1999)",
      "B. J. Kumar Singh, Saltpetre trade and production in early modern India, Indian Economic and Social History Review",
      "Madras Presidency Board of Revenue proceedings on saltpetre licensing (19th century)"
    ],
    "content": "---\nslug: technology-alkaline-earth-leaching-potassium-nitrate-crystallization-and-vediyuppu-refining\ncategory: technology\nname_en: Alkaline Earth Leaching, Potassium Nitrate Crystallization & Vediyuppu Refining\nname_ta: காரமண் கசிவு, பொட்டாசியம் நைட்ரேட் படிகமாக்கல் மற்றும் வெடியுப்பு சுத்திகரிப்பு\nera: Medieval to Colonial Era\nyear_start: 1400\nyear_end: 1900\nthinai: mullai\nsummary_en: Vediyuppu (வெடியுப்பு) refining by the nitre-earth lixiviation route: scraped uvar-mann efflorescence carrying calcium and magnesium nitrates is percolated with water through straw-bedded clay vats, and the brown mother liquor is run through a bed of wood ash (palmyra and tamarind ash rich in potassium carbonate, K2CO3) so that double decomposition, Ca(NO3)2 + K2CO3 -> 2 KNO3 + CaCO3, throws down chalky calcium carbonate and converts the liquor to potassium nitrate; the liquor is boiled down in iron koparai, skimmed of common salt (NaCl) which crystallises out of the hot brine first, and then cooled overnight so that KNO3, whose solubility falls from about 246 g per 100 mL water at 100 degrees Celsius to about 13 g at 0 degrees Celsius, separates as long needle prisms of crude kacha shora; a second re-dissolution with a little milk or glue to flocculate organics and a slow re-crystallisation gives white kalmi shora, the refined vediyuppu of Siddha physicians and gunpowder makers.\nsummary_ta: வெடியுப்பு சுத்திகரிப்பு: உவர்மண்ணில் படியும் கால்சியம், மெக்னீசியம் நைட்ரேட்டுகளை வைக்கோல் அடுக்கிய களிமண் தொட்டிகளில் நீரால் கசியவிட்டு, அந்தக் கரைசலை பனை, புளி மரச் சாம்பல் (பொட்டாசியம் கார்பனேட்) வழியே வடிக்கும்போது இரட்டைச் சிதைவு வினையால் கால்சியம் கார்பனேட் வீழ்படிவாகி பொட்டாசியம் நைட்ரேட் உருவாகிறது; இரும்புக் கொப்பரையில் காய்ச்சி, முதலில் படியும் கல்லுப்பை நீக்கி, இரவு முழுவதும் குளிரவிட்டால் ஊசி வடிவ வெடியுப்புப் படிகங்கள் பிரிகின்றன; மீண்டும் கரைத்து மறுபடிகமாக்கி வெண்மையான தூய வெடியுப்பு பெறப்படுகிறது.\nsources:\n  - F. Buchanan, A Journey from Madras through the Countries of Mysore, Canara and Malabar (London, 1807), notes on nitre works\n  - J. R. Partington, A History of Greek Fire and Gunpowder (Cambridge, 1960; repr. Johns Hopkins, 1999)\n  - B. J. Kumar Singh, Saltpetre trade and production in early modern India, Indian Economic and Social History Review\n  - Madras Presidency Board of Revenue proceedings on saltpetre licensing (19th century)\n---\n\n# Alkaline Earth Leaching, Potassium Nitrate Crystallization & Vediyuppu Refining\n\n*Vediyuppu* (வெடியுப்பு, literally \"bursting salt\") is potassium nitrate, KNO3. In the dry interior of the Pandya country it was never mined: it was **harvested from the surface of nitre-bearing earth** (*uvar-mann*, *pottal-mann*), leached with water, converted with plant ash and crystallised. The same chain of operations was practised across India from at least the fifteenth century and was described in detail by colonial surveyors such as Francis Buchanan (1807).\n\n### 1. Raw Material: Nitre Earth\n- In the hot dry season a white, salty bloom appears on the walls of cattle sheds, village middens, old house sites and the low banks around tanks. This crust is mainly **calcium nitrate** and **magnesium nitrate**, with some potassium nitrate, sodium chloride and sulfates.\n- Workers scrape the top 2 to 5 cm with a flat iron blade and sweep it into heaps. Earth from old habitation mounds was prized; a good earth could carry several percent nitrate.\n\n### 2. Lixiviation (Leaching)\n- The earth is loaded into **porous clay filter vats** (*aarai*) bedded at the bottom with straw, twigs and a perforated false bottom, and water is poured over it.\n- The percolating **mother liquor** dissolves all soluble nitrates and chlorides and drips into a collecting pot. The same earth is leached two or three times; the weakest liquor is re-used on fresh earth so that only strong brine goes to the fire.\n\n### 3. Potash Conversion (Double Decomposition)\n- Calcium and magnesium nitrates are deliquescent and useless for powder. The liquor is therefore run through a bed of **wood ash**, rich in **potassium carbonate (K2CO3)**. Palmyra, tamarind and *erukku* ashes were all used.\n- Reactions: **Ca(NO3)2 + K2CO3 -> 2 KNO3 + CaCO3**, and likewise for magnesium. The insoluble carbonates settle as a white sludge and the clear liquor is now chiefly potassium nitrate plus common salt.\n\n### 4. Boiling and Salt Separation\n- The liquor is boiled down in wide **iron *koparai*** pans. Scum of organic matter is skimmed.\n- **Sodium chloride**, whose solubility hardly changes with temperature, crystallises out of the hot concentrated brine first and is raked out of the pan.\n\n### 5. Fractional Crystallization\n- KNO3 has a very steep solubility curve: about **246 g per 100 mL of water at 100 °C** but only about **13 g at 0 °C** (31.6 g at 20 °C). When the hot, salt-free liquor is ladled into shallow earthen pans and left to cool overnight, most of the nitrate separates as long, striated **needle prisms**.\n- This first crop, greyish and still salty, is the *kacha shora* of the North Indian trade. Re-dissolving it in a little clean water, adding a little milk or vegetable glue to flocculate organic colour, skimming, and crystallising again gives the white, refined **kalmi shora**: the pure *vediyuppu* sold to physicians and powder makers.\n\n### 6. Quality Tests\n- Refined *vediyuppu* should burn on a live coal with a clear violet-tinged flame, leave little residue, and not grow damp in the monsoon air (dampness indicates residual calcium nitrate or salt).\n"
  },
  {
    "slug": "technology-sulfur-sublimation-charcoal-calcination-and-black-powder-pyrotechnic-compounding",
    "file": "technology-sulfur-sublimation-charcoal-calcination-and-black-powder-pyrotechnic-compounding.md",
    "category": "technology",
    "name_en": "Sulfur Sublimation, Charcoal Calcination & Black Powder Pyrotechnic Compounding",
    "name_ta": "கந்தக பதங்கமாதல், கரி சுடுதல் மற்றும் வெடிமருந்து கலவை",
    "era": "Medieval to Colonial Era",
    "year_start": 1400,
    "year_end": 1900,
    "thinai": "mullai",
    "summary_en": "The two fuels of vedi-marunthu: imported crude gandhakam (கந்தகம், sulfur) is purified by heating in a closed earthen pot fitted with a second inverted pot as receiver, so that sulfur vapour (boiling point 444.6 degrees Celsius) sublimes and condenses as pale yellow flowers of sulfur, leaving earthy and arsenical dross behind; light, porous charcoal is calcined by smothered pit-burning of soft, low-density stems of erukku (Calotropis procera) or adathodai (Adhatoda vasica), whose fast-igniting, high-surface-area char outperforms dense hardwood char; refined vediyuppu, charcoal and sulfur are then compounded in the classic stoichiometric black powder proportion of 75 percent saltpetre, 15 percent charcoal and 10 percent sulfur, ground damp, pressed and sieved into grains, a recipe also recorded in Siddha alchemy as the three-ingredient marunthu.",
    "summary_ta": "வெடிமருந்தின் இரு எரிபொருட்கள்: கச்சா கந்தகத்தை மூடிய மண்பானையில் சூடாக்கி, மேலே கவிழ்த்த பானையில் ஆவியைக் குளிர்வித்து மஞ்சள் கந்தகப் பூவாகப் பதங்கமாக்கி சுத்திகரித்தல்; எருக்கு அல்லது ஆடாதோடை போன்ற மென்மையான தண்டுகளை மூடிய குழியில் எரித்து இலேசான, துளைகள் நிறைந்த கரி தயாரித்தல்; பின்னர் 75 சதவீதம் வெடியுப்பு, 15 சதவீதம் கரி, 10 சதவீதம் கந்தகம் என்ற விகிதத்தில் கலந்து வெடிமருந்து ஆக்குதல்.",
    "sources": [
      "J. R. Partington, A History of Greek Fire and Gunpowder (Cambridge, 1960)",
      "I. A. Khan, Gunpowder and Firearms: Warfare in Medieval India (Oxford University Press, 2004)",
      "T. L. Davis, The Chemistry of Powder and Explosives (Wiley, 1941)",
      "K. N. Kuppuswamy Mudaliar and others, Siddha Vaidya Thirattu (Government of Tamil Nadu, 1980s reprints)"
    ],
    "content": "---\nslug: technology-sulfur-sublimation-charcoal-calcination-and-black-powder-pyrotechnic-compounding\ncategory: technology\nname_en: Sulfur Sublimation, Charcoal Calcination & Black Powder Pyrotechnic Compounding\nname_ta: கந்தக பதங்கமாதல், கரி சுடுதல் மற்றும் வெடிமருந்து கலவை\nera: Medieval to Colonial Era\nyear_start: 1400\nyear_end: 1900\nthinai: mullai\nsummary_en: The two fuels of vedi-marunthu: imported crude gandhakam (கந்தகம், sulfur) is purified by heating in a closed earthen pot fitted with a second inverted pot as receiver, so that sulfur vapour (boiling point 444.6 degrees Celsius) sublimes and condenses as pale yellow flowers of sulfur, leaving earthy and arsenical dross behind; light, porous charcoal is calcined by smothered pit-burning of soft, low-density stems of erukku (Calotropis procera) or adathodai (Adhatoda vasica), whose fast-igniting, high-surface-area char outperforms dense hardwood char; refined vediyuppu, charcoal and sulfur are then compounded in the classic stoichiometric black powder proportion of 75 percent saltpetre, 15 percent charcoal and 10 percent sulfur, ground damp, pressed and sieved into grains, a recipe also recorded in Siddha alchemy as the three-ingredient marunthu.\nsummary_ta: வெடிமருந்தின் இரு எரிபொருட்கள்: கச்சா கந்தகத்தை மூடிய மண்பானையில் சூடாக்கி, மேலே கவிழ்த்த பானையில் ஆவியைக் குளிர்வித்து மஞ்சள் கந்தகப் பூவாகப் பதங்கமாக்கி சுத்திகரித்தல்; எருக்கு அல்லது ஆடாதோடை போன்ற மென்மையான தண்டுகளை மூடிய குழியில் எரித்து இலேசான, துளைகள் நிறைந்த கரி தயாரித்தல்; பின்னர் 75 சதவீதம் வெடியுப்பு, 15 சதவீதம் கரி, 10 சதவீதம் கந்தகம் என்ற விகிதத்தில் கலந்து வெடிமருந்து ஆக்குதல்.\nsources:\n  - J. R. Partington, A History of Greek Fire and Gunpowder (Cambridge, 1960)\n  - I. A. Khan, Gunpowder and Firearms: Warfare in Medieval India (Oxford University Press, 2004)\n  - T. L. Davis, The Chemistry of Powder and Explosives (Wiley, 1941)\n  - K. N. Kuppuswamy Mudaliar and others, Siddha Vaidya Thirattu (Government of Tamil Nadu, 1980s reprints)\n---\n\n# Sulfur Sublimation, Charcoal Calcination & Black Powder Pyrotechnic Compounding\n\nBlack powder (*vedi-marunthu*, வெடிமருந்து, \"bursting medicine\") needs an oxidiser and two fuels. The oxidiser, *vediyuppu*, was a local product of the karisal plains. The fuels were sulfur, which South India had to import, and charcoal, which every village could make.\n\n### 1. Gandhakam: Purifying Sulfur\n- Tamil Nadu has no native sulfur deposits of note. Crude **gandhakam** (கந்தகம்) arrived by sea from the Persian Gulf, the Red Sea and the volcanic islands of Southeast Asia, and was sold in bazaars as a yellow-grey lump mixed with earth.\n- Purification was by **earthen-pot sublimation and distillation**: crude sulfur is placed in a pot, a second pot is inverted over it as a receiver, and the joint is luted with clay and cloth. Sulfur melts at about 115 °C and boils at **444.6 °C**; its vapour rises and condenses on the cool upper pot as fine pale-yellow **flowers of sulfur**, while sand, iron and arsenic-bearing dross stay below.\n- Siddha physicians performed a parallel *suddhi* (purification) by melting sulfur and pouring it into milk or ghee, a practice for medicine rather than powder.\n\n### 2. Charcoal Calcination\n- Powder charcoal must be **light, porous and quick to ignite**. Dense hardwood char burns slowly and makes sluggish powder.\n- Tamil and Deccan powder makers favoured soft, pithy stems: **erukku** (*Calotropis procera*), **adathodai** (*Adhatoda vasica*), and in some regions young willow-like shrubs and hemp stalks.\n- Stems are stripped of bark, dried, packed into a covered pit or sealed pot and **smothered-burned** with restricted air, so that volatile matter is driven off but the carbon skeleton is not consumed. The result is a brown-black, friable char with high surface area and some residual hydrogen and oxygen, which lowers its ignition temperature.\n\n### 3. Compounding Vedi-Marunthu\n- The classic proportion that emerged across Eurasia, and that Indian arsenals also approached, is **75 percent saltpetre, 15 percent charcoal and 10 percent sulfur**, close to the stoichiometric optimum.\n- Each ingredient was ground separately, then the three were incorporated together **damp** (with water or plant juice) in stone mortars or under wooden pestles. Dry grinding of the mixture was known to be dangerous.\n- The damp cake was pressed, dried in shade and broken through sieves into grains. Coarse grain burns more slowly and suited cannon and rockets; fine meal powder was used for priming and for the spark compositions of festival fireworks.\n\n### 4. Roles of Each Ingredient\n- **Saltpetre** supplies the oxygen; **charcoal** is the main fuel; **sulfur** lowers the ignition temperature, increases burning rate and binds the mix. Varying the ratio gave makers control over burn speed: richer-fuel compositions for slow fountains and torches, near-stoichiometric meal for crackers.\n"
  },
  {
    "slug": "artifact-terracotta-leaching-vats-cast-iron-evaporation-koparai-and-conical-cartridge-molds",
    "file": "artifact-terracotta-leaching-vats-cast-iron-evaporation-koparai-and-conical-cartridge-molds.md",
    "category": "artifact",
    "name_en": "Terracotta Leaching Vats, Cast-Iron Evaporation Koparai & Conical Cartridge Molds",
    "name_ta": "சுடுமண் கசிவுத் தொட்டிகள், வார்ப்பிரும்புக் கொப்பரைகள் மற்றும் கூம்பு மருந்துக்குழல் அச்சுகள்",
    "era": "Medieval to Colonial Era",
    "year_start": 1400,
    "year_end": 1950,
    "thinai": "mullai",
    "summary_en": "Hardware of the nitre works and the cracker shed: rows of tall terracotta aarai leaching vats about 90 cm high, each with a single bung-hole at the base plugged by a twist of coir, a false bottom of split bamboo and a 10 cm filter bed of paddy straw and wood ash, standing on a raised mud platform over a sunken receiving pot; wide shallow cast-iron and riveted copper koparai evaporating pans up to 1.5 m across set over a long tunnel hearth fed with palmyra fronds and thorn scrub; flat earthen cooling trays (thattu) for nitre needle crystals; and turned wooden or baked-clay conical cartridge molds and ramming rods (kuzhal-kol) around which paper and palm-leaf cases are rolled, choked with clay and filled with measured scoops of meal powder.",
    "summary_ta": "வெடியுப்பு ஆலை மற்றும் வெடிக்கொட்டகையின் கருவிகள்: அடியில் தேங்காய் நார் அடைப்புத் துளையும் மூங்கில் பொய்த்தளமும் வைக்கோல், சாம்பல் வடிகட்டியும் கொண்ட சுமார் 90 செ.மீ உயர சுடுமண் ஆரை கசிவுத் தொட்டிகள்; நீண்ட சுரங்க அடுப்பின் மேல் வைக்கப்பட்ட 1.5 மீ அகல வார்ப்பிரும்பு மற்றும் செம்புக் கொப்பரைகள்; படிகமாக்கும் மண் தட்டுகள்; காகிதக் குழல்களைச் சுற்றி மருந்து அடைக்கும் மர மற்றும் சுடுமண் கூம்பு அச்சுகளும் குழல்கோல்களும்.",
    "sources": [
      "F. Buchanan, A Journey from Madras through the Countries of Mysore, Canara and Malabar (London, 1807)",
      "Madras District Gazetteers: Ramnad and Tinnevelly volumes (H. R. Pate, 1917)",
      "Sivakasi fireworks craft documentation, Tamil Nadu Handicrafts survey reports"
    ],
    "content": "---\nslug: artifact-terracotta-leaching-vats-cast-iron-evaporation-koparai-and-conical-cartridge-molds\ncategory: artifact\nname_en: Terracotta Leaching Vats, Cast-Iron Evaporation Koparai & Conical Cartridge Molds\nname_ta: சுடுமண் கசிவுத் தொட்டிகள், வார்ப்பிரும்புக் கொப்பரைகள் மற்றும் கூம்பு மருந்துக்குழல் அச்சுகள்\nera: Medieval to Colonial Era\nyear_start: 1400\nyear_end: 1950\nthinai: mullai\nsummary_en: Hardware of the nitre works and the cracker shed: rows of tall terracotta aarai leaching vats about 90 cm high, each with a single bung-hole at the base plugged by a twist of coir, a false bottom of split bamboo and a 10 cm filter bed of paddy straw and wood ash, standing on a raised mud platform over a sunken receiving pot; wide shallow cast-iron and riveted copper koparai evaporating pans up to 1.5 m across set over a long tunnel hearth fed with palmyra fronds and thorn scrub; flat earthen cooling trays (thattu) for nitre needle crystals; and turned wooden or baked-clay conical cartridge molds and ramming rods (kuzhal-kol) around which paper and palm-leaf cases are rolled, choked with clay and filled with measured scoops of meal powder.\nsummary_ta: வெடியுப்பு ஆலை மற்றும் வெடிக்கொட்டகையின் கருவிகள்: அடியில் தேங்காய் நார் அடைப்புத் துளையும் மூங்கில் பொய்த்தளமும் வைக்கோல், சாம்பல் வடிகட்டியும் கொண்ட சுமார் 90 செ.மீ உயர சுடுமண் ஆரை கசிவுத் தொட்டிகள்; நீண்ட சுரங்க அடுப்பின் மேல் வைக்கப்பட்ட 1.5 மீ அகல வார்ப்பிரும்பு மற்றும் செம்புக் கொப்பரைகள்; படிகமாக்கும் மண் தட்டுகள்; காகிதக் குழல்களைச் சுற்றி மருந்து அடைக்கும் மர மற்றும் சுடுமண் கூம்பு அச்சுகளும் குழல்கோல்களும்.\nsources:\n  - F. Buchanan, A Journey from Madras through the Countries of Mysore, Canara and Malabar (London, 1807)\n  - Madras District Gazetteers: Ramnad and Tinnevelly volumes (H. R. Pate, 1917)\n  - Sivakasi fireworks craft documentation, Tamil Nadu Handicrafts survey reports\n---\n\n# Terracotta Leaching Vats, Cast-Iron Evaporation Koparai & Conical Cartridge Molds\n\nThe saltpetre and fireworks trades of the southern plains used simple, robust equipment built by village potters, smiths and carpenters. Most of it was indistinguishable from the gear of salt pans and jaggery sheds, which made it cheap and easy to repair.\n\n### 1. Aarai: Terracotta Leaching Vats\n- Tall, thick-walled **terracotta vats** about **90 cm high** and 50 to 60 cm across, thrown in sections by the village *kuyavar* and joined before firing.\n- A single **bung-hole** near the base is stopped with a twist of coir; above it sits a **false bottom of split bamboo** or a perforated clay disc, then a **filter bed** about 10 cm deep of paddy straw, twigs and a layer of wood ash.\n- Vats stand in rows on a raised mud platform, each over a **sunken receiving pot**. Workers pass weak liquor from one vat to the next, a crude counter-current system that concentrates the brine before it reaches the fire.\n- Unglazed terracotta is ideal: it is inert to nitrate and chloride brines, and seepage through the wall helps keep the vat cool.\n\n### 2. Koparai: Evaporation Pans\n- Wide, shallow **cast-iron** or **riveted copper** pans up to **1.5 m across** and 20 to 30 cm deep, the same form as the jaggery *kopparai*.\n- They are set over a **long tunnel hearth** dug into the ground, fired at one end with palmyra fronds, cotton stalks and thorn scrub, with a mud chimney at the far end. Brine moves from the cooler pans near the chimney to the hottest pan over the fire mouth.\n- A perforated iron ladle skims scum; a long-handled rake draws out the common salt that crystallises in the hot brine.\n\n### 3. Thattu: Cooling Trays\n- Concentrated liquor is ladled into **flat earthen trays** or half-buried pots and left overnight. In the morning the clustered **needle crystals** of nitre are lifted out and drained on palm-leaf mats.\n\n### 4. Cartridge Molds and Ramming Rods\n- In the cracker shed the key tools are **conical and cylindrical formers** of turned tamarind or neem wood, or baked clay: paper, cloth or palm-leaf strips are rolled tightly around them and pasted to make cases.\n- A **ramming rod** (*kuzhal-kol*) of matching diameter compacts each scoop of powder; the open end is choked with wet clay. Conical formers give the tapering cases of fountains and rockets; parallel formers give cracker tubes.\n- Measuring scoops of coconut shell or brass, horsehair and bamboo sieves, and stone mortars complete the kit. Iron tools were kept away from loose powder; wood, brass and copper do not strike sparks.\n"
  },
  {
    "slug": "artifact-paper-and-palm-leaf-cased-thooranam-aerial-burst-cylinders-and-mathappu-torches",
    "file": "artifact-paper-and-palm-leaf-cased-thooranam-aerial-burst-cylinders-and-mathappu-torches.md",
    "category": "artifact",
    "name_en": "Paper & Palm-Leaf Cased Thooranam Aerial Burst Cylinders & Mathappu Torches",
    "name_ta": "காகித, ஓலை உறையிட்ட தோரண வான்வெடிக் குழல்கள் மற்றும் மத்தாப்புகள்",
    "era": "Vijayanagara Era to Modern Era",
    "year_start": 1450,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "The festival fireworks kit: olai-vedi signal crackers made by folding a pinch of meal powder into a tightly bound triangle of dried palmyra leaf (olai) tied with fibre twine; vana-vedi skyrockets of rolled paper on a bamboo guide stick with a choked conical bore that leaves a hollow core so the burning surface grows and a whistling note is produced as gas jets out; thooranam garlands, strings of crackers and fountains hung on a rope across the temple street and lit in sequence; aerial burst cylinders with a lift charge below and a bursting charge and stars above; and mathappu (மத்தாப்பு) hand-held sparkler torches, iron wire or bamboo splints dipped in a paste of saltpetre, sulfur, charcoal and iron or steel filings that throw bright branching sparks.",
    "summary_ta": "திருவிழா வாணவேடிக்கைப் பொருட்கள்: உலர்ந்த பனையோலையில் மருந்தை மடித்துக் கட்டிய ஓலை வெடிகள்; மூங்கில் வழிகாட்டிக் குச்சியுடன் காகிதக் குழலில் கூம்புத் துளையுடன் சீழ்க்கையொலி எழுப்பும் வானவெடி ராக்கெட்டுகள்; கோயில் வீதியின் குறுக்கே கயிற்றில் தொங்கவிட்டு வரிசையாகக் கொளுத்தும் தோரண வெடிச்சரங்கள்; வானில் வெடிக்கும் குழல்கள்; வெடியுப்பு, கந்தகம், கரி, இரும்புத் துகள் கலந்த பசையில் தோய்த்த கம்பிகளால் ஆன பொறி சிதறும் மத்தாப்புகள்.",
    "sources": [
      "Abdur Razzaq, Matla-us-Sadain (1443), account of the Mahanavami festival at Vijayanagara, tr. in R. H. Major, India in the Fifteenth Century (Hakluyt Society, 1857)",
      "P. K. Gode, The History of Fireworks in India between AD 1400 and 1900 (Indian Institute of Culture, Bangalore, 1953)",
      "J. A. Conkling and C. J. Mocella, Chemistry of Pyrotechnics (CRC Press, 2nd ed. 2010)"
    ],
    "content": "---\nslug: artifact-paper-and-palm-leaf-cased-thooranam-aerial-burst-cylinders-and-mathappu-torches\ncategory: artifact\nname_en: Paper & Palm-Leaf Cased Thooranam Aerial Burst Cylinders & Mathappu Torches\nname_ta: காகித, ஓலை உறையிட்ட தோரண வான்வெடிக் குழல்கள் மற்றும் மத்தாப்புகள்\nera: Vijayanagara Era to Modern Era\nyear_start: 1450\nyear_end: 2026\nthinai: marutham\nsummary_en: The festival fireworks kit: olai-vedi signal crackers made by folding a pinch of meal powder into a tightly bound triangle of dried palmyra leaf (olai) tied with fibre twine; vana-vedi skyrockets of rolled paper on a bamboo guide stick with a choked conical bore that leaves a hollow core so the burning surface grows and a whistling note is produced as gas jets out; thooranam garlands, strings of crackers and fountains hung on a rope across the temple street and lit in sequence; aerial burst cylinders with a lift charge below and a bursting charge and stars above; and mathappu (மத்தாப்பு) hand-held sparkler torches, iron wire or bamboo splints dipped in a paste of saltpetre, sulfur, charcoal and iron or steel filings that throw bright branching sparks.\nsummary_ta: திருவிழா வாணவேடிக்கைப் பொருட்கள்: உலர்ந்த பனையோலையில் மருந்தை மடித்துக் கட்டிய ஓலை வெடிகள்; மூங்கில் வழிகாட்டிக் குச்சியுடன் காகிதக் குழலில் கூம்புத் துளையுடன் சீழ்க்கையொலி எழுப்பும் வானவெடி ராக்கெட்டுகள்; கோயில் வீதியின் குறுக்கே கயிற்றில் தொங்கவிட்டு வரிசையாகக் கொளுத்தும் தோரண வெடிச்சரங்கள்; வானில் வெடிக்கும் குழல்கள்; வெடியுப்பு, கந்தகம், கரி, இரும்புத் துகள் கலந்த பசையில் தோய்த்த கம்பிகளால் ஆன பொறி சிதறும் மத்தாப்புகள்.\nsources:\n  - Abdur Razzaq, Matla-us-Sadain (1443), account of the Mahanavami festival at Vijayanagara, tr. in R. H. Major, India in the Fifteenth Century (Hakluyt Society, 1857)\n  - P. K. Gode, The History of Fireworks in India between AD 1400 and 1900 (Indian Institute of Culture, Bangalore, 1953)\n  - J. A. Conkling and C. J. Mocella, Chemistry of Pyrotechnics (CRC Press, 2nd ed. 2010)\n---\n\n# Paper & Palm-Leaf Cased Thooranam Aerial Burst Cylinders & Mathappu Torches\n\nP. K. Gode's survey of Indian fireworks traces them from the early fifteenth century: Abdur Razzaq saw fireworks at the Vijayanagara Mahanavami in 1443, and later Nayak and Maratha courts at Madurai and Thanjavur staged elaborate displays. Temple festivals adopted the same devices, and the village cracker became part of every procession.\n\n### 1. Olai-Vedi: Palm-Leaf Signal Crackers\n- The oldest Tamil cracker form: a pinch of **meal powder** folded into a tightly bound **triangle of dried palmyra leaf** (*olai*), wrapped several times and tied with fibre twine, with a twist of powder-dusted paper as a fuse.\n- The tough, fibrous leaf confines the gas long enough to build pressure, then ruptures with a sharp report. Bundles of *olai-vedi* were set off to announce the start of a festival, a royal arrival or a death.\n\n### 2. Vana-Vedi: Whistling Skyrockets\n- A **rolled paper case** on a long **bamboo guide stick**, filled by ramming around a conical spindle so that a **hollow conical bore** remains. Burning starts across the whole inner surface, giving high thrust at once.\n- As gas jets from the narrow choke, the turbulent flow produces a **whistling note**; certain compositions and bore shapes were known to sing more loudly.\n- Mysore under Haidar Ali and Tipu Sultan famously turned the same principle into iron-cased war rockets; the festival *vana-vedi* kept the paper case.\n\n### 3. Thooranam: Cracker Garlands\n- *Thooranam* (தோரணம், \"festoon\") is the garland of fireworks hung on a rope across the temple street or around the *ther* path: strings of crackers, small fountains and wheels joined by a quick-match fuse and lit in sequence.\n- Aerial **burst cylinders**: a lift charge in the base throws the shell upward; a delay fuse ignites a bursting charge that scatters pellets (\"stars\") of slower, coloured composition.\n\n### 4. Mathappu: Sparkler Torches\n- *Mathappu* (மத்தாப்பு) are hand-held sparklers: iron wire or bamboo splints dipped in a paste of saltpetre, sulfur, charcoal and **iron or steel filings** bound with gum.\n- Carbon-bearing iron particles burn in air, and the carbon inside them forms CO, which bursts each glowing particle into a **branching spark**. Larger *mathappu* torches lit processions after dark.\n"
  },
  {
    "slug": "concept-potassium-nitrate-stoichiometric-deflagration-rapid-gas-expansion-and-shockwave-acoustics",
    "file": "concept-potassium-nitrate-stoichiometric-deflagration-rapid-gas-expansion-and-shockwave-acoustics.md",
    "category": "concept",
    "name_en": "Potassium Nitrate Stoichiometric Deflagration, Rapid Gas Expansion & Shockwave Acoustics",
    "name_ta": "பொட்டாசியம் நைட்ரேட் விகித எரிவெடிப்பு, விரைவு வாயு விரிவு மற்றும் அதிர்வலை ஒலியியல்",
    "era": "Medieval to Modern Era",
    "year_start": 1400,
    "year_end": 2026,
    "thinai": "mullai",
    "summary_en": "The physics behind the vedi's bang: black powder deflagrates rather than detonates, its flame front travelling by heat conduction at centimetres to metres per second, subsonic relative to the unburnt powder; the idealised reaction 2 KNO3 + S + 3 C -> K2S + N2 + 3 CO2 releases roughly 3 MJ per kg and turns about 40 to 45 percent of the powder mass into hot gas at around 2000 degrees Celsius, the rest into solid potassium sulfide, carbonate and sulfate smoke; in an open heap this merely flashes, but confined in a tightly wound palm-leaf or paper case the pressure builds until the case ruptures, and the sudden release of high-pressure gas launches an N-wave blast shockwave whose overpressure peak of tens to hundreds of pascals at a few metres gives the sharp 130 to 150 decibel percussive crack, while burning rate, a function of pressure via Vieille's law r = a P^n, is what makes confinement decisive.",
    "summary_ta": "வெடியின் ஒலிக்குப் பின்னால் உள்ள இயற்பியல்: வெடிமருந்து ஒலிவேகத்திற்குக் குறைவான வேகத்தில் எரிவெடிப்பு (deflagration) அடைகிறது; 2 KNO3 + S + 3 C -> K2S + N2 + 3 CO2 வினை சுமார் 2000 °C வெப்ப நைட்ரஜன், கார்பன் டை ஆக்சைடு வாயுக்களையும் பொட்டாசியம் சல்பைடு புகையையும் தருகிறது; திறந்த குவியலில் மின்னல் போல் எரிந்தாலும், ஓலை அல்லது காகிதக் குழலில் அடைத்தால் அழுத்தம் பெருகி உறை வெடித்து N-அலை அதிர்வலையாக 130-150 டெசிபல் கூர்மையான ஒலி எழுகிறது.",
    "sources": [
      "T. L. Davis, The Chemistry of Powder and Explosives (Wiley, 1941)",
      "J. A. Conkling and C. J. Mocella, Chemistry of Pyrotechnics (CRC Press, 2nd ed. 2010)",
      "G. F. Kinney and K. J. Graham, Explosive Shocks in Air (Springer, 2nd ed. 1985)",
      "P. Vieille, Etude sur le role des discontinuites dans les phenomenes de propagation (1900)"
    ],
    "content": "---\nslug: concept-potassium-nitrate-stoichiometric-deflagration-rapid-gas-expansion-and-shockwave-acoustics\ncategory: concept\nname_en: Potassium Nitrate Stoichiometric Deflagration, Rapid Gas Expansion & Shockwave Acoustics\nname_ta: பொட்டாசியம் நைட்ரேட் விகித எரிவெடிப்பு, விரைவு வாயு விரிவு மற்றும் அதிர்வலை ஒலியியல்\nera: Medieval to Modern Era\nyear_start: 1400\nyear_end: 2026\nthinai: mullai\nsummary_en: The physics behind the vedi's bang: black powder deflagrates rather than detonates, its flame front travelling by heat conduction at centimetres to metres per second, subsonic relative to the unburnt powder; the idealised reaction 2 KNO3 + S + 3 C -> K2S + N2 + 3 CO2 releases roughly 3 MJ per kg and turns about 40 to 45 percent of the powder mass into hot gas at around 2000 degrees Celsius, the rest into solid potassium sulfide, carbonate and sulfate smoke; in an open heap this merely flashes, but confined in a tightly wound palm-leaf or paper case the pressure builds until the case ruptures, and the sudden release of high-pressure gas launches an N-wave blast shockwave whose overpressure peak of tens to hundreds of pascals at a few metres gives the sharp 130 to 150 decibel percussive crack, while burning rate, a function of pressure via Vieille's law r = a P^n, is what makes confinement decisive.\nsummary_ta: வெடியின் ஒலிக்குப் பின்னால் உள்ள இயற்பியல்: வெடிமருந்து ஒலிவேகத்திற்குக் குறைவான வேகத்தில் எரிவெடிப்பு (deflagration) அடைகிறது; 2 KNO3 + S + 3 C -> K2S + N2 + 3 CO2 வினை சுமார் 2000 °C வெப்ப நைட்ரஜன், கார்பன் டை ஆக்சைடு வாயுக்களையும் பொட்டாசியம் சல்பைடு புகையையும் தருகிறது; திறந்த குவியலில் மின்னல் போல் எரிந்தாலும், ஓலை அல்லது காகிதக் குழலில் அடைத்தால் அழுத்தம் பெருகி உறை வெடித்து N-அலை அதிர்வலையாக 130-150 டெசிபல் கூர்மையான ஒலி எழுகிறது.\nsources:\n  - T. L. Davis, The Chemistry of Powder and Explosives (Wiley, 1941)\n  - J. A. Conkling and C. J. Mocella, Chemistry of Pyrotechnics (CRC Press, 2nd ed. 2010)\n  - G. F. Kinney and K. J. Graham, Explosive Shocks in Air (Springer, 2nd ed. 1985)\n  - P. Vieille, Etude sur le role des discontinuites dans les phenomenes de propagation (1900)\n---\n\n# Potassium Nitrate Stoichiometric Deflagration, Rapid Gas Expansion & Shockwave Acoustics\n\nThe sound that marks a Tamil temple festival, the deep *dhum* of a burst and the sharp crack of a string of *vedi*, is the end of a chain that runs from the chemistry of saltpetre to the physics of shock waves in air.\n\n### 1. Deflagration, Not Detonation\n- Black powder is a **low explosive**. Its reaction front advances by **heat conduction and hot-gas penetration** into the grains, at centimetres to a few metres per second: subsonic relative to the unreacted powder.\n- High explosives detonate, with a supersonic reaction front driven by a shock wave. The distinction matters: black powder's effect depends almost entirely on **confinement**.\n\n### 2. The Reaction\n- An idealised equation: **2 KNO3 + S + 3 C -> K2S + N2 + 3 CO2**. Real powder gives a messier mix of **N2, CO2, CO**, a little H2S and water, and solids **K2S, K2CO3, K2SO4**.\n- Heat of reaction is roughly **3 MJ per kg**, flame temperature about **2000 °C**. Only about **40 to 45 percent** of the mass becomes gas; the rest is the white smoke and residue of potassium salts.\n\n### 3. Pressure and Burning Rate\n- Linear burning rate rises with pressure according to **Vieille's (Saint-Robert's) law, r = a P^n**. In an open heap gas escapes and the powder simply flashes.\n- Inside a tightly wound **palm-leaf or paper case**, gas cannot escape, pressure rises, burning accelerates, and pressure rises further until the case ruptures.\n\n### 4. The Blast Wave\n- Rupture releases a slug of high-pressure gas that drives a **blast shockwave** into the air. At a distance it takes the classic **Friedlander N-wave** shape: a near-instantaneous pressure jump, a decay, and a negative phase.\n- At a few metres, a cracker gives peak overpressures of **tens to hundreds of pascals**, heard as a **130 to 150 dB** impulsive crack. The rise time of microseconds is what makes the sound sharp rather than booming.\n- Larger aerial shells, burst high above the street, produce a lower-frequency boom that carries for kilometres across the flat karisal plain. This long carry is why the same devices served as **acoustic signals** between villages and forts.\n"
  },
  {
    "slug": "concept-semi-arid-karisal-black-soil-microbial-nitrification-and-saltpetre-efflorescence",
    "file": "concept-semi-arid-karisal-black-soil-microbial-nitrification-and-saltpetre-efflorescence.md",
    "category": "concept",
    "name_en": "Semi-Arid Karisal Black Soil Microbial Nitrification & Saltpetre Efflorescence",
    "name_ta": "வறண்ட கரிசல் கருமண் நுண்ணுயிர் நைட்ரேட்டாக்கம் மற்றும் வெடியுப்பு பூத்தல்",
    "era": "Medieval to Colonial Era",
    "year_start": 1400,
    "year_end": 1900,
    "thinai": "mullai",
    "summary_en": "Why the Pandya karisal plain grew saltpetre: urine and dung soaked into the floors of dry cattle pens (thozhuvam) and village middens release ammonia by urease hydrolysis of urea; chemolithotrophic Nitrosomonas bacteria oxidise ammonium to nitrite (NH4+ + 1.5 O2 -> NO2- + 2 H+ + H2O) and Nitrobacter oxidise nitrite to nitrate, best at 25 to 35 degrees Celsius and near-neutral to alkaline pH buffered by the calcium carbonate kankar nodules of the montmorillonite-rich vertisol; in the long dry season (under about 700 mm of rain) capillary rise drags the soluble nitrate brine upward through the self-mulching cracking clay and evaporation leaves a white efflorescence crust of calcium, magnesium and potassium nitrates on wall bases and pen floors, the uvar-mann that nitre diggers scraped each summer.",
    "summary_ta": "பாண்டியக் கரிசல் சமவெளியில் வெடியுப்பு விளைவதன் காரணம்: உலர்ந்த மாட்டுத் தொழுவங்களில் சாணமும் சிறுநீரும் ஊறி அம்மோனியா வெளிப்படுகிறது; நைட்ரோசோமோனாஸ் பாக்டீரியா அம்மோனியத்தை நைட்ரைட்டாகவும் நைட்ரோபாக்டர் நைட்ரைட்டை நைட்ரேட்டாகவும் ஆக்சிஜனேற்றுகின்றன; கால்சியம் கார்பனேட் கங்கர் கொண்ட கரிசல் கருமண் இதற்கு ஏற்ற காரத்தன்மையைத் தருகிறது; நீண்ட வறண்ட காலத்தில் தந்துகி எழுச்சியால் நைட்ரேட் கரைசல் மேலேறி ஆவியாகி சுவர் அடிகளிலும் தொழுவத் தரையிலும் வெண்ணிற உவர்மண் படலமாகப் பூக்கிறது.",
    "sources": [
      "E. A. Paul (ed.), Soil Microbiology, Ecology and Biochemistry (Academic Press, 4th ed. 2015), chapter on nitrification",
      "National Bureau of Soil Survey and Land Use Planning, Soils of Tamil Nadu (NBSS Publ., 1996)",
      "J. R. Partington, A History of Greek Fire and Gunpowder (Cambridge, 1960), on nitre-beds"
    ],
    "content": "---\nslug: concept-semi-arid-karisal-black-soil-microbial-nitrification-and-saltpetre-efflorescence\ncategory: concept\nname_en: Semi-Arid Karisal Black Soil Microbial Nitrification & Saltpetre Efflorescence\nname_ta: வறண்ட கரிசல் கருமண் நுண்ணுயிர் நைட்ரேட்டாக்கம் மற்றும் வெடியுப்பு பூத்தல்\nera: Medieval to Colonial Era\nyear_start: 1400\nyear_end: 1900\nthinai: mullai\nsummary_en: Why the Pandya karisal plain grew saltpetre: urine and dung soaked into the floors of dry cattle pens (thozhuvam) and village middens release ammonia by urease hydrolysis of urea; chemolithotrophic Nitrosomonas bacteria oxidise ammonium to nitrite (NH4+ + 1.5 O2 -> NO2- + 2 H+ + H2O) and Nitrobacter oxidise nitrite to nitrate, best at 25 to 35 degrees Celsius and near-neutral to alkaline pH buffered by the calcium carbonate kankar nodules of the montmorillonite-rich vertisol; in the long dry season (under about 700 mm of rain) capillary rise drags the soluble nitrate brine upward through the self-mulching cracking clay and evaporation leaves a white efflorescence crust of calcium, magnesium and potassium nitrates on wall bases and pen floors, the uvar-mann that nitre diggers scraped each summer.\nsummary_ta: பாண்டியக் கரிசல் சமவெளியில் வெடியுப்பு விளைவதன் காரணம்: உலர்ந்த மாட்டுத் தொழுவங்களில் சாணமும் சிறுநீரும் ஊறி அம்மோனியா வெளிப்படுகிறது; நைட்ரோசோமோனாஸ் பாக்டீரியா அம்மோனியத்தை நைட்ரைட்டாகவும் நைட்ரோபாக்டர் நைட்ரைட்டை நைட்ரேட்டாகவும் ஆக்சிஜனேற்றுகின்றன; கால்சியம் கார்பனேட் கங்கர் கொண்ட கரிசல் கருமண் இதற்கு ஏற்ற காரத்தன்மையைத் தருகிறது; நீண்ட வறண்ட காலத்தில் தந்துகி எழுச்சியால் நைட்ரேட் கரைசல் மேலேறி ஆவியாகி சுவர் அடிகளிலும் தொழுவத் தரையிலும் வெண்ணிற உவர்மண் படலமாகப் பூக்கிறது.\nsources:\n  - E. A. Paul (ed.), Soil Microbiology, Ecology and Biochemistry (Academic Press, 4th ed. 2015), chapter on nitrification\n  - National Bureau of Soil Survey and Land Use Planning, Soils of Tamil Nadu (NBSS Publ., 1996)\n  - J. R. Partington, A History of Greek Fire and Gunpowder (Cambridge, 1960), on nitre-beds\n---\n\n# Semi-Arid Karisal Black Soil Microbial Nitrification & Saltpetre Efflorescence\n\nSaltpetre is a biological product. Every crystal of *vediyuppu* scraped from a village wall in the karisal country began as nitrogen in cattle urine, transformed by soil bacteria and lifted to the surface by the dry-season sun.\n\n### 1. The Karisal Plain\n- *Karisal* (கரிசல்) is the black cotton soil, a **vertisol**, that covers much of the old Ramanathapuram, Tirunelveli and Virudhunagar districts. It is rich in swelling **montmorillonite** clay and dotted with **calcium carbonate kankar** nodules.\n- Rainfall is low and erratic, often **under 700 mm a year**, concentrated in the north-east monsoon. For eight or nine months the land is hot and dry.\n\n### 2. Nitrogen Source\n- Cattle pens (*thozhuvam*), goat folds, threshing floors and village middens receive a constant supply of **urine and dung**. Urea is hydrolysed by microbial **urease** to ammonia and carbon dioxide; ammonium is held on the clay.\n\n### 3. Two-Step Microbial Nitrification\n- **Nitrosomonas** (and related ammonia-oxidising bacteria and archaea) oxidise ammonium to nitrite: **NH4+ + 1.5 O2 -> NO2- + 2 H+ + H2O**.\n- **Nitrobacter** (and *Nitrospira*) oxidise nitrite to nitrate: **NO2- + 0.5 O2 -> NO3-**.\n- Both are **chemolithoautotrophs**: they gain energy from these oxidations and fix CO2. They work best at **25 to 35 °C**, in moist but aerated soil, at near-neutral to slightly alkaline pH. The kankar-buffered karisal neutralises the acid produced, keeping nitrification going.\n\n### 4. Capillary Rise and Efflorescence\n- In the dry season the black soil cracks deeply and dries from the surface. Soil water carrying dissolved **calcium, magnesium and potassium nitrates** rises by capillarity toward the evaporating surface.\n- Evaporation leaves the salts behind as a white, fluffy **efflorescence crust** on pen floors, at the base of mud walls, and around old habitation mounds: the *uvar-mann* (உவர்மண்) of the nitre diggers.\n- After rain the crust redissolves and sinks; through the next dry spell it blooms again. Old village sites could be scraped year after year, a renewable mine.\n\n### 5. Natural Nitre Beds\n- Indian saltpetre workers effectively ran natural **nitre beds**, the same principle European states later tried to imitate with artificial heaps of dung, earth and lime. India's hot climate and abundant cattle made it the world's largest saltpetre exporter in the seventeenth and eighteenth centuries.\n"
  },
  {
    "slug": "concept-sangam-and-medieval-temple-festival-acoustic-signaling-and-astronomical-pyrotechnic-displays",
    "file": "concept-sangam-and-medieval-temple-festival-acoustic-signaling-and-astronomical-pyrotechnic-displays.md",
    "category": "concept",
    "name_en": "Sangam & Medieval Temple Festival Acoustic Signaling & Astronomical Pyrotechnic Displays",
    "name_ta": "சங்க மற்றும் இடைக்காலக் கோயில் திருவிழா ஒலிச் சமிக்ஞைகள் மற்றும் விண்மீன் நாள் வாணவேடிக்கைகள்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Continuity of festival sound and fire in the Tamil country: Sangam poems describe the murasu war and festival drum, conch and kombu horns, and the flaming lamps and torches of the Karthigai festival of lights under the Krittika (Pleiades) asterism; with the arrival of gunpowder in the Vijayanagara and Nayak era (fifteenth to seventeenth centuries) the vedi cracker took over the drum's role as a long-range acoustic signal, so that temple festivals timed to the lunar nakshatra calendar, such as Karthigai Deepam, Panguni Uthiram, Chithirai brahmotsavam and Deepavali, opened, marked the ther car's departure and climaxed with thooranam garlands and aerial bursts, while forts and palaiyams used cracker and rocket signals for alarms and announcements across the open plain.",
    "summary_ta": "தமிழகத் திருவிழா ஒலி மற்றும் ஒளியின் தொடர்ச்சி: சங்கப் பாடல்கள் முரசு, சங்கு, கொம்பு ஒலிகளையும், கார்த்திகை விண்மீன் நாளில் ஏற்றப்பட்ட விளக்குகளையும் பாடுகின்றன; விஜயநகர, நாயக்கர் காலத்தில் வெடிமருந்து வந்தபின் வெடி முரசின் இடத்தைப் பிடித்து நீண்ட தூர ஒலிச் சமிக்ஞையானது; கார்த்திகை தீபம், பங்குனி உத்திரம், சித்திரைப் பெருவிழா, தீபாவளி போன்ற நட்சத்திர நாட்காட்டி விழாக்களில் தேர் புறப்பாடும் உச்சகட்டமும் தோரண வெடிகளாலும் வான்வெடிகளாலும் குறிக்கப்பட்டன.",
    "sources": [
      "Akananuru 141 and Narrinai 202 on the Karthigai lamps, ed. U. V. Swaminatha Iyer",
      "P. K. Gode, The History of Fireworks in India between AD 1400 and 1900 (Bangalore, 1953)",
      "Abdur Razzaq, Matla-us-Sadain (1443), tr. R. H. Major, India in the Fifteenth Century (1857)",
      "R. Sathyanatha Aiyar, History of the Nayaks of Madura (Oxford, 1924)"
    ],
    "content": "---\nslug: concept-sangam-and-medieval-temple-festival-acoustic-signaling-and-astronomical-pyrotechnic-displays\ncategory: concept\nname_en: Sangam & Medieval Temple Festival Acoustic Signaling & Astronomical Pyrotechnic Displays\nname_ta: சங்க மற்றும் இடைக்காலக் கோயில் திருவிழா ஒலிச் சமிக்ஞைகள் மற்றும் விண்மீன் நாள் வாணவேடிக்கைகள்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: marutham\nsummary_en: Continuity of festival sound and fire in the Tamil country: Sangam poems describe the murasu war and festival drum, conch and kombu horns, and the flaming lamps and torches of the Karthigai festival of lights under the Krittika (Pleiades) asterism; with the arrival of gunpowder in the Vijayanagara and Nayak era (fifteenth to seventeenth centuries) the vedi cracker took over the drum's role as a long-range acoustic signal, so that temple festivals timed to the lunar nakshatra calendar, such as Karthigai Deepam, Panguni Uthiram, Chithirai brahmotsavam and Deepavali, opened, marked the ther car's departure and climaxed with thooranam garlands and aerial bursts, while forts and palaiyams used cracker and rocket signals for alarms and announcements across the open plain.\nsummary_ta: தமிழகத் திருவிழா ஒலி மற்றும் ஒளியின் தொடர்ச்சி: சங்கப் பாடல்கள் முரசு, சங்கு, கொம்பு ஒலிகளையும், கார்த்திகை விண்மீன் நாளில் ஏற்றப்பட்ட விளக்குகளையும் பாடுகின்றன; விஜயநகர, நாயக்கர் காலத்தில் வெடிமருந்து வந்தபின் வெடி முரசின் இடத்தைப் பிடித்து நீண்ட தூர ஒலிச் சமிக்ஞையானது; கார்த்திகை தீபம், பங்குனி உத்திரம், சித்திரைப் பெருவிழா, தீபாவளி போன்ற நட்சத்திர நாட்காட்டி விழாக்களில் தேர் புறப்பாடும் உச்சகட்டமும் தோரண வெடிகளாலும் வான்வெடிகளாலும் குறிக்கப்பட்டன.\nsources:\n  - Akananuru 141 and Narrinai 202 on the Karthigai lamps, ed. U. V. Swaminatha Iyer\n  - P. K. Gode, The History of Fireworks in India between AD 1400 and 1900 (Bangalore, 1953)\n  - Abdur Razzaq, Matla-us-Sadain (1443), tr. R. H. Major, India in the Fifteenth Century (1857)\n  - R. Sathyanatha Aiyar, History of the Nayaks of Madura (Oxford, 1924)\n---\n\n# Sangam & Medieval Temple Festival Acoustic Signaling & Astronomical Pyrotechnic Displays\n\nFire and loud sound have marked Tamil festivals for two thousand years, but their technology changed. The Sangam poets knew drums, horns and lamps; gunpowder arrived only in the late medieval period. What stayed constant was the role: **announcing sacred time to a whole landscape**.\n\n### 1. Sangam Sound and Light (c. 300 BCE to 300 CE)\n- The **murasu** (முரசு) war and festival drum, beaten from the palace or temple, announced festivals, battles and royal proclamations. Conch (*sangu*) and the curved horn (*kombu*) joined it.\n- *Akananuru* 141 and *Narrinai* 202 describe rows of lamps lit for the festival of the **Karthigai** asterism (the Pleiades, *Krittika*), the ancestor of today's Karthigai Deepam. Torches and lamps, not explosives, were the fire of this age.\n\n### 2. Arrival of Gunpowder (c. 1400 to 1600)\n- Gunpowder and fireworks spread into the Deccan and South India by the early fifteenth century. Abdur Razzaq described fireworks at the **Vijayanagara Mahanavami** of 1443.\n- Under the **Nayaks of Madurai and Thanjavur**, fireworks entered court festivals and the great temple processions. The cracker took over the drum's job as a **long-range acoustic signal**: a burst could be heard several kilometres across the flat karisal plain.\n\n### 3. Festival Timing and the Nakshatra Calendar\n- Temple festivals are fixed by the **lunar month and nakshatra**: Karthigai Deepam on the Krittika day of Karthigai month, Panguni Uthiram on Uttara Phalguni, the Chithirai *brahmotsavam*, and Deepavali on the new moon of Aippasi.\n- Crackers mark the key moments: the flag-hoisting (*kodiyetram*), the departure of the **ther** (temple car), the deity's return, and the closing night, often with a *thooranam* garland across the street and aerial bursts over the *gopuram*.\n\n### 4. Signal Use in Forts and Palaiyams\n- Forts of the palaiyakkarar chiefs used cracker and rocket signals for alarms, for a chief's arrival, and to call levies, a direct continuation of the drum's military role.\n"
  },
  {
    "slug": "institution-vedikkara-chelliyar-and-marunthu-kollan-guilds-and-palaiyakkarar-arsenal-wardens",
    "file": "institution-vedikkara-chelliyar-and-marunthu-kollan-guilds-and-palaiyakkarar-arsenal-wardens.md",
    "category": "institution",
    "name_en": "Vedikkara Chelliyar & Marunthu Kollan Guilds & Palaiyakkarar Arsenal Wardens",
    "name_ta": "வெடிக்கார செல்லியர், மருந்துக் கொல்லன் குழுக்கள் மற்றும் பாளையக்காரர் ஆயுதக் கிடங்குக் காவலர்கள்",
    "era": "Nayak Era to Colonial Era",
    "year_start": 1529,
    "year_end": 1900,
    "thinai": "mullai",
    "summary_en": "The people of the powder trade: vedikkarar, hereditary cracker makers here called the Vedikkara Chelliyar, who held rights to supply fireworks for a temple's festival calendar and were paid in grain and a share of offerings; the marunthu kollan, smiths and powder grinders who made matchlock barrels, ramrods and powder for the fort; and the arsenal wardens of the seventy-two palaiyams instituted under Viswanatha Nayak's palaiyakkarar system (from 1529), who kept the marunthu-kidangu powder magazine and gun stores of forts such as Panchalankurichi under Veerapandiya Kattabomman, until the Poligar Wars of 1799 to 1801 and the British Arms Act of 1878 and Explosives Act of 1884 brought powder making under licence.",
    "summary_ta": "வெடிமருந்துத் தொழிலின் மக்கள்: கோயில் திருவிழா நாட்காட்டிக்கு வெடி வழங்கும் பரம்பரை உரிமை பெற்று தானியமும் காணிக்கைப் பங்கும் பெற்ற வெடிக்கார செல்லியர்; கோட்டைக்குத் துப்பாக்கிக் குழல், மருந்து தயாரித்த மருந்துக் கொல்லர்கள்; விஸ்வநாத நாயக்கர் 1529-இல் அமைத்த 72 பாளையங்களின் மருந்துக் கிடங்குக் காவலர்கள்; பாஞ்சாலங்குறிச்சி வீரபாண்டிய கட்டபொம்மன் கோட்டை போன்றவை; 1799-1801 பாளையக்காரர் போர்களும் 1884 வெடிபொருள் சட்டமும் இத்தொழிலை உரிமத்தின் கீழ் கொண்டு வந்தன.",
    "sources": [
      "R. Sathyanatha Aiyar, History of the Nayaks of Madura (Oxford, 1924)",
      "S. Kadhirvel, A History of the Maravas, 1700-1802 (Madurai, 1977)",
      "K. Rajayyan, South Indian Rebellion: The First War of Independence 1800-1801 (Mysore, 1971)",
      "Government of India, Indian Arms Act 1878 and Indian Explosives Act 1884"
    ],
    "content": "---\nslug: institution-vedikkara-chelliyar-and-marunthu-kollan-guilds-and-palaiyakkarar-arsenal-wardens\ncategory: institution\nname_en: Vedikkara Chelliyar & Marunthu Kollan Guilds & Palaiyakkarar Arsenal Wardens\nname_ta: வெடிக்கார செல்லியர், மருந்துக் கொல்லன் குழுக்கள் மற்றும் பாளையக்காரர் ஆயுதக் கிடங்குக் காவலர்கள்\nera: Nayak Era to Colonial Era\nyear_start: 1529\nyear_end: 1900\nthinai: mullai\nsummary_en: The people of the powder trade: vedikkarar, hereditary cracker makers here called the Vedikkara Chelliyar, who held rights to supply fireworks for a temple's festival calendar and were paid in grain and a share of offerings; the marunthu kollan, smiths and powder grinders who made matchlock barrels, ramrods and powder for the fort; and the arsenal wardens of the seventy-two palaiyams instituted under Viswanatha Nayak's palaiyakkarar system (from 1529), who kept the marunthu-kidangu powder magazine and gun stores of forts such as Panchalankurichi under Veerapandiya Kattabomman, until the Poligar Wars of 1799 to 1801 and the British Arms Act of 1878 and Explosives Act of 1884 brought powder making under licence.\nsummary_ta: வெடிமருந்துத் தொழிலின் மக்கள்: கோயில் திருவிழா நாட்காட்டிக்கு வெடி வழங்கும் பரம்பரை உரிமை பெற்று தானியமும் காணிக்கைப் பங்கும் பெற்ற வெடிக்கார செல்லியர்; கோட்டைக்குத் துப்பாக்கிக் குழல், மருந்து தயாரித்த மருந்துக் கொல்லர்கள்; விஸ்வநாத நாயக்கர் 1529-இல் அமைத்த 72 பாளையங்களின் மருந்துக் கிடங்குக் காவலர்கள்; பாஞ்சாலங்குறிச்சி வீரபாண்டிய கட்டபொம்மன் கோட்டை போன்றவை; 1799-1801 பாளையக்காரர் போர்களும் 1884 வெடிபொருள் சட்டமும் இத்தொழிலை உரிமத்தின் கீழ் கொண்டு வந்தன.\nsources:\n  - R. Sathyanatha Aiyar, History of the Nayaks of Madura (Oxford, 1924)\n  - S. Kadhirvel, A History of the Maravas, 1700-1802 (Madurai, 1977)\n  - K. Rajayyan, South Indian Rebellion: The First War of Independence 1800-1801 (Mysore, 1971)\n  - Government of India, Indian Arms Act 1878 and Indian Explosives Act 1884\n---\n\n# Vedikkara Chelliyar & Marunthu Kollan Guilds & Palaiyakkarar Arsenal Wardens\n\nGunpowder in the Tamil south was made and held by three kinds of people: festival cracker makers attached to temples, smiths and powder grinders attached to forts, and the officers who guarded each chief's magazine.\n\n### 1. Vedikkarar: Temple Cracker Makers\n- *Vedikkarar* (வெடிக்காரர், \"cracker men\") were the families who made and fired crackers and *thooranam* for temple festivals and weddings. In this corpus the hereditary temple suppliers are grouped as the **Vedikkara Chelliyar**.\n- Their right was tied to a temple's **festival calendar**: they supplied crackers for the flag-hoisting, the *ther* procession and the closing night, and were paid in **grain**, cloth and a share of offerings, like other temple servants.\n- Skill passed within families; recipes for fountains, wheels and whistling rockets were guarded trade secrets.\n\n### 2. Marunthu Kollan: Fort Smiths and Powder Grinders\n- The **marunthu kollan** (மருந்துக் கொல்லன்) were smiths and grinders serving the fort: they forged matchlock barrels, ramrods and shot, and ground and corned powder in stone mortars.\n- Saltpetre, sulfur and charcoal were drawn from the chief's stores; the smith answered for quality and for accidents.\n\n### 3. Palaiyakkarar Arsenal Wardens\n- **Viswanatha Nayak** of Madurai (from **1529**), with his minister Ariyanatha Mudaliar, organised the south into **seventy-two palaiyams**, each held by a *palaiyakkarar* who kept troops and defended a bastion of Madurai fort.\n- Each chief kept a **marunthu-kidangu** (powder magazine) and gun store under a trusted warden. Forts such as **Panchalankurichi** of **Veerapandiya Kattabomman** held matchlocks, rockets and powder.\n\n### 4. Suppression and Licensing\n- After the **Poligar Wars of 1799 to 1801**, the British East India Company demolished fortifications and disarmed the palaiyams.\n- The **Indian Arms Act of 1878** and the **Indian Explosives Act of 1884** brought powder making under licence. Festival makers continued under permits and, in the twentieth century, gathered in the Sivakasi and Sattur belt.\n"
  },
  {
    "slug": "text-siddha-alchemical-yacobu-and-bogar-treatises-and-pandya-epigraphs-on-vediyuppu-and-gunpowder",
    "file": "text-siddha-alchemical-yacobu-and-bogar-treatises-and-pandya-epigraphs-on-vediyuppu-and-gunpowder.md",
    "category": "text",
    "name_en": "Siddha Alchemical Yacobu & Bogar Treatises & Pandya Epigraphs on Vediyuppu & Gunpowder",
    "name_ta": "யாகோபு, போகர் சித்த ரசவாத நூல்களும் வெடியுப்பு மற்றும் வெடிமருந்து பற்றிய பாண்டியக் கல்வெட்டுகளும்",
    "era": "Medieval to Colonial Era",
    "year_start": 1300,
    "year_end": 1900,
    "thinai": "kurinji",
    "summary_en": "The textual record of vediyuppu: the Siddha alchemical corpus attributed to Bogar, above all the Bogar Ezhayiram (Bogar 7000) said to have been composed on the Palani hills, and the works ascribed to Yacobu, identified in Siddha tradition with Ramadevar who travelled to Mecca, such as Yacobu Vaidhya Kaviyam and Yacobu Chunnam, list vediyuppu among the uppu salts and prescribe its purification, its calcination into vediyuppu chunnam and its combination with gandhakam and rasam (mercury) in elixirs, alongside verses on combustible powders and smoke; these palm-leaf verse texts are of uncertain, probably late medieval to early modern date and were printed only in the twentieth century; Pandya-country epigraphs contribute little direct evidence for gunpowder, and the clearest dated records are Nayak-era and colonial revenue, arsenal and saltpetre-licence documents.",
    "summary_ta": "வெடியுப்பு பற்றிய நூல் சான்றுகள்: பழநி மலையில் இயற்றப்பட்டதாகக் கூறப்படும் போகர் ஏழாயிரம் மற்றும் மக்கா சென்ற இராமதேவர் என சித்த மரபு அடையாளப்படுத்தும் யாகோபுவின் யாகோபு வைத்திய காவியம், யாகோபு சுண்ணம் ஆகிய நூல்கள் வெடியுப்பை உப்பு வகைகளில் ஒன்றாகக் குறிப்பிட்டு, அதன் சுத்தி, வெடியுப்புச் சுண்ணம், கந்தகம், இரசத்துடன் சேர்க்கும் முறைகளைக் கூறுகின்றன; இவை காலம் உறுதியாகாத ஓலைச்சுவடிகள்; வெடிமருந்திற்கான தெளிவான சான்றுகள் நாயக்கர் மற்றும் காலனித்துவ ஆவணங்களில் உள்ளன.",
    "sources": [
      "Bogar, Bogar Ezhayiram (Bogar 7000), printed editions (Chennai: Rathina Nayakar and Sons, 20th century)",
      "Yacobu (Ramadevar), Yacobu Vaidhya Kaviyam and Yacobu Chunnam 300, printed Siddha editions",
      "K. N. Kuppuswamy Mudaliar, Siddha Maruthuvam: Pothu (Government of Tamil Nadu, 1987)",
      "R. Venkatraman, A History of the Tamil Siddha Cult (Madurai: Ennes, 1990)",
      "Annual Reports on Indian Epigraphy, Madras (Archaeological Survey of India)"
    ],
    "content": "---\nslug: text-siddha-alchemical-yacobu-and-bogar-treatises-and-pandya-epigraphs-on-vediyuppu-and-gunpowder\ncategory: text\nname_en: Siddha Alchemical Yacobu & Bogar Treatises & Pandya Epigraphs on Vediyuppu & Gunpowder\nname_ta: யாகோபு, போகர் சித்த ரசவாத நூல்களும் வெடியுப்பு மற்றும் வெடிமருந்து பற்றிய பாண்டியக் கல்வெட்டுகளும்\nera: Medieval to Colonial Era\nyear_start: 1300\nyear_end: 1900\nthinai: kurinji\nsummary_en: The textual record of vediyuppu: the Siddha alchemical corpus attributed to Bogar, above all the Bogar Ezhayiram (Bogar 7000) said to have been composed on the Palani hills, and the works ascribed to Yacobu, identified in Siddha tradition with Ramadevar who travelled to Mecca, such as Yacobu Vaidhya Kaviyam and Yacobu Chunnam, list vediyuppu among the uppu salts and prescribe its purification, its calcination into vediyuppu chunnam and its combination with gandhakam and rasam (mercury) in elixirs, alongside verses on combustible powders and smoke; these palm-leaf verse texts are of uncertain, probably late medieval to early modern date and were printed only in the twentieth century; Pandya-country epigraphs contribute little direct evidence for gunpowder, and the clearest dated records are Nayak-era and colonial revenue, arsenal and saltpetre-licence documents.\nsummary_ta: வெடியுப்பு பற்றிய நூல் சான்றுகள்: பழநி மலையில் இயற்றப்பட்டதாகக் கூறப்படும் போகர் ஏழாயிரம் மற்றும் மக்கா சென்ற இராமதேவர் என சித்த மரபு அடையாளப்படுத்தும் யாகோபுவின் யாகோபு வைத்திய காவியம், யாகோபு சுண்ணம் ஆகிய நூல்கள் வெடியுப்பை உப்பு வகைகளில் ஒன்றாகக் குறிப்பிட்டு, அதன் சுத்தி, வெடியுப்புச் சுண்ணம், கந்தகம், இரசத்துடன் சேர்க்கும் முறைகளைக் கூறுகின்றன; இவை காலம் உறுதியாகாத ஓலைச்சுவடிகள்; வெடிமருந்திற்கான தெளிவான சான்றுகள் நாயக்கர் மற்றும் காலனித்துவ ஆவணங்களில் உள்ளன.\nsources:\n  - Bogar, Bogar Ezhayiram (Bogar 7000), printed editions (Chennai: Rathina Nayakar and Sons, 20th century)\n  - Yacobu (Ramadevar), Yacobu Vaidhya Kaviyam and Yacobu Chunnam 300, printed Siddha editions\n  - K. N. Kuppuswamy Mudaliar, Siddha Maruthuvam: Pothu (Government of Tamil Nadu, 1987)\n  - R. Venkatraman, A History of the Tamil Siddha Cult (Madurai: Ennes, 1990)\n  - Annual Reports on Indian Epigraphy, Madras (Archaeological Survey of India)\n---\n\n# Siddha Alchemical Yacobu & Bogar Treatises & Pandya Epigraphs on Vediyuppu & Gunpowder\n\nMost of what Tamil texts say about *vediyuppu* comes from the **Siddha** medical-alchemical tradition, not from military manuals. The texts are verse compositions transmitted on palm leaf, and their dates are debated.\n\n### 1. Bogar and the Bogar 7000\n- **Bogar** (போகர்) is one of the eighteen Siddhas, linked by tradition to the **Palani hills**, where he is said to have made the *navapashanam* idol of Murugan.\n- The **Bogar Ezhayiram** (\"Bogar 7000\") is a huge verse compendium on medicine, alchemy, yoga and travel. It lists the **uppu** (salts), including *vediyuppu*, *induppu* (rock salt) and *navacharam* (sal ammoniac), and gives methods for their **suddhi** (purification) and for making **chunnam** (calcined powders).\n- It also deals with **gandhakam** and **rasam** (mercury) in alchemical preparations. Scholars generally regard the text as late medieval to early modern in its present form.\n\n### 2. Yacobu (Ramadevar)\n- **Yacobu** (யாகோபு) is identified in Siddha tradition with **Ramadevar**, said to have travelled to Mecca and taken the name Yakub. Works under his name include the **Yacobu Vaidhya Kaviyam** and **Yacobu Chunnam**.\n- These texts are especially concerned with **chunnam**, alkaline and saline calcined preparations, and use *vediyuppu* as a reagent and medicine. Verses on mixing *vediyuppu*, *gandhakam* and charcoal into fiercely burning powders appear in the wider Siddha manuscript corpus.\n\n### 3. Vediyuppu in Siddha Medicine\n- *Vediyuppu* is still a Siddha drug: as **vediyuppu chunnam** and in compound preparations it is prescribed as a diuretic and for urinary complaints.\n\n### 4. Epigraphs and Records\n- **Pandya-country epigraphs** give little direct evidence for gunpowder. Inscriptions record fireworks and arms mainly from the Vijayanagara and Nayak period onward.\n- The clearest dated sources are **Nayak-era grants**, **Company arsenal records**, and nineteenth-century **saltpetre licence** and revenue papers of the Madras Presidency.\n"
  },
  {
    "slug": "place-sattur-ancient-pandya-saltpetre-and-pyrotechnic-haven",
    "file": "place-sattur-ancient-pandya-saltpetre-and-pyrotechnic-haven.md",
    "category": "place",
    "name_en": "Sattur: Ancient Pandya Saltpetre & Pyrotechnic Haven",
    "name_ta": "சாத்தூர்: பண்டைய பாண்டிய வெடியுப்பு மற்றும் வாணவேடிக்கை உறைவிடம்",
    "era": "Medieval to Colonial Era",
    "year_start": 1300,
    "year_end": 1947,
    "thinai": "mullai",
    "geo": {
      "lat": 9.3667,
      "lng": 77.9333
    },
    "summary_en": "Sattur (lat 9.3667, lng 77.9333, thinai mullai) on the north bank of the Vaippar river in present Virudhunagar district, a dry karisal black-cotton-soil town on the old Madurai to Tirunelveli trunk road, roughly between Kovilpatti and Virudhunagar and some 25 km south-east of Sivakasi; its hot, low-rainfall climate, cattle-pen nitre earths and long dry season made the surrounding plain a source of vediyuppu and an ideal place for drying powder and paper cases, and it lay among the palaiyams of the Nayak-era south; in the twentieth century Sattur, together with Sivakasi, became the core of India's safety-match and fireworks belt, home to the cracker workshops whose festival thooranam and Deepavali crackers supply the whole country.",
    "summary_ta": "சாத்தூர்: இன்றைய விருதுநகர் மாவட்டத்தில் வைப்பாறு ஆற்றின் வடகரையில், மதுரை-திருநெல்வேலி பெருவழியில், கோவில்பட்டிக்கும் விருதுநகருக்கும் இடையே, சிவகாசிக்குத் தென்கிழக்கே அமைந்த வறண்ட கரிசல் மண் ஊர்; வெப்பமான குறைந்த மழை காலநிலை, தொழுவ உவர்மண், நீண்ட வறண்ட காலம் ஆகியவை வெடியுப்பு எடுக்கவும் மருந்தையும் காகிதக் குழல்களையும் உலர்த்தவும் ஏற்றவை; இருபதாம் நூற்றாண்டில் சிவகாசியுடன் சேர்ந்து இந்தியாவின் தீப்பெட்டி மற்றும் பட்டாசுத் தொழில் மையமானது.",
    "sources": [
      "H. R. Pate, Madras District Gazetteers: Tinnevelly (Madras, 1917)",
      "Census of India 2011, District Census Handbook: Virudhunagar",
      "Petroleum and Explosives Safety Organisation (PESO), Sivakasi circle records on licensed fireworks units"
    ],
    "content": "---\nslug: place-sattur-ancient-pandya-saltpetre-and-pyrotechnic-haven\ncategory: place\nname_en: Sattur: Ancient Pandya Saltpetre & Pyrotechnic Haven\nname_ta: சாத்தூர்: பண்டைய பாண்டிய வெடியுப்பு மற்றும் வாணவேடிக்கை உறைவிடம்\nera: Medieval to Colonial Era\nyear_start: 1300\nyear_end: 1947\nthinai: mullai\nlat: 9.3667\nlng: 77.9333\nsummary_en: Sattur (lat 9.3667, lng 77.9333, thinai mullai) on the north bank of the Vaippar river in present Virudhunagar district, a dry karisal black-cotton-soil town on the old Madurai to Tirunelveli trunk road, roughly between Kovilpatti and Virudhunagar and some 25 km south-east of Sivakasi; its hot, low-rainfall climate, cattle-pen nitre earths and long dry season made the surrounding plain a source of vediyuppu and an ideal place for drying powder and paper cases, and it lay among the palaiyams of the Nayak-era south; in the twentieth century Sattur, together with Sivakasi, became the core of India's safety-match and fireworks belt, home to the cracker workshops whose festival thooranam and Deepavali crackers supply the whole country.\nsummary_ta: சாத்தூர்: இன்றைய விருதுநகர் மாவட்டத்தில் வைப்பாறு ஆற்றின் வடகரையில், மதுரை-திருநெல்வேலி பெருவழியில், கோவில்பட்டிக்கும் விருதுநகருக்கும் இடையே, சிவகாசிக்குத் தென்கிழக்கே அமைந்த வறண்ட கரிசல் மண் ஊர்; வெப்பமான குறைந்த மழை காலநிலை, தொழுவ உவர்மண், நீண்ட வறண்ட காலம் ஆகியவை வெடியுப்பு எடுக்கவும் மருந்தையும் காகிதக் குழல்களையும் உலர்த்தவும் ஏற்றவை; இருபதாம் நூற்றாண்டில் சிவகாசியுடன் சேர்ந்து இந்தியாவின் தீப்பெட்டி மற்றும் பட்டாசுத் தொழில் மையமானது.\nsources:\n  - H. R. Pate, Madras District Gazetteers: Tinnevelly (Madras, 1917)\n  - Census of India 2011, District Census Handbook: Virudhunagar\n  - Petroleum and Explosives Safety Organisation (PESO), Sivakasi circle records on licensed fireworks units\n---\n\n# Sattur: Ancient Pandya Saltpetre & Pyrotechnic Haven\n\n**Sattur** (சாத்தூர்) lies at **latitude 9.3667° N, longitude 77.9333° E**, on the north bank of the **Vaippar** river in present-day **Virudhunagar district**, in the dry *mullai* plain of the old Pandya country.\n\n### 1. Setting\n- A town of the **karisal** black-cotton-soil belt, on the historic **Madurai to Tirunelveli trunk road**, roughly between Kovilpatti to the south and Virudhunagar to the north, and about **25 km south-east of Sivakasi**.\n- Rainfall is low and comes mostly with the north-east monsoon; for most of the year the plain is hot, dry and windy. The Vaippar is a seasonal river, dry for much of the year.\n\n### 2. Saltpetre Country\n- The same conditions that make nitre bloom, **cattle-pen earth, kankar-rich black soil and a long dry season**, are found all around Sattur. Village nitre diggers scraped *uvar-mann* and leached it in clay vats before saltpetre making was licensed under colonial rule.\n- The dry air was equally valuable downstream: **powder, paper cases and finished crackers dry quickly and keep well** here, which is why the twentieth-century fireworks industry chose this belt.\n\n### 3. Palaiyams and Powder\n- In the Nayak period the plain around Sattur lay among the **palaiyams** of the south. Chiefs kept powder magazines, and the region was fought over in the Poligar Wars of 1799 to 1801.\n\n### 4. The Modern Fireworks Belt\n- In the twentieth century **Sattur and Sivakasi** became the heart of India's **safety-match and fireworks industry**. Licensed units in the taluk make festival *thooranam* garlands, aerial shells, *mathappu* sparklers and Deepavali crackers for the whole country.\n- The town is also famous for **Sattur karasev** and for the **Irukkangudi Mariamman** temple on the Vaippar nearby, whose festival crowds are greeted with cracker salutes.\n"
  }
]

EDGES = [
  [
    "concept-semi-arid-karisal-black-soil-microbial-nitrification-and-saltpetre-efflorescence",
    "enables_process",
    "technology-alkaline-earth-leaching-potassium-nitrate-crystallization-and-vediyuppu-refining",
    "material_culture",
    "Medieval to Colonial Era",
    "Nitrosomonas and Nitrobacter nitrification in cattle-pen karisal soil yields the uvar-mann nitre earth that is leached for vediyuppu",
    "Partington 1960"
  ],
  [
    "technology-alkaline-earth-leaching-potassium-nitrate-crystallization-and-vediyuppu-refining",
    "utilizes_artifact",
    "artifact-terracotta-leaching-vats-cast-iron-evaporation-koparai-and-conical-cartridge-molds",
    "material_culture",
    "Medieval to Colonial Era",
    "Lixiviation runs through straw-bedded terracotta aarai vats and boiling and salt separation through iron koparai pans",
    "Buchanan 1807"
  ],
  [
    "technology-alkaline-earth-leaching-potassium-nitrate-crystallization-and-vediyuppu-refining",
    "supplies_material",
    "technology-sulfur-sublimation-charcoal-calcination-and-black-powder-pyrotechnic-compounding",
    "material_culture",
    "Medieval to Colonial Era",
    "Refined kalmi-grade vediyuppu is the 75 percent oxidiser of black powder",
    "Khan 2004"
  ],
  [
    "technology-sulfur-sublimation-charcoal-calcination-and-black-powder-pyrotechnic-compounding",
    "produces_artifact",
    "artifact-paper-and-palm-leaf-cased-thooranam-aerial-burst-cylinders-and-mathappu-torches",
    "material_culture",
    "Vijayanagara Era to Modern Era",
    "Meal and grain powder rammed into paper and palm-leaf cases makes olai-vedi, vana-vedi rockets, thooranam and mathappu",
    "Gode 1953"
  ],
  [
    "artifact-terracotta-leaching-vats-cast-iron-evaporation-koparai-and-conical-cartridge-molds",
    "utilized_by",
    "artifact-paper-and-palm-leaf-cased-thooranam-aerial-burst-cylinders-and-mathappu-torches",
    "material_culture",
    "Nayak Era to Modern Era",
    "Conical formers and kuzhal-kol ramming rods shape the cases of rockets and fountains",
    "Sivakasi craft surveys"
  ],
  [
    "concept-potassium-nitrate-stoichiometric-deflagration-rapid-gas-expansion-and-shockwave-acoustics",
    "explains_phenomenon",
    "artifact-paper-and-palm-leaf-cased-thooranam-aerial-burst-cylinders-and-mathappu-torches",
    "material_culture",
    "Medieval to Modern Era",
    "Confined deflagration and case rupture launch the N-wave blast that gives each cracker its report",
    "Kinney and Graham 1985"
  ],
  [
    "artifact-paper-and-palm-leaf-cased-thooranam-aerial-burst-cylinders-and-mathappu-torches",
    "manifested_in",
    "concept-sangam-and-medieval-temple-festival-acoustic-signaling-and-astronomical-pyrotechnic-displays",
    "material_culture",
    "Vijayanagara Era to Modern Era",
    "Thooranam garlands and aerial bursts mark ther departure and Karthigai Deepam on the nakshatra calendar",
    "Gode 1953; Abdur Razzaq 1443"
  ],
  [
    "institution-vedikkara-chelliyar-and-marunthu-kollan-guilds-and-palaiyakkarar-arsenal-wardens",
    "practices_technology",
    "technology-sulfur-sublimation-charcoal-calcination-and-black-powder-pyrotechnic-compounding",
    "material_culture",
    "Nayak Era to Colonial Era",
    "Vedikkarar temple suppliers and marunthu kollan fort smiths ground and corned powder under palaiyakkarar wardens",
    "Sathyanatha Aiyar 1924; Kadhirvel 1977"
  ],
  [
    "institution-vedikkara-chelliyar-and-marunthu-kollan-guilds-and-palaiyakkarar-arsenal-wardens",
    "located_in",
    "place-sattur-ancient-pandya-saltpetre-and-pyrotechnic-haven",
    "material_culture",
    "Nayak Era to Modern Era",
    "The Sattur and Sivakasi plain lay among the southern palaiyams and became the licensed fireworks belt",
    "Pate 1917"
  ],
  [
    "text-siddha-alchemical-yacobu-and-bogar-treatises-and-pandya-epigraphs-on-vediyuppu-and-gunpowder",
    "documents_concept",
    "technology-alkaline-earth-leaching-potassium-nitrate-crystallization-and-vediyuppu-refining",
    "material_culture",
    "Medieval to Colonial Era",
    "Bogar 7000 and Yacobu texts prescribe suddhi purification and chunnam calcination of vediyuppu",
    "Venkatraman 1990"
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
