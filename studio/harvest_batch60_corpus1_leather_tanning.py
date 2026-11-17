#!/usr/bin/env python3
"""
Harvester: Batch 60 - Ancient Tamil Vegetable Leather Tanning, Avaram-Bark Chemistry & Military Leather Craft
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
    "slug": "technology-ancient-tamil-vegetable-tanning-avaram-bark-and-kadukkai-liquor-technology",
    "file": "technology-ancient-tamil-vegetable-tanning-avaram-bark-and-kadukkai-liquor-technology.md",
    "category": "technology",
    "name_en": "Ancient Tamil Vegetable Tanning: Avaram Bark & Kadukkai Liquor Technology",
    "name_ta": "பண்டைத் தமிழ் தாவரப் பதனிடல்: ஆவாரம்பட்டை மற்றும் கடுக்காய்ச் சாறு தொழில்நுட்பம்",
    "era": "Sangam Era to Colonial Era",
    "year_start": -300,
    "year_end": 1900,
    "thinai": "mullai",
    "summary_en": "South Indian vegetable tanning with avaram bark of Senna auriculata (Cassia auriculata) at 15 to 22 percent condensed catechol proanthocyanidin tannin and kadukkai fruit of Terminalia chebula myrobalan at 30 to 40 percent hydrolysable pyrogallol gallotannins and ellagitannins (chebulagic and chebulinic acid): beamhouse soaking, sunnambu lime-pit unhairing for 7 to 15 days, vaangi fleshing, dung bating, a counter-current series of tan pits of rising liquor strength over 3 to 6 weeks avoiding case-hardening, ellagic bloom, iron-liquor blackening and the East India tanned kips of Madras.",
    "summary_ta": "ஆவாரம்பட்டை (சுருக்கத் தன்னின்) மற்றும் கடுக்காய் (நீராற்பகுப்புத் தன்னின்) கொண்டு தோல் பதனிடல்: சுண்ணாம்புக் குழியில் மயிர் நீக்கல், வாங்கிக் கத்தியால் சதை சுரண்டல், சாணத்தில் மென்மையாக்கல், வலிமை கூடும் பட்டைச் சாற்றுக் குழிகளில் 3–6 வாரம் ஊறவைத்தல், இரும்புச் சாற்றால் கருமையாக்கல்; சென்னை கிழக்கிந்தியப் பதனிட்ட தோல்கள்.",
    "sources": [
      "K. T. Sarkar: Theory and Practice of Leather Manufacture (Madras, 1981)",
      "E. Haslam: Vegetable Tannage: Where Do the Tannins Go? Journal of the Society of Leather Technologists and Chemists 81 (1997)",
      "A. Chevalier and Central Leather Research Institute: Indian Tanning Materials Survey (CLRI, Chennai)",
      "Edgar Thurston: Castes and Tribes of Southern India (1909)"
    ],
    "content": "---\nslug: technology-ancient-tamil-vegetable-tanning-avaram-bark-and-kadukkai-liquor-technology\ncategory: technology\nname_en: Ancient Tamil Vegetable Tanning: Avaram Bark & Kadukkai Liquor Technology\nname_ta: பண்டைத் தமிழ் தாவரப் பதனிடல்: ஆவாரம்பட்டை மற்றும் கடுக்காய்ச் சாறு தொழில்நுட்பம்\nera: Sangam Era to Colonial Era\nyear_start: -300\nyear_end: 1900\nthinai: mullai\nsummary_en: South Indian vegetable tanning with avaram bark of Senna auriculata (Cassia auriculata) at 15 to 22 percent condensed catechol proanthocyanidin tannin and kadukkai fruit of Terminalia chebula myrobalan at 30 to 40 percent hydrolysable pyrogallol gallotannins and ellagitannins (chebulagic and chebulinic acid): beamhouse soaking, sunnambu lime-pit unhairing for 7 to 15 days, vaangi fleshing, dung bating, a counter-current series of tan pits of rising liquor strength over 3 to 6 weeks avoiding case-hardening, ellagic bloom, iron-liquor blackening and the East India tanned kips of Madras.\nsummary_ta: ஆவாரம்பட்டை (சுருக்கத் தன்னின்) மற்றும் கடுக்காய் (நீராற்பகுப்புத் தன்னின்) கொண்டு தோல் பதனிடல்: சுண்ணாம்புக் குழியில் மயிர் நீக்கல், வாங்கிக் கத்தியால் சதை சுரண்டல், சாணத்தில் மென்மையாக்கல், வலிமை கூடும் பட்டைச் சாற்றுக் குழிகளில் 3–6 வாரம் ஊறவைத்தல், இரும்புச் சாற்றால் கருமையாக்கல்; சென்னை கிழக்கிந்தியப் பதனிட்ட தோல்கள்.\nsources:\n  - K. T. Sarkar: Theory and Practice of Leather Manufacture (Madras, 1981)\n  - E. Haslam: Vegetable Tannage: Where Do the Tannins Go? Journal of the Society of Leather Technologists and Chemists 81 (1997)\n  - A. Chevalier and Central Leather Research Institute: Indian Tanning Materials Survey (CLRI, Chennai)\n  - Edgar Thurston: Castes and Tribes of Southern India (1909)\n---\n\n# Ancient Tamil Vegetable Tanning: Avaram Bark & Kadukkai Liquor Technology\n\nSouth Indian tanners converted raw cattle, buffalo and goat skins into durable leather (*thol / தோல்*) with a two-tannin system: the bark of **avaram (ஆவாரம், *Senna auriculata*, syn. *Cassia auriculata*)**, a drought-hardy shrub of the Kongu and Deccan scrub, and the dried fruit of **kadukkai (கடுக்காய், *Terminalia chebula*, black/chebulic myrobalan)**. The same recipe produced the famous 19th-century **\"East India (E.I.) tanned kips\"** of Madras Presidency, exported to London as half-tanned crust leather.\n\n### 1. Beamhouse Sequence (pre-tanning)\n1. **Soaking** — dried or salted hides rehydrated 1–3 days in tank or stream water.\n2. **Liming / unhairing (sunnambu-oorrudal)** — hides laid in **sunk clay pits charged with slaked lime (*sunnambu*, Ca(OH)₂) milk** at pH ~12.5 for **7–15 days**; alkali swells the collagen, hydrolyses the keratin of the hair root and the epidermis, and saponifies fat.\n3. **Unhairing and fleshing** on a sloping wooden beam with the **crescent scraping knife (*vaangi*)** — hair scraped from the grain side, flesh and fat from the flesh side.\n4. **Deliming / bating** — washing and a soak in fermenting **goat or pigeon dung or bran** lowers pH and partially digests elastin and non-fibrous proteins, leaving a soft \"pelt\".\n\n### 2. Avaram Bark Liquor\n- Avaram bark carries **~15–22 % tannin**, of the **condensed (catechol) class — proanthocyanidins**, flavan-3-ol oligomers of catechin/epicatechin units linked C4→C8. Bark stripped in the dry season is sun-dried, **pounded with wooden pestles** in stone mortars, and infused cold in clay pits for days to give a **pale, light-fast, buff liquor**.\n- Pelts move through a **counter-current series of pits of rising strength** (weak \"used\" liquor first, then fresh strong liquor) over **3–6 weeks**, so tannin penetrates the hide cross-section without \"case-hardening\" (over-tanning the grain while the core stays raw).\n\n### 3. Kadukkai (Myrobalan) Liquor\n- Kadukkai fruit carries **~30–40 % hydrolysable tannin** of the **pyrogallol class — gallotannins and ellagitannins (chebulagic and chebulinic acids, corilagin)**. Its liquor is acidic, ferments readily and deposits **bloom (ellagic acid)**, filling and plumping the leather and giving a firm, solid feel.\n- Practical recipes **blended avaram with kadukkai** (and sometimes *vel-vel* acacia bark, *Acacia leucophloea*): avaram gives colour and penetration, kadukkai gives fullness and weight. Iron contamination turns pyrogallol tannins blue-black — used deliberately to **blacken** leather with iron-vinegar (*kaasikkattu / iron liquor*).\n\n### 4. Drying and Setting\n- Tanned hides are sammed (half-dried), **set out** on stone slabs with a blunt slicker, oiled lightly and air-dried in shade — sun drying makes vegetable leather brittle.\n"
  },
  {
    "slug": "technology-leather-oil-currying-shagreen-buffing-and-water-repellent-wax-finishing",
    "file": "technology-leather-oil-currying-shagreen-buffing-and-water-repellent-wax-finishing.md",
    "category": "technology",
    "name_en": "Leather Oil Currying, Shagreen Buffing & Water-Repellent Wax Finishing",
    "name_ta": "தோல் எண்ணெய் ஊட்டல், சொரசொரப்பு மெருகேற்றல் மற்றும் நீர்விலக்கு மெழுகு முடிப்பு",
    "era": "Sangam Era to Medieval Era",
    "year_start": -300,
    "year_end": 1500,
    "thinai": "mullai",
    "summary_en": "Currying bark-tanned leather by stuffing sammed hide with sesame nallennai, castor ricinoleic oil, neem oil and tallow kozhuppu emulsified with egg yolk or ash-lye soap so collagen fibre bundles slide rather than glue on drying, dubbin stuffing at 20 to 25 percent for shield facings; slicking on granite slabs, buffing with brick powder, shark-skin rasps and pumice, seed-pressed shagreen pebbled grain for sword grips, boarding; water-repellent beeswax thaen-mezhugu, dammar kungiliyam resin varnish, lac films and lamp-black blackening for water skins and oiled ox-hide shields.",
    "summary_ta": "பட்டைப் பதனிட்ட தோலுக்கு நல்லெண்ணெய், விளக்கெண்ணெய், வேப்பெண்ணெய், கொழுப்பு ஊட்டி நெகிழ்வாக்கல்; கல்லில் தேய்த்து செங்கல் தூள், சுறாத்தோல் அரம் கொண்டு மெருகேற்றல்; விதை அழுத்தி சொரசொரப்பான பிடித்தோல்; தேன்மெழுகு, குங்கிலியப் பிசின், அரக்கு பூசி நீர் விலக்கும் கேடயத் தோல் மற்றும் தோல் பைகள்.",
    "sources": [
      "K. T. Sarkar: Theory and Practice of Leather Manufacture (1981)",
      "J. H. Sharphouse: Leather Technician's Handbook (Leather Producers' Association, 1983)",
      "Roy Thomson: Conservation of Leather and Related Materials (Butterworth-Heinemann, 2006)"
    ],
    "content": "---\nslug: technology-leather-oil-currying-shagreen-buffing-and-water-repellent-wax-finishing\ncategory: technology\nname_en: Leather Oil Currying, Shagreen Buffing & Water-Repellent Wax Finishing\nname_ta: தோல் எண்ணெய் ஊட்டல், சொரசொரப்பு மெருகேற்றல் மற்றும் நீர்விலக்கு மெழுகு முடிப்பு\nera: Sangam Era to Medieval Era\nyear_start: -300\nyear_end: 1500\nthinai: mullai\nsummary_en: Currying bark-tanned leather by stuffing sammed hide with sesame nallennai, castor ricinoleic oil, neem oil and tallow kozhuppu emulsified with egg yolk or ash-lye soap so collagen fibre bundles slide rather than glue on drying, dubbin stuffing at 20 to 25 percent for shield facings; slicking on granite slabs, buffing with brick powder, shark-skin rasps and pumice, seed-pressed shagreen pebbled grain for sword grips, boarding; water-repellent beeswax thaen-mezhugu, dammar kungiliyam resin varnish, lac films and lamp-black blackening for water skins and oiled ox-hide shields.\nsummary_ta: பட்டைப் பதனிட்ட தோலுக்கு நல்லெண்ணெய், விளக்கெண்ணெய், வேப்பெண்ணெய், கொழுப்பு ஊட்டி நெகிழ்வாக்கல்; கல்லில் தேய்த்து செங்கல் தூள், சுறாத்தோல் அரம் கொண்டு மெருகேற்றல்; விதை அழுத்தி சொரசொரப்பான பிடித்தோல்; தேன்மெழுகு, குங்கிலியப் பிசின், அரக்கு பூசி நீர் விலக்கும் கேடயத் தோல் மற்றும் தோல் பைகள்.\nsources:\n  - K. T. Sarkar: Theory and Practice of Leather Manufacture (1981)\n  - J. H. Sharphouse: Leather Technician's Handbook (Leather Producers' Association, 1983)\n  - Roy Thomson: Conservation of Leather and Related Materials (Butterworth-Heinemann, 2006)\n---\n\n# Leather Oil Currying, Shagreen Buffing & Water-Repellent Wax Finishing\n\nBark-tanned leather straight from the pit is hard, harsh and absorbent. **Currying** — the art of the currier — turns it into usable shield facings, sandal soles, straps and water bags by **stuffing it with fats and oils, working it mechanically and sealing its surface**.\n\n### 1. Oil Currying (Fat-Liquoring)\n- Sammed leather (~30–40 % moisture) is **stuffed** by rubbing in warm **sesame oil (*nallennai*)**, **castor oil (*vilakkennai*, ricinoleic acid)**, **neem oil** or rendered **tallow (*kozhuppu*)**, often as an emulsion with egg yolk or a soap of oil and wood-ash lye.\n- Oil coats the individual collagen fibre bundles so they **slide past each other instead of gluing together** on drying — giving flexibility, tear strength and resistance to cracking. Neem and castor also act as **antifungal and insect-repellent** dressings.\n- Heavy military leathers (shield facings, harness) received **\"dubbin\"-type stuffing of tallow + oil** at up to 20–25 % of leather weight; light goatskins received only a few percent.\n\n### 2. Shagreen Buffing and Graining\n- The grain is **slicked** with a blunt stone or bone slicker on a marble/granite slab, then **buffed** with abrasives: powdered **brick and sand**, fish/**shark-skin rasps** and pumice. Raised, pebbled finishes (\"**shagreen**\") were made by pressing seeds or hard grit into the moist grain and shaving the bumps off after drying, leaving a granular non-slip surface prized for **sword grips and shield faces**.\n- **Boarding** (folding grain-to-grain and rolling under a board) raises a regular grain pattern and softens the leather.\n\n### 3. Water-Repellent Wax and Resin Finishing\n- Final seals: hot **beeswax (*thaen-mezhugu*)** rubbed in and polished; **dammar / kungiliyam resin (*Shorea robusta, Canarium*)** dissolved in oil as a varnish; **lac** for a hard red-brown film; and **lamp-black + oil** to blacken.\n- Waxed and resin-sealed leather sheds water, which is why oiled ox-hide shields and **water skins (*thol-pai*)** survived monsoon campaigns; resin-hardened leather (*cuir bouilli* type) was formed over wooden moulds for shield bosses and scabbard chapes.\n"
  },
  {
    "slug": "concept-condensed-tannin-collagen-crosslinking-biochemistry-and-shrinkage-temperature",
    "file": "concept-condensed-tannin-collagen-crosslinking-biochemistry-and-shrinkage-temperature.md",
    "category": "concept",
    "name_en": "Condensed-Tannin Collagen Cross-Linking Biochemistry & Shrinkage Temperature",
    "name_ta": "சுருக்கத் தன்னின்–கொலாஜன் குறுக்கிணைப்பு உயிர்வேதியியலும் சுருங்கு வெப்பநிலையும்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "mullai",
    "summary_en": "Molecular basis of vegetable tannage: type I collagen alpha1 alpha1 alpha2 Gly-X-Y hydroxyproline triple helix with inter-chain N-H to C=O hydrogen bonds and 67 nm D-period quarter-stagger fibrils; hydrothermal shrinkage temperature Ts rising from 60 to 65 degrees Celsius raw hide to 75 to 80 for hydrolysable pyrogallol kadukkai tannage, 80 to 85 for condensed catechol avaram proanthocyanidin tannage and beyond 85 to 90 with alum or iron semi-metal retannage; polyvalent non-covalent multipoint hydrogen bonding and hydrophobic stacking of tannins of MW 500 to 3000, water displacement, ortho-quinone lysine adducts and collagenase resistance.",
    "summary_ta": "கொலாஜன் மூவிழைச் சுருள் (கிளைசின்–புரோலின்–ஹைட்ராக்சிபுரோலின்) ஹைட்ரஜன் பிணைப்புகள்; ஈரத் தோலின் சுருங்கு வெப்பநிலை பச்சைத் தோலில் 60 பாகை, கடுக்காய்ப் பதனிடலில் 75–80, ஆவாரம் சுருக்கத் தன்னினால் 80–85, படிகாரக் கூட்டுப் பதனிடலில் 85 பாகைக்கு மேல்; பல்முனை ஹைட்ரஜன் பிணைப்பால் நுண்ணுயிர் அழுகல் தடுப்பு.",
    "sources": [
      "A. D. Covington: Tanning Chemistry: The Science of Leather (Royal Society of Chemistry, 2009)",
      "E. Haslam: Practical Polyphenolics (Cambridge, 1998)",
      "K. J. Sreeram and T. Ramasami (CLRI): Sustaining Tanning Process through Conservation, Recovery and Better Utilization of Chromium (2003)"
    ],
    "content": "---\nslug: concept-condensed-tannin-collagen-crosslinking-biochemistry-and-shrinkage-temperature\ncategory: concept\nname_en: Condensed-Tannin Collagen Cross-Linking Biochemistry & Shrinkage Temperature\nname_ta: சுருக்கத் தன்னின்–கொலாஜன் குறுக்கிணைப்பு உயிர்வேதியியலும் சுருங்கு வெப்பநிலையும்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2000\nthinai: mullai\nsummary_en: Molecular basis of vegetable tannage: type I collagen alpha1 alpha1 alpha2 Gly-X-Y hydroxyproline triple helix with inter-chain N-H to C=O hydrogen bonds and 67 nm D-period quarter-stagger fibrils; hydrothermal shrinkage temperature Ts rising from 60 to 65 degrees Celsius raw hide to 75 to 80 for hydrolysable pyrogallol kadukkai tannage, 80 to 85 for condensed catechol avaram proanthocyanidin tannage and beyond 85 to 90 with alum or iron semi-metal retannage; polyvalent non-covalent multipoint hydrogen bonding and hydrophobic stacking of tannins of MW 500 to 3000, water displacement, ortho-quinone lysine adducts and collagenase resistance.\nsummary_ta: கொலாஜன் மூவிழைச் சுருள் (கிளைசின்–புரோலின்–ஹைட்ராக்சிபுரோலின்) ஹைட்ரஜன் பிணைப்புகள்; ஈரத் தோலின் சுருங்கு வெப்பநிலை பச்சைத் தோலில் 60 பாகை, கடுக்காய்ப் பதனிடலில் 75–80, ஆவாரம் சுருக்கத் தன்னினால் 80–85, படிகாரக் கூட்டுப் பதனிடலில் 85 பாகைக்கு மேல்; பல்முனை ஹைட்ரஜன் பிணைப்பால் நுண்ணுயிர் அழுகல் தடுப்பு.\nsources:\n  - A. D. Covington: Tanning Chemistry: The Science of Leather (Royal Society of Chemistry, 2009)\n  - E. Haslam: Practical Polyphenolics (Cambridge, 1998)\n  - K. J. Sreeram and T. Ramasami (CLRI): Sustaining Tanning Process through Conservation, Recovery and Better Utilization of Chromium (2003)\n---\n\n# Condensed-Tannin Collagen Cross-Linking Biochemistry & Shrinkage Temperature\n\nWhy does a hide soaked in avaram bark become leather that resists rot and heat? The answer lies in the molecular interaction between **plant polyphenols** and **type I collagen**.\n\n### 1. Collagen Architecture\n- Hide dermis is ~**30 % type I collagen** (dry weight much higher): three left-handed **α-chains (two α1, one α2)** with a **Gly–X–Y repeat** (X often proline, Y often **hydroxyproline**) wound into a right-handed **triple helix** ~300 nm long and 1.5 nm wide, stabilised by **inter-chain N–H···O=C hydrogen bonds** and water bridges via hydroxyproline.\n- Helices pack in a **quarter-stagger (D-period 67 nm)** into fibrils, fibrils into fibres and fibre bundles.\n\n### 2. Hydrothermal Shrinkage Temperature (Ts)\n- When wet collagen is heated, hydrogen bonds break cooperatively and the helix collapses to random coil: the fibre **shrinks to about one-third of its length**. This **shrinkage temperature (Ts)** is the standard measure of tannage.\n- **Raw hide: Ts ≈ 60–65 °C**. **Hydrolysable (pyrogallol, kadukkai) tannage: Ts ≈ 75–80 °C**. **Condensed (catechol, avaram) tannage: Ts ≈ 80–85 °C**, and combination or semi-metal retannage (avaram + alum or iron) pushes it **beyond 85–90 °C**. (Chrome tanning, by contrast, exceeds 100 °C.)\n\n### 3. Cross-Linking Mechanism\n- Proanthocyanidin oligomers carry many **phenolic –OH groups on catechol B-rings**; these form **multipoint hydrogen bonds with peptide carbonyls and the side chains of hydroxyproline, lysine and arginine**, plus **hydrophobic stacking** against proline rings — bridging neighbouring helices and **displacing structural water**.\n- Unlike chrome (covalent-coordinate) tannage, vegetable tannage is essentially **non-covalent but polyvalent**: hundreds of weak bonds per molecule add up to a durable \"molecular glue\". Tannin molecules of **MW 500–3,000** are big enough to bridge fibrils but small enough to penetrate.\n- Oxidised catechols can form **ortho-quinones** that react covalently with lysine amines, a minor contribution that deepens the reddish colour of aged avaram leather.\n\n### 4. Consequences\n- Bound tannin **blocks protease (collagenase) access**, so leather resists bacterial putrefaction; it makes the fibre less swellable and less hydrophilic; and it raises Ts so that leather can be wetted and warmed without shrinking — essential for **drum membranes** that are heat-tuned near a fire and shields left in the sun.\n"
  },
  {
    "slug": "concept-sangam-military-leather-craft-quivers-scabbards-shields-and-drum-heads",
    "file": "concept-sangam-military-leather-craft-quivers-scabbards-shields-and-drum-heads.md",
    "category": "concept",
    "name_en": "Sangam Military Leather Craft: Quivers, Scabbards, Shields & Drum Heads",
    "name_ta": "சங்ககாலப் போர்த் தோல்வினை: அம்பறாத்தூணி, வாளுறை, கேடயம் மற்றும் முரசுத் தோல்",
    "era": "Sangam Era",
    "year_start": -300,
    "year_end": 300,
    "thinai": "palai",
    "summary_en": "Sangam puram warfare leather: thol meaning both hide and shield, oiled ox and buffalo hide shields over cane frames as arrow-pierced shield walls and round kidugu bucklers; ambaraathoonii thoonii quivers on baldrics; archer's todi kaivalai leather arm-guard bracer against bowstring slap and finger-tabs; wood-cored leather vaal-urai scabbards, kachchai belts and shrink-tight wet rawhide spear lashings; bull-hide murasu war drum heads laced with vaar thongs, parai, tudi and tannumai membranes; harness and seruppu adi-puthai-aranam warrior sandals.",
    "summary_ta": "சங்கப் போர்த் தோல்வினை: தோல் என்ற சொல் கேடயத்தையும் குறிக்கும்; எண்ணெய் பூசிய எருதுத்தோல் கேடயங்கள், கிடுகு; அம்பறாத்தூணி; வில்லாளியின் தொடி / கைவளைத் தோல் காப்பு; வாளுறை, கச்சை; வெற்றி எருதின் தோல் போர்த்து வாரால் கட்டிய முரசு; பறை, துடி, தண்ணுமை; செருப்பு, அடிபுதை அரணம்.",
    "sources": [
      "Purananuru (Ettuthokai), puram war poems",
      "Mullaippattu of Napputhanar (Pattuppattu)",
      "Tolkappiyam Porulathikaram, Purathinai Iyal",
      "P. T. Srinivasa Iyengar: History of the Tamils from the Earliest Times to 600 A.D. (1929)"
    ],
    "content": "---\nslug: concept-sangam-military-leather-craft-quivers-scabbards-shields-and-drum-heads\ncategory: concept\nname_en: Sangam Military Leather Craft: Quivers, Scabbards, Shields & Drum Heads\nname_ta: சங்ககாலப் போர்த் தோல்வினை: அம்பறாத்தூணி, வாளுறை, கேடயம் மற்றும் முரசுத் தோல்\nera: Sangam Era\nyear_start: -300\nyear_end: 300\nthinai: palai\nsummary_en: Sangam puram warfare leather: thol meaning both hide and shield, oiled ox and buffalo hide shields over cane frames as arrow-pierced shield walls and round kidugu bucklers; ambaraathoonii thoonii quivers on baldrics; archer's todi kaivalai leather arm-guard bracer against bowstring slap and finger-tabs; wood-cored leather vaal-urai scabbards, kachchai belts and shrink-tight wet rawhide spear lashings; bull-hide murasu war drum heads laced with vaar thongs, parai, tudi and tannumai membranes; harness and seruppu adi-puthai-aranam warrior sandals.\nsummary_ta: சங்கப் போர்த் தோல்வினை: தோல் என்ற சொல் கேடயத்தையும் குறிக்கும்; எண்ணெய் பூசிய எருதுத்தோல் கேடயங்கள், கிடுகு; அம்பறாத்தூணி; வில்லாளியின் தொடி / கைவளைத் தோல் காப்பு; வாளுறை, கச்சை; வெற்றி எருதின் தோல் போர்த்து வாரால் கட்டிய முரசு; பறை, துடி, தண்ணுமை; செருப்பு, அடிபுதை அரணம்.\nsources:\n  - Purananuru (Ettuthokai), puram war poems\n  - Mullaippattu of Napputhanar (Pattuppattu)\n  - Tolkappiyam Porulathikaram, Purathinai Iyal\n  - P. T. Srinivasa Iyengar: History of the Tamils from the Earliest Times to 600 A.D. (1929)\n---\n\n# Sangam Military Leather Craft: Quivers, Scabbards, Shields & Drum Heads\n\nSangam warfare (*vetchi, vanji, uzhinai, thumbai, vaagai* turai of puram poetry) was fought with bow, spear and sword, and leather was the armourer's universal material. In Old Tamil **thol (தோல்)** means both \"hide/leather\" and, by metonymy, **\"shield\"**.\n\n### 1. Shields (*thol, kidugu, kaedagam*)\n- Infantry shields were **ox- or buffalo-hide stretched over cane or wooden frames**, layered and **oiled**, sometimes studded or bossed; tall rectangular body shields screened archers, small round bucklers (*kidugu*) went with the sword. Poets describe shields **pierced by arrows** or **planted in a row as a wall**.\n\n### 2. Archery Leathers\n- **Quivers (*ambaraathoonii*, *thoonii*)** of rawhide or bark-tanned leather over a cane tube, slung on a baldric.\n- **Archer's arm-guard / bracer (*todi* / *kaivalai*)** — a stiff leather cuff on the bow-arm forearm against bowstring slap, and a **finger-tab** for the draw; Sangam *todi* is primarily the armlet/bracelet, extended to the hide cuff worn by bowmen.\n- **Bowstring sinew** and rawhide bindings at nocks and grips.\n\n### 3. Sword and Spear Fittings\n- **Scabbards (*uṟai / வாளுறை*)** of wood lined and covered with leather, with metal chapes; leather **belts (*kachchai*)** and spear-socket lashings of wet rawhide that shrink tight on drying.\n\n### 4. Drum Heads\n- The royal war drum **murasu (முரசு)** was headed with the **hide of a bull** — poets specify a bull that won a fight — laced with **thongs (*vaar / வார்*)** to the wooden shell; the **parai, tudi and tannumai** drums of heralds and bards also carried hide membranes. Drumhead hides were **limed, scraped thin and only lightly tanned or left raw** for resonance.\n\n### 5. Cavalry, Chariot and Elephant Gear\n- Reins, girths, harness (*kadivaalam*), and leather foot-coverings for war elephants; **warrior sandals (*seruppu*, *adi-puthai-aranam* \"foot-covering armour\")** for marches through thorny *paalai* tracts.\n"
  },
  {
    "slug": "concept-dharapuram-and-kongu-cattle-hide-flaying-salting-and-drying-ecology",
    "file": "concept-dharapuram-and-kongu-cattle-hide-flaying-salting-and-drying-ecology.md",
    "category": "concept",
    "name_en": "Dharapuram & Kongu Cattle-Hide Flaying, Salting & Drying Ecology",
    "name_ta": "தாராபுரம் மற்றும் கொங்கு மாட்டுத்தோல் உரித்தல், உப்பிடல், உலர்த்தல் சூழலியல்",
    "era": "Sangam Era to Colonial Era",
    "year_start": -300,
    "year_end": 1900,
    "thinai": "mullai",
    "summary_en": "Kongu mullai pastoral hide base on the Amaravati, Noyyal and Bhavani: Kangayam breed bulls of Kangayam and Dharapuram in Tiruppur district grazed in fenced pattis with buffalo and idaiyar flocks, hides from fallen dead stock; ventral jaw-to-tail flaying sparing the butt from flay cuts, hair slip from bacterial putrefaction; wet salting with common salt and uvar mann at 30 to 40 percent of hide weight lowering water activity, shade-pegged flint hides at risk of gelatinisation, arsenical dusting against Dermestes beetles; wild avaram on field bunds and vel-vel Acacia leucophloea tanstuffs and Amaravati water for pits.",
    "summary_ta": "கொங்கு முல்லை நிலம்: அமராவதி, நொய்யல், பவானி ஆற்றுப் படுகையில் காங்கேயம் காளைகள், எருமைகள், இடையர் மந்தைகள்; இறந்த மாடுகளின் தோல் உரித்தல், முதுகுப் பகுதியில் வெட்டு இல்லாமல் காத்தல்; உப்பு, உவர்மண் இட்டு உப்பிடல், நிழலில் முளையடித்து உலர்த்தல்; வயல் வரப்பில் வளரும் ஆவாரம், வெள்வேல் பட்டை.",
    "sources": [
      "F. A. Nicholson: Manual of the Coimbatore District (Madras, 1887)",
      "Brenda E. F. Beck: Peasant Society in Konku: A Study of Right and Left Subcastes in South India (1972)",
      "Central Leather Research Institute: Hides and Skins Improvement Manual (CLRI, Chennai)"
    ],
    "content": "---\nslug: concept-dharapuram-and-kongu-cattle-hide-flaying-salting-and-drying-ecology\ncategory: concept\nname_en: Dharapuram & Kongu Cattle-Hide Flaying, Salting & Drying Ecology\nname_ta: தாராபுரம் மற்றும் கொங்கு மாட்டுத்தோல் உரித்தல், உப்பிடல், உலர்த்தல் சூழலியல்\nera: Sangam Era to Colonial Era\nyear_start: -300\nyear_end: 1900\nthinai: mullai\nsummary_en: Kongu mullai pastoral hide base on the Amaravati, Noyyal and Bhavani: Kangayam breed bulls of Kangayam and Dharapuram in Tiruppur district grazed in fenced pattis with buffalo and idaiyar flocks, hides from fallen dead stock; ventral jaw-to-tail flaying sparing the butt from flay cuts, hair slip from bacterial putrefaction; wet salting with common salt and uvar mann at 30 to 40 percent of hide weight lowering water activity, shade-pegged flint hides at risk of gelatinisation, arsenical dusting against Dermestes beetles; wild avaram on field bunds and vel-vel Acacia leucophloea tanstuffs and Amaravati water for pits.\nsummary_ta: கொங்கு முல்லை நிலம்: அமராவதி, நொய்யல், பவானி ஆற்றுப் படுகையில் காங்கேயம் காளைகள், எருமைகள், இடையர் மந்தைகள்; இறந்த மாடுகளின் தோல் உரித்தல், முதுகுப் பகுதியில் வெட்டு இல்லாமல் காத்தல்; உப்பு, உவர்மண் இட்டு உப்பிடல், நிழலில் முளையடித்து உலர்த்தல்; வயல் வரப்பில் வளரும் ஆவாரம், வெள்வேல் பட்டை.\nsources:\n  - F. A. Nicholson: Manual of the Coimbatore District (Madras, 1887)\n  - Brenda E. F. Beck: Peasant Society in Konku: A Study of Right and Left Subcastes in South India (1972)\n  - Central Leather Research Institute: Hides and Skins Improvement Manual (CLRI, Chennai)\n---\n\n# Dharapuram & Kongu Cattle-Hide Flaying, Salting & Drying Ecology\n\nThe Kongu country — the dry upland between the Nilgiris, Anamalais and the Kaveri, drained by the **Amaravati, Noyyal and Bhavani** — is classic **mullai** (pastoral) land. Its herds supplied the raw hides of South Indian tanning.\n\n### 1. The Pastoral Hide Base\n- The **Kangayam breed** (bred around Kangayam and Dharapuram, Tiruppur district) is a hardy grey draught bull of the Kongu *pattis* (fenced grazing paddocks); with buffalo and the goat and sheep flocks of the *idaiyar* herders it formed a dense livestock economy. Hides came overwhelmingly from **fallen (naturally dead) animals** — the \"dead stock\" — not slaughter, which shaped the moral economy of the craft.\n\n### 2. Flaying\n- Flayers opened the carcass with a **ventral cut from jaw to tail** and cuts down the inside of each leg, then peeled the hide with short knives, keeping the **butt (the thick, dense back and rump region)** free of knife cuts (\"**flay cuts**\" ruin the most valuable part).\n- Speed matters: in the Kongu heat, **bacterial putrefaction** begins within hours, loosening hair (\"**hair slip**\") and leaving grain damage.\n\n### 3. Curing: Salting and Drying\n- **Wet salting**: the flesh side was rubbed with **common salt (and earth-salt *uvar mann*)** at ~30–40 % of hide weight; the hides were piled flesh-to-flesh for weeks, salt drawing water by osmosis and lowering water activity below the range of putrefying bacteria.\n- **Dry-salting / sun drying**: hides were **stretched on frames or pegged in the shade** on hard ground; sun-dried \"**flint hides**\" are light for transport but risk **heat damage (gelatinisation)** and are hard to rehydrate; arsenical dusting was a colonial addition against hide beetles (*Dermestes*).\n- The dry season (Masi–Vaikasi) suited drying; monsoon months demanded salting.\n\n### 4. Ecology of Tanning\n- The same scrub supplies tanning: **avaram (*Senna auriculata*)** grows wild on Kongu field bunds and fallow; **vel-vel (*Acacia leucophloea*)** and **kadukkai** come from the hills to the west. Water from the **Amaravati** served soaking and liming pits; effluent ecology — tannin-darkened, alkaline streams — was already a concern of colonial district gazetteers.\n"
  },
  {
    "slug": "artifact-avaram-bark-pounding-pestles-soaking-clay-pits-and-leather-scraping-crescent-knives",
    "file": "artifact-avaram-bark-pounding-pestles-soaking-clay-pits-and-leather-scraping-crescent-knives.md",
    "category": "artifact",
    "name_en": "Avaram-Bark Pounding Pestles, Soaking Clay Pits & Leather-Scraping Crescent Knives",
    "name_ta": "ஆவாரம்பட்டை இடிக்கும் உலக்கைகள், ஊறவைக்கும் களிமண் குழிகள் மற்றும் தோல் சுரண்டும் பிறைக் கத்திகள்",
    "era": "Sangam Era to Colonial Era",
    "year_start": -300,
    "year_end": 1900,
    "thinai": "mullai",
    "summary_en": "Village tannery thol-padanidum kalam toolkit: granite or wooden ural mortars and iron-ringed poon wooden ulakkai pounding pestles and stone rollers for crushing avaram bark grist; puddled-clay-lined soak pits, sunnambu-kuzhi lime pits and a graded row of counter-current tan pits about 1 to 1.5 metres deep with terracotta jars for kadukkai infusion, daily handling with poles and dry-bark layering; the two-handled iron crescent half-moon vaangi scraping knife drawn over a sloping kattai tanner's beam in blunt unhairing and sharp fleshing forms; kuzhikatti round knife, oosi awls, bone slickers, stretching frames and pegs.",
    "summary_ta": "பதனிடும் களத்தின் கருவிகள்: ஆவாரம்பட்டையை இடிக்கும் உரல், இரும்புப் பூண் போட்ட உலக்கை; களிமண் பூசிய ஊறல் குழிகள், சுண்ணாம்புக் குழிகள், வரிசையான பட்டைச் சாற்றுக் குழிகள்; சாய்வான கட்டை மீது இருகைப் பிடியுள்ள பிறை வடிவ வாங்கிக் கத்தியால் மயிர் மற்றும் சதை சுரண்டல்; ஊசி, தோல் இழுத்துக் கட்டும் சட்டங்கள்.",
    "sources": [
      "Edgar Thurston: Castes and Tribes of Southern India (1909)",
      "K. T. Sarkar: Theory and Practice of Leather Manufacture (1981)",
      "Central Leather Research Institute: Rural Tanning Practices of Tamil Nadu (CLRI, Chennai)"
    ],
    "content": "---\nslug: artifact-avaram-bark-pounding-pestles-soaking-clay-pits-and-leather-scraping-crescent-knives\ncategory: artifact\nname_en: Avaram-Bark Pounding Pestles, Soaking Clay Pits & Leather-Scraping Crescent Knives\nname_ta: ஆவாரம்பட்டை இடிக்கும் உலக்கைகள், ஊறவைக்கும் களிமண் குழிகள் மற்றும் தோல் சுரண்டும் பிறைக் கத்திகள்\nera: Sangam Era to Colonial Era\nyear_start: -300\nyear_end: 1900\nthinai: mullai\nsummary_en: Village tannery thol-padanidum kalam toolkit: granite or wooden ural mortars and iron-ringed poon wooden ulakkai pounding pestles and stone rollers for crushing avaram bark grist; puddled-clay-lined soak pits, sunnambu-kuzhi lime pits and a graded row of counter-current tan pits about 1 to 1.5 metres deep with terracotta jars for kadukkai infusion, daily handling with poles and dry-bark layering; the two-handled iron crescent half-moon vaangi scraping knife drawn over a sloping kattai tanner's beam in blunt unhairing and sharp fleshing forms; kuzhikatti round knife, oosi awls, bone slickers, stretching frames and pegs.\nsummary_ta: பதனிடும் களத்தின் கருவிகள்: ஆவாரம்பட்டையை இடிக்கும் உரல், இரும்புப் பூண் போட்ட உலக்கை; களிமண் பூசிய ஊறல் குழிகள், சுண்ணாம்புக் குழிகள், வரிசையான பட்டைச் சாற்றுக் குழிகள்; சாய்வான கட்டை மீது இருகைப் பிடியுள்ள பிறை வடிவ வாங்கிக் கத்தியால் மயிர் மற்றும் சதை சுரண்டல்; ஊசி, தோல் இழுத்துக் கட்டும் சட்டங்கள்.\nsources:\n  - Edgar Thurston: Castes and Tribes of Southern India (1909)\n  - K. T. Sarkar: Theory and Practice of Leather Manufacture (1981)\n  - Central Leather Research Institute: Rural Tanning Practices of Tamil Nadu (CLRI, Chennai)\n---\n\n# Avaram-Bark Pounding Pestles, Soaking Clay Pits & Leather-Scraping Crescent Knives\n\nThe traditional tannery (*thol-padanidum kalam*) was a yard of pits, beams and mortars; its tools are known from ethnography of village tanners and from comparable implements in Iron Age assemblages.\n\n### 1. Bark Mills: Mortars and Pestles\n- Dry avaram bark strips were broken in **granite or wooden mortars (*ural*)** with long **wooden pounding pestles (*ulakkai*)** shod with an **iron ring (*poon*)**, or crushed under a **stone roller**. Fine grist leaches tannin faster; coarse grist keeps the pit liquor clearer.\n\n### 2. Soaking, Liming and Tan Pits\n- **Clay-lined pits** (*kuzhi*) sunk in the yard — round or rectangular, ~1–1.5 m deep — lined with puddled clay and later lime plaster to hold liquor. Three families: **soak pits**, **lime pits (*sunnambu-kuzhi*)** for unhairing, and a **graded row of tan pits** (\"layers\") for the counter-current bark liquors. Large **terracotta jars** served for small skins and for kadukkai infusions.\n- Hides in tan pits were **\"handled\"** — lifted and turned with wooden poles and hooks daily — and **layered** with dry crushed bark sprinkled between them.\n\n### 3. The Crescent Scraping Knife (*vaangi*)\n- The **two-handled crescent / half-moon knife (*vaangi*)**: an iron blade curved in an arc, edged on its concave or convex side and held by wooden handles at both ends, drawn toward the body over the hide draped on a **sloping tanner's beam (*kattai*)**. A **blunt-edged** form unhaired limed hides; a **sharp, turned-edge** form fleshed and shaved.\n- Related tools: the **round knife (*kuzhikatti*)** of the cobbler for cutting soles and straps; **awls (*oosi, thurappanam*)** and **bone/antler slickers**; the **lunate iron \"head-knife\"** that also appears among Iron Age tool assemblages.\n\n### 4. Drying Frames and Stretchers\n- Wooden **stretching frames** with rawhide lacing and **wooden pegs** for pegging hides on the ground; stone **setting slabs** for slicking.\n"
  },
  {
    "slug": "artifact-tough-ox-hide-war-shields-morasum-drum-membranes-and-leather-sandals",
    "file": "artifact-tough-ox-hide-war-shields-morasum-drum-membranes-and-leather-sandals.md",
    "category": "artifact",
    "name_en": "Tough Ox-Hide War Shields, Murasu Drum Membranes & Leather Sandals",
    "name_ta": "உறுதியான எருதுத்தோல் போர்க் கேடயங்கள், முரசுத் தோல் சவ்வுகள் மற்றும் தோல் செருப்புகள்",
    "era": "Sangam Era",
    "year_start": -300,
    "year_end": 300,
    "thinai": "palai",
    "summary_en": "Sangam military leather objects: ox and buffalo butt-leather war shields of two to four 4 to 6 mm plies glued with hide glue and rawhide-stitched over bent-cane rims and wooden battens, oiled, waxed and iron-studded with a guige strap, planted as thol-aranam ramparts; thick raw or lightly tanned bull-hide murasu drum membranes laced in V and W vaar thong patterns with wedges and braces and maru iron-oxide rice tuning paste, heat-tuned parai, tudi and tannumai heads; laminated butt-leather seruppu sandals with toe-loops, iron hobnails and castor-tallow dressing as adi-puthai-aranam.",
    "summary_ta": "எருதுத்தோல் அடுக்குகளைப் பசையிட்டு பிரம்புச் சட்டத்தில் தைத்து எண்ணெய், மெழுகு பூசிய போர்க் கேடயங்கள்; வார்க் கயிற்றால் இறுக்கிய காளைத்தோல் முரசு, மார்ச்சனைப் பசை; நெருப்பில் இழுத்த பறை, துடி, தண்ணுமை; பல அடுக்குத் தோல் அடியுடன் செருப்பு, அடிபுதை அரணம்.",
    "sources": [
      "Purananuru (Ettuthokai), poems on the murasu and shields",
      "P. Sambamoorthy: Catalogue of Musical Instruments Exhibited in the Government Museum, Madras (1955)",
      "G. Egerton: Indian and Oriental Armour (1896)"
    ],
    "content": "---\nslug: artifact-tough-ox-hide-war-shields-morasum-drum-membranes-and-leather-sandals\ncategory: artifact\nname_en: Tough Ox-Hide War Shields, Murasu Drum Membranes & Leather Sandals\nname_ta: உறுதியான எருதுத்தோல் போர்க் கேடயங்கள், முரசுத் தோல் சவ்வுகள் மற்றும் தோல் செருப்புகள்\nera: Sangam Era\nyear_start: -300\nyear_end: 300\nthinai: palai\nsummary_en: Sangam military leather objects: ox and buffalo butt-leather war shields of two to four 4 to 6 mm plies glued with hide glue and rawhide-stitched over bent-cane rims and wooden battens, oiled, waxed and iron-studded with a guige strap, planted as thol-aranam ramparts; thick raw or lightly tanned bull-hide murasu drum membranes laced in V and W vaar thong patterns with wedges and braces and maru iron-oxide rice tuning paste, heat-tuned parai, tudi and tannumai heads; laminated butt-leather seruppu sandals with toe-loops, iron hobnails and castor-tallow dressing as adi-puthai-aranam.\nsummary_ta: எருதுத்தோல் அடுக்குகளைப் பசையிட்டு பிரம்புச் சட்டத்தில் தைத்து எண்ணெய், மெழுகு பூசிய போர்க் கேடயங்கள்; வார்க் கயிற்றால் இறுக்கிய காளைத்தோல் முரசு, மார்ச்சனைப் பசை; நெருப்பில் இழுத்த பறை, துடி, தண்ணுமை; பல அடுக்குத் தோல் அடியுடன் செருப்பு, அடிபுதை அரணம்.\nsources:\n  - Purananuru (Ettuthokai), poems on the murasu and shields\n  - P. Sambamoorthy: Catalogue of Musical Instruments Exhibited in the Government Museum, Madras (1955)\n  - G. Egerton: Indian and Oriental Armour (1896)\n---\n\n# Tough Ox-Hide War Shields, Murasu Drum Membranes & Leather Sandals\n\n### 1. Ox-Hide War Shields\n- **Construction**: two to four plies of **bark-tanned ox- or buffalo-butt leather**, 4–6 mm each, glued with hide glue and stitched with rawhide thong over a **bent-cane rim and wooden cross-battens**; surface **oiled and waxed**, painted or bossed with iron studs, with an inner **rawhide grip and shoulder strap (*guige*)**.\n- **Performance**: layered, curried hide absorbs blade and arrow energy by fibre pull-out and delamination; oil and wax keep it from softening in rain. Tall shields could be **planted in the ground as a rampart (*thol-aranam*)**.\n\n### 2. Murasu Drum Membranes\n- The murasu head is a **thick bull hide** stretched over a large **wooden shell** and laced in a **V/W pattern of leather thongs (*vaar*)** to a lower hoop, tension adjusted by **braces and wedges**. Hides were **limed, shaved to even thickness and left raw or lightly tanned**, since heavy tannage deadens resonance; a **tuning paste** of black iron oxide and boiled rice (*maru*) could be applied to lower and centre the pitch.\n- Smaller membranes: the **parai** frame drum (goat/cattle hide glued to a wooden hoop and **heat-tuned near fire**), the **tudi** hourglass drum, and the **tannumai** barrel drum.\n\n### 3. Leather Sandals (*seruppu*)\n- **Seruppu (செருப்பு)**: soles of **several laminated layers of thick bark-tanned butt leather**, sewn with thong, with a **toe-knob or toe-loop** and ankle straps; warriors and travellers on hot **paalai** gravel wore them as *adi-puthai-aranam* (\"foot-covering armour\"). Some soles were reinforced with **iron hobnails** for grip.\n- Oiled with castor oil and tallow so they stayed supple and resisted sweat and dew; patterns survive in modern **Kolhapuri-type** and Tamil village *kaalani* footwear.\n"
  },
  {
    "slug": "place-dharapuram-ancient-kongu-leather-tanning-and-cure-haven",
    "file": "place-dharapuram-ancient-kongu-leather-tanning-and-cure-haven.md",
    "category": "place",
    "name_en": "Dharapuram: Ancient Kongu Leather Tanning & Cure Haven",
    "name_ta": "தாராபுரம்: பண்டைக் கொங்கு தோல் பதனிடல் மற்றும் பதப்படுத்தும் மையம்",
    "era": "Sangam Era to Colonial Era",
    "year_start": -300,
    "year_end": 1900,
    "thinai": "mullai",
    "summary_en": "Dharapuram on the south bank of the Amaravati river in Tiruppur district 30 km from Kangayam: Virata-puram Vanchi-puri tradition, Kongu Chola seat, Vijayanagara, Madurai Nayaka and Mysore Hyder Ali Tipu garrison town, British Coimbatore Collectorate 1799; Kongu peruvazhi Amaravati valley route from Palghat gap and Karur to Madurai for drovers and hide traders; Dharapuram-Kangayam santhai cattle fairs concentrating fallen-stock hides, Amaravati-bank village tanneries with avaram bark, kankar lime and E.I. kip exports in Nicholson's Coimbatore District Manual; kavalai kamalai water-lift buckets and harness; Amaravati tannery effluent pollution.",
    "summary_ta": "திருப்பூர் மாவட்டத்தில் அமராவதி ஆற்றின் தென்கரையில் தாராபுரம்; விராடபுரம், கொங்குச் சோழர் தலைநகர், நாயக்கர், மைசூர்ப் படைத்தளம்; காங்கேயம் மாட்டுச் சந்தைகள், இறந்த மாடுகளின் தோல் வணிகம்; அமராவதிக் கரையில் ஆவாரம்பட்டைப் பதனிடும் கூடங்கள்; கமலை ஏற்றத் தோல் பைகள்.",
    "sources": [
      "F. A. Nicholson: Manual of the Coimbatore District (Madras, 1887)",
      "W. Francis: Madras District Gazetteers: Coimbatore (1918)",
      "Brenda E. F. Beck: Peasant Society in Konku (1972)",
      "Annual Reports on South Indian Epigraphy: Kongu Chola inscriptions of Dharapuram taluk"
    ],
    "content": "---\nslug: place-dharapuram-ancient-kongu-leather-tanning-and-cure-haven\ncategory: place\nname_en: Dharapuram: Ancient Kongu Leather Tanning & Cure Haven\nname_ta: தாராபுரம்: பண்டைக் கொங்கு தோல் பதனிடல் மற்றும் பதப்படுத்தும் மையம்\nera: Sangam Era to Colonial Era\nyear_start: -300\nyear_end: 1900\nthinai: mullai\nsummary_en: Dharapuram on the south bank of the Amaravati river in Tiruppur district 30 km from Kangayam: Virata-puram Vanchi-puri tradition, Kongu Chola seat, Vijayanagara, Madurai Nayaka and Mysore Hyder Ali Tipu garrison town, British Coimbatore Collectorate 1799; Kongu peruvazhi Amaravati valley route from Palghat gap and Karur to Madurai for drovers and hide traders; Dharapuram-Kangayam santhai cattle fairs concentrating fallen-stock hides, Amaravati-bank village tanneries with avaram bark, kankar lime and E.I. kip exports in Nicholson's Coimbatore District Manual; kavalai kamalai water-lift buckets and harness; Amaravati tannery effluent pollution.\nsummary_ta: திருப்பூர் மாவட்டத்தில் அமராவதி ஆற்றின் தென்கரையில் தாராபுரம்; விராடபுரம், கொங்குச் சோழர் தலைநகர், நாயக்கர், மைசூர்ப் படைத்தளம்; காங்கேயம் மாட்டுச் சந்தைகள், இறந்த மாடுகளின் தோல் வணிகம்; அமராவதிக் கரையில் ஆவாரம்பட்டைப் பதனிடும் கூடங்கள்; கமலை ஏற்றத் தோல் பைகள்.\nsources:\n  - F. A. Nicholson: Manual of the Coimbatore District (Madras, 1887)\n  - W. Francis: Madras District Gazetteers: Coimbatore (1918)\n  - Brenda E. F. Beck: Peasant Society in Konku (1972)\n  - Annual Reports on South Indian Epigraphy: Kongu Chola inscriptions of Dharapuram taluk\n---\n\n# Dharapuram: Ancient Kongu Leather Tanning & Cure Haven\n\n**Dharapuram (தாராபுரம்)**, on the south bank of the **Amaravati river** in present Tiruppur district, was one of the political centres of the Kongu country and sits in the heart of its cattle belt — about 30 km from **Kangayam**, home of the Kangayam breed.\n\n### 1. Historical Setting\n- Local tradition calls it **Virata-puram / Vanchi-puri**; medieval inscriptions show it as a seat of the **Kongu Cholas** (10th–13th c.) and later a garrison town of the **Vijayanagara and Madurai Nayaka** administration and of **Mysore** under Hyder Ali and Tipu Sultan, before passing to the British Coimbatore Collectorate in 1799.\n- The **Amaravati valley** route linked the Palghat gap and Karur (Vanji of the Cheras) with Madurai — the **Kongu peruvazhi** highway used by cattle drovers, salt and hide traders.\n\n### 2. A Hide Market and Tanning Centre\n- Weekly **cattle fairs (*santhai*)** of the Dharapuram–Kangayam belt concentrated fallen-stock hides; salted and dried hides were carted to the tanning villages of the valley.\n- Village tanneries on the **Amaravati banks** used avaram bark gathered from the surrounding dry scrub, lime from local kankar nodules and river water for pits; the 19th-century **Coimbatore District Manual** lists bark-tanned hides and skins among the district's exports to the Madras **E.I. kip** trade.\n- The leather supplied **kavalai (kamalai) water-lift buckets**, cart harness, bullock yokes, sandals and drums for the agrarian and temple economy.\n\n### 3. Modern Continuity\n- Dharapuram and the **Erode–Dindigul** belt remained a vegetable-tanning and finished-leather cluster into the 20th century; effluent from tanneries along the Amaravati became a pollution issue in the 1990s, an ecological legacy of the ancient craft.\n"
  },
  {
    "slug": "institution-chakkiliyar-and-leather-artisan-guilds-and-chieftain-armourer-guilds",
    "file": "institution-chakkiliyar-and-leather-artisan-guilds-and-chieftain-armourer-guilds.md",
    "category": "institution",
    "name_en": "Chakkiliyar & Leather Artisan Guilds and Chieftain Armourer Guilds",
    "name_ta": "சக்கிலியர் மற்றும் தோல் கைவினைஞர் குழுமங்களும் அரசர்–குறுநில மன்னர் படைக்கல ஆக்குநர் குழுமங்களும்",
    "era": "Sangam Era to Colonial Era",
    "year_start": -300,
    "year_end": 1900,
    "thinai": "mullai",
    "summary_en": "Organisation of Tamil leather craft: Purananuru 335 four kudi tudiyan, paanan, paraiyan and kadamban drum-bearers; Silappatikaram Maruvurppakkam tolin tunnar leather stitchers of Puhar; Chakkiliyar Arunthathiyar Telugu and Kannada speaking hereditary leatherworkers of Kongu linked to Vijayanagara and Nayaka migration making kavalai buckets, sandals, harness and drums, flaying fallen stock for thanam grain shares in Brenda Beck's jajmani relations, caste discrimination and the 2009 3 percent Arunthathiyar internal reservation; Chola padai-kalam arsenals, erivirar munai-virar guild warriors and chieftain armourer households paid in maniyam land grants.",
    "summary_ta": "புறநானூறு 335 கூறும் துடியன், பாணன், பறையன், கடம்பன் நான்கு குடிகள்; சிலப்பதிகாரத்தில் மருவூர்ப்பாக்கத்துத் தோலின் துன்னர்; கொங்கு நாட்டுச் சக்கிலியர் (அருந்ததியர்) கமலை, செருப்பு, முரசு செய்தல், இறந்த மாட்டுத் தோல் உரிமை; 2009 அருந்ததியர் 3% உள் ஒதுக்கீடு; சோழர் படைக்கலம், மானியம் பெற்ற கேடயம் செய்யும் குடிகள்.",
    "sources": [
      "Purananuru 335 (Mangudi Kizhar)",
      "Silappatikaram of Ilango Adigal, Puhar Kandam, Indira Vizhavu Oorendra Kaathai",
      "Brenda E. F. Beck: Peasant Society in Konku (1972)",
      "Edgar Thurston: Castes and Tribes of Southern India, Vol. II: Chakkiliyan (1909)"
    ],
    "content": "---\nslug: institution-chakkiliyar-and-leather-artisan-guilds-and-chieftain-armourer-guilds\ncategory: institution\nname_en: Chakkiliyar & Leather Artisan Guilds and Chieftain Armourer Guilds\nname_ta: சக்கிலியர் மற்றும் தோல் கைவினைஞர் குழுமங்களும் அரசர்–குறுநில மன்னர் படைக்கல ஆக்குநர் குழுமங்களும்\nera: Sangam Era to Colonial Era\nyear_start: -300\nyear_end: 1900\nthinai: mullai\nsummary_en: Organisation of Tamil leather craft: Purananuru 335 four kudi tudiyan, paanan, paraiyan and kadamban drum-bearers; Silappatikaram Maruvurppakkam tolin tunnar leather stitchers of Puhar; Chakkiliyar Arunthathiyar Telugu and Kannada speaking hereditary leatherworkers of Kongu linked to Vijayanagara and Nayaka migration making kavalai buckets, sandals, harness and drums, flaying fallen stock for thanam grain shares in Brenda Beck's jajmani relations, caste discrimination and the 2009 3 percent Arunthathiyar internal reservation; Chola padai-kalam arsenals, erivirar munai-virar guild warriors and chieftain armourer households paid in maniyam land grants.\nsummary_ta: புறநானூறு 335 கூறும் துடியன், பாணன், பறையன், கடம்பன் நான்கு குடிகள்; சிலப்பதிகாரத்தில் மருவூர்ப்பாக்கத்துத் தோலின் துன்னர்; கொங்கு நாட்டுச் சக்கிலியர் (அருந்ததியர்) கமலை, செருப்பு, முரசு செய்தல், இறந்த மாட்டுத் தோல் உரிமை; 2009 அருந்ததியர் 3% உள் ஒதுக்கீடு; சோழர் படைக்கலம், மானியம் பெற்ற கேடயம் செய்யும் குடிகள்.\nsources:\n  - Purananuru 335 (Mangudi Kizhar)\n  - Silappatikaram of Ilango Adigal, Puhar Kandam, Indira Vizhavu Oorendra Kaathai\n  - Brenda E. F. Beck: Peasant Society in Konku (1972)\n  - Edgar Thurston: Castes and Tribes of Southern India, Vol. II: Chakkiliyan (1909)\n---\n\n# Chakkiliyar & Leather Artisan Guilds and Chieftain Armourer Guilds\n\n### 1. Sangam Leatherworkers\n- Sangam poetry names occupational communities tied to hide and drum: Purananuru 335 lists the four *kudi* — **tudiyan, paanan, paraiyan and kadamban** — the drum-bearing bards and heralds whose instruments needed hide membranes. **Silappatikaram** (Indira Vizhavu, Maruvurppakkam) lists **\"tolin tunnar\" (தோலின் துன்னர், leather stitchers)** among Puhar's artisans, alongside the *kanjakarar* (bronze-smiths) and *kollar* (smiths).\n- The royal **murasu** had hereditary keepers and drummers; shield and harness makers worked within the **king's or chieftain's arsenal (*padai-kalam*)**.\n\n### 2. Chakkiliyar (Arunthathiyar) of Kongu\n- From the late medieval period, leatherwork in the Kongu country became the hereditary occupation of the **Chakkiliyar** (now usually self-designated **Arunthathiyar**), a Telugu- and Kannada-speaking community whose ancestors are linked by tradition with migrations under Vijayanagara and the Nayakas. In Kongu villages they made **kavalai water-lift buckets, sandals, harness and drums**, flayed fallen cattle and received customary grain shares (*thanam*) from landholding households — a jajmani-type service relationship documented by Brenda Beck.\n- Their craft lore preserved the avaram-bark recipe and the vaangi knife; their position was also one of **severe caste discrimination**, and the 2009 Tamil Nadu **3 % internal reservation for Arunthathiyars** is part of that history.\n\n### 3. Chieftain Armourer Guilds\n- Chola-period inscriptions record **padai-kalam** arsenals and payments to **leatherworkers and drum-makers** attached to regiments and temples; merchant-guild warrior arms (**erivirar, munai-virar**) needed shields and harness. Chieftains of the Kongu and Tondai frontier kept armourer households who **made oiled ox-hide shields, quivers and sword sheaths** in return for land grants (*maniyam*).\n\n### 4. Organisation\n- Production was **household-based and hereditary**: men flayed, tanned and cut; women stitched, braided thongs and finished; specialised **drum-makers** formed a separate sub-craft. Customary rights over **fallen stock in a given village territory** functioned like a guild monopoly.\n"
  },
  {
    "slug": "text-sangam-purananuru-and-mullaippattu-descriptions-of-leather-shields-and-drums",
    "file": "text-sangam-purananuru-and-mullaippattu-descriptions-of-leather-shields-and-drums.md",
    "category": "text",
    "name_en": "Sangam Purananuru & Mullaippattu Descriptions of Leather Shields & Drums",
    "name_ta": "சங்கப் புறநானூறு மற்றும் முல்லைப்பாட்டில் தோல் கேடயங்கள், முரசுகள் பற்றிய வருணனைகள்",
    "era": "Sangam Era",
    "year_start": -100,
    "year_end": 250,
    "thinai": "mullai",
    "summary_en": "Sangam textual record of leather war gear: Purananuru 50 of Mosikeeranar sleeping on the murasu-kattil couch of Cheral Irumporai's war drum dressed in bull hide and garlanded with uzhinai while the king fans him; vendru-kol-erutthin thol hide of the victorious bull, vetri-murasu and nyaya-murasu; thol shields raised against arrows, pierced and laid at nadukal hero-stones, oiled and dark; Napputhanar's 103-line Mullaippattu paasarai war camp with thorn fence, Yavana guards, armed women watch and naazhigai water-clock keepers, quivers, shields and drums; seruppu adi-puthai-aranam sandals and the todi kaivalai bowman's arm-guard.",
    "summary_ta": "புறநானூறு 50: மோசிகீரனார் சேரல் இரும்பொறையின் முரசுக் கட்டிலில் உறங்க, மன்னன் கவரி வீசுதல்; வென்ற காளையின் தோல் போர்த்த முரசு, வெற்றி முரசு, நீதி முரசு; அம்பு மழைக்கு எதிரே ஏந்திய தோல் கேடயம், நடுகல்; நப்பூதனாரின் முல்லைப்பாட்டில் பாசறை, யவனக் காவலர், நாழிகைக் கணக்கர்; செருப்பு, தொடி.",
    "sources": [
      "Purananuru 50 (Mosikeeranar) and puram war poems, ed. U. V. Swaminatha Iyer",
      "Mullaippattu of Napputhanar (Pattuppattu), with Nachchinarkkiniyar's commentary",
      "J. V. Chelliah: Pattupattu: Ten Tamil Idylls (1946)",
      "George L. Hart and Hank Heifetz: The Four Hundred Songs of War and Wisdom (Columbia, 1999)"
    ],
    "content": "---\nslug: text-sangam-purananuru-and-mullaippattu-descriptions-of-leather-shields-and-drums\ncategory: text\nname_en: Sangam Purananuru & Mullaippattu Descriptions of Leather Shields & Drums\nname_ta: சங்கப் புறநானூறு மற்றும் முல்லைப்பாட்டில் தோல் கேடயங்கள், முரசுகள் பற்றிய வருணனைகள்\nera: Sangam Era\nyear_start: -100\nyear_end: 250\nthinai: mullai\nsummary_en: Sangam textual record of leather war gear: Purananuru 50 of Mosikeeranar sleeping on the murasu-kattil couch of Cheral Irumporai's war drum dressed in bull hide and garlanded with uzhinai while the king fans him; vendru-kol-erutthin thol hide of the victorious bull, vetri-murasu and nyaya-murasu; thol shields raised against arrows, pierced and laid at nadukal hero-stones, oiled and dark; Napputhanar's 103-line Mullaippattu paasarai war camp with thorn fence, Yavana guards, armed women watch and naazhigai water-clock keepers, quivers, shields and drums; seruppu adi-puthai-aranam sandals and the todi kaivalai bowman's arm-guard.\nsummary_ta: புறநானூறு 50: மோசிகீரனார் சேரல் இரும்பொறையின் முரசுக் கட்டிலில் உறங்க, மன்னன் கவரி வீசுதல்; வென்ற காளையின் தோல் போர்த்த முரசு, வெற்றி முரசு, நீதி முரசு; அம்பு மழைக்கு எதிரே ஏந்திய தோல் கேடயம், நடுகல்; நப்பூதனாரின் முல்லைப்பாட்டில் பாசறை, யவனக் காவலர், நாழிகைக் கணக்கர்; செருப்பு, தொடி.\nsources:\n  - Purananuru 50 (Mosikeeranar) and puram war poems, ed. U. V. Swaminatha Iyer\n  - Mullaippattu of Napputhanar (Pattuppattu), with Nachchinarkkiniyar's commentary\n  - J. V. Chelliah: Pattupattu: Ten Tamil Idylls (1946)\n  - George L. Hart and Hank Heifetz: The Four Hundred Songs of War and Wisdom (Columbia, 1999)\n---\n\n# Sangam Purananuru & Mullaippattu Descriptions of Leather Shields & Drums\n\n### 1. Purananuru on the Murasu\n- **Purananuru 50 (Mosikeeranar)**: the poet, exhausted, unknowingly lies down on the **murasu-kattil** — the consecrated couch of the royal war drum of **Cheral Irumporai** — a capital offence; instead of punishing him the king **fans him with a whisk**. The poem describes the drum as **dressed in the hide of a bull, its frame of dark wood, garlanded with uzhinai and peacock-feather blue**, and bathed and worshipped like a deity.\n- Many puram poems speak of the **\"murasu covered with the hide of a bull that won its fight\" (*vendru-kol-erutthin thol*)**, of drums beaten at dawn for war, and of the **victory drum (*vetri-murasu*)** and the **justice drum (*nyaya-murasu*)** of the palace gate.\n\n### 2. Shields in Puram Poetry\n- *Thol* as shield recurs: warriors **raise the shield against a rain of arrows**, a hero's **shield is pierced through**, and the dead are honoured with their **broken shields and spears** at the *nadukal* hero-stone. Shields described as **oiled, dark, and heavy** carry the image of hide cured and stuffed with fat.\n\n### 3. Mullaippattu (Napputhanar, Pattuppattu)\n- The 103-line **Mullaippattu** describes the king's **war camp (*paasarai*)** in the forest: tents of cloth, a **fence of thorns**, bows planted as poles, **Yavana guards** and armed women keeping the night watch, and the **naazhigai** water-clock keepers announcing the hours. Elephants are fed and soldiers sleep with weapons beside them; the poem closes with **drums, conches and the trumpets of victory** as the king returns to the waiting heroine.\n- The camp is a world of leather: **quivers, sword-belts, shields stacked by the tents and drums sounded at the watches**.\n\n### 4. Sandals and Arm-Guards\n- Sangam poems on the hard *paalai* road mention **seruppu / adi-puthai-aranam** foot-coverings of travellers and warriors, and the hero's **todi** on the arm — the bracelet that doubles as the bowman's guard (*kaivalai*).\n"
  }
]

EDGES = [
  [
    "technology-ancient-tamil-vegetable-tanning-avaram-bark-and-kadukkai-liquor-technology",
    "applies_concept",
    "concept-condensed-tannin-collagen-crosslinking-biochemistry-and-shrinkage-temperature",
    "material_culture",
    "Sangam Era",
    "Avaram condensed and kadukkai hydrolysable tannins cross-link collagen and raise shrinkage temperature",
    "Covington 2009"
  ],
  [
    "technology-ancient-tamil-vegetable-tanning-avaram-bark-and-kadukkai-liquor-technology",
    "utilizes_artifact",
    "artifact-avaram-bark-pounding-pestles-soaking-clay-pits-and-leather-scraping-crescent-knives",
    "material_culture",
    "Sangam Era",
    "Bark pestles, lime and tan pits and vaangi knives are the tanning toolkit",
    "Sarkar 1981"
  ],
  [
    "technology-ancient-tamil-vegetable-tanning-avaram-bark-and-kadukkai-liquor-technology",
    "precedes",
    "technology-leather-oil-currying-shagreen-buffing-and-water-repellent-wax-finishing",
    "material_culture",
    "Sangam Era",
    "Pit-tanned crust leather is curried, buffed and waxed before use",
    "Sharphouse 1983"
  ],
  [
    "concept-dharapuram-and-kongu-cattle-hide-flaying-salting-and-drying-ecology",
    "supplies",
    "technology-ancient-tamil-vegetable-tanning-avaram-bark-and-kadukkai-liquor-technology",
    "material_culture",
    "Sangam Era to Colonial Era",
    "Kongu fallen-stock hides, salted and dried, are the raw material of bark tanning",
    "Nicholson 1887"
  ],
  [
    "concept-dharapuram-and-kongu-cattle-hide-flaying-salting-and-drying-ecology",
    "manifested_at",
    "place-dharapuram-ancient-kongu-leather-tanning-and-cure-haven",
    "material_culture",
    "Sangam Era to Colonial Era",
    "Dharapuram-Kangayam cattle belt concentrates hide flaying and curing",
    "Beck 1972"
  ],
  [
    "technology-leather-oil-currying-shagreen-buffing-and-water-repellent-wax-finishing",
    "utilizes_artifact",
    "artifact-tough-ox-hide-war-shields-morasum-drum-membranes-and-leather-sandals",
    "material_culture",
    "Sangam Era",
    "Oiled and waxed curried hide makes shields and sandals weatherproof",
    "Thomson 2006"
  ],
  [
    "concept-sangam-military-leather-craft-quivers-scabbards-shields-and-drum-heads",
    "utilizes_artifact",
    "artifact-tough-ox-hide-war-shields-morasum-drum-membranes-and-leather-sandals",
    "material_culture",
    "Sangam Era",
    "Shields, murasu membranes and seruppu are the core objects of Sangam military leather",
    "Purananuru"
  ],
  [
    "concept-sangam-military-leather-craft-quivers-scabbards-shields-and-drum-heads",
    "documented_in",
    "text-sangam-purananuru-and-mullaippattu-descriptions-of-leather-shields-and-drums",
    "material_culture",
    "Sangam Era",
    "Purananuru and Mullaippattu describe shields, drums and camp leather gear",
    "Hart and Heifetz 1999"
  ],
  [
    "institution-chakkiliyar-and-leather-artisan-guilds-and-chieftain-armourer-guilds",
    "governs_place",
    "place-dharapuram-ancient-kongu-leather-tanning-and-cure-haven",
    "material_culture",
    "Medieval Era to Colonial Era",
    "Hereditary Chakkiliyar leatherworkers held fallen-stock rights in Kongu villages",
    "Beck 1972; Thurston 1909"
  ],
  [
    "institution-chakkiliyar-and-leather-artisan-guilds-and-chieftain-armourer-guilds",
    "organizes_practice",
    "concept-sangam-military-leather-craft-quivers-scabbards-shields-and-drum-heads",
    "material_culture",
    "Sangam Era to Medieval Era",
    "Arsenal armourer households and drum-makers produced military leather",
    "Silappatikaram; Chola inscriptions"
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
