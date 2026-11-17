#!/usr/bin/env python3
"""
Harvester: Batch 59 - Arikamedu Drawn Glass Beads, Furnace Pyrotechnics & Indo-Pacific Maritime Bead Trade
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
    "slug": "technology-arikamedu-drawn-glass-cane-bead-furnace-and-sorting-technology",
    "file": "technology-arikamedu-drawn-glass-cane-bead-furnace-and-sorting-technology.md",
    "category": "technology",
    "name_en": "Arikamedu Drawn Glass-Cane Bead Furnace & Sorting Technology",
    "name_ta": "அரிக்கமேடு இழுக்கப்பட்ட கண்ணாடிக் குழல் மணி உலை மற்றும் தரம்பிரிப்புத் தொழில்நுட்பம்",
    "era": "Sangam Era",
    "year_start": -300,
    "year_end": 300,
    "thinai": "neythal",
    "summary_en": "Arikamedu lada technique of Indo-Pacific drawn glass beads documented by Peter Francis Jr. at Papanaidupet: a pointed iron lada drawing mandrel pushed into a gather at the port of a beehive clay furnace, an assistant with a kokki hook pulling a hollow glass tube cane metres long with bubbles striated parallel to the perforation, chopping the cane into seed segments, heat-rounding them in an iron pan with lime-ash and charcoal paste plugging the bore, sand tumbling, and grading beads by size through perforated sherd sieves into single-colour strings for export.",
    "summary_ta": "அரிக்கமேட்டில் லாடா முறை: கூரான இரும்பு லாடா கம்பியை உலையின் வாயிலில் உருகிய கண்ணாடித் திரளுக்குள் செலுத்தி, உதவியாளர் கொக்கியால் நீண்ட உள்ளீடற்ற கண்ணாடிக் குழலை இழுத்தல்; குழலைச் சிறு துண்டுகளாக வெட்டி, சுண்ணாம்பு–சாம்பல்–கரிப் பசையுடன் இரும்புச் சட்டியில் சூடாக்கி உருண்டையாக்குதல்; துளையிட்ட ஓட்டுச் சல்லடைகளால் அளவு வாரியாக மணிகளைத் தரம் பிரித்தல்.",
    "sources": [
      "Peter Francis Jr.: Asia's Maritime Bead Trade, 300 B.C. to the Present (University of Hawai'i Press, 2002)",
      "Peter Francis Jr.: Bead Making at Arikamedu and Beyond, World Archaeology 23.1 (1991)",
      "R.E.M. Wheeler, A. Ghosh and Krishna Deva: Arikamedu, an Indo-Roman Trading-Station, Ancient India 2 (1946)",
      "Vimala Begley et al.: The Ancient Port of Arikamedu, Vols. I-II (1996, 2004)"
    ],
    "content": "---\nslug: technology-arikamedu-drawn-glass-cane-bead-furnace-and-sorting-technology\ncategory: technology\nname_en: Arikamedu Drawn Glass-Cane Bead Furnace & Sorting Technology\nname_ta: அரிக்கமேடு இழுக்கப்பட்ட கண்ணாடிக் குழல் மணி உலை மற்றும் தரம்பிரிப்புத் தொழில்நுட்பம்\nera: Sangam Era\nyear_start: -300\nyear_end: 300\nthinai: neythal\nsummary_en: Arikamedu lada technique of Indo-Pacific drawn glass beads documented by Peter Francis Jr. at Papanaidupet: a pointed iron lada drawing mandrel pushed into a gather at the port of a beehive clay furnace, an assistant with a kokki hook pulling a hollow glass tube cane metres long with bubbles striated parallel to the perforation, chopping the cane into seed segments, heat-rounding them in an iron pan with lime-ash and charcoal paste plugging the bore, sand tumbling, and grading beads by size through perforated sherd sieves into single-colour strings for export.\nsummary_ta: அரிக்கமேட்டில் லாடா முறை: கூரான இரும்பு லாடா கம்பியை உலையின் வாயிலில் உருகிய கண்ணாடித் திரளுக்குள் செலுத்தி, உதவியாளர் கொக்கியால் நீண்ட உள்ளீடற்ற கண்ணாடிக் குழலை இழுத்தல்; குழலைச் சிறு துண்டுகளாக வெட்டி, சுண்ணாம்பு–சாம்பல்–கரிப் பசையுடன் இரும்புச் சட்டியில் சூடாக்கி உருண்டையாக்குதல்; துளையிட்ட ஓட்டுச் சல்லடைகளால் அளவு வாரியாக மணிகளைத் தரம் பிரித்தல்.\nsources:\n  - Peter Francis Jr.: Asia's Maritime Bead Trade, 300 B.C. to the Present (University of Hawai'i Press, 2002)\n  - Peter Francis Jr.: Bead Making at Arikamedu and Beyond, World Archaeology 23.1 (1991)\n  - R.E.M. Wheeler, A. Ghosh and Krishna Deva: Arikamedu, an Indo-Roman Trading-Station, Ancient India 2 (1946)\n  - Vimala Begley et al.: The Ancient Port of Arikamedu, Vols. I-II (1996, 2004)\n---\n\n# Arikamedu Drawn Glass-Cane Bead Furnace & Sorting Technology\n\nArikamedu on the Ariyankuppam estuary is the type-site of the **Indo-Pacific monochrome drawn glass bead**. Peter Francis Jr. showed that these tiny beads (mostly 2–6 mm) were not wound one by one on a wire but **cut from a long hollow glass tube** drawn out of the furnace — a mass-production process he named the **lada technique**, after the Hindi/Urdu word for the pointed iron rod that is its key tool, which he documented alive in the bead workshops of **Papanaidupet (Andhra Pradesh)** in the 1980s.\n\n### 1. The Lada Tube-Drawing Cycle\n- A large gather of molten glass (several kilograms) is held in a **beehive-domed clay furnace** with a side working port. The worker pushes the hollow-ended **iron lada (drawing mandrel)**, tapered to a point, into the gather at the port.\n- An assistant catches the glass sticking to the lada tip with a hook (*kokki*) and **pulls it away from the furnace mouth**; the air trapped around the lada point becomes the **perforation**, and the glass is drawn into a continuous **hollow cane (tube)** 1–3 mm in bore, several metres long, which hardens on the floor in front of the furnace.\n- Because the tube is pulled, the bubbles in the glass are **stretched parallel to the perforation** — the diagnostic striation Francis and Lankton use to separate drawn beads from wound beads (whose bubbles run circumferentially).\n\n### 2. Cutting, Rounding and Re-heating\n- Cooled canes are **chopped into short segments** (*cutting into \"seed\" lengths*) with an iron blade on a wooden block.\n- The sharp-edged segments are mixed with a **refractory paste of lime/ash and charcoal powder** (which fills the perforation and stops the hole collapsing) and are **re-heated in an iron pan or clay pot** while being stirred, so the edges soften and round off into \"**heat-rounded**\" beads.\n- After cooling the paste is washed out of the bores and the beads are **polished by tumbling** in sand or husk.\n\n### 3. Sorting\n- Finished beads were **graded by size** by sieving through **perforated clay or sherd sieves and screens**, and by **colour** by hand on mats; strings of 50–100 beads of a single size and colour were the unit of export. Arikamedu yielded tens of thousands of beads, wasters, cane fragments and lumps of raw glass from Wheeler's 1945 and Casal's 1947–50 trenches and Vimala Begley's 1989–92 excavations.\n\n### 4. Throughput\n- A single furnace crew drawing tube could produce **tens of thousands of beads a day** — the reason Indo-Pacific beads are the most numerous trade object ever made before modern times, found from Japan and Korea to Zanzibar.\n"
  },
  {
    "slug": "technology-glass-batch-smelting-plant-ash-fluxing-and-mineral-colorant-pyrotechnics",
    "file": "technology-glass-batch-smelting-plant-ash-fluxing-and-mineral-colorant-pyrotechnics.md",
    "category": "technology",
    "name_en": "Glass Batch Smelting, Plant-Ash Fluxing & Mineral Colorant Pyrotechnics",
    "name_ta": "கண்ணாடிக் கலவை உருக்கல், தாவரச் சாம்பல் இளக்கி மற்றும் கனிம நிறமூட்டி நெருப்புத் தொழில்நுட்பம்",
    "era": "Sangam Era",
    "year_start": -300,
    "year_end": 300,
    "thinai": "neythal",
    "summary_en": "Primary glass founding for South Indian beads: crushed quartz or feldspathic sand batch fluxed with reh mineral soda efflorescence or halophyte plant ash saambal of Salicornia and Suaeda, fritted at 750 to 850 degrees, founded at 1100 to 1250 degrees with thuruthi bellows; MgO and K2O below 1.5 percent marking mineral soda versus plant ash; redox colorant pyrotechnics with Cu2+ turquoise, cuprite Cu2O reduced copper opaque red, Fe2+/Fe3+ green and amber, cobalt CoO blue with manganese, lead-tin yellow PbSnO3 and calcium antimonate white opacifiers.",
    "summary_ta": "குவார்ட்சு மணல், உவர்மண் உப்பு அல்லது உப்புநிலத் தாவரச் சாம்பல் கலவையை முன்சூடாக்கித் துருத்தியால் 1100–1250 பாகை வெப்பத்தில் உருக்குதல்; தாமிரம் ஆக்சிஜனேற்றத்தில் நீலப்பச்சை, ஒடுக்கத்தில் செம்பழுப்புச் சிவப்பு; இரும்பால் பச்சை, அம்பர்; கோபால்ட்டால் அடர்நீலம்; ஈய–வெள்ளீய மஞ்சள் ஒளிபுகாமை.",
    "sources": [
      "Laure Dussubieux, Bernard Gratuze and Maryse Blet-Lemarquand: Mineral Soda Alumina Glass, Journal of Archaeological Science 37 (2010)",
      "Julian Henderson: Ancient Glass: An Interdisciplinary Exploration (Cambridge, 2013)",
      "Peter Francis Jr.: Asia's Maritime Bead Trade (2002)"
    ],
    "content": "---\nslug: technology-glass-batch-smelting-plant-ash-fluxing-and-mineral-colorant-pyrotechnics\ncategory: technology\nname_en: Glass Batch Smelting, Plant-Ash Fluxing & Mineral Colorant Pyrotechnics\nname_ta: கண்ணாடிக் கலவை உருக்கல், தாவரச் சாம்பல் இளக்கி மற்றும் கனிம நிறமூட்டி நெருப்புத் தொழில்நுட்பம்\nera: Sangam Era\nyear_start: -300\nyear_end: 300\nthinai: neythal\nsummary_en: Primary glass founding for South Indian beads: crushed quartz or feldspathic sand batch fluxed with reh mineral soda efflorescence or halophyte plant ash saambal of Salicornia and Suaeda, fritted at 750 to 850 degrees, founded at 1100 to 1250 degrees with thuruthi bellows; MgO and K2O below 1.5 percent marking mineral soda versus plant ash; redox colorant pyrotechnics with Cu2+ turquoise, cuprite Cu2O reduced copper opaque red, Fe2+/Fe3+ green and amber, cobalt CoO blue with manganese, lead-tin yellow PbSnO3 and calcium antimonate white opacifiers.\nsummary_ta: குவார்ட்சு மணல், உவர்மண் உப்பு அல்லது உப்புநிலத் தாவரச் சாம்பல் கலவையை முன்சூடாக்கித் துருத்தியால் 1100–1250 பாகை வெப்பத்தில் உருக்குதல்; தாமிரம் ஆக்சிஜனேற்றத்தில் நீலப்பச்சை, ஒடுக்கத்தில் செம்பழுப்புச் சிவப்பு; இரும்பால் பச்சை, அம்பர்; கோபால்ட்டால் அடர்நீலம்; ஈய–வெள்ளீய மஞ்சள் ஒளிபுகாமை.\nsources:\n  - Laure Dussubieux, Bernard Gratuze and Maryse Blet-Lemarquand: Mineral Soda Alumina Glass, Journal of Archaeological Science 37 (2010)\n  - Julian Henderson: Ancient Glass: An Interdisciplinary Exploration (Cambridge, 2013)\n  - Peter Francis Jr.: Asia's Maritime Bead Trade (2002)\n---\n\n# Glass Batch Smelting, Plant-Ash Fluxing & Mineral Colorant Pyrotechnics\n\nWhether South Indian beadmakers made their glass **from raw materials** or **re-melted imported cullet** was long debated; the abundant crucible fragments with adhering glass, frit lumps and colour-streaked wasters from Arikamedu, Kudikadu and Karaikadu now show primary glass production in the region, with composition tied to local raw materials.\n\n### 1. Batch and Fritting\n- The **batch** is (a) a silica source — crushed **quartz pebbles or coastal/riverine sand** rich in feldspar, which brings the high alumina; (b) an **alkali flux** — either **mineral soda (reh / uvar-mann efflorescence, Na₂CO₃·Na₂SO₄ salts scraped from saline soils)** or **plant ash (saambal) of salt-tolerant halophytes** (*Salicornia*, *Suaeda*, marsh glassworts of the neythal coast); (c) a little lime, often entering as an impurity of the sand or ash.\n- The batch is first **fritted** at ~750–850 °C — a solid-state reaction in shallow clay pans that drives off CO₂ and SO₃ — then crushed and charged into crucibles.\n\n### 2. Founding Temperatures and Atmospheres\n- Soda-alumina glass needs **~1,100–1,250 °C** to found and fine; the beehive furnace was fired with wood and charcoal and blown by **bellows (thuruthi / துருத்தி)** to reach it.\n- **Plant-ash versus mineral soda**: plant-ash glass carries **MgO and K₂O > 1.5 %**; most Indo-Pacific beads have **MgO and K₂O < 1.5 %**, signalling **mineral soda** — so the \"plant-ash\" recipe is a minority (v-Na-Ca) type, while the dominant South Indian glass is a low-magnesia mineral-soda glass.\n\n### 3. Colorant Pyrotechnics (Redox Control)\n- **Copper**: under oxidising flame Cu²⁺ gives **turquoise / transparent blue-green**; under strongly **reducing** conditions copper precipitates as **cuprite (Cu₂O) or metallic Cu nanocrystals** giving the opaque **brick red-brown \"Indian red\" (mutisalah)** — the hallmark colour of the trade.\n- **Iron**: Fe²⁺/Fe³⁺ balance gives **bottle green, amber and black**; reduced iron with sulphur gives amber \"ferri-sulphide\" brown.\n- **Cobalt**: < 0.1 % CoO gives **deep cobalt blue**, typically accompanied by manganese and iron from the ore.\n- **Opacifiers**: **lead-tin yellow (PbSnO₃, type II)** for opaque yellow, **calcium antimonate** or tin oxide for white; manganese for purple/black.\n- Colour was controlled by **charging, damper and fuel management** — opening the port oxidises, closing it and adding green wood reduces.\n"
  },
  {
    "slug": "concept-indopacific-monochrome-glass-bead-trade-network-and-maritime-dispersal",
    "file": "concept-indopacific-monochrome-glass-bead-trade-network-and-maritime-dispersal.md",
    "category": "concept",
    "name_en": "Indo-Pacific Monochrome Glass Bead Trade Network & Maritime Dispersal",
    "name_ta": "இந்தோ-பசிபிக் ஒற்றைநிறக் கண்ணாடி மணி வணிக வலையமைப்பும் கடல்வழிப் பரவலும்",
    "era": "Sangam Era to Medieval Era",
    "year_start": -300,
    "year_end": 1500,
    "thinai": "neythal",
    "summary_en": "Peter Francis Jr.'s Indo-Pacific bead model: Arikamedu as the first lada drawn-bead centre from the 2nd century BCE with migrating beadmakers founding Mantai, Khlong Thom, Kuala Selinsing, Oc Eo, Takuapa, Sungai Mas and Palembang; heirloom mutisalah, muti tanah and muti haba bridewealth beads of Timor, Flores and Sumba; Han Hepu and Guangzhou tombs, Korean Mahan and Silla burials, Japanese Yayoi and Kofun; African trade-wind beads at Unguja Ukuu, Chibuene, Kilwa, K2 and Mapungubwe with Wood's Zhizo series; monsoon dispersal.",
    "summary_ta": "பீட்டர் பிரான்சிஸ் முன்வைத்த இந்தோ-பசிபிக் மணி மாதிரி: அரிக்கமேட்டிலிருந்து மாந்தை, க்லாங் தோம், ஓக் எயோ, சுங்கை மாஸ் வரை மணி செய்வோர் இடம்பெயர்தல்; திமோர் மற்றும் சும்பாவின் முத்திசலா மணமகள் சீர் மணிகள்; ஹான் சீனா, கொரியா, யப்பான் கல்லறைகள்; ஆப்பிரிக்காவின் வணிகக் காற்று மணிகள்; பருவக்காற்று வழிப் பரவல்.",
    "sources": [
      "Peter Francis Jr.: Asia's Maritime Bead Trade, 300 B.C. to the Present (2002)",
      "Marilee Wood: Interconnections: Glass Beads and Trade in Southern and Eastern Africa and the Indian Ocean, 7th to 16th centuries AD (Uppsala, 2012)",
      "Alison Carter: The Production and Exchange of Glass and Stone Beads in Southeast Asia (Asian Perspectives, 2016)"
    ],
    "content": "---\nslug: concept-indopacific-monochrome-glass-bead-trade-network-and-maritime-dispersal\ncategory: concept\nname_en: Indo-Pacific Monochrome Glass Bead Trade Network & Maritime Dispersal\nname_ta: இந்தோ-பசிபிக் ஒற்றைநிறக் கண்ணாடி மணி வணிக வலையமைப்பும் கடல்வழிப் பரவலும்\nera: Sangam Era to Medieval Era\nyear_start: -300\nyear_end: 1500\nthinai: neythal\nsummary_en: Peter Francis Jr.'s Indo-Pacific bead model: Arikamedu as the first lada drawn-bead centre from the 2nd century BCE with migrating beadmakers founding Mantai, Khlong Thom, Kuala Selinsing, Oc Eo, Takuapa, Sungai Mas and Palembang; heirloom mutisalah, muti tanah and muti haba bridewealth beads of Timor, Flores and Sumba; Han Hepu and Guangzhou tombs, Korean Mahan and Silla burials, Japanese Yayoi and Kofun; African trade-wind beads at Unguja Ukuu, Chibuene, Kilwa, K2 and Mapungubwe with Wood's Zhizo series; monsoon dispersal.\nsummary_ta: பீட்டர் பிரான்சிஸ் முன்வைத்த இந்தோ-பசிபிக் மணி மாதிரி: அரிக்கமேட்டிலிருந்து மாந்தை, க்லாங் தோம், ஓக் எயோ, சுங்கை மாஸ் வரை மணி செய்வோர் இடம்பெயர்தல்; திமோர் மற்றும் சும்பாவின் முத்திசலா மணமகள் சீர் மணிகள்; ஹான் சீனா, கொரியா, யப்பான் கல்லறைகள்; ஆப்பிரிக்காவின் வணிகக் காற்று மணிகள்; பருவக்காற்று வழிப் பரவல்.\nsources:\n  - Peter Francis Jr.: Asia's Maritime Bead Trade, 300 B.C. to the Present (2002)\n  - Marilee Wood: Interconnections: Glass Beads and Trade in Southern and Eastern Africa and the Indian Ocean, 7th to 16th centuries AD (Uppsala, 2012)\n  - Alison Carter: The Production and Exchange of Glass and Stone Beads in Southeast Asia (Asian Perspectives, 2016)\n---\n\n# Indo-Pacific Monochrome Glass Bead Trade Network & Maritime Dispersal\n\nPeter Francis Jr. coined the term **\"Indo-Pacific beads\"** for the small monochrome drawn glass beads made by the lada technique, and argued that **Arikamedu was their first great centre** (c. 2nd century BCE), from which the craft was carried by migrating beadmakers to **Mantai (Sri Lanka)**, **Khlong Thom and Kuala Selinsing (Malay Peninsula)**, **Oc Eo (Mekong delta)**, **Takuapa**, and later **Sungai Mas (Kedah)** and **Srivijaya Palembang**. He counted over a dozen Indo-Pacific bead-making sites spanning 1,500 years.\n\n### 1. Mutisalah and the Eastern Archipelago\n- In **Timor, Flores, Sumba and the Lesser Sundas** opaque brick-red Indo-Pacific beads are the heirloom **mutisalah** (\"false pearl\" / *muti salah*), still exchanged as bridewealth; orange and yellow varieties are *muti tanah* and *muti haba*. Their copper-red chemistry matches South Indian and Southeast Asian m-Na-Al glass.\n\n### 2. China, Korea and Japan\n- Indo-Pacific beads occur in **Han dynasty Guangzhou and Hepu (Guangxi)** tombs, in **Korean Mahan and Silla burials** (Korea alone has yielded hundreds of thousands), and in **Japanese Yayoi and Kofun** contexts — the \"**southern maritime silk road**\".\n\n### 3. Africa: Trade-Wind Beads\n- On the East African coast they are \"**trade-wind beads**\" (Francis): found at **Unguja Ukuu (Zanzibar), Chibuene (Mozambique), Kilwa, and the Limpopo states of K2 and Mapungubwe**, where \"East Coast Indo-Pacific\" series (Wood's Zhizo, K2 and Mapungubwe series) date the gold and ivory trade of the 8th–13th centuries.\n\n### 4. The Monsoon Engine\n- Dispersal followed the **monsoon circuit**: south-west monsoon outbound from the Coromandel to Sri Lanka and the Isthmus of Kra; north-east monsoon return. Beads were ballast-light, high-value per kilo, and ideal for **barter at landfall**.\n"
  },
  {
    "slug": "concept-ancient-tamil-glass-chemical-composition-high-alumina-soda-silica-mineralogy",
    "file": "concept-ancient-tamil-glass-chemical-composition-high-alumina-soda-silica-mineralogy.md",
    "category": "concept",
    "name_en": "Ancient Tamil Glass Chemical Composition: High-Alumina Soda-Silica (HASS) Mineralogy",
    "name_ta": "பண்டைத் தமிழ்க் கண்ணாடியின் வேதியியல் கூறு: உயர் அலுமினா சோடா-சிலிக்கா கனிமவியல்",
    "era": "Sangam Era",
    "year_start": -300,
    "year_end": 500,
    "thinai": "neythal",
    "summary_en": "Dussubieux and Gratuze LA-ICP-MS chemistry of mineral-soda high-alumina m-Na-Al HASS glass: SiO2 60 to 70 percent, Na2O 14 to 20 percent, Al2O3 5 to 15 percent from feldspathic granitic sand, MgO and K2O below 1.5 percent ruling out plant ash, elevated uranium, zirconium, barium and rare earths with high U/Th from zircon and monazite heavy-mineral sands; m-Na-Al 1 low-uranium high-barium South Indian and Sri Lankan subgroup versus m-Na-Al 2 high-uranium; v-Na-Ca and m-K-Al potash glass families; viscosity favouring tube drawing.",
    "summary_ta": "டுசுபியூ, கிராட்யூஸ் ஆய்வில் தமிழ்க் கண்ணாடி: சிலிக்கா 60–70%, சோடா 14–20%, அலுமினா 5–15% ஃபெல்ட்ஸ்பார் மணலிலிருந்து; மெக்னீசியா, பொட்டாஷ் 1.5%க்குக் குறைவு — கனிமச் சோடா; சிர்கான், மோனசைட் மணலிலிருந்து யுரேனியம், சிர்கோனியம், பேரியம் மிகுதி; m-Na-Al 1, m-Na-Al 2 துணைக் குழுக்கள்.",
    "sources": [
      "Laure Dussubieux, Bernard Gratuze and Maryse Blet-Lemarquand: Mineral Soda Alumina Glass: Occurrence and Meaning, Journal of Archaeological Science 37 (2010)",
      "Laure Dussubieux: Glass Beads in the Indian Ocean Trade, in Begley et al., The Ancient Port of Arikamedu Vol. II (2004)",
      "Julian Henderson: Ancient Glass (2013)"
    ],
    "content": "---\nslug: concept-ancient-tamil-glass-chemical-composition-high-alumina-soda-silica-mineralogy\ncategory: concept\nname_en: Ancient Tamil Glass Chemical Composition: High-Alumina Soda-Silica (HASS) Mineralogy\nname_ta: பண்டைத் தமிழ்க் கண்ணாடியின் வேதியியல் கூறு: உயர் அலுமினா சோடா-சிலிக்கா கனிமவியல்\nera: Sangam Era\nyear_start: -300\nyear_end: 500\nthinai: neythal\nsummary_en: Dussubieux and Gratuze LA-ICP-MS chemistry of mineral-soda high-alumina m-Na-Al HASS glass: SiO2 60 to 70 percent, Na2O 14 to 20 percent, Al2O3 5 to 15 percent from feldspathic granitic sand, MgO and K2O below 1.5 percent ruling out plant ash, elevated uranium, zirconium, barium and rare earths with high U/Th from zircon and monazite heavy-mineral sands; m-Na-Al 1 low-uranium high-barium South Indian and Sri Lankan subgroup versus m-Na-Al 2 high-uranium; v-Na-Ca and m-K-Al potash glass families; viscosity favouring tube drawing.\nsummary_ta: டுசுபியூ, கிராட்யூஸ் ஆய்வில் தமிழ்க் கண்ணாடி: சிலிக்கா 60–70%, சோடா 14–20%, அலுமினா 5–15% ஃபெல்ட்ஸ்பார் மணலிலிருந்து; மெக்னீசியா, பொட்டாஷ் 1.5%க்குக் குறைவு — கனிமச் சோடா; சிர்கான், மோனசைட் மணலிலிருந்து யுரேனியம், சிர்கோனியம், பேரியம் மிகுதி; m-Na-Al 1, m-Na-Al 2 துணைக் குழுக்கள்.\nsources:\n  - Laure Dussubieux, Bernard Gratuze and Maryse Blet-Lemarquand: Mineral Soda Alumina Glass: Occurrence and Meaning, Journal of Archaeological Science 37 (2010)\n  - Laure Dussubieux: Glass Beads in the Indian Ocean Trade, in Begley et al., The Ancient Port of Arikamedu Vol. II (2004)\n  - Julian Henderson: Ancient Glass (2013)\n---\n\n# Ancient Tamil Glass Chemical Composition: High-Alumina Soda-Silica (HASS) Mineralogy\n\nLaser-ablation ICP-MS work by **Laure Dussubieux and Bernard Gratuze** on beads from Arikamedu, Kudikadu, Karaikadu, Alagankulam, Mantai and Southeast Asia defined a family of glass that is chemically unlike Roman natron glass or Mesopotamian plant-ash glass: **mineral-soda high-alumina glass (m-Na-Al)**, here called **high-alumina soda-silica (HASS)** glass.\n\n### 1. The Compositional Fingerprint\n- **SiO₂ ~ 60–70 %**, **Na₂O ~ 14–20 %**, **Al₂O₃ 5–15 %** (Roman natron glass has only ~2.5 %), **CaO and MgO low (< 3 % and < 1.5 %)**, **K₂O < 1.5 %**.\n- The high **alumina** comes from **feldspathic / granitic sand** of South Indian river beds; the low magnesia and potash rule out halophyte plant ash as the main flux and point to **mineral soda (reh efflorescence)**.\n- **Trace-element signature**: elevated **uranium (U), zirconium (Zr), barium (Ba) and rare-earth elements**, and a high **U/Th** ratio — inherited from **zircon and monazite heavy-mineral sands** of the Tamil and Kerala coasts. This makes the glass geochemically \"addressable\".\n\n### 2. Sub-Groups (Dussubieux 2010)\n- **m-Na-Al 1** — low U, high Ba/Sr: associated with **South India and Sri Lanka** (Arikamedu, Mantai), c. 4th c. BCE – 4th c. CE.\n- **m-Na-Al 2** — high U, low Ba: Southeast Asian and later medieval.\n- **v-Na-Ca** (plant-ash soda-lime) and **m-K-Al / m-K-Ca-Al potash glass** (high K₂O, 15–20 %) form other Asian families; potash glass dominates early Southeast Asian (Khao Sam Kaeo, Ban Don Ta Phet) and Han Chinese contexts.\n\n### 3. Why It Matters\n- Because the sands are local, HASS composition lets archaeometrists **source a bead in Korea, Zanzibar or Java back to a South Indian/Sri Lankan glass workshop**, and test Francis's diffusion model against independent chemistry.\n- The high alumina raises viscosity and working temperature, which actually **favours tube drawing**: a stiff, slow-setting glass holds a continuous bore during the lada pull.\n"
  },
  {
    "slug": "concept-sangam-literature-descriptions-of-sparkling-gem-and-glass-ornaments",
    "file": "concept-sangam-literature-descriptions-of-sparkling-gem-and-glass-ornaments.md",
    "category": "concept",
    "name_en": "Sangam Literature Descriptions of Sparkling Gem & Glass Ornaments",
    "name_ta": "சங்க இலக்கியத்தில் ஒளிரும் மணி மற்றும் கண்ணாடி அணிகலன்கள் பற்றிய வருணனைகள்",
    "era": "Sangam Era",
    "year_start": -300,
    "year_end": 300,
    "thinai": "neythal",
    "summary_en": "Sangam bead vocabulary: mani, manikkam, pavazham coral, muththu pearl, kaazh and kovai bead strings, the mekalai multi-strand girdle with kinkini bells, kaazhakam bead-shops and pal-mani niram-kezhu mani coloured strings read as glass; Pattinappalai's Puhar import list of gems, gold, pearl of the southern sea and coral of the eastern sea; Maduraikkanji mani-vinaignar bead-workers; Silappatikaram Maruvurppakkam gem and bead sellers; neythal heroines' glittering mani girdles.",
    "summary_ta": "சங்க இலக்கியத்தில் மணி, மாணிக்கம், பவளம், முத்து, காழ், கோவை, மேகலை, கிண்கிணி; பட்டினப்பாலையில் புகார்த் துறைமுக இறக்குமதிகள்; மதுரைக்காஞ்சியில் மணிவினைஞர்; சிலப்பதிகாரத்தில் மருவூர்ப்பாக்கத்து மணி விற்போர்; பல்நிற மணிகள் கண்ணாடி மணிகளாக இருக்கலாம்.",
    "sources": [
      "Pattinappalai of Kadiyalur Uruttirankannanar (Pattuppattu)",
      "Maduraikkanji of Mangudi Maruthanar (Pattuppattu)",
      "Silappatikaram of Ilango Adigal, Puhar Kandam",
      "K. Rajan: Early Writing System: A Journey from Graffiti to Brahmi (2015)"
    ],
    "content": "---\nslug: concept-sangam-literature-descriptions-of-sparkling-gem-and-glass-ornaments\ncategory: concept\nname_en: Sangam Literature Descriptions of Sparkling Gem & Glass Ornaments\nname_ta: சங்க இலக்கியத்தில் ஒளிரும் மணி மற்றும் கண்ணாடி அணிகலன்கள் பற்றிய வருணனைகள்\nera: Sangam Era\nyear_start: -300\nyear_end: 300\nthinai: neythal\nsummary_en: Sangam bead vocabulary: mani, manikkam, pavazham coral, muththu pearl, kaazh and kovai bead strings, the mekalai multi-strand girdle with kinkini bells, kaazhakam bead-shops and pal-mani niram-kezhu mani coloured strings read as glass; Pattinappalai's Puhar import list of gems, gold, pearl of the southern sea and coral of the eastern sea; Maduraikkanji mani-vinaignar bead-workers; Silappatikaram Maruvurppakkam gem and bead sellers; neythal heroines' glittering mani girdles.\nsummary_ta: சங்க இலக்கியத்தில் மணி, மாணிக்கம், பவளம், முத்து, காழ், கோவை, மேகலை, கிண்கிணி; பட்டினப்பாலையில் புகார்த் துறைமுக இறக்குமதிகள்; மதுரைக்காஞ்சியில் மணிவினைஞர்; சிலப்பதிகாரத்தில் மருவூர்ப்பாக்கத்து மணி விற்போர்; பல்நிற மணிகள் கண்ணாடி மணிகளாக இருக்கலாம்.\nsources:\n  - Pattinappalai of Kadiyalur Uruttirankannanar (Pattuppattu)\n  - Maduraikkanji of Mangudi Maruthanar (Pattuppattu)\n  - Silappatikaram of Ilango Adigal, Puhar Kandam\n  - K. Rajan: Early Writing System: A Journey from Graffiti to Brahmi (2015)\n---\n\n# Sangam Literature Descriptions of Sparkling Gem & Glass Ornaments\n\nSangam poetry uses **mani (மணி)** for any bright bead — gem, glass or pearl — and describes strings, girdles and anklets of them as markers of beauty, wealth and coastal trade.\n\n### 1. Vocabulary\n- **Mani (மணி)** — bead, gem; **manikkam** — ruby; **pavazham (பவளம்)** — coral; **muththu** — pearl; **kaazh (காழ்)** — a strung bead or seed; **kovai (கோவை)** — a string or garland of beads.\n- **Mekalai (மேகலை)** — the multi-strand bead girdle of women, with **kaasu-maalai** coin strings and the jingling **kinkini (கிண்கிணி)** bells; **kaazhakam** — the bead-shop.\n- The commentators gloss **pal-mani** (\"many beads\") and **niram-kezhu mani** (\"coloured beads\") strings that cannot be precious stones in such quantity — plausibly glass.\n\n### 2. Key Passages\n- **Pattinappalai** (Kadiyalur Uruttirankannanar) lists the imports landed at **Kaveripoompattinam / Puhar**: horses by sea, black pepper by cart, **\"gems and gold from the northern mountain\"**, **sandal and akil**, **pearl from the southern sea and coral from the eastern sea** — a catalogue in which beads and gems are core cargo.\n- **Maduraikkanji** describes **mani-vinaignar** (bead-workers) and the **kaazhakam** stalls of the Madurai night market selling strung beads.\n- **Silappatikaram** (Puhar Kandam, Indira Vizhavu) describes the **Maruvurppakkam** quarter with sellers of **pavazham, mani and muththu**, and the bead-drilling and gem-testing artisans (*mani-kaarar*).\n- **Akananuru and Narrinai** neythal poems give fisherwomen **coral and shell bead** strings and heroines' girdles of **\"glittering mani\"**.\n\n### 3. Archaeological Correlation\n- Sangam vocabulary matches the excavated material: carnelian, beryl and quartz from Kodumanal; shell from Korkai; and the **glass mani** of Arikamedu, Kaveripoompattinam, Alagankulam and Keezhadi — the poems' \"many coloured beads\" are best read as the drawn glass beads made by the million on the Coromandel coast.\n"
  },
  {
    "slug": "artifact-clay-glass-annealing-troughs-mandrels-and-perforated-bead-sorters",
    "file": "artifact-clay-glass-annealing-troughs-mandrels-and-perforated-bead-sorters.md",
    "category": "artifact",
    "name_en": "Clay Glass-Annealing Troughs, Mandrels & Perforated Bead Sorters",
    "name_ta": "களிமண் கண்ணாடி பதனிடு தொட்டிகள், இழுப்புக் கம்பிகள் மற்றும் துளையிட்ட மணிச் சல்லடைகள்",
    "era": "Sangam Era",
    "year_start": -300,
    "year_end": 300,
    "thinai": "neythal",
    "summary_en": "Arikamedu bead workshop toolkit from Wheeler, Casal and Begley Trench AA and Area C: vitrified beehive tank-furnace lining with glassy skin and husk-tempered luting, pathanidu thottil clay annealing troughs for slow cooling of drawn tube, pointed iron lada mandrels attested by iron-oxide stains inside perforations and cone-shaped lada-tip tube ends, clay-coated mandrels with ash separating slip, kokki hooks and tongs, perforated sherd plaques with graded holes as bead sorters and sieves, grooved sandstone rubbers, cane-cutting blocks, fused doubles and collapsed-bore wasters.",
    "summary_ta": "அரிக்கமேட்டு மணிப்பட்டறைக் கருவிகள்: கண்ணாடிப் பூச்சுள்ள உலைச் சுவர்த் துண்டுகள், மெதுவாகக் குளிர்விக்கும் களிமண் பதனிடு தொட்டிகள், இரும்பு லாடா இழுப்புக் கம்பிகள், கொக்கிகள், அளவு வாரியான துளைகள் கொண்ட ஓட்டுச் சல்லடைகள், மெருகேற்றும் கற்கள், ஒட்டிய இரட்டை மணிக் கழிவுகள்.",
    "sources": [
      "R.E.M. Wheeler et al.: Arikamedu, Ancient India 2 (1946)",
      "Jean-Marie Casal: Fouilles de Virampatnam-Arikamedu (Paris, 1949)",
      "Peter Francis Jr.: Bead Making at Arikamedu and Beyond, World Archaeology 23.1 (1991)",
      "Vimala Begley et al.: The Ancient Port of Arikamedu Vol. II (2004)"
    ],
    "content": "---\nslug: artifact-clay-glass-annealing-troughs-mandrels-and-perforated-bead-sorters\ncategory: artifact\nname_en: Clay Glass-Annealing Troughs, Mandrels & Perforated Bead Sorters\nname_ta: களிமண் கண்ணாடி பதனிடு தொட்டிகள், இழுப்புக் கம்பிகள் மற்றும் துளையிட்ட மணிச் சல்லடைகள்\nera: Sangam Era\nyear_start: -300\nyear_end: 300\nthinai: neythal\nsummary_en: Arikamedu bead workshop toolkit from Wheeler, Casal and Begley Trench AA and Area C: vitrified beehive tank-furnace lining with glassy skin and husk-tempered luting, pathanidu thottil clay annealing troughs for slow cooling of drawn tube, pointed iron lada mandrels attested by iron-oxide stains inside perforations and cone-shaped lada-tip tube ends, clay-coated mandrels with ash separating slip, kokki hooks and tongs, perforated sherd plaques with graded holes as bead sorters and sieves, grooved sandstone rubbers, cane-cutting blocks, fused doubles and collapsed-bore wasters.\nsummary_ta: அரிக்கமேட்டு மணிப்பட்டறைக் கருவிகள்: கண்ணாடிப் பூச்சுள்ள உலைச் சுவர்த் துண்டுகள், மெதுவாகக் குளிர்விக்கும் களிமண் பதனிடு தொட்டிகள், இரும்பு லாடா இழுப்புக் கம்பிகள், கொக்கிகள், அளவு வாரியான துளைகள் கொண்ட ஓட்டுச் சல்லடைகள், மெருகேற்றும் கற்கள், ஒட்டிய இரட்டை மணிக் கழிவுகள்.\nsources:\n  - R.E.M. Wheeler et al.: Arikamedu, Ancient India 2 (1946)\n  - Jean-Marie Casal: Fouilles de Virampatnam-Arikamedu (Paris, 1949)\n  - Peter Francis Jr.: Bead Making at Arikamedu and Beyond, World Archaeology 23.1 (1991)\n  - Vimala Begley et al.: The Ancient Port of Arikamedu Vol. II (2004)\n---\n\n# Clay Glass-Annealing Troughs, Mandrels & Perforated Bead Sorters\n\nThe beadmaker's toolkit at Arikamedu is known from **furnace debris, tool fragments and process waste** rather than intact furnaces: Wheeler's 1945 \"Southern Sector\" and Casal's 1947–50 trenches, and Begley's 1989–92 Trench AA and Area C deposits, yielded the material below.\n\n### 1. Furnace and Annealing Structures\n- **Vitrified clay furnace lining** — slabs of fired clay with a glossy, bubbled, greenish glass skin on one face, from small **beehive tank furnaces**; some fragments carry **finger-smoothed walls and luting** of rice husk-tempered clay.\n- **Annealing troughs (pathanidu thottil)** — shallow, rectangular, open-ended clay channels laid in front of or on the shoulder of the furnace, into which the drawn tube or freshly heat-rounded beads were tipped to cool slowly in residual heat, relieving thermal stress so the thin-walled beads did not crack.\n\n### 2. Mandrels and Drawing Tools\n- **Iron drawing mandrels (lada)** — the pointed, tapering iron rods that create the bore; at Arikamedu their use is attested mostly by **iron-oxide stains inside bead perforations** and by tube waste with a characteristic **cone-shaped closed end** (\"lada tip\").\n- **Copper-alloy and iron wires** for the minority of **wound beads**, and **clay-coated mandrels** whose separating slip of clay and ash is preserved as a whitish crust inside the holes.\n- **Hooks (kokki)** and **tongs** of iron for catching and pulling the gather.\n\n### 3. Sorting and Finishing\n- **Perforated bead sorters** — **sherds and clay plaques pierced with rows of graded holes**, and perforated pots used as **sieves**: beads were shaken through so that only those below a given diameter passed, producing the remarkably uniform size classes of Arikamedu strings.\n- **Grooved sandstone and laterite rubbers** for polishing, and **cane-cutting blocks** with dense chop marks.\n\n### 4. Waste as Evidence\n- **Tube (\"cane\") fragments**, **drips and threads** of glass, **mis-cut doubles** (two beads fused), **collapsed-bore wasters** and **unrounded sharp segments** are the decisive proof that drawn beads were made — not merely traded — at the site.\n"
  },
  {
    "slug": "artifact-indopacific-glass-beads-mosaic-eye-beads-and-glass-cullet-crucibles",
    "file": "artifact-indopacific-glass-beads-mosaic-eye-beads-and-glass-cullet-crucibles.md",
    "category": "artifact",
    "name_en": "Indo-Pacific Glass Beads, Mosaic Eye Beads & Glass-Cullet Crucibles",
    "name_ta": "இந்தோ-பசிபிக் கண்ணாடி மணிகள், பல்வண்ணக் கண் மணிகள் மற்றும் கண்ணாடித் துண்டு உருக்குக் குடுவைகள்",
    "era": "Sangam Era",
    "year_start": -300,
    "year_end": 300,
    "thinai": "neythal",
    "summary_en": "Arikamedu bead and crucible assemblage: Indo-Pacific monochrome beads under 6 millimetres in about 20 standard colours led by opaque red-brown mutisalah, orange, yellow, cobalt dark blue and copper turquoise with parallel bubble striations and heat-rounded or stepped ends; polychrome stratified eye beads, mosaic millefiori face and chequer beads, gold-foil sandwich glass beads and Roman Alexandrian mosaic imports; thick-walled clay crucibles with vesicular melt-line rims, partly melted cullet including Roman blue-green vessel shards, raw glass blocks and frit lumps with unreacted quartz.",
    "summary_ta": "அரிக்கமேட்டு மணிகள்: 6 மி.மீ.க்குக் குறைவான செம்பழுப்பு, ஆரஞ்சு, மஞ்சள், கோபால்ட் நீலம், நீலப்பச்சை ஒற்றைநிற மணிகள்; வளையக் கண் மணிகள், பல்வண்ண மொசைக் மணிகள், தங்கத்தகடு இடைவைத்த கண்ணாடி மணிகள்; கண்ணாடி ஒட்டிய களிமண் குடுவைகள், உருக்குவதற்கான உரோமானியக் கண்ணாடித் துண்டுகள்.",
    "sources": [
      "Peter Francis Jr.: Beads and Bead Trade in South India, in Begley et al., The Ancient Port of Arikamedu Vol. II (2004)",
      "R.E.M. Wheeler et al.: Arikamedu, Ancient India 2 (1946)",
      "E. Marianne Stern: Early Roman Export Glass in India, in Rome and India: The Ancient Sea Trade (1991)"
    ],
    "content": "---\nslug: artifact-indopacific-glass-beads-mosaic-eye-beads-and-glass-cullet-crucibles\ncategory: artifact\nname_en: Indo-Pacific Glass Beads, Mosaic Eye Beads & Glass-Cullet Crucibles\nname_ta: இந்தோ-பசிபிக் கண்ணாடி மணிகள், பல்வண்ணக் கண் மணிகள் மற்றும் கண்ணாடித் துண்டு உருக்குக் குடுவைகள்\nera: Sangam Era\nyear_start: -300\nyear_end: 300\nthinai: neythal\nsummary_en: Arikamedu bead and crucible assemblage: Indo-Pacific monochrome beads under 6 millimetres in about 20 standard colours led by opaque red-brown mutisalah, orange, yellow, cobalt dark blue and copper turquoise with parallel bubble striations and heat-rounded or stepped ends; polychrome stratified eye beads, mosaic millefiori face and chequer beads, gold-foil sandwich glass beads and Roman Alexandrian mosaic imports; thick-walled clay crucibles with vesicular melt-line rims, partly melted cullet including Roman blue-green vessel shards, raw glass blocks and frit lumps with unreacted quartz.\nsummary_ta: அரிக்கமேட்டு மணிகள்: 6 மி.மீ.க்குக் குறைவான செம்பழுப்பு, ஆரஞ்சு, மஞ்சள், கோபால்ட் நீலம், நீலப்பச்சை ஒற்றைநிற மணிகள்; வளையக் கண் மணிகள், பல்வண்ண மொசைக் மணிகள், தங்கத்தகடு இடைவைத்த கண்ணாடி மணிகள்; கண்ணாடி ஒட்டிய களிமண் குடுவைகள், உருக்குவதற்கான உரோமானியக் கண்ணாடித் துண்டுகள்.\nsources:\n  - Peter Francis Jr.: Beads and Bead Trade in South India, in Begley et al., The Ancient Port of Arikamedu Vol. II (2004)\n  - R.E.M. Wheeler et al.: Arikamedu, Ancient India 2 (1946)\n  - E. Marianne Stern: Early Roman Export Glass in India, in Rome and India: The Ancient Sea Trade (1991)\n---\n\n# Indo-Pacific Glass Beads, Mosaic Eye Beads & Glass-Cullet Crucibles\n\n### 1. Indo-Pacific Monochrome Beads\n- **Size**: overwhelmingly **< 6 mm** diameter, many 2–4 mm (\"seed\" size); **shapes**: short cylinder, oblate, barrel and \"tube\".\n- **Colours (Arikamedu frequency order)**: opaque **red-brown (mutisalah)**, **opaque orange**, **opaque yellow**, **translucent dark blue (cobalt)**, **turquoise/light blue (copper)**, **green**, **black**, **white**, **purple/violet** — Francis catalogued some **20 standard colours**.\n- **Diagnostics**: drawn bubble striations parallel to the bore, **heat-rounded ends**, and **\"step\" or uneven ends** where the cut was not fully rounded.\n\n### 2. Mosaic, Eye and Gold-Glass Beads\n- A smaller but striking class of **polychrome beads**: **stratified eye beads** with concentric rings of white and blue over a black body; **mosaic (millefiori) face and chequer beads** built from fused cane slices; **gold-foil sandwich glass beads**, where gold leaf is trapped between two layers of clear glass; and **\"tabular\" segmented beads**. Some are **Mediterranean imports** (Roman/Alexandrian mosaic glass) found with amphorae and Arretine ware; others are local imitations.\n- **Glass bangles**, **inlays** and **ring stones (intaglio blanks)** of glass also occur.\n\n### 3. Crucibles and Cullet\n- **Clay crucibles** (thick-walled, tempered, 5–15 cm tall) with **glass adhering to the inner walls and a frothy, vesicular rim line** marking the melt level; **crucible fragments with partly melted cullet** — broken glass, including **Roman blue-green vessel fragments**, collected for re-melting.\n- **Raw glass chunks** (unworked blocks of blue, green and red-brown glass) and **frit lumps** with unreacted quartz grains show the full chain from batch to bead.\n\n### 4. Counting\n- Begley's team recovered **thousands of beads per cubic metre** in workshop fills; Wheeler's report already noted beads \"**in astonishing numbers**\". Arikamedu beads are the reference collection for identifying the type anywhere in the Indo-Pacific.\n"
  },
  {
    "slug": "place-arikamedu-ancient-maritime-glass-bead-manufactory-haven",
    "file": "place-arikamedu-ancient-maritime-glass-bead-manufactory-haven.md",
    "category": "place",
    "name_en": "Arikamedu: Ancient Maritime Glass-Bead Manufactory Haven",
    "name_ta": "அரிக்கமேடு: பண்டைக் கடல்சார் கண்ணாடி மணித் தொழிற்கூடத் துறைமுகம்",
    "era": "Sangam Era",
    "year_start": -300,
    "year_end": 700,
    "thinai": "neythal",
    "summary_en": "Arikamedu on the Ariyankuppam river near Virampatnam 4 km south of Puducherry: Jouveau-Dubreuil and Faucheux finds, Mortimer Wheeler's 1945 ASI excavation of the Northern Sector brick warehouse and Southern Sector dyeing tanks dated by Arretine terra sigillata, Jean-Marie Casal's 1947 to 1950 French trenches, Vimala Begley's 1989 to 1992 Pennsylvania-Pondicherry excavation showing 2nd century BCE to 8th century CE occupation; glass and carnelian bead factory mounds, shell bangles, Rouletted Ware, Arretine potters' stamps, Dressel 2-4 amphorae, Tamil-Brahmi graffiti; identified with Poduke.",
    "summary_ta": "புதுச்சேரிக்குத் தெற்கே அரியாங்குப்பம் ஆற்றங்கரையில் வீராம்பட்டினம் அருகே அரிக்கமேடு; 1945ல் வீலர், 1947–50ல் காசல், 1989–92ல் விமலா பெக்லி அகழ்வாய்வுகள்; கி.மு. 2ஆம் நூற்றாண்டு முதல் கி.பி. 8ஆம் நூற்றாண்டு வரை குடியிருப்பு; கண்ணாடி மற்றும் சூதுபவள மணித் தொழிற்கூடம்; அரிட்டைன் மட்கலம், மதுக்குடுவைகள்; பொதுகே என அடையாளம்.",
    "sources": [
      "R.E.M. Wheeler, A. Ghosh and Krishna Deva: Arikamedu: An Indo-Roman Trading-Station on the East Coast of India, Ancient India 2 (1946)",
      "Jean-Marie Casal: Fouilles de Virampatnam-Arikamedu (Paris, 1949)",
      "Vimala Begley et al.: The Ancient Port of Arikamedu: New Excavations and Researches 1989-1992, Vols. I-II (1996, 2004)"
    ],
    "content": "---\nslug: place-arikamedu-ancient-maritime-glass-bead-manufactory-haven\ncategory: place\nname_en: Arikamedu: Ancient Maritime Glass-Bead Manufactory Haven\nname_ta: அரிக்கமேடு: பண்டைக் கடல்சார் கண்ணாடி மணித் தொழிற்கூடத் துறைமுகம்\nera: Sangam Era\nyear_start: -300\nyear_end: 700\nthinai: neythal\nsummary_en: Arikamedu on the Ariyankuppam river near Virampatnam 4 km south of Puducherry: Jouveau-Dubreuil and Faucheux finds, Mortimer Wheeler's 1945 ASI excavation of the Northern Sector brick warehouse and Southern Sector dyeing tanks dated by Arretine terra sigillata, Jean-Marie Casal's 1947 to 1950 French trenches, Vimala Begley's 1989 to 1992 Pennsylvania-Pondicherry excavation showing 2nd century BCE to 8th century CE occupation; glass and carnelian bead factory mounds, shell bangles, Rouletted Ware, Arretine potters' stamps, Dressel 2-4 amphorae, Tamil-Brahmi graffiti; identified with Poduke.\nsummary_ta: புதுச்சேரிக்குத் தெற்கே அரியாங்குப்பம் ஆற்றங்கரையில் வீராம்பட்டினம் அருகே அரிக்கமேடு; 1945ல் வீலர், 1947–50ல் காசல், 1989–92ல் விமலா பெக்லி அகழ்வாய்வுகள்; கி.மு. 2ஆம் நூற்றாண்டு முதல் கி.பி. 8ஆம் நூற்றாண்டு வரை குடியிருப்பு; கண்ணாடி மற்றும் சூதுபவள மணித் தொழிற்கூடம்; அரிட்டைன் மட்கலம், மதுக்குடுவைகள்; பொதுகே என அடையாளம்.\nsources:\n  - R.E.M. Wheeler, A. Ghosh and Krishna Deva: Arikamedu: An Indo-Roman Trading-Station on the East Coast of India, Ancient India 2 (1946)\n  - Jean-Marie Casal: Fouilles de Virampatnam-Arikamedu (Paris, 1949)\n  - Vimala Begley et al.: The Ancient Port of Arikamedu: New Excavations and Researches 1989-1992, Vols. I-II (1996, 2004)\n---\n\n# Arikamedu: Ancient Maritime Glass-Bead Manufactory Haven\n\n**Arikamedu (அரிக்கமேடு)** lies on the west bank of the **Ariyankuppam river (an arm of the Gingee / Sankaraparani)**, about 4 km south of Puducherry, beside the village of **Virampatnam (Veerampattinam)**. It is the most famous Indo-Roman site of the Tamil coast and the largest early glass-bead manufactory of South Asia.\n\n### 1. Excavation History\n- **1937–41**: Jouveau-Dubreuil and Father Faucheux collect Roman gems and beads; French Indian scholars note Arretine sherds.\n- **1945**: **Mortimer Wheeler** for the Archaeological Survey of India excavates the **Northern Sector** (a large brick **\"warehouse\"** building ~45 m long) and the **Southern Sector** (**dyeing vats / tanks** and industrial enclosures), dating the site by **Arretine terra sigillata** to the 1st century CE and identifying it as an \"Indo-Roman trading station\".\n- **1947–50**: **Jean-Marie Casal** (French Archaeological Mission) extends the trenches and recognises **pre-Roman occupation**.\n- **1989–92**: **Vimala Begley** (University of Pennsylvania with Pondicherry University) shows occupation from the **2nd century BCE**, a peak in the 1st century BCE – 1st century CE, and continuity to the **7th–8th centuries CE**; and reattributes much of Wheeler's \"Roman\" activity to a long-lived Tamil port.\n\n### 2. Industrial Topography\n- Bead-making debris concentrates in the **southern and central mounds**: glass waste, crucibles, cane fragments and **semi-precious stone (carnelian, agate, quartz) lapidary waste** — Arikamedu was simultaneously a glass and stone bead factory.\n- Other industries: **shell-bangle cutting**, **textile dyeing** in the tank complex, **Rouletted Ware** and **amphora** trade.\n\n### 3. Imports and Identity\n- **Arretine ware** (Italian red-gloss terra sigillata bearing Arretine potters' name-stamps), **Dressel 2–4 wine amphorae** from Campania and Kos, **Mediterranean lamps and glass**, and **Tamil-Brahmi graffiti** on local pottery.\n- Many scholars identify Arikamedu with **Poduke (Ποδούκη)** of the Periplus and Ptolemy — the Tamil *Puduchcheri* / \"new town\".\n"
  },
  {
    "slug": "institution-arikamedu-lapidary-glass-worker-guilds-and-maritime-export-consortia",
    "file": "institution-arikamedu-lapidary-glass-worker-guilds-and-maritime-export-consortia.md",
    "category": "institution",
    "name_en": "Arikamedu Lapidary & Glass-Worker Guilds and Maritime Export Consortia",
    "name_ta": "அரிக்கமேட்டு மணிக்கல் மற்றும் கண்ணாடித் தொழிலாளர் குழுமங்களும் கடல்வழி ஏற்றுமதிக் கூட்டமைப்புகளும்",
    "era": "Sangam Era to Medieval Era",
    "year_start": -300,
    "year_end": 1300,
    "thinai": "neythal",
    "summary_en": "Organisation of Arikamedu beadmaking: Peter Francis Jr.'s hereditary migrating lada beadmaker lineages linking Arikamedu, Mantai, Khlong Thom, Kuala Selinsing and Papanaidupet; furnace teams of master drawer, hook puller, bellows stokers, cutters and women stringers; combined mani-kaarar mani-vinaignar stone and glass workshops with Tamil-Brahmi owner graffiti; export through Sangam vanigar and maasaathuvan merchants and the Manigramam, Ainurruvar Ayyavole, Nanadesi and Tisai-Ayirattu-Ainnurruvar guilds with erivirar guards reaching Takuapa, Barus and Quanzhou.",
    "summary_ta": "அரிக்கமேட்டு மணித் தொழில் அமைப்பு: பரம்பரையாக இடம்பெயர்ந்த லாடா மணி செய்வோர் குலங்கள்; இழுப்பவர், கொக்கியாளர், துருத்தியாளர், வெட்டுவோர், மணி கோப்போர் கொண்ட உலைக் குழு; மணிவினைஞர் கல்லும் கண்ணாடியும் செய்த பட்டறைகள்; மாசாத்துவான், மணிக்கிராமம், ஐந்நூற்றுவர், நானாதேசி வணிகக் குழுமங்கள் வழி ஏற்றுமதி.",
    "sources": [
      "Peter Francis Jr.: Asia's Maritime Bead Trade (2002)",
      "Meera Abraham: Two Medieval Merchant Guilds of South India (1988)",
      "Iravatham Mahadevan: Early Tamil Epigraphy from the Earliest Times to the Sixth Century A.D. (2003)"
    ],
    "content": "---\nslug: institution-arikamedu-lapidary-glass-worker-guilds-and-maritime-export-consortia\ncategory: institution\nname_en: Arikamedu Lapidary & Glass-Worker Guilds and Maritime Export Consortia\nname_ta: அரிக்கமேட்டு மணிக்கல் மற்றும் கண்ணாடித் தொழிலாளர் குழுமங்களும் கடல்வழி ஏற்றுமதிக் கூட்டமைப்புகளும்\nera: Sangam Era to Medieval Era\nyear_start: -300\nyear_end: 1300\nthinai: neythal\nsummary_en: Organisation of Arikamedu beadmaking: Peter Francis Jr.'s hereditary migrating lada beadmaker lineages linking Arikamedu, Mantai, Khlong Thom, Kuala Selinsing and Papanaidupet; furnace teams of master drawer, hook puller, bellows stokers, cutters and women stringers; combined mani-kaarar mani-vinaignar stone and glass workshops with Tamil-Brahmi owner graffiti; export through Sangam vanigar and maasaathuvan merchants and the Manigramam, Ainurruvar Ayyavole, Nanadesi and Tisai-Ayirattu-Ainnurruvar guilds with erivirar guards reaching Takuapa, Barus and Quanzhou.\nsummary_ta: அரிக்கமேட்டு மணித் தொழில் அமைப்பு: பரம்பரையாக இடம்பெயர்ந்த லாடா மணி செய்வோர் குலங்கள்; இழுப்பவர், கொக்கியாளர், துருத்தியாளர், வெட்டுவோர், மணி கோப்போர் கொண்ட உலைக் குழு; மணிவினைஞர் கல்லும் கண்ணாடியும் செய்த பட்டறைகள்; மாசாத்துவான், மணிக்கிராமம், ஐந்நூற்றுவர், நானாதேசி வணிகக் குழுமங்கள் வழி ஏற்றுமதி.\nsources:\n  - Peter Francis Jr.: Asia's Maritime Bead Trade (2002)\n  - Meera Abraham: Two Medieval Merchant Guilds of South India (1988)\n  - Iravatham Mahadevan: Early Tamil Epigraphy from the Earliest Times to the Sixth Century A.D. (2003)\n---\n\n# Arikamedu Lapidary & Glass-Worker Guilds and Maritime Export Consortia\n\nNo guild charter survives from Arikamedu itself, but the organisation of its bead industry can be reconstructed from **ethnoarchaeology (Francis at Papanaidupet), Tamil-Brahmi graffiti, Sangam vocabulary and later South Indian merchant-guild inscriptions**.\n\n### 1. The Craft Household and Lineage\n- Peter Francis Jr. argued that the lada technique was a **closely guarded hereditary skill** held by a **beadmaker caste/lineage** that moved as a body: the near-identical technique at Arikamedu, Mantai, Khlong Thom, Kuala Selinsing and Papanaidupet implies **migrating craft communities** rather than diffusion of an idea.\n- A furnace needs a **team of 4–6** — the **master drawer** at the lada, a **puller** with the hook, **stokers/bellows-men**, **cutters** and **sorters/stringers** (often women and children) — so the unit of production was a **household or lineage workshop**, not a lone artisan.\n\n### 2. Lapidary-Glass Integration\n- At Arikamedu glass beads and **carnelian, agate and quartz beads** were made in the same quarters, suggesting combined **mani-kaarar / mani-vinaignar** (bead-worker) groups who drilled stone and drew glass. Tamil-Brahmi potsherd graffiti at the site include personal names and possibly **owner marks** of workshop households.\n\n### 3. Merchant Consortia and Export\n- Export was organised by merchants who bought bead strings by size and colour lots: the **Sangam vanigar** and **maasaathuvan** (great maritime merchant, as in Silappatikaram's Kovalan's father) and later the **Manigramam** and **Ainurruvar (Five Hundred of Ayyavole)** merchant guilds, whose inscriptions reach Takuapa (Thailand), Barus (Sumatra) and Quanzhou (China) — the same coasts as Indo-Pacific beads.\n- The **Nanadesi** and **Tisai-Ayirattu-Ainnurruvar** guilds controlled **standardised weights, guard corps (erivirar) and port privileges**, offering the institutional frame within which bead cargoes moved alongside pepper, textiles and pearls.\n\n### 4. Papanaidupet Analogy\n- In the 1980s Francis found Papanaidupet beadmakers selling to **middlemen who supplied pilgrimage markets and African and Southeast Asian exporters**, a living model of the producer–broker–shipper chain of ancient Arikamedu.\n"
  },
  {
    "slug": "text-periplus-maris-erythraei-and-ptolemy-records-on-poduke-glass-bead-trade",
    "file": "text-periplus-maris-erythraei-and-ptolemy-records-on-poduke-glass-bead-trade.md",
    "category": "text",
    "name_en": "Periplus Maris Erythraei & Ptolemy Records on Poduke Glass-Bead Trade",
    "name_ta": "எரித்திரியக் கடல் வழிகாட்டி நூலும் தாலமியும் பொதுகே கண்ணாடி மணி வணிகம் பற்றிய பதிவுகள்",
    "era": "Sangam Era",
    "year_start": 40,
    "year_end": 170,
    "thinai": "neythal",
    "summary_en": "Periplus Maris Erythraei section 60 on the Coromandel emporia Kamara, Poduke and Sopatma with sangara lashed dugouts coasting to Limyrike and kolandiophonta great ships crossing to Chryse and the Ganges, nearly all Egyptian gold specie passing through; hyalos arge raw glass and hyalin lithia glass-stone imports at Barygaza and Muziris; Ptolemy's Geography VII.1.14 Podouke emporion on the Soringoi coast between the Chaberos mouth and Melange; Wheeler's Poduke equals Arikamedu Puduchcheri identification and the re-export of beads to Chryse.",
    "summary_ta": "எரித்திரியக் கடல் வழிகாட்டி நூலின் 60ஆம் பகுதி: காமரா (புகார்), பொதுகே, சோபட்மா துறைமுகங்கள்; சங்கரா இணைப்புப் படகுகள், சுவர்ணபூமிக்குச் செல்லும் கொலாண்டியோஃபோன்டா பெருங்கப்பல்கள்; மூலக் கண்ணாடி இறக்குமதி; தாலமியின் புவியியல் நூலில் சோழர் கரையில் பொதுகே அங்காடி; பொதுகே = அரிக்கமேடு (புதுச்சேரி).",
    "sources": [
      "Lionel Casson: The Periplus Maris Erythraei: Text with Introduction, Translation and Commentary (Princeton, 1989)",
      "Claudius Ptolemy: Geography, Book VII.1",
      "R.E.M. Wheeler et al.: Arikamedu, Ancient India 2 (1946)"
    ],
    "content": "---\nslug: text-periplus-maris-erythraei-and-ptolemy-records-on-poduke-glass-bead-trade\ncategory: text\nname_en: Periplus Maris Erythraei & Ptolemy Records on Poduke Glass-Bead Trade\nname_ta: எரித்திரியக் கடல் வழிகாட்டி நூலும் தாலமியும் பொதுகே கண்ணாடி மணி வணிகம் பற்றிய பதிவுகள்\nera: Sangam Era\nyear_start: 40\nyear_end: 170\nthinai: neythal\nsummary_en: Periplus Maris Erythraei section 60 on the Coromandel emporia Kamara, Poduke and Sopatma with sangara lashed dugouts coasting to Limyrike and kolandiophonta great ships crossing to Chryse and the Ganges, nearly all Egyptian gold specie passing through; hyalos arge raw glass and hyalin lithia glass-stone imports at Barygaza and Muziris; Ptolemy's Geography VII.1.14 Podouke emporion on the Soringoi coast between the Chaberos mouth and Melange; Wheeler's Poduke equals Arikamedu Puduchcheri identification and the re-export of beads to Chryse.\nsummary_ta: எரித்திரியக் கடல் வழிகாட்டி நூலின் 60ஆம் பகுதி: காமரா (புகார்), பொதுகே, சோபட்மா துறைமுகங்கள்; சங்கரா இணைப்புப் படகுகள், சுவர்ணபூமிக்குச் செல்லும் கொலாண்டியோஃபோன்டா பெருங்கப்பல்கள்; மூலக் கண்ணாடி இறக்குமதி; தாலமியின் புவியியல் நூலில் சோழர் கரையில் பொதுகே அங்காடி; பொதுகே = அரிக்கமேடு (புதுச்சேரி).\nsources:\n  - Lionel Casson: The Periplus Maris Erythraei: Text with Introduction, Translation and Commentary (Princeton, 1989)\n  - Claudius Ptolemy: Geography, Book VII.1\n  - R.E.M. Wheeler et al.: Arikamedu, Ancient India 2 (1946)\n---\n\n# Periplus Maris Erythraei & Ptolemy Records on Poduke Glass-Bead Trade\n\n### 1. Periplus Section 60\n- The anonymous Greek **Periplus of the Erythraean Sea** (c. 40–70 CE), in **§60**, after Kolchoi (Korkai) and the Pandya coast, names the three **market-towns (emporia) of the Coromandel**: **Kamara (Kaveripattinam / Puhar), Poduke and Sopatma (Markanam / Supatana?)**.\n- It describes the local craft that sail from there: **sangara** — \"very large dugouts lashed together\" — used for coasting to Limyrike (Malabar), and the **kolandiophonta** — \"very large ships that cross over to **Chryse (the Golden Land, Southeast Asia)** and the Ganges\".\n- It states that **everything imported into Limyrike** is brought to these ports, and that \"**practically all the gold specie (money) from Egypt**\" and **all kinds of goods from Limyrike** pass through them — a transit node between the Roman west and the eastern ocean.\n\n### 2. Glass in the Periplus\n- Among imports to the Indian ports the Periplus lists **hyalos argē** (\"raw glass\") and **hyalin lithia** (\"glass stones / glass gems\"), **coral** and **flint glass** for Barygaza and Muziris (§49, §56) — i.e., **raw glass and cullet as a Roman export** to India, matching crucibles with Roman vessel glass at Arikamedu.\n\n### 3. Ptolemy\n- **Claudius Ptolemy's Geography (c. 150 CE), Book VII.1.14**, lists on the coast of the **Soringoi (Cholas)** the **\"Podoukē emporion\"** between the mouth of the Chaberos (Kaveri) and **Melange / Sopatma** — confirming Poduke as an established emporium a century after the Periplus.\n\n### 4. Identification and Reading\n- Wheeler (1946) proposed **Poduke = Arikamedu** (Tamil *Puduchcheri*, \"new town\", from which **Pondicherry**); Casal and Begley accepted the identification on stratigraphic grounds. Read with the excavations, the texts show Poduke as a **re-export emporium**: Roman gold, wine and raw glass in, and **beads, muslin, pepper and pearls** out to both the west and to Chryse — the glass-bead trade being the eastern half of this exchange.\n"
  }
]

EDGES = [
  [
    "technology-arikamedu-drawn-glass-cane-bead-furnace-and-sorting-technology",
    "manifested_at",
    "place-arikamedu-ancient-maritime-glass-bead-manufactory-haven",
    "material_culture",
    "Sangam Era",
    "Arikamedu is the type-site of lada tube-drawn Indo-Pacific beads",
    "Francis 1991, World Archaeology"
  ],
  [
    "technology-arikamedu-drawn-glass-cane-bead-furnace-and-sorting-technology",
    "utilizes_artifact",
    "artifact-clay-glass-annealing-troughs-mandrels-and-perforated-bead-sorters",
    "material_culture",
    "Sangam Era",
    "Lada mandrels, annealing troughs and perforated sorters are the drawn-bead toolkit",
    "Begley et al. 2004"
  ],
  [
    "technology-arikamedu-drawn-glass-cane-bead-furnace-and-sorting-technology",
    "derives_from",
    "technology-glass-batch-smelting-plant-ash-fluxing-and-mineral-colorant-pyrotechnics",
    "material_culture",
    "Sangam Era",
    "Tube drawing works a gather of glass founded and coloured in the furnace",
    "Henderson 2013"
  ],
  [
    "technology-glass-batch-smelting-plant-ash-fluxing-and-mineral-colorant-pyrotechnics",
    "applies_concept",
    "concept-ancient-tamil-glass-chemical-composition-high-alumina-soda-silica-mineralogy",
    "material_culture",
    "Sangam Era",
    "Feldspathic sand and mineral soda batch yields m-Na-Al HASS glass",
    "Dussubieux et al. 2010"
  ],
  [
    "technology-glass-batch-smelting-plant-ash-fluxing-and-mineral-colorant-pyrotechnics",
    "utilizes_artifact",
    "artifact-indopacific-glass-beads-mosaic-eye-beads-and-glass-cullet-crucibles",
    "material_culture",
    "Sangam Era",
    "Crucibles with adhering glass and cullet record batch melting and recycling",
    "Begley et al. 2004"
  ],
  [
    "artifact-indopacific-glass-beads-mosaic-eye-beads-and-glass-cullet-crucibles",
    "applies_concept",
    "concept-indopacific-monochrome-glass-bead-trade-network-and-maritime-dispersal",
    "material_culture",
    "Sangam Era to Medieval Era",
    "Arikamedu monochrome beads are the reference type for Indo-Pacific bead dispersal",
    "Francis 2002"
  ],
  [
    "concept-sangam-literature-descriptions-of-sparkling-gem-and-glass-ornaments",
    "documented_in",
    "text-periplus-maris-erythraei-and-ptolemy-records-on-poduke-glass-bead-trade",
    "material_culture",
    "Sangam Era",
    "Tamil bead vocabulary and Greek port records describe the same Coromandel bead trade",
    "Casson 1989"
  ],
  [
    "institution-arikamedu-lapidary-glass-worker-guilds-and-maritime-export-consortia",
    "governs_place",
    "place-arikamedu-ancient-maritime-glass-bead-manufactory-haven",
    "material_culture",
    "Sangam Era",
    "Hereditary beadmaker lineages organised the Arikamedu workshops",
    "Francis 2002"
  ],
  [
    "institution-arikamedu-lapidary-glass-worker-guilds-and-maritime-export-consortia",
    "organizes_practice",
    "concept-indopacific-monochrome-glass-bead-trade-network-and-maritime-dispersal",
    "material_culture",
    "Sangam Era to Medieval Era",
    "Migrating bead lineages and merchant guilds carried the trade to Southeast Asia",
    "Abraham 1988; Francis 2002"
  ],
  [
    "place-arikamedu-ancient-maritime-glass-bead-manufactory-haven",
    "documented_in",
    "text-periplus-maris-erythraei-and-ptolemy-records-on-poduke-glass-bead-trade",
    "material_culture",
    "Sangam Era",
    "Arikamedu is identified with the Poduke emporion of Periplus 60 and Ptolemy VII.1.14",
    "Wheeler et al. 1946"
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
