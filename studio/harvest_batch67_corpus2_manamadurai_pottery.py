#!/usr/bin/env python3
"""
Harvester: Batch 67 Corpus 2 - Manamadurai Black Pottery, Vaigai Clay Terroir & Acoustic Ghatam Craft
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
        "slug": "technology-vaigai-alluvial-clay-levigation-mineral-tempering-and-wheel-throwing",
        "file": "technology-vaigai-alluvial-clay-levigation-mineral-tempering-and-wheel-throwing.md",
        "category": "technology",
        "name_en": "Vaigai Alluvial Clay Levigation, Mineral Tempering & Wheel-Throwing Technology",
        "name_ta": "வைகை வண்டல் களிமண் வண்டலாக்கல், கனிமக் கலவை மற்றும் சக்கர வனப்புத் தொழில்நுட்பம்",
        "era": "Iron Age to Modern Era",
        "year_start": -1000,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Manamadurai potters' clay-body preparation and forming: digging sedimentary clays from ancient Vaigai river floodplain beds, levigating the slurry through a cascade of settling pits so grit, pebbles and roots sink and only the fine suspended clay is decanted, compounding the aged clay with fine quartz sand, lead-free iron-rich silt and sieved cattle-dung temper for elasticity and green strength, wedging it by foot, and throwing on the heavy flywheel potter's wheel (chakkaram) spun with a stick, with the potter's fingers controlling a precise taper of wall thickness from base to rim.",
        "summary_ta": "மானாமதுரைக் குயவர்களின் களிமண் தயாரிப்பு: பழைய வைகை ஆற்று வெள்ளச்சமவெளிப் படுகைகளிலிருந்து வண்டல் களிமண்ணைத் தோண்டி, தொடர் தெளிகுழிகளில் கரைத்து வண்டலாக்கி மணல், கூழாங்கல், வேர்களை அடியில் படியவிட்டு நுண்களிமண்ணை மட்டும் வடித்தெடுத்தல்; நுண் குவார்ட்ஸ் மணல், ஈயமற்ற இரும்புச்சத்து மிக்க வண்டல், சலித்த மாட்டுச் சாணம் ஆகியவற்றைக் கலந்து மீள்தன்மை அளித்தல்; காலால் மிதித்துப் பிசைந்து, கம்பால் சுழற்றும் கனமான சக்கரத்தில் வனைந்து அடியிலிருந்து விளிம்பு வரை சுவர் தடிமனைத் துல்லியமாகக் குறைத்தல்.",
        "sources": [
            "Saraswati, B. & Behura, N. K., Pottery Techniques in Peasant India (1966)",
            "Tamil Nadu State Department of Archaeology, Keezhadi Excavation Reports",
            "Field Ethnography of Manamadurai Kuyavar Workshops"
        ],
        "content": "# Vaigai Alluvial Clay Levigation, Mineral Tempering & Wheel-Throwing Technology\n\nThe fame of Manamadurai ware begins in the ground: the **old floodplain beds of the Vaigai** hold fine, plastic sedimentary clay laid down over millennia.\n\n### 1. Sourcing Floodplain Clay (*மண் எடுத்தல்*)\n- In the dry season, potters dig clay from tank beds and abandoned Vaigai channels, choosing the dark, sticky layer below the sandy topsoil. The clay is carried home in baskets and left to **weather and slake** in the sun and rain.\n\n### 2. Levigation in Settling Pits (*வண்டலாக்கல்*)\n- The clay is stirred into water in the first pit; coarse **grit, pebbles and roots sink**. The muddy suspension is ladled or channelled into a second and third pit, where finer and finer silt settles. Only the **creamy fine clay** that remains suspended is decanted and allowed to thicken.\n\n### 3. Mineral and Organic Tempering (*கலவை*)\n- The levigated clay is compounded with **fine quartz sand** (reduces shrinkage), **lead-free iron-rich silt** (gives the red-to-black firing colour) and **sieved cattle dung** (fibre for elasticity and green strength). It is trodden by foot and wedged by hand until air-free.\n\n### 4. Throwing on the Chakkaram (*சக்கரம்*)\n- The **chakkaram** is a heavy flywheel wheel, spun with a stick in a socket and running for minutes on its own momentum. The potter centres the clay, opens it and lifts the wall, his fingers controlling a **precise wall-tapering**: thick at the base, thinning steadily to the rim.\n"
    },
    {
        "slug": "technology-reducing-atmosphere-clamp-kiln-firing-and-carbonaceous-black-smudging",
        "file": "technology-reducing-atmosphere-clamp-kiln-firing-and-carbonaceous-black-smudging.md",
        "category": "technology",
        "name_en": "Reducing-Atmosphere Clamp-Kiln Firing & Carbonaceous Black-Smudging Technology",
        "name_ta": "ஒடுக்கச் சூழல் சூளை சுடுதல் மற்றும் கரிமக் கறுப்புப் புகை மூட்டத் தொழில்நுட்பம்",
        "era": "Iron Age to Modern Era",
        "year_start": -1000,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Firing technology behind Manamadurai's lustrous black pottery: stacking sun-dried greenware in a semi-subterranean clamp kiln (chulai), insulating the stack with broken sherds and a mud daub skin, firing with tamarind wood fuel up to 900-1000°C, and at peak temperature hermetically sealing every vent with paddy husk and saw dust so the kiln is starved of oxygen; the smouldering reducing smoke converts red iron oxide (Fe2O3) to black wüstite and magnetite (FeO / Fe3O4) and infuses elemental carbon into the pores, giving a mirror-like black lustre.",
        "summary_ta": "மானாமதுரைப் பளபளப்பான கறுப்பு மண்பாண்டத்தின் சுடுதொழில்நுட்பம்: வெயிலில் உலர்ந்த பச்சைப் பானைகளை அரைநிலத்தடிச் சூளையில் அடுக்கி, உடைந்த ஓடுகளாலும் மண் பூச்சாலும் மூடி, புளியமர விறகால் 900-1000°C வரை சுட்டு, உச்ச வெப்பத்தில் நெல் உமி, மரத்தூள் கொண்டு எல்லாத் துளைகளையும் இறுக அடைத்து உயிர்வளி இல்லாமல் செய்தல்; புகையும் ஒடுக்கச் சூழல் சிவப்பு இரும்பு ஆக்சைடை (Fe2O3) கறுப்பு வூஸ்டைட், மேக்னடைட் (FeO / Fe3O4) ஆக மாற்றி, கரிமத்தைத் துளைகளில் நிரப்பி, கண்ணாடி போன்ற கறுப்புப் பளபளப்பைத் தருகிறது.",
        "sources": [
            "Rye, O. S., Pottery Technology: Principles and Reconstruction (1981)",
            "Rice, P. M., Pottery Analysis: A Sourcebook (1987)",
            "Field Ethnography of Manamadurai Chulai Kiln Yards"
        ],
        "content": "# Reducing-Atmosphere Clamp-Kiln Firing & Carbonaceous Black-Smudging Technology\n\nManamadurai's black pots are not painted or glazed black. The colour is **made by the fire**, by choking the kiln at the hottest moment.\n\n### 1. The Chulai Clamp Kiln (*சூளை*)\n- A shallow **semi-subterranean pit** is lined with fuel. Sun-dried **greenware** is stacked mouth-down in tiers, gaps packed with **broken sherds**, and the whole mound skinned with a **mud daub** leaving a few draught vents.\n\n### 2. Oxidising Heat-Up\n- **Tamarind wood** (புளியமரம்), dense and slow-burning, is fed through the vents. Over several hours the stack climbs to **900-1000°C**; the pots glow red-orange and are fully oxidised, their iron as red **hematite (Fe2O3)**.\n\n### 3. Hermetic Sealing and Black-Smudging (*புகை மூட்டம்*)\n- At peak heat the potters throw **paddy husk and saw dust** over the mound and plaster every vent shut. Starved of oxygen, the fuel smoulders into a dense **CO-rich reducing smoke**.\n- Hematite is reduced to black **wüstite and magnetite (FeO / Fe3O4)**, and soot carbon is driven into the pores. After cooling sealed overnight, the pots emerge with a **mirror-like black lustre**.\n"
    },
    {
        "slug": "artifact-manamadurai-acoustic-ghatam-percussion-vessels-and-clay-mortars",
        "file": "artifact-manamadurai-acoustic-ghatam-percussion-vessels-and-clay-mortars.md",
        "category": "artifact",
        "name_en": "Manamadurai Acoustic Ghatam Percussion Vessels & Clay Mortars",
        "name_ta": "மானாமதுரை நாதக் கடம் இசைக்கருவிகள் மற்றும் களிமண் உரல்கள்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The world-renowned Manamadurai ghatam, the clay pot drum of Carnatic music: a narrow-mouthed spherical vessel thrown from ultra-dense Vaigai clay blended with brass and copper filings and iron powder, then meticulously beaten with a wooden mallet (thattukattai) against a stone anvil to a uniform, resonance-calibrated, bell-like wall thickness, so that it rings with a metallic timbre (naadam) pitched to the concert shruti; alongside, the same workshops turn heavy clay mortars and pestle bowls.",
        "summary_ta": "கர்நாடக இசையின் மண்பானை இசைக்கருவியான உலகப் புகழ்பெற்ற மானாமதுரைக் கடம்: பித்தளை, செம்புத் தூள், இரும்புத் தூள் கலந்த மிக அடர்த்தியான வைகைக் களிமண்ணில் வனைந்த குறுகிய வாயுடைய உருண்டைப் பானை, மரத் தட்டுக்கட்டையால் கல் அடைகல்லின் மேல் பொறுமையாகத் தட்டி ஒரே சீரான மணி போன்ற தடிமனுக்குக் கொண்டுவரப்பட்டு, கச்சேரிச் சுருதிக்கு ஏற்ற உலோக நாதம் ஒலிக்கும்; அதே பட்டறைகளில் கனமான களிமண் உரல்களும் செய்யப்படுகின்றன.",
        "sources": [
            "Sambamoorthy, P., A Dictionary of South Indian Music and Musicians (1952)",
            "Geographical Indications Registry, Manamadurai Pottery Application",
            "Vikku Vinayakram, Interviews on the Ghatam"
        ],
        "content": "# Manamadurai Acoustic Ghatam Percussion Vessels & Clay Mortars\n\nThe **ghatam** (கடம்) is the clay pot drum of the Carnatic concert, played on the lap with fingers, palms, wrists and nails. Concert musicians prize the **Manamadurai ghatam** above all others.\n\n### 1. Metal-Filled Clay Body\n- The clay is the densest levigated Vaigai clay, blended with **brass and copper filings** and **iron powder**. The metal raises density and stiffness and gives the pot a ringing, **metallic timbre** (*naadam*, நாதம்).\n\n### 2. Beating with the Thattukattai (*தட்டுக்கட்டை*)\n- After throwing, the leather-hard pot is beaten for days with a wooden **thattukattai** paddle against a round stone anvil held inside, compacting the wall to a **uniform, resonance-calibrated, bell-like thickness**.\n- The potter taps and listens, beating until the pot rings to the required **shruti** (pitch); a ghatam is ordered by its key.\n\n### 3. Clay Mortars and Pestle Bowls\n- The same dense, metal-filled body makes heavy **clay mortars** (*urals*) and grinding bowls that do not crack under pounding.\n"
    },
    {
        "slug": "artifact-black-and-red-ware-cooking-paanai-burnished-water-coolers-and-lids",
        "file": "artifact-black-and-red-ware-cooking-paanai-burnished-water-coolers-and-lids.md",
        "category": "artifact",
        "name_en": "Black-and-Red Ware Cooking Paanai, Burnished Water Coolers & Lids",
        "name_ta": "கருப்பு-சிவப்பு மண்பாண்ட சமையல் பானைகள், மெருகூட்டப்பட்ட கூசா மற்றும் மூடிகள்",
        "era": "Iron Age to Modern Era",
        "year_start": -1000,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Everyday utilitarian Manamadurai pottery: round-bottomed cooking paanai that withstand repeated thermal shock over a firewood hearth, porous earthenware water pitchers and spouted kooja coolers that chill drinking water by microporous evaporative cooling, fitted lids and wide-mouthed basins, their surfaces polished by rubbing with smooth river-stone pebbles to a burnished sheen, many in the two-tone black-and-red ware tradition.",
        "summary_ta": "அன்றாட மானாமதுரை மண்பாண்டங்கள்: விறகு அடுப்பில் மீண்டும் மீண்டும் வெப்ப அதிர்ச்சியைத் தாங்கும் உருண்ட அடிச் சமையல் பானைகள், நுண்துளை ஆவியாதல் மூலம் குடிநீரைக் குளிர்விக்கும் நுண்துளை மண் குடங்களும் மூக்குடைய கூசாக்களும், பொருந்தும் மூடிகள், அகன்ற வாய்த் தட்டுகள்; ஆற்றுக் கூழாங்கல்லால் தேய்த்து மெருகூட்டப்பட்டவை, பல கருப்பு-சிவப்பு மண்பாண்ட மரபில் இரு நிறமுடையவை.",
        "sources": [
            "Rice, P. M., Pottery Analysis: A Sourcebook (1987)",
            "Tamil Nadu State Department of Archaeology, Keezhadi Excavation Reports",
            "Field Ethnography of Manamadurai Kuyavar Workshops"
        ],
        "content": "# Black-and-Red Ware Cooking Paanai, Burnished Water Coolers & Lids\n\nBefore steel and aluminium, every Tamil kitchen ran on clay. Manamadurai still supplies it.\n\n### 1. Cooking Paanai (*பானை*)\n- Round-bottomed **cooking pots** for rice, kuzhambu and milk. The open, sand- and dung-tempered body lets cracks stop at pores, so the pot survives **thermal shock** from cold water poured into a hot pot over a firewood hearth.\n\n### 2. Kooja Water Coolers (*கூசா*)\n- Porous **water pitchers** (*kudam*) and the spouted, narrow-necked **kooja** cool water by **microporous evaporative cooling**: water seeps through the wall, evaporates from the outer surface and takes latent heat with it, keeping drinking water several degrees below air temperature.\n\n### 3. Lids, Basins and Pebble Burnishing\n- Fitted **lids** (*moodi*) and **wide-mouthed basins** complete the set. Leather-hard surfaces are rubbed with smooth **river-stone pebbles**, aligning clay platelets to a **burnished sheen**; inverted firing gives the classic **black-and-red ware** two-tone of black rim and red body.\n"
    },
    {
        "slug": "concept-pyrochemical-reduction-iron-oxide-phase-changes-and-carbon-deposition",
        "file": "concept-pyrochemical-reduction-iron-oxide-phase-changes-and-carbon-deposition.md",
        "category": "concept",
        "name_en": "Pyrochemical Reduction, Iron Oxide Phase Changes & Carbon Deposition",
        "name_ta": "வெப்பவேதியியல் ஒடுக்கம், இரும்பு ஆக்சைடு கட்ட மாற்றங்கள் மற்றும் கரிமப் படிவு",
        "era": "Iron Age to Modern Era",
        "year_start": -1000,
        "year_end": 2026,
        "thinai": "science",
        "summary_en": "The solid-state chemistry of the sealed reduction kiln: carbon monoxide in the oxygen-starved atmosphere reacts with hematite (3Fe2O3 + CO -> 2Fe3O4 + CO2; Fe3O4 + CO -> 3FeO + CO2), turning ferric iron to black ferrous phases, while pyrolytic cracking of the volatile hydrocarbons released by smouldering paddy husk deposits microcrystalline carbon particles that become locked within the partially vitrified clay matrix, so the black colour runs through the body and is permanent.",
        "summary_ta": "அடைத்த ஒடுக்கச் சூளையின் திடநிலை வேதியியல்: உயிர்வளியற்ற சூழலில் உள்ள கார்பன் மோனாக்சைடு ஹேமடைட்டுடன் வினைபுரிந்து (3Fe2O3 + CO -> 2Fe3O4 + CO2; Fe3O4 + CO -> 3FeO + CO2) பெர்ரிக் இரும்பைக் கறுப்பு பெர்ரஸ் கட்டங்களாக மாற்றுகிறது; புகையும் நெல் உமியின் ஆவியாகும் ஹைட்ரோகார்பன்கள் வெப்பச்சிதைவால் நுண்படிகக் கரிமத் துகள்களாகப் படிந்து பகுதி கண்ணாடியாக்கப்பட்ட களிமண் அணியில் சிக்கிக்கொள்வதால் கறுப்பு நிறம் நிலையானதாகிறது.",
        "sources": [
            "Tite, M. S., Ceramic Production, Provenance and Use (2008)",
            "Maniatis, Y. & Tite, M. S., Technological Examination of Neolithic-Bronze Age Pottery (1981)",
            "Rye, O. S., Pottery Technology (1981)"
        ],
        "content": "# Pyrochemical Reduction, Iron Oxide Phase Changes & Carbon Deposition\n\nWhat happens inside the clay when the kiln vents are sealed? Two processes work together: **iron reduction** and **carbon deposition**.\n\n### 1. Iron Oxide Phase Changes (*இரும்பு ஆக்சைடு கட்ட மாற்றம்*)\n- Vaigai clays carry 5-8% iron. Fired with air, iron sits as red **hematite, Fe2O3** (ferric, Fe3+).\n- Sealed, the kiln fills with **carbon monoxide**. Above about 700°C CO strips oxygen from hematite: **3Fe2O3 + CO -> 2Fe3O4 + CO2** (black **magnetite**), then **Fe3O4 + CO -> 3FeO + CO2** (black **wüstite**, ferrous Fe2+). Ferrous iron also fluxes the clay, aiding **partial vitrification**.\n\n### 2. Pyrolytic Carbon Deposition (*கரிமப் படிவு*)\n- Smouldering **paddy husk** releases volatile **hydrocarbons**. In the hot, oxygen-free pores these undergo **pyrolytic cracking**, leaving **microcrystalline carbon** particles deposited on clay platelets.\n- As the matrix sinters, the carbon is **locked in**, so the black runs through the section, not just on the skin. Re-firing in air would burn it off and return the pot to red.\n"
    },
    {
        "slug": "concept-acoustic-tonal-resonance-wall-thickness-gradient-and-clay-elasticity",
        "file": "concept-acoustic-tonal-resonance-wall-thickness-gradient-and-clay-elasticity.md",
        "category": "concept",
        "name_en": "Acoustic Tonal Resonance, Wall Thickness Gradient & Clay Elasticity",
        "name_ta": "நாத ஒலி அதிர்வு, சுவர் தடிமன் சரிவு மற்றும் களிமண் மீள்தன்மை இயற்பியல்",
        "era": "Classical to Modern Era",
        "year_start": -300,
        "year_end": 2026,
        "thinai": "science",
        "summary_en": "The physics of a ringing clay pot: Helmholtz resonance of the air cavity, whose pitch is set by cavity volume and the area and length of the narrow neck opening; flexural wave propagation in the spherical hollow earthenware shell, governed by the Young's modulus and density of vitrified, metal-tempered clay; a parabolic wall-thickness gradient that thins toward the neck; and structural frequency damping that decides how long the pot sustains under rhythmic hand strikes.",
        "summary_ta": "ஒலிக்கும் மண்பானையின் இயற்பியல்: காற்றுக் குழியின் ஹெல்ம்ஹோல்ட்ஸ் அதிர்வு, அதன் சுருதி குழியின் கொள்ளளவாலும் குறுகிய கழுத்துத் துளையின் பரப்பு, நீளத்தாலும் தீர்மானிக்கப்படுகிறது; கண்ணாடியாக்கப்பட்ட உலோகக் கலவைக் களிமண்ணின் யங் மீள்குணகம், அடர்த்தியால் ஆளப்படும் உருண்டை உள்ளீடற்ற ஓட்டின் வளைவு அலைப் பரவல்; கழுத்தை நோக்கி மெலியும் பரவளைய சுவர் தடிமன் சரிவு; தாள அடிகளில் ஒலி எவ்வளவு நேரம் நீடிக்கும் என்பதைத் தீர்மானிக்கும் கட்டமைப்பு அதிர்வெண் ஒடுக்கம்.",
        "sources": [
            "Rossing, T. D., Science of Percussion Instruments (2000)",
            "Fletcher, N. H. & Rossing, T. D., The Physics of Musical Instruments (1998)",
            "Indian Institute of Science, Acoustic Studies of the Ghatam"
        ],
        "content": "# Acoustic Tonal Resonance, Wall Thickness Gradient & Clay Elasticity\n\nA ghatam sounds two ways at once: the **air inside** resonates, and the **clay shell** rings.\n\n### 1. Helmholtz Resonance (*காற்றுக் குழி அதிர்வு*)\n- The pot is a **Helmholtz resonator**: a large air cavity connected to the outside by a narrow neck. Its pitch is f = (c / 2π) √(A / V L), where A is neck area, L neck length and V cavity volume. Closing the mouth against the belly bends the pitch, giving the deep *gumki* bass stroke.\n\n### 2. Shell Vibration and Clay Elasticity (*மீள்தன்மை*)\n- Finger strikes excite **flexural waves** in the spherical shell. Their speed and the shell's modal frequencies rise with the **Young's modulus** and fall with density of the vitrified clay; metal filings and dense beating raise stiffness for a bright, metallic ring.\n\n### 3. Parabolic Wall-Thickness Gradient (*சுவர் தடிமன் சரிவு*)\n- The wall is thickest at the belly and thins **parabolically toward the neck**, separating the shell modes cleanly and tuning their relation to the cavity tone.\n\n### 4. Frequency Damping\n- Pores, cracks and unvitrified zones **damp** vibration. A well-made ghatam has low damping, so each stroke sustains clearly in fast rhythmic patterns.\n"
    },
    {
        "slug": "concept-vaigai-riverine-silt-petrology-and-ancient-black-and-red-ware-heritage",
        "file": "concept-vaigai-riverine-silt-petrology-and-ancient-black-and-red-ware-heritage.md",
        "category": "concept",
        "name_en": "Vaigai Riverine Silt Petrology & Ancient Black-and-Red Ware Heritage",
        "name_ta": "வைகை ஆற்று வண்டல் பாறை இயற்பியல் மற்றும் பண்டைய கருப்பு-சிவப்பு மண்பாண்ட மரபு",
        "era": "Iron Age to Sangam Era",
        "year_start": -1000,
        "year_end": 300,
        "thinai": "archaeology",
        "summary_en": "Petrology and heritage of the Vaigai basin clays: silts weathered from the gneiss and charnockite of the Western Ghats and Madurai uplands, rich in feldspar, glittering mica flakes and ferromagnesian minerals such as hornblende and biotite, whose thin-section fingerprint links prehistoric Iron Age urn burials and the Tamil-Brahmi inscribed pottery sherds of Keezhadi, only about 30 km upstream, to the living potting lineages of Manamadurai.",
        "summary_ta": "வைகைப் படுகைக் களிமண்ணின் பாறையியலும் மரபும்: மேற்குத் தொடர்ச்சி மலை, மதுரை மேட்டுநிலத்தின் நைஸ், சார்னோக்கைட் பாறைகள் சிதைந்து உருவான, பெல்ட்ஸ்பார், மினுமினுக்கும் மைக்கா செதில்கள், ஹார்ன்ப்ளெண்ட், பயோடைட் போன்ற இரும்பு-மக்னீசியக் கனிமங்கள் நிறைந்த வண்டல்; அதன் மெல்லிய வெட்டுக் கைரேகை, இரும்புக்கால ஈமத்தாழி அடக்கங்களையும், சுமார் 30 கிமீ மேற்கே உள்ள கீழடியின் தமிழ்-பிராமி எழுத்துப் பொறித்த ஓட்டுத் துண்டுகளையும் இன்றைய மானாமதுரைக் குயவர் மரபுடன் இணைக்கிறது.",
        "sources": [
            "Tamil Nadu State Department of Archaeology, Keezhadi: An Urban Settlement of Sangam Age on the Banks of River Vaigai (2019)",
            "Geological Survey of India, District Resource Map: Sivaganga",
            "Rajan, K., Early Writing System: A Journey from Graffiti to Brahmi (2015)"
        ],
        "content": "# Vaigai Riverine Silt Petrology & Ancient Black-and-Red Ware Heritage\n\nUnder the microscope, a Manamadurai sherd and a 2,500-year-old Keezhadi sherd look like cousins. They are made of the **same river**.\n\n### 1. Petrology of Vaigai Silts (*வண்டல் பாறையியல்*)\n- The Vaigai drains **gneiss and charnockite** of the Western Ghats and the Madurai uplands. Weathering yields silts rich in **feldspar** (which fluxes the clay at firing), glittering **mica flakes** (muscovite and biotite, visible as sparkles on pot surfaces) and **ferromagnesian minerals** such as **hornblende**, the main iron source of the black-and-red colours.\n- In **thin-section petrography** this mineral suite, with angular quartz and mica, forms a recognisable Vaigai fabric.\n\n### 2. Iron Age and Sangam Heritage (*மரபு*)\n- **Iron Age urn burials** of the Vaigai valley and the **black-and-red ware** of Keezhadi, with **Tamil-Brahmi inscribed sherds** naming owners, share this fabric, showing local production.\n- The continuity of clay source, wheel-throwing and inverted firing from Keezhadi to Manamadurai forms one of India's longest-lived ceramic lineages.\n"
    },
    {
        "slug": "institution-manamadurai-kuyavar-pottery-guilds-and-ghatam-artisan-lineages",
        "file": "institution-manamadurai-kuyavar-pottery-guilds-and-ghatam-artisan-lineages.md",
        "category": "institution",
        "name_en": "Manamadurai Kuyavar Pottery Guilds & Ghatam Artisan Lineages",
        "name_ta": "மானாமதுரை குயவர் மண்பாண்டக் கூட்டமைப்புகள் மற்றும் கட கைவினைக் குடும்ப மரபுகள்",
        "era": "Medieval to Modern Era",
        "year_start": 1000,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "The social institutions of Manamadurai pottery: hereditary potter clans (Velar / Kuyavar) holding clay-digging rights and kiln yards; master families specialising in musical ghatam fabrication, such as the Meenakshi Ammal family whose instruments are played by leading Carnatic percussionists; cooperative kiln yards and potters' industrial cooperative societies that pool fuel, firing and marketing; and the Geographical Indication (GI) registration and certification bodies that protect the Manamadurai pottery name.",
        "summary_ta": "மானாமதுரை மண்பாண்டத்தின் சமூக அமைப்புகள்: களிமண் தோண்டும் உரிமையும் சூளை முற்றங்களும் கொண்ட பரம்பரைக் குயவர் (வேளார் / குயவர்) குலங்கள்; முன்னணி கர்நாடக தாளவாத்தியக் கலைஞர்கள் வாசிக்கும் கடங்களைச் செய்யும் மீனாட்சி அம்மாள் குடும்பம் போன்ற இசைக் கடக் கைவினைக் குடும்பங்கள்; விறகு, சுடுதல், விற்பனையைப் பகிரும் கூட்டுறவுச் சூளை முற்றங்களும் குயவர் தொழிற் கூட்டுறவுச் சங்கங்களும்; மானாமதுரை மண்பாண்டப் பெயரைப் பாதுகாக்கும் புவிசார் குறியீடு (GI) பதிவு, சான்றளிப்பு அமைப்புகள்.",
        "sources": [
            "Thurston, E., Castes and Tribes of Southern India (1909)",
            "Geographical Indications Registry, Chennai, Manamadurai Pottery",
            "Tamil Nadu Khadi and Village Industries Board, Potters' Cooperative Reports"
        ],
        "content": "# Manamadurai Kuyavar Pottery Guilds & Ghatam Artisan Lineages\n\nManamadurai pottery is carried by **families** as much as by clay.\n\n### 1. Velar / Kuyavar Clans (*குயவர் குலங்கள்*)\n- The potters belong to hereditary **Velar / Kuyavar** clans. Skills, wheel positions, **clay-digging rights** in tank beds and places in the **kiln yards** pass from parent to child; women do much of the clay preparation, burnishing and selling.\n- Clan temples to **Ayyanar**, with clay horses made by the same potters, anchor the community.\n\n### 2. Ghatam Master Lineages (*கடக் கைவினைக் குடும்பங்கள்*)\n- A few families specialise in **musical ghatams**. The best known is the **Meenakshi Ammal family**, whose ghatams, ordered to pitch, are played by leading Carnatic percussionists. Tuning by ear is guarded family knowledge.\n\n### 3. Cooperative Kiln Yards and GI\n- **Potters' industrial cooperative societies** run shared kiln yards, bulk-buy fuel and market wares.\n- **Geographical Indication (GI)** registration protects the Manamadurai pottery name, with certification bodies vouching for authentic Vaigai-clay origin.\n"
    },
    {
        "slug": "place-manamadurai-ancient-vaigai-black-pottery-haven",
        "file": "place-manamadurai-ancient-vaigai-black-pottery-haven.md",
        "category": "place",
        "name_en": "Manamadurai: Ancient Vaigai Black Pottery & Acoustic Ghatam Haven",
        "name_ta": "மானாமதுரை - பண்டைய வைகை கறுப்பு மண்பாண்டம் மற்றும் இசைக் கடம் தளம்",
        "era": "Iron Age to Modern Era",
        "year_start": -1000,
        "year_end": 2026,
        "thinai": "marutham",
        "summary_en": "Manamadurai (lat 9.7000, lng 78.4500), a riverside town on the sacred Vaigai river in Sivaganga district, Tamil Nadu, south-east of Madurai and downstream of Keezhadi, globally renowned for its exceptional potting clay, lustrous black pottery, ceramic terracotta votive horses and figurines, and acoustic ghatam percussion instruments, with kiln yards lining the riverbank and the Somanathar temple at its heart.",
        "summary_ta": "தமிழ்நாட்டின் சிவகங்கை மாவட்டத்தில், மதுரைக்குத் தென்கிழக்கே, கீழடிக்குக் கீழ்ப்புறமாகப் புனித வைகை ஆற்றங்கரையில் அமைந்த மானாமதுரை (அட்சரேகை 9.7000, தீர்க்கரேகை 78.4500); சிறந்த மண்பாண்டக் களிமண், பளபளப்பான கறுப்பு மண்பாண்டங்கள், சுடுமண் குதிரைகள், உருவங்கள், இசைக் கடங்கள் ஆகியவற்றுக்கு உலகப் புகழ் பெற்ற ஊர்; ஆற்றங்கரையில் சூளை முற்றங்களும் நடுவில் சோமநாதர் கோயிலும் உள்ளன.",
        "sources": [
            "Sivaganga District Gazetteer",
            "Geographical Indications Registry, Manamadurai Pottery",
            "Tamil Nadu Tourism, Crafts of Sivaganga"
        ],
        "content": "# Manamadurai: Ancient Vaigai Black Pottery & Acoustic Ghatam Haven\n\n**Manamadurai** (மானாமதுரை, `lat 9.7000, lng 78.4500`) lies on the **Vaigai river** in **Sivaganga district**, about 50 km south-east of Madurai and downstream of the Sangam-era city site of Keezhadi.\n\n### 1. The Riverside Town\n- The town straddles the Vaigai, its sandy bed dry for much of the year. Along the banks and in the old floodplain lie the **clay pits, settling tanks and kiln yards** of the potters' streets. The **Somanathar temple** stands at the centre.\n\n### 2. A Pottery Capital\n- Manamadurai is **globally renowned** for its potting clay. Its workshops make **lustrous black pottery** by reduction firing, red and black-and-red kitchenware, **terracotta votive horses** and figurines for Ayyanar shrines, and the **acoustic ghatam** that has carried the town's name to concert halls worldwide.\n- Lorries carry Manamadurai pots across Tamil Nadu and Kerala; ghatams travel to musicians across the world.\n",
        "lat": 9.7,
        "lng": 78.45
    },
    {
        "slug": "text-sangam-corpus-kuyavan-kiln-firing-and-urn-craft-in-purananuru",
        "file": "text-sangam-corpus-kuyavan-kiln-firing-and-urn-craft-in-purananuru.md",
        "category": "text",
        "name_en": "Sangam Corpus: Kuyavan Kiln Firing & Burial Urn Craft in Purananuru",
        "name_ta": "சங்க இலக்கியம் - புறநானூற்றில் குயவன் சூளை சுடுதல் மற்றும் ஈமத்தாழி வனப்பு",
        "era": "Sangam Era",
        "year_start": -300,
        "year_end": 300,
        "thinai": "texts",
        "summary_en": "Classical Tamil poetic testimony of the potter's craft: Purananuru verses 228 and 256 addressing the master potter as Kalam Sey Koave (கலம்செய் கோவே, 'O lord who makes vessels'), asking him to fashion a burial urn (mudhumakkal thaazhi) vast enough for a great king or a faithful companion, and evoking the potter's wheel and the smoke rising from his glowing kilns; read alongside the excavated urns of the Vaigai and Tamiraparani valleys.",
        "summary_ta": "குயவர் கைவினை பற்றிய செவ்வியல் தமிழ்ச் சான்று: புறநானூறு 228, 256 பாடல்கள் குயவனைக் 'கலம்செய் கோவே' என விளித்து, பெருவேந்தனுக்கோ உடன்சென்ற துணைக்கோ போதுமான பெரிய முதுமக்கள் தாழியை வனையுமாறு வேண்டுகின்றன; சக்கரத்தையும் ஒளிரும் சூளையிலிருந்து எழும் புகையையும் சித்தரிக்கின்றன; வைகை, தாமிரபரணிப் பள்ளத்தாக்குகளில் அகழ்ந்தெடுக்கப்பட்ட தாழிகளுடன் இணைத்துப் படிக்கப்படுகின்றன.",
        "sources": [
            "Purananuru 228 (Aiyur Mudavanar)",
            "Purananuru 256",
            "Hart, G. L. & Heifetz, H., The Four Hundred Songs of War and Wisdom (1999)"
        ],
        "content": "# Sangam Corpus: Kuyavan Kiln Firing & Burial Urn Craft in Purananuru\n\nThe **Purananuru** (புறநானூறு), the Sangam anthology of war and public life, contains the oldest Tamil poems spoken **to a potter**.\n\n### 1. Purananuru 228: The Urn for a King\n- Aiyur Mudavanar mourns the Chola king Killivalavan and addresses the potter as **Kalam Sey Koave** (கலம்செய் கோவே, \"O lord who makes vessels\"). The potter's kiln smoke darkens the sky of the old town, yet the poet asks: could he make an **urn vast enough** for a king whose fame filled the world? He would need the earth for a wheel and a mountain for clay.\n\n### 2. Purananuru 256: The Companion's Plea\n- A woman whose husband has died asks the potter to make the **mudhumakkal thaazhi** (முதுமக்கள் தாழி) wide enough to hold her too, like a small white lizard clinging to a cart wheel, she had followed him through every journey.\n\n### 3. Kilns, Wheels and Urns\n- The poems presuppose a professional **kuyavan** with a wheel, glowing **kilns** and the skill to throw and fire huge urns, the same giant **burial urns** found in Iron Age cemeteries of Tamil Nadu.\n"
    }
]

EDGES = [
    [
        "technology-vaigai-alluvial-clay-levigation-mineral-tempering-and-wheel-throwing",
        "produces",
        "artifact-black-and-red-ware-cooking-paanai-burnished-water-coolers-and-lids",
        "material_culture",
        "Iron Age to Modern Era",
        "Levigated, sand- and dung-tempered Vaigai clay thrown on the chakkaram yields cooking paanai and kooja coolers",
        "Craft Observation"
    ],
    [
        "technology-vaigai-alluvial-clay-levigation-mineral-tempering-and-wheel-throwing",
        "produces",
        "artifact-manamadurai-acoustic-ghatam-percussion-vessels-and-clay-mortars",
        "material_culture",
        "Iron Age to Modern Era",
        "Dense levigated clay blended with metal filings is thrown and beaten into ghatams",
        "Craft Observation"
    ],
    [
        "technology-reducing-atmosphere-clamp-kiln-firing-and-carbonaceous-black-smudging",
        "applies_concept",
        "concept-pyrochemical-reduction-iron-oxide-phase-changes-and-carbon-deposition",
        "material_culture",
        "Iron Age to Modern Era",
        "Sealing the chulai vents with paddy husk drives hematite reduction and carbon deposition",
        "Ceramic Science"
    ],
    [
        "technology-reducing-atmosphere-clamp-kiln-firing-and-carbonaceous-black-smudging",
        "transforms",
        "artifact-black-and-red-ware-cooking-paanai-burnished-water-coolers-and-lids",
        "material_culture",
        "Iron Age to Modern Era",
        "Reduction and inverted firing give burnished wares their black lustre and black-and-red two-tone",
        "Craft Observation"
    ],
    [
        "artifact-manamadurai-acoustic-ghatam-percussion-vessels-and-clay-mortars",
        "embodies",
        "concept-acoustic-tonal-resonance-wall-thickness-gradient-and-clay-elasticity",
        "material_culture",
        "Iron Age to Modern Era",
        "The beaten, tapered ghatam shell and narrow neck embody Helmholtz and shell resonance",
        "Acoustic Studies"
    ],
    [
        "concept-vaigai-riverine-silt-petrology-and-ancient-black-and-red-ware-heritage",
        "informs",
        "technology-vaigai-alluvial-clay-levigation-mineral-tempering-and-wheel-throwing",
        "material_culture",
        "Iron Age to Modern Era",
        "Feldspar-, mica- and hornblende-rich Vaigai silts set the clay body potters levigate and temper",
        "Petrographic Analysis"
    ],
    [
        "institution-manamadurai-kuyavar-pottery-guilds-and-ghatam-artisan-lineages",
        "operates_in",
        "place-manamadurai-ancient-vaigai-black-pottery-haven",
        "material_culture",
        "Iron Age to Modern Era",
        "Kuyavar clans and cooperative kiln yards line the Vaigai banks of Manamadurai",
        "Historical Geography"
    ],
    [
        "institution-manamadurai-kuyavar-pottery-guilds-and-ghatam-artisan-lineages",
        "sustains",
        "artifact-manamadurai-acoustic-ghatam-percussion-vessels-and-clay-mortars",
        "material_culture",
        "Iron Age to Modern Era",
        "Hereditary ghatam lineages such as the Meenakshi Ammal family guard pitch-tuning knowledge",
        "Ethnography"
    ],
    [
        "place-manamadurai-ancient-vaigai-black-pottery-haven",
        "cultivates",
        "technology-reducing-atmosphere-clamp-kiln-firing-and-carbonaceous-black-smudging",
        "material_culture",
        "Iron Age to Modern Era",
        "Manamadurai's riverside chulai kiln yards are the home of reduction-fired black pottery",
        "Geographical Survey"
    ],
    [
        "text-sangam-corpus-kuyavan-kiln-firing-and-urn-craft-in-purananuru",
        "documents",
        "concept-vaigai-riverine-silt-petrology-and-ancient-black-and-red-ware-heritage",
        "material_culture",
        "Sangam Era",
        "Purananuru's Kalam Sey Koave urn verses attest the Iron Age-Sangam potting heritage of the Vaigai",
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
        props_dict = {"category": d["category"], "canonical_file": d["file"]}
        if "lat" in d:
            props_dict.update({"lat": d["lat"], "lng": d["lng"]})
        props = json.dumps(props_dict, ensure_ascii=False)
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
