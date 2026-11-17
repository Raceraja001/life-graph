#!/usr/bin/env python3
"""
Harvester: Batch 60 - Ancient Tamil Palmyra Sap Fermentation, Neera Preservation & Toddy Tapping Agroecology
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
    "slug": "technology-kallu-palmyra-sap-fermentation-wild-yeast-and-lactic-acid-kinetics",
    "file": "technology-kallu-palmyra-sap-fermentation-wild-yeast-and-lactic-acid-kinetics.md",
    "category": "technology",
    "name_en": "Kallu Palmyra Sap Fermentation: Wild Yeast & Lactic Acid Kinetics",
    "name_ta": "பனங்கள் நொதித்தல்: காட்டு ஈஸ்ட் மற்றும் லாக்டிக் அமில இயக்கவியல்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "palai",
    "summary_en": "Kallu fermentation succession in an unlimed pot: sweet Borassus sap (12 to 15 degrees Brix, pH near 7.0) is inoculated by the residual 'mother' film of the previous day's pot, the tapper's knife and visiting insects; within the first 2 to 4 hours the heterofermentative lactic acid bacterium Leuconostoc mesenteroides dominates, converting sucrose to dextran slime (the ropy 'pasai' body of fresh toddy), lactic acid, acetic acid and CO2 and dropping pH to about 4.5; acid-tolerant Saccharomyces cerevisiae and the fission yeast Schizosaccharomyces pombe then take over, reaching 10^7 to 10^8 cells/mL and producing 4 to 6 percent ABV kallu within 12 to 24 hours, a growth-then-production pattern described by Monod substrate kinetics and the Luedeking-Piret product equation; after 36 to 48 hours Acetobacter and Gluconobacter oxidise ethanol to acetic acid and the toddy turns sour (pulikkal).",
    "summary_ta": "பனங்கள் நொதித்தல் வரிசை: சுண்ணாம்பு பூசாத கலயத்தில் இனிய பனஞ்சாறு (12-15 பிரிக்ஸ், pH 7) முந்தைய நாள் கலயத்தின் படலத்தால் விதைக்கப்படுகிறது; முதல் 2-4 மணி நேரத்தில் லியூகோனோஸ்டாக் மெசென்டிராய்டஸ் பாக்டீரியா டெக்ஸ்ட்ரான் பசையும் லாக்டிக் அமிலமும் உருவாக்கி pH-ஐ 4.5 ஆகக் குறைக்கிறது; பின்னர் சாக்கரோமைசஸ் செரிவிசியே மற்றும் பிளவு ஈஸ்ட் ஸ்கிசோசாக்கரோமைசஸ் பாம்பே 12-24 மணி நேரத்தில் 4-6 சதவீத ஆல்கஹால் கள் உருவாக்குகின்றன; 48 மணி நேரத்திற்குப் பின் அசிட்டோபாக்டர் புளிக்கள்ளாக மாற்றுகிறது.",
    "sources": [
      "N. Okafor, Microbiology and Biochemistry of Oil-Palm Wine, Advances in Applied Microbiology 24 (1978)",
      "J. P. Tamang and K. Kailasapathy (eds.), Fermented Foods and Beverages of the World (CRC Press, 2010), chapter on palm wines",
      "Ziadi et al., Microbial diversity of palm sap (lagmi), Annals of Microbiology (2011)",
      "R. Luedeking and E. L. Piret, A kinetic study of the lactic acid fermentation, J. Biochem. Microbiol. Technol. Eng. 1 (1959)"
    ],
    "content": "---\nslug: technology-kallu-palmyra-sap-fermentation-wild-yeast-and-lactic-acid-kinetics\ncategory: technology\nname_en: Kallu Palmyra Sap Fermentation: Wild Yeast & Lactic Acid Kinetics\nname_ta: பனங்கள் நொதித்தல்: காட்டு ஈஸ்ட் மற்றும் லாக்டிக் அமில இயக்கவியல்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: palai\nsummary_en: Kallu fermentation succession in an unlimed pot: sweet Borassus sap (12 to 15 degrees Brix, pH near 7.0) is inoculated by the residual 'mother' film of the previous day's pot, the tapper's knife and visiting insects; within the first 2 to 4 hours the heterofermentative lactic acid bacterium Leuconostoc mesenteroides dominates, converting sucrose to dextran slime (the ropy 'pasai' body of fresh toddy), lactic acid, acetic acid and CO2 and dropping pH to about 4.5; acid-tolerant Saccharomyces cerevisiae and the fission yeast Schizosaccharomyces pombe then take over, reaching 10^7 to 10^8 cells/mL and producing 4 to 6 percent ABV kallu within 12 to 24 hours, a growth-then-production pattern described by Monod substrate kinetics and the Luedeking-Piret product equation; after 36 to 48 hours Acetobacter and Gluconobacter oxidise ethanol to acetic acid and the toddy turns sour (pulikkal).\nsummary_ta: பனங்கள் நொதித்தல் வரிசை: சுண்ணாம்பு பூசாத கலயத்தில் இனிய பனஞ்சாறு (12-15 பிரிக்ஸ், pH 7) முந்தைய நாள் கலயத்தின் படலத்தால் விதைக்கப்படுகிறது; முதல் 2-4 மணி நேரத்தில் லியூகோனோஸ்டாக் மெசென்டிராய்டஸ் பாக்டீரியா டெக்ஸ்ட்ரான் பசையும் லாக்டிக் அமிலமும் உருவாக்கி pH-ஐ 4.5 ஆகக் குறைக்கிறது; பின்னர் சாக்கரோமைசஸ் செரிவிசியே மற்றும் பிளவு ஈஸ்ட் ஸ்கிசோசாக்கரோமைசஸ் பாம்பே 12-24 மணி நேரத்தில் 4-6 சதவீத ஆல்கஹால் கள் உருவாக்குகின்றன; 48 மணி நேரத்திற்குப் பின் அசிட்டோபாக்டர் புளிக்கள்ளாக மாற்றுகிறது.\nsources:\n  - N. Okafor, Microbiology and Biochemistry of Oil-Palm Wine, Advances in Applied Microbiology 24 (1978)\n  - J. P. Tamang and K. Kailasapathy (eds.), Fermented Foods and Beverages of the World (CRC Press, 2010), chapter on palm wines\n  - Ziadi et al., Microbial diversity of palm sap (lagmi), Annals of Microbiology (2011)\n  - R. Luedeking and E. L. Piret, A kinetic study of the lactic acid fermentation, J. Biochem. Microbiol. Technol. Eng. 1 (1959)\n---\n\n# Kallu Palmyra Sap Fermentation: Wild Yeast & Lactic Acid Kinetics\n\n*Kallu* (கள், Sangam *kaḷ*) is the spontaneously fermented sap of the palmyra palm (*Borassus flabellifer*). No starter is ever bought: the inoculum is the film left in yesterday's pot, the tapper's knife, the bruised spadix surface, and the bees, ants and wasps that visit the dripping wound. The result is a mixed, sequential fermentation that is fast, self-acidifying and short-lived.\n\n### 1. The Substrate\n- Fresh sap collected in a clean, unlimed pot carries **12 to 15 degrees Brix**, almost all of it **sucrose** (roughly 10 to 14 g per 100 mL), with traces of glucose and fructose, about 0.2 to 0.4 percent protein, potassium-rich minerals, ascorbic acid and B vitamins.\n- Initial **pH is close to 7.0** and sap temperature in the Pandya hot season is 28 to 34 °C, ideal for mesophilic microbes.\n- The sap is a complete medium; the main brake on fermentation is the time it spends in the pot on the tree (usually 12 hours, overnight or over the day).\n\n### 2. Phase I: Lactic Acid Bacteria (0 to 4 hours)\n- **Leuconostoc mesenteroides**, a heterofermentative lactic acid bacterium, grows first because it tolerates neutral pH and high sucrose.\n- Its extracellular **dextransucrase** polymerises the glucose moiety of sucrose into **dextran** (alpha-1,6 glucan), releasing fructose. Dextran gives fresh toddy its characteristic slightly ropy, viscous body and opalescent white turbidity.\n- Heterolactic metabolism (phosphoketolase pathway) yields **lactic acid, acetic acid, ethanol and CO2**. pH falls from 7.0 to about **4.5** within a few hours, which suppresses Gram-negative spoilage bacteria and prepares the medium for yeast.\n- *Lactobacillus plantarum* and *Lactobacillus fermentum* follow as pH drops further. The bacterium *Zymomonas mobilis* is a minor ethanol producer in some palmyra saps.\n\n### 3. Phase II: Wild Yeasts (4 to 24 hours)\n- Acid-tolerant **Saccharomyces cerevisiae** becomes dominant, joined by the fission yeast **Schizosaccharomyces pombe**, which divides by medial septation rather than budding and tolerates the higher osmotic and acid stress of concentrated morning sap. *Candida*, *Pichia* and *Kloeckera* species appear in smaller numbers.\n- Yeast counts climb from about 10^4 to **10^7 to 10^8 cells per mL**.\n- Invertase hydrolyses sucrose to glucose and fructose; glycolysis then drives **C6H12O6 -> 2 C2H5OH + 2 CO2**. Vigorous CO2 release produces the foam cap on a full pot.\n- Ethanol reaches **4 to 6 percent ABV within 12 to 24 hours**. Tamil drinkers distinguish morning *kallu* (lighter, sweeter, *inippu-kallu*) from evening toddy that has fermented through the hot day.\n\n### 4. Kinetic Description\n- Biomass growth follows **Monod kinetics**: mu = mu_max * S / (K_s + S), with S the residual sugar.\n- Ethanol formation follows the **Luedeking-Piret** relation, dP/dt = alpha * dX/dt + beta * X, combining a growth-associated term (alpha) and a non-growth-associated term (beta). In palm wine both terms matter: ethanol keeps rising after yeast numbers plateau.\n- Lactic acid formation during Phase I is likewise mostly growth-associated.\n- Temperature roughly doubles rates for every 10 °C rise up to about 35 °C, which is why hot-season toddy is strong by noon.\n\n### 5. Phase III: Souring (36 to 48 hours and beyond)\n- Once sugar is exhausted, oxygen entering the open pot lets **Acetobacter** and **Gluconobacter** oxidise ethanol to **acetic acid**. pH falls toward 3.5 and the drink becomes *puli-kallu* (sour toddy), eventually palm vinegar.\n- For this reason toddy has always been a same-day, local commodity; it cannot travel far, which shaped both village drinking shops and excise policy.\n\n### 6. Tapper's Control Levers\n- Pot hygiene: a smoked or scalded pot slows Phase I; a pot rinsed only with old toddy speeds it.\n- Collection interval: twice-daily collection gives sweeter toddy; a single 24-hour pot gives stronger toddy.\n- Lime: a coating of slaked lime blocks all three phases and keeps the sap sweet (see the neera preservation dossier).\n"
  },
  {
    "slug": "technology-slaked-lime-pot-coating-pathaneer-neera-preservation-and-panai-vellam-boiling",
    "file": "technology-slaked-lime-pot-coating-pathaneer-neera-preservation-and-panai-vellam-boiling.md",
    "category": "technology",
    "name_en": "Slaked-Lime Pot Coating, Pathaneer Neera Preservation & Panai-Vellam Boiling",
    "name_ta": "சுண்ணாம்புக் கலயப் பூச்சு, பதநீர் பாதுகாப்பு மற்றும் பனைவெல்லக் காய்ச்சல்",
    "era": "Sangam Era to Modern Era",
    "year_start": -200,
    "year_end": 2026,
    "thinai": "palai",
    "summary_en": "Pathaneer (neera) route: the inside of the collecting kalayam is smeared with a slurry of slaked lime chunam, Ca(OH)2, a saturated solution of which has pH about 12.4, so the sap that drips in overnight stays at pH 8.0 or above, a range in which Leuconostoc and Saccharomyces cannot grow and invertase is inactive, so sucrose stays un-inverted; the sweet, slightly turbid neera is decanted from the white calcium phosphate and protein sediment and boiled the same morning in wide shallow copper or iron kopparai pans over palmyra-frond and husk fires, scum is skimmed, a few drops of castor or gingelly oil break the froth, and at a strike point near 118 to 120 degrees Celsius (about 85 to 90 degrees Brix) the syrup is stirred and poured into coconut-shell or palm-leaf moulds to set as dark unrefined panai-karuppatti (panai-vellam), roughly 1 kg jaggery from 7 to 8 litres of neera.",
    "summary_ta": "பதநீர் முறை: கலயத்தின் உட்புறம் நீற்றுச் சுண்ணாம்பு (Ca(OH)2) பூசப்படுவதால் இரவு முழுவதும் சொட்டும் சாறு pH 8-க்கு மேல் காரத்தன்மையுடன் இருந்து நொதிக்காமல் இனிப்பாகவே இருக்கிறது; வடித்த பதநீரை அன்றே அகன்ற செம்பு அல்லது இரும்புக் கொப்பரைகளில் காய்ச்சி, நுரை நீக்கி, ஆமணக்கு எண்ணெய் சில துளிகள் இட்டு, சுமார் 118-120 °C பதத்தில் சிரட்டை அச்சுகளில் ஊற்றி பனங்கருப்பட்டி (பனைவெல்லம்) ஆக்குதல்.",
    "sources": [
      "Khadi and Village Industries Commission, Palmgur Industry: Technical Manual (Bombay, various editions)",
      "J. Morton, Borassus flabellifer, Economic Botany 42 (1988)",
      "Tamil Nadu Palm Products Development Board, field notes on padaneer and karuppatti"
    ],
    "content": "---\nslug: technology-slaked-lime-pot-coating-pathaneer-neera-preservation-and-panai-vellam-boiling\ncategory: technology\nname_en: Slaked-Lime Pot Coating, Pathaneer Neera Preservation & Panai-Vellam Boiling\nname_ta: சுண்ணாம்புக் கலயப் பூச்சு, பதநீர் பாதுகாப்பு மற்றும் பனைவெல்லக் காய்ச்சல்\nera: Sangam Era to Modern Era\nyear_start: -200\nyear_end: 2026\nthinai: palai\nsummary_en: Pathaneer (neera) route: the inside of the collecting kalayam is smeared with a slurry of slaked lime chunam, Ca(OH)2, a saturated solution of which has pH about 12.4, so the sap that drips in overnight stays at pH 8.0 or above, a range in which Leuconostoc and Saccharomyces cannot grow and invertase is inactive, so sucrose stays un-inverted; the sweet, slightly turbid neera is decanted from the white calcium phosphate and protein sediment and boiled the same morning in wide shallow copper or iron kopparai pans over palmyra-frond and husk fires, scum is skimmed, a few drops of castor or gingelly oil break the froth, and at a strike point near 118 to 120 degrees Celsius (about 85 to 90 degrees Brix) the syrup is stirred and poured into coconut-shell or palm-leaf moulds to set as dark unrefined panai-karuppatti (panai-vellam), roughly 1 kg jaggery from 7 to 8 litres of neera.\nsummary_ta: பதநீர் முறை: கலயத்தின் உட்புறம் நீற்றுச் சுண்ணாம்பு (Ca(OH)2) பூசப்படுவதால் இரவு முழுவதும் சொட்டும் சாறு pH 8-க்கு மேல் காரத்தன்மையுடன் இருந்து நொதிக்காமல் இனிப்பாகவே இருக்கிறது; வடித்த பதநீரை அன்றே அகன்ற செம்பு அல்லது இரும்புக் கொப்பரைகளில் காய்ச்சி, நுரை நீக்கி, ஆமணக்கு எண்ணெய் சில துளிகள் இட்டு, சுமார் 118-120 °C பதத்தில் சிரட்டை அச்சுகளில் ஊற்றி பனங்கருப்பட்டி (பனைவெல்லம்) ஆக்குதல்.\nsources:\n  - Khadi and Village Industries Commission, Palmgur Industry: Technical Manual (Bombay, various editions)\n  - J. Morton, Borassus flabellifer, Economic Botany 42 (1988)\n  - Tamil Nadu Palm Products Development Board, field notes on padaneer and karuppatti\n---\n\n# Slaked-Lime Pot Coating, Pathaneer Neera Preservation & Panai-Vellam Boiling\n\nThe same palmyra spadix can yield either intoxicating *kallu* or sweet *pathaneer* (பதநீர், \"preserved water\"; Kerala and Hindi *neera*). The only difference is a thin white coat of lime on the inside of the pot.\n\n### 1. Lime Coating of the Kalayam\n- The tapper keeps a small gourd or tin of **slaked lime** (*chunnāmbu*, Ca(OH)2), usually shell lime from coastal kilns or limestone lime from inland burners.\n- Before the pot is tied under a freshly sliced spadix, he swirls a thin **lime slurry** around its inner wall, or drops a lump of wet lime into it. The quantity is small, typically a few grams per pot.\n- A saturated Ca(OH)2 solution has **pH about 12.4**; diluted by the incoming sap, the pot settles at **pH 8.0 to 9.0**.\n\n### 2. Why Lime Stops Fermentation\n- **Microbial arrest**: *Leuconostoc*, *Lactobacillus* and *Saccharomyces* all require acidic to neutral conditions. Above pH 8 their growth is negligible and the sap's own acidification cannot start.\n- **Enzyme arrest**: yeast and plant invertases have optima near pH 4.5 to 5.5 and are largely inactive in alkaline sap, so **sucrose is not inverted** to glucose and fructose. This matters for jaggery: invert sugar is hygroscopic and blocks crystallisation.\n- **Clarification**: Ca2+ precipitates phosphate and denatures sap proteins, forming a white sediment. Calcium also binds some phenolics, keeping the neera pale.\n- The trade-off is a slightly alkaline, faintly limey taste. Too much lime gives a bitter, dark jaggery; too little and the sap starts to sour by dawn.\n\n### 3. Collection and Decanting\n- Limed pots are lowered at dawn. The tapper pours the sap through a cloth or palm-fibre strainer into a larger pot, leaving the lime sediment behind.\n- Neera must be boiled within a few hours. Even in limed sap a slow fermentation begins once pH drifts below 7.\n\n### 4. Open-Pan Boiling to Panai-Vellam\n- The boiling shed (*kottagai*) has a mud-brick furnace with a long flue. Fuel is the palm's own waste: dry fronds, leaf stalks, husk and spathes.\n- Neera is boiled in a wide, shallow **copper or iron *kopparai*** (cauldron). Copper heats evenly and was prized in older households; iron is now standard.\n- **Scum skimming**: coagulated protein and lime flocs rise and are removed with a perforated ladle.\n- **Anti-foaming**: a few drops of **castor or gingelly oil** collapse the boiling foam.\n- Concentration proceeds from about 13 to **85 to 90 degrees Brix**. The **strike point**, about **118 to 120 °C**, is judged by dropping syrup into cold water: it must form a firm, brittle thread or ball.\n- The syrup is then stirred off the fire to seed crystallisation and poured into **coconut-shell halves (*chirattai*)**, palm-leaf cones or terracotta moulds.\n\n### 5. Product\n- *Panai-karuppatti* or *panai-vellam*: dark brown, unrefined, non-centrifugal palm sugar, roughly 1 kg from 7 to 8 litres of neera.\n- It keeps the minerals of the sap and is used in sweets, medicine (*siddha* preparations) and the lime mortars of temple builders.\n- Very slow cooling of a heavier syrup in pots gives the rock crystals of *panang-kalkandu*.\n"
  },
  {
    "slug": "concept-inflorescence-bruising-osmotic-pressure-and-sap-exudation-biochemistry",
    "file": "concept-inflorescence-bruising-osmotic-pressure-and-sap-exudation-biochemistry.md",
    "category": "concept",
    "name_en": "Inflorescence Bruising, Osmotic Pressure & Sap Exudation Biochemistry",
    "name_ta": "பாளை நசுக்குதல், சவ்வூடு அழுத்தம் மற்றும் சாறு கசிவு உயிர்வேதியியல்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "palai",
    "summary_en": "Why a bruised palmyra spadix bleeds sap: Borassus flabellifer is dioecious, and the tapper squeezes the male rachillae or the young female spadix between wooden tongs for three to seven days, mechanically crushing parenchyma and triggering a wound response that diverts phloem sucrose to the inflorescence sink; after the tip is cut, Munch pressure-flow drives sieve-tube contents out under a turgor of roughly 0.5 to 1.0 MPa generated by osmotic loading of 0.3 to 0.4 molar sucrose (van 't Hoff pressure pi = iMRT); the wound would seal within hours by P-protein plugging and callose (beta-1,3 glucan) deposition on sieve plates, so the tapper shaves a 1 to 2 mm slice from the cut face twice a day to reopen the sieve tubes, sustaining 2 to 6 litres a day for months.",
    "summary_ta": "பனம்பாளை நசுக்கப்படுவதன் உயிரியல்: ஆண் பாளையின் விரல்களையும் இளம் பெண் பாளையையும் மரக் குறடுகளால் மூன்று முதல் ஏழு நாட்கள் நசுக்குவதால் காயப் பதில் தூண்டப்பட்டு புளோயம் சுக்ரோஸ் பாளைக்குத் திருப்பப்படுகிறது; வெட்டிய முனையிலிருந்து மன்ச் அழுத்த ஓட்டம் 0.5-1.0 MPa சவ்வூடு அழுத்தத்தில் சாற்றை வெளித்தள்ளுகிறது; கேலோஸ் அடைப்பைத் தடுக்க நாளுக்கு இருமுறை 1-2 மி.மீ. சீவுதல்.",
    "sources": [
      "E. Münch, Die Stoffbewegungen in der Pflanze (Jena, 1930)",
      "P. B. Tomlinson, The Structural Biology of Palms (Oxford, 1990)",
      "A. J. E. van Bel, The phloem, a miracle of ingenuity, Plant, Cell and Environment 26 (2003)",
      "C. R. Davis and D. V. Johnson, Palm sap tapping systems, Principes 31 (1987)"
    ],
    "content": "---\nslug: concept-inflorescence-bruising-osmotic-pressure-and-sap-exudation-biochemistry\ncategory: concept\nname_en: Inflorescence Bruising, Osmotic Pressure & Sap Exudation Biochemistry\nname_ta: பாளை நசுக்குதல், சவ்வூடு அழுத்தம் மற்றும் சாறு கசிவு உயிர்வேதியியல்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: palai\nsummary_en: Why a bruised palmyra spadix bleeds sap: Borassus flabellifer is dioecious, and the tapper squeezes the male rachillae or the young female spadix between wooden tongs for three to seven days, mechanically crushing parenchyma and triggering a wound response that diverts phloem sucrose to the inflorescence sink; after the tip is cut, Munch pressure-flow drives sieve-tube contents out under a turgor of roughly 0.5 to 1.0 MPa generated by osmotic loading of 0.3 to 0.4 molar sucrose (van 't Hoff pressure pi = iMRT); the wound would seal within hours by P-protein plugging and callose (beta-1,3 glucan) deposition on sieve plates, so the tapper shaves a 1 to 2 mm slice from the cut face twice a day to reopen the sieve tubes, sustaining 2 to 6 litres a day for months.\nsummary_ta: பனம்பாளை நசுக்கப்படுவதன் உயிரியல்: ஆண் பாளையின் விரல்களையும் இளம் பெண் பாளையையும் மரக் குறடுகளால் மூன்று முதல் ஏழு நாட்கள் நசுக்குவதால் காயப் பதில் தூண்டப்பட்டு புளோயம் சுக்ரோஸ் பாளைக்குத் திருப்பப்படுகிறது; வெட்டிய முனையிலிருந்து மன்ச் அழுத்த ஓட்டம் 0.5-1.0 MPa சவ்வூடு அழுத்தத்தில் சாற்றை வெளித்தள்ளுகிறது; கேலோஸ் அடைப்பைத் தடுக்க நாளுக்கு இருமுறை 1-2 மி.மீ. சீவுதல்.\nsources:\n  - E. Münch, Die Stoffbewegungen in der Pflanze (Jena, 1930)\n  - P. B. Tomlinson, The Structural Biology of Palms (Oxford, 1990)\n  - A. J. E. van Bel, The phloem, a miracle of ingenuity, Plant, Cell and Environment 26 (2003)\n  - C. R. Davis and D. V. Johnson, Palm sap tapping systems, Principes 31 (1987)\n---\n\n# Inflorescence Bruising, Osmotic Pressure & Sap Exudation Biochemistry\n\nPalm tapping looks like a craft trick, but every step corresponds to a piece of plant physiology: wound signalling, sink strength, osmotic pressure and the sealing machinery of the phloem.\n\n### 1. The Organ Being Tapped\n- *Borassus flabellifer* is **dioecious**. Male trees bear branched spadices with finger-like **rachillae** (Tamil *pāḷai* fingers, \"catkins\"); female trees bear spadices that would develop into the large fruit clusters.\n- Tamil tappers work both: male rachillae are bruised and sliced individually; on female trees the young spadix is tapped before the fruits set.\n- The inflorescence is a powerful **sink**: during flowering, the palm moves large amounts of sucrose to it through the phloem.\n\n### 2. Bruising (Thattal / Nasukkal)\n- For **three to seven days** the tapper squeezes the spadix between flat **wooden tongs**, working up and down its length, and taps it lightly.\n- Mechanical crushing ruptures parenchyma and partially damages vascular tissue. This is thought to trigger **jasmonate and ethylene wound signalling**, raise local invertase and sucrose-transporter activity, and stop flower development, so the sink keeps receiving sugar but no longer uses it.\n- A spadix that is not bruised gives little or erratic flow when cut: experienced tappers judge readiness by the change in texture and by ants gathering at the bruised zone.\n\n### 3. Exudation Physics\n- After bruising, the tip is sliced off and the spadix is bent into the pot.\n- **Münch pressure-flow**: sucrose is actively loaded into sieve tubes at the source, water follows osmotically from the xylem, and the resulting hydrostatic pressure pushes sap toward sinks. A cut sieve tube is an open outlet for this pressure.\n- Sap sucrose of **0.3 to 0.4 M** gives, by the **van 't Hoff relation** pi = iMRT, an osmotic potential of about **0.8 to 1.0 MPa** at 30 °C; measured phloem turgor in plants is typically **0.5 to 1.5 MPa**. This is the pressure that fills a palmyra pot.\n- Root pressure and stem water storage buffer the flow; yield is highest at night and early morning when transpiration is low.\n\n### 4. Wound Sealing and Re-slicing\n- Plants defend sieve tubes against leakage in two stages: fast plugging by **P-proteins** (phloem proteins) within seconds to minutes, and slower deposition of **callose** (beta-1,3 glucan) on the sieve plates within hours.\n- Without intervention the cut spadix would stop flowing within a day. The tapper therefore shaves a **1 to 2 mm slice** from the cut surface **twice a day**, removing the callose-sealed layer and reopening fresh sieve tubes.\n- A spadix is consumed by this daily shaving over weeks; the tapper then moves to the next spadix, sustaining one tree for a **season of four to six months**.\n\n### 5. Yield and Composition\n- A good palmyra gives **2 to 6 litres per day**, occasionally more, with sucrose of 10 to 15 percent.\n- Excessive cutting or tapping too many spadices weakens the palm; the customary rest years observed by tapper families are a practical response to carbohydrate depletion.\n"
  },
  {
    "slug": "concept-sangam-chieftain-feasting-warrior-morale-and-toddy-hospitality-aesthetics",
    "file": "concept-sangam-chieftain-feasting-warrior-morale-and-toddy-hospitality-aesthetics.md",
    "category": "concept",
    "name_en": "Sangam Chieftain Feasting, Warrior Morale & Toddy Hospitality Aesthetics",
    "name_ta": "சங்க காலத் தலைவர் விருந்து, வீரர் ஊக்கம் மற்றும் கள் விருந்தோம்பல் அழகியல்",
    "era": "Sangam Era",
    "year_start": -300,
    "year_end": 300,
    "thinai": "kurinji",
    "summary_en": "Sangam toddy as political gift: in Purananuru 235 Avvaiyar mourns the chieftain Atiyaman Neduman Anji of Takadur, recalling that if he got a little toddy he gave it to her, and if he got much he drank it with her while she sang ('siriya kal perine emakku iyum manne'); the vallal ideal made sharing kal, strained clear theral and honey-sweet naravu with panar minstrels, viraliyar dancers and maravar warriors a measure of a chief's greatness; toddy poured before a cattle raid (vetci) or after victory, together with roasted meat and the drum, renewed the bond of loyalty, and in the puram grammar of Tolkappiyam the distribution of kal belongs to the rituals of war and of praise (padan).",
    "summary_ta": "சங்ககாலக் கள் அரசியல் கொடை: புறநானூறு 235-இல் ஔவையார் தகடூர் அதியமான் நெடுமான் அஞ்சியைப் புலம்பி, 'சிறிய கள் பெறினே எமக்கு ஈயும் மன்னே, பெரிய கள் பெறினே யாம் பாடத் தான் மகிழ்ந்து உண்ணும் மன்னே' என்கிறார்; கள், தேறல், நறவு ஆகியவற்றைப் பாணர், விறலியர், மறவருடன் பகிர்வது வள்ளல் பண்பின் அளவுகோல்; வெட்சி நிரைகவர்தலுக்கு முன்னும் வெற்றிக்குப் பின்னும் கள் வழங்குதல் விசுவாசத்தைப் புதுப்பித்தது.",
    "sources": [
      "Purananuru 235 (Avvaiyar on Atiyaman Neduman Anji), ed. U. V. Swaminatha Iyer (1894)",
      "G. L. Hart and H. Heifetz, The Four Hundred Songs of War and Wisdom (Columbia, 1999)",
      "Tolkappiyam, Porulatikaram, Purattinaiyiyal (vetci and padan turai)",
      "K. Kailasapathy, Tamil Heroic Poetry (Oxford, 1968)"
    ],
    "content": "---\nslug: concept-sangam-chieftain-feasting-warrior-morale-and-toddy-hospitality-aesthetics\ncategory: concept\nname_en: Sangam Chieftain Feasting, Warrior Morale & Toddy Hospitality Aesthetics\nname_ta: சங்க காலத் தலைவர் விருந்து, வீரர் ஊக்கம் மற்றும் கள் விருந்தோம்பல் அழகியல்\nera: Sangam Era\nyear_start: -300\nyear_end: 300\nthinai: kurinji\nsummary_en: Sangam toddy as political gift: in Purananuru 235 Avvaiyar mourns the chieftain Atiyaman Neduman Anji of Takadur, recalling that if he got a little toddy he gave it to her, and if he got much he drank it with her while she sang ('siriya kal perine emakku iyum manne'); the vallal ideal made sharing kal, strained clear theral and honey-sweet naravu with panar minstrels, viraliyar dancers and maravar warriors a measure of a chief's greatness; toddy poured before a cattle raid (vetci) or after victory, together with roasted meat and the drum, renewed the bond of loyalty, and in the puram grammar of Tolkappiyam the distribution of kal belongs to the rituals of war and of praise (padan).\nsummary_ta: சங்ககாலக் கள் அரசியல் கொடை: புறநானூறு 235-இல் ஔவையார் தகடூர் அதியமான் நெடுமான் அஞ்சியைப் புலம்பி, 'சிறிய கள் பெறினே எமக்கு ஈயும் மன்னே, பெரிய கள் பெறினே யாம் பாடத் தான் மகிழ்ந்து உண்ணும் மன்னே' என்கிறார்; கள், தேறல், நறவு ஆகியவற்றைப் பாணர், விறலியர், மறவருடன் பகிர்வது வள்ளல் பண்பின் அளவுகோல்; வெட்சி நிரைகவர்தலுக்கு முன்னும் வெற்றிக்குப் பின்னும் கள் வழங்குதல் விசுவாசத்தைப் புதுப்பித்தது.\nsources:\n  - Purananuru 235 (Avvaiyar on Atiyaman Neduman Anji), ed. U. V. Swaminatha Iyer (1894)\n  - G. L. Hart and H. Heifetz, The Four Hundred Songs of War and Wisdom (Columbia, 1999)\n  - Tolkappiyam, Porulatikaram, Purattinaiyiyal (vetci and padan turai)\n  - K. Kailasapathy, Tamil Heroic Poetry (Oxford, 1968)\n---\n\n# Sangam Chieftain Feasting, Warrior Morale & Toddy Hospitality Aesthetics\n\nIn the heroic (*puram*) poetry of the Sangam age, toddy is never just a drink. It is a medium of gift, rank and loyalty between the chieftain (*kō*, *vēntan*, *vaḷḷal*), the bards who keep his name alive and the warriors who die for him.\n\n### 1. The Vocabulary of Toddy\n- **Kaḷ** (கள்): the general word for palm or other fermented liquor.\n- **Tēṟal** (தேறல்): clarified, strained toddy, the \"settled\" clear liquor poured off the lees; compounds such as *tēn-tēṟal* (honey-clear toddy, the \"thentheyral\" of later retellings) praise its sweetness.\n- **Naṟavu** (நறவு): fragrant, sweet liquor, sometimes honey-based, often used of the finest drink at a chief's table.\n- Poets also speak of toddy aged in buried jars, toddy strained through cloth, and toddy cooled in new pots.\n\n### 2. Purananuru 235: Avvaiyar and Atiyaman\n- The best-known toddy verse in Tamil is Avvaiyar's elegy for **Atiyaman Neduman Añci**, chief of Takadur (Dharmapuri).\n- She remembers: *\"If he got a little toddy, he gave it to us; if he got much, he drank it gladly while we sang\"* (*ciṟiya kaḷ peṟiṉē emakku īyum maṉṉē; periya kaḷ peṟiṉē yām pāṭa tāṉ makiḻntu uṇṇum maṉṉē*).\n- The poem goes on to recall him sharing rice and meat, placing his fragrant hand on her head, and finally dying by a spear, after which \"there are no more singers, nor anyone to give to singers\".\n- The verse shows the moral economy: the chief's measure is not how much toddy he owns, but how freely he shares it, especially when it is scarce.\n\n### 3. Warrior Morale\n- In the *vetci* (cattle-raid) and *karanthai* (cattle-recovery) themes, warriors are feasted with toddy and meat before setting out, and the drum (*paṟai*) calls them.\n- After victory, the plunder and the toddy are distributed in the camp. Poems describe warriors' faces flushed with toddy, and chiefs pouring it with their own hands.\n- Memorial stones (*naṭukal*) for fallen heroes were honoured with offerings of toddy, peacock feathers and a garland, linking drink to the cult of the hero.\n\n### 4. Hospitality Aesthetics\n- The *āṟṟuppaṭai* (\"guide\") poems send a poor bard to a generous patron: the promise is always of a feast with **clear toddy, roasted meat and rice** and a gift of elephants, chariots or gold.\n- The *pāṇar* (minstrels), *viṟaliyar* (female dancers) and *porunar* (war-bards) are the main recipients. Their poverty before the gift and their intoxicated, well-fed state after it form a standard dramatic contrast.\n- The aesthetic is one of abundance shown through sharing: the toddy never runs out, the cups are refilled, the guest forgets hardship.\n\n### 5. Later Moral Reversal\n- Post-Sangam ethical literature, notably the *Tirukkural* chapter on abstaining from liquor (*kaḷ uṇṇāmai*, couplets 921 to 930), condemns drinking. The contrast shows how the heroic ethic of shared toddy gave way to Jain and Buddhist-influenced moral codes.\n"
  },
  {
    "slug": "concept-palmyra-agroecology-drought-resilience-and-arid-zone-groundwater-hydrology",
    "file": "concept-palmyra-agroecology-drought-resilience-and-arid-zone-groundwater-hydrology.md",
    "category": "concept",
    "name_en": "Palmyra Agroecology, Drought Resilience & Arid-Zone Groundwater Hydrology",
    "name_ta": "பனை வேளாண் சூழலியல், வறட்சித் தாங்குதிறன் மற்றும் வறண்ட நில நிலத்தடி நீரியல்",
    "era": "Prehistoric to Modern Era",
    "year_start": -1000,
    "year_end": 2026,
    "thinai": "palai",
    "summary_en": "Palmyra as a zero-input dryland keystone: Borassus flabellifer has no true taproot but, like all palms, a dense column of adventitious roots that can descend 10 metres or more through loose red teri sand dunes and coastal sands to reach the thin freshwater lens floating on denser seawater, whose depth below sea level follows the Ghyben-Herzberg ratio of about 40 times the water-table height above sea level; with thick waxy fan leaves, sunken stomata and a fibrous trunk that stores water, the palm survives 500 to 800 mm rainfall and multi-year droughts, stabilises dunes against wind erosion, shelters bunds as a living fence, and gives sap, fruit, fibre, leaf and timber without irrigation, fertiliser or replanting for 80 to 100 years.",
    "summary_ta": "பனை ஒரு உள்ளீடு இல்லா வறண்ட நில அடிப்படை மரம்: பனைக்கு உண்மையான ஆணிவேர் இல்லை; ஆனால் அடர்ந்த வேற்றிட வேர்கள் தேரி செம்மணல் குன்றுகளில் 10 மீட்டருக்கு மேல் இறங்கி கடல்நீர் மேல் மிதக்கும் நன்னீர் வில்லையை அடைகின்றன (கைபன்-ஹெர்ஸ்பெர்க் விகிதம் சுமார் 40); மெழுகுப் பூச்சு ஓலைகள், நார்த் தண்டு ஆகியவற்றால் 500-800 மி.மீ. மழையிலும் நீடித்து, மணல் அரிப்பைத் தடுத்து, நீர்ப்பாசனமின்றி 80-100 ஆண்டுகள் பயன் தருகிறது.",
    "sources": [
      "W. Badon Ghyben (1888) and A. Herzberg (1901), freshwater-saltwater interface relation",
      "J. Morton, Notes on distribution, propagation and products of Borassus palms, Economic Botany 42 (1988)",
      "Central Ground Water Board, District Groundwater Brochures, Ramanathapuram and Thoothukudi",
      "T. A. Davis and D. V. Johnson, Current utilization and further development of the palmyra palm in Tamil Nadu, Principes 31 (1987)"
    ],
    "content": "---\nslug: concept-palmyra-agroecology-drought-resilience-and-arid-zone-groundwater-hydrology\ncategory: concept\nname_en: Palmyra Agroecology, Drought Resilience & Arid-Zone Groundwater Hydrology\nname_ta: பனை வேளாண் சூழலியல், வறட்சித் தாங்குதிறன் மற்றும் வறண்ட நில நிலத்தடி நீரியல்\nera: Prehistoric to Modern Era\nyear_start: -1000\nyear_end: 2026\nthinai: palai\nsummary_en: Palmyra as a zero-input dryland keystone: Borassus flabellifer has no true taproot but, like all palms, a dense column of adventitious roots that can descend 10 metres or more through loose red teri sand dunes and coastal sands to reach the thin freshwater lens floating on denser seawater, whose depth below sea level follows the Ghyben-Herzberg ratio of about 40 times the water-table height above sea level; with thick waxy fan leaves, sunken stomata and a fibrous trunk that stores water, the palm survives 500 to 800 mm rainfall and multi-year droughts, stabilises dunes against wind erosion, shelters bunds as a living fence, and gives sap, fruit, fibre, leaf and timber without irrigation, fertiliser or replanting for 80 to 100 years.\nsummary_ta: பனை ஒரு உள்ளீடு இல்லா வறண்ட நில அடிப்படை மரம்: பனைக்கு உண்மையான ஆணிவேர் இல்லை; ஆனால் அடர்ந்த வேற்றிட வேர்கள் தேரி செம்மணல் குன்றுகளில் 10 மீட்டருக்கு மேல் இறங்கி கடல்நீர் மேல் மிதக்கும் நன்னீர் வில்லையை அடைகின்றன (கைபன்-ஹெர்ஸ்பெர்க் விகிதம் சுமார் 40); மெழுகுப் பூச்சு ஓலைகள், நார்த் தண்டு ஆகியவற்றால் 500-800 மி.மீ. மழையிலும் நீடித்து, மணல் அரிப்பைத் தடுத்து, நீர்ப்பாசனமின்றி 80-100 ஆண்டுகள் பயன் தருகிறது.\nsources:\n  - W. Badon Ghyben (1888) and A. Herzberg (1901), freshwater-saltwater interface relation\n  - J. Morton, Notes on distribution, propagation and products of Borassus palms, Economic Botany 42 (1988)\n  - Central Ground Water Board, District Groundwater Brochures, Ramanathapuram and Thoothukudi\n  - T. A. Davis and D. V. Johnson, Current utilization and further development of the palmyra palm in Tamil Nadu, Principes 31 (1987)\n---\n\n# Palmyra Agroecology, Drought Resilience & Arid-Zone Groundwater Hydrology\n\nThe palmyra (*panai*, பனை) is the state tree of Tamil Nadu and the defining plant of the dry southern coast: Ramanathapuram, Thoothukudi and Tirunelveli. It thrives where rice and coconut fail.\n\n### 1. Root Architecture\n- As a monocot, *Borassus* has **no true taproot**. Its root system is a dense mass of **adventitious roots** emerging from the base of the stem; it is often described locally as a taproot because the bundle grows straight down.\n- In loose sand the roots can descend **10 metres or more**, besides spreading laterally. This lets the palm draw on deep, stable water when surface layers are bone-dry.\n- The seedling invests first in a long underground \"sinker\" (the germinating cotyledonary petiole), which buries the growing point deep in the soil before any leaf emerges. This protects young palms from drought, fire and grazing.\n\n### 2. Teri Sands and the Freshwater Lens\n- The **teri** (தேரி) are red sand dunes of the Thoothukudi and Tirunelveli coast, iron-oxide-stained, highly permeable and almost without humus. Coastal white sands extend north to Ramanathapuram.\n- Rain soaks into these sands quickly and accumulates as a **freshwater lens** floating on denser seawater.\n- By the **Ghyben-Herzberg relation**, the fresh-saline interface lies about **40 times** as far below sea level as the water table stands above it (from the density contrast of 1.000 vs 1.025). A water table just 0.5 m above sea level implies roughly 20 m of fresh water.\n- Overpumping lowers the table and raises the saline wedge sharply; palms, which take water slowly and steadily, do not provoke this collapse.\n\n### 3. Drought Physiology\n- Fan leaves have a thick cuticle and wax layer, and stomata are concentrated and protected; the palm reduces leaf area in drought by shedding older leaves.\n- The fibrous trunk stores water and carbohydrate, buffering sap production through dry months.\n- The palm grows in **500 to 800 mm** annual rainfall zones dominated by the northeast monsoon, and survives multi-year failures that kill annual crops.\n\n### 4. Agroecological Functions\n- **Dune stabilisation and windbreak**: rows of palms reduce wind erosion and sand movement on the teri.\n- **Living fences and bund trees** around fields and tanks (*eri*); palms on tank bunds were common and are mentioned in village records.\n- **Habitat**: palms host bats, parakeets, palm squirrels and weaver birds; pollinating insects visit the inflorescences.\n- **Zero external inputs**: no irrigation, fertiliser or pesticide; a palm yields for **80 to 100 years** from about age 12 to 15.\n\n### 5. Multi-Product Livelihood\n- Sap (toddy, neera, jaggery), tender fruit (*nungu*), ripe fruit pulp, germinated tuber (*panang-kizhangu*), leaves for thatch, baskets and manuscripts (*olai*), fibre, and trunk timber for rafters.\n- This mix kept arid villages solvent through droughts, which is why the palmyra is called *karpagatharu* (the wish-fulfilling tree) in Tamil.\n"
  },
  {
    "slug": "artifact-plaited-palmyra-sap-buckets-inflorescence-bruising-tongs-and-tree-climbing-loops",
    "file": "artifact-plaited-palmyra-sap-buckets-inflorescence-bruising-tongs-and-tree-climbing-loops.md",
    "category": "artifact",
    "name_en": "Plaited Palmyra Sap Buckets, Inflorescence Bruising Tongs & Tree-Climbing Loops",
    "name_ta": "பின்னிய பனையோலைச் சாறுப் பட்டைகள், பாளை நசுக்கும் குறடு மற்றும் மரமேறும் கயிற்று வளையங்கள்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "palai",
    "summary_en": "The tapper's kit: a pair of hinged wooden bruising tongs (idukki) of tamarind or other hard wood, about 45 cm long, used to squeeze the spadix; a curved tapping knife kept razor-sharp on a whetstone and carried in a sheath of wood or palm-leaf stalk at the waist; a waterproof sap bucket plaited from young palmyra leaflets, folded and stitched into a cone or box (pattai, olai-kudai) and sealed with lime or wax, used to carry and pour sap; and a figure-eight foot loop of twisted palm fibre or coir that binds the ankles together so the soles grip the trunk, together with a broad waist strap, letting one man climb 40 to 50 palms of 15 to 30 metres twice a day.",
    "summary_ta": "பனையேறியின் கருவிகள்: புளிய மரத்தால் ஆன சுமார் 45 செ.மீ. நீள பாளை நசுக்கும் மரக் குறடு (இடுக்கி); இடுப்பில் உறையில் வைக்கப்படும் வளைந்த கூர்மையான பாளை அரிவாள்; இளம் பனை ஓலையால் பின்னி மடித்துத் தைத்த நீர் புகா சாறுப் பட்டை / ஓலைக் குடை; கால்களை இணைக்கும் எட்டு வடிவ கயிற்றுக் கால் வளையம் மற்றும் இடுப்புப் பட்டை கொண்டு நாளுக்கு இருமுறை 40-50 மரங்கள் ஏறுதல்.",
    "sources": [
      "E. Thurston, Castes and Tribes of Southern India (Madras, 1909), entries Shanan and Izhuvan",
      "T. A. Davis, Palmyra palm tapping implements of Tamil Nadu, field documentation (1980s)",
      "Madras District Gazetteers: Tinnevelly (H. R. Pate, 1917)"
    ],
    "content": "---\nslug: artifact-plaited-palmyra-sap-buckets-inflorescence-bruising-tongs-and-tree-climbing-loops\ncategory: artifact\nname_en: Plaited Palmyra Sap Buckets, Inflorescence Bruising Tongs & Tree-Climbing Loops\nname_ta: பின்னிய பனையோலைச் சாறுப் பட்டைகள், பாளை நசுக்கும் குறடு மற்றும் மரமேறும் கயிற்று வளையங்கள்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: palai\nsummary_en: The tapper's kit: a pair of hinged wooden bruising tongs (idukki) of tamarind or other hard wood, about 45 cm long, used to squeeze the spadix; a curved tapping knife kept razor-sharp on a whetstone and carried in a sheath of wood or palm-leaf stalk at the waist; a waterproof sap bucket plaited from young palmyra leaflets, folded and stitched into a cone or box (pattai, olai-kudai) and sealed with lime or wax, used to carry and pour sap; and a figure-eight foot loop of twisted palm fibre or coir that binds the ankles together so the soles grip the trunk, together with a broad waist strap, letting one man climb 40 to 50 palms of 15 to 30 metres twice a day.\nsummary_ta: பனையேறியின் கருவிகள்: புளிய மரத்தால் ஆன சுமார் 45 செ.மீ. நீள பாளை நசுக்கும் மரக் குறடு (இடுக்கி); இடுப்பில் உறையில் வைக்கப்படும் வளைந்த கூர்மையான பாளை அரிவாள்; இளம் பனை ஓலையால் பின்னி மடித்துத் தைத்த நீர் புகா சாறுப் பட்டை / ஓலைக் குடை; கால்களை இணைக்கும் எட்டு வடிவ கயிற்றுக் கால் வளையம் மற்றும் இடுப்புப் பட்டை கொண்டு நாளுக்கு இருமுறை 40-50 மரங்கள் ஏறுதல்.\nsources:\n  - E. Thurston, Castes and Tribes of Southern India (Madras, 1909), entries Shanan and Izhuvan\n  - T. A. Davis, Palmyra palm tapping implements of Tamil Nadu, field documentation (1980s)\n  - Madras District Gazetteers: Tinnevelly (H. R. Pate, 1917)\n---\n\n# Plaited Palmyra Sap Buckets, Inflorescence Bruising Tongs & Tree-Climbing Loops\n\nA palmyra tapper (*panai-ēṟi*, \"palm climber\") carries his whole workshop on his body. Almost every item is made from the palm itself, from local hardwood or from iron forged by the village smith.\n\n### 1. Bruising Tongs (Idukki / Kuṟaṭu)\n- Two flat bars of **tamarind or other dense hardwood**, about **40 to 50 cm** long, joined at one end by a leather or cord hinge.\n- The spadix is placed between the bars and squeezed firmly, working from base to tip; the tapper may also strike it lightly with a small wooden mallet.\n- The bars are smooth so they crush the tissue without tearing the outer skin. Tongs are kept on the tree, tied in the crown, through the bruising days.\n\n### 2. Tapping Knife (Pāḷai-arivāḷ)\n- A short, curved, single-edged iron blade on a wooden handle. It must be razor-sharp to shave **1 to 2 mm slices** cleanly; a ragged cut seals faster.\n- Carried in a **sheath** of wood or palm-leaf stalk tied to the waist belt, with a small whetstone. Each tapper's knife is personal property and often inherited.\n\n### 3. Plaited Leaf Buckets (Paṭṭai / Ōlai-kuṭai)\n- Young, pliable palmyra leaflets are folded, plaited and stitched with palm-rib splints into a **cone, box or bucket**. Tight folding plus a smear of **lime, beeswax or resin** makes the container waterproof.\n- Leaf buckets are light, so the tapper can carry the collected sap down the trunk. The same folded leaf, smaller, is the traditional cup (*paṭṭai*) from which toddy and neera are drunk at the foot of the tree.\n- Earthenware pots (*kalayam*, *muṭṭi*) hang under the spadices; the leaf bucket is the transfer vessel.\n\n### 4. Climbing Gear\n- **Foot loop**: a figure-eight ring of twisted palm fibre, coir or leather that binds the ankles about 20 to 30 cm apart. The tapper presses his soles against opposite sides of the trunk and \"frog-hops\" upward.\n- **Waist strap or back loop**: a broad leather or fibre band encircling the trunk and the climber's back, letting him lean back to free both hands at the crown.\n- With this gear a skilled tapper climbs **40 to 50 palms** of 15 to 30 metres, often **twice a day** in season. Callused chest and arms (from hugging the trunk) were a recognised occupational mark.\n\n### 5. Crown Accessories\n- A small gourd or tin of slaked lime for neera pots; a cord for tying pots and bending spadices; a brush of palm fibre to clean the pots.\n- In some villages a rope ladder or a cross-trunk rope linked neighbouring palms so the tapper could pass from crown to crown.\n"
  },
  {
    "slug": "artifact-terracotta-toddy-fermentation-vats-drinking-cups-and-palm-sugar-moulds",
    "file": "artifact-terracotta-toddy-fermentation-vats-drinking-cups-and-palm-sugar-moulds.md",
    "category": "artifact",
    "name_en": "Terracotta Toddy Fermentation Vats, Drinking Cups & Palm-Sugar Moulds",
    "name_ta": "சுடுமண் கள் நொதிப்புத் தாழிகள், குடிக் கலங்கள் மற்றும் கருப்பட்டி அச்சுகள்",
    "era": "Iron Age to Modern Era",
    "year_start": -800,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Ceramics of the palm-sap economy: round-bottomed, narrow-necked kalayam collecting pots of about 2 to 5 litres hung under the spadix; wide-mouthed thazhi and saal storage jars in which toddy was settled and the clear theral decanted off the lees, the porous unglazed walls cooling the drink by evaporation and harbouring the microbial film that re-inoculates each batch; small red-slipped and black-and-red ware bowls and spouted vessels of the Iron Age and early historic levels interpreted as drinking cups, alongside folded leaf cups (donnai, pattai); and shallow terracotta dishes, coconut-shell halves and pierced moulding boards into which strike-point palm syrup was poured to set as karuppatti blocks.",
    "summary_ta": "பனஞ்சாறுப் பொருளாதாரத்தின் மட்பாண்டங்கள்: பாளையின் கீழ் தொங்கும் 2-5 லிட்டர் உருண்டை அடிக் கலயங்கள்; கள்ளைத் தெளியவைத்துத் தேறலை வடிக்கும் அகன்ற வாய்த் தாழிகளும் சால்களும், அவற்றின் நுண்துளைச் சுவர்கள் ஆவியாக்கத்தால் குளிர்வித்து நொதிப்புப் படலத்தைத் தாங்குகின்றன; கருப்பு-சிவப்பு மட்பாண்டக் கிண்ணங்கள், தொன்னை, பட்டை குடிக் கலங்கள்; கருப்பட்டி அச்சுக்கான மண் தட்டுகள், சிரட்டைகள்.",
    "sources": [
      "K. Rajan, Early Writing System: A Journey from Graffiti to Brahmi (Pandya Nadu Centre, 2015), on Tamil-Nadu Iron Age ceramics",
      "Tamil Nadu State Department of Archaeology, Keeladi excavation reports (2019 onward)",
      "A. Rea, Catalogue of the Prehistoric Antiquities from Adichanallur and Perumbair (Madras, 1915)"
    ],
    "content": "---\nslug: artifact-terracotta-toddy-fermentation-vats-drinking-cups-and-palm-sugar-moulds\ncategory: artifact\nname_en: Terracotta Toddy Fermentation Vats, Drinking Cups & Palm-Sugar Moulds\nname_ta: சுடுமண் கள் நொதிப்புத் தாழிகள், குடிக் கலங்கள் மற்றும் கருப்பட்டி அச்சுகள்\nera: Iron Age to Modern Era\nyear_start: -800\nyear_end: 2026\nthinai: marutham\nsummary_en: Ceramics of the palm-sap economy: round-bottomed, narrow-necked kalayam collecting pots of about 2 to 5 litres hung under the spadix; wide-mouthed thazhi and saal storage jars in which toddy was settled and the clear theral decanted off the lees, the porous unglazed walls cooling the drink by evaporation and harbouring the microbial film that re-inoculates each batch; small red-slipped and black-and-red ware bowls and spouted vessels of the Iron Age and early historic levels interpreted as drinking cups, alongside folded leaf cups (donnai, pattai); and shallow terracotta dishes, coconut-shell halves and pierced moulding boards into which strike-point palm syrup was poured to set as karuppatti blocks.\nsummary_ta: பனஞ்சாறுப் பொருளாதாரத்தின் மட்பாண்டங்கள்: பாளையின் கீழ் தொங்கும் 2-5 லிட்டர் உருண்டை அடிக் கலயங்கள்; கள்ளைத் தெளியவைத்துத் தேறலை வடிக்கும் அகன்ற வாய்த் தாழிகளும் சால்களும், அவற்றின் நுண்துளைச் சுவர்கள் ஆவியாக்கத்தால் குளிர்வித்து நொதிப்புப் படலத்தைத் தாங்குகின்றன; கருப்பு-சிவப்பு மட்பாண்டக் கிண்ணங்கள், தொன்னை, பட்டை குடிக் கலங்கள்; கருப்பட்டி அச்சுக்கான மண் தட்டுகள், சிரட்டைகள்.\nsources:\n  - K. Rajan, Early Writing System: A Journey from Graffiti to Brahmi (Pandya Nadu Centre, 2015), on Tamil-Nadu Iron Age ceramics\n  - Tamil Nadu State Department of Archaeology, Keeladi excavation reports (2019 onward)\n  - A. Rea, Catalogue of the Prehistoric Antiquities from Adichanallur and Perumbair (Madras, 1915)\n---\n\n# Terracotta Toddy Fermentation Vats, Drinking Cups & Palm-Sugar Moulds\n\nThe village potter (*kuyavar*) was as essential to the palm economy as the climber. Fermentation, storage, serving and sugar-making all depended on unglazed earthenware.\n\n### 1. Collecting Pots (Kalayam / Muṭṭi)\n- Round-bottomed, narrow-necked pots of about **2 to 5 litres**, with a thickened rim so a cord can be tied round the neck.\n- The narrow mouth fits around the bent spadix and limits rain, dust and large insects. Tappers often smoke the pots over a fire to sterilise them for neera, or leave them unwashed for toddy.\n- Potters made them in bulk for tapping season; breakage on the tree is common.\n\n### 2. Fermentation and Settling Vats (Tāḻi / Cāl)\n- Large wide-mouthed jars stood in toddy shops and households. Toddy poured into them settled for a few hours; the clear upper layer, the **tēṟal**, was ladled or decanted off the yeasty lees.\n- **Porous walls** sweat moisture, cooling the contents several degrees by evaporation, a valued property in the hot palai country.\n- The pores and the film on the inner surface hold yeast and lactic acid bacteria; an old vat ferments fresh sap faster and more reliably. This is the ceramic equivalent of a sourdough starter.\n- The same word *tāḻi* names the great burial urns of the Iron Age, a reminder that big jars were a basic technology of the period.\n\n### 3. Drinking Vessels\n- Small **red-slipped** and **black-and-red ware** bowls and spouted pots occur widely in Iron Age and early historic levels of Tamil sites; some are plausibly drinking cups, although residue analysis would be needed to confirm toddy.\n- In daily use most toddy and neera were drunk from **folded leaf cups**: *paṭṭai* of palmyra leaf and *tonnai* (*donnai*) of other leaves, disposable and free.\n- Chiefs' feasts in Sangam poetry mention gold and silver vessels; ordinary drinkers used clay and leaf.\n\n### 4. Palm-Sugar Moulds\n- Strike-point syrup was poured into **coconut-shell halves** (*chirattai*), giving the familiar hemispherical karuppatti; into shallow **terracotta dishes**; or into **palm-leaf cones**.\n- In larger boiling sheds, a board pierced with rows of round holes was laid on wet sand to mould many cakes at once.\n- For *panang-kalkandu* (palm sugar candy), syrup was left to crystallise slowly for weeks in large earthen pots, sometimes with threads or palm-leaf strips hung inside as nucleation sites.\n\n### 5. Archaeological Visibility\n- Pots, vats and moulds are rarely identified as toddy equipment in excavation reports, because the forms are generic. Ethnoarchaeology of living potters and tappers is therefore the main guide to reading Iron Age ceramic assemblages in this way.\n"
  },
  {
    "slug": "place-sayalgudi-ancient-pandya-palmyra-grove-and-toddy-haven",
    "file": "place-sayalgudi-ancient-pandya-palmyra-grove-and-toddy-haven.md",
    "category": "place",
    "name_en": "Sayalgudi: Ancient Pandya Palmyra Grove & Toddy Haven",
    "name_ta": "சாயல்குடி: பண்டைய பாண்டியப் பனந்தோப்பு மற்றும் கள் உறைவிடம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "palai",
    "summary_en": "Sayalgudi, a town in Kadaladi taluk of Ramanathapuram district on the Gulf of Mannar coast between the Gundar and Vaippar river mouths and Vembar, lies in the semi-arid Pandya coastal plain where black cotton soil, saline flats and white coastal sand ridges carry some of the densest self-sown palmyra stands in Tamil Nadu; with a northeast-monsoon rainfall near 800 mm, brackish shallow wells and neighbouring Valinokkam salt pans, the settlement lived by palm climbing, neera boiling, fishing and salt, its palmyra belt forming a continuous corridor of groves south to Udangudi and the teri sands of Tiruchendur.",
    "summary_ta": "சாயல்குடி: ராமநாதபுரம் மாவட்டம் கடலாடி வட்டத்தில், மன்னார் வளைகுடாக் கரையில் குண்டாறு, வைப்பாறு முகத்துவாரங்களுக்கும் வேம்பாருக்கும் இடையே அமைந்த ஊர்; கரிசல் மண், உப்பு நிலங்கள், வெண்மணல் மேடுகளில் தமிழகத்தின் அடர்ந்த தானாக முளைத்த பனந்தோப்புகள்; சுமார் 800 மி.மீ. வடகிழக்குப் பருவமழை, உவர் கிணறுகள், வாலிநோக்கம் உப்பளங்கள்; பனையேற்றம், பதநீர் காய்ச்சல், மீன்பிடி, உப்பு இதன் வாழ்வாதாரம்.",
    "sources": [
      "Madras District Gazetteers: Ramnad (A. J. Stuart / F. R. Hemingway editions)",
      "Central Ground Water Board, District Groundwater Brochure, Ramanathapuram",
      "Tamil Nadu Palm Products Development Board, district palm census notes"
    ],
    "content": "---\nslug: place-sayalgudi-ancient-pandya-palmyra-grove-and-toddy-haven\ncategory: place\nname_en: Sayalgudi: Ancient Pandya Palmyra Grove & Toddy Haven\nname_ta: சாயல்குடி: பண்டைய பாண்டியப் பனந்தோப்பு மற்றும் கள் உறைவிடம்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: palai\nsummary_en: Sayalgudi, a town in Kadaladi taluk of Ramanathapuram district on the Gulf of Mannar coast between the Gundar and Vaippar river mouths and Vembar, lies in the semi-arid Pandya coastal plain where black cotton soil, saline flats and white coastal sand ridges carry some of the densest self-sown palmyra stands in Tamil Nadu; with a northeast-monsoon rainfall near 800 mm, brackish shallow wells and neighbouring Valinokkam salt pans, the settlement lived by palm climbing, neera boiling, fishing and salt, its palmyra belt forming a continuous corridor of groves south to Udangudi and the teri sands of Tiruchendur.\nsummary_ta: சாயல்குடி: ராமநாதபுரம் மாவட்டம் கடலாடி வட்டத்தில், மன்னார் வளைகுடாக் கரையில் குண்டாறு, வைப்பாறு முகத்துவாரங்களுக்கும் வேம்பாருக்கும் இடையே அமைந்த ஊர்; கரிசல் மண், உப்பு நிலங்கள், வெண்மணல் மேடுகளில் தமிழகத்தின் அடர்ந்த தானாக முளைத்த பனந்தோப்புகள்; சுமார் 800 மி.மீ. வடகிழக்குப் பருவமழை, உவர் கிணறுகள், வாலிநோக்கம் உப்பளங்கள்; பனையேற்றம், பதநீர் காய்ச்சல், மீன்பிடி, உப்பு இதன் வாழ்வாதாரம்.\nsources:\n  - Madras District Gazetteers: Ramnad (A. J. Stuart / F. R. Hemingway editions)\n  - Central Ground Water Board, District Groundwater Brochure, Ramanathapuram\n  - Tamil Nadu Palm Products Development Board, district palm census notes\n---\n\n# Sayalgudi: Ancient Pandya Palmyra Grove & Toddy Haven\n\nSayalgudi (சாயல்குடி) sits in **Kadaladi taluk, Ramanathapuram district**, a few kilometres inland from the **Gulf of Mannar** coast. It belongs to the old Pandya heartland's maritime fringe, between the pearl and chank fisheries of the south and the Ramanathapuram (Maravar) country to the north.\n\n### 1. Landscape\n- A flat, semi-arid coastal plain: patches of **black cotton soil** (*karisal*), **saline and alkaline flats**, and **white coastal sand ridges** parallel to the shore.\n- Rainfall is about **800 mm**, almost entirely from the **northeast monsoon** (October to December), with long dry months.\n- Shallow wells are often **brackish**; the lower courses of the **Gundar** and **Vaippar** rivers are seasonal. The nearby **Valinokkam** lagoon and salt pans show how close seawater lies beneath the land.\n- In this setting the palmyra is the only tree that grows densely without irrigation. Many stands are **self-sown**, spread by the large fruit and by grazing animals.\n\n### 2. Palmyra Economy\n- Tapping season runs roughly **February to July**. Families moved to grove huts, climbed morning and evening, and boiled neera in sheds at the edge of the groves.\n- Products were sweet neera, toddy, karuppatti, palm candy, leaf baskets and mats, fibre and timber.\n- Sayalgudi and its villages form part of a nearly continuous **palmyra belt** south through Vembar, Thoothukudi and Tiruchendur to **Udangudi** and the **teri sand** country, the historic core of palm-tapping communities.\n\n### 3. Toddy Haven\n- Fresh toddy, drunk at the foot of the tree from leaf cups, was the everyday drink of climbers, fishermen and salt-workers; toddy shops stood at road junctions within reach of the groves.\n- Because toddy spoils in two days, every village was its own market; the haven was local, not an export centre. Jaggery, by contrast, travelled by bullock cart and coastal boat.\n\n### 4. Pandya Setting\n- The coast between Rameswaram and Tiruchendur was Pandya territory from the Sangam period, with ports such as **Korkai** and later **Kayal** to the south.\n- Medieval Pandya and later Sethupati administration taxed palm groves and toddy (see the institution dossier); grove taxes formed a reliable revenue in a land of poor grain crops.\n\n### 5. Present Day\n- Palmyra numbers in Ramanathapuram have declined through felling for brick-kiln fuel and timber, but the district remains a centre of palm-product cooperatives, and Sayalgudi a market town for palm jaggery.\n"
  },
  {
    "slug": "institution-chanar-and-inflorescence-tapper-guilds-and-royal-toddy-excise-boards",
    "file": "institution-chanar-and-inflorescence-tapper-guilds-and-royal-toddy-excise-boards.md",
    "category": "institution",
    "name_en": "Chanar & Inflorescence Tapper Guilds and Royal Toddy Excise Boards",
    "name_ta": "சாணார் மற்றும் பாளை சீவும் தொழிலாளர் குழுக்களும் அரச கள் வரி வாரியங்களும்",
    "era": "Chola Era to Colonial Era",
    "year_start": 850,
    "year_end": 1947,
    "thinai": "marutham",
    "summary_en": "Who tapped and who taxed: hereditary climbing communities, the Chanar (Shanar, later Nadar) of the southern palmyra belt and the Ilavar / Izhavar of the Chola country and Kerala, held tapping rights to groves and settled disputes through caste councils; Chola inscriptions list izhampootchi (ilampucci, the levy on Izhava toddy-drawers), panai-irai and kallu-vari as distinct dues alongside land revenue, sometimes remitted when a village was granted to a temple, and Nayak and Sethupati renters farmed these toddy dues; under British rule the Madras Abkari Act of 1886 created a licensing excise, followed by the tree-tax system in which each tapped palm was marked and taxed per half-year and toddy shops were auctioned.",
    "summary_ta": "யார் பனையேறினர், யார் வரி வசூலித்தனர்: தென் பனைப்பகுதியின் சாணார் (பின்னர் நாடார்) மற்றும் சோழநாடு, கேரளத்தின் ஈழவர் மரபுவழிப் பனையேறும் சமூகங்கள் தோப்பு உரிமைகளைப் பெற்று சாதிப் பஞ்சாயத்துகள் மூலம் பிணக்குகளைத் தீர்த்தனர்; சோழக் கல்வெட்டுகள் ஈழம்பூட்சி, பனை இறை, கள் வரி ஆகியவற்றைத் தனி வரிகளாகக் குறிக்கின்றன; ஆங்கில ஆட்சியில் 1886 சென்னை அப்காரி சட்டமும் மரவரி முறையும் கொண்டுவரப்பட்டன.",
    "sources": [
      "South Indian Inscriptions, vols. II and III (Chola tax lists including izhampucci)",
      "N. Karashima, Y. Subbarayalu and T. Matsui, A Concordance of the Names in the Cola Inscriptions (1978)",
      "R. L. Hardgrave, The Nadars of Tamilnad (University of California Press, 1969)",
      "Madras Abkari Act, 1886 (Madras Act I of 1886) and Madras Excise Administration Reports"
    ],
    "content": "---\nslug: institution-chanar-and-inflorescence-tapper-guilds-and-royal-toddy-excise-boards\ncategory: institution\nname_en: Chanar & Inflorescence Tapper Guilds and Royal Toddy Excise Boards\nname_ta: சாணார் மற்றும் பாளை சீவும் தொழிலாளர் குழுக்களும் அரச கள் வரி வாரியங்களும்\nera: Chola Era to Colonial Era\nyear_start: 850\nyear_end: 1947\nthinai: marutham\nsummary_en: Who tapped and who taxed: hereditary climbing communities, the Chanar (Shanar, later Nadar) of the southern palmyra belt and the Ilavar / Izhavar of the Chola country and Kerala, held tapping rights to groves and settled disputes through caste councils; Chola inscriptions list izhampootchi (ilampucci, the levy on Izhava toddy-drawers), panai-irai and kallu-vari as distinct dues alongside land revenue, sometimes remitted when a village was granted to a temple, and Nayak and Sethupati renters farmed these toddy dues; under British rule the Madras Abkari Act of 1886 created a licensing excise, followed by the tree-tax system in which each tapped palm was marked and taxed per half-year and toddy shops were auctioned.\nsummary_ta: யார் பனையேறினர், யார் வரி வசூலித்தனர்: தென் பனைப்பகுதியின் சாணார் (பின்னர் நாடார்) மற்றும் சோழநாடு, கேரளத்தின் ஈழவர் மரபுவழிப் பனையேறும் சமூகங்கள் தோப்பு உரிமைகளைப் பெற்று சாதிப் பஞ்சாயத்துகள் மூலம் பிணக்குகளைத் தீர்த்தனர்; சோழக் கல்வெட்டுகள் ஈழம்பூட்சி, பனை இறை, கள் வரி ஆகியவற்றைத் தனி வரிகளாகக் குறிக்கின்றன; ஆங்கில ஆட்சியில் 1886 சென்னை அப்காரி சட்டமும் மரவரி முறையும் கொண்டுவரப்பட்டன.\nsources:\n  - South Indian Inscriptions, vols. II and III (Chola tax lists including izhampucci)\n  - N. Karashima, Y. Subbarayalu and T. Matsui, A Concordance of the Names in the Cola Inscriptions (1978)\n  - R. L. Hardgrave, The Nadars of Tamilnad (University of California Press, 1969)\n  - Madras Abkari Act, 1886 (Madras Act I of 1886) and Madras Excise Administration Reports\n---\n\n# Chanar & Inflorescence Tapper Guilds and Royal Toddy Excise Boards\n\nPalm sap was a specialised hereditary occupation and, because toddy is easy to tax at the tree, a dependable royal revenue. The history of tapping is therefore also a history of caste, rights and excise.\n\n### 1. Tapping Communities\n- **Chanar / Shanar** (சாணார்): the climbing community of the southern palmyra belt (Tirunelveli, Thoothukudi, Ramanathapuram, Kanyakumari). From the 19th century they adopted the name **Nadar**, after their landholding upper stratum (*nāṭār*).\n- **Ilavar / Izhavar** (ஈழவர்): toddy-drawers recorded in Chola-country inscriptions; the related Ezhava and Tiyya communities of Kerala are the coconut-toddy tappers there.\n- Tapping rights to particular groves or trees were inherited or leased from landholders. Within a village, climbers organised themselves through **caste councils** (*panchayat*, *ūr-kūṭṭam*) that allotted trees, fixed shares between owner and climber, and judged disputes.\n\n### 2. Medieval Toddy and Palm Dues\n- Chola inscriptions (10th to 13th centuries) list many separate dues. Among them is **īḻampūṭci** (*ilampucci*), understood as a levy on Izhava toddy-drawers or their tapping implements.\n- Records also refer to palm-related dues, rendered here as **panai-irai** (palmyra tree tax) and **kallu-vari** (toddy tax), and to **ezhava-vari**, the levy collected from the tapper community. Terminology varies between inscriptions and translators.\n- When kings granted a village to a temple or Brahmin assembly as *devadana* or *brahmadeya*, these dues were often transferred to the grantee or explicitly remitted.\n- Pandya records of the southern palmyra districts likewise mention dues on groves, climbers and products.\n\n### 3. Nayak and Sethupati Rental\n- From the 16th century, Nayak rulers and the Sethupatis of Ramanathapuram farmed out toddy and palm dues to **renters**, who paid a fixed sum and collected what they could from tappers and shopkeepers.\n\n### 4. Colonial Excise Boards\n- The **Madras Abkari Act of 1886** consolidated liquor excise in the Madras Presidency under a Board of Revenue (Separate Revenue / Excise).\n- Toddy shops were auctioned annually. Under the **tree-tax system** introduced in the following decades, each palm or coconut to be tapped was licensed and marked, and tax was paid per tree per half-year; the excise establishment inspected groves.\n- Neera for jaggery was generally exempt if the pot was limed, which made the lime coating a legal as well as chemical marker.\n\n### 5. Social Change\n- The Nadar community's 19th-century mobilisation (temple entry, the \"breast-cloth\" controversies in Travancore, trade and education) transformed a stigmatised tapping caste into a prominent mercantile community.\n- Prohibition in Tamil Nadu (various phases after 1937 and from 1987 for toddy) ended legal toddy tapping, while neera and jaggery production continued under cooperatives and the Palm Products Development Board.\n"
  },
  {
    "slug": "text-sangam-purananuru-and-porunararruppadai-descriptions-of-sweet-toddy-and-feasts",
    "file": "text-sangam-purananuru-and-porunararruppadai-descriptions-of-sweet-toddy-and-feasts.md",
    "category": "text",
    "name_en": "Sangam Purananuru & Porunararruppadai Descriptions of Sweet Toddy and Feasts",
    "name_ta": "சங்கப் புறநானூறு மற்றும் பொருநராற்றுப்படையில் இனிய கள்ளும் விருந்தும்",
    "era": "Sangam Era",
    "year_start": -100,
    "year_end": 250,
    "thinai": "marutham",
    "summary_en": "Textual sources: Porunararruppadai, the second poem of the Pattuppattu anthology, composed by Mudathama Kanniyar in about 248 lines in praise of the Chola king Karikal Valavan, has a war-bard (porunar) with his yazh-carrying companions guide a fellow bard to the king, who receives him in rags, clothes him in fine cloth, serves him repeatedly with clear toddy in gold vessels, roasted thigh-meat of goat and fine rice until his teeth are worn by eating, and sends him home with elephants and a chariot; Purananuru, the 400-poem puram anthology, preserves dozens of verses where kings and chiefs pour toddy for bards and warriors; both survive through palm-leaf manuscripts and the printed critical editions of U. V. Swaminatha Iyer (Pattuppattu 1889, Purananuru 1894) with Naccinarkkiniyar's medieval commentary.",
    "summary_ta": "நூற்சான்றுகள்: பத்துப்பாட்டின் இரண்டாவது நூலான பொருநராற்றுப்படை, முடத்தாமக் கண்ணியார் சோழன் கரிகால் வளவனைப் புகழ்ந்து பாடியது; கந்தலுடன் வந்த பொருநனுக்குப் புத்தாடை அணிவித்து, பொற்கலங்களில் தேறல் கள்ளும், வெள்ளாட்டுச் சூட்டிறைச்சியும், நெல்லரிசிச் சோறும் வழங்கி, யானை, தேர் கொடுத்து அனுப்புகிறான்; புறநானூறு கள் வழங்கும் பல பாடல்களைக் கொண்டது; இரண்டும் உ. வே. சாமிநாதையரின் பதிப்புகளாலும் நச்சினார்க்கினியர் உரையாலும் காக்கப்பட்டன.",
    "sources": [
      "Pattuppattu with Naccinarkkiniyar commentary, ed. U. V. Swaminatha Iyer (Madras, 1889)",
      "Purananuru, ed. U. V. Swaminatha Iyer (Madras, 1894)",
      "J. V. Chelliah, Pattupattu: Ten Tamil Idylls (Colombo, 1946)",
      "Kamil Zvelebil, Tamil Literature (Leiden: Brill, 1975)"
    ],
    "content": "---\nslug: text-sangam-purananuru-and-porunararruppadai-descriptions-of-sweet-toddy-and-feasts\ncategory: text\nname_en: Sangam Purananuru & Porunararruppadai Descriptions of Sweet Toddy and Feasts\nname_ta: சங்கப் புறநானூறு மற்றும் பொருநராற்றுப்படையில் இனிய கள்ளும் விருந்தும்\nera: Sangam Era\nyear_start: -100\nyear_end: 250\nthinai: marutham\nsummary_en: Textual sources: Porunararruppadai, the second poem of the Pattuppattu anthology, composed by Mudathama Kanniyar in about 248 lines in praise of the Chola king Karikal Valavan, has a war-bard (porunar) with his yazh-carrying companions guide a fellow bard to the king, who receives him in rags, clothes him in fine cloth, serves him repeatedly with clear toddy in gold vessels, roasted thigh-meat of goat and fine rice until his teeth are worn by eating, and sends him home with elephants and a chariot; Purananuru, the 400-poem puram anthology, preserves dozens of verses where kings and chiefs pour toddy for bards and warriors; both survive through palm-leaf manuscripts and the printed critical editions of U. V. Swaminatha Iyer (Pattuppattu 1889, Purananuru 1894) with Naccinarkkiniyar's medieval commentary.\nsummary_ta: நூற்சான்றுகள்: பத்துப்பாட்டின் இரண்டாவது நூலான பொருநராற்றுப்படை, முடத்தாமக் கண்ணியார் சோழன் கரிகால் வளவனைப் புகழ்ந்து பாடியது; கந்தலுடன் வந்த பொருநனுக்குப் புத்தாடை அணிவித்து, பொற்கலங்களில் தேறல் கள்ளும், வெள்ளாட்டுச் சூட்டிறைச்சியும், நெல்லரிசிச் சோறும் வழங்கி, யானை, தேர் கொடுத்து அனுப்புகிறான்; புறநானூறு கள் வழங்கும் பல பாடல்களைக் கொண்டது; இரண்டும் உ. வே. சாமிநாதையரின் பதிப்புகளாலும் நச்சினார்க்கினியர் உரையாலும் காக்கப்பட்டன.\nsources:\n  - Pattuppattu with Naccinarkkiniyar commentary, ed. U. V. Swaminatha Iyer (Madras, 1889)\n  - Purananuru, ed. U. V. Swaminatha Iyer (Madras, 1894)\n  - J. V. Chelliah, Pattupattu: Ten Tamil Idylls (Colombo, 1946)\n  - Kamil Zvelebil, Tamil Literature (Leiden: Brill, 1975)\n---\n\n# Sangam Purananuru & Porunararruppadai Descriptions of Sweet Toddy and Feasts\n\nTwo Sangam works give the fullest literary picture of toddy at the royal table: the long guide-poem **Porunararruppadai** and the anthology **Purananuru**.\n\n### 1. Porunararruppadai\n- The second of the ten long poems of the **Pattuppattu**, composed by **Mudathama Kanniyar** in roughly **248 lines** of *akaval* metre, praising the early Chola king **Karikal Valavan**, victor of Venni.\n- Form: an *āṟṟuppaṭai* (\"guide\"), in which a bard (*porunaṉ*) who has already been rewarded meets a starving fellow bard and directs him to the generous patron.\n- The core is the feast. The narrator recalls arriving in torn, sweat-soaked clothes; the king receives him at once, without keeping him waiting at the gate, and has him dressed in fine, flower-like cloth.\n- He is served **clear, strong toddy** (*tēṟal*) again and again in **gold vessels**, with **roasted thigh-meat** of goats fattened on grass, chunks of meat on skewers, and fine rice with ghee. The poem's famous hyperbole: the guests ate until their teeth were blunted, like a ploughshare worn by tilling.\n- At parting the king gives **elephants, a chariot drawn by white horses** and other gifts, and walks seven steps to see the bard off.\n\n### 2. Purananuru\n- The 400-poem anthology of *puram* (heroic and public) themes, compiled roughly between the 1st century BCE and 3rd century CE.\n- Toddy appears in many poems: kings pouring liquor for bards, warriors drinking before raids, aged toddy matured in buried jars, sweet toddy cooled in new pots, and the grief of poets when a generous chief dies.\n- **Poem 235**, Avvaiyar's lament for Atiyaman Neduman Anji, is the most quoted (see the concept dossier on feasting and morale).\n- Colophons (*tiṇai* and *tuṟai* labels) classify each poem by theme, e.g. *pāṭāṇ* (praise) or *kaiyaṟu nilai* (lament), placing toddy within formal genres.\n\n### 3. Vocabulary in the Texts\n- *kaḷ*, *tēṟal*, *naṟavu*, *maṭṭu* (aged liquor) and *tōppi* (rice beer) are distinguished. Palm toddy and honey liquors are both praised; commentators gloss them variously.\n\n### 4. Transmission\n- The poems survived on **palm-leaf manuscripts** (*ōlaiccuvaṭi*), the palmyra itself preserving the songs about its sap.\n- **U. V. Swaminatha Iyer** collated manuscripts from Saiva monasteries and private households to print the critical **Pattuppattu (1889)** with **Naccinarkkiniyar**'s 14th-century commentary, and **Purananuru (1894)** with its old commentary.\n- English versions include J. V. Chelliah (1946) and G. L. Hart and H. Heifetz (1999).\n"
  }
]

EDGES = [
  [
    "concept-inflorescence-bruising-osmotic-pressure-and-sap-exudation-biochemistry",
    "enables_process",
    "technology-kallu-palmyra-sap-fermentation-wild-yeast-and-lactic-acid-kinetics",
    "material_culture",
    "Sangam Era to Modern Era",
    "Bruised and daily re-sliced spadices supply the sucrose-rich sap that wild microbes ferment into kallu",
    "Davis and Johnson 1987"
  ],
  [
    "concept-inflorescence-bruising-osmotic-pressure-and-sap-exudation-biochemistry",
    "enables_process",
    "technology-slaked-lime-pot-coating-pathaneer-neera-preservation-and-panai-vellam-boiling",
    "material_culture",
    "Sangam Era to Modern Era",
    "The same exuding spadix fills limed pots with unfermented pathaneer",
    "Davis and Johnson 1987"
  ],
  [
    "technology-slaked-lime-pot-coating-pathaneer-neera-preservation-and-panai-vellam-boiling",
    "inhibits_process",
    "technology-kallu-palmyra-sap-fermentation-wild-yeast-and-lactic-acid-kinetics",
    "material_culture",
    "Sangam Era to Modern Era",
    "Slaked-lime coating holds sap above pH 8 and blocks Leuconostoc and yeast succession",
    "KVIC Palmgur Manual"
  ],
  [
    "artifact-plaited-palmyra-sap-buckets-inflorescence-bruising-tongs-and-tree-climbing-loops",
    "utilized_by",
    "concept-inflorescence-bruising-osmotic-pressure-and-sap-exudation-biochemistry",
    "material_culture",
    "Sangam Era to Modern Era",
    "Hardwood idukki tongs crush the spadix and the curved knife shaves callose-sealed slices",
    "Thurston 1909"
  ],
  [
    "technology-kallu-palmyra-sap-fermentation-wild-yeast-and-lactic-acid-kinetics",
    "utilizes_artifact",
    "artifact-terracotta-toddy-fermentation-vats-drinking-cups-and-palm-sugar-moulds",
    "material_culture",
    "Iron Age to Modern Era",
    "Porous kalayam pots and thazhi vats carry the microbial film that re-inoculates each batch",
    "Tamil Nadu Archaeology reports"
  ],
  [
    "technology-slaked-lime-pot-coating-pathaneer-neera-preservation-and-panai-vellam-boiling",
    "produces_artifact",
    "artifact-terracotta-toddy-fermentation-vats-drinking-cups-and-palm-sugar-moulds",
    "material_culture",
    "Sangam Era to Modern Era",
    "Strike-point syrup is poured into shell and terracotta moulds as karuppatti",
    "KVIC Palmgur Manual"
  ],
  [
    "concept-palmyra-agroecology-drought-resilience-and-arid-zone-groundwater-hydrology",
    "manifested_in",
    "place-sayalgudi-ancient-pandya-palmyra-grove-and-toddy-haven",
    "material_culture",
    "Sangam Era to Modern Era",
    "Self-sown palmyra belts on saline coastal plains of Kadaladi taluk exemplify zero-input dryland agroecology",
    "Ramnad District Gazetteer"
  ],
  [
    "institution-chanar-and-inflorescence-tapper-guilds-and-royal-toddy-excise-boards",
    "practices_technology",
    "technology-kallu-palmyra-sap-fermentation-wild-yeast-and-lactic-acid-kinetics",
    "material_culture",
    "Chola Era to Colonial Era",
    "Chanar and Izhavar climbers held hereditary tapping rights taxed as izhampootchi and later under Abkari tree-tax",
    "South Indian Inscriptions; Hardgrave 1969"
  ],
  [
    "institution-chanar-and-inflorescence-tapper-guilds-and-royal-toddy-excise-boards",
    "located_in",
    "place-sayalgudi-ancient-pandya-palmyra-grove-and-toddy-haven",
    "material_culture",
    "Pandya Era to Colonial Era",
    "Ramanathapuram palm groves were worked by Chanar climbers under Pandya and Sethupati grove dues",
    "Ramnad District Gazetteer"
  ],
  [
    "text-sangam-purananuru-and-porunararruppadai-descriptions-of-sweet-toddy-and-feasts",
    "documents_concept",
    "concept-sangam-chieftain-feasting-warrior-morale-and-toddy-hospitality-aesthetics",
    "material_culture",
    "Sangam Era",
    "Porunararruppadai and Purananuru 235 record toddy distribution as the measure of royal generosity",
    "Swaminatha Iyer editions"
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
