#!/usr/bin/env python3
"""
Harvester: Batch 57 - Ancient Tamil Sesame (Ellu) & Marachekku Cold-Pressed Oil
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
    "slug": "technology-marachekku-rotary-wooden-mortar-pestle-cold-pressing-and-oil-clarification-technology",
    "file": "technology-marachekku-rotary-wooden-mortar-pestle-cold-pressing-and-oil-clarification-technology.md",
    "category": "technology",
    "name_en": "Marachekku Rotary Wooden Mortar-Pestle Cold Pressing & Oil Clarification Technology",
    "name_ta": "மரச்செக்கு சுழல் மர உரல்-உலக்கை குளிர் அழுத்தம் மற்றும் எண்ணெய் தெளிவாக்கத் தொழில்நுட்பம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "mullai",
    "summary_en": "Marachekku cold-pressing cycle for sesame (ellu): a slanted wooden ulakkai pestle gyrates inside a fixed wooden ural mortar at 4 to 6 revolutions per minute, crushing the seed charge by shear and compression while frictional heat is held below 40 degrees Celsius; the expressed oil is then clarified by sun-settling, kasadu sediment decantation and cloth filtration (vadikattuthal) over three to seven days.",
    "summary_ta": "எள்ளுக்கான மரச்செக்கு குளிர் அழுத்தச் சுழற்சி: நிலையான மர உரலுக்குள் சாய்ந்த மர உலக்கை நிமிடத்திற்கு 4 முதல் 6 சுற்று சுழன்று விதையை நசுக்குகிறது; உராய்வு வெப்பம் 40 பாகை செல்சியஸுக்குக் கீழ் வைக்கப்படுகிறது; பின்னர் வெயிலில் தெளிய வைத்தல், கசடு இறுத்தல், துணியால் வடிகட்டுதல் மூலம் எண்ணெய் தெளிவாக்கப்படுகிறது.",
    "sources": [
      "Patittruppathu (Chera decads)",
      "Khadi and Village Industries Commission: Village Oil Industry Manuals",
      "K. T. Achaya, Ghani: The Traditional Oilmill of India (1993)"
    ],
    "content": "---\nslug: technology-marachekku-rotary-wooden-mortar-pestle-cold-pressing-and-oil-clarification-technology\ncategory: technology\nname_en: Marachekku Rotary Wooden Mortar-Pestle Cold Pressing & Oil Clarification Technology\nname_ta: மரச்செக்கு சுழல் மர உரல்-உலக்கை குளிர் அழுத்தம் மற்றும் எண்ணெய் தெளிவாக்கத் தொழில்நுட்பம்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: mullai\nsummary_en: Marachekku cold-pressing cycle for sesame (ellu): a slanted wooden ulakkai pestle gyrates inside a fixed wooden ural mortar at 4 to 6 revolutions per minute, crushing the seed charge by shear and compression while frictional heat is held below 40 degrees Celsius; the expressed oil is then clarified by sun-settling, kasadu sediment decantation and cloth filtration (vadikattuthal) over three to seven days.\nsummary_ta: எள்ளுக்கான மரச்செக்கு குளிர் அழுத்தச் சுழற்சி: நிலையான மர உரலுக்குள் சாய்ந்த மர உலக்கை நிமிடத்திற்கு 4 முதல் 6 சுற்று சுழன்று விதையை நசுக்குகிறது; உராய்வு வெப்பம் 40 பாகை செல்சியஸுக்குக் கீழ் வைக்கப்படுகிறது; பின்னர் வெயிலில் தெளிய வைத்தல், கசடு இறுத்தல், துணியால் வடிகட்டுதல் மூலம் எண்ணெய் தெளிவாக்கப்படுகிறது.\nsources:\n  - Patittruppathu (Chera decads)\n  - Khadi and Village Industries Commission: Village Oil Industry Manuals\n  - K. T. Achaya, Ghani: The Traditional Oilmill of India (1993)\n---\n\n# Marachekku Rotary Wooden Mortar-Pestle Cold Pressing & Oil Clarification Technology\n\nThe *marachekku* (மரச்செக்கு, literally \"wooden press\") is the Tamil member of the pan-South-Asian *ghani* family. Unlike the screw expeller, which squeezes seed against a perforated barrel at 80 to 120 degrees Celsius, the marachekku works by the slow gyration of a wooden pestle (*ulakkai* / உலக்கை) inside a wooden mortar (*ural* / உரல்). It yields *nallennai* (நல்லெண்ணெய், \"the good oil\") with its native lignans, tocopherols and aroma intact.\n\n### 1. Kinematics of the Pestle\n- The mortar is a single upright log, sunk about 1.2 to 1.5 m into a rammed-earth pit and standing about 0.9 m above ground. A conical cavity (*kuzhi*) about 35 to 45 cm in diameter is carved into its top.\n- The pestle stands slanted in the cavity. Its foot bears against the cavity floor, and its head is tied by a short link to the end of a horizontal sweep beam (*kanai* / கணை). The beam's other end runs in a groove around the mortar's collar.\n- A bullock walking a circular track of 4 to 5 m radius drags the beam around at 4 to 6 revolutions per minute. The pestle therefore precesses around the cavity wall like a conical pendulum. Seed caught between the pestle flank and the mortar wall is torn by **shear** and then flattened by **compression**.\n- Because pestle velocity at the seed interface is only about 0.15 to 0.25 m/s, the frictional heat flux stays low. The seed cake rarely exceeds 35 to 40 degrees Celsius. This is the **thermal ceiling of cold pressing**, the reason marachekku oil is classed as *kulir azhutham* (குளிர் அழுத்தம்).\n\n### 2. Charge Cycle and Temperature Regulation\n- One charge is 8 to 12 kg of cleaned sesame. The *chekku-karar* (presser) adds water or jaggery syrup in small doses (\"*thanni thelithal*\"). This keeps the cake plastic and stops it from caking hard against the wall.\n- If the operator feels the cake turn warm (above roughly 40 degrees Celsius, which a trained palm can sense), they slow the bullock or pause the circuit. Above this threshold, sesamolin begins to hydrolyse, chlorophyll pigments darken and volatile pyrazines are lost.\n- A full charge takes 60 to 90 minutes. Oil wells up and pools in the cavity. The presser draws it off with a coconut-shell ladle (*sirattai agappai*) or lets it run through a bored drain hole (*ennai thoombu*) into a collecting pot.\n- Typical recovery is 40 to 44 percent of seed weight against a theoretical 48 to 52 percent oil content. The residual cake (*punnakku* / பிண்ணாக்கு) retains 8 to 12 percent oil and is fed to cattle.\n\n### 3. Clarification (*Vadikattuthal* / வடிகட்டுதல்)\n- Fresh press oil is turbid, carrying fine seed meal, mucilage and water (*kasadu* / கசடு).\n- **Sun-settling:** the oil stands in wide earthenware or brass vessels in direct sunlight for 3 to 7 days. Solar warming lowers viscosity, so the suspended fines sediment under gravity (Stokes settling) without being cooked.\n- **Decantation:** the clear upper layer is siphoned or poured off. The dense *kasadu* foots are pressed again or used as lamp oil.\n- **Cloth filtration:** the decanted oil is passed through layered handloom cotton filter cloths to give a bright, golden, sediment-free *nallennai*.\n\n### 4. Quality Signatures\n- Low free fatty acid (under 1 percent as oleic acid) and low peroxide value. The oil keeps a characteristic nutty, raw-seed aroma and an amber-gold colour, with no roasted bitterness.\n- Retained sesamolin and sesamin provide a natural antioxidant reserve (see the sesamol and sesamolin lignan concept), giving months of shelf stability without refining or added preservatives.\n"
  },
  {
    "slug": "technology-ellu-seed-cleaning-palm-jaggery-blending-and-antioxidant-stabilized-oil-settling-technology",
    "file": "technology-ellu-seed-cleaning-palm-jaggery-blending-and-antioxidant-stabilized-oil-settling-technology.md",
    "category": "technology",
    "name_en": "Ellu Seed Cleaning, Palm Jaggery Blending & Antioxidant-Stabilized Oil Settling Technology",
    "name_ta": "எள் விதை சுத்திகரிப்பு, பனங்கருப்பட்டி கலவை மற்றும் ஆக்ஸிஜனேற்றத் தடுப்பு எண்ணெய் தெளிவு தொழில்நுட்பம்",
    "era": "Medieval Era to Modern Era",
    "year_start": 600,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Pre-press conditioning of sesame for the chekku: winnowing on the muram tray, flotation washing to remove stones and immature light seed, sun-drying to 5 to 6 percent moisture, then blending 5 to 10 percent crushed palm jaggery (panang karupatti) into the charge so its sugars bind fines, absorb moisture and accelerate settling of an antioxidant-stabilized, low-turbidity oil.",
    "summary_ta": "செக்கிற்கு முன் எள் தயாரிப்பு: முறத்தில் புடைத்தல், நீரில் மிதக்க வைத்து கல் மற்றும் பதர் நீக்குதல், 5-6 சதவீத ஈரப்பதம் வரை வெயிலில் உலர்த்துதல், பின்னர் 5-10 சதவீத பனங்கருப்பட்டியைக் கலந்து நுண் துகள்களைப் பிணைத்து ஈரத்தை உறிஞ்சி எண்ணெய் விரைவில் தெளிய வைக்கும் முறை.",
    "sources": [
      "Tamil Nadu Agricultural University: Sesame Post-Harvest Bulletins",
      "Oral traditions of Vaniyar chekku families, Kongu and Thanjavur",
      "K. T. Achaya, Ghani: The Traditional Oilmill of India (1993)"
    ],
    "content": "---\nslug: technology-ellu-seed-cleaning-palm-jaggery-blending-and-antioxidant-stabilized-oil-settling-technology\ncategory: technology\nname_en: Ellu Seed Cleaning, Palm Jaggery Blending & Antioxidant-Stabilized Oil Settling Technology\nname_ta: எள் விதை சுத்திகரிப்பு, பனங்கருப்பட்டி கலவை மற்றும் ஆக்ஸிஜனேற்றத் தடுப்பு எண்ணெய் தெளிவு தொழில்நுட்பம்\nera: Medieval Era to Modern Era\nyear_start: 600\nyear_end: 2026\nthinai: marutham\nsummary_en: Pre-press conditioning of sesame for the chekku: winnowing on the muram tray, flotation washing to remove stones and immature light seed, sun-drying to 5 to 6 percent moisture, then blending 5 to 10 percent crushed palm jaggery (panang karupatti) into the charge so its sugars bind fines, absorb moisture and accelerate settling of an antioxidant-stabilized, low-turbidity oil.\nsummary_ta: செக்கிற்கு முன் எள் தயாரிப்பு: முறத்தில் புடைத்தல், நீரில் மிதக்க வைத்து கல் மற்றும் பதர் நீக்குதல், 5-6 சதவீத ஈரப்பதம் வரை வெயிலில் உலர்த்துதல், பின்னர் 5-10 சதவீத பனங்கருப்பட்டியைக் கலந்து நுண் துகள்களைப் பிணைத்து ஈரத்தை உறிஞ்சி எண்ணெய் விரைவில் தெளிய வைக்கும் முறை.\nsources:\n  - Tamil Nadu Agricultural University: Sesame Post-Harvest Bulletins\n  - Oral traditions of Vaniyar chekku families, Kongu and Thanjavur\n  - K. T. Achaya, Ghani: The Traditional Oilmill of India (1993)\n---\n\n# Ellu Seed Cleaning, Palm Jaggery Blending & Antioxidant-Stabilized Oil Settling Technology\n\nThe quality of marachekku *nallennai* depends as much on how the seed is prepared as on the pressing itself. Tamil oil-pressing households developed a fixed sequence of cleaning, conditioning and blending. Its signature step is adding palm jaggery (*panang karupatti* / பனங்கருப்பட்டி) to the seed charge.\n\n### 1. Seed Cleaning\n- **Winnowing:** threshed sesame is tossed on the bamboo winnowing tray (*muram* / முறம்) to blow off chaff, capsule fragments and dust.\n- **Flotation washing:** the seed is stirred in water-filled earthen vats. Sound, oil-rich seed sinks, while immature, hollow and insect-bored seed (*pathar* / பதர்) floats and is skimmed away. Dense stones and soil clods settle to the bottom and are left behind when the seed is lifted out in perforated baskets.\n- **Sun-drying:** washed seed is spread thinly on swept, cow-dung-plastered threshing floors (*kalam* / களம்) and dried to 5 to 6 percent moisture. Over-dry seed gives a powdery cake that will not release oil. Wet seed emulsifies and gives cloudy oil.\n\n### 2. Palm Jaggery Blending\n- Crushed *karupatti* at roughly 5 to 10 percent of seed weight (traditionally \"one palam of jaggery per marakkal of ellu\") is sprinkled into the marachekku charge midway through crushing.\n- **Functional roles:**\n  - **Hygroscopic binder:** its sucrose and invert sugars absorb free water released from the seed. This prevents a stable oil-in-water emulsion and helps the oil separate cleanly.\n  - **Fines aggregation:** sticky sugar syrup agglomerates fine meal particles into the cake, so less sediment is carried into the oil.\n  - **Maillard and phenolic contribution:** trace Maillard products and palm-sap polyphenols in unrefined karupatti add mild reducing capacity. Tradition holds that this makes the oil sweeter and slower to go rancid.\n- The jaggery stays almost entirely in the press cake (*punnakku*), which becomes a sweeter, more palatable cattle feed.\n\n### 3. Antioxidant-Stabilized Settling\n- Oil drawn from a jaggery-blended charge is settled in covered earthen vessels for 3 to 5 days.\n- Because the oil reaches the settling vessel with less suspended water, it is far less exposed to hydrolytic rancidity and microbial growth. Its endogenous lignans (sesamolin, sesamin) and gamma-tocopherol remain intact. This **antioxidant-stabilized** oil keeps for 6 to 12 months in sealed earthenware.\n- Settled foots, rich in sugar and fines, are skimmed off and burnt in household lamps.\n\n### 4. Seed Varieties\n- Black sesame (*karuppu ellu* / கருப்பு எள்) is preferred for medicinal oils and ritual use. Brown and white (*vellai ellu*) types yield lighter edible oil.\n- Older dryland landraces of Kongu and southern Tamil country were valued for high lignan content and drought hardiness.\n"
  },
  {
    "slug": "concept-sesamol-and-sesamolin-lignan-antioxidant-biochemistry-and-thermal-stability",
    "file": "concept-sesamol-and-sesamolin-lignan-antioxidant-biochemistry-and-thermal-stability.md",
    "category": "concept",
    "name_en": "Sesamol & Sesamolin Lignan Antioxidant Biochemistry and Thermal Stability",
    "name_ta": "செசமால் மற்றும் செசமோலின் லிக்னன் ஆக்ஸிஜனேற்றத் தடுப்பு உயிர்வேதியியல் மற்றும் வெப்ப நிலைப்புத்தன்மை",
    "era": "Timeless",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Biochemistry of sesame lignans: sesamolin, an acetal-linked furofuran lignan, hydrolyses under acid or heat into free sesamol (3,4-methylenedioxyphenol) and sesaminol, whose phenolic hydroxyl groups donate hydrogen to quench lipid peroxyl radicals; together with gamma-tocopherol they extend Rancimat oxidative induction time and give sesame oil exceptional frying and storage thermal stability despite 40 percent linoleic acid.",
    "summary_ta": "எள் லிக்னன் உயிர்வேதியியல்: செசமோலின் அமிலம் அல்லது வெப்பத்தால் நீராற்பகுப்படைந்து செசமால் மற்றும் செசமினால் உருவாகின்றன; அவற்றின் பீனாலிக் ஹைட்ராக்சில் குழுக்கள் கொழுப்பு பெராக்சில் தனி உறுப்புகளை அடக்குகின்றன; காமா-டோகோபெரோலுடன் சேர்ந்து நல்லெண்ணெய்க்கு அசாதாரண வெப்ப நிலைப்புத்தன்மை தருகின்றன.",
    "sources": [
      "Fukuda et al., Journal of the American Oil Chemists' Society (sesame lignans)",
      "Namiki, Critical Reviews in Food Science and Nutrition: Nutraceutical functions of sesame",
      "Siddha Materia Medica (Gunapadam): Ellu and Nallennai"
    ],
    "content": "---\nslug: concept-sesamol-and-sesamolin-lignan-antioxidant-biochemistry-and-thermal-stability\ncategory: concept\nname_en: Sesamol & Sesamolin Lignan Antioxidant Biochemistry and Thermal Stability\nname_ta: செசமால் மற்றும் செசமோலின் லிக்னன் ஆக்ஸிஜனேற்றத் தடுப்பு உயிர்வேதியியல் மற்றும் வெப்ப நிலைப்புத்தன்மை\nera: Timeless\nyear_start: -300\nyear_end: 2026\nthinai: marutham\nsummary_en: Biochemistry of sesame lignans: sesamolin, an acetal-linked furofuran lignan, hydrolyses under acid or heat into free sesamol (3,4-methylenedioxyphenol) and sesaminol, whose phenolic hydroxyl groups donate hydrogen to quench lipid peroxyl radicals; together with gamma-tocopherol they extend Rancimat oxidative induction time and give sesame oil exceptional frying and storage thermal stability despite 40 percent linoleic acid.\nsummary_ta: எள் லிக்னன் உயிர்வேதியியல்: செசமோலின் அமிலம் அல்லது வெப்பத்தால் நீராற்பகுப்படைந்து செசமால் மற்றும் செசமினால் உருவாகின்றன; அவற்றின் பீனாலிக் ஹைட்ராக்சில் குழுக்கள் கொழுப்பு பெராக்சில் தனி உறுப்புகளை அடக்குகின்றன; காமா-டோகோபெரோலுடன் சேர்ந்து நல்லெண்ணெய்க்கு அசாதாரண வெப்ப நிலைப்புத்தன்மை தருகின்றன.\nsources:\n  - Fukuda et al., Journal of the American Oil Chemists' Society (sesame lignans)\n  - Namiki, Critical Reviews in Food Science and Nutrition: Nutraceutical functions of sesame\n  - Siddha Materia Medica (Gunapadam): Ellu and Nallennai\n---\n\n# Sesamol & Sesamolin Lignan Antioxidant Biochemistry and Thermal Stability\n\nSesame oil (*Sesamum indicum*, Tamil *ellu* / எள், oil *nallennai* / நல்லெண்ணெய்) carries about 40 to 45 percent linoleic acid (C18:2), a polyunsaturated fatty acid that would normally make an oil oxidise quickly. Yet traditional cold-pressed sesame oil is among the most rancidity-resistant vegetable oils known. The explanation lies in its unique **lignan** fraction.\n\n### 1. The Lignan Inventory\n- **Sesamin** (0.4 to 1.0 percent of oil): a furofuran lignan with two methylenedioxyphenyl groups. It has little direct antioxidant activity in the oil, but is metabolised in the liver to catechol forms that inhibit delta-5 desaturase.\n- **Sesamolin** (0.3 to 0.6 percent): structurally unusual, with one aryl group linked through an **acetal oxygen** bridge. That bond is thermally and acid labile.\n- **Sesamol** (3,4-methylenedioxyphenol): a small phenol present only in traces in raw seed. It is liberated when sesamolin breaks down.\n- **Sesaminol**: formed when the sesamolin fragments intramolecularly transpose during acid-catalysed bleaching or heating.\n\n### 2. Sesamolin Hydrolysis Pathway\n- Under heat (frying above about 160 degrees Celsius), during roasting, or in contact with acid earths, the sesamolin acetal cleaves. This yields **free sesamol** plus a samin fragment, which can recombine as **sesaminol** epimers.\n- Cold marachekku pressing below 40 degrees Celsius keeps sesamolin mostly **intact as a latent reservoir**. When the oil is later heated in the kitchen, sesamolin progressively releases sesamol in situ. The result is an antioxidant that is \"switched on by heat\", exactly when it is needed.\n\n### 3. Radical Scavenging Mechanism\n- Lipid autoxidation propagates through peroxyl radicals (LOO*) that abstract hydrogen from bis-allylic methylene groups of linoleate.\n- The **phenolic hydroxyl** of sesamol and sesaminol donates a hydrogen atom to LOO*, ending the chain. The resulting aryloxyl radical is resonance-stabilised by the methylenedioxy ring and does not propagate.\n- **Gamma-tocopherol** (about 50 to 60 mg per 100 g of oil) acts synergistically. Sesame lignans spare and regenerate tocopherol, raising the oil's total antioxidant capacity.\n\n### 4. Thermal and Storage Stability Metrics\n- **Rancimat / Oxidative Stability Index:** unrefined sesame oil shows induction periods several times longer than its fatty-acid profile predicts, often rivalling high-oleic oils.\n- **Frying stability:** in repeated deep-frying, sesame oil accumulates polar compounds more slowly, because sesamol generated from sesamolin replenishes the antioxidant pool.\n- **Roasted versus cold-pressed:** roasted (East Asian style) sesame oil has more free sesamol from thermal conversion. Cold-pressed Tamil nallennai has more intact sesamolin and a longer latent stability reserve.\n\n### 5. Siddha Perspective\n- The Siddha *Gunapadam* calls nallennai the oil that \"does not spoil\" (*kedaatha ennai*) and prescribes it as the base vehicle (*thailam* base) for long-stored medicated oils. This empirical observation matches the lignan stabilisation chemistry above.\n"
  },
  {
    "slug": "concept-sangam-mullai-ellu-intercropping-draught-bullock-torque-mechanics-and-agro-ecology",
    "file": "concept-sangam-mullai-ellu-intercropping-draught-bullock-torque-mechanics-and-agro-ecology.md",
    "category": "concept",
    "name_en": "Sangam Mullai Ellu Intercropping, Draught Bullock Torque Mechanics & Agro-Ecology",
    "name_ta": "சங்க கால முல்லை நில எள் ஊடுபயிர், உழவு எருது திருப்புவிசை இயக்கவியல் மற்றும் வேளாண் சூழலியல்",
    "era": "Sangam Era to Medieval Era",
    "year_start": -300,
    "year_end": 1300,
    "thinai": "mullai",
    "summary_en": "Agro-ecology and animal-power physics of the Mullai pastoral-forest tract: rain-fed sesame intercropped with varagu and samai millets, horse gram (kollu) and pulses on red loam after the north-east monsoon; and the torque mechanics of a single draught bullock exerting 400 to 600 newtons of tractive pull on a 4 metre sweep lever arm, generating roughly 1600 to 2400 newton-metres of torque at the chekku mortar.",
    "summary_ta": "முல்லை நில மேய்ச்சல்-காட்டு வேளாண் சூழல்: வடகிழக்குப் பருவமழைக்குப் பின் செம்மண்ணில் வரகு, சாமை, கொள்ளு ஆகியவற்றுடன் எள் ஊடுபயிராக மானாவாரி சாகுபடி; ஒற்றை உழவு எருது 4 மீட்டர் கணையில் 400-600 நியூட்டன் இழுவிசை செலுத்தி செக்கு உரலில் 1600-2400 நியூட்டன்-மீட்டர் திருப்புவிசை உருவாக்கும் இயக்கவியல்.",
    "sources": [
      "Ainkurunuru: Mullai decads (Peyanar)",
      "Mullaippattu (Pattuppattu)",
      "Tolkappiyam: Porulathikaram (thinai classification)",
      "FAO Draught Animal Power Manuals"
    ],
    "content": "---\nslug: concept-sangam-mullai-ellu-intercropping-draught-bullock-torque-mechanics-and-agro-ecology\ncategory: concept\nname_en: Sangam Mullai Ellu Intercropping, Draught Bullock Torque Mechanics & Agro-Ecology\nname_ta: சங்க கால முல்லை நில எள் ஊடுபயிர், உழவு எருது திருப்புவிசை இயக்கவியல் மற்றும் வேளாண் சூழலியல்\nera: Sangam Era to Medieval Era\nyear_start: -300\nyear_end: 1300\nthinai: mullai\nsummary_en: Agro-ecology and animal-power physics of the Mullai pastoral-forest tract: rain-fed sesame intercropped with varagu and samai millets, horse gram (kollu) and pulses on red loam after the north-east monsoon; and the torque mechanics of a single draught bullock exerting 400 to 600 newtons of tractive pull on a 4 metre sweep lever arm, generating roughly 1600 to 2400 newton-metres of torque at the chekku mortar.\nsummary_ta: முல்லை நில மேய்ச்சல்-காட்டு வேளாண் சூழல்: வடகிழக்குப் பருவமழைக்குப் பின் செம்மண்ணில் வரகு, சாமை, கொள்ளு ஆகியவற்றுடன் எள் ஊடுபயிராக மானாவாரி சாகுபடி; ஒற்றை உழவு எருது 4 மீட்டர் கணையில் 400-600 நியூட்டன் இழுவிசை செலுத்தி செக்கு உரலில் 1600-2400 நியூட்டன்-மீட்டர் திருப்புவிசை உருவாக்கும் இயக்கவியல்.\nsources:\n  - Ainkurunuru: Mullai decads (Peyanar)\n  - Mullaippattu (Pattuppattu)\n  - Tolkappiyam: Porulathikaram (thinai classification)\n  - FAO Draught Animal Power Manuals\n---\n\n# Sangam Mullai Ellu Intercropping, Draught Bullock Torque Mechanics & Agro-Ecology\n\nSesame in the ancient Tamil country was overwhelmingly a crop of the **Mullai** (முல்லை) landscape: the scrub forest and pasture belt between the hills (Kurinji) and the river deltas (Marutham). The same landscape bred the cattle that powered the oil press. Mullai agriculture and Mullai pastoralism thus formed one integrated sesame-oil economy.\n\n### 1. Mullai Thinai in Sangam Poetics\n- The *Tolkappiyam* assigns Mullai to the rainy season (*kaar*), to evening, and to the theme of patient waiting (*irutthal*). Its people are the herders (*Aayar*, *Kovalar*).\n- The Mullai decads of the *Ainkurunuru* and the *Mullaippattu* evoke red-earth uplands freshened by the returning rains, herds grazing among flowering *mullai* jasmine, and small rain-fed plots of millet and pulses tended by herding families.\n- Sesame (*ellu*), a hardy, short-duration (80 to 90 day) rain-fed crop, fitted this dryland calendar exactly.\n\n### 2. Intercropping Agro-Ecology\n- **Season:** sown on residual moisture after the north-east monsoon (*Aippasi* to *Karthigai*), or as a summer catch crop (*chithirai pattam*) on tank-bed silt.\n- **Companion crops:** sesame was mixed or row-intercropped with kodo millet (*varagu*), little millet (*samai*), horse gram (*kollu*) and cowpea (*thattai payaru*). Its taproot draws on deeper soil layers, while the fibrous millet roots exploit topsoil, so the crops partition moisture and nutrients rather than competing.\n- **Pest buffering:** the strong odour of sesame foliage and the mixed canopy reduce outbreaks of capsule borers and leaf webbers.\n- **Nutrient cycling:** horse gram and pulses fix nitrogen. After harvest, herds graze the stubble and leave dung on the field. Sesame press cake (*punnakku*) fed to bullocks completes the loop back to the soil as manure.\n\n### 3. Draught Bullock Torque Mechanics\n- **Tractive pull:** a sound draught bullock of 350 to 450 kg body weight sustains a pull of roughly 10 to 14 percent of body weight, about **400 to 600 newtons**, for hours at a walking speed of 0.6 to 0.9 m/s.\n- **Lever arm:** the chekku sweep beam (*kanai*) gives an effective lever arm of about 4 m from mortar axis to harness point.\n- **Torque:** torque = force x lever arm, so a single bullock produces about **1,600 to 2,400 newton-metres** of torque at the mortar axis. This is enough to drive the gyrating pestle through a stiff sesame cake.\n- **Power:** at 0.75 m/s and 500 N, sustained power is about 375 W (about 0.5 horsepower), close to the long-duration draught limit of a zebu bullock.\n- **Low angular velocity:** high torque at only 4 to 6 rpm is exactly the regime that crushes seed by slow shear without frictional heating. The animal's physiology thus sets the \"cold\" in cold pressing.\n- **Ergonomics:** bullocks are blindfolded so they walk the circle calmly, and the circular track is levelled and packed. The presser often rides the beam, adding weight and down-force on the pestle (see the stone-counterweight artifact).\n\n### 4. Breed and Landscape\n- Mullai-Kongu herding communities bred compact, enduring zebu draught breeds, of which the **Kangayam** is the best-known descendant. Their steady gait made them the preferred chekku bullocks across the western Tamil uplands.\n"
  },
  {
    "slug": "concept-siddha-nallennai-snanam-cooling-therapeutics-and-dermal-sesame-lipid-absorption",
    "file": "concept-siddha-nallennai-snanam-cooling-therapeutics-and-dermal-sesame-lipid-absorption.md",
    "category": "concept",
    "name_en": "Siddha Nallennai Snanam Cooling Therapeutics & Dermal Sesame Lipid Absorption",
    "name_ta": "சித்த மருத்துவ நல்லெண்ணெய் ஸ்நானம் குளிர்ச்சி சிகிச்சை மற்றும் தோல் வழி எள் கொழுப்பு உறிஞ்சல்",
    "era": "Medieval Era to Modern Era",
    "year_start": 700,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "The Siddha Nallennai Snanam (sesame oil head bath) performed on Saturdays and Deepavali: warmed nallennai massaged into scalp, soles and navel, rested 30 to 60 minutes and washed off with seeyakkai (Acacia concinna) or green-gram flour; explained as Pitta-cooling udal soodu reduction, with dermal science of stratum corneum lipid lamellae, reduced transepidermal water loss and percutaneous penetration of linoleic acid and lignans.",
    "summary_ta": "சனிக்கிழமை மற்றும் தீபாவளியன்று செய்யப்படும் சித்த மருத்துவ நல்லெண்ணெய் ஸ்நானம்: வெதுவெதுப்பான நல்லெண்ணெயை தலை, உள்ளங்கால், தொப்புளில் தேய்த்து 30-60 நிமிடம் ஊறவைத்து சீயக்காய் அல்லது பாசிப்பயறு மாவால் கழுவுதல்; பித்தம் தணித்து உடல் சூடு குறைத்தல் மற்றும் தோல் வழி கொழுப்பு உறிஞ்சல் அறிவியல்.",
    "sources": [
      "Theraiyar Pini Anugaa Vidhi (Siddha daily regimen)",
      "Siddha Materia Medica (Gunapadam): Nallennai",
      "Journal of Ethnopharmacology: Sesame oil dermal studies"
    ],
    "content": "---\nslug: concept-siddha-nallennai-snanam-cooling-therapeutics-and-dermal-sesame-lipid-absorption\ncategory: concept\nname_en: Siddha Nallennai Snanam Cooling Therapeutics & Dermal Sesame Lipid Absorption\nname_ta: சித்த மருத்துவ நல்லெண்ணெய் ஸ்நானம் குளிர்ச்சி சிகிச்சை மற்றும் தோல் வழி எள் கொழுப்பு உறிஞ்சல்\nera: Medieval Era to Modern Era\nyear_start: 700\nyear_end: 2026\nthinai: marutham\nsummary_en: The Siddha Nallennai Snanam (sesame oil head bath) performed on Saturdays and Deepavali: warmed nallennai massaged into scalp, soles and navel, rested 30 to 60 minutes and washed off with seeyakkai (Acacia concinna) or green-gram flour; explained as Pitta-cooling udal soodu reduction, with dermal science of stratum corneum lipid lamellae, reduced transepidermal water loss and percutaneous penetration of linoleic acid and lignans.\nsummary_ta: சனிக்கிழமை மற்றும் தீபாவளியன்று செய்யப்படும் சித்த மருத்துவ நல்லெண்ணெய் ஸ்நானம்: வெதுவெதுப்பான நல்லெண்ணெயை தலை, உள்ளங்கால், தொப்புளில் தேய்த்து 30-60 நிமிடம் ஊறவைத்து சீயக்காய் அல்லது பாசிப்பயறு மாவால் கழுவுதல்; பித்தம் தணித்து உடல் சூடு குறைத்தல் மற்றும் தோல் வழி கொழுப்பு உறிஞ்சல் அறிவியல்.\nsources:\n  - Theraiyar Pini Anugaa Vidhi (Siddha daily regimen)\n  - Siddha Materia Medica (Gunapadam): Nallennai\n  - Journal of Ethnopharmacology: Sesame oil dermal studies\n---\n\n# Siddha Nallennai Snanam Cooling Therapeutics & Dermal Sesame Lipid Absorption\n\n*Ennai thechu kuliyal* (எண்ணெய் தேய்த்துக் குளியல்), or *Nallennai Snanam*, is one of the oldest continuous health rituals of the Tamil household. The Siddha daily and seasonal regimens (*naal ozhukkam*, *kaala ozhukkam*) prescribe it, and folk practice fixes it to Saturdays (*Sani neeradal*) and above all to the Deepavali dawn bath (*Ganga snanam*).\n\n### 1. Procedure\n- **Warming:** nallennai is gently warmed in a small vessel, often with a few pepper corns, a pinch of cumin, or a dried red chilli and a betel leaf for \"heat balancing\". It is never heated to smoking.\n- **Application sequence:** oil is placed on the crown (*uchchi*), then massaged into the scalp, ears, navel (*thoppul*) and the soles of the feet (*ullankaal*). Siddha teaching treats these as the principal heat outlets of the body.\n- **Resting time:** 30 to 60 minutes, so the oil can soak in.\n- **Cleansing:** washed off with warm water and *seeyakkai* (சீயக்காய், *Acacia concinna*) pod powder, whose saponins emulsify the oil. Green-gram (*paasipayaru*) flour is used for the body. Soap is traditionally avoided.\n- **After-care:** no daytime sleep, cold water or heavy food on the day of the bath. Light *rasam* and rice are taken.\n\n### 2. Siddha Rationale: Cooling the Pitta\n- Siddha physiology rests on three humours (*mukkuttram*): Vatham, Pitham and Kabam. Hot climates and dry diets accumulate **Pitham**, felt as *udal soodu* (body heat): burning eyes, mouth ulcers, scanty hot urine and disturbed sleep.\n- The *Gunapadam* classes nallennai as heat-pacifying when applied externally and as an eye coolant (*kan kulirchi*). The regular bath is held to \"draw out\" excess body heat through the scalp and soles. It is prescribed for preventing *pitha* disorders, maintaining eyesight, promoting hair growth and inducing sound sleep.\n- *Theraiyar* regimens advise oil baths twice weekly: Wednesday and Saturday for men, Tuesday and Friday for women.\n\n### 3. Dermal Lipid Absorption Science\n- **Stratum corneum barrier:** the outermost skin layer is a \"brick and mortar\" of corneocytes embedded in **lipid lamellae** made of ceramides, cholesterol and free fatty acids.\n- **Linoleic acid replenishment:** sesame oil's 40 to 45 percent linoleic acid supplies the precursor of acylceramide (omega-O-acylceramide), a key molecule in lamellar barrier assembly. Topical application measurably **reduces transepidermal water loss (TEWL)**.\n- **Percutaneous penetration:** small lipophilic molecules in sesame oil, including sesamol and tocopherols, partition into the lipid lamellae and penetrate the upper epidermis and follicular openings. Scalp and soles, with dense follicles or thick but well-hydrated stratum corneum, are favourable absorption sites.\n- **Thermoregulatory effect:** the cooling sensation after the bath comes from evaporative cooling during the warm-water rinse, peripheral vasodilation from massage, and parasympathetic relaxation. Together these are felt as the reduction of *udal soodu*.\n- **Antimicrobial and antioxidant action:** lignans and sesamol show activity against skin microflora and scavenge UV-generated radicals, supporting the traditional reputation for skin glow (*meni olir*).\n"
  },
  {
    "slug": "artifact-albizia-lebbeck-vaagai-wood-marachekku-mortars-and-heavy-stone-counterweights",
    "file": "artifact-albizia-lebbeck-vaagai-wood-marachekku-mortars-and-heavy-stone-counterweights.md",
    "category": "artifact",
    "name_en": "Albizia lebbeck Vaagai Wood Marachekku Mortars & Heavy Stone Counterweights",
    "name_ta": "வாகை மர மரச்செக்கு உரல்கள் மற்றும் கனமான கல் எடைப்பளுக்கள்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "mullai",
    "summary_en": "Physical artifacts of the Tamil marachekku: mortar logs and pestles turned from seasoned Albizia lebbeck (Vaagai) heartwood, chosen for interlocked grain, density near 0.65 grams per cubic centimetre, low thermal conductivity and a self-lubricating oil-saturated friction surface; plus 50 to 150 kilogram granite counterweight boulders lashed to the sweep beam to load the pestle down-force.",
    "summary_ta": "தமிழ் மரச்செக்கின் பொருட்கள்: நன்கு பதப்படுத்திய வாகை மர (அல்பீசியா லெப்பெக்) வைரத்தால் செய்த உரல்களும் உலக்கைகளும்; பின்னிய நார், கனசெ.மீ.க்கு சுமார் 0.65 கிராம் அடர்த்தி, குறைந்த வெப்பக் கடத்துதிறன், எண்ணெய் ஊறிய வழுவழுப்பு உராய்வுப் பரப்பு; உலக்கைக்கு அழுத்தம் தர கணையில் கட்டப்படும் 50-150 கிலோ கருங்கல் எடைப்பளுக்கள்.",
    "sources": [
      "Purananuru (Vaagai as the garland of victory)",
      "Indian Forest Research Institute: Timber Properties of Albizia lebbeck",
      "Ethnographic surveys of Vaniyar oil-press workshops, Kongu Nadu"
    ],
    "content": "---\nslug: artifact-albizia-lebbeck-vaagai-wood-marachekku-mortars-and-heavy-stone-counterweights\ncategory: artifact\nname_en: Albizia lebbeck Vaagai Wood Marachekku Mortars & Heavy Stone Counterweights\nname_ta: வாகை மர மரச்செக்கு உரல்கள் மற்றும் கனமான கல் எடைப்பளுக்கள்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: mullai\nsummary_en: Physical artifacts of the Tamil marachekku: mortar logs and pestles turned from seasoned Albizia lebbeck (Vaagai) heartwood, chosen for interlocked grain, density near 0.65 grams per cubic centimetre, low thermal conductivity and a self-lubricating oil-saturated friction surface; plus 50 to 150 kilogram granite counterweight boulders lashed to the sweep beam to load the pestle down-force.\nsummary_ta: தமிழ் மரச்செக்கின் பொருட்கள்: நன்கு பதப்படுத்திய வாகை மர (அல்பீசியா லெப்பெக்) வைரத்தால் செய்த உரல்களும் உலக்கைகளும்; பின்னிய நார், கனசெ.மீ.க்கு சுமார் 0.65 கிராம் அடர்த்தி, குறைந்த வெப்பக் கடத்துதிறன், எண்ணெய் ஊறிய வழுவழுப்பு உராய்வுப் பரப்பு; உலக்கைக்கு அழுத்தம் தர கணையில் கட்டப்படும் 50-150 கிலோ கருங்கல் எடைப்பளுக்கள்.\nsources:\n  - Purananuru (Vaagai as the garland of victory)\n  - Indian Forest Research Institute: Timber Properties of Albizia lebbeck\n  - Ethnographic surveys of Vaniyar oil-press workshops, Kongu Nadu\n---\n\n# Albizia lebbeck Vaagai Wood Marachekku Mortars & Heavy Stone Counterweights\n\nThe Tamil marachekku is defined by its timber. The preferred wood for the mortar (*ural*) and pestle (*ulakkai*) is **Vaagai** (வாகை, *Albizia lebbeck*, the East Indian walnut or siris tree). The same tree gave the Sangam warrior his garland of victory (*vaagai thinai*).\n\n### 1. Why Vaagai Wood\n- **Density and hardness:** seasoned Vaagai heartwood has an air-dry density of about 0.60 to 0.70 g/cm3 and a Janka-type hardness well suited to sustained abrasion. It is hard enough to resist wear but not so hard that it grinds the seed into a hot paste.\n- **Interlocked grain:** the fibres run in alternating spirals, so the mortar resists splitting under the cyclic radial loads of the gyrating pestle. Some workshops have used a single mortar for several generations.\n- **Low thermal conductivity:** wood conducts heat about a hundred times less than granite. Frictional heat therefore stays at the interface and dissipates slowly, but the mass never becomes a hot sink that cooks the cake. Combined with the low rpm, this keeps oil temperature **below 40 degrees Celsius**.\n- **Self-lubricating friction surface:** within weeks of first use, the cavity wall becomes saturated with sesame oil. This boundary-lubricated layer lowers the coefficient of friction between pestle and wall, from about 0.4 for dry wood to under 0.15. The bullock's torque is then spent on crushing seed rather than on wood-on-wood drag.\n- **Chemical neutrality:** Vaagai heartwood imparts no bitter tannin to the oil, unlike some acacias. Tamarind and neem are sometimes used for pestles but rarely for mortars.\n\n### 2. Mortar and Pestle Construction\n- **Mortar:** a single trunk section about 0.6 to 0.8 m in diameter and 2 to 2.4 m long, with the lower half buried in a rammed-earth and lime footing. The conical cavity is carved by adze and finished with a hot iron to seal the grain. An iron collar ring (*pattai*) is shrunk on to stop splitting.\n- **Pestle:** a tapered Vaagai or tamarind pole about 1.8 m long, with a rounded foot that rides on the cavity floor.\n- **Sweep beam (*kanai*):** a long, curved bough linked to the pestle head. Its far end carries the bullock's yoke pole.\n\n### 3. Heavy Stone Counterweights\n- One or more **granite boulders** (*paaram kal* / பாரக் கல்), weighing **50 to 150 kg**, are lashed with coir rope onto the sweep beam near the pestle head, often under a small wooden seat where the presser sits.\n- **Mechanical role:** the dead weight adds a vertical component of force that drives the slanted pestle down and outward against the mortar wall, raising the normal force at the seed interface. Shear and compression of the seed rise without any increase in rotational speed, so oil yield improves without extra heat.\n- **Tuning:** the presser adds or removes stones as the cake changes. Heavier loading is used mid-cycle, when the cake is stiff, and lighter loading at the start and end to avoid scorching.\n- The counterweight also damps beam oscillation, giving the bullock a smoother, steady load.\n"
  },
  {
    "slug": "artifact-earthenware-oil-bharani-brass-lamp-feeders-and-woven-fiber-oil-filter-cloths",
    "file": "artifact-earthenware-oil-bharani-brass-lamp-feeders-and-woven-fiber-oil-filter-cloths.md",
    "category": "artifact",
    "name_en": "Earthenware Oil Bharani, Brass Lamp Feeders & Woven Fiber Oil Filter Cloths",
    "name_ta": "மண் எண்ணெய் பரணி, பித்தளை விளக்கு எண்ணெய் ஊற்றிகள் மற்றும் நெய்த நார் எண்ணெய் வடிகட்டும் துணிகள்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "marutham",
    "summary_en": "Storage, dispensing and filtering artifacts of the sesame oil chain: narrow-mouthed glazed earthenware bharani jars sealed with oiled cloth and lids to keep nallennai cool and dark; spouted brass kindi and long-necked lamp feeders (ennai oottri) used to top up temple nandha-vilakku lamps without spillage; and double-layer handloom cotton and fine coir woven filter cloths (vadikattu thuni) stretched over earthen pots.",
    "summary_ta": "நல்லெண்ணெய்ச் சங்கிலியின் சேமிப்பு, ஊற்றுதல், வடிகட்டும் பொருட்கள்: எண்ணெயைக் குளிர்ச்சியாகவும் இருட்டிலும் வைக்கும் குறுகிய வாய் மெருகிட்ட மண் பரணிகள்; கோயில் நந்தா விளக்குகளுக்கு சிந்தாமல் எண்ணெய் ஊற்றும் மூக்குள்ள பித்தளை கிண்டி மற்றும் நீண்ட கழுத்து ஊற்றிகள்; மண்பானை மேல் கட்டப்படும் இரட்டை அடுக்கு கைத்தறி பருத்தி வடிகட்டும் துணிகள்.",
    "sources": [
      "Arikamedu and Keezhadi excavation reports (storage jars)",
      "South Indian Inscriptions, Vol. II (Thanjavur temple lamp vessels)",
      "Swamimalai and Nachiarkoil brassware craft surveys"
    ],
    "content": "---\nslug: artifact-earthenware-oil-bharani-brass-lamp-feeders-and-woven-fiber-oil-filter-cloths\ncategory: artifact\nname_en: Earthenware Oil Bharani, Brass Lamp Feeders & Woven Fiber Oil Filter Cloths\nname_ta: மண் எண்ணெய் பரணி, பித்தளை விளக்கு எண்ணெய் ஊற்றிகள் மற்றும் நெய்த நார் எண்ணெய் வடிகட்டும் துணிகள்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: marutham\nsummary_en: Storage, dispensing and filtering artifacts of the sesame oil chain: narrow-mouthed glazed earthenware bharani jars sealed with oiled cloth and lids to keep nallennai cool and dark; spouted brass kindi and long-necked lamp feeders (ennai oottri) used to top up temple nandha-vilakku lamps without spillage; and double-layer handloom cotton and fine coir woven filter cloths (vadikattu thuni) stretched over earthen pots.\nsummary_ta: நல்லெண்ணெய்ச் சங்கிலியின் சேமிப்பு, ஊற்றுதல், வடிகட்டும் பொருட்கள்: எண்ணெயைக் குளிர்ச்சியாகவும் இருட்டிலும் வைக்கும் குறுகிய வாய் மெருகிட்ட மண் பரணிகள்; கோயில் நந்தா விளக்குகளுக்கு சிந்தாமல் எண்ணெய் ஊற்றும் மூக்குள்ள பித்தளை கிண்டி மற்றும் நீண்ட கழுத்து ஊற்றிகள்; மண்பானை மேல் கட்டப்படும் இரட்டை அடுக்கு கைத்தறி பருத்தி வடிகட்டும் துணிகள்.\nsources:\n  - Arikamedu and Keezhadi excavation reports (storage jars)\n  - South Indian Inscriptions, Vol. II (Thanjavur temple lamp vessels)\n  - Swamimalai and Nachiarkoil brassware craft surveys\n---\n\n# Earthenware Oil Bharani, Brass Lamp Feeders & Woven Fiber Oil Filter Cloths\n\nOnce it leaves the chekku, sesame oil passes through three families of objects: cloths that filter it, jars that store it, and brass vessels that dispense it into lamps.\n\n### 1. Woven Fiber Oil Filter Cloths (*Vadikattu Thuni* / வடிகட்டுத் துணி)\n- **Material:** tightly woven handloom cotton (*kaithari*), traditionally unbleached and washed free of sizing starch. For coarse first-pass straining, a mat of fine coconut coir or palmyra fibre is laid underneath.\n- **Configuration:** the cloth is folded double and tied with cord over the mouth of an earthenware pot, sagging into a shallow funnel. Decanted oil is poured in and filters by gravity.\n- **Function:** the cloth's 50 to 100 micrometre interstices trap meal fines, fibre and mucilage clumps. A cake of fines builds up on the cloth and acts as a secondary filter bed (depth filtration), polishing the oil to clarity.\n- **Maintenance:** used cloths are boiled in ash lye (*saambal neer*), which saponifies the residual oil, then sun-dried, preventing rancid build-up.\n\n### 2. Earthenware Oil Bharani (*Ennai Bharani* / எண்ணெய் பரணி)\n- **Form:** squat, broad-shouldered jars with a narrow neck, 5 to 40 litres in capacity, thrown on the wheel from fine levigated clay. The interior is often slipped and burnished, or later lead- or ash-glazed, to reduce seepage.\n- **Thermal and light protection:** thick fired-clay walls buffer daily temperature swings, and evaporation from the outer surface keeps the oil a few degrees cooler than the room. The opaque body excludes the light that triggers photo-oxidation of the oil.\n- **Sealing:** the mouth is closed with a fitted clay or wooden lid over oil-soaked cloth, bound with twine, keeping out air and insects. Properly sealed bharani held nallennai sweet for a year.\n- **Archaeology:** storage jars with oil residue are recorded at early historic Tamil sites. Temple storerooms (*kottaram*) kept rows of oil jars to supply perpetual lamps.\n\n### 3. Brass Lamp Feeders (*Kindi* and *Ennai Oottri*)\n- **Kindi** (கிண்டி): a spouted, bulbous brass or bell-metal vessel with a narrow conical spout. It lets a temple lamp-tender (*vilakku-k-kudi*) top up a lit wick-lamp with a fine, controllable stream that does not douse the flame.\n- **Long-necked feeders:** for tall *kuthuvilakku* standing lamps and hanging *thookku vilakku*, slender feeders with curved spouts reach the upper bowls.\n- **Measured dispensing:** many feeders were made to standard capacities, such as the *uzhakku* (உழக்கு) or *naazhi* (நாழி), the units in which Chola lamp endowments specified the daily oil ration. A feeder thus doubled as an audit measure.\n- **Alloy:** brass (copper-zinc) or bell-metal (copper-tin) cast by the lost-wax process. It resists corrosion from fatty acids and is easily scoured clean with tamarind and ash.\n"
  },
  {
    "slug": "place-kangayam-ancient-kongu-marachekku-sesame-and-oil-press-haven",
    "file": "place-kangayam-ancient-kongu-marachekku-sesame-and-oil-press-haven.md",
    "category": "place",
    "name_en": "Kangayam: Ancient Kongu Marachekku Sesame & Oil Press Haven",
    "name_ta": "காங்கேயம்: பண்டைய கொங்கு மரச்செக்கு எள் மற்றும் எண்ணெய் ஆலை மையம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2026,
    "thinai": "mullai",
    "summary_en": "Kangayam in the Kongu Nadu uplands (Tiruppur district), on the dry Noyyal-Amaravathi interfluve near the Sivanmalai hill shrine: a rain-fed red-soil sesame belt where the hardy Kangayam bull breed drove Vaagai-wood marachekku presses, feeding a dense cluster of village oil mills, weekly ellu shandies and the modern revival of branded cold-pressed nallennai.",
    "summary_ta": "கொங்கு நாட்டு மேட்டுநிலத்தில் (திருப்பூர் மாவட்டம்) நொய்யல்-அமராவதி இடைப்பகுதியில் சிவன்மலை அருகே உள்ள காங்கேயம்: காங்கேயம் காளைகள் வாகை மரச்செக்குகளை இழுத்த மானாவாரி செம்மண் எள் மண்டலம்; கிராம எண்ணெய் ஆலைகள், வாராந்திர எள் சந்தைகள் மற்றும் இன்றைய மரச்செக்கு நல்லெண்ணெய் மறுமலர்ச்சியின் மையம்.",
    "sources": [
      "Kongu Mandala Sathakam",
      "Coimbatore District Gazetteer (Kangayam taluk)",
      "Senapathy Kangayam Cattle Research Foundation reports"
    ],
    "content": "---\nslug: place-kangayam-ancient-kongu-marachekku-sesame-and-oil-press-haven\ncategory: place\nname_en: Kangayam: Ancient Kongu Marachekku Sesame & Oil Press Haven\nname_ta: காங்கேயம்: பண்டைய கொங்கு மரச்செக்கு எள் மற்றும் எண்ணெய் ஆலை மையம்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2026\nthinai: mullai\nsummary_en: Kangayam in the Kongu Nadu uplands (Tiruppur district), on the dry Noyyal-Amaravathi interfluve near the Sivanmalai hill shrine: a rain-fed red-soil sesame belt where the hardy Kangayam bull breed drove Vaagai-wood marachekku presses, feeding a dense cluster of village oil mills, weekly ellu shandies and the modern revival of branded cold-pressed nallennai.\nsummary_ta: கொங்கு நாட்டு மேட்டுநிலத்தில் (திருப்பூர் மாவட்டம்) நொய்யல்-அமராவதி இடைப்பகுதியில் சிவன்மலை அருகே உள்ள காங்கேயம்: காங்கேயம் காளைகள் வாகை மரச்செக்குகளை இழுத்த மானாவாரி செம்மண் எள் மண்டலம்; கிராம எண்ணெய் ஆலைகள், வாராந்திர எள் சந்தைகள் மற்றும் இன்றைய மரச்செக்கு நல்லெண்ணெய் மறுமலர்ச்சியின் மையம்.\nsources:\n  - Kongu Mandala Sathakam\n  - Coimbatore District Gazetteer (Kangayam taluk)\n  - Senapathy Kangayam Cattle Research Foundation reports\n---\n\n# Kangayam: Ancient Kongu Marachekku Sesame & Oil Press Haven\n\n**Kangayam** (காங்கேயம்), in present-day Tiruppur district, sits at the heart of **Kongu Nadu**, the upland western Tamil country between the Nilgiris and the Kaveri. Its name is synonymous with the Kangayam cattle breed. Less well known is that the breed's fame rested on the bullock's role in drawing ploughs, carts and, centrally, **marachekku oil presses** across a sesame-growing landscape.\n\n### 1. Geography\n- Kangayam lies on the semi-arid plateau between the **Noyyal** river to the north and the **Amaravathi** to the south. It is a rain-shadow tract east of the Palghat Gap, with 550 to 650 mm of erratic annual rainfall.\n- Soils are shallow red loams and gravelly *chemmann* (செம்மண்) over gneiss. They are poor for wet paddy but ideal for rain-fed sesame, millets, horse gram and the *korangadu* silvipastoral grasslands.\n- The hill shrine of **Sivanmalai** (சிவன்மலை), dedicated to Murugan, and the nearby market towns of Vellakoil, Dharapuram, Oothukuli and Muthur form the traditional circuit of fairs and oil-seed shandies.\n\n### 2. Sesame Belt and Mill Cluster\n- Kongu farmers sowed sesame as a rain-fed crop after the north-east monsoon and as a summer catch crop on tank beds. They supplied seed to village **chekku** sheds that stood in almost every hamlet.\n- Each mill was a family enterprise of the oil-pressing community (*Vaniyar* / *Vaniya Chettiar*). The family owned one or more Vaagai-wood mortars and a pair of bullocks, working alternately in shifts.\n- Weekly **ellu shandies** (*santhai*) brought seed from the surrounding dry villages, and oil was carted to Erode, Karur and Coimbatore and over the Palghat Gap to the Kerala coast.\n\n### 3. The Kangayam Bull at the Chekku\n- The Kangayam breed is grey-white with a compact, muscular frame, a short neck hump and strong hooves bred on hard gravel pastures. Its trait of steady, unhurried walking for hours suited the slow 4 to 6 rpm marachekku cycle.\n- The *korangadu* grazing lands and the press cake (*punnakku*) fed the bullocks, closing the farm-mill-animal loop.\n\n### 4. Modern Revival\n- From the 2010s, consumer demand for \"marachekku\" and \"wood-pressed\" oil revived bullock-driven and motorised wooden-mortar presses around Kangayam, Vellakoil and Dharapuram. The town became a reference point for branded cold-pressed nallennai, groundnut and coconut oils.\n"
  },
  {
    "slug": "institution-ennai-vaanigar-oil-presser-guilds-and-temple-nandha-vilakku-endowment-trusts",
    "file": "institution-ennai-vaanigar-oil-presser-guilds-and-temple-nandha-vilakku-endowment-trusts.md",
    "category": "institution",
    "name_en": "Ennai Vaanigar Oil Presser Guilds & Temple Nandha-Vilakku Endowment Trusts",
    "name_ta": "எண்ணெய் வாணிகர் செக்கார் குழுமங்கள் மற்றும் கோயில் நந்தா விளக்கு அறக்கட்டளைகள்",
    "era": "Pallava Era to Vijayanagara Era",
    "year_start": 600,
    "year_end": 1600,
    "thinai": "marutham",
    "summary_en": "The trust mechanics binding oil-presser guilds to temples: donors deposited gold kalanju coins or livestock (96 sava-muva-peradu undying sheep) with an Ennai Vaanigar or Sankarappadi guild, which accepted the principal as a perpetual loan and paid interest in kind as a fixed daily uzhakku of sesame oil to keep a Nandha-vilakku perpetual lamp burning, under audit by the temple sabha and guild headmen.",
    "summary_ta": "எண்ணெய் வாணிகர் மற்றும் சங்கரப்பாடிக் குழுமங்களைக் கோயில்களுடன் இணைத்த அறக்கட்டளை முறை: கொடையாளர்கள் பொன் கழஞ்சுகள் அல்லது 96 சாவா மூவாப் பேராடுகளை குழுமத்திடம் ஒப்படைத்தனர்; குழுமம் அதை நிரந்தரக் கடனாகப் பெற்று வட்டியாக நாள்தோறும் ஒரு உழக்கு நல்லெண்ணெய் வழங்கி நந்தா விளக்கை எரிய வைத்தது.",
    "sources": [
      "South Indian Inscriptions, Vol. II (Thanjavur Rajarajeswaram lamp grants)",
      "Kenneth R. Hall, Trade and Statecraft in the Age of the Colas",
      "Noboru Karashima, South Indian History and Society"
    ],
    "content": "---\nslug: institution-ennai-vaanigar-oil-presser-guilds-and-temple-nandha-vilakku-endowment-trusts\ncategory: institution\nname_en: Ennai Vaanigar Oil Presser Guilds & Temple Nandha-Vilakku Endowment Trusts\nname_ta: எண்ணெய் வாணிகர் செக்கார் குழுமங்கள் மற்றும் கோயில் நந்தா விளக்கு அறக்கட்டளைகள்\nera: Pallava Era to Vijayanagara Era\nyear_start: 600\nyear_end: 1600\nthinai: marutham\nsummary_en: The trust mechanics binding oil-presser guilds to temples: donors deposited gold kalanju coins or livestock (96 sava-muva-peradu undying sheep) with an Ennai Vaanigar or Sankarappadi guild, which accepted the principal as a perpetual loan and paid interest in kind as a fixed daily uzhakku of sesame oil to keep a Nandha-vilakku perpetual lamp burning, under audit by the temple sabha and guild headmen.\nsummary_ta: எண்ணெய் வாணிகர் மற்றும் சங்கரப்பாடிக் குழுமங்களைக் கோயில்களுடன் இணைத்த அறக்கட்டளை முறை: கொடையாளர்கள் பொன் கழஞ்சுகள் அல்லது 96 சாவா மூவாப் பேராடுகளை குழுமத்திடம் ஒப்படைத்தனர்; குழுமம் அதை நிரந்தரக் கடனாகப் பெற்று வட்டியாக நாள்தோறும் ஒரு உழக்கு நல்லெண்ணெய் வழங்கி நந்தா விளக்கை எரிய வைத்தது.\nsources:\n  - South Indian Inscriptions, Vol. II (Thanjavur Rajarajeswaram lamp grants)\n  - Kenneth R. Hall, Trade and Statecraft in the Age of the Colas\n  - Noboru Karashima, South Indian History and Society\n---\n\n# Ennai Vaanigar Oil Presser Guilds & Temple Nandha-Vilakku Endowment Trusts\n\nThe perpetual lamp (*nandha vilakku* / நந்தா விளக்கு, \"the lamp that never goes out\") was the most common form of pious gift in medieval Tamil country. A lamp that must burn for \"as long as the moon and sun endure\" (*chandraadhithyavar*) needs an institution that outlives its donor. That institution was the oil-presser guild.\n\n### 1. The Oil-Presser Guilds\n- **Ennai Vaanigar** (எண்ணெய் வாணிகர், oil merchants) and **Vaniyar** were the pressing-and-trading communities who owned the chekku presses.\n- Chola-period inscriptions name corporate bodies of oil-mongers, notably the **Sankarappadi** (சங்கரப்பாடி) guild, attested at Kanchipuram, Thanjavur and other centres. They organised presses, bullocks, seed procurement and oil retail within a town quarter.\n- The guild acted collectively: it took on obligations through its assembled headmen (*nagarattar* or *mahajanam* of the guild). This gave it a corporate continuity that no individual family could offer.\n\n### 2. Endowment Mechanics: Capital Converted into Oil\n- **Gold deposit:** a donor deposited a principal, typically between 10 and 32 *kalanju* (கழஞ்சு) of gold (one kalanju is about 5 g), with the oil-presser guild.\n- **Perpetual loan:** the guild took the gold as a permanent interest-bearing loan, a *poliyuttu* (பொலியூட்டு) or *muthal* arrangement. The principal was never repaid. Instead, the guild paid interest **in kind** for ever.\n- **Interest in oil:** the interest was fixed as a daily measure of oil, classically **one uzhakku** (உழக்கு) of oil or ghee per lamp per day, delivered to the temple lamp store and measured with the temple's standard vessel (*rajakesari naazhi* or similar).\n- **Livestock variant:** for ghee lamps, the donor instead gave **96 sheep**, or 48 cows or 16 she-buffaloes, to shepherds (*manradis*) under the formula *saava moova peraadu* (சாவா மூவாப் பேராடு, \"undying, unageing great sheep\"). Shepherds replaced dead animals from the natural increase, so the herd, and the ghee, lasted for ever.\n- **Rate logic:** the yield implied annual interest of roughly 12.5 to 15 percent on gold capital, settled in oil at fixed village prices. This was in effect a commodity-indexed perpetual bond.\n\n### 3. Audit and Enforcement\n- The temple's **sabha** (assembly) or *sri-karyam* officer recorded each endowment on the temple walls. The inscription gave the donor, the guild, the principal, the daily oil ration and the lamp location.\n- Default carried sanctions: the guild headmen, and sometimes the whole guild quarter, were held collectively liable. Royal officers could seize goods or levy fines (*dandam*).\n- Some inscriptions record that a defaulting oil guild's chekku presses were made liable, or that the oil-press tax (*chekkirai*) owed to the crown was remitted in exchange for perpetual lamp supply.\n\n### 4. Economic Significance\n- Nandha-vilakku trusts tied temple liturgy to a steady demand for sesame oil. They capitalised the oil-presser guilds with gold and created one of the earliest documented systems of **perpetual endowment finance** in Asia.\n"
  },
  {
    "slug": "text-sangam-patittruppathu-and-chola-epigraphs-on-marachekku-oil-taxation-and-lamp-grants",
    "file": "text-sangam-patittruppathu-and-chola-epigraphs-on-marachekku-oil-taxation-and-lamp-grants.md",
    "category": "text",
    "name_en": "Sangam Patittruppathu & Chola Epigraphs on Marachekku Oil Taxation and Lamp Grants",
    "name_ta": "சங்கப் பதிற்றுப்பத்து மற்றும் சோழர் கல்வெட்டுகளில் மரச்செக்கு எண்ணெய் வரி மற்றும் விளக்கு நிவந்தங்கள்",
    "era": "Sangam Era to Chola Era",
    "year_start": -200,
    "year_end": 1279,
    "thinai": "marutham",
    "summary_en": "Textual and epigraphic record of sesame oil: Patittruppathu praise of Chera fertile uplands and Ainkurunuru allusions to ellu and lamp-lit evenings, set against Chola stone inscriptions (South Indian Inscriptions volumes) that levy the chekkirai oil-press tax per chekku, grant tax remissions to oil-mongers, and engrave Nandha-vilakku lamp grants specifying daily uzhakku oil rations on temple walls at Thanjavur and Gangaikonda Cholapuram.",
    "summary_ta": "எள் எண்ணெய் பற்றிய இலக்கிய மற்றும் கல்வெட்டுச் சான்றுகள்: பதிற்றுப்பத்தின் சேர நாட்டு வளப் புகழ்ச்சி மற்றும் ஐங்குறுநூற்றின் எள், விளக்கொளி மாலைக் குறிப்புகள்; செக்கு ஒன்றுக்கு விதிக்கப்பட்ட செக்கிறை வரி, எண்ணெய் வாணிகர்க்கு வரி விலக்கு, நாள்தோறும் உழக்கு எண்ணெய் வழங்கும் நந்தா விளக்கு நிவந்தங்களைப் பதிவு செய்யும் சோழர் கல்வெட்டுகள்.",
    "sources": [
      "Patittruppathu (Chera decads)",
      "Ainkurunuru",
      "South Indian Inscriptions, Vol. II, III (Chola)",
      "Annual Reports on Indian Epigraphy"
    ],
    "content": "---\nslug: text-sangam-patittruppathu-and-chola-epigraphs-on-marachekku-oil-taxation-and-lamp-grants\ncategory: text\nname_en: Sangam Patittruppathu & Chola Epigraphs on Marachekku Oil Taxation and Lamp Grants\nname_ta: சங்கப் பதிற்றுப்பத்து மற்றும் சோழர் கல்வெட்டுகளில் மரச்செக்கு எண்ணெய் வரி மற்றும் விளக்கு நிவந்தங்கள்\nera: Sangam Era to Chola Era\nyear_start: -200\nyear_end: 1279\nthinai: marutham\nsummary_en: Textual and epigraphic record of sesame oil: Patittruppathu praise of Chera fertile uplands and Ainkurunuru allusions to ellu and lamp-lit evenings, set against Chola stone inscriptions (South Indian Inscriptions volumes) that levy the chekkirai oil-press tax per chekku, grant tax remissions to oil-mongers, and engrave Nandha-vilakku lamp grants specifying daily uzhakku oil rations on temple walls at Thanjavur and Gangaikonda Cholapuram.\nsummary_ta: எள் எண்ணெய் பற்றிய இலக்கிய மற்றும் கல்வெட்டுச் சான்றுகள்: பதிற்றுப்பத்தின் சேர நாட்டு வளப் புகழ்ச்சி மற்றும் ஐங்குறுநூற்றின் எள், விளக்கொளி மாலைக் குறிப்புகள்; செக்கு ஒன்றுக்கு விதிக்கப்பட்ட செக்கிறை வரி, எண்ணெய் வாணிகர்க்கு வரி விலக்கு, நாள்தோறும் உழக்கு எண்ணெய் வழங்கும் நந்தா விளக்கு நிவந்தங்களைப் பதிவு செய்யும் சோழர் கல்வெட்டுகள்.\nsources:\n  - Patittruppathu (Chera decads)\n  - Ainkurunuru\n  - South Indian Inscriptions, Vol. II, III (Chola)\n  - Annual Reports on Indian Epigraphy\n---\n\n# Sangam Patittruppathu & Chola Epigraphs on Marachekku Oil Taxation and Lamp Grants\n\nThe history of Tamil sesame oil survives in two very different kinds of writing: the courtly poetry of the Sangam anthologies, and the stone legal records carved on medieval temple walls.\n\n### 1. Patittruppathu (பதிற்றுப்பத்து)\n- The *Patittruppathu* (\"Ten Tens\") is the Sangam anthology devoted to the Chera kings. Its decads praise the prosperity of the Chera realm: fertile fields, abundant harvests, cattle wealth and the generosity of kings who feed bards with ghee- and oil-rich food.\n- The poems repeatedly frame royal virtue through the **abundance of agrarian produce**: fields of grain and oilseeds, overflowing granaries, and the shining lamps of festive towns. This is the moral economy within which oil pressing was later taxed and endowed.\n- The Chera domain included the western upland approaches (later Kongu) where rain-fed sesame and draught cattle were central to the rural economy.\n\n### 2. Ainkurunuru (ஐங்குறுநூறு)\n- The *Ainkurunuru*'s 500 short poems, arranged by landscape (*thinai*), include Mullai and Marutham verses evoking rain-fed dry crops, herders' evenings and lamps lit at dusk (*maalai vilakku*).\n- Sangam vocabulary preserves **ellu** (எள்) for sesame and **ennai** (எண்ணெய், from *el* + *nei*, \"sesame fat\") for oil. The etymology shows that sesame oil was the prototype of all oil in Tamil.\n\n### 3. Chola Epigraphs on Oil-Press Taxation\n- **Chekkirai** (செக்கிறை, *chekku* + *irai*, \"press tax\"): Chola inscriptions list the chekkirai among the many dues (*kudimai*) levied on village and town economies. It was assessed **per chekku**, that is, per oil-press installation, rather than on oil output.\n- Other related dues appear alongside it: *thari-irai* (loom tax), *thattar-paattam* (goldsmith tax) and levies on oil merchants' shops. Together they show a fiscal administration that inventoried productive equipment.\n- **Tax remission grants:** inscriptions record kings and local assemblies remitting the chekkirai on specified presses, assigning the remitted revenue to a temple, or exempting presses whose output went to temple lamps.\n\n### 4. Chola Epigraphs on Nandha-Vilakku Lamp Grants\n- The walls of the **Rajarajeswaram (Brihadisvara) temple at Thanjavur** (c. 1010 CE) carry Rajaraja I's great series of lamp endowments. They list the sheep, cows and gold given for perpetual lamps, the shepherds and guilds charged with supply, and the daily measure of ghee or oil per lamp.\n- Similar grants appear at **Gangaikonda Cholapuram**, Thiruvaduthurai, Kanchipuram and hundreds of village temples. A standard formula fixes the daily ration as one **uzhakku** measured \"by the temple's measure\".\n- These texts are the primary legal documents behind the Ennai Vaanigar and Sankarappadi endowment trusts. They show a pre-modern state converting gold capital into a perpetual flow of sesame-oil light.\n"
  }
]

EDGES = [
  [
    "technology-marachekku-rotary-wooden-mortar-pestle-cold-pressing-and-oil-clarification-technology",
    "utilizes_artifact",
    "artifact-albizia-lebbeck-vaagai-wood-marachekku-mortars-and-heavy-stone-counterweights",
    "material_culture",
    "Sangam Era to Modern Era",
    "Vaagai-wood mortar and pestle with granite counterweights form the cold-pressing machine",
    "IFRI Timber Properties of Albizia lebbeck"
  ],
  [
    "technology-marachekku-rotary-wooden-mortar-pestle-cold-pressing-and-oil-clarification-technology",
    "applies_concept",
    "concept-sesamol-and-sesamolin-lignan-antioxidant-biochemistry-and-thermal-stability",
    "material_culture",
    "Sangam Era to Modern Era",
    "Pressing below 40 C preserves intact sesamolin as a latent antioxidant reservoir",
    "JAOCS sesame lignan studies"
  ],
  [
    "technology-marachekku-rotary-wooden-mortar-pestle-cold-pressing-and-oil-clarification-technology",
    "located_in",
    "place-kangayam-ancient-kongu-marachekku-sesame-and-oil-press-haven",
    "material_culture",
    "Medieval Era to Modern Era",
    "Kangayam village chekku sheds operated bullock-driven Vaagai-wood presses",
    "Coimbatore District Gazetteer"
  ],
  [
    "technology-ellu-seed-cleaning-palm-jaggery-blending-and-antioxidant-stabilized-oil-settling-technology",
    "precedes_process",
    "technology-marachekku-rotary-wooden-mortar-pestle-cold-pressing-and-oil-clarification-technology",
    "material_culture",
    "Medieval Era to Modern Era",
    "Cleaned, dried and jaggery-blended seed is charged into the marachekku",
    "Vaniyar oral traditions"
  ],
  [
    "technology-ellu-seed-cleaning-palm-jaggery-blending-and-antioxidant-stabilized-oil-settling-technology",
    "utilizes_artifact",
    "artifact-earthenware-oil-bharani-brass-lamp-feeders-and-woven-fiber-oil-filter-cloths",
    "material_culture",
    "Medieval Era to Modern Era",
    "Settled oil is cloth-filtered and stored in sealed earthenware bharani",
    "Ghani: The Traditional Oilmill of India"
  ],
  [
    "concept-sangam-mullai-ellu-intercropping-draught-bullock-torque-mechanics-and-agro-ecology",
    "powers_technology",
    "technology-marachekku-rotary-wooden-mortar-pestle-cold-pressing-and-oil-clarification-technology",
    "material_culture",
    "Sangam Era to Medieval Era",
    "Draught bullock torque on the sweep beam drives the slow gyrating pestle",
    "FAO Draught Animal Power Manuals"
  ],
  [
    "concept-sangam-mullai-ellu-intercropping-draught-bullock-torque-mechanics-and-agro-ecology",
    "manifested_at",
    "place-kangayam-ancient-kongu-marachekku-sesame-and-oil-press-haven",
    "material_culture",
    "Sangam Era to Modern Era",
    "Kangayam's rain-fed red-soil sesame belt and Kangayam bull breed embody Mullai agro-ecology",
    "Kongu Mandala Sathakam"
  ],
  [
    "concept-siddha-nallennai-snanam-cooling-therapeutics-and-dermal-sesame-lipid-absorption",
    "derives_from",
    "concept-sesamol-and-sesamolin-lignan-antioxidant-biochemistry-and-thermal-stability",
    "material_culture",
    "Medieval Era to Modern Era",
    "Dermal benefits of the oil bath rest on sesame linoleic acid, sesamol and tocopherols",
    "Gunapadam: Nallennai"
  ],
  [
    "institution-ennai-vaanigar-oil-presser-guilds-and-temple-nandha-vilakku-endowment-trusts",
    "documented_in",
    "text-sangam-patittruppathu-and-chola-epigraphs-on-marachekku-oil-taxation-and-lamp-grants",
    "material_culture",
    "Chola Era",
    "Chola temple inscriptions engrave the guild-held Nandha-vilakku endowments and chekkirai remissions",
    "South Indian Inscriptions, Vol. II"
  ],
  [
    "institution-ennai-vaanigar-oil-presser-guilds-and-temple-nandha-vilakku-endowment-trusts",
    "utilizes_artifact",
    "artifact-earthenware-oil-bharani-brass-lamp-feeders-and-woven-fiber-oil-filter-cloths",
    "material_culture",
    "Chola Era",
    "Guild oil was measured with brass uzhakku feeders into temple lamps and stored in bharani jars",
    "Thanjavur Rajarajeswaram inscriptions"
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
