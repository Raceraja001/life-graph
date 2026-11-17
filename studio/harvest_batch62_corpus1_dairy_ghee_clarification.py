#!/usr/bin/env python3
"""
Harvester: Batch 62 - Ancient Tamil Butter Churning, Curd Fermentation & Aromatic Ghee Clarification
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
    "slug": "technology-mathu-two-way-rope-churning-and-fat-globule-phase-inversion-technology",
    "file": "technology-mathu-two-way-rope-churning-and-fat-globule-phase-inversion-technology.md",
    "category": "technology",
    "name_en": "Mathu Two-Way Rope Churning & Fat-Globule Phase Inversion Technology",
    "name_ta": "மத்து இருவழிக் கயிற்றுக் கடைதல் மற்றும் கொழுப்புத் துகள் நிலை மாற்றத் தொழில்நுட்பம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "mullai",
    "summary_en": "Tamil desi curd-churn method: whole set thayir in an earthen thazhi pot churned with a vertical four-fluted mathu staff held by a post loop and spun by a thaambu cord wound round the shank and pulled hand over hand in alternating two-way bidirectional reciprocating rotation, 100 to 150 reversals a minute at 10 to 16 C with cold water at dawn; shear and air foam rupture the milk fat globule membrane MFGM, partial coalescence forms 1 to 3 mm butter grains and phase inversion turns the oil-in-water emulsion into a water-in-oil vennai matrix, leaving mor buttermilk.",
    "summary_ta": "முழுத் தயிரை மண் தாழியில் நான்கு வரிப் பல் மத்தால், தூணில் கட்டிய கயிற்று வளையத்தில் நிறுத்தி, தாம்புக் கயிற்றை இரு கைகளாலும் மாறி மாறி இழுத்து இருவழியாகச் சுழற்றிக் கடைதல்; வைகறைக் குளிர் நீர்; வெட்டு விசையால் கொழுப்புத் துகள் சவ்வு உடைந்து வெண்ணெய்த் திரளாகி, நீரில் எண்ணெய் குழம்பு எண்ணெயில் நீர் வெண்ணெயாக நிலை மாறுதல்; மீதம் மோர்.",
    "sources": [
      "K. T. Achaya: Indian Food: A Historical Companion (Oxford University Press, 1994)",
      "K. T. Achaya: Ghee, Vanaspati and Special Fats in India (in Fats in Human Nutrition, 1987)",
      "P. Walstra, J. T. M. Wouters and T. J. Geurts: Dairy Science and Technology, 2nd ed. (CRC Press, 2006)",
      "Perumpanarruppadai (Pattuppattu): the aaychi churning curd at dawn"
    ],
    "content": "---\nslug: technology-mathu-two-way-rope-churning-and-fat-globule-phase-inversion-technology\ncategory: technology\nname_en: Mathu Two-Way Rope Churning & Fat-Globule Phase Inversion Technology\nname_ta: மத்து இருவழிக் கயிற்றுக் கடைதல் மற்றும் கொழுப்புத் துகள் நிலை மாற்றத் தொழில்நுட்பம்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2000\nthinai: mullai\nsummary_en: Tamil desi curd-churn method: whole set thayir in an earthen thazhi pot churned with a vertical four-fluted mathu staff held by a post loop and spun by a thaambu cord wound round the shank and pulled hand over hand in alternating two-way bidirectional reciprocating rotation, 100 to 150 reversals a minute at 10 to 16 C with cold water at dawn; shear and air foam rupture the milk fat globule membrane MFGM, partial coalescence forms 1 to 3 mm butter grains and phase inversion turns the oil-in-water emulsion into a water-in-oil vennai matrix, leaving mor buttermilk.\nsummary_ta: முழுத் தயிரை மண் தாழியில் நான்கு வரிப் பல் மத்தால், தூணில் கட்டிய கயிற்று வளையத்தில் நிறுத்தி, தாம்புக் கயிற்றை இரு கைகளாலும் மாறி மாறி இழுத்து இருவழியாகச் சுழற்றிக் கடைதல்; வைகறைக் குளிர் நீர்; வெட்டு விசையால் கொழுப்புத் துகள் சவ்வு உடைந்து வெண்ணெய்த் திரளாகி, நீரில் எண்ணெய் குழம்பு எண்ணெயில் நீர் வெண்ணெயாக நிலை மாறுதல்; மீதம் மோர்.\nsources:\n  - K. T. Achaya: Indian Food: A Historical Companion (Oxford University Press, 1994)\n  - K. T. Achaya: Ghee, Vanaspati and Special Fats in India (in Fats in Human Nutrition, 1987)\n  - P. Walstra, J. T. M. Wouters and T. J. Geurts: Dairy Science and Technology, 2nd ed. (CRC Press, 2006)\n  - Perumpanarruppadai (Pattuppattu): the aaychi churning curd at dawn\n---\n\n# Mathu Two-Way Rope Churning & Fat-Globule Phase Inversion Technology\n\nIn the Tamil household dairy (*ayar manai*) butter was never skimmed from raw cream as in Europe. The **whole set curd (*thayir / தயிர்*) was churned** — the *desi* \"curd-churn\" method — so that one operation produced both **butter (*vennai / வெண்ணெய்*)** and the soured **buttermilk (*mor / மோர்*)** that fed the household and was bartered in the village. The instrument is the **mathu (மத்து)**, a vertical fluted staff spun alternately clockwise and anticlockwise by a **rope (*thaambu / kayiru*)** wound round its shank and pulled hand over hand.\n\n### 1. The Churning Rig\n- The **earthen curd pot (*thayir panai* / *thazhi*)** is set into a ring of twisted straw (*puri*) on the floor or wedged against a pillar so it cannot rotate.\n- The **mathu staff** stands upright in the pot, its **four-fluted star head** submerged in the curd; its upper shank passes through a **loose rope loop or wooden collar tied to a post (*mathu kaal / thoon*)**, which acts as a thrust bearing and keeps the staff vertical.\n- A **cord is wrapped two or three turns around the shank**; the churner (traditionally the *aaychi*, the cowherd woman, seated or standing) holds one end in each hand.\n\n### 2. Bidirectional (Two-Way) Rope Pulling\n- Pulling the right end spins the staff one way; pulling the left end reverses it. The alternating, **reciprocating rotation** — the same kinematics as the bow-drill and the Puranic *Samudra Manthan* churn with Vasuki as rope — reverses the fluid's direction every half-second.\n- Each reversal produces a **violent velocity gradient** between the flutes and the curd, so the shear rate is far higher than in a one-way stirred vat. A typical stroke rate is **100–150 reversals per minute**, and churning lasts **20–40 minutes** depending on temperature.\n- Cold water (often well-water at dawn) is added at intervals: the ideal churning temperature is **10–16 °C** in winter, and in the Tamil summer chilled water is poured in to keep the fat partly crystalline. At dawn the low temperature explains why the Sangam poets always place churning in the **early morning (*vaigarai*)**.\n\n### 3. Physics: MFGM Rupture and Phase Inversion\n- Milk fat exists as **globules 0.1–15 µm across**, each wrapped in a **milk fat globule membrane (MFGM)** of phospholipids, glycoproteins and enzymes. Fermented curd is an **oil-in-water (O/W) emulsion** whose protein network has gelled around these globules.\n- Mechanical **shear and air incorporation** at the fluted head strip and rupture the MFGM. Partially crystalline globules collide; liquid fat leaks through cracks and glues neighbours together — **partial coalescence** — first at the surfaces of air bubbles in the foam.\n- As clumps grow to **butter grains of 1–3 mm**, the foam collapses and a sudden **phase inversion** occurs: the continuous phase switches from water to fat, giving a **water-in-oil (W/O) butter matrix** (~80–82% fat, 15–17% water dispersed as fine droplets). The churner hears and feels the change — the staff suddenly runs free and the \"slap\" of the curd turns to a gurgle as yellow grains float up.\n- The grains are **gathered by hand or with a coconut-shell scoop**, washed in cold water, and kneaded to squeeze out buttermilk. Residual fat in the mor is typically **0.4–0.8%**.\n\n### 4. Why Curd and Not Cream\n- Fermentation lowers pH to ~4.5, which **destabilises the MFGM and lowers churning time**; diacetyl formed by Leuconostoc gives the butter its cultured aroma; and acidity prevents spoilage in a tropical climate where fresh cream would turn rancid within hours.\n"
  },
  {
    "slug": "technology-slow-pot-nei-kaachuthal-drumstick-leaf-tempering-and-ghee-clarification-technology",
    "file": "technology-slow-pot-nei-kaachuthal-drumstick-leaf-tempering-and-ghee-clarification-technology.md",
    "category": "technology",
    "name_en": "Slow-Pot Nei Kaachuthal: Drumstick-Leaf Tempering & Ghee Clarification Technology",
    "name_ta": "மெல்லெரி நெய் காய்ச்சுதல்: முருங்கை இலைத் தாளிப்பு மற்றும் நெய் தெளிவாக்கல் தொழில்நுட்பம்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "mullai",
    "summary_en": "Nei kaachuthal: cultured vennai butter simmered slowly in a clay nei chatti or tinned copper uruli over cow-dung varatti embers; water boils off at the 100 C crackling plateau, then silence and Maillard browning of the kasadu milk solids at 110 to 120 C; fresh murungai drumstick leaves Moringa oleifera thrown into the hot ghee crackle and release quercetin, kaempferol, chlorogenic acid and tocopherol polyphenols that block lipid peroxidation and lower peroxide value, giving a nutty lactone-pyrazine aroma; strained through cotton.",
    "summary_ta": "வெண்ணெயை மண் நெய்ச் சட்டியில் அல்லது செப்பு உருளியில் வறட்டித் தீயில் மெல்ல நெய் காய்ச்சுதல்; நீர் சடசடத்து ஆவியாகி, ஓசை அடங்கியதும் கசடு பொன்னிறமாகும்; இறுதியில் புதிய முருங்கை இலை இட்டுப் பொரித்தல் - குவர்செட்டின் போன்ற பல்ஃபீனால்கள் கொழுப்பு ஆக்சிஜனேற்றத்தைத் தடுத்து நறுமணம் தரும்; துணியில் வடிகட்டல்.",
    "sources": [
      "K. T. Achaya: Indian Food: A Historical Companion (Oxford University Press, 1994)",
      "M. R. Srinivasan and C. P. Anantakrishnan: Milk Products of India (ICAR, New Delhi, 1964)",
      "B. N. Mathur, K. M. Hiremath et al.: Ghee research notes, National Dairy Research Institute, Karnal",
      "Studies on Moringa oleifera leaf extract as natural antioxidant in ghee (Journal of Food Science and Technology)"
    ],
    "content": "---\nslug: technology-slow-pot-nei-kaachuthal-drumstick-leaf-tempering-and-ghee-clarification-technology\ncategory: technology\nname_en: Slow-Pot Nei Kaachuthal: Drumstick-Leaf Tempering & Ghee Clarification Technology\nname_ta: மெல்லெரி நெய் காய்ச்சுதல்: முருங்கை இலைத் தாளிப்பு மற்றும் நெய் தெளிவாக்கல் தொழில்நுட்பம்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2000\nthinai: mullai\nsummary_en: Nei kaachuthal: cultured vennai butter simmered slowly in a clay nei chatti or tinned copper uruli over cow-dung varatti embers; water boils off at the 100 C crackling plateau, then silence and Maillard browning of the kasadu milk solids at 110 to 120 C; fresh murungai drumstick leaves Moringa oleifera thrown into the hot ghee crackle and release quercetin, kaempferol, chlorogenic acid and tocopherol polyphenols that block lipid peroxidation and lower peroxide value, giving a nutty lactone-pyrazine aroma; strained through cotton.\nsummary_ta: வெண்ணெயை மண் நெய்ச் சட்டியில் அல்லது செப்பு உருளியில் வறட்டித் தீயில் மெல்ல நெய் காய்ச்சுதல்; நீர் சடசடத்து ஆவியாகி, ஓசை அடங்கியதும் கசடு பொன்னிறமாகும்; இறுதியில் புதிய முருங்கை இலை இட்டுப் பொரித்தல் - குவர்செட்டின் போன்ற பல்ஃபீனால்கள் கொழுப்பு ஆக்சிஜனேற்றத்தைத் தடுத்து நறுமணம் தரும்; துணியில் வடிகட்டல்.\nsources:\n  - K. T. Achaya: Indian Food: A Historical Companion (Oxford University Press, 1994)\n  - M. R. Srinivasan and C. P. Anantakrishnan: Milk Products of India (ICAR, New Delhi, 1964)\n  - B. N. Mathur, K. M. Hiremath et al.: Ghee research notes, National Dairy Research Institute, Karnal\n  - Studies on Moringa oleifera leaf extract as natural antioxidant in ghee (Journal of Food Science and Technology)\n---\n\n# Slow-Pot Nei Kaachuthal: Drumstick-Leaf Tempering & Ghee Clarification Technology\n\n**Nei kaachuthal (நெய் காய்ச்சுதல்)** — \"boiling the ghee\" — converts perishable cultured butter (*vennai*) into **clarified butterfat (*nei / நெய்*)** that keeps for months without refrigeration. Butter collected over several days in a pot of water or buttermilk is melted and simmered slowly in a **thick clay *nei chatti* or a tinned copper/bronze *uruli***, over a low fire of dried cow-dung cakes (*varatti*) or tamarind wood embers.\n\n### 1. Stages of the Simmer\n1. **Melting and foaming (≈ 40–100 °C):** butter melts into a cloudy liquid; a white froth of casein and whey proteins rises.\n2. **Boiling off water (100 °C plateau):** butter's 15–17% water boils away with loud crackling. The cook stirs with a long wooden or bronze ladle to stop the solids catching. The pot holds at ~100 °C as long as water remains — a natural thermostat.\n3. **Silence and browning (110–120 °C):** when the crackle dies, the moisture is below ~0.5%. The protein–lactose residue (**kasadu / கசடு**) sinks and turns golden-brown by **Maillard reactions** and caramelisation. The fat clears to a transparent amber.\n4. **Endpoint:** the experienced cook judges by sound, the colour of the kasadu (\"like a *thinai* millet grain\") and a bead of ghee dropped on the hearth. Overheating beyond ~130 °C gives a burnt, bitter *karuppu nei*.\n\n### 2. Drumstick-Leaf Tempering\n- At the endpoint a handful of **fresh drumstick leaves (*murungai ilai*, *Moringa oleifera*)** is thrown into the hot ghee (in other households betel, curry leaf or a few fenugreek seeds). The leaves **crackle and fry crisp in seconds**, the moisture flashing to steam and stripping volatile off-notes.\n- Moringa leaves are rich in **flavonols (quercetin and kaempferol glycosides)**, **chlorogenic acid**, **β-carotene** and **tocopherols**. These phenolics partition into the hot fat and act as **chain-breaking antioxidants**: they donate hydrogen atoms to lipid peroxyl radicals and chelate trace copper and iron, **retarding lipid peroxidation** and the hydroperoxide → aldehyde (hexanal, nonanal) breakdown that produces rancid flavour.\n- Studies on herb-fortified ghee show markedly **lower peroxide values and free fatty acid rise over storage** compared with plain ghee — the empirical reason this household practice survived.\n- The leaves, together with the browned kasadu, also contribute the signature **nutty, \"cooked-butter\" aroma**: lactones (δ-decalactone, δ-dodecalactone), methyl ketones, **pyrazines and furans** from Maillard browning, and leaf-derived green notes.\n\n### 3. Straining and Storage\n- The hot ghee is decanted through a **fine cotton cloth (*vadikattu thuni*)** or poured off over the settled solids, then left to cool slowly in a **bronze or glazed vessel** where it sets into grainy *manal nei*.\n- The fried kasadu with leaves is a children's treat, mixed with jaggery or rice.\n- Yield: about **800–850 g ghee per kg butter**; ghee keeps 6–12 months because water activity is near zero and microbes cannot grow.\n"
  },
  {
    "slug": "artifact-four-fluted-hardwood-mathu-churn-staff-twisted-thaambu-ropes-and-earthen-thayir-pots",
    "file": "artifact-four-fluted-hardwood-mathu-churn-staff-twisted-thaambu-ropes-and-earthen-thayir-pots.md",
    "category": "artifact",
    "name_en": "Four-Fluted Hardwood Mathu Churn Staff, Twisted Thaambu Ropes & Earthen Thayir Pots",
    "name_ta": "நான்கு வரிப் பல் வைர மர மத்து, முறுக்கிய தாம்புக் கயிறு மற்றும் மண் தயிர்ப் பானைகள்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "mullai",
    "summary_en": "Ayar dairy kit: hardwood mathu churn staff 75 to 110 cm of vengai Pterocarpus marsupium, teak or karungali ebony with a four-fluted four-bladed star head mathup-pal; twisted thaambu cords of coir, kathazhai fibre, palmyra or cotton Z-twisted and S-plied with knotted hand-grips plus a post loop mathuk-kayiru valayam; unglazed kuyavar red-ware thayir panai, thazhi and mor kudam pots with porous interiors that cool by evaporation; uri rope sling cradles hanging butter pots from rafters, the Krishna butter-thief motif.",
    "summary_ta": "ஆயர் மனைக் கருவிகள்: வேங்கை, தேக்கு, கருங்காலி வைர மரத்தில் நான்கு வரிப் பல் கொண்ட மத்து; தென்னை நார், கற்றாழை நார், பனை நார், பருத்தியில் முறுக்கிய தாம்புக் கயிறு; குயவர் செய்த மெருகிடாத தயிர்ப் பானை, தாழி, மோர்க் குடம்; வெண்ணெய்ப் பானை தொங்கும் உறி - கண்ணன் வெண்ணெய் திருடும் காட்சி.",
    "sources": [
      "K. T. Achaya: Indian Food: A Historical Companion (Oxford University Press, 1994)",
      "Edgar Thurston: Castes and Tribes of Southern India, Vol. II (Idaiyan) (Madras, 1909)",
      "Periyalvar Thirumozhi (Nalayira Divya Prabandham): Kannan and the uri butter pots",
      "Tamil Lexicon (University of Madras, 1924-36): entries mattu, tampu, uri, tali"
    ],
    "content": "---\nslug: artifact-four-fluted-hardwood-mathu-churn-staff-twisted-thaambu-ropes-and-earthen-thayir-pots\ncategory: artifact\nname_en: Four-Fluted Hardwood Mathu Churn Staff, Twisted Thaambu Ropes & Earthen Thayir Pots\nname_ta: நான்கு வரிப் பல் வைர மர மத்து, முறுக்கிய தாம்புக் கயிறு மற்றும் மண் தயிர்ப் பானைகள்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2000\nthinai: mullai\nsummary_en: Ayar dairy kit: hardwood mathu churn staff 75 to 110 cm of vengai Pterocarpus marsupium, teak or karungali ebony with a four-fluted four-bladed star head mathup-pal; twisted thaambu cords of coir, kathazhai fibre, palmyra or cotton Z-twisted and S-plied with knotted hand-grips plus a post loop mathuk-kayiru valayam; unglazed kuyavar red-ware thayir panai, thazhi and mor kudam pots with porous interiors that cool by evaporation; uri rope sling cradles hanging butter pots from rafters, the Krishna butter-thief motif.\nsummary_ta: ஆயர் மனைக் கருவிகள்: வேங்கை, தேக்கு, கருங்காலி வைர மரத்தில் நான்கு வரிப் பல் கொண்ட மத்து; தென்னை நார், கற்றாழை நார், பனை நார், பருத்தியில் முறுக்கிய தாம்புக் கயிறு; குயவர் செய்த மெருகிடாத தயிர்ப் பானை, தாழி, மோர்க் குடம்; வெண்ணெய்ப் பானை தொங்கும் உறி - கண்ணன் வெண்ணெய் திருடும் காட்சி.\nsources:\n  - K. T. Achaya: Indian Food: A Historical Companion (Oxford University Press, 1994)\n  - Edgar Thurston: Castes and Tribes of Southern India, Vol. II (Idaiyan) (Madras, 1909)\n  - Periyalvar Thirumozhi (Nalayira Divya Prabandham): Kannan and the uri butter pots\n  - Tamil Lexicon (University of Madras, 1924-36): entries mattu, tampu, uri, tali\n---\n\n# Four-Fluted Hardwood Mathu Churn Staff, Twisted Thaambu Ropes & Earthen Thayir Pots\n\nThe dairy kit of the Tamil cowherd house (*ayar manai*) is almost wholly wood, fibre and fired clay — materials available in the *mullai* scrub forest itself.\n\n### 1. The Mathu (மத்து) Churn Staff\n- A **straight hardwood staff 75–110 cm long and 3–4 cm thick**, turned or whittled from close-grained heartwood: **vengai (*Pterocarpus marsupium*)**, **teak (*thekku*)**, **karungali (*Diospyros* ebony)**, tamarind or the tough **vel vel / velaa** (*Acacia*) of the pastures. Close grain resists splitting and does not taint the curd.\n- The working end carries a **four-fluted (four-bladed) star head (*mathup-pal*)**: a cylinder 6–9 cm across with **four deep longitudinal flutes**, giving four radial vanes; some heads add a **cross-cut ring of teeth**. Large temple and joint-family churns have a **separate star-shaped disc** socketed on the shank.\n- A **turned collar or groove** halfway up keeps the rope turns from slipping, and the top end is rounded where it bears in the post loop.\n\n### 2. Thaambu (தாம்பு) and Churning Cords\n- *Thaambu* is the Tamil word for the stout **cattle-tethering rope**; a lighter **twisted cord** of the same make is used for churning. Fibres: **coir (*thennai naar*)**, **aloe/sisal-like *kathazhai naar* (*Agave/Sansevieria*)**, **palmyra fibre** or **cotton**.\n- Two or three strands are **Z-twisted then S-plied** so the cord does not unlay under the alternating pull. A churning cord is 1.5–2 m long with **knotted hand-grips** at both ends.\n- A second cord forms the **post loop (*mathuk-kayiru valayam*)** that holds the staff upright against a wooden pillar or a peg driven into the wall.\n\n### 3. Earthen Thayir Pots\n- **Unglazed red-ware curd pots (*thayir panai*, *thazhi*, *mor kudam*)**, wheel-thrown by the local *kuyavar* potters, often with a **burnished slip** outside and a **rough porous interior**.\n- The porous wall **breathes**: evaporation through the pores cools the curd several degrees below ambient, while the micro-pores retain a **resident film of lactic acid bacteria** that seeds each new batch.\n- Wide-mouthed churning pots (*kadai thazhi*) have a **thickened rolled rim** to take the rope's sideways pull; smaller necked jars hold buttermilk for sale.\n\n### 4. The Uri (உறி) Hanging Cradle\n- Curd and butter pots were hung from the rafters in **rope sling-cradles (*uri*)** to keep them from cats, dogs and ants and in cool moving air. The image of the child Krishna (*Kannan*) stealing butter from the uri is the most beloved motif of the Tamil Alvar poets (Periyalvar, Andal).\n"
  },
  {
    "slug": "artifact-bronze-nei-kinnam-perforated-skimming-ladles-and-glazed-storage-bharani",
    "file": "artifact-bronze-nei-kinnam-perforated-skimming-ladles-and-glazed-storage-bharani.md",
    "category": "artifact",
    "name_en": "Bronze Nei Kinnam, Perforated Skimming Ladles & Glazed Storage Bharani",
    "name_ta": "வெண்கல நெய்க் கிண்ணம், துளைக் கரண்டிகள் மற்றும் மெருகிட்ட நெய்ப் பரணி",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "mullai",
    "summary_en": "Ghee metalware: bell-metal vengalam and brass nei kinnam serving and measuring bowls, tinned eeyam copper uruli pans, naazhi uzhakku alakku measures and Rajaraja Chola's Adavallan standard; perforated jalli karandi or kan karandi skimming ladles with 2 to 3 mm holes lifting froth, browned kasadu and fried leaves, muslin strainers; lidded glazed Martaban stoneware and burnished bharani storage jars sealed with cloth and wax in a nei arai store-room, and copper kudam pots carrying temple lamp ghee.",
    "summary_ta": "வெண்கல, பித்தளை நெய்க் கிண்ணம்; ஈயம் பூசிய செப்பு உருளி; நாழி, உழக்கு, ஆழாக்கு அளவைகள், ஆடவல்லான் மரக்கால்; நுரையும் கசடும் எடுக்கும் துளைக் கரண்டி (ஜல்லிக் கரண்டி); மெல்லிய துணி வடிகட்டி; மெழுகால் மூடிய மெருகிட்ட பரணி ஜாடிகள், நெய் அறை; கோயில் விளக்கு நெய்க்குச் செப்புக் குடம்.",
    "sources": [
      "E. Hultzsch (ed.): South Indian Inscriptions, Vol. II: Tanjore Temple Inscriptions (Madras, 1891-1913)",
      "K. T. Achaya: Indian Food: A Historical Companion (Oxford University Press, 1994)",
      "Ruth Barnes / Indian Ocean trade studies on Martaban glazed storage jars",
      "Tamil Lexicon (University of Madras, 1924-36): entries kinnam, karandi, parani, ulakku"
    ],
    "content": "---\nslug: artifact-bronze-nei-kinnam-perforated-skimming-ladles-and-glazed-storage-bharani\ncategory: artifact\nname_en: Bronze Nei Kinnam, Perforated Skimming Ladles & Glazed Storage Bharani\nname_ta: வெண்கல நெய்க் கிண்ணம், துளைக் கரண்டிகள் மற்றும் மெருகிட்ட நெய்ப் பரணி\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2000\nthinai: mullai\nsummary_en: Ghee metalware: bell-metal vengalam and brass nei kinnam serving and measuring bowls, tinned eeyam copper uruli pans, naazhi uzhakku alakku measures and Rajaraja Chola's Adavallan standard; perforated jalli karandi or kan karandi skimming ladles with 2 to 3 mm holes lifting froth, browned kasadu and fried leaves, muslin strainers; lidded glazed Martaban stoneware and burnished bharani storage jars sealed with cloth and wax in a nei arai store-room, and copper kudam pots carrying temple lamp ghee.\nsummary_ta: வெண்கல, பித்தளை நெய்க் கிண்ணம்; ஈயம் பூசிய செப்பு உருளி; நாழி, உழக்கு, ஆழாக்கு அளவைகள், ஆடவல்லான் மரக்கால்; நுரையும் கசடும் எடுக்கும் துளைக் கரண்டி (ஜல்லிக் கரண்டி); மெல்லிய துணி வடிகட்டி; மெழுகால் மூடிய மெருகிட்ட பரணி ஜாடிகள், நெய் அறை; கோயில் விளக்கு நெய்க்குச் செப்புக் குடம்.\nsources:\n  - E. Hultzsch (ed.): South Indian Inscriptions, Vol. II: Tanjore Temple Inscriptions (Madras, 1891-1913)\n  - K. T. Achaya: Indian Food: A Historical Companion (Oxford University Press, 1994)\n  - Ruth Barnes / Indian Ocean trade studies on Martaban glazed storage jars\n  - Tamil Lexicon (University of Madras, 1924-36): entries kinnam, karandi, parani, ulakku\n---\n\n# Bronze Nei Kinnam, Perforated Skimming Ladles & Glazed Storage Bharani\n\nWhere churning belongs to wood and clay, ghee — a precious, ritually pure and taxable commodity — gathered a metal and ceramic toolkit.\n\n### 1. The Nei Kinnam (நெய்க் கிண்ணம்)\n- Small **cast or beaten bell-metal (*vengalam*, ~78% copper, 22% tin) or brass bowls** used for serving ghee at the meal (the ghee is poured over the first handful of rice and *paruppu*), for carrying ghee to the temple, and as standard **ghee-measures**.\n- Bell-metal was prized because tin-rich bronze resists the fatty-acid corrosion that greens plain copper; heavy copper and **tinned (*eeyam poosiya*) copper uruli** pans were used for the simmering itself.\n- Temple ghee was measured in **naazhi, uzhakku and alakku** units; Rajaraja Chola's standard measure, the **Adavallan (ஆடவல்லான்)** marakkal named after the dancing Siva of Thanjavur, appears in inscriptions specifying \"one uzhakku of ghee a day\" for a lamp.\n\n### 2. Perforated Skimming and Straining Ladles\n- **Jalli karandi / kan karandi** — flat round bronze or iron ladles pierced with a grid of 2–3 mm holes on a long handle — used to **lift the froth and the browned kasadu** from the simmering ghee and to fish out the fried drumstick leaves.\n- A long **deep karandi** with a pouring lip decants the clear ghee off the sediment; a stretched **muslin filter cloth** over the mouth of the receiving vessel takes the last fines.\n\n### 3. Glazed Storage Bharani (பரணி)\n- **Bharani** are lidded, bulbous storage jars for ghee, pickles and oil. Medieval and later households used **glazed stoneware jars (*Martaban* type)** brought by Indian Ocean trade from Burma, Siam and China, and local **glazed or heavily burnished jars** from Tamil potters.\n- The impervious glaze stops ghee from soaking into the ceramic and turning rancid in the pores, blocks oxygen and light, and is easily scalded clean. The narrow neck is stopped with a **wooden lid sealed with cloth and wax**.\n- Ghee stored in a bharani in a cool, dark *nei arai* (store-room) cools slowly and develops the coveted **coarse-grained *manal* texture**.\n\n### 4. Lamp-Ghee Vessels\n- Temple lamp-ghee came in **sealed copper kudam pots** carried on the head or on bullock carts from the shepherd hamlets, and was poured into **bronze lamp-bowls (*agal*, *nondha vilakku* basins)** whose wicks of twisted cotton were trimmed with small bronze tongs.\n"
  },
  {
    "slug": "concept-lactic-acid-bacterial-symbiosis-and-ambient-pot-curd-fermentation-kinetics",
    "file": "concept-lactic-acid-bacterial-symbiosis-and-ambient-pot-curd-fermentation-kinetics.md",
    "category": "concept",
    "name_en": "Lactic Acid Bacterial Symbiosis & Ambient Pot-Curd Fermentation Kinetics",
    "name_ta": "லாக்டிக் அமில நுண்ணுயிர் கூட்டுவாழ்வு மற்றும் மண்பானைத் தயிர் நொதித்தல் இயக்கவியல்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "mullai",
    "summary_en": "Back-slopping urai oothuthal: a spoon of yesterday's curd starter inoculated at 1 to 2 percent into boiled milk cooled to finger-warm 40 to 45 C; mixed consortium of Lactococcus lactis, Streptococcus thermophilus, Lactobacillus bulgaricus, fermentum and plantarum and heterofermentative Leuconostoc mesenteroides making diacetyl and acetoin from citrate; proto-cooperation symbiosis; unglazed terracotta pot micro-pore biofilm and evaporative cooling; Gompertz-Monod lag-exponential-stationary growth, Luedeking-Piret acid kinetics, pH 6.6 to 4.6 casein isoelectric gel in 6 to 10 hours.",
    "summary_ta": "நேற்றைய தயிரை உறையாக ஊற்றுதல்; காய்ச்சிய பாலை விரல் சூட்டில் ஆற்றி உறை ஊற்றல்; லாக்டோகாக்கஸ், லாக்டோபாசில்லஸ், லியூகோனாஸ்டாக் நுண்ணுயிர்க் கூட்டுவாழ்வு, டையசெட்டைல் வெண்ணெய் மணம்; மெருகிடாத மண்பானை நுண்துளை உயிர்ப்படலம், ஆவியாதல் குளிர்ச்சி; அமிலம் pH 4.6 ஆனதும் கேசீன் திரண்டு தயிர் உறைதல் 6 முதல் 10 மணி நேரம்.",
    "sources": [
      "P. Walstra, J. T. M. Wouters and T. J. Geurts: Dairy Science and Technology, 2nd ed. (CRC Press, 2006)",
      "A. Y. Tamime and R. K. Robinson: Tamime and Robinson's Yoghurt: Science and Technology (Woodhead, 2007)",
      "J. P. Tamang and K. Kailasapathy (eds.): Fermented Foods and Beverages of the World (CRC Press, 2010) - dahi chapter",
      "K. T. Achaya: Indian Food: A Historical Companion (Oxford University Press, 1994)"
    ],
    "content": "---\nslug: concept-lactic-acid-bacterial-symbiosis-and-ambient-pot-curd-fermentation-kinetics\ncategory: concept\nname_en: Lactic Acid Bacterial Symbiosis & Ambient Pot-Curd Fermentation Kinetics\nname_ta: லாக்டிக் அமில நுண்ணுயிர் கூட்டுவாழ்வு மற்றும் மண்பானைத் தயிர் நொதித்தல் இயக்கவியல்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2000\nthinai: mullai\nsummary_en: Back-slopping urai oothuthal: a spoon of yesterday's curd starter inoculated at 1 to 2 percent into boiled milk cooled to finger-warm 40 to 45 C; mixed consortium of Lactococcus lactis, Streptococcus thermophilus, Lactobacillus bulgaricus, fermentum and plantarum and heterofermentative Leuconostoc mesenteroides making diacetyl and acetoin from citrate; proto-cooperation symbiosis; unglazed terracotta pot micro-pore biofilm and evaporative cooling; Gompertz-Monod lag-exponential-stationary growth, Luedeking-Piret acid kinetics, pH 6.6 to 4.6 casein isoelectric gel in 6 to 10 hours.\nsummary_ta: நேற்றைய தயிரை உறையாக ஊற்றுதல்; காய்ச்சிய பாலை விரல் சூட்டில் ஆற்றி உறை ஊற்றல்; லாக்டோகாக்கஸ், லாக்டோபாசில்லஸ், லியூகோனாஸ்டாக் நுண்ணுயிர்க் கூட்டுவாழ்வு, டையசெட்டைல் வெண்ணெய் மணம்; மெருகிடாத மண்பானை நுண்துளை உயிர்ப்படலம், ஆவியாதல் குளிர்ச்சி; அமிலம் pH 4.6 ஆனதும் கேசீன் திரண்டு தயிர் உறைதல் 6 முதல் 10 மணி நேரம்.\nsources:\n  - P. Walstra, J. T. M. Wouters and T. J. Geurts: Dairy Science and Technology, 2nd ed. (CRC Press, 2006)\n  - A. Y. Tamime and R. K. Robinson: Tamime and Robinson's Yoghurt: Science and Technology (Woodhead, 2007)\n  - J. P. Tamang and K. Kailasapathy (eds.): Fermented Foods and Beverages of the World (CRC Press, 2010) - dahi chapter\n  - K. T. Achaya: Indian Food: A Historical Companion (Oxford University Press, 1994)\n---\n\n# Lactic Acid Bacterial Symbiosis & Ambient Pot-Curd Fermentation Kinetics\n\nTamil curd (*thayir*) is a **mesophilic–thermophilic mixed fermentation** carried on, generation after generation, by **back-slopping**: a spoonful of yesterday's curd — the **urai (உறை)** — is stirred into warm boiled milk each evening (*urai oothuthal*, \"pouring the starter\"). By morning the milk has set.\n\n### 1. The Microbial Consortium\n- **Lactococcus lactis** and **Streptococcus thermophilus** — fast homofermentative cocci that convert lactose to L-lactic acid via glycolysis (Embden–Meyerhof pathway), dominating the first hours.\n- **Lactobacillus** species (*Lb. delbrueckii* subsp. *bulgaricus*, *Lb. fermentum*, *Lb. helveticus*, *Lb. plantarum*) — rods that tolerate lower pH and finish the souring.\n- **Leuconostoc mesenteroides** and *Lc. lactis* — heterofermentative cocci using the **phosphoketolase pathway**, producing lactic acid, CO₂, ethanol/acetate and, from milk **citrate**, **diacetyl and acetoin** — the \"buttery\" aroma compounds carried into the butter.\n- **Symbiosis (proto-cooperation):** rods' proteases release peptides and amino acids that feed the cocci; the cocci's formic acid and CO₂ stimulate the rods. Mixed cultures acidify faster than either alone.\n\n### 2. The Terracotta Pot as Bioreactor\n- The **unglazed porous earthenware pot** holds a resident **biofilm** of LAB in its micro-pores; even after scalding, survivors re-seed the next batch, stabilising the house flavour — every family's curd tastes different.\n- **Evaporative cooling** through the wall holds the curd a few degrees below room temperature, slowing over-acidification in the hot Tamil night; the clay's slight alkalinity buffers acid at the wall, and moisture loss gives a **firmer, thicker set** with little whey.\n\n### 3. Kinetics\n- Milk is boiled (killing competitors and denaturing whey proteins so they join the gel), cooled to **\"finger-warm\" 40–45 °C**, inoculated at **1–2%**.\n- Growth follows a **lag – exponential – stationary** logistic curve (Gompertz/Monod models): a lag of 1–2 h, doubling times of **30–60 min** at 30–37 °C, and stationary phase near **10⁸–10⁹ CFU/ml**.\n- pH falls from **6.6 to ~4.6**, the **isoelectric point of casein**, where micelles lose their charge and aggregate into a gel — typically in **6–10 h at ambient 28–35 °C**. Acid production tracks growth (Luedeking–Piret kinetics). Final titratable acidity 0.7–1.0% lactic acid.\n- Over-fermentation (pH < 4.2) gives sour *pulicha thayir*, syneresis and whey separation; cold weather gives a slow, mild set — hence the Tamil practice of setting curd near the hearth in the cold *maargazhi* month.\n"
  },
  {
    "slug": "concept-granular-crystallization-triglyceride-polymorphism-and-manal-nei-texture-physics",
    "file": "concept-granular-crystallization-triglyceride-polymorphism-and-manal-nei-texture-physics.md",
    "category": "concept",
    "name_en": "Granular Crystallization, Triglyceride Polymorphism & Manal Nei Texture Physics",
    "name_ta": "திரள் படிகமாதல், முக்கிளிசரைடு பல்லுருவம் மற்றும் மணல் நெய் இழைமை இயற்பியல்",
    "era": "Sangam Era to Modern Era",
    "year_start": -300,
    "year_end": 2000,
    "thinai": "mullai",
    "summary_en": "Manal nei sand ghee, manal-manalaana granular texture: high-melting saturated triacylglycerols PPP, PSP, POP palmitic and stearic crystallise as granules 0.2 to 1 mm in liquid olein; fat polymorphism alpha hexagonal, beta-prime orthorhombic and beta triclinic; slow near-isothermal cooling in a bronze or glazed bharani grows beta-prime spherulites transforming to beta, fast cooling gives smooth waxy texture; seeding, Ostwald ripening under temperature cycling, buffalo vs cow beta-carotene ghee; X-ray short spacings 4.2 and 3.8 vs 4.6 angstrom, DSC.",
    "summary_ta": "மணல் நெய் - மணல் மணலான திரள் இழைமை: உயர் உருகுநிலை நிறைவுற்ற முக்கிளிசரைடுகள் பாமிடிக், ஸ்டியரிக் அமிலங்கள் திரவ எண்ணெயில் சிறு மணிகளாகப் படிகமாதல்; ஆல்ஃபா, பீட்டா-பிரைம், பீட்டா பல்லுருவங்கள்; வெண்கல அல்லது பரணியில் மெல்லக் குளிர்வித்தலால் பெரிய மணிகள்; எருமை நெய், பசு நெய் வேறுபாடு.",
    "sources": [
      "K. Sato (ed.): Crystallization of Lipids: Fundamentals and Applications (Wiley, 2018)",
      "A. G. Marangoni and L. H. Wesdorp: Structure and Properties of Fat Crystal Networks (CRC Press, 2013)",
      "Studies on granulation of ghee, Indian Journal of Dairy Science (NDRI Karnal)",
      "P. F. Fox and P. L. H. McSweeney (eds.): Advanced Dairy Chemistry, Vol. 2: Lipids (Springer, 2006)"
    ],
    "content": "---\nslug: concept-granular-crystallization-triglyceride-polymorphism-and-manal-nei-texture-physics\ncategory: concept\nname_en: Granular Crystallization, Triglyceride Polymorphism & Manal Nei Texture Physics\nname_ta: திரள் படிகமாதல், முக்கிளிசரைடு பல்லுருவம் மற்றும் மணல் நெய் இழைமை இயற்பியல்\nera: Sangam Era to Modern Era\nyear_start: -300\nyear_end: 2000\nthinai: mullai\nsummary_en: Manal nei sand ghee, manal-manalaana granular texture: high-melting saturated triacylglycerols PPP, PSP, POP palmitic and stearic crystallise as granules 0.2 to 1 mm in liquid olein; fat polymorphism alpha hexagonal, beta-prime orthorhombic and beta triclinic; slow near-isothermal cooling in a bronze or glazed bharani grows beta-prime spherulites transforming to beta, fast cooling gives smooth waxy texture; seeding, Ostwald ripening under temperature cycling, buffalo vs cow beta-carotene ghee; X-ray short spacings 4.2 and 3.8 vs 4.6 angstrom, DSC.\nsummary_ta: மணல் நெய் - மணல் மணலான திரள் இழைமை: உயர் உருகுநிலை நிறைவுற்ற முக்கிளிசரைடுகள் பாமிடிக், ஸ்டியரிக் அமிலங்கள் திரவ எண்ணெயில் சிறு மணிகளாகப் படிகமாதல்; ஆல்ஃபா, பீட்டா-பிரைம், பீட்டா பல்லுருவங்கள்; வெண்கல அல்லது பரணியில் மெல்லக் குளிர்வித்தலால் பெரிய மணிகள்; எருமை நெய், பசு நெய் வேறுபாடு.\nsources:\n  - K. Sato (ed.): Crystallization of Lipids: Fundamentals and Applications (Wiley, 2018)\n  - A. G. Marangoni and L. H. Wesdorp: Structure and Properties of Fat Crystal Networks (CRC Press, 2013)\n  - Studies on granulation of ghee, Indian Journal of Dairy Science (NDRI Karnal)\n  - P. F. Fox and P. L. H. McSweeney (eds.): Advanced Dairy Chemistry, Vol. 2: Lipids (Springer, 2006)\n---\n\n# Granular Crystallization, Triglyceride Polymorphism & Manal Nei Texture Physics\n\nTamil connoisseurs judge ghee by its grain. Good ghee, left to set, becomes **manal nei (மணல் நெய்)** — \"sand ghee\", *manal-manalaana* (sandy-granular): distinct, glistening granules suspended in a clear golden liquid oil, like wet river sand. Smooth, greasy, lard-like ghee is suspected of adulteration or hasty cooling.\n\n### 1. Milk Fat as a Crystallising Mixture\n- Milk fat contains **hundreds of triacylglycerols (TAGs)** with a melting range from about −30 °C to +40 °C. At Tamil room temperature (25–32 °C) roughly **10–25% is solid**, the rest liquid olein.\n- The high-melting fraction — **saturated long-chain TAGs** such as tripalmitin-type PPP, PPS, PSP and POP/PPO with palmitic (C16:0) and stearic (C18:0) acids — crystallises first and forms the granules.\n\n### 2. Polymorphism\nFats crystallise in three main sub-cell packings:\n- **α (alpha), hexagonal** — formed on rapid chilling; unstable, lowest melting, tiny crystals.\n- **β′ (beta-prime), orthorhombic perpendicular** — the usual stable form in butter; small needle crystals giving a smooth, plastic texture.\n- **β (beta), triclinic parallel** — densest, highest melting, grows into **large compact crystals**.\n- Slow cooling of ghee from ~120 °C down through 40 °C over many hours lets the high-melting TAGs nucleate sparsely and grow as **β′ spherulites that transform towards β**, building **granules 0.2–1 mm** across; fast cooling gives many tiny α/β′ crystals — a smooth, waxy mass.\n\n### 3. Factors Controlling the Grain\n- **Cooling rate:** the traditional practice — ghee poured hot into a heavy bronze or glazed bharani and left overnight in a cool room — gives the slow, near-isothermal crystallisation (around 22–28 °C) that favours large granules.\n- **Seeding and tempering:** adding a spoon of old granular ghee to new, or stirring once at the cloud point, multiplies nuclei of the right polymorph.\n- **Source fat:** **buffalo ghee** (higher palmitic/stearic, larger fat globules) grains coarser and whiter; **cow ghee** is golden from **β-carotene** and finer-grained.\n- **Temperature cycling:** daily warm–cool cycles cause **Ostwald ripening** — small crystals dissolve, large granules grow — so stored ghee becomes sandier with age.\n- **Minor components:** free fatty acids, mono- and diglycerides and phospholipids from the kasadu modify nucleation; well-clarified ghee grains better.\n\n### 4. Texture Physics\n- The granular structure is a **suspension of crystalline aggregates in liquid oil** with low yield stress: it pours as a \"sandy\" slurry when slightly warm and melts sharply in the mouth near 32–36 °C, releasing aroma — the sensory signature of authentic *nei*.\n- Analytical tools: **X-ray diffraction short spacings** (β′ ~4.2 and 3.8 Å; β ~4.6 Å), **DSC melting profiles**, and polarised-light microscopy of spherulites.\n"
  },
  {
    "slug": "concept-sangam-mullai-ayar-pastoralism-butter-barter-and-hospitality-aesthetics",
    "file": "concept-sangam-mullai-ayar-pastoralism-butter-barter-and-hospitality-aesthetics.md",
    "category": "concept",
    "name_en": "Sangam Mullai Ayar Pastoralism: Butter Barter & Hospitality Aesthetics",
    "name_ta": "சங்க முல்லை ஆயர் மேய்ச்சல் வாழ்வு: வெண்ணெய்ப் பண்டமாற்று மற்றும் விருந்தோம்பல் அழகியல்",
    "era": "Sangam Era",
    "year_start": -300,
    "year_end": 300,
    "thinai": "mullai",
    "summary_en": "Tolkappiyam ainthinai mullai forest-pasture landscape: kaar rainy season, evening, Mayon deity, jasmine flower, irutthal patient waiting; Ayar, Idaiyar, Kovalar and Pothuvar herders and aaychiyar women in thorn-fenced paadi hamlets with cows, erumai buffalo and sheep; dairy-for-grain barter carrying mor buttermilk and butter to marutham villages for nel paddy; maadu meaning both cattle and wealth; virunthombal hospitality to panar and porunar bards with curd and ghee feasts; mullai milk-white aesthetics and the Mayon Krishna cult.",
    "summary_ta": "தொல்காப்பிய ஐந்திணையில் முல்லை - காடும் மேய்ச்சல் நிலமும், கார் காலம், மாலை, மாயோன், இருத்தல்; ஆயர், இடையர், கோவலர், பொதுவர், ஆய்ச்சியர்; பாடியில் பசு, எருமை, யாடு; மோரும் வெண்ணெயும் மருத ஊர்களில் நெல்லுக்குப் பண்டமாற்று; மாடு என்றால் செல்வம்; பாணர், பொருநருக்குத் தயிர் நெய் விருந்தோம்பல்.",
    "sources": [
      "Tolkappiyam, Porulathikaram: Akathinaiyiyal on mullai karupporul",
      "George L. Hart and Hank Heifetz (trans.): The Four Hundred Songs of War and Wisdom: Purananuru (Columbia, 1999)",
      "J. V. Chelliah (trans.): Pattupattu: Ten Tamil Idylls (Madras, 1946)",
      "Kamil Zvelebil: The Smile of Murugan: On Tamil Literature of South India (Brill, 1973)"
    ],
    "content": "---\nslug: concept-sangam-mullai-ayar-pastoralism-butter-barter-and-hospitality-aesthetics\ncategory: concept\nname_en: Sangam Mullai Ayar Pastoralism: Butter Barter & Hospitality Aesthetics\nname_ta: சங்க முல்லை ஆயர் மேய்ச்சல் வாழ்வு: வெண்ணெய்ப் பண்டமாற்று மற்றும் விருந்தோம்பல் அழகியல்\nera: Sangam Era\nyear_start: -300\nyear_end: 300\nthinai: mullai\nsummary_en: Tolkappiyam ainthinai mullai forest-pasture landscape: kaar rainy season, evening, Mayon deity, jasmine flower, irutthal patient waiting; Ayar, Idaiyar, Kovalar and Pothuvar herders and aaychiyar women in thorn-fenced paadi hamlets with cows, erumai buffalo and sheep; dairy-for-grain barter carrying mor buttermilk and butter to marutham villages for nel paddy; maadu meaning both cattle and wealth; virunthombal hospitality to panar and porunar bards with curd and ghee feasts; mullai milk-white aesthetics and the Mayon Krishna cult.\nsummary_ta: தொல்காப்பிய ஐந்திணையில் முல்லை - காடும் மேய்ச்சல் நிலமும், கார் காலம், மாலை, மாயோன், இருத்தல்; ஆயர், இடையர், கோவலர், பொதுவர், ஆய்ச்சியர்; பாடியில் பசு, எருமை, யாடு; மோரும் வெண்ணெயும் மருத ஊர்களில் நெல்லுக்குப் பண்டமாற்று; மாடு என்றால் செல்வம்; பாணர், பொருநருக்குத் தயிர் நெய் விருந்தோம்பல்.\nsources:\n  - Tolkappiyam, Porulathikaram: Akathinaiyiyal on mullai karupporul\n  - George L. Hart and Hank Heifetz (trans.): The Four Hundred Songs of War and Wisdom: Purananuru (Columbia, 1999)\n  - J. V. Chelliah (trans.): Pattupattu: Ten Tamil Idylls (Madras, 1946)\n  - Kamil Zvelebil: The Smile of Murugan: On Tamil Literature of South India (Brill, 1973)\n---\n\n# Sangam Mullai Ayar Pastoralism: Butter Barter & Hospitality Aesthetics\n\nIn the Tolkappiyam's five-landscape (*ainthinai*) scheme, **mullai (முல்லை)** — the forest-and-pasture tract of red soil, scrub jungle and seasonal grass — is the land of **herders**. Its season is the rainy *kaar* (monsoon), its time the evening, its deity **Mayon** (the dark Thirumal/Krishna), its flower the **jasmine (*mullai*)**, and its mood *irutthal*: patient waiting (the wife awaiting the husband's return from war).\n\n### 1. The Herding Peoples\n- **Ayar (ஆயர்), Idaiyar (இடையர்), Kovalar (கோவலர்), Pothuvar** — cattle and sheep herders; their women are **aaychiyar (ஆய்ச்சியர்) / idaichiyar**. Hamlets (*paadi, cheri*) were thorn-fenced pens with huts of grass and leaves.\n- Herds mixed **cows (*aa, pasu*), buffalo (*erumai*) and sheep/goats (*yaadu*)**. Men grazed and defended them with staff, flute (*kuzhal*) and sling; cattle-raiding (*vetchi*) and recovery (*karanthai*) framed puram heroism.\n\n### 2. The Dairy Economy and Barter\n- The aaychi's day began before dawn with **churning curd**; buttermilk (*mor*, *alai*) and butter were carried in pots to agrarian *marutham* villages and **exchanged for paddy (*nel*), millet and salt**. Sangam poetry shows a **dairy-for-grain barter** across thinai boundaries — mullai milk for marutham rice.\n- The Perumpanarruppadai's cowherd woman is said to **feed her kin on food bought with buttermilk** and to **sell ghee not for gold but for good buffaloes and dark heifers** — wealth reckoned in livestock (*maadu* in Tamil means both \"cattle\" and \"wealth\").\n- Ghee was the highest-value product: compact, durable, needed for lamps, offerings and feasts.\n\n### 3. Hospitality Aesthetics (Virunthombal)\n- *Virunthombal* (விருந்தோம்பல், the honouring of guests) is a supreme Tamil virtue (Thirukkural ch. 9). Herder households greeted the wandering bard (*panar*, *porunar*) with **millet rice, curd, buttermilk and ghee**; the arruppadai \"guide poems\" advertise patrons by the **ghee-rich feasts** awaiting the traveller.\n- Images of **butter-white**, **milk-froth** and **ghee-gloss** colour Sangam aesthetics: the sweet smell of churned curd, the jasmine-and-milk whiteness of the mullai evening, the clink of cattle bells (*mani*) as herds return at dusk.\n- The pastoral ideal culminates in the **Krishna (Mayon) cult**: the *Aaychiyar Kuravai* round-dance of the Silappadikaram and the butter-thief child of the Alvars carry mullai dairy culture into Tamil devotion.\n"
  },
  {
    "slug": "institution-ayarpadi-pastoral-cooperatives-and-temple-nondha-vilakku-perpetual-lamp-endowments",
    "file": "institution-ayarpadi-pastoral-cooperatives-and-temple-nondha-vilakku-perpetual-lamp-endowments.md",
    "category": "institution",
    "name_en": "Ayarpadi Pastoral Cooperatives & Temple Nondha Vilakku Perpetual Lamp Endowments",
    "name_ta": "ஆயர்பாடி மேய்ச்சல் கூட்டமைப்புகள் மற்றும் கோயில் நொந்தா விளக்கு அறக்கட்டளைகள்",
    "era": "Pallava Era to Chola Era",
    "year_start": 700,
    "year_end": 1300,
    "thinai": "mullai",
    "summary_en": "Nondha vilakku nandavilakku perpetual temple lamp endowments: a donor's herd of 96 sheep, 48 or 32 cows or 16 buffaloes per lamp described as saavaa moovaa perumpasu peraadu, deathless unaging cattle kept at constant number; entrusted to a manradi shepherd headman or jointly to an ayarpadi herder collective pooling meichal pasture as a pastoral cooperative; daily delivery of one uzhakku of ghee by the Adavallan measure as long as sun and moon endure; pinaiyaal sureties and joint liability; Rajarajeswaram Thanjavur inscriptions.",
    "summary_ta": "நொந்தா விளக்கு - அணையா நந்தா விளக்கு அறக்கட்டளை: ஒரு விளக்குக்குத் தொண்ணூற்றாறு ஆடு, முப்பத்திரண்டு பசு அல்லது பதினாறு எருமை, சாவா மூவாப் பேராடு; மன்றாடி இடையர் தலைவரிடம் அல்லது ஆயர்பாடி இடையர் கூட்டத்திடம் ஒப்படைப்பு; நாள்தோறும் ஒரு உழக்கு நெய் ஆடவல்லான் அளவையால் சந்திராதித்தவரை; பிணையாள் உத்தரவாதம்; தஞ்சை இராஜராஜேச்சரம் கல்வெட்டுகள்.",
    "sources": [
      "E. Hultzsch (ed.): South Indian Inscriptions, Vol. II: Tanjore Temple Inscriptions, nos. 63-64 (Madras, 1891-1913)",
      "Leslie C. Orr: Donors, Devotees, and Daughters of God: Temple Women in Medieval Tamilnadu (Oxford, 2000)",
      "K. A. Nilakanta Sastri: The Colas (University of Madras, 1955)",
      "James Heitzman: Gifts of Power: Lordship in an Early Indian State (Oxford, 1997)"
    ],
    "content": "---\nslug: institution-ayarpadi-pastoral-cooperatives-and-temple-nondha-vilakku-perpetual-lamp-endowments\ncategory: institution\nname_en: Ayarpadi Pastoral Cooperatives & Temple Nondha Vilakku Perpetual Lamp Endowments\nname_ta: ஆயர்பாடி மேய்ச்சல் கூட்டமைப்புகள் மற்றும் கோயில் நொந்தா விளக்கு அறக்கட்டளைகள்\nera: Pallava Era to Chola Era\nyear_start: 700\nyear_end: 1300\nthinai: mullai\nsummary_en: Nondha vilakku nandavilakku perpetual temple lamp endowments: a donor's herd of 96 sheep, 48 or 32 cows or 16 buffaloes per lamp described as saavaa moovaa perumpasu peraadu, deathless unaging cattle kept at constant number; entrusted to a manradi shepherd headman or jointly to an ayarpadi herder collective pooling meichal pasture as a pastoral cooperative; daily delivery of one uzhakku of ghee by the Adavallan measure as long as sun and moon endure; pinaiyaal sureties and joint liability; Rajarajeswaram Thanjavur inscriptions.\nsummary_ta: நொந்தா விளக்கு - அணையா நந்தா விளக்கு அறக்கட்டளை: ஒரு விளக்குக்குத் தொண்ணூற்றாறு ஆடு, முப்பத்திரண்டு பசு அல்லது பதினாறு எருமை, சாவா மூவாப் பேராடு; மன்றாடி இடையர் தலைவரிடம் அல்லது ஆயர்பாடி இடையர் கூட்டத்திடம் ஒப்படைப்பு; நாள்தோறும் ஒரு உழக்கு நெய் ஆடவல்லான் அளவையால் சந்திராதித்தவரை; பிணையாள் உத்தரவாதம்; தஞ்சை இராஜராஜேச்சரம் கல்வெட்டுகள்.\nsources:\n  - E. Hultzsch (ed.): South Indian Inscriptions, Vol. II: Tanjore Temple Inscriptions, nos. 63-64 (Madras, 1891-1913)\n  - Leslie C. Orr: Donors, Devotees, and Daughters of God: Temple Women in Medieval Tamilnadu (Oxford, 2000)\n  - K. A. Nilakanta Sastri: The Colas (University of Madras, 1955)\n  - James Heitzman: Gifts of Power: Lordship in an Early Indian State (Oxford, 1997)\n---\n\n# Ayarpadi Pastoral Cooperatives & Temple Nondha Vilakku Perpetual Lamp Endowments\n\nFrom the Pallava period onward the herders' dairy economy was bound into the temple economy through the **nondha vilakku (நொந்தா விளக்கு)** — the \"never-extinguished\" perpetual lamp (Sanskritised as *nanda-dipa / nandavilakku*). Thousands of inscriptions record how a donor's gift of livestock was converted, through a **shepherd trustee**, into a **daily stream of ghee**.\n\n### 1. The Endowment Formula\n- A donor (king, queen, officer, merchant or village assembly) gave the temple a herd sufficient for one lamp: classically **96 sheep (*aadu*) or 32 cows (*perumpasu*)**, or about **16 buffaloes**; the ratio varied with region, period and breed (some grants reckon 48 cows), but the Chola norm of **96 sheep or 32 cows per lamp** recurs across Thanjavur and other temple records. (Alternatively a cash deposit of gold *kalanju* was lent at interest.)\n- The animals were described as **\"saavaa moovaa perumpasu / peraadu\" (சாவா மூவாப் பேராடு)** — \"the great cattle that neither die nor age\". The herder had to **maintain the herd's number in perpetuity**, replacing dead or old animals from the progeny, so the endowment never shrank.\n\n### 2. The Manradi Trustee and the Ayarpadi Collective\n- The herd was entrusted to a **manradi (மன்றாடி)** — a shepherd headman — or to a **group of herders of an *ayarpadi* (cowherd settlement)** acting jointly. The pooled grazing, breeding and churning of the paadi functioned as a **pastoral cooperative**: herds of several endowments were grazed together on common *meichal* pasture, while each lamp's quota was a collective liability.\n- The trustee undertook to deliver **one uzhakku of ghee daily**, measured by the temple's standard measure (e.g. the **Adavallan** at Thanjavur), for burning the lamp \"as long as the moon and sun endure\" (*chandradityavat*).\n- **Sureties (*pinaiyaal*)** from the herders' community guaranteed delivery; if a manradi died or absconded, his kin or fellow herders were liable — a **joint-liability guild contract**. Penalties and fines for default were recorded alongside.\n\n### 3. Economics of Ghee Supply\n- One uzhakku a day ≈ roughly **0.3–0.4 litre** of ghee, about **120 litres a year per lamp** — the yield of a sizeable herd after household needs. A large temple like the Rajarajeswaram ran **hundreds of lamps**, so its endowments mobilised **tens of thousands of sheep and cattle** across many villages and created a **regular cash-free ghee market** linking forest pastures to the temple.\n- The system redistributed surplus livestock to herder families, secured their grazing rights and made the *manradi* a recognised temple functionary — a durable bond between the mullai herders and the agrarian state.\n"
  },
  {
    "slug": "text-sangam-perumpanarruppadai-and-porunararruppadai-verses-on-churning-and-aychiyar-dairy",
    "file": "text-sangam-perumpanarruppadai-and-porunararruppadai-verses-on-churning-and-aychiyar-dairy.md",
    "category": "text",
    "name_en": "Sangam Perumpanarruppadai & Porunararruppadai Verses on Churning & Aychiyar Dairy",
    "name_ta": "சங்கப் பெரும்பாணாற்றுப்படை மற்றும் பொருநராற்றுப்படையில் தயிர் கடைதலும் ஆய்ச்சியர் பால்வளமும்",
    "era": "Sangam Era",
    "year_start": -100,
    "year_end": 300,
    "thinai": "mullai",
    "summary_en": "Pattuppattu arruppadai guide poems: Kadiyalur Uruthiran Kannanar's Perumpanarruppadai for Thondaiman Ilanthiraiyan of Kanchi, mullai section with the aaychi churning curd before dawn, rope sound like a tiger roar, nurai froth, alai vilai unavu food bought with buttermilk, nei vilaik katti pasumpon kollaal refusing gold for ghee and taking erumai nallaan karunaagu buffaloes and heifers; Mudathama Kanniyar's Porunararruppadai for Karikal Valavan with ghee-fried meat feasts; Aaychiyar Kuravai, Nachchinarkkiniyar.",
    "summary_ta": "பத்துப்பாட்டு ஆற்றுப்படை: கடியலூர் உருத்திரங் கண்ணனாரின் பெரும்பாணாற்றுப்படை - தொண்டைமான் இளந்திரையன்; வைகறையில் ஆய்மகள் தயிர் கடைதல், நுரை, அளை விலை உணவின் கிளையுடன் அருத்தி, நெய் விலைக் கட்டிப் பசும்பொன் கொள்ளாள், எருமை நல்லான் கருநாகு பெறூஉம்; முடத்தாமக் கண்ணியாரின் பொருநராற்றுப்படை - கரிகால் வளவனின் நெய் விருந்து.",
    "sources": [
      "Perumpanarruppadai, Pattuppattu, ed. U. V. Swaminatha Iyer with Nachchinarkkiniyar commentary (Madras, 1889)",
      "Porunararruppadai, Pattuppattu, ed. U. V. Swaminatha Iyer (Madras, 1889)",
      "J. V. Chelliah (trans.): Pattupattu: Ten Tamil Idylls (Madras, 1946)",
      "Vaidehi Herbert (trans.): Pattuppattu, Sangam Poems Translated by Vaidehi (online, 2013-)"
    ],
    "content": "---\nslug: text-sangam-perumpanarruppadai-and-porunararruppadai-verses-on-churning-and-aychiyar-dairy\ncategory: text\nname_en: Sangam Perumpanarruppadai & Porunararruppadai Verses on Churning & Aychiyar Dairy\nname_ta: சங்கப் பெரும்பாணாற்றுப்படை மற்றும் பொருநராற்றுப்படையில் தயிர் கடைதலும் ஆய்ச்சியர் பால்வளமும்\nera: Sangam Era\nyear_start: -100\nyear_end: 300\nthinai: mullai\nsummary_en: Pattuppattu arruppadai guide poems: Kadiyalur Uruthiran Kannanar's Perumpanarruppadai for Thondaiman Ilanthiraiyan of Kanchi, mullai section with the aaychi churning curd before dawn, rope sound like a tiger roar, nurai froth, alai vilai unavu food bought with buttermilk, nei vilaik katti pasumpon kollaal refusing gold for ghee and taking erumai nallaan karunaagu buffaloes and heifers; Mudathama Kanniyar's Porunararruppadai for Karikal Valavan with ghee-fried meat feasts; Aaychiyar Kuravai, Nachchinarkkiniyar.\nsummary_ta: பத்துப்பாட்டு ஆற்றுப்படை: கடியலூர் உருத்திரங் கண்ணனாரின் பெரும்பாணாற்றுப்படை - தொண்டைமான் இளந்திரையன்; வைகறையில் ஆய்மகள் தயிர் கடைதல், நுரை, அளை விலை உணவின் கிளையுடன் அருத்தி, நெய் விலைக் கட்டிப் பசும்பொன் கொள்ளாள், எருமை நல்லான் கருநாகு பெறூஉம்; முடத்தாமக் கண்ணியாரின் பொருநராற்றுப்படை - கரிகால் வளவனின் நெய் விருந்து.\nsources:\n  - Perumpanarruppadai, Pattuppattu, ed. U. V. Swaminatha Iyer with Nachchinarkkiniyar commentary (Madras, 1889)\n  - Porunararruppadai, Pattuppattu, ed. U. V. Swaminatha Iyer (Madras, 1889)\n  - J. V. Chelliah (trans.): Pattupattu: Ten Tamil Idylls (Madras, 1946)\n  - Vaidehi Herbert (trans.): Pattuppattu, Sangam Poems Translated by Vaidehi (online, 2013-)\n---\n\n# Sangam Perumpanarruppadai & Porunararruppadai Verses on Churning & Aychiyar Dairy\n\nTwo of the *Pattuppattu* (Ten Idylls) \"guide poems\" (*arruppadai*) — in which one bard directs another to a generous patron — give the fullest Sangam pictures of Tamil dairy life.\n\n### 1. Perumpanarruppadai (பெரும்பாணாற்றுப்படை)\n- Composed by **Kadiyalur Uruthiran Kannanar** in praise of **Thondaiman Ilanthiraiyan** of Kanchi; ~500 lines tracing the bard's route across all five landscapes.\n- In the **mullai section (around lines 147–196)** the traveller reaches a herders' hamlet. The poet describes the **cowherd woman (*aaychi*) rising before dawn and churning curd**, the sound of the churning-rope compared with the roar of a tiger; the **white froth (*nurai*) heaped on the curd** and her pot of buttermilk carried on her head on a coiled pad.\n- She trades buttermilk in the village and **feeds her kin with food bought by selling *alai* (buttermilk/curd)** — *\"alai vilai unavin kilaiyudan arutthi\"* — and, famously, **\"does not take bright gold as the price of ghee\"** — *\"nei vilaik katti pasumpon kollaal\"* — but receives instead **fine buffaloes and dark heifers** (*erumai nallaan karunaagu*).\n- The guests are given **millet rice with milk and curd**, and the herders' huts, with their pots hung in *uri* slings and calves tethered by *thaambu* ropes, are drawn in close ethnographic detail.\n\n### 2. Porunararruppadai (பொருநராற்றுப்படை)\n- By **Mudathama Kanniyar**, praising the Chola king **Karikal Valavan**; it directs a *porunar* (war-bard and drummer) to Karikalan's court.\n- Its celebrated **feast passages** describe the king serving the bard **rice cooked with ghee, rich meat roasted on skewers and fried in *nei***, sweets and **curd and milk in abundance** — ghee as the emblem of royal generosity, \"so much that the guests' teeth were blunted by eating\".\n- The poem's tour of the Chola country sets **mullai herds and their dairy produce** within Karikalan's ordered realm of five landscapes, tying pastoral wealth to kingship.\n\n### 3. Related Texts\n- **Mullaippattu** and **Kalithogai's Mullaikkali** (herder-girls, bull-taming, butter and curd imagery), **Purananuru** poems of herders' generosity, and the **Silappadikaram's *Aaychiyar Kuravai*** (the Madurai herder women's dance with omens of curling milk and unmelting butter) continue the dairy theme.\n- Commentator **Nachchinarkkiniyar** (14th century) glosses the churning terms *mathu*, *alai*, *nurai*, *vennai*.\n"
  },
  {
    "slug": "place-thirukkovilur-ancient-mullai-dairy-and-ghee-haven",
    "file": "place-thirukkovilur-ancient-mullai-dairy-and-ghee-haven.md",
    "category": "place",
    "name_en": "Thirukkovilur: Ancient Mullai Dairy & Ghee Haven",
    "name_ta": "திருக்கோவிலூர்: பண்டைய முல்லைப் பால்வள மற்றும் நெய் மையம்",
    "era": "Sangam Era to Chola Era",
    "year_start": -300,
    "year_end": 1300,
    "thinai": "mullai",
    "lat": 11.9567,
    "lng": 79.2,
    "summary_en": "Thirukkovilur, ancient Kovalur at 11.96 N 79.20 E on the south bank of the Thenpennai South Pennar river in Kallakurichi, red-soil mullai herding country; seat of Malaiyaman Thirumudi Kari of the Kadai Ezhu Vallalgal, Kapilar Kundru rock; Ulagalantha Perumal temple where the Mudhal Alvars Poigai, Bhutham and Pey met in the idaikazhi and sang vaiyam thagaliyaa vaar kadale neyyaaga, earth as lamp-bowl and ocean as ghee; Veerattaneswarar temple perpetual ghee lamp inscriptions.",
    "summary_ta": "தென்பெண்ணை ஆற்றங்கரையில் பண்டைய கோவலூர் திருக்கோவிலூர், முல்லை மேய்ச்சல் நிலம்; மலையமான் திருமுடிக் காரி - கடையேழு வள்ளல்; கபிலர் குன்று; உலகளந்த பெருமாள் கோயில் இடைகழியில் பொய்கை, பூதம், பேய் முதலாழ்வார்கள் சந்திப்பு - வையம் தகளியா வார்கடலே நெய்யாக, அன்பே தகளியா ஆர்வமே நெய்யாக; வீரட்டானேஸ்வரர் கோயில் நெய் விளக்குக் கல்வெட்டுகள்.",
    "sources": [
      "Poigai Alvar: Mudhal Thiruvandhadhi; Bhutathalvar: Irandam Thiruvandhadhi (Nalayira Divya Prabandham)",
      "Purananuru 121-126 on Malaiyaman Thirumudi Kari",
      "Annual Reports on South Indian Epigraphy: Tirukkoyilur inscriptions",
      "W. Francis: Madras District Gazetteers: South Arcot (1906)"
    ],
    "content": "---\nslug: place-thirukkovilur-ancient-mullai-dairy-and-ghee-haven\ncategory: place\nname_en: Thirukkovilur: Ancient Mullai Dairy & Ghee Haven\nname_ta: திருக்கோவிலூர்: பண்டைய முல்லைப் பால்வள மற்றும் நெய் மையம்\nera: Sangam Era to Chola Era\nyear_start: -300\nyear_end: 1300\nthinai: mullai\nlat: 11.9567\nlng: 79.2\nsummary_en: Thirukkovilur, ancient Kovalur at 11.96 N 79.20 E on the south bank of the Thenpennai South Pennar river in Kallakurichi, red-soil mullai herding country; seat of Malaiyaman Thirumudi Kari of the Kadai Ezhu Vallalgal, Kapilar Kundru rock; Ulagalantha Perumal temple where the Mudhal Alvars Poigai, Bhutham and Pey met in the idaikazhi and sang vaiyam thagaliyaa vaar kadale neyyaaga, earth as lamp-bowl and ocean as ghee; Veerattaneswarar temple perpetual ghee lamp inscriptions.\nsummary_ta: தென்பெண்ணை ஆற்றங்கரையில் பண்டைய கோவலூர் திருக்கோவிலூர், முல்லை மேய்ச்சல் நிலம்; மலையமான் திருமுடிக் காரி - கடையேழு வள்ளல்; கபிலர் குன்று; உலகளந்த பெருமாள் கோயில் இடைகழியில் பொய்கை, பூதம், பேய் முதலாழ்வார்கள் சந்திப்பு - வையம் தகளியா வார்கடலே நெய்யாக, அன்பே தகளியா ஆர்வமே நெய்யாக; வீரட்டானேஸ்வரர் கோயில் நெய் விளக்குக் கல்வெட்டுகள்.\nsources:\n  - Poigai Alvar: Mudhal Thiruvandhadhi; Bhutathalvar: Irandam Thiruvandhadhi (Nalayira Divya Prabandham)\n  - Purananuru 121-126 on Malaiyaman Thirumudi Kari\n  - Annual Reports on South Indian Epigraphy: Tirukkoyilur inscriptions\n  - W. Francis: Madras District Gazetteers: South Arcot (1906)\n---\n\n# Thirukkovilur: Ancient Mullai Dairy & Ghee Haven\n\n**Thirukkovilur (திருக்கோவிலூர்; Tirukoilur, ancient *Kovalur*)** lies on the south bank of the **Thenpennai (South Pennar / Ponnaiyar) river** at about **11.96° N, 79.20° E**, in present Kallakurichi district. Between the Javadhu–Kalrayan hills and the coastal plain, its red-soil scrub and riverine grassland form classic **mullai** country — herding land.\n\n### 1. The Malaiyaman Chieftains\n- Sangam-age Kovalur was the seat of the **Malaiyaman** chiefs of **Malaiyamanadu**, above all **Malaiyaman Thirumudi Kari**, counted among the **Kadai Ezhu Vallalgal** (the last seven great patrons). Poets Kapilar and others sang his generosity (Purananuru 121–126).\n- **Kapilar Kundru**, a rock in the Pennai riverbed, is traditionally where the poet Kapilar, after the death of his patron Pari, gave Pari's daughters in marriage to a Malaiyaman prince and ended his life — making Kovalur a landmark of Sangam patronage.\n\n### 2. The Lamp Lit with Ghee: The First Alvars\n- At the **Ulagalantha Perumal (Trivikrama) temple**, Vaishnava tradition places the meeting of the three **Mudhal Alvars — Poigai, Bhutham and Pey** — sheltering together on a rainy night in a narrow vestibule (*idaikazhi*). Feeling a fourth presence (Vishnu), they sang the first *antadis* of the Divya Prabandham:\n  - Poigai Alvar: *\"vaiyam thagaliyaa vaar kadale neyyaaga\"* — \"with the **earth as the lamp-bowl and the wide ocean as ghee**…\"\n  - Bhutathalvar: *\"anbe thagaliyaa aarvame neyyaaga\"* — \"with **love as the lamp-bowl and longing as ghee**…\"\n- The founding verses of Tamil Vaishnava poetry are thus built on the **ghee lamp** — the herders' product raised to cosmic metaphor in the land of Mayon, the mullai god.\n\n### 3. Temple Lamps and Dairy Economy\n- The **Veerattaneswarar** Shaiva temple (one of the eight *Atta Veerattanam*) and Ulagalantha Perumal carry **Pallava, Chola and later inscriptions** recording **perpetual lamp gifts in sheep and cattle**, entrusted to local herders who delivered ghee daily, alongside the epigraphs of the Malaiyaman (Milaadudaiyar) chiefs who served as Chola feudatories.\n- The Pennai floodplain's grasses and the surrounding scrub supported **sheep, goats and cattle**; buttermilk and ghee went downstream to the rice villages and to the temples, a living continuation of Sangam dairy barter.\n- Today the taluk remains a cattle and dairy district, and ghee-lamp festivals at the Perumal temple re-enact the Alvars' lamp.\n"
  }
]

EDGES = [
  [
    "concept-lactic-acid-bacterial-symbiosis-and-ambient-pot-curd-fermentation-kinetics",
    "enables",
    "technology-mathu-two-way-rope-churning-and-fat-globule-phase-inversion-technology",
    "material_culture",
    "Sangam Era to Modern Era",
    "Lactic acidification to pH 4.6 destabilises the MFGM so set curd churns quickly into butter",
    "Walstra et al. 2006"
  ],
  [
    "technology-mathu-two-way-rope-churning-and-fat-globule-phase-inversion-technology",
    "utilizes_artifact",
    "artifact-four-fluted-hardwood-mathu-churn-staff-twisted-thaambu-ropes-and-earthen-thayir-pots",
    "material_culture",
    "Sangam Era to Modern Era",
    "The four-fluted mathu, thaambu cord and earthen thazhi make the two-way churning rig",
    "Achaya 1994"
  ],
  [
    "technology-mathu-two-way-rope-churning-and-fat-globule-phase-inversion-technology",
    "precedes",
    "technology-slow-pot-nei-kaachuthal-drumstick-leaf-tempering-and-ghee-clarification-technology",
    "material_culture",
    "Sangam Era to Modern Era",
    "Churned vennai butter is simmered in nei kaachuthal into clarified ghee",
    "Achaya 1994"
  ],
  [
    "technology-slow-pot-nei-kaachuthal-drumstick-leaf-tempering-and-ghee-clarification-technology",
    "utilizes_artifact",
    "artifact-bronze-nei-kinnam-perforated-skimming-ladles-and-glazed-storage-bharani",
    "material_culture",
    "Medieval Era to Modern Era",
    "Copper uruli, jalli karandi skimmers and glazed bharani jars serve simmering, straining and storage",
    "Srinivasan and Anantakrishnan 1964"
  ],
  [
    "technology-slow-pot-nei-kaachuthal-drumstick-leaf-tempering-and-ghee-clarification-technology",
    "produces_texture",
    "concept-granular-crystallization-triglyceride-polymorphism-and-manal-nei-texture-physics",
    "material_culture",
    "Sangam Era to Modern Era",
    "Slow cooling of clarified ghee crystallises high-melting TAGs into granular manal nei",
    "Sato 2018"
  ],
  [
    "artifact-bronze-nei-kinnam-perforated-skimming-ladles-and-glazed-storage-bharani",
    "embodies_concept",
    "concept-granular-crystallization-triglyceride-polymorphism-and-manal-nei-texture-physics",
    "material_culture",
    "Medieval Era to Modern Era",
    "Heavy bronze and glazed bharani vessels give the slow near-isothermal cooling that grains ghee",
    "NDRI ghee granulation studies"
  ],
  [
    "concept-sangam-mullai-ayar-pastoralism-butter-barter-and-hospitality-aesthetics",
    "documented_in",
    "text-sangam-perumpanarruppadai-and-porunararruppadai-verses-on-churning-and-aychiyar-dairy",
    "material_culture",
    "Sangam Era",
    "Perumpanarruppadai's aaychi trades buttermilk for food and ghee for buffaloes",
    "Perumpanarruppadai; Chelliah 1946"
  ],
  [
    "institution-ayarpadi-pastoral-cooperatives-and-temple-nondha-vilakku-perpetual-lamp-endowments",
    "institutionalizes",
    "concept-sangam-mullai-ayar-pastoralism-butter-barter-and-hospitality-aesthetics",
    "material_culture",
    "Pallava Era to Chola Era",
    "Manradi and ayarpadi herders turn mullai dairy surplus into perpetual temple lamp ghee",
    "SII Vol. II; Orr 2000"
  ],
  [
    "institution-ayarpadi-pastoral-cooperatives-and-temple-nondha-vilakku-perpetual-lamp-endowments",
    "governs_place",
    "place-thirukkovilur-ancient-mullai-dairy-and-ghee-haven",
    "material_culture",
    "Pallava Era to Chola Era",
    "Herder trustees supplied lamp ghee to the Veerattaneswarar and Ulagalantha Perumal temples",
    "ARE Tirukkoyilur inscriptions"
  ],
  [
    "place-thirukkovilur-ancient-mullai-dairy-and-ghee-haven",
    "supplies",
    "artifact-four-fluted-hardwood-mathu-churn-staff-twisted-thaambu-ropes-and-earthen-thayir-pots",
    "material_culture",
    "Sangam Era to Chola Era",
    "Pennai pastures, scrub hardwoods and kuyavar potters furnish herds, mathu staffs and thayir pots",
    "South Arcot Gazetteer 1906"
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
        props = {"category": d["category"], "canonical_file": d["file"]}
        if "lat" in d:
            props.update({"lat": d["lat"], "lng": d["lng"]})
        props = json.dumps(props)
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
