#!/usr/bin/env python3
"""
Harvester: Batch 68 Corpus 2 - Silk Cotton Ilavam Panju & Organic Herbal Bedding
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
        "slug": "technology-ilavam-panju-pod-harvesting-sun-drying-and-manual-seed-separation",
        "file": "technology-ilavam-panju-pod-harvesting-sun-drying-and-manual-seed-separation.md",
        "category": "technology",
        "name_en": "Ilavam Panju Pod Harvesting, Sun-Drying & Manual Seed-Separation Technology",
        "name_ta": "இலவம் பஞ்சு காய் அறுவடை, வெயில் உலர்த்தல் மற்றும் கைமுறை விதை பிரித்தெடுப்புத் தொழில்நுட்பம்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Silk-cotton fibre harvesting craft of Tamil Nadu: climbing tall deciduous red silk-cotton (Bombax ceiba, ilavu) and white kapok (Ceiba pentandra) trees with ropes and hooked bamboo poles to pluck mature but unopened green-brown pods before pod dehiscence scatters the floss to the wind, sun-basking the pods on flat terrace rooftops and threshing floors until the woody exocarp cracks along its sutures, prising out the white floss, and gently shaking and beating it through wire sieves to dislodge the oily black seeds without tearing the delicate silk-cotton fibres.",
        "summary_ta": "இலவம் பஞ்சு அறுவடைக் கலை: உயரமான இலையுதிர் இலவ மரங்களிலும் (Bombax ceiba) வெள்ளை இலவ மரங்களிலும் (Ceiba pentandra) கயிறும் கொக்கி மூங்கில் கழியும் கொண்டு ஏறி, காய் வெடித்துப் பஞ்சு காற்றில் பறக்கும் முன் முற்றிய பச்சை-பழுப்பு காய்களைப் பறித்து, மொட்டை மாடிகளிலும் களங்களிலும் வெயிலில் காயவைத்து மரத்தோல் ஓடு வெடிக்கச் செய்து, வெண்பஞ்சை எடுத்துக் கம்பிச் சல்லடையில் மெதுவாக உலுக்கி அடித்து, நார் கிழியாமல் எண்ணெய்ப் பசையுள்ள கருப்பு விதைகளைப் பிரித்தெடுக்கும் தொழில்நுட்பம்.",
        "sources": [
            "Tamil Nadu Forest Department, Silviculture of Bombax ceiba and Ceiba pentandra",
            "Khadi and Village Industries Commission, Kapok Processing Scheme Reports",
            "Oral Testimony of Rajapalayam Ilavam Panju Harvesters"
        ],
        "content": "# Ilavam Panju Pod Harvesting, Sun-Drying & Manual Seed-Separation Technology\n\n**Ilavam panju** (இலவம் பஞ்சு) is the silky floss that fills the pods of the **ilavu** tree. Before a single mattress is stitched, the floss must be gathered from the treetops and freed of its seeds.\n\n### 1. Climbing and Plucking (*காய் பறித்தல்*)\n- Two trees are harvested: the wild red-flowering **Bombax ceiba** (*ilavu, mullilavu*) and the cultivated white kapok **Ceiba pentandra** (*vellai ilavu*). Both are tall deciduous trees with spiny trunks.\n- Harvesters climb with ropes and use long **hooked bamboo poles** to snap off pods that are **mature but still unopened**, green-brown and leathery. Timing is critical: once **pod dehiscence** begins, the pod splits on the branch and the floss blows away.\n\n### 2. Rooftop Sun-Drying (*வெயிலில் உலர்த்தல்*)\n- Pods are spread on flat **terrace rooftops** and village threshing floors in the hot summer sun. Over several days the **woody exocarp** shrinks and cracks open along its sutures, exposing the packed white floss.\n\n### 3. Manual Seed Separation (*விதை பிரித்தல்*)\n- The floss is pulled out by hand and placed on round **wire sieves**. Workers gently **shake and beat** it with light sticks so that the **oily black seeds** drop through the mesh.\n- No roller gin is used: rollers would crush the seeds, stain the floss with oil and **tear the fragile, short silk-cotton fibres**. The clean floss is bagged loose for the mattress maker.\n"
    },
    {
        "slug": "technology-cotton-casing-fluffing-and-quilted-herbal-mattress-fabrication",
        "file": "technology-cotton-casing-fluffing-and-quilted-herbal-mattress-fabrication.md",
        "category": "technology",
        "name_en": "Cotton Casing Fluffing & Quilted Herbal Mattress Fabrication Technology",
        "name_ta": "துணி உறை வில்லடித்தல் மற்றும் மூலிகை பஞ்சு மெத்தை தையல் தொழில்நுட்பம்",
        "era": "Medieval to Modern Era",
        "year_start": 1000,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Herbal ilavam panju mattress-making craft: fluffing dense, compacted seedless silk-cotton floss by plucking the taut string of a vibrating wooden bow (villadithal) so the fibres open into a loft, blending the fluffed kapok with cooling Vetiver (vilamichai ver, khus) root pieces or dried Neem leaf sachets as natural insect repellents, hand-stuffing the mixture into heavy unbleached cotton twill casings, and quilting the filled mattress with long-needle tufting knots in a grid so the filling cannot clump or migrate.",
        "summary_ta": "மூலிகை இலவம் பஞ்சு மெத்தை செய்யும் கலை: இறுகிக் கட்டிய விதையற்ற இலவம் பஞ்சை மர வில்லின் நாணை அதிரவிட்டு வில்லடித்துப் பொங்கச் செய்து, குளிர்ச்சி தரும் வெட்டிவேர்த் துண்டுகளையோ உலர்ந்த வேப்பிலைப் பைகளையோ பூச்சி விரட்டியாகக் கலந்து, வெளுக்காத கனமான பருத்தி ட்வில் துணி உறைகளில் கையால் அடைத்து, பஞ்சு கட்டியாகி நகராமல் இருக்க நீண்ட ஊசியால் கட்டம் கட்டமாக முடிச்சுத் தையல் போடும் தொழில்நுட்பம்.",
        "sources": [
            "Khadi and Village Industries Commission, Mattress and Pillow Making Manual",
            "Siddha Central Research Institute, Notes on Vetiver and Neem Household Uses",
            "Oral Testimony of Rajapalayam Mattress Carders"
        ],
        "content": "# Cotton Casing Fluffing & Quilted Herbal Mattress Fabrication Technology\n\nSeparated silk-cotton arrives compressed in sacks. The **metthai** maker turns it into a lofty, herb-scented, quilted mattress.\n\n### 1. Bow Fluffing (*வில்லடித்தல்*)\n- The floss is heaped on a clean floor and the craftsman holds a long **wooden bow** with a taut string just above it. Striking the string sets it **vibrating**; each twang flicks and separates the fibres, so a dense mat opens into an airy loft. This is **villadithal**.\n\n### 2. Herbal Blending (*மூலிகை சேர்த்தல்*)\n- Into the loft go cut **Vetiver roots** (*vettiver*, khus), which give a cool earthy fragrance, or muslin sachets of **dried Neem leaves**, which repel bedbugs, mites and moths.\n\n### 3. Stuffing the Casing (*உறை அடைத்தல்*)\n- The blend is hand-stuffed in even handfuls into a heavy **unbleached cotton twill casing**, tightly woven so the short fibres cannot escape, and the edges are hand-stitched shut.\n\n### 4. Quilting and Tufting (*முடிச்சுத் தையல்*)\n- With a long needle the maker drives twine through the full thickness at grid points and ties **tufting knots**. These anchor the filling so it does **not clump or migrate** to the edges with years of use.\n"
    },
    {
        "slug": "artifact-hand-beaten-ilavam-panju-mattresses-and-cylindrical-bolsters",
        "file": "artifact-hand-beaten-ilavam-panju-mattresses-and-cylindrical-bolsters.md",
        "category": "artifact",
        "name_en": "Hand-Beaten Ilavam Panju Mattresses & Cylindrical Bolsters",
        "name_ta": "கைமுறை இலவம் பஞ்சு மெத்தைகள் மற்றும் உருளைத் தலையணைகள்",
        "era": "Medieval to Modern Era",
        "year_start": 1200,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "The finished bedding of the ilavam panju tradition: heavy ergonomic hand-beaten silk-cotton sleeping mattresses (metthai), soft neck-supporting head pillows (thalaiyanai), and firm cylindrical side bolsters (urulai thalaiyanai, thindu) that households hand down for decades, renowned for non-sagging elasticity that springs back after sun-airing, zero heat retention through the night, and orthopaedic spinal alignment for the sleeper's back and neck.",
        "summary_ta": "இலவம் பஞ்சு மரபின் படுக்கைப் பொருட்கள்: கைமுறையாக அடித்துச் செய்த கனமான உடல்வாகுக்கேற்ற மெத்தைகள், கழுத்தைத் தாங்கும் மென்மையான தலையணைகள், உறுதியான உருளைத் தலையணைகள்; பல தலைமுறை நீடிக்கும் இவை வெயிலில் காயவைத்தால் மீண்டும் பொங்கும் தொய்வில்லா மீள்தன்மை, இரவு முழுவதும் வெப்பம் தேங்காமை, முதுகுத்தண்டை நேராகத் தாங்கும் எலும்பியல் சமநிலை ஆகியவற்றுக்குப் புகழ்பெற்றவை.",
        "sources": [
            "Khadi and Village Industries Commission, Mattress and Pillow Making Manual",
            "Madras Presidency Handicrafts Survey (1909)",
            "Oral Testimony of Rajapalayam Mattress Retailers"
        ],
        "content": "# Hand-Beaten Ilavam Panju Mattresses & Cylindrical Bolsters\n\nThe **ilavam panju metthai** is a household heirloom in Tamil homes, often part of a bride's trousseau (*seer varisai*).\n\n### 1. The Mattress (*மெத்தை*)\n- A full mattress is **heavy and thick**, tufted in a grid, firm under the hips yet yielding at the shoulders. Its **non-sagging elasticity** comes from the springy hollow kapok fibre; when the mattress flattens, a day of **sun-airing** and light beating restores its loft.\n- It **does not retain heat**, so sleepers stay cool through humid Tamil summer nights.\n\n### 2. Head Pillows (*தலையணை*)\n- Rectangular **thalaiyanai** pillows are softer, filled with looser floss, and cradle the neck to keep the cervical spine level.\n\n### 3. Cylindrical Bolsters (*உருளைத் தலையணை*)\n- Long, densely packed round **urulai thalaiyanai** (side bolsters, *thindu*) are hugged or placed beside the body and under the knees. They keep the spine aligned when sleeping on the side and are a fixture of the traditional Tamil bed and swing (*oonjal*).\n\n### 4. Orthopaedic Value\n- Even support and gentle firmness give **spinal alignment** that synthetic foam, which sinks and heats, cannot match.\n"
    },
    {
        "slug": "artifact-perforated-seed-separation-sieves-and-bamboo-fluffing-bows",
        "file": "artifact-perforated-seed-separation-sieves-and-bamboo-fluffing-bows.md",
        "category": "artifact",
        "name_en": "Perforated Seed-Separation Sieves & Bamboo Fluffing Bows",
        "name_ta": "துளையிடப்பட்ட விதை நீக்கல் சல்லடைகள் மற்றும் மூங்கில் வில்லடிக் கருவிகள்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "The ilavam panju artisan's toolkit: round wooden-rimmed wire-mesh sieves (salladai) whose perforations let kapok seeds fall through, the gut-stringed flexible bamboo fluffing bow (panju vil) about two metres long which is struck with a dumbbell-shaped wooden mallet (kottai) to vibrate the string and aerate the fibres, and long curved steel needle bodkins (koni oosi) used to pass twine through the full mattress thickness for deep tufting.",
        "summary_ta": "இலவம் பஞ்சுக் கைவினைஞரின் கருவிகள்: விதைகள் கீழே விழும்படி துளையிட்ட மர விளிம்புடைய வட்டக் கம்பிவலைச் சல்லடைகள், விலங்குக் குடல் நாண் பூட்டிய இரண்டு மீட்டர் நீள வளையும் மூங்கில் பஞ்சு வில், அதன் நாணை அதிரவைத்துப் பஞ்சைப் பொங்கச் செய்யும் மரச் சுத்தியல் (கொட்டை), மெத்தையின் முழுக் கனத்தையும் ஊடுருவி முடிச்சுப் போடும் நீண்ட வளைந்த கோணி ஊசிகள்.",
        "sources": [
            "Madras Presidency Handicrafts Survey (1909)",
            "Khadi and Village Industries Commission, Tools of the Village Carder",
            "Oral Testimony of Rajapalayam Panju Vil Craftsmen"
        ],
        "content": "# Perforated Seed-Separation Sieves & Bamboo Fluffing Bows\n\nThe ilavam panju trade relies on a handful of simple, long-lived hand tools.\n\n### 1. Seed-Separation Sieves (*சல்லடை*)\n- Round sieves with a **wooden or cane rim** and a **wire-mesh** bed, the mesh sized so the small black kapok seeds drop through while the floss stays on top. Older sieves used **perforated tin sheet** or woven cane.\n\n### 2. The Bamboo Fluffing Bow (*பஞ்சு வில்*)\n- A long **flexible bamboo** stave, roughly two metres, bent by a single **gut string** (*narambu nan*) made of twisted animal intestine. The bow is slung from the ceiling or held at the hip.\n- The carder strikes the string with a **dumbbell-shaped wooden mallet** (*kottai*); the twanging string, dipped into the heap, throws fibres apart and **aerates** them. The characteristic *tung-tung* rhythm announced the travelling **panju adikkiravar** in every Tamil street.\n\n### 3. Tufting Needles (*கோணி ஊசி*)\n- Long **curved steel bodkins**, some thirty centimetres, with a large eye for thick twine, push straight through a stuffed mattress for **deep tufting**.\n"
    },
    {
        "slug": "concept-hollow-lumen-cellulose-microstructure-and-hydrophobic-buoyancy",
        "file": "concept-hollow-lumen-cellulose-microstructure-and-hydrophobic-buoyancy.md",
        "category": "concept",
        "name_en": "Hollow-Lumen Cellulose Microstructure & Hydrophobic Buoyancy",
        "name_ta": "வெற்றுக் குழல் செலுலோஸ் நுண்ணமைப்பியல் மற்றும் நீர் ஒட்டா மிதப்புத் தன்மை",
        "era": "Ancient to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "science",
        "summary_en": "Physical and structural chemistry of kapok and silk-cotton fibres: each fibre is a single-celled hollow tube with a thin cellulose-lignin wall enclosing a lumen that holds 80-90 percent air by volume, a waxy cutin coating on the surface imparts total water repellency (hydrophobicity) and oil sorption, giving ultra-low bulk density (about 0.3 g/cm3 fibre density) and exceptional buoyant floatation able to support many times its own weight in water, exceeding that of cork, which is why kapok filled life jackets and buoys.",
        "summary_ta": "இலவம் பஞ்சு நாரின் இயற்பியல், வேதியியல்: ஒவ்வொரு நாரும் மெல்லிய செலுலோஸ்-லிக்னின் சுவருடைய ஒற்றைச் செல் வெற்றுக் குழாய்; அதன் உட்குழலில் 80-90 சதவீதம் காற்று நிறைந்துள்ளது; மேற்பரப்பில் உள்ள மெழுகுப் பூச்சு (கியூட்டின்) நீரை முழுதும் விலக்கி எண்ணெயை உறிஞ்சுகிறது; இதனால் மிகக் குறைந்த அடர்த்தியும், தன் எடையைப் போல் பல மடங்கு தாங்கி நீரில் மிதக்கும் தக்கையை விஞ்சும் மிதப்புத் திறனும் உண்டு.",
        "sources": [
            "Lim, T.-T. and Huang, X., Evaluation of Kapok as a Natural Hollow Hydrophobic-Oleophilic Fibrous Sorbent (Chemosphere, 2007)",
            "Textile Research Journal, Structure and Properties of Kapok Fibre",
            "Central Institute for Research on Cotton Technology, Fibre Reports"
        ],
        "content": "# Hollow-Lumen Cellulose Microstructure & Hydrophobic Buoyancy\n\nWhy is ilavam panju so light, springy and cool? The answer lies in the microscopic structure of the fibre.\n\n### 1. Single-Celled Hollow Tube (*வெற்றுக் குழல்*)\n- Each kapok fibre is one **single plant cell**, 10-30 mm long and about 20 micrometres wide, grown from the inner wall of the pod. Its **cellulose and lignin** wall is only 1-2 micrometres thick and surrounds a large central **lumen**.\n- The lumen is **80-90 percent air by volume**, so the fibre is among the lightest natural fibres known, with ultra-low **bulk density**.\n\n### 2. Waxy Cutin Coating (*மெழுகுப் பூச்சு*)\n- The outer surface is sheathed in **plant wax (cutin)**. Water beads up and rolls off: the fibre is strongly **hydrophobic** yet **oleophilic**, soaking up oil, and it resists rotting and mildew.\n\n### 3. Buoyancy Exceeding Cork (*மிதப்புத் தன்மை*)\n- Trapped air and water repellency give **exceptional floatation**: kapok can support many times its weight in water and its buoyancy **exceeds that of cork**. Before synthetics it filled **life jackets, lifebuoys and ship fenders**.\n\n### 4. Consequences for Bedding\n- The springy air-filled tubes give resilience, insulation without stuffiness, and quick drying.\n"
    },
    {
        "slug": "concept-siddha-somnology-thermal-dissipation-and-pitta-cooling-sleep-therapeutics",
        "file": "concept-siddha-somnology-thermal-dissipation-and-pitta-cooling-sleep-therapeutics.md",
        "category": "concept",
        "name_en": "Siddha Somnology, Thermal Dissipation & Pitta-Cooling Sleep Therapeutics",
        "name_ta": "சித்த மருத்துவ தூக்கவியல், வெப்ப விரவல் மற்றும் பித்தக் குளிர்ச்சி உறக்க மருத்துவம்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "science",
        "summary_en": "Medical physiology of natural bedding according to Siddha canons of sleep (urakkam): an ilavam panju bed does not trap metabolic body heat the way synthetic polyurethane foam, coir-rubber or wool does, but passively dissipates caloric heat and sweat vapour through its airy fibre loft, cools the aggravated pitta dosha (azhal, body heat humour), prevents heat boils, prickly heat skin rashes and night sweats, relieves insomnia (urakkaminmai), lowers core temperature at sleep onset in line with circadian thermoregulation, and supports deep restorative sleep.",
        "summary_ta": "சித்த மருத்துவ உறக்க நெறிப்படி இயற்கைப் படுக்கையின் உடலியல்: செயற்கை நுரை, கம்பளி போல் உடல் வெப்பத்தைத் தேக்காமல் இலவம் பஞ்சு படுக்கை காற்றோட்டமுள்ள நார்களின் வழியே வெப்பத்தையும் வியர்வையையும் இயல்பாக வெளியேற்றி, மிகுந்த பித்தத்தை (அழல்) தணித்து, வேர்க்குரு, வெப்பக் கொப்புளம், தோல் தடிப்பு, இரவு வியர்வை, உறக்கமின்மை ஆகியவற்றைத் தடுத்து, ஆழ்ந்த புத்துணர்வு தரும் உறக்கத்திற்கு உதவுகிறது.",
        "sources": [
            "Pathartha Guna Chintamani (Siddha Materia Medica)",
            "Department of AYUSH, Siddha Daily and Seasonal Regimen (Naal Ozhukkam)",
            "Okamoto-Mizuno, K. and Mizuno, K., Effects of Thermal Environment on Sleep (Journal of Physiological Anthropology, 2012)"
        ],
        "content": "# Siddha Somnology, Thermal Dissipation & Pitta-Cooling Sleep Therapeutics\n\nSiddha medicine treats **urakkam** (உறக்கம், sleep) as one of the pillars of health and regards the bed itself as therapy.\n\n### 1. Heat-Trapping vs Heat-Dissipating Beds\n- Synthetic **polyurethane foam**, rubberised coir and **wool** hold **metabolic body heat** against the skin. Ilavam panju does not: its open loft of hollow fibres lets **caloric heat and sweat vapour** escape, a passive **thermal dissipation**.\n\n### 2. Cooling the Pitta Dosha (*பித்தம் தணித்தல்*)\n- In Siddha physiology excess **pitta** (*azhal*, fire humour) in the hot Tamil climate causes burning eyes, irritability and broken sleep. Silk-cotton is classed as **cooling** (*kulirchi*), and sleeping on it **pacifies pitta**.\n\n### 3. Skin and Sleep Disorders\n- A cool, dry bed prevents **prickly heat (verkkuru)**, heat boils, **skin rashes** and night sweats, and is prescribed for **insomnia** (*urakkaminmai*).\n\n### 4. Modern Somnology\n- Sleep science confirms that falling **core body temperature** triggers sleep onset and that warm, humid bedding fragments deep sleep. A heat-shedding mattress supports this **circadian thermoregulation** and **restorative sleep**.\n"
    },
    {
        "slug": "concept-western-ghats-rainshadow-agroforestry-and-bombax-ceiba-ecology",
        "file": "concept-western-ghats-rainshadow-agroforestry-and-bombax-ceiba-ecology.md",
        "category": "concept",
        "name_en": "Western Ghats Rainshadow Agroforestry & Bombax Ceiba Ecology",
        "name_ta": "மேற்குத் தொடர்ச்சி மலை மழைமறைவு வேளாண் காடுகள் மற்றும் இலவ மரச் சூழலியல்",
        "era": "Sangam Era to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Forest and dryland agro-ecology along the eastern rain-shadow slopes of the Western Ghats: the deciduous red-flowering Bombax ceiba (ilavu) of the dry deciduous forests and cultivated Ceiba pentandra kapok planted on field bunds and in mango-coconut agroforestry thrive in semi-arid red loam soils, shed leaves in the dry season and blaze with crimson flowers in January-March, show strong drought tolerance and carbon sequestration, and their nectar-rich blooms support massive populations of nectar-feeding and migratory pollinator birds such as mynas, bulbuls, sunbirds and rosy starlings, as well as bats and bees.",
        "summary_ta": "மேற்குத் தொடர்ச்சி மலையின் கிழக்கு மழைமறைவுச் சரிவுகளின் காடு மற்றும் மானாவாரிச் சூழலியல்: இலையுதிர் உலர் காடுகளின் செந்நிறப் பூக்கும் இலவ மரமும், வரப்புகளிலும் மா-தென்னை வேளாண் காடுகளிலும் வளர்க்கப்படும் வெள்ளை இலவ மரமும் வறண்ட செம்மண்ணில் செழித்து, வறட்சி தாங்கி, கரிமத்தைச் சேமித்து, தை-பங்குனி மாதங்களில் பூக்கும் தேன் நிறைந்த செம்மலர்களால் மைனா, புல்புல், தேன்சிட்டு, ரோசா மைனா போன்ற வலசைப் பறவைகள், வௌவால்கள், தேனீக்களுக்கு உணவளிக்கின்றன.",
        "sources": [
            "Champion, H. G. and Seth, S. K., A Revised Survey of the Forest Types of India (1968)",
            "Tamil Nadu Forest Department, Silviculture of Bombax ceiba and Ceiba pentandra",
            "Bombay Natural History Society, Bird Visitors to Flowering Bombax"
        ],
        "content": "# Western Ghats Rainshadow Agroforestry & Bombax Ceiba Ecology\n\nThe ilavam panju trade depends on a particular landscape: the dry **eastern foothills of the Western Ghats** in Virudhunagar, Tenkasi and Madurai districts.\n\n### 1. The Rain-Shadow Belt (*மழைமறைவுப் பகுதி*)\n- The southwest monsoon drenches the western Kerala slopes, but the eastern side lies in **rain shadow**, receiving mostly the weaker northeast monsoon. Here **semi-arid red loam** soils carry dry deciduous scrub forest.\n\n### 2. Two Silk-Cotton Trees (*இலவ மரங்கள்*)\n- The native **Bombax ceiba** (*ilavu*) is a tall buttressed deciduous tree that drops its leaves in winter and bursts into **crimson flowers** in January-March before the pods form.\n- The introduced white kapok **Ceiba pentandra** is planted on **field bunds**, around wells and in mango and coconut **agroforestry** plots, where it gives a cash crop of floss with no irrigation.\n\n### 3. Resilience and Carbon\n- Both are strongly **drought tolerant**, fast growing and long lived, providing **carbon sequestration** and shade on degraded dry land.\n\n### 4. Pollinator Bird Feasts (*பறவைகளின் விருந்து*)\n- Leafless trees laden with nectar-filled cups draw **massive flocks** of mynas, bulbuls, sunbirds, crows, parakeets and **migratory rosy starlings**, along with fruit bats and bees: a key dry-season food source.\n"
    },
    {
        "slug": "institution-rajapalayam-traditional-ilavam-panju-artisans-guilds",
        "file": "institution-rajapalayam-traditional-ilavam-panju-artisans-guilds.md",
        "category": "institution",
        "name_en": "Rajapalayam Traditional Ilavam Panju Artisans Guilds",
        "name_ta": "ராஜபாளையம் பாரம்பரிய இலவம் பஞ்சு கைவினைஞர் கூட்டமைப்புகள்",
        "era": "Modern Era",
        "year_start": 1920,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "The institutions of the Rajapalayam silk-cotton bedding trade: industrial clusters of kapok and cotton ginners, mattress carders (panju adippavar), master tufters and stitchers, wholesale floss traders, and retail cottage trade associations of family mattress shops centred around Rajapalayam, Srivilliputhur and Virudhunagar, which since the 1920s have supplied genuine organic ilavam panju mattresses, pillows and bolsters across Tamil Nadu and Kerala and campaign against adulteration of kapok with cheap cotton waste and polyester fibre.",
        "summary_ta": "ராஜபாளையம் இலவம் பஞ்சுப் படுக்கைத் தொழிலின் அமைப்புகள்: இலவம் மற்றும் பருத்திப் பஞ்சு அரவை ஆலைகள், பஞ்சு அடிப்பவர்கள், மெத்தை முடிச்சுத் தையல் வல்லுநர்கள், மொத்தப் பஞ்சு வணிகர்கள், குடும்ப மெத்தைக் கடைகளின் வணிகச் சங்கங்கள் ஆகியன ராஜபாளையம், ஸ்ரீவில்லிபுத்தூர், விருதுநகர் பகுதிகளில் 1920களிலிருந்து இயங்கி, தமிழ்நாடு முழுவதும் உண்மையான இயற்கை இலவம் பஞ்சு மெத்தைகளை வழங்கி, பருத்திக் கழிவு, பாலியெஸ்டர் கலப்படத்தை எதிர்க்கின்றன.",
        "sources": [
            "Virudhunagar District Industries Centre, Kapok and Mattress Cluster Profile",
            "Rajapalayam Ilavam Panju Mattress Traders Association Records",
            "The Hindu, Reports on Rajapalayam Kapok Mattress Industry"
        ],
        "content": "# Rajapalayam Traditional Ilavam Panju Artisans Guilds\n\nRajapalayam's name has become a byword for genuine **ilavam panju metthai**, thanks to a dense web of workshops and associations.\n\n### 1. Ginners and Floss Traders\n- From the **1920s**, alongside the town's large **cotton ginning and spinning mills**, small kapok-processing units and **wholesale floss traders** bought pods from Western Ghats foothill farmers and processed the floss.\n\n### 2. Carders, Tufters and Stitchers\n- Hereditary **panju adippavar** (carders) fluff the floss with bow or machine; **master tufters** and tailors stuff, stitch and knot the mattresses. Skills pass from father to son in family units.\n\n### 3. Retail Cottage Trade Associations\n- Rows of family-run **mattress shops** along the Madurai-Tenkasi highway at Rajapalayam, Srivilliputhur and **Virudhunagar** sell direct to buyers. Their **traders associations** fix fair prices, guard the Rajapalayam name and campaign against **adulteration** of kapok with cotton waste or polyester.\n\n### 4. Reach\n- Lorry and rail consignments carry Rajapalayam bedding to every district of **Tamil Nadu** and to Kerala.\n"
    },
    {
        "slug": "place-rajapalayam-ancient-western-ghats-ilavam-panju-haven",
        "file": "place-rajapalayam-ancient-western-ghats-ilavam-panju-haven.md",
        "category": "place",
        "name_en": "Rajapalayam: Ancient Western Ghats Ilavam Panju & Agro-Processing Haven",
        "name_ta": "ராஜபாளையம் - பண்டைய மேற்குத் தொடர்ச்சி மலை இலவம் பஞ்சு மற்றும் வேளாண் பதனத் தளம்",
        "era": "Medieval to Modern Era",
        "year_start": 1500,
        "year_end": 2026,
        "thinai": "mullai",
        "summary_en": "Rajapalayam (lat 9.4500, lng 77.5500), a historic textile and agrarian town situated at the foothills of the Western Ghats in Virudhunagar district, southern Tamil Nadu, founded by Telugu Raju settlers under the Nayaks, fed by streams and tanks from the Ayyanar falls and Sanjeevi hills, famed for its fertile red soils, mango orchards, cotton ginning and spinning mills, the Rajapalayam hound breed, and the artisanal ilavam panju natural kapok mattress craft.",
        "summary_ta": "ராஜபாளையம் (அட்சரேகை 9.4500, தீர்க்கரேகை 77.5500), தென் தமிழக விருதுநகர் மாவட்டத்தில் மேற்குத் தொடர்ச்சி மலை அடிவாரத்தில் அமைந்த வரலாற்றுச் சிறப்புமிக்க நெசவு மற்றும் வேளாண் நகரம்; நாயக்கர் காலத்தில் ராஜு குடியேற்றத்தால் உருவானது; அய்யனார் அருவி நீரால் வளம் பெறும் செம்மண், மாந்தோப்புகள், பருத்தி அரவை நூற்பாலைகள், ராஜபாளையம் நாய் இனம், கைவினை இலவம் பஞ்சு மெத்தைத் தொழில் ஆகியவற்றுக்குப் புகழ்பெற்றது.",
        "sources": [
            "Madura District Gazetteer (Francis, 1906)",
            "Virudhunagar District Statistical Handbook",
            "Virudhunagar District Industries Centre, Kapok and Mattress Cluster Profile"
        ],
        "content": "# Rajapalayam: Ancient Western Ghats Ilavam Panju & Agro-Processing Haven\n\n**Rajapalayam** (ராஜபாளையம், `lat 9.4500, lng 77.5500`) lies in **Virudhunagar district** of southern Tamil Nadu, right at the **foothills of the Western Ghats**.\n\n### 1. Origins\n- The town grew in the **Nayak** period around settlements of Telugu-speaking **Raju** agriculturists, who brought land under the plough with tanks fed by hill streams such as the **Ayyanar falls**.\n\n### 2. Red Soils and Orchards\n- Fertile **red soils** support cotton, millets, the famed Rajapalayam **mango orchards** and kapok trees along field bunds. The town also gave its name to the white **Rajapalayam hound**.\n\n### 3. Textile and Agro-Processing Hub\n- In the twentieth century Rajapalayam became a centre of **cotton ginning and spinning mills**, surgical cotton and bandage units, and agro-processing.\n\n### 4. Home of Ilavam Panju Bedding\n- Above all, it is known across Tamil Nadu for **artisanal ilavam panju mattresses, pillows and bolsters**, made from floss gathered in the surrounding foothills.\n"
    },
    {
        "slug": "text-siddha-maruthuvam-and-classical-tamil-canons-on-ilavam-panju-sleep",
        "file": "text-siddha-maruthuvam-and-classical-tamil-canons-on-ilavam-panju-sleep.md",
        "category": "text",
        "name_en": "Siddha Maruthuvam & Classical Tamil Canons on Ilavam Panju Sleep",
        "name_ta": "சித்த மருத்துவம் மற்றும் செவ்வியல் தமிழ் நூல்களில் இலவம் பஞ்சு உறக்க விதிகள்",
        "era": "Sangam Era to Medieval Era",
        "year_start": -300,
        "year_end": 1600,
        "thinai": "texts",
        "summary_en": "Literary and medical records of silk-cotton sleep: classical Siddha medical aphorisms and the folk health maxim 'இலவம் பஞ்சில் உறங்கு' (Sleep on ilavam panju) prescribing silk-cotton beds for bodily cooling, longevity and mental equilibrium, Siddha materia medica verses on the cooling virtues of the ilavu tree, alongside Sangam poetic verses that compare soft white spring clouds and grey hair to scattered ilavam fibres and describe the flaming red ilavam blossoms of the dry season.",
        "summary_ta": "இலவம் பஞ்சு உறக்கம் பற்றிய இலக்கிய, மருத்துவச் சான்றுகள்: 'இலவம் பஞ்சில் உறங்கு' என்ற பழமொழியும் சித்த மருத்துவ நெறிகளும் உடல் குளிர்ச்சி, நீண்ட ஆயுள், மனச் சமநிலைக்கு இலவம் பஞ்சு படுக்கையைப் பரிந்துரைக்கின்றன; சித்த மருந்தியல் பாடல்கள் இலவ மரத்தின் குளிர்ச்சிப் பண்பைக் கூறுகின்றன; சங்கப் பாடல்கள் மென்மையான வெண்மேகங்களையும் நரைமுடியையும் சிதறிய இலவம் பஞ்சுக்கு ஒப்பிட்டு, வேனிற்கால இலவின் செந்தீப் பூக்களை வருணிக்கின்றன.",
        "sources": [
            "Pathartha Guna Chintamani (Siddha Materia Medica)",
            "Akananuru and Kuruntokai (Sangam Anthologies)",
            "Tamil Health Proverbs (Pazhamozhi) Collections"
        ],
        "content": "# Siddha Maruthuvam & Classical Tamil Canons on Ilavam Panju Sleep\n\nThe cooling silk-cotton bed has a long life in Tamil words, from Sangam poetry to Siddha prescriptions.\n\n### 1. The Health Maxim (*இலவம் பஞ்சில் உறங்கு*)\n- A widely quoted Tamil health rule, often coupled with lines such as *vendhayam thinnu* and *vennir kudi*, says simply **'Sleep on ilavam panju'**. It belongs to a family of Siddha-derived daily-regimen (*naal ozhukkam*) maxims on diet, bathing and rest.\n\n### 2. Siddha Prescriptions (*சித்த மருத்துவம்*)\n- Siddha texts and materia medica class the **ilavu** tree, its gum (*mocharasam*) and its floss as **cooling**. Beds of silk-cotton are prescribed for **bodily cooling**, to keep heat diseases away, for **longevity** and for **mental equilibrium** and calm sleep.\n\n### 3. Sangam Imagery (*சங்க இலக்கியம்*)\n- Sangam poets of the **Akananuru** and **Kuruntokai** describe the leafless **ilavam** tree ablaze with **red flowers** in the hot season on the dry tracts, and liken drifting **soft spring clouds**, foam and white hair to **scattered ilavam fibres** floating on the wind.\n"
    }
]

EDGES = [
    [
        "technology-ilavam-panju-pod-harvesting-sun-drying-and-manual-seed-separation",
        "supplies",
        "technology-cotton-casing-fluffing-and-quilted-herbal-mattress-fabrication",
        "material_culture",
        "Medieval to Modern Era",
        "Sun-dried, seed-free silk-cotton floss is bow-fluffed and stuffed into twill casings",
        "Craft Observation"
    ],
    [
        "technology-ilavam-panju-pod-harvesting-sun-drying-and-manual-seed-separation",
        "uses_tool",
        "artifact-perforated-seed-separation-sieves-and-bamboo-fluffing-bows",
        "material_culture",
        "Classical to Modern Era",
        "Oily black kapok seeds are shaken and beaten out through wire-mesh salladai sieves",
        "Craft Observation"
    ],
    [
        "technology-cotton-casing-fluffing-and-quilted-herbal-mattress-fabrication",
        "uses_tool",
        "artifact-perforated-seed-separation-sieves-and-bamboo-fluffing-bows",
        "material_culture",
        "Medieval to Modern Era",
        "Villadithal uses the gut-stringed bamboo panju vil and curved tufting bodkins",
        "Craft Observation"
    ],
    [
        "technology-cotton-casing-fluffing-and-quilted-herbal-mattress-fabrication",
        "produces",
        "artifact-hand-beaten-ilavam-panju-mattresses-and-cylindrical-bolsters",
        "material_culture",
        "Medieval to Modern Era",
        "Fluffed, herb-blended and tufted casings become metthai, thalaiyanai and bolsters",
        "Craft Observation"
    ],
    [
        "artifact-hand-beaten-ilavam-panju-mattresses-and-cylindrical-bolsters",
        "applies_concept",
        "concept-hollow-lumen-cellulose-microstructure-and-hydrophobic-buoyancy",
        "material_culture",
        "Medieval to Modern Era",
        "Air-filled hollow kapok fibres give the mattresses non-sagging springy elasticity",
        "Fibre Science Analysis"
    ],
    [
        "artifact-hand-beaten-ilavam-panju-mattresses-and-cylindrical-bolsters",
        "applies_concept",
        "concept-siddha-somnology-thermal-dissipation-and-pitta-cooling-sleep-therapeutics",
        "material_culture",
        "Medieval to Modern Era",
        "Heat-dissipating silk-cotton beds cool pitta and support restorative sleep",
        "Siddha Medical Analysis"
    ],
    [
        "concept-western-ghats-rainshadow-agroforestry-and-bombax-ceiba-ecology",
        "supplies",
        "technology-ilavam-panju-pod-harvesting-sun-drying-and-manual-seed-separation",
        "material_culture",
        "Sangam Era to Modern Era",
        "Rain-shadow Bombax ceiba and bund-planted Ceiba pentandra yield the harvested pods",
        "Silvicultural Survey"
    ],
    [
        "institution-rajapalayam-traditional-ilavam-panju-artisans-guilds",
        "produces",
        "artifact-hand-beaten-ilavam-panju-mattresses-and-cylindrical-bolsters",
        "material_culture",
        "Modern Era",
        "Rajapalayam carders, tufters and family shops make and sell ilavam panju bedding",
        "Trade Association Records"
    ],
    [
        "institution-rajapalayam-traditional-ilavam-panju-artisans-guilds",
        "located_in",
        "place-rajapalayam-ancient-western-ghats-ilavam-panju-haven",
        "material_culture",
        "Modern Era",
        "Ginners and mattress workshops cluster in Rajapalayam beside its cotton mills",
        "Field Survey"
    ],
    [
        "text-siddha-maruthuvam-and-classical-tamil-canons-on-ilavam-panju-sleep",
        "documents",
        "concept-siddha-somnology-thermal-dissipation-and-pitta-cooling-sleep-therapeutics",
        "material_culture",
        "Sangam Era to Medieval Era",
        "Siddha maxims prescribe sleeping on ilavam panju for cooling, longevity and calm",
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
